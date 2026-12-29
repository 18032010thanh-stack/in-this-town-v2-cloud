#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02/phase2"; O="$PWD/receipt"; mkdir -p "$O"
cd upstream/blockrig; npm ci --no-audit --no-fund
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
npm ci --no-audit --no-fund
npm run assets
npm run docs
# Same actual native renderer, no full motion. Only changed compositions produce deliverable pictures.
# Previously visually accepted frames: miniature probe-only still (no image uploaded).
ids_for() {
 node --input-type=module -e 'import fs from "fs"; const q=JSON.parse(fs.readFileSync("src/episode/stage.json","utf8"));const p=Number(process.argv[1]);const prev=new Set(["02a","02b","05c","06a","08a","08b"]);const only=process.argv[2]==="probe";process.stdout.write(q.slice(p*5,(p+1)*5).filter(x=>prev.has(x.id)===only).map(x=>x.proof60).join(" "))' "$1" "$2"
}
PIC="$(ids_for "$1" picture)"; PRB="$(ids_for "$1" probe)"
PROPS='{"quality":"cinematic","cinematic":{"review":true,"film":true},"collide":true}'
: > "$RUNNER_TEMP/native-qa.log"
status=0
runset() {
 local scale="$1"; shift
 test "$#" -gt 0 || return 0
 set +e
 LOGS=1 ROBLOX=0 SCALE="$scale" PROPS="$PROPS" node ../../src/cli/stills.mjs --comp EpisodeProof "$@" | tee -a "$RUNNER_TEMP/native-qa.log"
 local st=${PIPESTATUS[0]}
 set -e
 if [ "$st" -ne 0 ]; then status="$st"; fi
}
runset .5 $PIC
node --input-type=module -e 'import fs from "fs";const q=JSON.parse(fs.readFileSync("src/episode/stage.json","utf8"));const sel=process.argv.slice(2).map(Number);for(const x of q.filter(x=>sel.includes(x.proof60))){let n="out/stills/EpisodeProof-"+x.proof60+".jpg";if(sel.length===1)n="out/stills/EpisodeProof.jpg";if(fs.existsSync(n))fs.copyFileSync(n,process.argv[1]+"/"+x.id+".jpg")}' "$O" $PIC
# Native camera, original full World plus episode colliders, planted rigs and cinematic review on same frame; miniature image diagnostic only.
runset .08 $PRB
(cd "$O"; if compgen -G "*.jpg" > /dev/null; then sha256sum *.jpg > SHA256SUMS; fi)
python - "$RUNNER_TEMP/native-qa.log" "$O" $PIC $PRB <<'PYQA'
from pathlib import Path
import json,sys,re
log=Path(sys.argv[1]).read_text().splitlines();out=Path(sys.argv[2]);expected=set(map(int,sys.argv[3:]))
checks={};cine={}
for line in log:
 for tag,d in [('COLLIDE',checks),('CINE',cine)]:
  m=re.search(r'\b'+tag+r' (\{.*\})$',line)
  if not m:continue
  try:
   x=json.loads(m[1]);f=x['frame']
   if tag=='CINE' or x.get('mounted'):d[f]=x
  except (ValueError,KeyError):continue
receipt={'engine':'native BlockRig','scope':'actual static frame only','author':'fc34e95149f1aa0188ba1cab161a682e400047ba','full_root':'original CTF World plus episode props','expected':sorted(expected),'collide':checks,'cinematic':cine}
(out/'native-qa.json').write_text(json.dumps(receipt,sort_keys=True,indent=2))
print('NATIVE_QA_FRAMES',len(checks),'EXPECTED',len(expected),'CINE',len(cine))
if set(checks)!=expected or any(x.get('colliders',0)<=0 for x in checks.values()):sys.exit(21)
PYQA
cd "$O"; if compgen -G "*.jpg" > /dev/null; then sha256sum *.jpg > SHA256SUMS; fi
test "$status" -eq 0; test "$(find . -name '*.jpg'|wc -l)" = "$(wc -w <<< "$PIC")"
