#!/usr/bin/env bash
set -eu -o pipefail
P="$GITHUB_WORKSPACE/projects/ep01-native-stills"
UP=fc34e95149f1aa0188ba1cab161a682e400047ba
mkdir "$RUNNER_TEMP/blockrig"; cd "$RUNNER_TEMP/blockrig"; git init -q; git remote add origin https://github.com/dimasma0305/blockrig
# Do not fetch upstream recordings / demos. Get only the MIT code, package locks and example text sources.
git config remote.origin.promisor true; git config remote.origin.partialclonefilter blob:none
git sparse-checkout init --no-cone
printf '%s\n' '/src/' '/package.json' '/package-lock.json' '/scripts/' '/examples/ctf/' '/LICENSE' > .git/info/sparse-checkout
git fetch --quiet --depth=1 --filter=blob:none origin "$UP"; git checkout --quiet --detach FETCH_HEAD
test "$(git rev-parse HEAD)" = "$UP"; npm ci; cd examples/ctf; npm ci
(cd ../.. && git apply --directory=examples/ctf "$P/ep01.diff")
cp "$P/proof-fixture.md" docs/story.md
printf '%s\n' '# Audio' 'No audio component in this still-only project.' '## Music' '- s01: none' > docs/audio.md
mkdir -p assets/audio; echo '{"placeholder":true,"clips":{},"music":[],"total":0}' > assets/audio/timings.json
for section in kenney textures hdri; do npm run assets -- --only "$section"; done
# The proof needs no captions/voice; the original font init still runs. Use the same font locally.
mkdir -p assets/fonts
curl -fsSL --retry 3 https://fonts.gstatic.com/s/montserrat/v31/JTUSjIg1_i6t8kCHKm459Wlhyw.woff2 -o assets/fonts/montserrat-exact.woff2
cp "$P/Captions.tsx" src/kit/Captions.tsx
npm run docs
ROBLOX=0 SCALE=.5 npm run stills -- s02@0.28
mkdir -p "$GITHUB_WORKSPACE/output"; cp out/stills/s02@0.28.jpg "$GITHUB_WORKSPACE/output/EP01-BlockRig-catalog-unavailable-diagnostic.jpg"
