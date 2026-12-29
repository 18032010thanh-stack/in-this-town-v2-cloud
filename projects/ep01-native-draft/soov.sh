#!/bin/bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-full-proof"
K="$RUNNER_TEMP/soov-ep01";mkdir "$K";cd "$K"
UP=6421b59570ba16600e6f3c11634ad59cf73e80cb
for f in set.blend film.py fx.py water.py rig.py;do curl -fsSL --retry 3 "https://raw.githubusercontent.com/Soovier/soovwrld-ultimate-animation-kit/$UP/kit/$f" -o "$f";done
echo 'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2  set.blend' | sha256sum --check -
curl -fsSL --retry 3 --retry-all-errors --retry-delay 8 'https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz' -o blender.tar.xz
echo '32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  blender.tar.xz'|sha256sum --check -
tar -xf blender.tar.xz
if ! /usr/bin/python3 -c 'from PIL import Image' >/dev/null 2>&1;then sudo apt-get -qy update && sudo apt-get -qy install python3-pil fonts-dejavu-core;fi
cp "$P/full_town.py" "$P/town_props.py" "$P/make_press.py" .
cp "$P/timing.json" full-timing.json
/usr/bin/python3 town_props.py;/usr/bin/python3 make_press.py
mkdir -p "$GITHUB_WORKSPACE/output";export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1

B="$GITHUB_WORKSPACE/projects/ep01-native-draft"
read A Z COUNT < <(python - "$1" <<'PY'
import sys,json
j=json.load(open('full-timing.json'));q=int(sys.argv[1]);g=j[q*2:(q+1)*2];a=g[0]['frame24']+1;z=g[-1]['end12']*2
print(a,z,len(range(a,z+1,2)))
PY
)
test "$COUNT" -gt 0
O="$GITHUB_WORKSPACE/output";R="$RUNNER_TEMP/ep01-soov-draft-$1.log"
./blender-5.3.1-linux-x64/blender --gpu-backend opengl -b set.blend -t 4 --python-exit-code 1 -P full_town.py -- "$O" 33 10 "$A" "$Z" 2 | tee "$R"
python "$B/receipt.py" "$O" "$R" "$A" "$Z" 2 33 10 "$1"
