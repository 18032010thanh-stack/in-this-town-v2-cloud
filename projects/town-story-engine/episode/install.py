"""Install the episode additions into the pinned runner checkout: the three new sets, the episode props,
Vietnamese typography and the narration hook.

    python episode/install.py <runtime>              patch the engine checkout
    python episode/install.py --timings <clip>       synthesise the voice and its word timings
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

EPISODE = Path(__file__).resolve().parent
SETS = ("town_market", "town_alley", "town_lot")
NOTO = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
PROPS = {
    "town_bin": dict(size=(2.5, 2.35, 3.7)),
    "town_bin_gift": dict(size=(2.5, 2.35, 3.7)),
    "town_stall": dict(size=(5.4, 3.2, 3.6)),
    "town_slipper": dict(size=(3.4, 3.0, 0.95)),
    "town_beacon": dict(size=(1.4, 0.85, 5.8)),
    "town_lid": dict(size=(2.66, 0.5, 2.66), hand=True, grip=(0.0, -0.5, -1.45)),
    "town_speaker": dict(size=(3.4, 2.6, 7.0)),
    "town_van": dict(size=(12.0, 4.8, 8.4)),
    "town_car": dict(size=(9.4, 4.4, 3.8)),
    "town_basket": dict(size=(1.9, 1.4, 0.95), hand=True),
    "town_cone": dict(size=(1.6, 1.6, 4.2), hand=True),
}


def edit(root, relative, before, after):
    file = Path(root) / relative
    original = file.read_text(encoding="utf-8")
    if original.count(before) != 1:
        raise ValueError("expected one integration point in %s: %r" % (relative, before))
    file.write_text(original.replace(before, after), encoding="utf-8")


VI_WORDS = [
    # Vietnamese nouns our scripts use, de-accented to match picture_check's ASCII tokens.
    # (The engine vocabulary is English-only, so a Vietnamese line could never trigger PICTURE.)
    dict(words=["dep"], need=["prop:town_slipper"], why="slippers are a prop, not worn geometry"),
    dict(words=["bong"], need=["prop:town_stall", "prop:town_slipper", "prop:town_bin_gift"]),
    dict(words=["thung", "rac"], need=["prop:town_bin", "prop:town_bin_gift"]),
    dict(words=["quai", "vat"], need=["creature:gatekeeper", "creature:turkey", "creature:gatekeepers"]),
    dict(words=["coi"], need=["prop:town_car"]),
    dict(words=["chuong", "den"], need=["prop:town_beacon"]),
    dict(words=["xe"], need=["prop:town_van", "prop:town_car", "prop:town_basket"]),
]
TOKEN = '''def _words(text):
    import unicodedata
    flat = unicodedata.normalize("NFD", text.lower().replace("\u0111", "d"))
    flat = "".join(c for c in flat if not unicodedata.combining(c))
    return [w for w in re.findall(r"[a-z][a-z'\\-]*", flat)]'''


def install_vocabulary(root):
    """Teach the picture check Vietnamese: de-accent the line, and know our props."""
    check = Path(root) / "bounce/tools/picture_check.py"
    source = check.read_text(encoding="utf-8")
    old = '''def _words(text):
    return [w for w in re.findall(r"[a-z][a-z'\\-]*", text.lower())]'''
    if old in source:
        check.write_text(source.replace(old, TOKEN), encoding="utf-8")
    vocab = Path(root) / "bounce/core/picture_words.json"
    data = json.loads(vocab.read_text(encoding="utf-8"))
    have = {tuple(e.get("words", [])) for e in data["entries"]}
    for entry in VI_WORDS:
        entry.pop("why", None)
        if tuple(entry["words"]) not in have:
            data["entries"].append(entry)
    vocab.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def install_assets(root):
    """Expression faces (the shipped folder is empty) and the sounds the library lacks."""
    for name in ("faces", "sfx"):
        source = EPISODE / name
        target = Path(root) / "assets" / ("generated/faces" if name == "faces" else "sfx")
        target.mkdir(parents=True, exist_ok=True)
        for pattern in ("*.png",) if name == "faces" else ("*.wav",):
            for f in sorted(source.glob(pattern)):
                shutil.copyfile(f, target / f.name)


def install(root):
    renderer = Path(root) / "bounce/render"
    for name in SETS:
        shutil.copyfile(EPISODE / (name + ".py"), renderer / "setlib" / (name + ".py"))
        shutil.copyfile(EPISODE / (name + ".json"), renderer / "setlib" / (name + ".json"))
    shutil.copyfile(EPISODE / "town_props.py", renderer / "setlib" / "town_props.py")
    with (Path(root) / "bounce/core/propinfo.py").open("a", encoding="utf-8") as output:
        output.write("\nPROPS.update(%r)\n" % PROPS)
    edit(root, "bounce/render/sets.py", 'r = proplib.build(p["prop"])',
         'if str(p["prop"]).startswith("town_"):\n'
         '                from setlib.town_props import build_prop\n'
         '                r = build_prop(p["prop"])\n'
         '            else:\n'
         '                r = proplib.build(p["prop"])')
    edit(root, "bounce/render/proplib.py", "def build(name, parent=None):",
         'def build(name, parent=None):\n'
         '    if str(name).startswith("town_"):\n'
         '        from setlib.town_props import build_prop\n'
         '        return build_prop(name, parent)')
    edit(root, "bounce/tools/post.py",
         'WORD_FONTS = [(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"), (700, 100))] + TITLE_FONTS',
         'WORD_FONTS = [("%s", None)] + [(os.path.join(ROOT, "assets", "fonts", "Fredoka-var.ttf"), (700, 100))] + TITLE_FONTS' % NOTO)
    edit(root, "bounce/render/sets_school.py", "for path in (", 'for path in ("%s", ' % NOTO)
    install_vocabulary(root)
    install_assets(root)


def timings(clip, episode=EPISODE):
    clip = Path(clip)
    run = subprocess.run([sys.executable, str(episode / "narrate.py"), str(clip)],
                         capture_output=True, text=True)
    if run.returncode:
        tail = (run.stdout + "\n" + run.stderr)[-4000:]
        print(tail)
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as out:
                out.write("### Narration failed\n```\n%s\n```\n" % tail)
        raise SystemExit("narration failed with exit code %d" % run.returncode)
    timing = json.loads((clip / "timings.json").read_text(encoding="utf-8"))
    script = (clip / "script.txt").read_text(encoding="utf-8").split()
    if len(timing["words"]) != len(script):
        raise SystemExit("narration produced %d words for a %d word script" % (len(timing["words"]), len(script)))


if __name__ == "__main__":
    if sys.argv[1] == "--timings":
        timings(sys.argv[2])
    else:
        install(sys.argv[1])