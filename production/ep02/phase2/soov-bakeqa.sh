#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
curl --fail --location --retry 3 --retry-all-errors https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
cp "$P/stage.json" .
python "$P/make_ball.py" ball-panels.png
cp "$P/ep02_production.py" "$P/ep02_near.py" "$P/ep02_bake_probe.py" .
case "$1" in 0) F="728,729,759,816,817,1899,1961,1966,2040,2041,2078,2112,2113,2210" ;; 1) F="1228,1320,1321,1363,1428,1429,1456,1464,1465,1614,2268,2269,2351,2408,2448,2449,2543" ;; *) exit 3 ;; esac
EP02_MODE=bakeqa "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 10 1 list "$F"
test -s "$O/bakeqa.json"
test "$(find "$O" -name '*.jpg'|wc -l)" = 0
