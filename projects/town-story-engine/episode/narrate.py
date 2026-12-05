"""Synthesise the Vietnamese narration with edge-tts and write exact word timings.

vo_prep cannot align Vietnamese (no Vietnamese acoustic model), so the narration is built sentence by sentence:
edge-tts reports a WordBoundary per spoken word with its offset inside the sentence, and the sentences are
concatenated with a short silence, which gives exact word times without an aligner.

    python narrate.py <clip_dir>        -> <clip_dir>/audio/voice.wav and timings.json
"""
import asyncio
import json
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import edge_tts
import numpy as np

VOICES = ("vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural")
RATE = "+6%"
GAP = 0.18
RATE_HZ = 48000


async def speak(text, voice, mp3):
    bounds = []
    with open(mp3, "wb") as out:
        async for chunk in edge_tts.Communicate(text, voice, rate=RATE).stream():
            if chunk["type"] == "audio":
                out.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 1e7
                bounds.append((chunk["text"], start, start + chunk["duration"] / 1e7))
    if not bounds or mp3.stat().st_size == 0:
        raise RuntimeError("no audio returned")
    return bounds


def pcm(mp3, wav):
    """Decode to 48 kHz mono float samples."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", str(RATE_HZ),
                    "-c:a", "pcm_s16le", str(wav)], check=True)
    with wave.open(str(wav), "rb") as f:
        assert f.getframerate() == RATE_HZ and f.getnchannels() == 1
        return np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


async def build(text, out):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    gap = np.zeros(int(GAP * RATE_HZ), dtype=np.float32)
    pieces, words, times, cursor = [], [], [], 0.0
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for index, line in enumerate(lines):
            error = None
            for attempt in range(5):
                voice = VOICES[(attempt + index) % len(VOICES)]
                mp3, wav = tmp / f"s{index}.mp3", tmp / f"s{index}.wav"
                try:
                    bounds = await speak(line, voice, mp3)
                    data = pcm(mp3, wav)
                    break
                except Exception as problem:          # a flaky service, not a script problem
                    error = problem
                    print("line %d attempt %d: %s" % (index + 1, attempt + 1, problem), file=sys.stderr)
                    await asyncio.sleep(min(20, 1.6 ** attempt))
            else:
                raise SystemExit("line %d never synthesised: %s" % (index + 1, error))
            span = len(data) / RATE_HZ
            spoken = line.split()
            if len(bounds) != len(spoken):
                print("line %d: %d words, %d boundaries" % (index + 1, len(spoken), len(bounds)), file=sys.stderr)
            last = 0.0
            for i, word in enumerate(spoken):
                if i < len(bounds):
                    start, end = bounds[i][1], bounds[i][2]
                else:
                    start, end = last, span
                start = max(start, last)
                end = min(max(end, start + 0.04), span)
                words.append(word)
                times.append([round(cursor + start, 3), round(cursor + end, 3)])
                last = end
            pieces.append(data)
            pieces.append(gap)
            cursor += span + GAP
    audio = np.concatenate(pieces[:-1]) if pieces else np.zeros(1, dtype=np.float32)
    (out / "audio").mkdir(parents=True, exist_ok=True)
    with wave.open(str(out / "audio" / "vo.wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE_HZ)
        f.writeframes((np.clip(audio, -1.0, 1.0) * 32767).astype("<i2").tobytes())
    duration = round(len(audio) / RATE_HZ, 3)
    (out / "timings.json").write_text(json.dumps(
        dict(words=words, times=times, duration=duration), ensure_ascii=False, indent=0), encoding="utf-8")
    return words, duration


def main(out):
    out = Path(out)
    text = (out / "script.txt").read_text(encoding="utf-8")
    words, duration = asyncio.run(build(text, out))
    print(json.dumps({"words": len(words), "duration": duration, "script_words": len(text.split())}))


if __name__ == "__main__":
    main(sys.argv[1])