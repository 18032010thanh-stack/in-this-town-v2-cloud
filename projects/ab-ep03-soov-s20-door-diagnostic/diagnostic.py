"""Native original s20 phase2 geometry-only audit, no images/motion rendering."""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM']);assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text()
mark='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]'
assert s.count(mark)==1
prefix=s.split(mark)[0]
diagnostic=r'''
from collections import Counter
out=Path(OUT);out.mkdir(parents=True,exist_ok=True)
assert FR==list(range(2440,2559)),FR
rows=[]
for f in FR:
    sh=stage(f);assert sh['id']=='s20'
    actor=[o for o in PR.children_recursive if o.type=='MESH' and not o.hide_render]
    shoes=[o for o in shoe_parts if not o.hide_render]
    A,ab,av,an=world_geometry(actor);P,pb,pv,pn=world_geometry(shoes)
    hard=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Rear plaster','Rear timber panel','Door inset','Door threshold','Baseboard','Family table','Table walnut leg'))],key=lambda o:o.name)
    assert sum(o.name.startswith('Rear plaster') for o in hard)==1 and sum(o.name.startswith('Door inset') for o in hard)==1
    parts=[]
    for o in hard:
        B,bb,bv,bn=world_geometry([o]);pairs=A.overlap(B);shoePairs=P.overlap(B)
        # Actual world BVH contact, plus actual maximum-y clearance relative to hard front planes.
        # Mesh occupancy crossing plane is not a claim that a non-overlapping other-x object intersects.
        parts.append({'object':o.name,'bounds':bb,'actorTrianglePairs':len(pairs),'actorMeshHits':dict(Counter(an[i] for i,j in pairs)),'shoeTrianglePairs':len(shoePairs),'shoeMeshHits':dict(Counter(pn[i] for i,j in shoePairs)),'actorFrontPlaneGap':round(bb[0][1]-ab[1][1],6),'shoeFrontPlaneGap':round(bb[0][1]-pb[1][1],6)})
    # Actual local floor pose and receipt: no contact claim by visual overlap alone.
    floor=[o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Tight timber floorboard')]
    F,fb,fv,fn=world_geometry(floor)
    feet=[o for o in actor if 'Foot' in o.name or 'Boot' in o.name]
    assert feet
    _,feetBounds,_,_=world_geometry(feet)
    rec=lens_check(f,sh);rec.update({'actorBounds':ab,'shoeBounds':pb,'hardParts':parts,'actorHardPairs':sum(x['actorTrianglePairs'] for x in parts),'shoeHardPairs':sum(x['shoeTrianglePairs'] for x in parts),'actorFloorPairs':len(A.overlap(F)),'shoeFloorPairs':len(P.overlap(F)),'actorFloorGap':round(ab[0][2]-fb[1][2],6),'feetFloorGap':round(feetBounds[0][2]-fb[1][2],6),'floorZ':fb[1][2],'carryContact':dict(rec['contacts']).get('actual carried cuff to native glove')})
    rows.append(rec)
    print('NATIVE S20 EXIT',f,'actor',rec['actorHardPairs'],'shoe',rec['shoeHardPairs'],'floor',rec['actorFloorPairs'],'y bounds',[round(ab[0][1],4),round(ab[1][1],4)],'feet',rec['feetFloorGap'],flush=True)
    (out/'dense-native-door-diagnostic.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==119
(out/'diagnostic-summary.json').write_text(json.dumps({'scope':'native geometry-only original unmodified source, no still or motion render','count':len(rows),'actorHardCollisionFrames':[r['frame'] for r in rows if r['actorHardPairs']],'shoeHardCollisionFrames':[r['frame'] for r in rows if r['shoeHardPairs']],'actorFloorCollisionFrames':[r['frame'] for r in rows if r['actorFloorPairs']],'maxActorPairs':max(r['actorHardPairs'] for r in rows),'maxShoePairs':max(r['shoeHardPairs'] for r in rows)},indent=2))
'''
exec(compile(prefix+diagnostic,str(source),'exec'))
