"""Load the supplied narration and preserve Vietnamese caption glyphs on the runner."""

import shutil
import subprocess
import sys
from pathlib import Path


episode = Path(__file__).resolve().parent

if len(sys.argv) == 3 and sys.argv[1] == "--timings":
    clip = Path(sys.argv[2]).resolve()
    target = clip / "audio"
    target.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-v", "error", "-nostdin", "-y", "-i", str(episode / "audio" / "vo_raw.mp3"),
        "-ac", "1", "-ar", "48000", str(target / "vo.wav"),
    ], check=True)
    shutil.copy2(episode / "timings.json", clip / "timings.json")
elif len(sys.argv) == 2:
    post = Path(sys.argv[1]) / "bounce/tools/story_render.py"
    text = post.read_text(encoding="utf-8")
    before = "caps = []"
    style = 'post.STYLES["word"]["fonts"] = [("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", None)]'
    if style not in text:
        if text.count(before) != 1:
            raise SystemExit("The pinned engine's caption entry point changed")
        post.write_text(text.replace(before, f"{style}\n{before}", 1), encoding="utf-8")
else:
    raise SystemExit("Usage: install.py RUNTIME | install.py --timings CLIP")
