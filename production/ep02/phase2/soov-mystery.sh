#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
if ! test -s "$RUNNER_TEMP/blender.tar.xz"; then curl --fail --location --retry 2 --retry-all-errors https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"; fi
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
cp "$P/stage.json" .
python "$P/make_ball.py" ball-panels.png
cp "$P/ep02_production.py" "$P/ep02_near.py" "$P/ep02_bake_probe.py" .
test "$1" = 01c; PICK=279
F="$(python -c 'import json,sys; x=next(x for x in json.load(open("stage.json")) if x["id"]==sys.argv[1]);f=set(range(round(x["start"]*24)+1,round(x["end"]*24)+1,4));f.update([round(x["start"]*24)+1,round(x["end"]*24),x["proof24"]]);f.update(map(int,sys.argv[2].split(",")));print(",".join(map(str,sorted(f))))' "$1" "$PICK")"
EP02_MODE=bakeqa "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 10 1 list "145,279,360"
python - "$O/bakeqa.json" <<'PYQA'
import json,sys
x=json.load(open(sys.argv[1]));assert x['bad_pose']==0 and x['near_contact_flags']==0
for r in x['rows']:
 v=r['reveal'];gap=r['prop_contact_baked']['Grandma_Rig:RightHand']['signed_surface_gap'];assert -0.001<=gap<=.015
 assert v['head_parts'] and not v['head_intersections'] and v['ball_inside'] and v['other_body_gap_min']>=.0049,(r['frame'],v)
print('MYSTERY_HEAD_OFFSCREEN_NATIVE',x['sample_count'],'ALL_TANGENT',flush=True)
PYQA
EP02_MODE=stills EP02_LABEL_FRAME=1 EP02_BAKED_STILLS=1 "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 25 8 list "$PICK"
(cd "$O"; sha256sum *.jpg > SHA256SUMS)
EP02_MODE=near "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 10 1 list "$F"
test -s "$O/near.json"
