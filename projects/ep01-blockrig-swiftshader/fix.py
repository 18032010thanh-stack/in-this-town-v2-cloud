"""Inject local tested Chrome SwiftShader arguments; no changes to optics, characters or lights."""
from pathlib import Path
p=Path('projects/ep01-native-stills/blockrig.sh');s=p.read_text();old='ROBLOX=0 SCALE=.5 npm run stills -- s02@0.28'
new="""# Use native Chromium headless-shell, with SwiftShader ONLY as the host graphics backend.
node --input-type=module -e 'import {ensureBrowser} from "@remotion/renderer";import fs from "node:fs";const s=await ensureBrowser();if(!s.path)throw Error("Native headless-shell path missing");fs.writeFileSync(".browser-bin",s.path);'
real_browser="$(cat .browser-bin)"
wrapper="$PWD/ep01-software-gl"
printf '#!/bin/bash\nexec "%s" "$@" --use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader --disable-dev-shm-usage --disable-breakpad\n' "$real_browser" >"$wrapper"
chmod +x "$wrapper"; printf '%s\n' "$wrapper" > .browser-path
ROBLOX=0 SCALE=.5 npm run stills -- s02@0.28"""
assert s.count(old)==1;p.write_text(s.replace(old,new))
