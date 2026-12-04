"""Route an episode through the existing GitHub Actions pipeline."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zipfile import ZipFile

from qa import MIN_LOCATIONS, PROFILES, location_count, validate_episode, validate_timing


WORKFLOW = ".github/workflows/render-town-story-engine.yml"
STAGES = ("check", "review", "preview", "final")


class ArtifactRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise ValueError("Expected an HTTPS artifact download")
        redirect = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirect is not None:
            redirect.remove_header("Authorization")
        return redirect


class GitHub:
    def __init__(self, repo):
        self.root = f"https://api.github.com/repos/{repo}"
        self.token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not self.token and shutil.which("gh"):
            result = subprocess.run(["gh", "auth", "token", "--hostname", "github.com"],
                                    capture_output=True, text=True)
            if result.returncode == 0:
                self.token = result.stdout.strip()
        self.opener = build_opener(ArtifactRedirect())

    def request(self, path, method="GET"):
        headers = {"Accept": "application/vnd.github+json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return self.opener.open(Request(self.root + path, headers=headers, method=method), timeout=45)

    def get(self, path):
        for attempt in range(2):
            try:
                with self.request(path) as response:
                    return json.load(response)
            except HTTPError as error:
                if attempt or error.code not in {502, 503, 504}:
                    raise
                time.sleep(2)

    def jobs(self, run_id):
        # A rerun can keep successful jobs from an earlier attempt.
        jobs = {}
        page = 1
        while True:
            params = urlencode(dict(filter="all", per_page=100, page=page))
            batch = self.get(f"/actions/runs/{run_id}/jobs?{params}")["jobs"]
            for item in batch:
                old = jobs.get(item["name"])
                if old is None or (item.get("run_attempt", 0), item["id"]) > (
                        old.get("run_attempt", 0), old["id"]):
                    jobs[item["name"]] = item
            if len(batch) < 100:
                return list(jobs.values())
            page += 1


def summarize(run, jobs, artifact, stage):
    counts = Counter(job.get("conclusion") or job["status"] for job in jobs)
    failures = [job for job in jobs if job.get("conclusion") in {"failure", "timed_out", "startup_failure"}]
    waiting = counts["queued"] + counts["pending"] + counts["waiting"] + counts["requested"]
    result = {"run": run["id"], "state": run.get("conclusion") or run["status"],
              "attempt": run.get("run_attempt", 1), "ok": counts["success"],
              "running": counts["in_progress"], "waiting": waiting, "errors": len(failures),
              "cancelled": counts["cancelled"], "artifact": artifact["id"] if artifact else None}
    if run["status"] != "completed":
        result["next"] = "wait"
    elif result["state"] == "cancelled":
        result["next"] = "stop"
    elif result["state"] != "success":
        result["next"] = "inspect_failure"
        if failures:
            result["first_failed_job"] = failures[0]["id"]
    elif not artifact:
        result["next"] = "locate_artifact"
    else:
        result["next"] = {"check": "review_or_preview", "review": "visual_qa",
                          "preview": "visual_qa_then_approve", "final": "export"}[stage]
    return result


def file_record(path):
    with path.open("rb") as file:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(file, "sha256").hexdigest()}


def export(github, artifact, stage, destination):
    destination.mkdir(parents=True, exist_ok=True)
    receipt = destination / ".town-export.json"
    if receipt.is_file():
        try:
            saved = json.loads(receipt.read_text(encoding="utf-8"))
            if saved["artifact"] == artifact["id"] and saved["files"] and all(
                    Path(name).name == name and ":" not in name and "\\" not in name
                    and isinstance(record, dict) and (destination / name).is_file()
                    and file_record(destination / name) == record
                    for name, record in saved["files"].items()):
                return
        except (AttributeError, KeyError, TypeError, ValueError):
            pass
    with tempfile.TemporaryDirectory(dir=destination) as directory:
        archive = Path(directory) / "artifact.zip"
        with github.request(f"/actions/artifacts/{artifact['id']}/zip") as data, archive.open("wb") as file:
            shutil.copyfileobj(data, file)
        with archive.open("rb") as file:
            actual = "sha256:" + hashlib.file_digest(file, "sha256").hexdigest()
        if actual != artifact.get("digest"):
            raise ValueError("Artifact checksum mismatch")
        with ZipFile(archive) as z:
            if stage in {"preview", "final"}:
                media = json.loads(z.read("ffprobe.json"))["streams"]
                picture = next(stream for stream in media if stream["codec_type"] == "video")
                audio = next((stream for stream in media if stream["codec_type"] == "audio"), None)
                if ((picture["width"], picture["height"]) != PROFILES[stage][:2]
                        or picture["codec_name"] != "h264" or int(picture["nb_frames"]) <= 0):
                    raise ValueError("Unexpected MP4 in artifact")
                if audio and (audio["codec_name"] != "aac"
                              or abs(float(audio["duration"]) - float(picture["duration"])) > 0.1):
                    raise ValueError("Unexpected audio in artifact")
                if f"town-story-engine-{stage}.mp4" not in z.namelist():
                    raise ValueError("Artifact is missing its MP4")
            files = {}
            for member in z.infolist():
                name = member.filename
                if member.is_dir():
                    continue
                if Path(name).name != name or ":" in name or "\\" in name or name in files:
                    raise ValueError("Invalid artifact member")
                target = Path(directory) / name
                with z.open(member) as data, target.open("wb") as file:
                    shutil.copyfileobj(data, file)
                files[name] = file_record(target)
        for name in files:
            (Path(directory) / name).replace(destination / name)
        checkpoint = Path(directory) / "receipt.json"
        checkpoint.write_text(json.dumps(dict(artifact=artifact["id"], files=files)), encoding="utf-8")
        checkpoint.replace(receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode", type=Path, default=Path(__file__).parent / "episode")
    parser.add_argument("--repo", default="18032010thanh-stack/in-this-town-v2-cloud")
    parser.add_argument("--run", type=int)
    parser.add_argument("--stage", choices=STAGES, default="preview")
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--interval", type=int, default=600)
    parser.add_argument("--dest", type=Path, help="Download verified artifact on completion")
    parser.add_argument("--retry-failed", action="store_true", help="Rerun a failed attempt once")
    args = parser.parse_args()
    if args.interval < 1:
        parser.error("--interval must be positive")
    if not args.run:
        needs = [name for name in ("script.txt", "plan.json") if not (args.episode / name).is_file()]
        if needs:
            print(json.dumps({"next": "prepare", "missing": needs}))
            return
        beats, words = validate_episode(args.episode)
        timing = args.episode / "timings.json"
        if timing.exists():
            validate_timing(timing, words)
            sources = ("voice.wav", "audio/vo.wav", "audio/vo_raw.wav", "audio/vo_raw.mp3")
            if (not (args.episode / "install.py").is_file()
                    and not any((args.episode / name).is_file() and (args.episode / name).stat().st_size
                                for name in sources)):
                raise SystemExit("Supplied timing needs a matching audio file")
        sets = location_count(beats)
        built = sets >= MIN_LOCATIONS and all(beat.get("set") and beat.get("shots") for beat in beats)
        print(json.dumps({"next": "validate_and_preview" if built else "build",
                          "beats": len(beats), "locations": sets}))
        return

    github = GitHub(args.repo)
    path = f"/actions/runs/{args.run}"
    previous = None
    retried = False
    while True:
        run = github.get(path)
        if run["path"] != WORKFLOW:
            raise SystemExit("Run belongs to another workflow")
        artifact = None
        if run.get("conclusion") == "success":
            artifacts = github.get(f"{path}/artifacts?name=town-story-engine-{args.stage}")["artifacts"]
            artifact = next((a for a in artifacts if not a["expired"]), None)
        result = summarize(run, github.jobs(args.run), artifact, args.stage)
        if result != previous:
            print(json.dumps(result, separators=(",", ":")), flush=True)
            previous = result
        if artifact and args.dest:
            if not github.token:
                raise SystemExit("Artifact found. Use GitHub access or the artifact connector to download.")
            export(github, artifact, args.stage, args.dest)
            return
        if (args.retry_failed and not retried and run.get("conclusion") == "failure"
                and result["errors"] and github.token):
            with github.request(f"{path}/rerun-failed-jobs", method="POST"):
                pass
            retried = True
        elif result["next"] != "wait" or not args.watch:
            return
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, ValueError, OSError) as error:
        raise SystemExit(str(error)) from None
