"""Proof-only native father face0 rendering after exact previously verified elder diagnostic.
No scene pose, camera, time, geometry, dense gate or raw error changed.
The two known elder central-ray failures retain raw FAIL; only four father-containing proof stills are rendered.
This script does NOT pass the failed gate, approve the shot, or render missing motion."""
import os,hashlib
from pathlib import Path
lower=Path(os.environ['EP03_EDITORIAL_SOURCE'])
assert hashlib.sha256(lower.read_bytes()).hexdigest()=='22409d7a453c1c23c635a41552260a7f7f5b182909d890610314454e9aee786c'
s=lower.read_text()
marker="shotid=os.environ['EP03_EDITORIAL_SHOT'];assert shotid in ('s05','s08')"
helper=r'''
def face_region_native(r):
 # Exact native evaluated face decal, the actual camera, and independent nearest real mesh blockers.
 role=r.name.split('_')[0];Sobs=meshes(r);faceob=bpy.data.objects.get(role+' face decal')
 if faceob is None:
  ds=[o for o in Sobs if any(q.material and q.material.name=='Painted expressions '+role for q in o.material_slots)]
  assert len(ds)==1;faceob=ds[0]
 assert faceob in Sobs and not faceob.hide_render
 dg=bpy.context.evaluated_depsgraph_get();eye=CAM.matrix_world.translation.copy();trees={}
 for ob in S.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  ev=ob.evaluated_get(dg)
  if len(ev.data.vertices)==0:continue
  tree=BVHTree.FromObject(ob,dg)
  if tree:trees[ob]=(tree,ev.matrix_world.copy(),ev.matrix_world.inverted())
 def actual_hit(ob,direction,target_distance=None):
  tree,m,inv=trees[ob];a=inv@eye
  endpoint=eye+direction*(target_distance if target_distance is not None else 100.)
  delta=inv@endpoint-a
  if delta.length<1e-6:return None
  p,n,i,t=tree.ray_cast(a,delta.normalized(),delta.length)
  if p is None:return None
  q=m@p
  return q,(q-eye).length
 def inspect(q):
  direction=(q-eye).normalized();total=(q-eye).length
  near=None
  for ob in trees:
   if ob==faceob:continue
   hit=actual_hit(ob,direction,total)
   if hit is not None and (near is None or hit[1]<near['distance']):
    near={'object':ob.name,'distance':round(hit[1],7),'beforeTargetBy':round(total-hit[1],7)}
  v=world_to_camera_view(S,CAM,q)
  inframe=v.z>0 and .025<v.x<.975 and .025<v.y<.975
  blocked=near is not None and near['beforeTargetBy']>.045
  return {'targetWorld':[float(x) for x in q],'xy':[float(v.x),float(v.y)],'faceDistance':round(total,7),'nearestOtherNativeMesh':near,'blockedByOriginalTolerance':bool(blocked),'visible':bool(inframe and not blocked)}
 # Re-evaluate old narrow 3 witnesses without modifying the existing raw gate receipts.
 rr=CAM.matrix_world.to_quaternion()@V((1,0,0));uu=CAM.matrix_world.to_quaternion()@V((0,1,0))
 c=native_center(faceob);v=(eye-c).normalized()
 central=[inspect(mesh_point(faceob,c+v*2+rr*x+uu*y)) for x,y in [(0,0),(.12,0),(-.12,0)]]
 # Grid samples are actual camera rays clipped to true projected evaluated face geometry,
 # not guessed screen pixels or duplicate central points. Record missing decal ray separately.
 _,_,verts,_=world_geometry([faceob]);box=box_projection(verts)
 vf=CAM.data.view_frame(scene=S);mnx,mxx=min(q.x for q in vf),max(q.x for q in vf);mny,mxy=min(q.y for q in vf),max(q.y for q in vf);zz=vf[0].z
 grid=[]
 for y in (.23,.50,.77):
  for x in (.23,.50,.77):
   u=box[0]+(box[2]-box[0])*x;w=box[1]+(box[3]-box[1])*y
   world=CAM.matrix_world@V((mnx+(mxx-mnx)*u,mny+(mxy-mny)*w,zz))
   direction=(world-eye).normalized();h=actual_hit(faceob,direction)
   row={'grid':[x,y],'rayXY':[u,w],'actualFaceMeshHit':h is not None}
   if h is not None:row.update(inspect(h[0]))
   else:row.update({'visible':False,'nearestOtherNativeMesh':None})
   grid.append(row)
 return {'actor':r.name,'actualFaceDecal':faceob.name,'faceProjectedBounds':box,'central3':central,'centralVisible':sum(q['visible'] for q in central),'grid9':grid,'gridValidNativeHits':sum(q['actualFaceMeshHit'] for q in grid),'gridVisibleNativeHits':sum(q['visible'] for q in grid)}
'''
assert s.count(marker)==1;s=s.replace(marker,helper+'\n'+marker)
old="assert len(rows)==last-first+1 and not any(r['errors'] for r in rows),'One parent-approved editorial staging has not passed all exact native grounding/separation/visibility gates; HOLD'"
new="""# Retain exact raw errors; allow proof-only visual diagnosis of precisely the two known narrow central misses.
assert shotid=='s08' and len(rows)==82 and [r['frame'] for r in rows if r['errors']]==[849,850]
assert all(r['errors']==['actual native face obscured'] for r in rows if r['errors'])
assert FR==[867,895,896,922], 'Diagnostic stills only; no missing motion allowed'
(out/'raw-machine-status.json').write_text(json.dumps({'rawStatus':'FAIL','rawPassedFrames':80,'failedFrames':[849,850],'rawErrors':'actual native face obscured (central 0/3 witness)','scope':'proof-only diagnostic rendering authorized, no final pass or threshold change'},indent=2))
"""
assert s.count(old)==1;s=s.replace(old,new)
old=" t0=time.monotonic();shot=stage(f);rec=gate(f,shot);assert not rec['errors']"
new=""" t0=time.monotonic();shot=stage(f);rec=gate(f,shot)
 assert rec['errors']==(['actual native face obscured'] if f in (849,850) else [])
 rec['rawMachineGateStatus']='FAIL' if rec['errors'] else 'PASS'
 active=[DR] if f<=866 else [PR] if f<=895 else [DR,PR]
 rec['independentFaceRegionWitness']=[face_region_native(r) for r in active]
 rec['diagnosticOnly']=True"""
assert s.count(old)==1;s=s.replace(old,new)
exec(compile(s,str(lower),'exec'))
