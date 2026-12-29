#!/bin/bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-blockrig-full-proof"
QA="$GITHUB_WORKSPACE/projects/ep01-br-critical-qa"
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
# Exact bounded source-current windows, with per-window durable partial receipts.
cp "$QA/critical-cli.mjs" ../../src/cli/critical-ep01.mjs
export EP01_CRITICAL_PLAN="$QA/critical-plan-$1.json"
export EP01_PARTIAL_DIR="$GITHUB_WORKSPACE/output"
mkdir -p "$EP01_PARTIAL_DIR"
cp "$EP01_CRITICAL_PLAN" "$EP01_PARTIAL_DIR/plan.json"
set +e
node ../../src/cli/critical-ep01.mjs --no-roblox --every 1 2>&1 | tee "$RUNNER_TEMP/ep01-critical-native.log"
rc=${PIPESTATUS[0]}
set -e
for f in collide.json motion.json critical-frames.json critical-cue-audit.json;do test -s "out/$f" && cp "out/$f" "$EP01_PARTIAL_DIR/" || true;done
printf '{"nativeCLIExit":%s,"scope":"picture critical temporal samples only, audio owner listening pending"}\n' "$rc" > "$EP01_PARTIAL_DIR/status.json"
exit "$rc"
