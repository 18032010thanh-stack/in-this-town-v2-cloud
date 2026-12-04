"""Validate, bake and index the upstream episode."""

import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import string
import subprocess
import sys
import unicodedata
import wave

PROFILES = {"review": (360, 640, 4), "preview": (540, 960, 8), "final": (1080, 1920, 24)}
MIN_LOCATIONS = 9


def output(**values):
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
        for key, value in values.items():
            print(f"{key}={value}", file=file)


def load_story(clip):
    spec = importlib.util.spec_from_file_location("story", clip / "story.py")
    story = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(story)
    return story


def location_count(beats):
    # Night aliases use the same physical set.
    return len({beat.get("set", "baseplate").removesuffix("_night") for beat in beats})


def validate_episode(clip, production=False):
    plan = json.loads((clip / "plan.json").read_text(encoding="utf-8"))
    beats = plan.get("beats") if isinstance(plan, dict) else None
    if not isinstance(beats, list) or not beats or not isinstance(plan.get("cast"), dict):
        raise SystemExit("Plan needs a cast and at least one beat")
    for index, beat in enumerate(beats, 1):
        if (not isinstance(beat, dict) or not isinstance(beat.get("text"), str)
                or not beat["text"].strip()):
            raise SystemExit(f"Beat {index} needs nonempty text")
        if not isinstance(beat.get("set", "baseplate"), str) or not beat.get("set", "baseplate").strip():
            raise SystemExit(f"Beat {index} has an invalid set")
        for field in ("do", "shots"):
            entries = beat.get(field, [])
            if not isinstance(entries, list) or any(not isinstance(entry, dict) for entry in entries):
                raise SystemExit(f"Beat {index} needs a list of objects for {field}")
    words = " ".join(beat["text"] for beat in beats).split()
    if words != (clip / "script.txt").read_text(encoding="utf-8").split():
        raise SystemExit("Beat text must match the script word for word")
    if production:
        count = location_count(beats)
        if count < MIN_LOCATIONS:
            raise SystemExit(f"Production needs {MIN_LOCATIONS} distinct locations; found {count}")
    return beats, words


def validate_timing(path, words):
    timing = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(timing, dict):
        raise SystemExit("Timing must be a JSON object")
    delivered, times, duration = (timing.get(key) for key in ("words", "times", "duration"))
    if (not isinstance(delivered, list) or not isinstance(times, list)
            or len(delivered) != len(words) or len(times) != len(words)
            or any(not isinstance(word, str) for word in delivered)):
        raise SystemExit("Timing needs one word and one time range for every script word")

    def normalize(word):
        return unicodedata.normalize("NFC", word).casefold().strip(string.punctuation + "…“”‘’–—")

    if any(normalize(a) != normalize(b) for a, b in zip(words, delivered)):
        raise SystemExit("Timing words must match the script in order")
    if type(duration) not in (float, int) or not math.isfinite(duration) or duration <= 0:
        raise SystemExit("Timing duration must be a finite positive number")
    previous = -1
    for index, pair in enumerate(times, 1):
        if (not isinstance(pair, list) or len(pair) != 2
                or any(type(value) not in (float, int) or not math.isfinite(value) for value in pair)):
            raise SystemExit(f"Invalid time range for word {index}")
        start, end = pair
        if start < 0 or start < previous or end < start or end > duration + 0.001:
            raise SystemExit(f"Timing for word {index} is out of order or outside the duration")
        previous = start
    return duration


def validate_prepared(clip, production=False):
    _, words = validate_episode(clip, production)
    target = validate_timing(clip / "timings.json", words)
    try:
        with wave.open(str(clip / "audio/vo.wav"), "rb") as audio:
            expected = audio.getnframes()
            rate = audio.getframerate()
            width = audio.getnchannels() * audio.getsampwidth()
            actual = 0
            while chunk := audio.readframes(65536):
                actual += len(chunk)
    except (OSError, EOFError, wave.Error) as error:
        raise SystemExit(f"Invalid narration WAV: {error}") from None
    if not expected or actual != expected * width:
        raise SystemExit("Narration WAV is empty or truncated")
    difference = expected / rate - target
    # Post-production trims the exported tail. The time range itself must still fit the audio.
    if not -0.1 <= difference <= 0.25:
        raise SystemExit(f"Audio duration {expected / rate:.3f} s differs from timing {target:.3f} s")


def bake(clip):
    story = load_story(clip)
    from anim import save

    plan = json.loads((clip / "plan.json").read_text(encoding="utf-8"))
    timings = json.loads((clip / "timings.json").read_text(encoding="utf-8"))
    cursor = 0
    beats = []
    facing = []
    motion = []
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
        travelers = {action.get("who") for action in beat.get("do", [])
                     if action.get("do") in {"walk", "run", "scurry", "carry", "slide", "backwards", "ride"}}
        for name in sorted(travelers.intersection(plan["cast"])):
            states = [frame["actors"].get(name, {}) for frame in frames]
            path = [state["loc"] for state in states
                    if state.get("vis", True) and not state.get("stone") and "loc" in state]
            if path and max(math.dist(path[0], point) for point in path) < 0.25:
                motion.append({"beat": index + 1, "actor": name})
        # Advisory samples: inspect visible story actors, including those outside a shot's subject list.
        for frame in frames[::story.FPS]:
            cam = frame["cam"]
            pos, target = cam["pos"], cam["target"]
            dx, dy, dz = (target[i] - pos[i] for i in range(3))
            length = math.sqrt(dx * dx + dy * dy + dz * dz) or 1
            forward = (dx / length, dy / length, dz / length)
            horizontal = math.hypot(dx, dy) or 1
            right = (dy / horizontal, -dx / horizontal, 0)
            up = (-forward[2] * right[1], forward[2] * right[0],
                  forward[0] * right[1] - forward[1] * right[0])
            tangent = math.tan(math.radians(cam["fov"]) / 2)
            for name, actor in frame["actors"].items():
                if name not in plan["cast"] or not actor.get("vis", True) or actor.get("stone"):
                    continue
                head = (actor["loc"][0], actor["loc"][1], actor["loc"][2] + 4.4)
                rel = tuple(head[i] - pos[i] for i in range(3))
                depth = sum(rel[i] * forward[i] for i in range(3))
                if depth <= 0.1:
                    continue
                x = sum(rel[i] * right[i] for i in range(3)) / (depth * tangent * 9 / 16)
                y = sum(rel[i] * up[i] for i in range(3)) / (depth * tangent)
                if abs(x) > 1 or abs(y) > 1:
                    continue
                vx, vy = pos[0] - head[0], pos[1] - head[1]
                norm = math.hypot(vx, vy) or 1
                yaw = actor["yaw"]
                dot = (-math.sin(yaw) * vx + math.cos(yaw) * vy) / norm
                angle = math.degrees(math.acos(max(-1, min(1, dot))))
                if angle > 70:
                    facing.append({"beat": index, "time": round(start + frame["t"], 2),
                                   "actor": name, "angle": round(angle)})
        cursor += len(beat["text"].split())
        expected_start = beats[-1]["offset"] + beats[-1]["frames"] if beats else 0
        if first != expected_start or end <= first or len(frames) != end - first:
            raise SystemExit(f"Invalid frame count for beat {index}")
        path = clip / "bakes" / f"{index}.json"
        save(scene, str(path))
        cuts = [i for i in range(1, len(frames)) if frames[i]["cut"] != frames[i - 1]["cut"]]
        reveals = [i for i in range(1, len(frames))
                   if any(actor.get("vis", True) != frames[i - 1]["actors"].get(name, {}).get("vis", True)
                          or bool(actor.get("stone")) != bool(frames[i - 1]["actors"].get(name, {}).get("stone"))
                          for name, actor in frames[i]["actors"].items())]
        beats.append({
            "index": index, "offset": first, "frames": len(frames),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "cuts": cuts,
            "reveals": reveals,
        })
    (clip / "manifest.json").write_text(
        json.dumps({"fps": story.FPS, "beats": beats, "silent": timings.get("silent", False)}), encoding="utf-8"
    )
    (clip / "facing-review.json").write_text(json.dumps(facing, indent=2), encoding="utf-8")
    (clip / "motion-review.json").write_text(json.dumps(motion, indent=2), encoding="utf-8")
    print(f"Review prompts: {len(facing)} facing samples, {len(motion)} travel checks.")


def review_ranges(manifest, selection):
    fps = manifest["fps"]
    beats = manifest["beats"]
    entries = [entry.strip() for entry in selection.split(",") if entry.strip()]
    if not 1 <= len(entries) <= 8:
        raise SystemExit("Choose 1–8 review windows, e.g. 1,5@0.8,12@1.5")
    ranges = []
    for entry in entries:
        index, _, seconds = entry.partition("@")
        try:
            number = int(index)
            start = float(seconds or "0")
            if not 1 <= number <= len(beats) or not math.isfinite(start) or start < 0:
                raise ValueError
        except ValueError:
            raise SystemExit(f"Invalid review window: {entry}") from None
        beat = beats[number - 1]
        if start >= beat["frames"] / fps:
            raise SystemExit(f"Review window starts after beat {number}")
        first = math.floor(start * fps) + 1
        last = min(first + 2 * fps - 1, beat["frames"], 10 * fps - beat["offset"])
        ranges.append((beat, first, last))
    if len({(beat["index"], first) for beat, first, _ in ranges}) != len(ranges):
        raise SystemExit("Review windows must start at different frames")
    return ranges


def matrix(clip, stage, renderer_key, selection=""):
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
    width, height, samples = PROFILES[stage]
    ranges = review_ranges(manifest, selection) if stage == "review" else [
        (beat, first, min(first + size - 1, beat["frames"]))
        for beat in beats for first in range(1, beat["frames"] + 1, size)
    ]
    parts = []
    for beat, first, last in ranges:
        identity = (renderer_key, beat["sha256"], stage, width, height, samples,
                    manifest["fps"], first, last)
        parts.append({
            "beat": beat["index"], "first": first, "last": last,
            "key": "town-frames-" + hashlib.sha256(repr(identity).encode()).hexdigest(),
        })
    output(matrix=json.dumps({"include": parts}, separators=(",", ":")),
           fps=manifest["fps"], width=width, height=height, samples=samples,
           stride=1)
    rendered = sum(part["last"] - part["first"] + 1 for part in parts)
    print(f"{stage}: {rendered}/{total} frames, {len(parts)} parts")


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


def review_notes(clip, destination, windows=()):
    plan = json.loads((clip / "plan.json").read_text(encoding="utf-8"))
    motion = json.loads((clip / "motion-review.json").read_text(encoding="utf-8"))
    facing = json.loads((clip / "facing-review.json").read_text(encoding="utf-8"))
    destination.mkdir(parents=True, exist_ok=True)
    lines = ["# Kiểm tra dàn cảnh", ""]
    if windows:
        lines += ["## Thứ tự đoạn trong clip", "", *windows, ""]
    lines += ["## Các beat", "", "| Beat | Lời thoại | Bối cảnh · nhân vật · đạo cụ | Hành động · chủ thể góc máy |",
              "| --- | --- | --- | --- |"]
    for index, beat in enumerate(plan["beats"], 1):
        props = ", ".join(str(p.get("prop", p.get("name", "box"))) for p in beat.get("props", []))
        action = ", ".join(f"{a.get('who', '–')} {a['do']} @{a.get('at', 0)}" for a in beat.get("do", []))
        subjects = dict.fromkeys(str(s.get("on", "–")) for s in beat.get("shots", []))
        stage = " · ".join((beat.get("set", "baseplate"), ", ".join(beat.get("place", {})), props))
        row = [str(index), beat["text"], stage, f"{action} · {', '.join(subjects) or 'auto'}"]
        lines.append("| " + " | ".join(cell.replace("|", r"\|").replace("\n", " ") for cell in row) + " |")
    lines += ["", "## Chỗ cần xem trực tiếp", ""]
    lines += [f"- Beat {item['beat']}: {item['actor']} dịch chuyển dưới 0,25 stud trong beat có lệnh di chuyển."
              for item in motion]
    for (beat, actor) in sorted({(item["beat"], item["actor"]) for item in facing}):
        times = [str(item["time"]) for item in facing if item["beat"] == beat and item["actor"] == actor]
        lines.append(f"- Beat {beat + 1}: xem hướng mặt {actor} ở {' / '.join(times)} giây trên timeline.")
    (destination / "review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def srt_time(seconds):
    whole, millis = divmod(round(seconds * 1000), 1000)
    hours, rest = divmod(whole, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def review_video(clip, chunks, destination, selection):
    manifest = json.loads((clip / "manifest.json").read_text(encoding="utf-8"))
    timings = json.loads((clip / "timings.json").read_text(encoding="utf-8"))
    fps = manifest["fps"]
    names, cues, sound, windows = [], [], [], []
    cursor = 0
    for beat, first, last in review_ranges(manifest, selection):
        index = beat["index"]
        names.append(f"file town-frames-{index}-{first}/frames.mkv")
        start, end = (beat["offset"] + first - 1) / fps, (beat["offset"] + last) / fps
        windows.append(f"- {srt_time(cursor / fps)} — Beat {index + 1}, timeline {start:.2f}–{end:.2f}s")
        sound.append(f"[1:a]apad,atrim=start={start:.8f}:end={end:.8f},asetpts=PTS-STARTPTS[a{len(sound)}]")
        for word_index, (word, timing) in enumerate(zip(timings["words"], timings["times"])):
            word_end = (timings["times"][word_index + 1][0]
                        if word_index + 1 < len(timings["times"]) else timings["duration"])
            lo, hi = max(timing[0], start), min(word_end, end)
            if hi - lo >= 0.001:
                a, b = (srt_time(cursor / fps + t - start) for t in (lo, hi))
                cues.append(f"{len(cues) + 1}\n{a} --> {b}\n{word}\n")
        cursor += last - first + 1
    review_notes(clip, destination, windows)
    playlist = chunks / "review.ffconcat"
    playlist.write_text("\n".join(names) + "\n", encoding="ascii")
    command = ["ffmpeg", "-v", "error", "-f", "concat", "-safe", "1", "-i", str(playlist)]
    has_audio = not manifest.get("silent", False)
    if has_audio:
        command += ["-i", str(clip / "audio" / "vo.wav")]
    if cues:
        subtitles = destination / "review.srt"
        subtitles.write_text("\n".join(cues), encoding="utf-8")
        command += ["-i", str(subtitles)]
    command += ["-map", "0:v", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast"]
    if has_audio:
        inputs = "".join(f"[a{i}]" for i in range(len(sound)))
        filters = ";".join(sound + [f"{inputs}concat=n={len(sound)}:v=0:a=1[voice]"])
        command += ["-filter_complex", filters, "-map", "[voice]", "-c:a", "aac"]
    if cues:
        command += ["-map", f"{2 if has_audio else 1}:s", "-c:s", "mov_text"]
    movie = destination / "town-story-engine-review.mp4"
    subprocess.run(command + ["-t", f"{cursor / fps:.8f}", str(movie)], check=True)
    info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=nb_frames", "-of", "csv=p=0", str(movie)], text=True)
    if int(info.strip()) != cursor:
        raise SystemExit(f"Review clip expected {cursor} frames; got {info.strip()}")


def preview_sheets(clip, beats, destination, selected=None):
    from PIL import Image, ImageDraw

    shots = []
    for index, beat in enumerate(beats, 1):
        cuts = [0, *beat["cuts"], beat["frames"]]
        for start, end in zip(cuts, cuts[1:]):
            offset = beat["offset"]
            numbers = {start + 1, (start + end + 1) // 2, end}
            for mark in beat.get("reveals", []):
                numbers.update(frame for frame in (mark, mark + 1) if start < frame <= end)
            number = len(shots) + 1
            shots.append((index, number, [offset + frame for frame in sorted(numbers)]))
    rows = []
    for index, number, numbers in shots:
        if selected and index not in selected:
            continue
        tiles = {}
        for frame in numbers:
            with Image.open(clip / "frames" / f"{frame:04d}.png") as image:
                fingerprint = hashlib.sha256(image.tobytes()).digest()
                if fingerprint not in tiles:
                    tiles[fingerprint] = (image.resize((144, 256), Image.Resampling.LANCZOS), [])
            tiles[fingerprint][1].append(str(frame))
        tiles = list(tiles.values())
        for column in range(0, len(tiles), 3):
            rows.append((number, tiles[column:column + 3]))
    for page, start in enumerate(range(0, len(rows), 6), 1):
        batch = rows[start:start + 6]
        sheet = Image.new("RGB", (450, len(batch) * 290), "#141922")
        draw = ImageDraw.Draw(sheet)
        for row, (number, tiles) in enumerate(batch):
            for col, (tile, frames) in enumerate(tiles):
                x, y = 3 + col * 150, row * 290
                draw.text((x, y), f"Shot {number}", fill="white")
                label = ", ".join(frames)
                draw.text((x, y + 13), label, fill="white")
                sheet.paste(tile, (x, y + 30))
        sheet.save(destination / f"qa-{page:02d}.jpg", quality=92)


def preview_audio(video, sound):
    if not sound:
        return {"status": "no_audio"}
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-map", "0:a:0",
        "-af", "loudnorm=print_format=json", "-f", "null", "-",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, check=True)
    try:
        metrics, _ = json.JSONDecoder().raw_decode(result.stderr[result.stderr.rindex("{"):])
        values = {}
        for output_key, name in (("integrated_lufs", "input_i"), ("true_peak_dbtp", "input_tp"),
                                 ("loudness_range_lu", "input_lra")):
            value = float(metrics[name])
            values[output_key] = value if math.isfinite(value) else None
    except (KeyError, ValueError):
        raise SystemExit("FFmpeg produced no usable preview loudness report") from None
    return {"status": "measured" if values["integrated_lufs"] is not None else "silent", **values}


def verify_video(clip, stage, destination):
    manifest = json.loads((clip / "manifest.json").read_text(encoding="utf-8"))
    fps, beats = manifest["fps"], manifest["beats"]
    width, height, _ = PROFILES[stage]
    expected = sum(beat["frames"] for beat in beats)
    video = clip / "out.mp4"
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
    ]))
    picture = next(stream for stream in info["streams"] if stream["codec_type"] == "video")
    sound = next((stream for stream in info["streams"] if stream["codec_type"] == "audio"), None)
    silent = json.loads((clip / "timings.json").read_text(encoding="utf-8")).get("silent", False)
    if silent and abs(float(picture["duration"]) - expected / fps) > 0.01:
        raise SystemExit("Silent episode duration does not match the baked timeline")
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
        levels = preview_audio(video, sound)
        (destination / "audio-qa.json").write_text(json.dumps(levels, indent=2) + "\n", encoding="utf-8")
        print(f"Preview audio: {json.dumps(levels, separators=(',', ':'))}")
        preview_sheets(clip, beats, destination)
    print(f"Verified {stage}: {width}x{height}, {fps} fps, {expected} frames, " +
          ("H.264 without audio" if silent else "H.264 and AAC"))


if __name__ == "__main__":
    command, folder, *args = sys.argv[1:]
    clip = Path(folder).resolve()
    if command in {"validate", "validate-prepared"}:
        if args not in ([], ["production"]):
            raise SystemExit(f"Usage: qa.py {command} CLIP [production]")
        validate = validate_episode if command == "validate" else validate_prepared
        validate(clip, production=bool(args))
    elif command == "bake":
        bake(clip)
    elif command == "matrix":
        matrix(clip, *args)
    elif command == "frames":
        validate_frames(clip, *map(int, args))
    elif command == "restore":
        restore(clip, Path(args[0]))
    elif command == "notes":
        review_notes(clip, Path(args[0]))
    elif command == "sheets":
        destination = Path(args[0])
        destination.mkdir(parents=True, exist_ok=True)
        manifest = json.loads((clip / "manifest.json").read_text(encoding="utf-8"))
        selected = {int(beat) for beat in args[1].split(",")} if len(args) > 1 else None
        preview_sheets(clip, manifest["beats"], destination, selected)
    elif command == "review":
        review_video(clip, Path(args[0]), Path(args[1]), args[2])
    elif command == "video":
        verify_video(clip, args[0], Path(args[1]))
    else:
        raise SystemExit(f"Unknown QA command: {command}")
