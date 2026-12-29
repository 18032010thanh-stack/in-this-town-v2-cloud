#!/bin/bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-full-proof"; QA="$GITHUB_WORKSPACE/projects/ep01-soov-sampled-qa"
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
cp "$QA/near_episode.py" .
/usr/bin/python3 town_props.py;/usr/bin/python3 make_press.py
mkdir -p "$GITHUB_WORKSPACE/output";export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
FR=$(/usr/bin/python3 - "$1" <<'PY'
import json,sys
j=json.load(open('full-timing.json'));g=int(sys.argv[1]);a=[s for s in j[g*13:(g+1)*13] if s['id'] in {'s01b','s02b','s02d','s03b','s03c','s04','s04c','s05b','s05c','s06','s06b','s07c'}];fr=[]
special={'s07c':[4.55,4.75,4.80,5.30,5.75],'s05c':[.55,2.5,3.70],'s02d':[.33,.38,.70]}
for s in a:
 for p in [.12,.36,.63,.90]:
  fr.append(1+s['frame24']+int(s['seconds']*24*p))
 if s['id']=='s06b':
  for k in range(17):
   lo=0.;hi=1.;q=k/16
   for _ in range(24):
    p=(lo+hi)/2
    if p*p*(3-2*p)<q:lo=p
    else:hi=p
   fr.append(1+s['frame24']+min(int(s['seconds']*24)-1,round(s['seconds']*24*(lo+hi)/2)))
 for t in special.get(s['id'],[]):
  if 0<t<s['seconds']:fr.append(1+s['frame24']+int(t*24))
print(','.join(map(str,sorted(set(fr)))))
PY
)
./blender-5.3.1-linux-x64/blender --gpu-backend opengl -b set.blend -t 4 --python-exit-code 1 -P near_episode.py -- "$GITHUB_WORKSPACE/output" 25 8 list "$FR"|tee "$GITHUB_WORKSPACE/output/qa.log"
test -s "$GITHUB_WORKSPACE/output/sampled-qa.json"
