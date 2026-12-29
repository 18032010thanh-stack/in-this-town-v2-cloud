#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; M="$PWD/production/ep02/phase3"; O="$PWD/receipt"; mkdir -p "$O"
if ! test -s "$RUNNER_TEMP/blender.tar.xz"; then curl --fail --location --retry 2 --retry-all-errors https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"; fi
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
cp "$P/stage.json" .
python "$P/make_ball.py" ball-panels.png
cp "$M/ep02_soov_hookfix.py" "$P/ep02_near.py" "$P/ep02_bake_probe.py" .
mv ep02_soov_hookfix.py ep02_soov_motion.py
THREADS=$(nproc);echo CPU_THREADS="$THREADS";export EP02_THREADS="$THREADS" EP02_RENDER_AUTH=OWNER_APPROVED_120S_V1
MODE="$1"; FIRST="$2"; LAST="$3"; SHARD="$4"
[[ "$FIRST" =~ ^[0-9]+$ && "$LAST" =~ ^[0-9]+$ && "$SHARD" =~ ^[0-9a-z-]+$ ]]
test "$FIRST" -ge 1 && test "$LAST" -le 2880 && test "$LAST" -ge "$FIRST"
case "$MODE" in
 draft) SCALE=33; SPP=10; STEP=2; test "$((FIRST % 2))" -eq 1; test "$((LAST % 2))" -eq 1 ;;
 final) SCALE=75; SPP=28; STEP=1 ;;
 *) exit 2 ;;
esac
mkdir -p "$O/$SHARD"
EP02_MODE="$MODE" "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t "$THREADS" --python-exit-code 1 -P ep02_soov_motion.py -- "$O/$SHARD" "$SCALE" "$SPP" "$FIRST" "$LAST" "$STEP"
python - "$O/$SHARD" "$MODE" "$FIRST" "$LAST" "$STEP" <<'VERIFY'
import pathlib,sys,json,hashlib
from PIL import Image
d=pathlib.Path(sys.argv[1]);mode=sys.argv[2];a,b,step=map(int,sys.argv[3:])
r=json.load(open(d/'native-motion-qa.json'))
assert r['mode']==mode and (r['scale'],r['samples'])==((33,10) if mode=='draft' else (75,28))
expected=list(range(a,b+1,step));assert [x['frame'] for x in r['rows']]==expected
assert all(not x['flags'] for x in r['rows'])
actual=sorted(int(p.stem) for p in d.glob('*.jpg'));assert actual==expected
for x in r['rows']:
 p=d/f"{x['frame']:04}.jpg";assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
 with Image.open(p) as im:
  assert im.size==((356,633) if mode=='draft' else (810,1440)),im.size
  im.verify()
r['source_commit']=__import__('os').environ['GITHUB_SHA'];r['expected_frames']=expected
(d/'native-motion-qa.json').write_text(json.dumps(r,indent=1))
(d/'SHA256SUMS').write_text(''.join(f"{x['sha256']}  {x['frame']:04}.jpg\n" for x in r['rows']))
print('NATIVE_SHARD_PASS',mode,a,b,len(expected),r['wall_seconds'])
VERIFY
