"""Exact author-native s05 geometry inspection, original scene/pose source replay, no frame render."""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text();marker='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]'
assert s.count(marker)==1
prefix=s.split(marker)[0]
diag=r'''
from collections import Counter
out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]
def nearest_vertex_distance(av,bv,A,B):
    # Conservative measured vertex-to-other-evaluated-surface in both directions; not exact edge/edge min.
    ds=[]
    for p in av:
        q,n,i,d=B.find_nearest(p)
        if q is not None:ds.append(d)
    for p in bv:
        q,n,i,d=A.find_nearest(p)
        if q is not None:ds.append(d)
    return min(ds) if ds else None
for f in FR:
    assert 619<=f<=686
    shot=stage(f);assert shot['id']=='s05';bpy.context.view_layer.update()
    actors=[o for o in native_mesh[GR] if o.type=='MESH' and not o.hide_render]
    table=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Family table','Table walnut leg'))],key=lambda o:o.name)
    assert len(table)==5,(f,[o.name for o in table])
    A,ab,av,an=world_geometry(actors)
    P,pb,pv,pn=world_geometry([pillow]);parts=[]
    for o in table:
        B,bb,bv,bn=world_geometry([o]);hits=A.overlap(B);ph=P.overlap(B);cnt=Counter(an[i] for i,j in hits)
        parts.append({'object':o.name,'bounds':bb,'actorTrianglePairs':len(hits),'actorMeshHits':dict(cnt),'pillowTrianglePairs':len(ph),'nearestMeasuredVertexSurface':round(nearest_vertex_distance(av,bv,A,B),6)})
    cloth=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Woven hanging','Sewn linen'))],key=lambda o:o.name)
    soft=[]
    for o in cloth:
        C,cb,cv,cn=world_geometry([o]);hits=A.overlap(C);soft.append({'object':o.name,'actorTrianglePairs':len(hits),'actorMeshHits':dict(Counter(an[i] for i,j in hits))})
    rec=lens_check(f,shot);rec.update({'rig':GR.name,'actorMeshNames':sorted(o.name for o in actors),'actorBounds':ab,'pillowBounds':pb,'actualHardTableParts':parts,'actualSoftClothParts':soft})
    receipts.append(rec);print('S05 ACTUAL',f,'hard',[(p['object'],p['actorTrianglePairs'],p['actorMeshHits']) for p in parts if p['actorTrianglePairs']],'pillow',sum(p['pillowTrianglePairs'] for p in parts),flush=True)
(out/'mesh-diagnostic.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diag,str(source),'exec'))
