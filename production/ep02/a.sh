#!/usr/bin/env bash
set -euo pipefail
P="$PWD/production/ep02"; O="$PWD/receipt"; mkdir -p "$O"
cd upstream/blockrig; npm ci --no-fund --no-audit
cp -a examples/ctf examples/ep02
cd examples/ep02
patch -s -p1 < "$P/blockrig-picture.patch"
# Public proof-only slate: no private source dialogue; ID and static staging match local s06. No voiced or musical material.
python - <<'PY'
import json,pathlib
p=pathlib.Path('docs/story.md');out="---\ntitle: EP02 isolated still proof\nslug: ep02-proof\nfps: 60\nsize: 1080x1920\n---\n# EP02 still\n\n## Shots\n\n"; 
for k,sec in enumerate((15,14,13,13,16,14,23,12),1):
 out+=f'### s{k:02d} · street\n> Review frame.\n\n- captions: REVIEW FRAME.\n- action: Static continuity review.\n- camera: Protected shot on the actor and grounded ball.\n- emotion: serious\n- faces: hero=determined\n- weather: clear\n- time: day\n- mood: tense\n- min: {sec}\n\n'
p.write_text(out);pathlib.Path('docs/audio.md').write_text('# Silent picture proof\nNo tracks, music or speech.');p=pathlib.Path('assets/audio');p.mkdir(exist_ok=True);(p/'timings.json').write_text('{"placeholder":true,"clips":{},"music":[],"total":0}')
m=json.loads(pathlib.Path('assets/manifest.json').read_text());assert not set(m).intersection({'sfx','audio','music','tracks'})
PY
npm ci --no-fund --no-audit
npm run assets
npm run docs
# Runner has no GPU. Remotion's own swangle maps to --use-gl=angle --use-angle=swiftshader, the verified local driver.
python - <<'GL'
from pathlib import Path
p=Path('../../src/cli/stills.mjs');s=p.read_text();old='const chromiumOptions = { gl: "angle" };';assert s.count(old)==1;p.write_text(s.replace(old,'const chromiumOptions = { gl: "swangle" };'))
GL
# The single-frame script itself doesn't fetch music or voice. Keep the authorised local fallback.
ROBLOX=0 SCALE=.5 PROPS='{"quality":"cinematic","cinematic":{"review":true,"film":true}}' node ../../src/cli/stills.mjs s06@0.12
cp 'out/stills/s06@0.12.jpg' "$O/EP02-BlockRig-s06.jpg"
cp assets/credits.json "$O/BlockRig-credits.json"
