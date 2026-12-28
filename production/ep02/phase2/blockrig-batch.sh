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
p=Path('../../src/cli/stills.mjs');s=p.read_text();old='const chromiumOptions = { gl: "angle" };';assert s.count(old)==1;p.write_text(s.replace(old,'const chromiumOptions = { gl: "swangle" };'))
PY
npm ci --no-audit --no-fund
npm run assets
npm run docs
# Only geometry and collision proofs; NO external PaintRig materials or voices.
F="$(node --input-type=module -e "import fs from 'fs';const q=JSON.parse(fs.readFileSync('src/episode/stage.json','utf8'));process.stdout.write(q.slice(Number(process.argv[1])*5,(Number(process.argv[1])+1)*5).map(x=>x.proof60).join(' '))" "$1")"
set +e
LOGS=1 ROBLOX=0 SCALE=.5 PROPS='{"quality":"cinematic","cinematic":{"review":true,"film":true},"collide":true}' node ../../src/cli/stills.mjs --comp EpisodeProof $F | tee "$RUNNER_TEMP/native-qa.log"
status=${PIPESTATUS[0]}
set -e
node --input-type=module -e "import fs from 'fs';const q=JSON.parse(fs.readFileSync('src/episode/stage.json','utf8')).slice(Number(process.argv[1])*5,(Number(process.argv[1])+1)*5);for(const x of q){const n='out/stills/EpisodeProof-'+x.proof60+'.jpg';if(fs.existsSync(n))fs.copyFileSync(n,process.argv[2]+'/'+x.id+'.jpg')}" "$1" "$O"
cd "$O"; if compgen -G "*.jpg" > /dev/null; then sha256sum *.jpg > SHA256SUMS; fi; test "$status" -eq 0; test "$(find . -name '*.jpg'|wc -l)" = 5
