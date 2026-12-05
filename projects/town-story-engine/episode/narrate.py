"""Synthesise the Vietnamese narration and write word timings.

edge-tts reports a WordBoundary per spoken word, which is exact. When the service refuses the connection (it
blocks datacentre addresses) the sentence goes through the free Google Translate voice instead and the words are
timed from the speech itself: the line audio is cut into spoken chunks at its silences, the words are grouped at
their punctuation, and each group is placed on a chunk and shared out by syllables. Local runs and the runner
therefore take exactly the same path.

    python narrate.py <clip_dir>        -> <clip_dir>/audio/vo.wav and timings.json
"""
import asyncio
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import numpy as np

VOICES = ("vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural")
RATE = "+6%"
GAP = 0.16
RATE_HZ = 48000
WORDS_PER_SECOND = 4.6
FASTEST = 1.45


def speak_edge(text, voice, mp3):
    import edge_tts

    bounds = []

    async def run():
        with open(mp3, "wb") as out:
            async for chunk in edge_tts.Communicate(text, voice, rate=RATE).stream():
                if chunk["type"] == "audio":
                    out.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    start = chunk["offset"] / 1e7
                    bounds.append((chunk["text"], start, start + chunk["duration"] / 1e7))

    asyncio.run(run())
    if not bounds or mp3.stat().st_size == 0:
        raise RuntimeError("no audio returned")
    return bounds


HOSTS = ("https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=vi&q=",
         "https://translate.googleapis.com/translate_tts?ie=UTF-8&client=gtx&tl=vi&q=")


def speak_google(text, mp3):
    """The free Google Translate voice: one HTTP GET per short chunk."""
    chunks, chunk = [], ""
    for word in text.split():
        if len(chunk) + len(word) + 1 > 170 and chunk:
            chunks.append(chunk)
            chunk = word
        else:
            chunk = (chunk + " " + word).strip()
    if chunk:
        chunks.append(chunk)
    data = b""
    for piece in chunks:
        error = None
        for host in HOSTS:
            try:
                request = urllib.request.Request(host + urllib.parse.quote(piece),
                                                 headers={"User-Agent": "Mozilla/5.0"})
                got = urllib.request.urlopen(request, timeout=30).read()
                if len(got) < 1200:
                    raise RuntimeError("short reply %d bytes" % len(got))
                data += got
                error = None
                break
            except Exception as problem:
                error = problem
        if error is not None:
            raise RuntimeError(str(error))
    mp3.write_bytes(data)


def pcm(mp3, wav, rate=RATE_HZ):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", str(rate),
                    "-c:a", "pcm_s16le", str(wav)], check=True)
    with wave.open(str(wav), "rb") as f:
        return np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").astype(np.float32) / 32768.0


def trim(samples, rate=RATE_HZ):
    """Drop the silence the service puts before and after a line."""
    if not len(samples):
        return samples
    loud = np.abs(samples) > 0.02
    edges = np.flatnonzero(loud)
    if not len(edges):
        return samples
    pad = int(0.02 * rate)
    return samples[max(0, edges[0] - pad):min(len(samples), edges[-1] + pad)]


def plain(word):
    text = unicodedata.normalize("NFD", word.lower().replace("\u0111", "d").replace("\u0110", "d"))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", text)


def weight(word):
    clean = plain(word) or word
    return max(1, len(re.findall(r"[aeiouy]+", clean))) + 0.25 * len(clean)


def speech_chunks(samples, rate=RATE_HZ):
    """Spoken stretches of one line, split where the voice really goes quiet."""
    hop = int(rate * 0.01)
    env = np.sqrt(np.convolve(samples * samples, np.ones(hop * 2) / (hop * 2), "same"))[::hop]
    db = 20 * np.log10(env + 1e-7)
    loud = db > np.percentile(db, 95) - 30
    spans, start = [], None
    for i, on in enumerate(np.append(loud, False)):
        if on and start is None:
            start = i
        elif not on and start is not None:
            spans.append([start * 0.01, i * 0.01])
            start = None
    merged = []
    for span in spans:
        if merged and span[0] - merged[-1][1] < 0.11:
            merged[-1][1] = span[1]
        else:
            merged.append(span)
    return [span for span in merged if span[1] - span[0] > 0.06]


def phrases(tokens):
    groups, current = [], []
    for i, token in enumerate(tokens):
        current.append(i)
        if re.search(r"[.,!?;:\u2014]$", token) or i == len(tokens) - 1:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def place(tokens, chunks, span):
    """Put the punctuation groups on the spoken chunks, then share each chunk out by syllables."""
    groups = phrases(tokens)
    chunks = [list(chunk) for chunk in chunks] or [[0.0, span]]
    while len(chunks) > len(groups):
        gap = int(np.argmin([chunks[i + 1][0] - chunks[i][1] for i in range(len(chunks) - 1)]))
        chunks[gap][1] = chunks[gap + 1][1]
        del chunks[gap + 1]
    count, total = len(chunks), len(groups)
    size = np.array([sum(weight(tokens[i]) for i in group) for group in groups])
    rate = sum(chunk[1] - chunk[0] for chunk in chunks) / size.sum()
    running = np.concatenate([[0.0], np.cumsum(size)])
    best = np.full((count + 1, total + 1), np.inf)
    back = np.zeros((count + 1, total + 1), int)
    best[0, 0] = 0.0
    for m in range(1, count + 1):
        length = chunks[m - 1][1] - chunks[m - 1][0]
        for p in range(m, total - (count - m) + 1):
            for q in range(m - 1, p):
                cost = best[m - 1, q] + abs((running[p] - running[q]) * rate - length)
                if cost < best[m, p]:
                    best[m, p] = cost
                    back[m, p] = q
    times, p = [None] * len(tokens), total
    for m in range(count, 0, -1):
        q = back[m, p]
        indices = [i for group in groups[q:p] for i in group]
        start, end = chunks[m - 1]
        shares = [weight(tokens[i]) for i in indices]
        at = start
        for i, share in zip(indices, shares):
            piece = (end - start) * share / sum(shares)
            times[i] = [at, at + piece]
            at += piece
        p = q
    for i in range(1, len(times)):
        times[i][0] = max(times[i][0], times[i - 1][0] + 0.034)
        times[i][1] = max(times[i][1], times[i][0] + 0.04)
    return times


def build(text, out):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    gap = np.zeros(int(GAP * RATE_HZ), dtype=np.float32)
    pieces, words, times, cursor = [], [], [], 0.0
    engine = "edge"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for index, line in enumerate(lines):
            spoken = line.split()
            bounds, error = None, None
            for attempt in range(4):
                mp3 = tmp / ("s%d.mp3" % index)
                try:
                    if engine == "edge":
                        bounds = speak_edge(line, VOICES[index % len(VOICES)], mp3)
                    else:
                        speak_google(line, mp3)
                    break
                except Exception as problem:
                    error = problem
                    print("line %d attempt %d (%s): %s" % (index + 1, attempt + 1, engine, problem),
                          file=sys.stderr)
                    if engine == "edge":
                        engine = "google"
                    else:
                        asyncio.run(asyncio.sleep(min(12, 1.5 ** attempt)))
            else:
                raise SystemExit("line %d never synthesised: %s" % (index + 1, error))
            wav = tmp / ("s%d.wav" % index)
            data = trim(pcm(mp3, wav, RATE_HZ))
            span = len(data) / RATE_HZ
            if bounds is not None and len(bounds) == len(spoken):
                aligned = [[b[1], b[2]] for b in bounds]
            else:
                aligned = place(spoken, speech_chunks(data), span)
            for word, (start, end) in zip(spoken, aligned):
                start = min(max(0.0, start), span)
                end = min(max(end, start + 0.04), span)
                words.append(word)
                times.append([round(cursor + start, 3), round(cursor + end, 3)])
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
    wanted = len(words) / WORDS_PER_SECOND
    speed = min(FASTEST, max(1.0, duration / wanted))
    if speed > 1.02:
        faster = out / "audio" / "_fast.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "audio" / "vo.wav"),
                        "-filter:a", "atempo=%.4f" % speed, "-ac", "1", "-ar", str(RATE_HZ),
                        "-c:a", "pcm_s16le", str(faster)], check=True)
        faster.replace(out / "audio" / "vo.wav")
        times = [[round(a / speed, 3), round(b / speed, 3)] for a, b in times]
        duration = round(duration / speed, 3)
        (out / "timings.json").write_text(json.dumps(
            dict(words=words, times=times, duration=duration), ensure_ascii=False, indent=0), encoding="utf-8")
    return words, duration, engine


def main(out):
    out = Path(out)
    text = (out / "script.txt").read_text(encoding="utf-8")
    words, duration, engine = build(text, out)
    print(json.dumps({"words": len(words), "duration": duration, "script_words": len(text.split()),
                      "engine": engine}))


if __name__ == "__main__":
    main(sys.argv[1])