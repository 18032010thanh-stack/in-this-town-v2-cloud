"""Draw the expression set the renderer looks for in assets/generated/faces/<name>.png.

The engine swaps the head texture per expression (bounce/render/blender_render.py face_image), but the shipped
folder was empty, so every character kept one frozen neutral face. These are our own drawings in the same
256x256 white-background layout as assets/avatars_classic/<name>/face.png.

    python episode/make_faces.py           -> episode/faces/*.png
"""
import math
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces")
S = 256
K = (0, 0, 0, 255)
W = (255, 255, 255, 255)


def blank():
    im = Image.new("RGB", (S, S), (255, 255, 255))
    return im, ImageDraw.Draw(im)


def eye(d, cx, kind):
    # kind: open | wide | narrow | closed | happy | look | x
    cy = 106
    if kind == "closed":
        d.arc([cx - 13, cy - 8, cx + 13, cy + 12], 200, 340, fill=K, width=7)
        return
    if kind == "happy":
        d.arc([cx - 14, cy - 4, cx + 14, cy + 16], 200, 340, fill=K, width=7)
        return
    if kind == "x":
        d.line([cx - 12, cy - 12, cx + 12, cy + 12], fill=K, width=7)
        d.line([cx - 12, cy + 12, cx + 12, cy - 12], fill=K, width=7)
        return
    if kind == "wide":
        d.ellipse([cx - 15, cy - 26, cx + 15, cy + 22], fill=K)
        d.ellipse([cx - 6, cy - 18, cx - 1, cy - 12], fill=W)
        return
    if kind == "narrow":
        d.rectangle([cx - 14, cy - 3, cx + 14, cy + 9], fill=K)
        return
    rx, ry = 13, 20
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=K)
    hx = cx + (7 if kind == "look" else -2)
    d.ellipse([hx - 4, cy - 12, hx + 3, cy - 4], fill=W)


def brow(d, cx, angle):
    a = math.radians(angle)
    sign = 1 if cx < S / 2 else -1
    x0, y0 = cx - 15, 72
    x1, y1 = cx + 15, 72 - math.sin(a) * 12 * sign
    d.line([x0, y0, x1, y1], fill=K, width=6)


def mouth(d, kind):
    if kind == "smile":
        d.arc([78, 138, 178, 196], 20, 160, fill=K, width=10)
    elif kind == "bigsmile":
        d.chord([70, 132, 186, 208], 0, 180, fill=K)
        d.arc([86, 150, 170, 190], 200, 340, fill=W, width=6)
    elif kind == "flat":
        d.line([100, 166, 156, 166], fill=K, width=9)
    elif kind == "frown":
        d.arc([84, 170, 172, 216], 200, 340, fill=K, width=10)
    elif kind == "o":
        d.ellipse([112, 146, 144, 186], fill=K)
    elif kind == "bigo":
        d.ellipse([104, 140, 152, 202], fill=K)
    elif kind == "scream":
        d.ellipse([100, 136, 156, 214], fill=K)
        d.arc([110, 176, 146, 196], 200, 340, fill=(190, 60, 70, 255), width=8)
    elif kind == "smirk":
        d.line([96, 170, 150, 160, 162, 152], fill=K, width=9, joint="curve")
    elif kind == "wavy":
        d.line([(96, 172), (112, 162), (128, 172), (144, 162), (160, 172)], fill=K, width=8, joint="curve")
    elif kind == "grit":
        d.rectangle([104, 158, 152, 180], outline=K, width=7)
        d.line([128, 158, 128, 180], fill=K, width=5)
    elif kind == "tiny":
        d.line([118, 168, 138, 168], fill=K, width=8)


FACES = [
    ("neutral", "open", 0, "smile"),
    ("happy", "happy", 0, "smile"),
    ("joy", "happy", 0, "bigsmile"),
    ("grin", "open", 0, "bigsmile"),
    ("talk", "open", 0, "o"),
    ("shock", "wide", 0, "o"),
    ("worried", "open", -14, "wavy"),
    ("sad", "closed", -18, "frown"),
    ("angry", "narrow", 18, "frown"),
    ("furious", "narrow", 24, "grit"),
    ("smug", "narrow", 0, "smirk"),
    ("sus", "look", 0, "flat"),
    ("cry", "closed", -20, "wavy"),
    ("scream", "x", 0, "scream"),
    ("terror", "wide", 0, "tiny"),
    ("pain", "x", 0, "grit"),
    ("blank", "open", 0, "flat"),
    ("love", "happy", 0, "smile"),
    ("sob", "closed", -22, "bigo"),
    ("teary", "open", -8, "wavy"),
    ("blushing", "happy", 0, "smile"),
]


def draw(name, eyes, brow_angle, mouth_kind):
    im, d = blank()
    eye(d, 88, eyes)
    eye(d, 168, eyes)
    if brow_angle:
        brow(d, 88, brow_angle)
        brow(d, 168, -brow_angle)
    mouth(d, mouth_kind)
    if name == "blushing":
        d.ellipse([58, 128, 96, 150], fill=(250, 170, 170, 255))
        d.ellipse([160, 128, 198, 150], fill=(250, 170, 170, 255))
    if name in ("cry", "sob", "teary"):
        d.ellipse([80, 126, 92, 150], fill=(120, 190, 250, 255))
        d.ellipse([164, 126, 176, 150], fill=(120, 190, 250, 255))
    if name == "love":
        for cx in (88, 168):
            d.ellipse([cx - 14, 96, cx + 14, 124], fill=(220, 60, 90, 255))
            d.ellipse([cx - 8, 90, cx + 2, 102], fill=(220, 60, 90, 255))
            d.ellipse([cx - 2, 90, cx + 8, 102], fill=(220, 60, 90, 255))
    im.save(os.path.join(OUT, name + ".png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, eyes, ang, mo in FACES:
        draw(name, eyes, ang, mo)
    print("wrote %d faces to %s" % (len(FACES), OUT))