#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
TOOL_DIR="${TOWN_TOOLS:-"$PWD/tools"}"
mode="$1"; start="$2"; end="$3"; step="$4"; out="$5"
case "$mode" in probe|draft) scale=33;samples=10;; final) scale=75;samples=28;; *) exit 9;; esac
cd kit
export BLENDER_THREADS="${BLENDER_THREADS:-4}" OMP_NUM_THREADS="${BLENDER_THREADS:-4}" XDG_CACHE_HOME="${RUNNER_TEMP:-/tmp}/town-xdg-cache"
mkdir -p "$XDG_CACHE_HOME"
export LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS="${BLENDER_THREADS}"
"$TOOL_DIR/blender-5.3.1-linux-x64/blender" --gpu-backend opengl -b set.blend --python-exit-code 1 -P film.py -- "$out" "$scale" "$samples" "$start" "$end" "$step" > /tmp/town-render.log 2>&1 || { grep -E 'Traceback|Error|Python:|FATAL|abort|terminate|EGL|GLX|libGL|Assertion|pthread|RENDER DEVICE|BAKED|Signal|what\(\)' /tmp/town-render.log | tail -25 >&2; exit 1; }
grep -E '^RENDER DEVICE|^SAVED' /tmp/town-render.log
python - "$out" "$start" "$end" "$step" <<'PY'
from pathlib import Path
import sys
out=Path(sys.argv[1]);f0,f1,step=map(int,sys.argv[2:])
expected={f'{f:04}.jpg' for f in range(f0,f1+1,step)}
actual={f.name for f in out.glob('*.jpg') if f.stat().st_size>5000}
assert expected==actual,(len(expected),len(actual),list(expected-actual)[:10])
print('Verified exact range',f0,f1,step,len(expected))
PY
