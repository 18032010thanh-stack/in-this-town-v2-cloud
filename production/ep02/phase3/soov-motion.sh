#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; M="$PWD/production/ep02/phase3"; O="$PWD/receipt"; mkdir -p "$O"
if ! test -s "$RUNNER_TEMP/blender.tar.xz"; then curl --fail --location --retry 2 --retry-all-errors https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -o "$RUNNER_TEMP/blender.tar.xz"; fi
echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  $RUNNER_TEMP/blender.tar.xz" | sha256sum -c -
tar xf "$RUNNER_TEMP/blender.tar.xz" -C "$RUNNER_TEMP"
cp -a upstream/soov/kit "$RUNNER_TEMP/ep02-soov"; cd "$RUNNER_TEMP/ep02-soov"
cp "$P/stage.json" .
python "$P/make_ball.py" ball-panels.png
cp "$M/ep02_soov_motion.py" "$P/ep02_near.py" "$P/ep02_bake_probe.py" .
THREADS=$(nproc);echo CPU_THREADS="$THREADS";export EP02_THREADS="$THREADS" EP02_RENDER_AUTH=OWNER_APPROVED_120S_V1
test "$1" = benchmark
for q in draft final; do
  if [ "$q" = draft ]; then SCALE=33; SPP=10; else SCALE=75; SPP=28; fi
  mkdir -p "$O/$q"
  EP02_MODE=benchmark "$RUNNER_TEMP/blender-5.3.1-linux-x64/blender" -b set.blend --gpu-backend opengl -t "$THREADS" --python-exit-code 1 -P ep02_soov_motion.py -- "$O/$q" "$SCALE" "$SPP" list 1899,2761
  (cd "$O/$q"; test "$(find . -name '*.jpg'|wc -l)" = 2; sha256sum *.jpg > SHA256SUMS)
done
