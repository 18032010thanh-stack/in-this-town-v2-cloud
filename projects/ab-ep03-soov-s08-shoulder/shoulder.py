"""Audit actual original s08 palm/elder shoulder penetration, then repair only if proven.
One deterministic native exterior shoulder-contact recipe for all frames, camera/actors/world/time unchanged."""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text();marker='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]';assert s.count(marker)==1
prefix=s.split(marker)[0]
old="CONTACT.append(('father support elder',round(point_hand(PR,'L',bone(DR,'R_Shoulder',(0,0,0))),3)))"
new="""if S08_ORIGINAL:CONTACT.append(('father support elder',round(point_hand(PR,'L',bone(DR,'R_Shoulder',(0,0,0))),3)))
  else:CONTACT.extend(repair_support())"""
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
diag=r'''
from collections import Counter
from bpy_extras.object_utils import world_to_camera_view
out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]
def right_arm():
    return next(o for o in native_mesh[DR] if o.type=='MESH' and not o.hide_render and o.name.endswith('RightUpperArm'))
def support_hand():
    return next(iter(glove_group(PR,'L')))
def set_profile(p,original=False):
    global S08_ORIGINAL,S08_PROFILE
    S08_ORIGINAL=original;S08_PROFILE=p
def repair_support():
    fb,fr,up,offset,wrist=S08_PROFILE
    c=bone(DR,'R_Shoulder',(0,0,0));tow=bone(PR,'L_Shoulder',(0,0,0))-c
    direct=(tow.normalized()*fb+V((0,-1,0))*fr+V((0,0,1))*up).normalized()
    query=c+direct*1.25;part=right_arm();p=mesh_point(part,query);outside=(query-p).normalized()
    goal=p+outside*offset
    precise(PR,'L',goal,0,wrist)
    _,gp,n=hand_surface_detail(PR,'L',goal)
    actual=mesh_point(part,gp);gap=hand_surface(PR,'L',actual)
    return [('father actual exterior shoulder glove residual',round(gap,6)),('father fixed support surface target X',round(p.x,6)),('father fixed support surface target Y',round(p.y,6)),('father fixed support surface target Z',round(p.z,6)),('father actual glove point X',round(gp.x,6)),('father actual glove point Y',round(gp.y,6)),('father actual glove point Z',round(gp.z,6))]
def nearest(av,bv,A,B):
    dd=[]
    for v in av:
        q,n,i,d=B.find_nearest(v)
        if q is not None:dd.append(d)
    for v in bv:
        q,n,i,d=A.find_nearest(v)
        if q is not None:dd.append(d)
    return min(dd)
def physical(f,shot,repair=False):
    assert 841<=f<=922 and shot['id']=='s08'
    bpy.context.view_layer.update()
    hand=support_hand();arm=right_arm()
    A,ab,av,an=world_geometry([hand]);B,bb,bv,bn=world_geometry([o for o in native_mesh[DR] if o.type=='MESH' and not o.hide_render])
    R,rb,rv,rn=world_geometry([arm]);hits=A.overlap(B);armHits=A.overlap(R)
    rec=lens_check(f,shot);rec.update({'fatherHand':hand.name,'elderShoulderMesh':arm.name,'actualFatherHandVsElderTrianglePairs':len(hits),'actualFatherHandVsElderShoulderTrianglePairs':len(armHits),'actualHitElderMeshes':dict(Counter(bn[j] for i,j in hits)),'actualNearestShoulderVertexSurface':round(nearest(av,rv,A,R),6),'handBox':ab,'shoulderBox':rb,'profile':S08_PROFILE,'original':S08_ORIGINAL})
    errors=[]
    if repair:
        if hits:errors.append('actual father glove vs elder hard mesh triangle intersection')
        if not .002<=rec['actualNearestShoulderVertexSurface']<=.065:errors.append('actual native exterior shoulder contact outside .002..065')
        if rec['near_hits']:errors.append('camera near hit')
        # Actual near-facing glove samples and local physical contact have to remain readable in same camera.
        eye=CAM.matrix_world.translation.copy();blocked=scene_ray_test();c=native_center(hand);direction=(eye-c).normalized()
        rr=CAM.matrix_world.to_quaternion()@V((1,0,0));uu=CAM.matrix_world.to_quaternion()@V((0,1,0))
        def inside(q):
            n=world_to_camera_view(S,CAM,q);return n.z>0 and .025<n.x<.975 and .025<n.y<.975
        sample=[mesh_point(hand,c+direction*2+rr*x+uu*y) for x,y in [(0,0),(.17,0),(-.17,0),(0,.15),(0,-.15)]]
        hcount=sum(inside(q) and not blocked(eye,q,{hand}) for q in sample)
        g=dict(rec['contacts']);p=V((g['father fixed support surface target X'],g['father fixed support surface target Y'],g['father fixed support surface target Z']))
        gp=V((g['father actual glove point X'],g['father actual glove point Y'],g['father actual glove point Z']))
        cn=(p+gp)/2;openContact=inside(cn) and not blocked(eye,cn,{hand,arm})
        if hcount<4:errors.append('father native hand visible samples <4/5')
        if not openContact:errors.append('native exterior contact obscured by other object')
        rec.update({'handVisible':hcount,'contactOpenNotOtherMesh':openContact})
    rec['errors']=errors
    return rec
def run_profile(p,frames,original=False,stop=True):
    set_profile(p,original);rows=[]
    for f in frames:
        shot=stage(f);r=physical(f,shot,not original);rows.append(r)
        if r['errors'] and stop:break
    return rows
mode=os.environ.get('EP03_S08_MODE','audit-solve')
if mode=='audit-solve':
    original=run_profile([],list(range(841,923)),original=True)
    (out/'original-mesh-gate.json').write_text(json.dumps(original,indent=2))
    bad=[r for r in original if r['actualFatherHandVsElderTrianglePairs']>0]
    print('S08 actual original hand collision',len(bad),'/82 total',sum(r['actualFatherHandVsElderTrianglePairs'] for r in bad),flush=True)
    if not bad:raise RuntimeError('No real native overlap found; retain visual review, no unrequested repair')
    # Smooth fixed direction blend toward father/front/top shoulder; exact actual native surface each frame.
    # No root shifts or camera changes, no per-frame profile switching.
    candidates=[
      [1,.45,.25,.035,.08],[1,.75,.25,.035,.08],[1,1,.15,.035,.08],
      [1,.55,.65,.035,.08],[1,.75,.65,.035,.08],[1,1,.50,.035,.08],
      [1,.45,.25,.05,.08],[1,.75,.25,.05,.08],[1,1,.15,.05,.08],
      [1,.55,.65,.05,.08],[1,.75,.65,.05,.08],[1,1,.50,.05,.08],
      [1,.3,.25,.035,.02],[1,.75,.25,.035,.02],[1,1,.50,.035,.02],
      [1,.5,.8,.05,.02],[1,.9,.8,.05,.02],[1,1.2,.3,.05,.02],
      [1,.3,-.15,.035,.08],[1,.6,-.15,.035,.08],[1,1,-.15,.035,.08],
      [1,.45,.25,.022,.12],[1,.75,.25,.022,.12],[1,1,.50,.022,.12],
      [1,.5,.7,.035,.16],[1,1,.55,.035,.16]
    ]
    samples=[841,864,882,901,922];attempts=[];chosen=None
    for p in candidates:
        r=run_profile(p,samples);entry={'profile':p,'sparse':r};attempts.append(entry)
        print('S08 candidate',p,[(x['frame'],x['actualFatherHandVsElderTrianglePairs'],x['actualNearestShoulderVertexSurface'],x['errors']) for x in r],flush=True)
        if len(r)==len(samples) and not any(x['errors'] for x in r):
            dense=run_profile(p,list(range(841,923)));entry['dense']=dense
            if len(dense)==82 and not any(x['errors'] for x in dense):
                chosen=p;(out/'dense-mesh-gate.json').write_text(json.dumps(dense,indent=2));break
        (out/'candidate-search.json').write_text(json.dumps(attempts,indent=2))
    (out/'candidate-search.json').write_text(json.dumps(attempts,indent=2))
    if chosen is None:raise RuntimeError('No global native shoulder support recipe passes; HOLD')
    (out/'chosen-profile.json').write_text(json.dumps({'profile':chosen,'scope':'one globally fixed native exterior shoulder target + actual glove IK, no camera/body/root changes'},indent=2))
else:
    chosen=json.loads(Path(os.environ['EP03_S08_PROFILE']).read_text())['profile'];dense=run_profile(chosen,list(range(841,923)))
    assert len(dense)==82 and not any(r['errors'] for r in dense)
    (out/'dense-mesh-gate.json').write_text(json.dumps(dense,indent=2));(out/'chosen-profile.json').write_text(json.dumps({'profile':chosen},indent=2))
set_profile(chosen)
for f in FR:
    start=time.monotonic();shot=stage(f);rec=physical(f,shot,True);assert not rec['errors'],rec['errors']
    S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
    rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-start,2),'path':Path(S.render.filepath).name})
    receipts.append(rec);print('REPAIRED NATIVE SHOULDER HQ FRAME',f,rec['sha256'],flush=True);(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diag,str(source),'exec'))
