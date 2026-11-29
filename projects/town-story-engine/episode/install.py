"""Install only the episode additions into the pinned runner checkout."""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
EPISODE = Path(__file__).resolve().parent
PROPS = {
"lake_house": [
9,
6,
3
],
"lake_bridge": [
9,
3.5,
0.6
],
"lake_plank": [
3.4,
1.35,
0.2
],
"lake_boat": [
2.5,
6,
1
],
"lake_clock": [
2.2,
0.5,
6
],
"lake_signal": [
2.2,
0.5,
6
],
"lake_needle": [
0.12,
0.1,
0.7
],
"lake_green": [
1.3,
0.15,
0.84
],
"lake_icecream": [
0.35,
0.35,
0.65
],
"lake_gull": [
1,
1.2,
0.4
],
"lake_lizard": [
1,
0.35,
0.4
],
"lake_lizard_stone": [
1,
0.35,
0.4
],
"lake_fish": [
1,
0.35,
0.4
],
"lake_vest": [
0.8,
0.7,
0.5
],
"lake_bin": [
0.8,
0.7,
0.65
],
"lake_bucket": [
0.8,
0.7,
0.65
],
"lake_line": [
4,
0.1,
0.1
],
"lake_net": [
4,
0.8,
0.1
]
}


def edit(relative, before, after):
    file = ROOT / relative
    original = file.read_text(encoding="utf-8")
    if original.count(before) != 1:
        raise ValueError(f"Expected one integration point in {relative}: {before}")
    file.write_text(original.replace(before, after), encoding="utf-8")


def install():
    renderer = ROOT / "bounce/render"
    shutil.copyfile(EPISODE / "harbor.py", renderer / "setlib/town_harbor.py")
    shutil.copyfile(EPISODE / "town_harbor.json", renderer / "setlib/town_harbor.json")
    propinfo = ROOT / "bounce/core/propinfo.py"
    with propinfo.open("a", encoding="utf-8") as output:
        output.write(f"\nPROPS.update({{name: dict(size=size) for name, size in {PROPS!r}.items()}})\n")
    edit("bounce/render/sets.py", 'r = proplib.build(p["prop"])',
         'if p["prop"].startswith("lake_"):\n'
         '                from setlib.town_harbor import build_prop\n'
         '                r = build_prop(p["prop"])\n'
         '            else:\n'
         '                r = proplib.build(p["prop"])')
    edit("bounce/tools/plan_story.py", "avoid = tuple(set(cast.values()))",
         'avoid = tuple(set(cast.values()) | ({"red", "mia"} if S.set == "town_harbor" else set()))')
    edit("bounce/render/sets.py", "    t.parent = root\n    root.location = (x, y, z)",
         '    if any(ord(char) > 127 for char in txt):\n'
         '        t.data.font = bpy.data.fonts.load("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", check_existing=True)\n'
         '    t.parent = root\n    root.location = (x, y, z)')
    edit("bounce/render/blender_render.py", "def _apply_frame(scn, *_):",
         'stone_material = bsets.mat("petrified slate", "#778486", 0.92)\n'
         'stone_slots = {name: [(slot, slot.material) for ob in rig["collection"].objects '
         'if ob.type == "MESH" for slot in ob.material_slots] for name, rig in rigs.items() '
         'if any(fr["actors"].get(name, {}).get("stone") for fr in frames)}\n\n'
         "def _apply_frame(scn, *_):")
    edit("bounce/render/blender_render.py", "ee = scene.eevee",
         'if SET_NAME == "town_harbor" and QUALITY == "preview":\n'
         '    scene.frame_step = int(os.environ.get("TOWN_PREVIEW_STRIDE", "1"))\n'
         'ee = scene.eevee')
    edit("bounce/render/blender_render.py", '        fn = st.get("face")',
         '        for slot, original in stone_slots.get(name, []):\n'
         '            slot.link = "OBJECT"\n'
         '            slot.material = stone_material if st.get("stone") else original\n'
         '        fn = st.get("face")')
    edit("bounce/tools/story_render.py", "caps = []",
         'if tm.get("silent"):\n'
         '    post.STYLES["word"]["fonts"] = [("/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", None)]\n'
         'caps = []')
    edit("bounce/tools/story_render.py", '# ------------------------------------------------------------------ 4. audio + encode',
         '# ------------------------------------------------------------------ 4. audio + encode\n'
         'if tm.get("silent"):\n'
         '    post.encode(fdir, os.path.join(clip, "out.mp4"), FPS)\n'
         '    sys.exit(0)')
    edit("bounce/tools/story_render.py", 'text = w.strip(\'".,!?;:¿¡\').lower()',
         'text = w.strip(\'".,!?;:¿¡\')\n    text = text if text == "BO" else text.lower()')


def timings(clip):
    words = (clip / "script.txt").read_text(encoding="utf-8").split()
    duration = 150
    bounds = [i * duration / len(words) for i in range(len(words) + 1)]
    (clip / "timings.json").write_text(json.dumps(
        dict(words=words, times=list(zip(bounds, bounds[1:])), duration=duration, silent=True),
        ensure_ascii=False), encoding="utf-8")


if len(sys.argv) == 2:
    install()
else:
    timings(Path(sys.argv[2]))
