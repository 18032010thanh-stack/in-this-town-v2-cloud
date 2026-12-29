#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
# Native picture measurement and exact silent lossless intermediate need FFmpeg.
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then sudo apt-get update -qq; sudo apt-get install -y --no-install-recommends ffmpeg; fi
cd upstream/blockrig; npm ci --no-audit --no-fund --onnxruntime-node-install=skip
cp -a examples/ctf examples/ep02
cd examples/ep02
patch -s -p1 < "$P/a-public.patch"
python "$P/../phase3/blockrig-detached-root-fix.py"
python "$P/../phase3/blockrig-production-types.py"
python "$P/../phase3/blockrig-hook-motion-fix.py"
python - <<'PY'
from pathlib import Path
# Public QA frame slab contains no private narration, captions, face assets or soundtracks.
out="---\ntitle: EP02 allshot geometry diagnostic\nslug: ep02-geo\nfps: 60\nsize: 1080x1920\n---\n# EP02 geometry\n## Shots\n\n"
for k,d in enumerate((15,14,13,13,16,14,23,12),1):
 out+=f"### s{k:02d} · street\n> QA.\n- captions: QA.\n- action: Static frame inspection.\n- emotion: serious\n- faces: hero=determined\n- weather: clear\n- time: day\n- mood: tense\n- locked: true\n- min: {d}\n\n"
Path('docs/story.md').write_text(out);Path('docs/audio.md').write_text('# Silent diagnostic\nNo narration or tracks')
p=Path('assets/audio');p.mkdir(exist_ok=True);(p/'timings.json').write_text('{"placeholder":true,"clips":{},"music":[],"total":0}')
p=Path('../../src/cli/stills.mjs');s=p.read_text();old='const chromiumOptions = { gl: "angle" };';assert s.count(old)==1;p.write_text(s.replace(old,'const chromiumOptions = { gl: "swangle" };').replace('l.text.slice(0, 400)', 'l.text.slice(0, 12000)'))
PY
npm ci --no-audit --no-fund --onnxruntime-node-install=skip
node --input-type=module -e 'import fs from "node:fs"; import * as ort from "onnxruntime-node"; const p=JSON.parse(fs.readFileSync("node_modules/onnxruntime-node/package.json","utf8")); if(p.version!=="1.30.0")throw Error("ORT pin drift"); const sess=await ort.InferenceSession.create(Uint8Array.from(Buffer.from("CAg6QQoQCgF4EgF5IghJZGVudGl0eRILRVAwMl9DUFVfUUFaDwoBeBIKCggIARIECgIIAWIPCgF5EgoKCAgBEgQKAggBQgIQDQ==","base64")),{executionProviders:["cpu"]});const r=await sess.run({x:new ort.Tensor("float32",new Float32Array([7]),[1])});if(r.y.data[0]!==7)throw Error("CPU runtime failed");console.log("PINNED_ORT_CPU_OK",p.version,r.y.data[0])'
npm run assets
npm run docs
node ../../src/cli/check.mjs # public geometry fixture check only; actual private audio pace exception recorded separately
node node_modules/typescript/bin/tsc --noEmit
cp "$P/../phase3/blockrig-hook-proof.mjs" ./ep02-motion.mjs
node ./ep02-motion.mjs "$O" "$@"
