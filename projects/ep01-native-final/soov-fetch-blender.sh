#!/bin/bash
# Only exact original observed public Blender archive, no replacement version.
set -euo pipefail
dest="${1:?archive destination}";mkdir -p "$(dirname "$dest")"
SHA=32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe
is_exact(){ [[ -f "$1" ]] && echo "$SHA  $1" | sha256sum --check --status -; }
if is_exact "$dest";then echo "Exact pinned Blender archive already restored: $SHA";exit 0;fi
rm -f "$dest.partial"
# Blender Foundation official mirror service and official mirror list.
# https://projects.blender.org/infrastructure/mirror/wiki
for base in https://download.blender.org https://mirror.blender.org https://mirror.clarkson.edu/blender https://plug-mirror.rcac.purdue.edu/blender;do
  echo "Attempting authorized original archive: $base"
  if curl -fLsS --retry 2 --retry-all-errors --retry-delay 5 --connect-timeout 30 "$base/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz" -o "$dest.partial" && is_exact "$dest.partial";then
    mv "$dest.partial" "$dest";echo "Exact original Blender archive verified: $SHA";exit 0
  fi
  rm -f "$dest.partial"
done
echo "Pinned official archive unavailable or failed SHA; do not substitute Blender" >&2
exit 1
