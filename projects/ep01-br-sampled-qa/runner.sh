#!/bin/bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-blockrig-full-proof"
QA="$GITHUB_WORKSPACE/projects/ep01-br-sampled-qa"
UP=fc34e95149f1aa0188ba1cab161a682e400047ba
mkdir "$RUNNER_TEMP/blockrig"; cd "$RUNNER_TEMP/blockrig"; git init -q; git remote add origin https://github.com/dimasma0305/blockrig
git config remote.origin.promisor true;git config remote.origin.partialclonefilter blob:none
git sparse-checkout init --no-cone
printf '%s\n' '/src/' '/package.json' '/package-lock.json' '/scripts/' '/examples/ctf/' '/LICENSE' > .git/info/sparse-checkout
git fetch --quiet --depth=1 --filter=blob:none origin "$UP";git checkout --quiet --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$UP"
npm ci;cd examples/ctf;npm ci
cp -r "$P/source/." src/
cp "$QA/Video.tsx" src/Video.tsx
cp "$QA/Town.ts" src/direction/Town.ts
cp "$P/story.md" docs/story.md
printf '%s\n' '# Audio' 'No narration or music in public picture-only proof.' '## Music' '- s01: none' > docs/audio.md
mkdir -p assets/audio assets/fonts;cp "$P/timing.json" assets/audio/timings.json
for section in kenney textures hdri;do npm run assets -- --only "$section";done
curl -fsSL --retry 3 https://fonts.gstatic.com/s/montserrat/v31/JTUSjIg1_i6t8kCHKm459Wlhyw.woff2 -o assets/fonts/montserrat-exact.woff2
node --input-type=module -e 'import {ensureBrowser} from "@remotion/renderer";import fs from "node:fs";const s=await ensureBrowser();if(!s.path)throw Error("Native headless-shell path missing");fs.writeFileSync(".browser-bin",s.path);'
real_browser="$(cat .browser-bin)";wrapper="$PWD/ep01-software-gl"
printf '#!/bin/bash\nexec "%s" "$@" --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --disable-dev-shm-usage --disable-breakpad\n' "$real_browser" >"$wrapper"
chmod +x "$wrapper";printf '%s\n' "$wrapper" >.browser-path
npm run docs
./node_modules/.bin/tsc --noEmit
# Same explicit cinematic no-face picture-only source, native numeric staging.
# Native collide uses transient 15%-scale diagnostic frames and deletes them;
# DO NOT export a movie or upload those temporary images.
python - <<'PY'
from pathlib import Path
p=Path('../../src/cli/collide.mjs');s=p.read_text()
s=s.replace('const chromiumOptions = { gl: "angle" };','const chromiumOptions = { gl: "swangle" };')
s=s.replace('withStory({ collide: true, roblox, debug: false })','withStory({ collide: true, roblox, debug: false, quality: "cinematic", pictureOnly: true, cinematic: {film:true,review:true} })')
p.write_text(s)
PY
mkdir -p "$GITHUB_WORKSPACE/output"
set +e
node ../../src/cli/collide.mjs --no-roblox --every 90 2>&1 | tee "$RUNNER_TEMP/ep01-native-collide.log"
rc=${PIPESTATUS[0]}
set -e
test -f out/collide.json
test -f out/motion.json
cp out/collide.json out/motion.json "$GITHUB_WORKSPACE/output/"
node --input-type=module -e 'import fs from "node:fs";const a=JSON.parse(fs.readFileSync("out/collide.json"));const m=JSON.parse(fs.readFileSync("out/motion.json"));console.log(JSON.stringify({every:a.every,frames:a.frames,problems:a.problems.length,expected:Math.ceil(7800/a.every),voice:"private lock not injected",scope:"native picture staging numeric sample only",nativeCLIExit:Number(process.argv[1])},null,2))' "$rc" > "$GITHUB_WORKSPACE/output/status.json"
exit "$rc"
