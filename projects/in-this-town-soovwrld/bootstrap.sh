#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
TOOL_DIR="${TOWN_TOOLS:-"$PWD/tools"}"; mkdir -p "$TOOL_DIR"
blender_url=https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz
blender_sha=32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe
kit_url=https://raw.githubusercontent.com/Soovier/soovwrld-ultimate-animation-kit/6421b59570ba16600e6f3c11634ad59cf73e80cb/kit/set.blend
kit_sha=ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2
if [[ ! -f kit/set.blend ]]; then curl -fsSL --retry 4 "$kit_url" -o kit/set.blend; fi
printf '%s  %s\n' "$kit_sha" kit/set.blend | sha256sum --check -
archive="$TOOL_DIR/blender-5.3.1-linux-x64.tar.xz"
if [[ ! -f "$archive" ]]; then curl -fsSL --retry 4 "$blender_url" -o "$archive"; fi
printf '%s  %s\n' "$blender_sha" "$archive" | sha256sum --check -
if [[ ! -x "$TOOL_DIR/blender-5.3.1-linux-x64/blender" ]]; then tar xf "$archive" -C "$TOOL_DIR"; fi
"$TOOL_DIR/blender-5.3.1-linux-x64/blender" -v | head -1
