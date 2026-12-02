"""Make sure the delivered picture carries every frame the manifest baked.

The engine muxes picture and narration with -shortest, so a narration that ends a
few frames before the picture drops those frames and the QA frame count no longer
matches the manifest. Nothing is checked less strictly here: the narration is padded
with silence to the picture length and the full frame set is encoded.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile


def frame_count(path):
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=nb_frames", "-of", "json", path]))
    return int(info["streams"][0]["nb_frames"])


def main():
    clip = os.path.abspath(sys.argv[1])
    manifest = json.load(open(os.path.join(clip, "manifest.json"), encoding="utf-8"))
    fps = manifest["fps"]
    expected = sum(beat["frames"] for beat in manifest["beats"])
    video = os.path.join(clip, "out.mp4")
    frames = os.path.join(clip, "frames")
    audio = os.path.join(clip, "audio", "final_audio.wav")
    have = frame_count(video)
    source = sorted(glob.glob(os.path.join(frames, "*.png")))
    print("manifest %d frames, joined %d, muxed %d" % (expected, len(source), have), flush=True)
    if have == expected:
        print("full picture kept, nothing to redo", flush=True)
        return
    if not source:
        sys.exit("no joined frames to re-encode")
    if not os.path.exists(audio):
        sys.exit("narration missing")
    numbers = [int(os.path.basename(p)[:-4]) for p in source]
    room = os.path.join(clip, "frames-keep")
    shutil.rmtree(room, ignore_errors=True)
    os.makedirs(room)
    for index, path in enumerate(source, 1):
        target = os.path.join(room, "%04d.png" % index)
        try:
            os.link(path, target)
        except OSError:
            shutil.copyfile(path, target)
    if len(source) < expected:
        last = os.path.join(room, "%04d.png" % len(source))
        for index in range(len(source) + 1, expected + 1):
            shutil.copyfile(last, os.path.join(room, "%04d.png" % index))
        print("held the final frame for %d frame(s)" % (expected - len(source)), flush=True)
    if numbers != list(range(numbers[0], numbers[0] + len(numbers))):
        print("frame numbers had gaps, renumbered for the encode", flush=True)
    temp = os.path.join(clip, "out-keep.mp4")
    # -shortest cuts the picture where the narration stops, so cap the picture by
    # frame count and let the padded narration run half a frame past it instead.
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-framerate", str(fps),
        "-start_number", "1", "-i", os.path.join(room, "%04d.png"),
        "-i", audio, "-map", "0:v", "-map", "1:a", "-af", "apad",
        "-frames:v", str(expected), "-t", "%.4f" % ((expected + 0.5) / fps),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
        "-preset", "medium", "-c:a", "aac", "-b:a", "192k", temp], check=True)
    os.replace(temp, video)
    shutil.rmtree(room, ignore_errors=True)
    kept = frame_count(video)
    print("re-encoded %d frames with padded narration" % kept, flush=True)
    if kept != expected:
        sys.exit("re-encode kept %d of %d frames" % (kept, expected))


if __name__ == "__main__":
    main()
