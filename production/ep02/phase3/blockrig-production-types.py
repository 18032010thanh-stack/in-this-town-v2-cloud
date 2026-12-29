"""Compile-only annotations for exact native EP02 adapter; no runtime changes."""
from pathlib import Path
p=Path('src/Video.tsx');s=p.read_text()
a='limb:limb.toArray().map(x=>+x.toFixed(5))';b='limb:limb.toArray().map((x:number)=>+x.toFixed(5))'
assert s.count(a)==1;p.write_text(s.replace(a,b))
p=Path('src/episode/Production.ts');s=p.read_text()
a='Object.entries(a.rig.parts).filter(([k,o])=>k!==j&&o.visible)';b='Object.entries(a.rig.parts as Record<string,THREE.Object3D>).filter(([k,o])=>k!==j&&o.visible)'
assert s.count(a)==1;p.write_text(s.replace(a,b))
