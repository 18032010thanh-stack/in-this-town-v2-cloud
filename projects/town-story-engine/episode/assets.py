"""Prepare fixed Poly Haven assets and episode clothing in the cloud runner."""
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

ROOT, OUT = map(Path, sys.argv[1:])
AGENT = "TownStoryAssetFetcher/1.0"


def open_url(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=45)


def fetch(item, dest):
    url = item["url"]
    if urllib.parse.urlsplit(url).hostname != "dl.polyhaven.org":
        raise ValueError("Asset URL is outside the Poly Haven CDN")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.is_file() and hashlib.md5(dest.read_bytes()).hexdigest() == item["md5"]:
        return
    with open_url(url) as source:
        data = source.read()
    if hashlib.md5(data).hexdigest() != item["md5"]:
        raise ValueError(f"Checksum mismatch for {dest.name}")
    dest.write_bytes(data)


def model(name):
    with open_url(f"https://api.polyhaven.com/files/{name}") as response:
        item = json.load(response)["gltf"]["1k"]["gltf"]
    directory = OUT / name
    fetch(item, directory / "scene.gltf")
    for key, dependency in item["include"].items():
        target = (directory / key).resolve()
        if directory.resolve() not in target.parents:
            raise ValueError(f"Asset dependency escapes its directory: {key}")
        fetch(dependency, target)


def clothing():
    exempt = {"santa", "mrsclaus", "pip", "holly", "doctor_suit", "fogg", "lunchlady",
              "doctor", "mayor", "pizza_guy", "principal", "mia", "red"}
    for directory in sorted((ROOT / "assets/avatars_classic").iterdir()):
        name = directory.name
        if not directory.is_dir() or name in exempt:
            continue
        recipe = json.loads((ROOT / "avatars_classic" / (name + ".json")).read_text(encoding="utf-8"))
        original = Image.open(directory / "body.png").convert("RGBA")
        rgb = np.asarray(original, dtype=np.float32)[..., :3]
        hsv = np.array(original.convert("RGB").convert("HSV"))
        # Keep each original skin palette, fabric details and texture UVs.
        skin = np.zeros(hsv.shape[:2], dtype=bool)
        skin_colors = set(recipe["body_colors"].values())
        for color in skin_colors:
            value = tuple(
                int(color[i:i + 2], 16) for i in (1, 3, 5))
            skin |= np.linalg.norm(rgb - value, axis=-1) < 34
        cloth = (~skin) & (hsv[..., 2] > 14)
        shift = {"jax": 33, "nora": 90}.get(name, 46 + sum(name.encode()) % 102)
        hsv[..., 0][cloth] = (hsv[..., 0][cloth].astype(np.int16) + shift) % 256
        hsv[..., 1][cloth] = (hsv[..., 1][cloth] * 0.72).astype(np.uint8)
        neutral = cloth & (hsv[..., 1] < 28)
        hsv[..., 0][neutral] = shift
        hsv[..., 1][neutral] = 29
        result = Image.fromarray(hsv, "HSV").convert("RGBA")
        result.putalpha(original.getchannel("A"))
        result = Image.composite(result, original, Image.fromarray(cloth))
        dest = OUT / "clothes" / f"{name}.png"
        dest.parent.mkdir(parents=True, exist_ok=True)
        result.save(dest)


if __name__ == "__main__":
    clothing()
    for name in ("pine_sapling_small", "boulder_01"):
        model(name)
    with open_url("https://api.polyhaven.com/files/lakeside") as response:
        fetch(json.load(response)["hdri"]["1k"]["hdr"], OUT / "lakeside.hdr")
