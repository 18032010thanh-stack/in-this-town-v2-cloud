#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
cd upstream/blockrig; npm ci --no-audit --no-fund --onnxruntime-node-install=skip
cp -a examples/ctf examples/ep02
cd examples/ep02
patch -s -p1 < "$P/a-public.patch"
python - <<'PY'
from pathlib import Path
# Public QA frame slab contains no private narration, captions, face assets or soundtracks.
out="---\ntitle: EP02 allshot geometry diagnostic\nslug: ep02-geo\nfps: 60\nsize: 1080x1920\n---\n# EP02 geometry\n## Shots\n\n"
for k,d in enumerate((15,14,13,13,16,14,23,12),1):
 out+=f"### s{k:02d} · street\n> QA.\n- captions: QA.\n- action: Static frame inspection.\n- emotion: serious\n- faces: hero=determined\n- weather: clear\n- time: day\n- mood: tense\n- min: {d}\n\n"
Path('docs/story.md').write_text(out);Path('docs/audio.md').write_text('# Silent diagnostic\nNo narration or tracks')
p=Path('assets/audio');p.mkdir(exist_ok=True);(p/'timings.json').write_text('{"placeholder":true,"clips":{},"music":[],"total":0}')
p=Path('../../src/cli/stills.mjs');s=p.read_text();old='const chromiumOptions = { gl: "angle" };';assert s.count(old)==1;p.write_text(s.replace(old,'const chromiumOptions = { gl: "swangle" };').replace('l.text.slice(0, 400)', 'l.text.slice(0, 12000)'))
PY
npm ci --no-audit --no-fund --onnxruntime-node-install=skip
node --input-type=module -e 'import fs from "node:fs"; import * as ort from "onnxruntime-node"; const p=JSON.parse(fs.readFileSync("node_modules/onnxruntime-node/package.json","utf8")); if(p.version!=="1.30.0")throw Error("ORT pin drift"); const sess=await ort.InferenceSession.create(Uint8Array.from(Buffer.from("CAg6QQoQCgF4EgF5IghJZGVudGl0eRILRVAwMl9DUFVfUUFaDwoBeBIKCggIARIECgIIAWIPCgF5EgoKCAgBEgQKAggBQgIQDQ==","base64")),{executionProviders:["cpu"]});const r=await sess.run({x:new ort.Tensor("float32",new Float32Array([7]),[1])});if(r.y.data[0]!==7)throw Error("CPU runtime failed");console.log("PINNED_ORT_CPU_OK",p.version,r.y.data[0])'
npm run assets
npm run docs
# Native targeted corrected contact proof. Diagnostic only first; actual stills only if strict native pass.
case "$1" in
 01c) FR="695"; IDS="01c-695" ;;
 03a) FR="1809 1848 1896"; IDS="03a-1809 03a-1848 03a-1896" ;;
 03b) FR="2270"; IDS="03b-2270" ;;
 05b) FR="3638"; IDS="05b-3638" ;;
 05c) FR="4032"; IDS="05c-4032" ;;
 06b) FR="4745 4913"; IDS="06b-4745 06b-4913" ;;
 07b) FR="5394 5522"; IDS="07b-5394 07b-5522" ;;
 07d) FR="6354"; IDS="07d-6354" ;;
 08a) FR="6480 6714"; IDS="08a-6480 08a-6714" ;;
 slippers) FR="6714 6726 6900 6966"; IDS="08a-6714 08b-6726 08b-6900 08b-6966" ;;
 reveal) FR="6714 6726 6900 6966"; IDS="08a-6714 08b-6726 08b-6900 08b-6966" ;;
 *) exit 3 ;;
esac
PROPS='{"quality":"cinematic","cinematic":{"review":true,"film":true},"collide":true}'
LOGS=1 ROBLOX=0 SCALE=.08 PROPS="$PROPS" node ../../src/cli/stills.mjs --comp EpisodeProof $FR | tee "$RUNNER_TEMP/contact-native.log"
python - "$RUNNER_TEMP/contact-native.log" "$O" $FR <<'PYQA'
from pathlib import Path
import json,sys,re
log=Path(sys.argv[1]).read_text().splitlines();out=Path(sys.argv[2]);expected=set(map(int,sys.argv[3:]));checks={};cine={}
for line in log:
 for tag,d in [('COLLIDE',checks),('CINE',cine)]:
  m=re.search(r'\b'+tag+r' (\{.*\})$',line)
  if not m:continue
  try:
   x=json.loads(m[1]);f=x['frame']
   if tag=='CINE' or x.get('mounted'):d[f]=x
  except (ValueError,KeyError):continue
receipt={'author':'fc34e95149f1aa0188ba1cab161a682e400047ba','scope':'actual corrected frame native full world and analytic sphere triangle contact','expected':sorted(expected),'collide':checks,'cinematic':cine}
(out/'native-qa.json').write_text(json.dumps(receipt,indent=2))
if set(checks)!=expected or any(x.get('colliders',0)<=0 or x.get('issues') for x in checks.values()):sys.exit(21)
PYQA
LOGS=1 ROBLOX=0 SCALE=.5 PROPS="$PROPS" node ../../src/cli/stills.mjs --comp EpisodeProof $FR | tee "$RUNNER_TEMP/contact-picture.log"
node --input-type=module -e 'import fs from "fs";const [out,ids,...f]=process.argv.slice(1);ids.split(" ").forEach((id,i)=>{const n=f.length===1?"out/stills/EpisodeProof.jpg":"out/stills/EpisodeProof-"+f[i]+".jpg";fs.copyFileSync(n,out+"/"+id+".jpg")})' "$O" "$IDS" $FR
cd "$O"; sha256sum *.jpg > SHA256SUMS; test "$(find . -name '*.jpg'|wc -l)" = "$(wc -w <<< "$FR")"
