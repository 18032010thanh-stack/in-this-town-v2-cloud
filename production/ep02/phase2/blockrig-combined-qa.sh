#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
cd upstream/blockrig; npm ci --no-audit --no-fund --onnxruntime-node-install=skip
cp -a examples/ctf examples/ep02
cd examples/ep02
patch -s -p1 < "$P/a-public.patch"
python - <<'PYSET'
from pathlib import Path
out="---\ntitle: EP02 collision audit\nslug: ep02-geo\nfps: 60\nsize: 1080x1920\n---\n# EP02 geometry\n## Shots\n\n"
for k,d in enumerate((15,14,13,13,16,14,23,12),1):
 out+=f"### s{k:02d} · street\n> QA.\n- captions: QA.\n- action: Diagnostic only.\n- emotion: serious\n- faces: hero=determined\n- weather: clear\n- time: day\n- mood: tense\n- min: {d}\n\n"
Path('docs/story.md').write_text(out);Path('docs/audio.md').write_text('# Silent geometry diagnostic\nNo narration or music')
p=Path('assets/audio');p.mkdir(exist_ok=True);(p/'timings.json').write_text('{"placeholder":true,"clips":{},"music":[],"total":0}')
p=Path('../../src/cli/collide.mjs');s=p.read_text()
def r(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
r('const chromiumOptions = { gl: "angle" };','const chromiumOptions = { gl: "swangle" };')
r('const inputProps = withStory({ collide: true, roblox, debug: false });','const inputProps = withStory({ collide: true, roblox, debug: false, quality:"cinematic", cinematic:{review:true,film:true} });')
r('const outputDir = fs.mkdtempSync(path.join(os.tmpdir(), "collide-"));','const outputDir = fs.mkdtempSync(path.join(os.tmpdir(), "collide-")); const first=Number(process.env.FIRST),last=Number(process.env.LAST); if(!Number.isSafeInteger(first)||!Number.isSafeInteger(last)||first<0||last>=composition.durationInFrames||first>last||first%every)throw new Error("Invalid shard span");')
r('everyNthFrame: every, imageFormat:','frameRange:[first,last], everyNthFrame: every, imageFormat:')
r('concurrency: Math.max(1, Math.min(4, os.cpus().length >> 1))','concurrency: 2')
r('frames.set(r.frame, r);','if(r.mounted) frames.set(r.frame, r);')
r('const expected=Math.ceil(composition.durationInFrames/every);','const expected=Math.floor((last-first)/every)+1;')
r('f<0 || f>=composition.durationInFrames || f%every','f<first || f>last || f%every')
r('first:0,last:composition.durationInFrames-1,count:','first,last,count:')
r('JSON.stringify({ every, roblox, frames: frames.size, problems: list }, null, 1)','JSON.stringify({ every, roblox, first,last, expected, frames: frames.size, problems: list, contactSamples:[...frames.values()].reduce((a,b)=>a+(b.contact?.length??0),0), collidersMin:Math.min(...[...frames.values()].map(r=>r.colliders||0)), collidersMax:Math.max(...[...frames.values()].map(r=>r.colliders||0)) }, null, 1)')
# Save a compact per-frame evidence receipt with exact physical observations (no raw logs).
r('const review = motionReports([...frames.values()],composition.fps);','fs.mkdirSync("out",{recursive:true}); fs.writeFileSync("out/sampled-contact.json",JSON.stringify([...frames.values()].sort((a,b)=>a.frame-b.frame).map(({frame,shot,mounted,colliders,issues,contact,motion})=>({frame,shot,mounted,colliders,issues,contact,feet:motion?.feet,joints:motion?.joints})),null,1)); const review = motionReports([...frames.values()],composition.fps);')
p.write_text(s)
PYSET
npm ci --no-audit --no-fund --onnxruntime-node-install=skip
node --input-type=module -e 'import fs from "node:fs"; import * as ort from "onnxruntime-node"; const p=JSON.parse(fs.readFileSync("node_modules/onnxruntime-node/package.json","utf8")); if(p.version!=="1.30.0")throw Error("ORT pin drift"); const sess=await ort.InferenceSession.create(Uint8Array.from(Buffer.from("CAg6QQoQCgF4EgF5IghJZGVudGl0eRILRVAwMl9DUFVfUUFaDwoBeBIKCggIARIECgIIAWIPCgF5EgoKCAgBEgQKAggBQgIQDQ==","base64")),{executionProviders:["cpu"]});const r=await sess.run({x:new ort.Tensor("float32",new Float32Array([7]),[1])});if(r.y.data[0]!==7)throw Error("CPU runtime failed");console.log("PINNED_ORT_CPU_OK",p.version,r.y.data[0])'
npm run assets
npm run docs
# One native package/bootstrap and one bundle cache per affected shot, two
# disjoint numeric receipts. No pictures retained; diagnostic only.
run_probe(){
  local label="$1" first="$2" last="$3" every="$4";export FIRST="$first" LAST="$last"
  rm -f out/collide.json out/motion.json out/sampled-contact.json
  set +e
  npm run collide -- --no-roblox --every "$every"
  local status=$?
  set -e
  mkdir -p "$O/$label"
  for f in out/collide.json out/motion.json out/sampled-contact.json; do test -s "$f"; cp "$f" "$O/$label/"; done
  if [ "$status" -gt 1 ]; then exit "$status"; fi
  echo "Native $label diagnostic exit $status; inspect JSON, not a visual gate."
}
case "$1" in
 05b) run_probe range 3570 3659 6; run_probe dense 3595 3625 1;;
 07b) run_probe range 5280 5669 6; run_probe dense 5388 5406 1;;
 07d) run_probe range 6120 6479 6; run_probe dense 6290 6320 1;;
 08a) run_probe range 6480 6719 6; run_probe dense 6585 6615 1;;
 08) run_probe range 6480 7199 6; run_probe dense 6585 6615 1;;
 prop) run_probe kick1 1806 1814 1; run_probe kick2 4742 4750 1; run_probe hold-start 3660 3666 1; run_probe hold-mid 4028 4036 1; run_probe hold-end 4252 4259 1;;
 *) exit 3;;
esac
