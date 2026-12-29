#!/bin/bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-full-proof"
K="$RUNNER_TEMP/soov-ep01";mkdir "$K";cd "$K"
UP=6421b59570ba16600e6f3c11634ad59cf73e80cb
for f in set.blend film.py fx.py water.py rig.py;do curl -fsSL --retry 3 "https://raw.githubusercontent.com/Soovier/soovwrld-ultimate-animation-kit/$UP/kit/$f" -o "$f";done
echo 'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2  set.blend' | sha256sum --check -
ARCHIVE="$GITHUB_WORKSPACE/.render-cache/blender.tar.xz"
bash "$GITHUB_WORKSPACE/projects/ep01-native-final/soov-fetch-blender.sh" "$ARCHIVE"
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $ARCHIVE"|sha256sum --check -
tar -xf "$ARCHIVE"
if ! /usr/bin/python3 -c 'from PIL import Image' >/dev/null 2>&1;then sudo apt-get -qy update && sudo apt-get -qy install python3-pil fonts-dejavu-core;fi
cp "$P/full_town.py" "$P/town_props.py" "$P/make_press.py" .
cp "$P/timing.json" full-timing.json
python "$GITHUB_WORKSPACE/projects/ep01-soov-press-repair-full/apply-soov-press.py" full_town.py town_props.py
# Keep the verified native geometry patch unchanged. Evaluate every planned frame,
# but reuse the three exact HQ proof plates privately; no duplicate rendering.
python - <<'PY_SKIP'
from pathlib import Path
p=Path('full_town.py');s=p.read_text();old="  if os.environ.get('EP01_SOOV_PRESS_PROOF')=='1' and fr not in (1293,1365,1436):continue"
assert s.count(old)==1
p.write_text(s.replace(old,old+"\n  if fr in (1293,1365,1436):continue"))
PY_SKIP
/usr/bin/python3 town_props.py;/usr/bin/python3 make_press.py
mkdir -p "$GITHUB_WORKSPACE/output";export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1


B="$GITHUB_WORKSPACE/projects/ep01-native-final";O="$GITHUB_WORKSPACE/output";R="$RUNNER_TEMP/ep01-soov-final-$1.log"
FR=$(python - "$B/soov-final-plan.json" "$1" <<'PY'
import json,sys
x=json.load(open(sys.argv[1]))[int(sys.argv[2])]['frames'];assert len(x)>0;print(','.join(map(str,x)))
PY
)
./blender-5.3.1-linux-x64/blender --gpu-backend opengl -b set.blend -t 4 --python-exit-code 1 -P full_town.py -- "$O" 75 28 list "$FR" | tee "$R"
python - "$B/soov-final-plan.json" "$1" "$RUNNER_TEMP/soov-press-donor-excluded.json" <<'PY_PLAN'
import json,sys
q=json.load(open(sys.argv[1]));i=int(sys.argv[2]);assert q[i]['id']=='s04b'
q[i]['frames']=[f for f in q[i]['frames'] if f not in (1293,1365,1436)]
json.dump(q,open(sys.argv[3],'w'))
PY_PLAN
python "$B/soov-final-receipt.py" "$O" "$R" "$RUNNER_TEMP/soov-press-donor-excluded.json" "$1" 

read -r A Z < <(python - "$B/soov-final-plan.json" "$1" <<'PY2'
import sys,json
q=json.load(open(sys.argv[1]))[int(sys.argv[2])];assert q['id']=='s04b';print(q['frames'][0],q['frames'][-1])
PY2
)
python "$GITHUB_WORKSPACE/projects/ep01-soov-press-repair-full/verify-press.py" full-donated "$O" "$R" "$A" "$Z"
