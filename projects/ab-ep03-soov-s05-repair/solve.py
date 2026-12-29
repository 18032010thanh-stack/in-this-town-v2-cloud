"""Repair only native original s05 crouch; one globally frozen pose profile, dense evaluated mesh gate.
Original kit/rig/material, camera, table geometry, measured clock and pillow path unchanged."""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text();marker='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]'
assert s.count(marker)==1
prefix=s.split(marker)[0]
old='lean=53+br+22*lower-12*release'
new='lean=S05_LEAN_BASE+br+S05_LEAN_LOWER*lower+S05_LEAN_RELEASE*release'
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
old='(4.12-.42*lower,-1.55,1.65)'
new='(4.12-.42*lower+S05_X_SHIFT,-1.55,1.65)'
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
diag=r'''
from collections import Counter
out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]
def set_profile(p):
    global S05_LEAN_BASE,S05_LEAN_LOWER,S05_LEAN_RELEASE,S05_X_SHIFT
    S05_LEAN_BASE,S05_LEAN_LOWER,S05_LEAN_RELEASE,S05_X_SHIFT=map(float,p)
def nearest_vertex_distance(av,bv,A,B):
    ds=[]
    for p in av:
        q,n,i,d=B.find_nearest(p)
        if q is not None:ds.append(d)
    for p in bv:
        q,n,i,d=A.find_nearest(p)
        if q is not None:ds.append(d)
    return min(ds) if ds else None
def actual_gate(f,shot):
    assert 619<=f<=686 and shot['id']=='s05';bpy.context.view_layer.update()
    actors=[o for o in native_mesh[GR] if o.type=='MESH' and not o.hide_render]
    table=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Family table','Table walnut leg'))],key=lambda o:o.name);assert len(table)==5
    A,ab,av,an=world_geometry(actors);P,pb,pv,pn=world_geometry([pillow]);parts=[]
    for o in table:
        B,bb,bv,bn=world_geometry([o]);hits=A.overlap(B);ph=P.overlap(B);cnt=Counter(an[i] for i,j in hits)
        # Need actual zero triangle intersections. Positive sampled surface clearance additionally
        # protects the native rendered hair against borderline contact; no threshold relaxation.
        gap=0.0 if hits else nearest_vertex_distance(av,bv,A,B)
        parts.append({'object':o.name,'actorTrianglePairs':len(hits),'actorMeshHits':dict(cnt),'pillowTrianglePairs':len(ph),'measuredVertexSurfaceClearance':round(gap,6)})
    floor=[o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
    F,fb,fv,fn=world_geometry(floor)
    feet=[o for o in actors if any(v in o.name for v in ('LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg'))];assert len(feet)==4
    feetBVH,feetBounds,_,_=world_geometry(feet)
    cloth=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Woven hanging','Sewn linen'))],key=lambda o:o.name)
    soft=[]
    for o in cloth:
        C,cb,cv,cn=world_geometry([o]);hits=A.overlap(C);soft.append({'object':o.name,'actorTrianglePairs':len(hits),'actorMeshHits':dict(Counter(an[i] for i,j in hits))})
    rec=lens_check(f,shot);co=dict(rec['contacts'])
    floorZ=fb[1][2];floorHits=len(A.overlap(F));pillowFloorHits=len(P.overlap(F))
    actualCollisions=sum(v['actorTrianglePairs'] for v in parts);pillowCollisions=sum(v['pillowTrianglePairs'] for v in parts)
    hardClearance=min(v['measuredVertexSurfaceClearance'] for v in parts)
    supportGap=feetBounds[0][2]-floorZ;fullGroundGap=ab[0][2]-floorZ
    pillowGap=pb[0][2]-floorZ;active=co['release phase']==0.0
    errors=[]
    if actualCollisions:errors.append('actual hard actor/table triangles')
    if pillowCollisions:errors.append('actual hard pillow/table triangles')
    if hardClearance<.04:errors.append('measured minimum native hard clearance < .04')
    if floorHits or pillowFloorHits:errors.append('actual hard floor intersections')
    if not .005<=supportGap<=.075 or fullGroundGap<.005:errors.append('native actual kneeling boot/shin floor support')
    if any(x['actorTrianglePairs'] for x in soft):errors.append('cloth mesh intersection')
    if abs(pillowGap-co['actual pillow floor gap'])>.002:errors.append('actual pillow floor height source mismatch')
    if active and co['actual mother pillow glove surface gap']>.056:errors.append('native active pillow glove contact exceeds original maximum .056')
    if f==686 and co['actual mother pillow glove surface gap']<.20:errors.append('final deliberate released hand distance')
    if rec['near_hits']:errors.append('native camera near hit')
    rec.update({'profile':[S05_LEAN_BASE,S05_LEAN_LOWER,S05_LEAN_RELEASE,S05_X_SHIFT],'actualHardTableParts':parts,'actualSoftClothParts':soft,'actorBounds':ab,'pillowBounds':pb,'nativeKneelingSupportGap':round(supportGap,6),'actorActualFullGroundGap':round(fullGroundGap,6),'pillowActualFloorGap':round(pillowGap,6),'actorFloorPairs':floorHits,'pillowFloorPairs':pillowFloorHits,'hardMeasuredClearance':hardClearance,'errors':errors})
    return rec
def run_profile(p,frames,stop=True):
    set_profile(p);rows=[]
    for f in frames:
        r=actual_gate(f,stage(f));rows.append(r)
        if r['errors'] and stop:break
    return rows
mode=os.environ.get('EP03_S05_MODE','solve')
if mode=='solve':
    # One set of four constants for the entire shot; no per-frame candidate switch.
    # Start from a lower native chest crouch, then retain measured lower/release easing.
    candidates=[
      [82,12,-4,.35],[84,10,-4,.18],[86,8,-4,0],[88,6,-4,0],[90,5,-3,0],
      [94,4,-2,0],[98,4,-2,0],[86,8,-4,.18],[88,6,-4,.18],[90,5,-3,.18],
      [94,4,-2,.18],[98,4,-2,.18],[86,8,-4,.35],[90,5,-3,.35],[94,4,-2,.35],
      [98,4,-2,.35],[90,6,-2,-.15],[94,4,-2,-.15],[98,4,-2,-.15],
      [102,3,-1,-.15],[94,5,0,-.28],[98,4,0,-.28],[102,3,0,-.28],
      [82,14,-2,.5],[88,8,-2,.5],[94,4,-2,.5],[100,4,-2,.5],[104,3,-1,0]
    ]
    samples=[619,630,650,660,672,680,686];attempts=[];chosen=None
    for p in candidates:
        rows=run_profile(p,samples)
        attempt={'profile':p,'sparse':rows};attempts.append(attempt)
        print('S05 candidate',p,'sparse',[(r['frame'],r['errors']) for r in rows],flush=True)
        if len(rows)==len(samples) and not any(r['errors'] for r in rows):
            dense=run_profile(p,list(range(619,687)));attempt['dense']=dense
            print('S05 candidate dense',len(dense),'last',dense[-1]['frame'],dense[-1]['errors'],flush=True)
            if len(dense)==68 and not any(r['errors'] for r in dense):
                chosen=p
                (out/'dense-mesh-gate.json').write_text(json.dumps(dense,indent=2));break
        (out/'candidate-search.json').write_text(json.dumps(attempts,indent=2))
    (out/'candidate-search.json').write_text(json.dumps(attempts,indent=2))
    if chosen is None:raise RuntimeError('No globally fixed native s05 crouch meets exact physical and grip thresholds; retain HOLD')
    (out/'chosen-profile.json').write_text(json.dumps({'profile':chosen,'scope':'global fixed across all68, exact original table/cam/clock/pillow path, no per-frame switch'},indent=2))
else:
    chosen=json.loads(Path(os.environ['EP03_S05_PROFILE']).read_text())['profile']
    dense=run_profile(chosen,list(range(619,687)))
    (out/'dense-mesh-gate.json').write_text(json.dumps(dense,indent=2))
    assert len(dense)==68 and not any(r['errors'] for r in dense),'Frozen native profile did not pass full exact geometry gate'
    (out/'chosen-profile.json').write_text(json.dumps({'profile':chosen,'scope':'global fixed across all68'},indent=2))
set_profile(chosen)
for f in FR:
    start=time.monotonic();shot=stage(f);rec=actual_gate(f,shot);assert not rec['errors'],rec['errors']
    S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
    rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-start,2),'path':Path(S.render.filepath).name})
    receipts.append(rec);print('REPAIRED NATIVE HQ FRAME',f,rec['sha256'],flush=True);(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diag,str(source),'exec'))
