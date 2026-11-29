"""Check the engine's own segment timing and export Actions deliverables."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


def load_story(clip):
    spec = importlib.util.spec_from_file_location("story", clip / "story.py")
    story = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(story)
    return story


def frame_count(story, index):
    _, start, stop, _, _ = story.SEGMENTS[index]
    first, end = story.frames_of(start, stop)
    return end - first


def render_plan(story, stage, existing_parts, resuming):
    jobs = []
    for index in range(len(story.SEGMENTS)):
        count = frame_count(story, index)
        if count < 1:
            raise SystemExit(f"Segment {index} has no frames")
        size = count if stage == "preview" else 16
        for first in range(1, count + 1, size):
            if f"town-story-engine-beat-{index}-{first}" in existing_parts:
                continue
            last = min(first + size - 1, count)
            batch = 4 if resuming else size
            for start in range(first, last + 1, batch):
                jobs.append(dict(segment=index, first=start, last=min(start + batch - 1, last)))
    return dict(include=jobs)


def segment_frames(clip, story, index, frame_range):
    first, last = map(int, frame_range) if frame_range else (1, frame_count(story, index))
    segment = clip / "segs" / str(index)
    if not (segment / "bake.json").is_file():
        raise SystemExit(f"Segment {index} is missing the animation bake")
    files = sorted(p.name for p in (segment / "frames").glob("*.png"))
    expected = [f"{i:04d}.png" for i in range(first, last + 1)]
    if files != expected:
        raise SystemExit(f"Segment {index} has missing or unexpected frames: {len(files)}/{len(expected)}")
    print(f"Verified segment {index}: {len(files)} frames")


def verify_video(clip, story, stage, destination):
    width, height = (540, 960) if stage == "preview" else (1080, 1920)
    expected = story.frames_of(0, story.SEGMENTS[-1][2])[1]
    video = clip / "out.mp4"
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)
    ]))
    picture = next(stream for stream in info["streams"] if stream["codec_type"] == "video")
    sound = next(stream for stream in info["streams"] if stream["codec_type"] == "audio")
    actual = (picture["width"], picture["height"], picture["avg_frame_rate"], int(picture["nb_frames"]))
    if actual != (width, height, f"{story.FPS}/1", expected):
        raise SystemExit(f"Unexpected video specification: {actual}, expected {expected} frames")
    if picture["codec_name"] != "h264" or sound["codec_name"] != "aac":
        raise SystemExit("Expected H.264 video with AAC audio")
    if abs(float(sound["duration"]) - expected / story.FPS) > 0.1:
        raise SystemExit("Audio duration does not match the animation timeline")

    destination.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(video, destination / f"town-story-engine-demo-{stage}.mp4")
    (destination / "ffprobe.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    for sheet in clip.glob("sheet_*.jpg"):
        shutil.copy2(sheet, destination)
    print(f"Verified {stage}: {width}x{height}, {story.FPS} fps, {expected} frames, H.264 and AAC")


command, folder, *args = sys.argv[1:]
clip = Path(folder).resolve()
story = load_story(clip)
indices = list(range(len(story.SEGMENTS)))
if command == "plan":
    existing = set(json.loads(os.environ.get("TOWN_EXISTING_PARTS", "[]")))
    plan = render_plan(story, args[0], existing, bool(os.environ.get("RESUME_RUN")))
    print(f"matrix={json.dumps(plan, separators=(',', ':'))}")
    print(f"has-parts={'true' if plan['include'] else 'false'}")
elif command == "indices":
    print(*indices)
elif command == "segment":
    segment_frames(clip, story, int(args[0]), args[1:])
elif command == "video":
    verify_video(clip, story, args[0], Path(args[1]))
else:
    raise SystemExit(f"Unknown QA command: {command}")
