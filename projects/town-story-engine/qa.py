"""Validate, bake and index the upstream episode."""

import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

PROFILES = {"preview": (540, 960, 8), "silent-preview": (360, 640, 4), "final": (1080, 1920, 24)}


def output(**values):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
        for key, value in values.items():
            print(f"{key}={value}", file=file)


def load_story(clip):
    spec = importlib.util.spec_from_file_location("story", clip / "story.py")
    story = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(story)
    return story


def validate_episode(clip):
    plan = json.loads((clip / "plan.json").read_text(encoding="utf-8"))
    beats = plan["beats"]
    if not beats or not isinstance(plan["cast"], dict):
        raise SystemExit("Plan needs a cast and at least one beat")
    words = " ".join(beat["text"] for beat in beats).split()
    if words != (clip / "script.txt").read_text(encoding="utf-8").split():
        raise SystemExit("Beat text must match the script word for word")


def bake(clip):
    story = load_story(clip)
    from anim import save

    plan = json.loads((clip / "plan.json").read_text(encoding="utf-8"))
    timings = json.loads((clip / "timings.json").read_text(encoding="utf-8"))
    cursor = 0
    beats = []
    for index, (_, start, stop, _, _) in enumerate(story.SEGMENTS):
        first, end = story.frames_of(start, stop)
        scene = story.build(index).bake(story.FPS)
        frames = scene["frames"]
        beat = plan["beats"][index]
        for actor, (begin, stop_at) in beat.get("stone", {}).items():
            def frame_index(mark):
                if isinstance(mark, str):
                    word = cursor + int(mark[1:])
                    return round(timings["times"][word][0] * story.FPS) - first
                return round(mark * story.FPS)

            a = max(0, frame_index(begin))
            b = len(frames) if stop_at is None else min(len(frames), frame_index(stop_at))
            for frame in frames[a:b]:
                frame["actors"][actor]["stone"] = True
                frame["actors"][actor]["joints"] = frames[a]["actors"][actor]["joints"]
        cursor += len(beat["text"].split())
        expected_start = beats[-1]["offset"] + beats[-1]["frames"] if beats else 0
        if first != expected_start or end <= first or len(frames) != end - first:
            raise SystemExit(f"Invalid frame count for beat {index}")
        path = clip / "bakes" / f"{index}.json"
        save(scene, str(path))
        cuts = [i for i in range(1, len(frames)) if frames[i]["cut"] != frames[i - 1]["cut"]]
        beats.append({
            "index": index, "offset": first, "frames": len(frames),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "cuts": cuts,
        })
    (clip / "manifest.json").write_text(
        json.dumps({"fps": story.FPS, "beats": beats, "silent": timings.get("silent", False)}), encoding="utf-8"
    )


def matrix(clip, stage, renderer_key):
    manifest = json.loads((clip / "manifest.json").read_text(encoding="utf-8"))
    beats = manifest["beats"]
    total = sum(beat["frames"] for beat in beats)
    if not beats or len(beats) >= 256:
        raise SystemExit("Expected between 1 and 255 beats in a GitHub Actions run")
    size = 24 if stage == "final" else 96
    while sum(math.ceil(beat["frames"] / size) for beat in beats) > 256:
        size += 1
    if stage == "final" and size > 64:
        raise SystemExit("Episode exceeds the workflow's final frame budget. Render it in production sections.")
    profile = "silent-preview" if stage == "preview" and manifest.get("silent") else stage
    width, height, samples = PROFILES[profile]
    parts = []
    for beat in beats:
        for first in range(1, beat["frames"] + 1, size):
            last = min(first + size - 1, beat["frames"])
            identity = (renderer_key, beat["sha256"], stage, width, height, samples,
                        manifest["fps"], first, last)
            parts.append({
                "beat": beat["index"], "first": first, "last": last,
                "key": "town-frames-" + hashlib.sha256(repr(identity).encode()).hexdigest(),
            })
    output(matrix=json.dumps({"include": parts}, separators=(",", ":")),
           fps=manifest["fps"], width=width, height=height, samples=samples,
           stride=4 if profile == "silent-preview" else 1)
    print(f"{stage}: {len(beats)} beats, {total} frames, {len(parts)} parts")


def validate_frames(folder, first, last, stride=1):
    names = sorted(path.name for path in folder.glob("*.png"))
    expected = [f"{number:04d}.png" for number in range(first, last + 1, stride)]
    if names != expected:
        raise SystemExit(f"{folder}: expected frames {first}–{last}, got {len(names)} files")
    for number in range(first, last + 1):
        source = first + ((number - first) // stride) * stride
        if source != number:
            (folder / f"{number:04d}.png").hardlink_to(folder / f"{source:04d}.png")


def restore(clip, chunks):
    manifest = json.loads((clip / "manifest.json").read_text(encoding="utf-8"))
    sys.path.insert(0, str(clip.parent.parent / "tools"))
    from post import captions

    for beat in manifest["beats"]:
        index = beat["index"]
        segment = clip / "segs" / str(index)
        folder = segment / "frames"
        folder.mkdir(parents=True, exist_ok=True)
        for part in sorted(chunks.glob(f"town-frames-{index}-*")):
            first = int(part.name.rsplit("-", 1)[1])
            subprocess.run([
                "ffmpeg", "-v", "error", "-nostdin", "-n", "-i", str(part / "frames.mkv"),
                "-pix_fmt", "rgb24", "-fps_mode", "passthrough", "-compression_level", "1",
                "-start_number", str(first), str(folder / "%04d.png"),
            ], check=True)
        validate_frames(folder, 1, beat["frames"])
        bake_path = clip / "bakes" / f"{index}.json"
        shutil.copyfile(bake_path, segment / "bake.json")
        captions(str(folder), json.loads(bake_path.read_text(encoding="utf-8")))
        print(f"Restored beat {index + 1}/{len(manifest['beats'])}: {beat['frames']} frames", flush=True)


def preview_sheets(clip, beats, destination):
    from PIL import Image, ImageDraw

    shots = []
    for beat in beats:
        cuts = [0, *beat["cuts"], beat["frames"]]
        for start, end in zip(cuts, cuts[1:]):
            offset = beat["offset"]
            shots.append((offset + start + 1, offset + (start + end + 1) // 2, offset + end))
    for page, start in enumerate(range(0, len(shots), 6), 1):
        rows = shots[start:start + 6]
        sheet = Image.new("RGB", (450, len(rows) * 276), "#141922")
        draw = ImageDraw.Draw(sheet)
        for row, numbers in enumerate(rows):
            for col, number in enumerate(numbers):
                with Image.open(clip / "frames" / f"{number:04d}.png") as frame:
                    tile = frame.resize((144, 256), Image.Resampling.LANCZOS)
                x, y = 3 + col * 150, row * 276
                draw.text((x, y), f"Shot {start + row + 1} / {number}", fill="white")
                sheet.paste(tile, (x, y + 17))
        sheet.save(destination / f"qa-{page:02d}.jpg", quality=92)


def verify_video(clip, stage, destination):
    manifest = json.loads((clip / "manifest.json").read_text(encoding="utf-8"))
    fps, beats = manifest["fps"], manifest["beats"]
    profile = "silent-preview" if stage == "preview" and manifest.get("silent") else stage
    width, height, _ = PROFILES[profile]
    expected = sum(beat["frames"] for beat in beats)
    video = clip / "out.mp4"
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
    ]))
    picture = next(stream for stream in info["streams"] if stream["codec_type"] == "video")
    sound = next((stream for stream in info["streams"] if stream["codec_type"] == "audio"), None)
    silent = json.loads((clip / "timings.json").read_text(encoding="utf-8")).get("silent", False)
    if silent and (expected != 150 * fps or abs(float(picture["duration"]) - 150) > 0.01):
        raise SystemExit("Silent episode must contain exactly 150 seconds of picture")
    actual = (picture["width"], picture["height"], picture["avg_frame_rate"], int(picture["nb_frames"]))
    if actual != (width, height, f"{fps}/1", expected):
        raise SystemExit(f"Unexpected video specification: {actual}; expected {expected} frames")
    if picture["codec_name"] != "h264" or (sound is not None) == silent:
        raise SystemExit("Unexpected video codec or audio stream")
    if sound and (sound["codec_name"] != "aac" or abs(float(sound["duration"]) - expected / fps) > 0.1):
        raise SystemExit("Audio duration does not match the animation timeline")
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(video, destination / f"town-story-engine-{stage}.mp4")
    (destination / "ffprobe.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    if stage == "preview":
        preview_sheets(clip, beats, destination)
    print(f"Verified {stage}: {width}x{height}, {fps} fps, {expected} frames, " +
          ("H.264 without audio" if silent else "H.264 and AAC"))


if __name__ == "__main__":
    command, folder, *args = sys.argv[1:]
    clip = Path(folder).resolve()
    if command == "validate":
        validate_episode(clip)
    elif command == "bake":
        bake(clip)
    elif command == "matrix":
        matrix(clip, *args)
    elif command == "frames":
        validate_frames(clip, *map(int, args))
    elif command == "restore":
        restore(clip, Path(args[0]))
    elif command == "video":
        verify_video(clip, args[0], Path(args[1]))
    else:
        raise SystemExit(f"Unknown QA command: {command}")
