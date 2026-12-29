"""Fix adaptation's detached combined-layout staging at first native CSM draw.
Original authors' createCascades supports additional root objects before React mount.
Pass the actual detached parent (not its already-parented world child) so its
materials and prop materials receive the same native CSM setup on fresh/reused tabs.
No native lighting values, materials, renderer, post, camera, geometry or pose changed.
"""
from pathlib import Path
p=Path('src/world/World.ts');s=p.read_text()
a='people: THREE.Object3D[] })';b='people: THREE.Object3D[]; stagedRoots?: THREE.Object3D[] })'
assert s.count(a)==1;s=s.replace(a,b)
a='cascades.update(lighting.sun, [root, ...env.people]);';b='cascades.update(lighting.sun, [root, ...env.people, ...(env.stagedRoots ?? [])]);'
assert s.count(a)==1;p.write_text(s.replace(a,b))
p=Path('src/Video.tsx');s=p.read_text()
a='traffic:-1});';b='traffic:-1,stagedRoots:[layoutRoot]});'
assert s.count(a)==1;p.write_text(s.replace(a,b))
