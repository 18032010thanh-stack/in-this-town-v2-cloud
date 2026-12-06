"""Two sounds the engine library has no sample for: a town car horn and the ice-cream van jingle.

Both are synthesised here (numpy only), so they are ours: no licence, no download, no attribution. 48 kHz mono,
the format audio_tools/mix.py loads (assets/sfx/<name>.wav).

    python episode/make_sfx.py      -> episode/sfx/car_horn.wav, episode/sfx/ice_jingle.wav
"""
import os
import wave

import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")


def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.85
    w = wave.open(os.path.join(OUT, name + ".wav"), "w")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()


def horn():
    dur = 0.55
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1.0, t / 0.012) * np.exp(-t * 3.2)
    # two-tone automotive horn (a major third), slightly detuned for beat and roughness
    x = np.zeros_like(t)
    for f, g in ((392.0, 1.0), (494.0, 0.75), (784.0, 0.22), (988.0, 0.16)):
        x += g * np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 6 * t))
    x *= env
    x += 0.06 * np.random.RandomState(3).randn(len(t)) * env
    return x


def jingle():
    # 8-note ice-cream-van phrase in C major, music-box timbre, played twice
    notes = [(523.25, 0.16), (659.25, 0.16), (783.99, 0.16), (1046.5, 0.26),
             (783.99, 0.16), (659.25, 0.16), (587.33, 0.16), (523.25, 0.34)]
    phrase = 0.0
    for _, d in notes:
        phrase += d
    n = int((phrase * 2 + 0.5) * SR)
    out = np.zeros(n)
    start = 0.0
    for rep in range(2):
        t0 = rep * phrase
        tt = 0.0
        for f, d in notes:
            i = int((t0 + tt) * SR)
            seg = np.arange(int(d * SR)) / SR
            env = np.minimum(1.0, seg / 0.006) * np.exp(-seg * 7.5)
            x = (np.sin(2 * np.pi * f * seg) + 0.35 * np.sin(2 * np.pi * f * 2 * seg)
                 + 0.12 * np.sin(2 * np.pi * f * 3 * seg)) * env
            j = min(i + len(x), n)
            out[i:j] += x[: j - i] * 0.5
            tt += d
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    save("car_horn", horn())
    save("ice_jingle", jingle())
    print("wrote car_horn.wav and ice_jingle.wav to %s" % OUT)