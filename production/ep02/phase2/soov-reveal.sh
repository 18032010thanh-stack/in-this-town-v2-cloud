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
F="2687,2691,2761,2787"
EP02_MODE=bakeqa "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 10 1 list "$F"
python - "$O/bakeqa.json" <<'PYQA'
import json,sys
p=json.load(open(sys.argv[1]));assert p['bad_pose']==0 and p['near_contact_flags']==0
for r in p['rows']:
 if not r['at_proof']:continue
 z=r['reveal'];print('REVEAL',r['frame'],r['shot'],z)
 assert z['slippers_visible'] and len(z['slippers'])==2 and all(v['in_frame'] for v in z['slippers'])
 if r['shot']=='08a':assert not z['owner_head']['in_frame'],'Premature owner face/frame'
 else:assert z['owner_head']['in_frame'] and z['hero_head']['in_frame']
PYQA
EP02_MODE=stills EP02_LABEL_FRAME=1 EP02_BAKED_STILLS=1 "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t 2 --python-exit-code 1 -P ep02_production.py -- "$O" 25 8 list "$F"
(cd "$O"; sha256sum *.jpg > SHA256SUMS; test "$(find . -name '*.jpg'|wc -l)" = 4)
