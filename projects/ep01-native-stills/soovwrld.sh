#!/usr/bin/env bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-native-stills"; K="$RUNNER_TEMP/soov-ep01"; mkdir "$K"; cd "$K"
UP=6421b59570ba16600e6f3c11634ad59cf73e80cb
for f in set.blend film.py fx.py water.py rig.py; do curl -fsSL --retry 3 "https://raw.githubusercontent.com/Soovier/soovwrld-ultimate-animation-kit/$UP/kit/$f" -o "$f"; done
echo 'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2  set.blend' | sha256sum --check -
curl -fsSL --retry 3 'https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz' -o blender.tar.xz
echo '32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  blender.tar.xz' | sha256sum --check -
tar -xf blender.tar.xz
if ! /usr/bin/python3 -c "from PIL import Image" >/dev/null 2>&1; then sudo apt-get -qy update && sudo apt-get -qy install python3-pil fonts-dejavu-core; fi
cp "$P/proof.py" "$P/make_press.py" .; /usr/bin/python3 make_press.py
mkdir -p "$GITHUB_WORKSPACE/output"; export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
./blender-5.3.1-linux-x64/blender --gpu-backend opengl -b set.blend -t 4 --python-exit-code 1 -P proof.py -- "$GITHUB_WORKSPACE/output" 25 8 list 57
/usr/bin/python3 - "$GITHUB_WORKSPACE/output/SoovWrld-EP01-S02.jpg" <<'PY'
from PIL import Image,ImageStat
import sys
im=Image.open(sys.argv[1]); assert im.size==(270,480); mu=ImageStat.Stat(im.convert('L')); assert mu.stddev[0]>15 and 10<mu.mean[0]<235, 'reject blank/clipped shot'
PY
