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
old="if action=='pillow':cp=V((5.8,-6.0,2.2));tg=V((2.85,-1.55,1.0));lens=24"
new="if action=='pillow':cp=V(S05_CAM_POS);tg=V(S05_CAM_TARGET);lens=S05_CAM_LENS"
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

from bpy_extras.object_utils import world_to_camera_view
POSE=[86,8,-4,0]
def set_cam(p):
    global S05_CAM_POS,S05_CAM_TARGET,S05_CAM_LENS
    S05_CAM_POS,S05_CAM_TARGET,S05_CAM_LENS=p[:3],p[3:6],p[6]
    set_profile(POSE)
def camera_gate(f,shot):
    bpy.context.view_layer.update();eye=CAM.matrix_world.translation.copy()
    blocked=scene_ray_test()
    rr=CAM.matrix_world.to_quaternion()@V((1,0,0));uu=CAM.matrix_world.to_quaternion()@V((0,1,0))
    glove=next(iter(glove_group(GR,'R')));face=bpy.data.objects['Grandma face decal']
    def ndc(q):
        pp=world_to_camera_view(S,CAM,q);return [float(pp.x),float(pp.y),float(pp.z)]
    def inside(v,margin=.025):
        return v[2]>0 and margin<v[0]<1-margin and margin<v[1]<1-margin
    def surface_samples(ob,off):
        c=native_center(ob);view=(eye-c).normalized();samples=[]
        for dx,dy in off:
            q=mesh_point(ob,c+view*2+rr*dx+uu*dy);p=ndc(q)
            samples.append({'xy':p[:2],'visible':inside(p) and not blocked(eye,q,{ob})})
        return samples
    # These are actual native closest surface samples viewed from the actual camera, not joint/bbox proxies.
    glovepts=surface_samples(glove,[(0,0),(.19,0),(-.19,0),(0,.15),(0,-.15),(.12,.12),(-.12,-.12)])
    pillowpts=surface_samples(pillow,[(0,0),(.60,0),(-.60,0),(0,.20),(0,-.20),(.40,.16),(-.40,-.16)])
    facepts=surface_samples(face,[(0,0),(.12,0),(-.12,0)])
    goal=mesh_point(pillow,pillow.location+V((1.3,0,.34)));_,gp,gn=hand_surface_detail(GR,'R',goal);contact=mesh_point(pillow,gp)
    contact_xy=ndc((gp+contact)/2);contact_open=inside(contact_xy) and not blocked(eye,(gp+contact)/2,{glove,pillow})
    hand_visible=sum(r['visible'] for r in glovepts);pil_visible=sum(r['visible'] for r in pillowpts);face_visible=sum(r['visible'] for r in facepts)
    _,pb,pv,_=world_geometry([pillow]);pb2=[ndc(v) for v in pv]
    pbox=[min(v[0] for v in pb2),min(v[1] for v in pb2),max(v[0] for v in pb2),max(v[1] for v in pb2)]
    errors=[];co=dict(shot['contacts'])
    if hand_visible<4:errors.append('native right hand visible samples < 4/7')
    if pil_visible<4:errors.append('native pillow visible samples < 4/7')
    if face_visible<1:errors.append('native grandmother face visible < 1/3')
    if not (.025<=pbox[0]<pbox[2]<=.975 and .025<=pbox[1]<pbox[3]<=.975):errors.append('pillow clipped or insufficient composition margin')
    if co['release phase']<=.05 and not contact_open:errors.append('native grip contact hidden by actor or table')
    nr=lens_check(f,shot)['near_hits']
    if nr:errors.append('native lens near hit')
    return {'frame':f,'camera':list(S05_CAM_POS)+list(S05_CAM_TARGET)+[S05_CAM_LENS],'pose':POSE,'handVisible':hand_visible,'pillowVisible':pil_visible,'faceVisible':face_visible,'gloveSamples':glovepts,'pillowSamples':pillowpts,'faceSamples':facepts,'contactPointOnScreen':contact_xy[:2],'contactOpenNotOtherMesh':contact_open,'pillowProjectedBounds':pbox,'gloveMesh':gn,'near_hits':nr,'contacts':shot['contacts'],'errors':errors}
def run_camera(c,frames,stop=True,dense=False):
    set_cam(c);rows=[]
    for f in frames:
        shot=stage(f);r=camera_gate(f,shot)
        if dense:
            phys=actual_gate(f,shot);r['physical']=phys
            r['errors']+=phys['errors']
        rows.append(r)
        if r['errors'] and stop:break
    return rows
mode=os.environ.get('EP03_S05_MODE','camera-solve')
if mode=='camera-solve':
    # A single authored native camera mark/lens throughout; same original wobble, push and cinematic post.
    # Search nearby low exterior/under-table three-quarter viewpoints jointly, not per-frame camera switching.
    candidates=[
      [5.8,-6.0,2.2,2.85,-1.55,1.0,24],
      [5.7,-5.8,1.30,2.9,-1.6,1.20,20],
      [5.7,-5.8,.95,2.9,-1.6,1.15,20],
      [5.6,-4.9,1.20,2.8,-1.6,1.23,20],
      [4.7,-5.7,1.20,2.8,-1.6,1.25,21],
      [4.2,-5.8,1.15,2.8,-1.6,1.30,21],
      [2.6,-5.9,1.25,3.0,-1.6,1.35,22],
      [1.2,-5.9,1.3,3.0,-1.6,1.35,22],
      [0,-5.9,1.30,3.0,-1.6,1.35,22],
      [5.9,-3.8,1.3,2.8,-1.6,1.25,19],
      [6.3,-3.2,1.45,2.8,-1.6,1.3,20],
      [6.6,-2.1,1.40,2.8,-1.6,1.35,21],
      [6.3,-.2,1.40,2.8,-1.6,1.35,20],
      [5.8,.8,1.40,2.8,-1.6,1.35,20],
      [5.5,1.9,1.30,2.8,-1.6,1.25,20],
      [4.6,2.3,1.25,2.8,-1.6,1.25,20],
      [3.1,3.3,1.2,2.8,-1.6,1.30,20],
      [1.6,2.9,1.3,3.0,-1.6,1.3,20],
      [-.5,2.7,1.3,3.0,-1.6,1.3,20],
      [4.4,-6.4,.85,2.9,-1.6,1.15,19],
      [2.8,-6.7,.90,3.0,-1.6,1.18,20],
      [6.2,-5.3,1.8,2.8,-1.6,1.30,19],
      [2.2,-5.6,1.8,3.0,-1.6,1.35,20],
      [3.0,-4.7,1.1,3.0,-1.6,1.15,17],
      [2.4,-4.8,1.2,3.0,-1.6,1.15,17],
      [1.6,-4.9,1.2,3.0,-1.6,1.2,17]
    ]
    samples=[619,650,672,686];attempts=[];good=[]
    for c in candidates:
        sparse=run_camera(c,samples,stop=False);r={'camera':c,'sparse':sparse};attempts.append(r)
        print('S05 camera candidate',c,[(x['frame'],x['handVisible'],x['pillowVisible'],x['faceVisible'],x['errors']) for x in sparse],flush=True)
        if not any(x['errors'] for x in sparse):
            score=min(x['handVisible']+x['pillowVisible']+x['faceVisible'] for x in sparse)
            good.append((score,c,r))
        (out/'camera-search.json').write_text(json.dumps(attempts,indent=2))
    chosen=None
    for _,c,entry in sorted(good,key=lambda s:-s[0]):
        d=run_camera(c,list(range(619,687)),dense=True)
        entry['dense']=d
        if len(d)==68 and not any(r['errors'] for r in d):
            chosen=c;(out/'dense-camera-mesh-gate.json').write_text(json.dumps(d,indent=2));break
        (out/'camera-search.json').write_text(json.dumps(attempts,indent=2))
    (out/'camera-search.json').write_text(json.dumps(attempts,indent=2))
    if chosen is None:raise RuntimeError('No one globally fixed native camera reveals all physical story contacts; retain HOLD')
    (out/'chosen-camera.json').write_text(json.dumps({'camera':chosen,'pose':POSE,'scope':'one global fixed native camera, unchanged physical pose/table/kit/clock'},indent=2))
else:
    rule=json.loads(Path(os.environ['EP03_S05_PROFILE']).read_text());assert rule['pose']==POSE;chosen=rule['camera']
    d=run_camera(chosen,list(range(619,687)),dense=True);assert len(d)==68 and not any(r['errors'] for r in d)
    (out/'dense-camera-mesh-gate.json').write_text(json.dumps(d,indent=2));(out/'chosen-camera.json').write_text(json.dumps(rule,indent=2))
set_cam(chosen)
for f in FR:
    start=time.monotonic();shot=stage(f);rec=camera_gate(f,shot);rec['physical']=actual_gate(f,shot);assert not rec['errors'] and not rec['physical']['errors'],rec['errors']
    S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
    rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-start,2),'path':Path(S.render.filepath).name})
    receipts.append(rec);print('REPAIRED CAMERA NATIVE HQ FRAME',f,rec['sha256'],flush=True);(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diag,str(source),'exec'))
