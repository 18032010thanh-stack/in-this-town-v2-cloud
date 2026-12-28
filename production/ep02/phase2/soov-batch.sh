#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
curl --fail --location --retry 2 https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
cp "$P/stage.json" .
python "$P/make_ball.py" ball-panels.png
cp "$P/ep02_production.py" .
F="$(python -c 'import json,sys; a=json.load(open("stage.json")); k=int(sys.argv[1]); print(",".join(str(x["proof24"]) for x in a[k*5:(k+1)*5] if x["id"] in {"01c","04a","04b","05a","05b","07c","07d"}))' "$1")"
echo "Proof set: $F"
EP02_MODE=stills "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 25 8 list "$F"
cd "$O"; EXPECT="$(echo "$F" | awk -F, '{print NF}')"; test "$(find . -name '*.jpg'|wc -l)" = "$EXPECT"; sha256sum *.jpg > SHA256SUMS
