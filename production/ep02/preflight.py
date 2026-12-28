from pathlib import Path
import json,subprocess,hashlib
a=Path('upstream/blockrig');b=Path('upstream/soov'); pins=[(a,'fc34e95149f1aa0188ba1cab161a682e400047ba'),(b,'6421b59570ba16600e6f3c11634ad59cf73e80cb')]
for p,sha in pins:
 assert subprocess.check_output(['git','-C',str(p),'rev-parse','HEAD'],text=True).strip()==sha
for p in [a/'examples/ctf/AGENTS.md',a/'examples/template/AGENTS.md',a/'examples/ctf/src/world/World.ts',a/'examples/ctf/src/cast/characters.ts',b/'SKILL.md',b/'LICENSE-ASSETS.md']:
 assert p.is_file() and p.stat().st_size>450
m=json.loads((a/'examples/ctf/assets/manifest.json').read_text());assert len(m['kenney'])==6 and len(m['textures'])==3 and len(m['hdri'])==2
assert not set(m).intersection({'music','audio','sfx','tracks'})
blend=b/'kit/set.blend'
assert hashlib.sha256(blend.read_bytes()).hexdigest()=='ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2'
print('PASS · two immutable upstream pins; authored character and city source present; 6 CC0 kits / 2 skies / 3 textures; original 21 MB SoovWrld world digest exact. Preflight only, not image QA.')
