#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
curl --fail --location --retry 2 https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
cp "$P/stage.json" .
python "$P/make_ball.py" ball-panels.png
cp "$P/ep02_production.py" "$P/ep02_near.py" .
F="$(python -c 'import json,sys; a=json.load(open("stage.json")); p=int(sys.argv[1]); q=a[p*5:(p+1)*5]; f=set(); [(f.update(range(round(x["start"]*24)+1,round(x["end"]*24)+1,4)),f.update([round(x["start"]*24)+1,round(x["end"]*24),x["proof24"]])) for x in q]; print(",".join(map(str,sorted(f))))' "$1")"
EP02_MODE=near "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 10 1 list "$F"
test -s "$O/near.json"
