#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02"; O="$PWD/receipt"; mkdir -p "$O"
curl --fail --location --retry 2 https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
python "$P/make_ball.py" ball-panels.png
cp "$P/soov_still.py" ep02_still.py
"$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" --background set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_still.py -- "$O" 25 8 list 185
