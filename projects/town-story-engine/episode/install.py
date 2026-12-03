"""Package the episode's CC0 music and bundled sound effects with FFmpeg."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


EPISODE = Path(__file__).resolve().parent
# Echoes of the Past, isaiah658 (CC0).
# https://opengameart.org/content/echoes-of-the-past
MUSIC = "https://opengameart.org/sites/default/files/echoes_of_the_past.wav"
SHA256 = "ec149d7daceb8d0d5f20816ae401d8e04ea8e5960fc558d378c2c27139835292"
CUES = [
    (0.45, "cloth_1.wav", 0.45),
    (2.05, "ui_confirm_0.wav", 0.9),
    (2.11, "hit_soft_0.wav", 0.9),
    (9.0, "door_close_0.wav", 0.32),
    (25.7, "ui_error_0.wav", 0.42),
    (30.8, "ui_confirm_1.wav", 0.36),
    (38.4, "cloth_2.wav", 0.27),
    (42.0, "whoosh_0.wav", 0.32),
    (52.35, "ui_confirm_0.wav", 0.9),
    (58.25, "ui_confirm_2.wav", 0.72),
]


def prepare_audio(clip):
    runtime = clip.parents[2]
    timing = json.loads((EPISODE / "timings.json").read_text(encoding="utf-8"))
    duration = timing["duration"]
    audio = clip / "audio"
    audio.mkdir(parents=True, exist_ok=True)
    music = audio / "echoes_of_the_past.wav"
    subprocess.run(["curl", "--fail", "--silent", "--show-error", "--location", "--retry", "3",
                    "--max-time", "120", "--output", str(music), MUSIC], check=True)
    with music.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != SHA256:
            raise SystemExit("Stock music checksum mismatch")
    command = ["ffmpeg", "-v", "error", "-xerror", "-nostdin", "-y",
               "-stream_loop", "-1", "-i", str(music)]
    common = "aformat=sample_rates=48000:channel_layouts=mono"
    fade = max(0, duration - 1.5)
    filters = [f"[0:a]{common},atrim=duration={duration},volume=0.42,"
               f"afade=t=in:d=0.5,afade=t=out:st={fade}:d=1.5[music]"]
    tracks = ["[music]"]
    for index, (at, name, gain) in enumerate(CUES, 1):
        command += ["-i", str(runtime / "assets/sfx" / name)]
        filters.append(f"[{index}:a]{common},volume={gain},adelay={round(1000 * at)}:all=1[s{index}]")
        tracks.append(f"[s{index}]")
    filters.append(f"{''.join(tracks)}amix=inputs={len(tracks)}:duration=first:normalize=0,"
                   "alimiter=limit=0.89:latency=1[mix]")
    subprocess.run(command + ["-filter_complex", ";".join(filters), "-map", "[mix]", "-t", str(duration),
                              "-c:a", "pcm_s16le", str(audio / "vo.wav")], check=True)
    for name in ("timings.json", "captions.json"):
        shutil.copy2(EPISODE / name, clip / name)


def use_packaged_audio(runtime):
    post = runtime / "bounce/tools/story_render.py"
    source = post.read_text(encoding="utf-8")
    marker = '# Pre-mixed stock audio for this episode.'
    if marker in source:
        return
    start = source.index('subprocess.run([sys.executable, os.path.join(ROOT, "audio_tools", "mix.py")')
    end = source.index("post.sheet", start)
    source = (source[:start] + marker + '\nshutil.copyfile(os.path.join(clip, "audio", "vo.wav"), '
              'os.path.join(clip, "audio", "final_audio.wav"))\n' + source[end:])
    style = 'post.STYLES["word"]["fonts"] = [("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", None)]'
    post.write_text(source.replace("caps = []", style + "\ncaps = []", 1), encoding="utf-8")


if len(sys.argv) == 3 and sys.argv[1] == "--timings":
    prepare_audio(Path(sys.argv[2]).resolve())
elif len(sys.argv) == 2:
    use_packaged_audio(Path(sys.argv[1]).resolve())
else:
    raise SystemExit("Usage: install.py RUNTIME | install.py --timings CLIP")
