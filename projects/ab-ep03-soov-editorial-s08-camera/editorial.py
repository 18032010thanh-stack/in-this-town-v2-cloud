"""One bounded native editorial restaging of two held cuts. Exact time/kit/world.
These beats use implied off-camera contact; literal hand/actor support contact N/A,
never reported as a physical contact pass. No solver sweeps, no new assets."""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text();marker='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]'
assert s.count(marker)==1;prefix=s.split(marker)[0]
a=prefix.index(" if action=='pillow':\n");b=prefix.index("\n if action=='bank':",a)
prefix=prefix[:a]+""" if action=='pillow':
  # Intentional editorial ellipsis: native mother straightens after the unseen placement.
  # Same actual pillow already rests below native table in both phases. Never simulate an invisible grip.
  pillow.hide_render=False;pillow.location=(1.50,-1.60,.4)
  support=next(o for o in under_objects if o.name=='Rug textile')
  _,sb,_,_=world_geometry([support]);_,pb,_,_=world_geometry([pillow])
  pillow.location.z+=sb[1][2]+.015-pb[0][2];bpy.context.view_layer.update()
  if f<=646:
   q=envelope(0,1,(f-619)/27)
   place(GR,.70,biped(lean=17-12*q,pitch=18-11*q,turn=-14,l=(-6,30,0),r=(-12+5*q,30,0),le=-9,re=-10,lk=-5,rk=-5,spread=7),(5.60,-1.15,1.90),rot=(0,0,-.32),support=0);face_at(GR,0)
   align_ground(GR);phase=0
  else:phase=1 # cut to grounded pillow at the same table; no actor shown
  CONTACT.extend([('editorial phase',phase),('placement literal contact N/A',1),('actual static pillow support surface gap',.015)])
"""+prefix[b:]
a=prefix.index(" if action=='catch':\n");b=prefix.index(" if action=='handoff':",a)
prefix=prefix[:a]+""" if action=='catch':
  if f<=866:
   q=envelope(0,1,(f-841)/25)
   place(DR,.85,biped(lean=5+11*q,pitch=5+23*q,l=(-6,27,0),r=(-6,27,0),le=-8,re=-8,lk=2,rk=2,spread=8),(1.75,0,2.20),support=0);face_at(DR,0 if f<850 else 23)
   align_ground(DR);phase=0
  elif f<=895:
   q=envelope(0,1,(f-867)/28)
   place(PR,.98,biped(lean=3+5*q,pitch=-5,turn=18,l=(-18-14*q,34,0),r=(-18-9*q,34,0),le=-12,re=-12,lk=2,rk=2,spread=8),(-2.90,-.40,2.4),rot=(0,0,.24),support=0);face_at(PR,14)
   align_ground(PR);phase=1
  else:
   q=envelope(0,1,(f-896)/26)
   place(DR,.85,biped(lean=3+2*q,pitch=14+2*q,l=(-6,27,0),r=(-6,27,0),le=-8,re=-8,lk=2,rk=2,spread=8),(1.75,0,2.20),support=0);face_at(DR,23)
   place(PR,.98,biped(lean=5-2*q,pitch=-2,turn=24,l=(-24+9*q,31,0),r=(-14+4*q,31,0),le=-11,re=-11,lk=2,rk=2,spread=8),(-3.15,-.40,2.4),rot=(0,0,.27),support=0);face_at(PR,14)
   align_ground(DR);align_ground(PR);phase=2
  CONTACT.extend([('editorial phase',phase),('assistance literal contact N/A',1)])
"""+prefix[b:]
old="if action=='pillow':cp=V((5.8,-6.0,2.2));tg=V((2.85,-1.55,1.0));lens=24"
new="""if action=='pillow':
  if f<=646:cp=V((3.3,-9.0,3.4));tg=V((4.7,-1.25,2.02));lens=18.5
  else:cp=V((5.75,-4.5,1.30));tg=V((1.50,-1.60,.49));lens=26"""
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
old="if action=='catch':cp=V((-.8,-11.2,4.4));tg=V((-.9,0,2.58));lens=24"
new="""if action=='catch':
  if f<=866:cp=V((1.75,-9.5,2.8));tg=V((1.75,0,2.30));lens=23
  elif f<=895:cp=V((-3.60,-11.1,4.0));tg=V((-2.9,-.40,2.55));lens=23
  else:cp=V((-.5,-15.2,4.7));tg=V((-.45,0,2.60));lens=17"""
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
diag=r'''
import json,time
from collections import Counter
from bpy_extras.object_utils import world_to_camera_view
out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]
def meshes(r):return [o for o in native_mesh[r] if o.type=='MESH' and not o.hide_render]
def floor_objs():return [o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
def align_ground(r):
 F,fb,fv,fn=world_geometry(floor_objs());A,ab,av,an=world_geometry(meshes(r))
 r.location.z+=fb[1][2]+.025-ab[0][2];bpy.context.view_layer.update()
def nearest(A,B,av,bv):
 d=float('inf')
 for v in av:
  q,n,i,x=B.find_nearest(v)
  if q is not None:d=min(d,x)
 for v in bv:
  q,n,i,x=A.find_nearest(v)
  if q is not None:d=min(d,x)
 return d
def projection_visibility(obs,offsets,excepts=None):
 eye=CAM.matrix_world.translation.copy();blocked=scene_ray_test()
 rr=CAM.matrix_world.to_quaternion()@V((1,0,0));uu=CAM.matrix_world.to_quaternion()@V((0,1,0))
 c=native_center(obs);dr=(eye-c).normalized();res=[]
 for x,y in offsets:
  q=mesh_point(obs,c+dr*2+rr*x+uu*y);v=world_to_camera_view(S,CAM,q)
  visible=v.z>0 and .025<v.x<.975 and .025<v.y<.975 and not blocked(eye,q,excepts or {obs})
  res.append({'xy':[float(v.x),float(v.y)],'visible':bool(visible)})
 return res
def witness(q,excepts):
 v=world_to_camera_view(S,CAM,q);eye=CAM.matrix_world.translation.copy()
 return {'xy':[float(v.x),float(v.y)],'visible':bool(v.z>0 and .025<v.x<.975 and .025<v.y<.975 and not scene_ray_test()(eye,q,excepts))}
def box_projection(verts):
 p=[world_to_camera_view(S,CAM,v) for v in verts]
 return [float(min(x.x for x in p)),float(min(x.y for x in p)),float(max(x.x for x in p)),float(max(x.y for x in p))]
def framed(b,margin=.012):return margin<=b[0]<b[2]<=1-margin and margin<=b[1]<b[3]<=1-margin
def physical_actor(r,hard_world):
 Sobs=meshes(r);A,ab,av,an=world_geometry(Sobs);F,fb,fv,fn=world_geometry(floor_objs())
 floorhits=A.overlap(F);footgaps={};footrays={}
 for side,suffix in [('L','LeftFoot'),('R','RightFoot')]:
  feet=[o for o in Sobs if o.name.endswith(suffix)];assert len(feet)==1,(r.name,suffix)
  _,bb,bv,_=world_geometry(feet);footgaps[side]=round(bb[0][2]-fb[1][2],6)
  lows=[v for v in bv if v.z<=bb[0][2]+.015]
  valid=0
  for v in lows:
   hit,n,idx,dist=F.ray_cast(v+V((0,0,.025)),V((0,0,-1)),.14)
   if hit is not None and .005<=v.z-hit.z<=.075:valid+=1
  footrays[side]={'sampled':len(lows),'actualSupport':valid}
 worldhits=[]
 for o in hard_world:
  if o.type!='MESH' or o.hide_render:continue
  B,bb,bv,bn=world_geometry([o]);hits=A.overlap(B)
  if hits:worldhits.append({'object':o.name,'pairs':len(hits),'actualActorMeshes':dict(Counter(an[i] for i,j in hits))})
 selfhits=[]
 for side,excluded in [('L',('LeftLowerArm','LeftUpperArm')),('R',('RightLowerArm','RightUpperArm'))]:
  glove=next(iter(glove_group(r,side)));G,gb,gv,gn=world_geometry([glove])
  other=[o for o in Sobs if o!=glove and not o.name.endswith(excluded)]
  B,bb,bv,bn=world_geometry(other);hits=G.overlap(B)
  selfhits.append({'side':side,'pairs':len(hits),'actualBodyMeshes':dict(Counter(bn[j] for i,j in hits))})
 errors=[]
 if floorhits or not .005<=ab[0][2]-fb[1][2]<=.075:errors.append('actual actor floor penetration or unsupported')
 if any(not .005<=g<=.075 or footrays[s]['actualSupport']==0 for s,g in footgaps.items()):errors.append('both real native boots must have floor support')
 if worldhits:errors.append('native actor hard world intersection')
 if any(x['pairs'] for x in selfhits):errors.append('glove intersection with real nonadjacent body')
 role=r.name.split('_')[0]
 faceob=bpy.data.objects.get(role+' face decal')
 if faceob is None:
  decals=[o for o in Sobs if any(q.material and q.material.name=='Painted expressions '+role for q in o.material_slots)]
  assert len(decals)==1,(role,[o.name for o in decals]);faceob=decals[0]
 assert faceob in Sobs and not faceob.hide_render,role
 fs=projection_visibility(faceob,[(0,0),(.12,0),(-.12,0)])
 hand=[]
 for side in ('L','R'):
  ob=next(iter(glove_group(r,side)));ss=projection_visibility(ob,[(0,0),(.15,0),(-.15,0),(0,.13),(0,-.13)])
  hand.append({'side':side,'visibleCount':sum(x['visible'] for x in ss),'samples':ss})
 box=box_projection(av)
 rec={'actor':r.name,'bounds':ab,'wholeFloorGap':round(ab[0][2]-fb[1][2],6),'floorTrianglePairs':len(floorhits),'feetActualGap':footgaps,'footSupportRayWitness':footrays,'worldHardHits':worldhits,'gloveSelfTrianglePairs':selfhits,'faceSamples':fs,'faceVisible':sum(x['visible'] for x in fs),'gloveSamples':hand,'projectedWholeActorBounds':box,'errors':errors}
 if rec['faceVisible']<1:rec['errors'].append('actual native face obscured')
 if not framed(box):rec['errors'].append('whole actual actor silhouette clipped')
 if max(x['visibleCount'] for x in hand)<3:rec['errors'].append('no real readable native glove gesture')
 return A,ab,av,an,rec
def gate05(f,shot):
 co=dict(shot['contacts']);actualPhase=0 if f<=646 else 1;assert co['editorial phase']==actualPhase
 tables=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Family table','Table walnut leg'))],key=lambda o:o.name);assert len(tables)==5
 cloth=[o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Woven hanging','Sewn linen'))]
 support=next(o for o in under_objects if o.name=='Rug textile' and not o.hide_render);table=next(o for o in tables if o.name=='Family table')
 P,pb,pv,pn=world_geometry([pillow]);Q,qb,qv,qn=world_geometry([support]);F,fb,fv,fn=world_geometry(floor_objs());_,tb,_,_=world_geometry([table])
 supportGap=pb[0][2]-qb[1][2];hits=[];pr=[]
 for o in tables+cloth:
  B,bb,bv,bn=world_geometry([o]);over=P.overlap(B)
  if over:hits.append({'object':o.name,'pairs':len(over)})
 for dx in (-.60,0,.60):
  for dy in (-.30,0,.30):
   origin=V((pillow.location.x+dx,pillow.location.y+dy,pb[0][2]+.03))
   q,n,i,d=Q.ray_cast(origin,V((0,0,-1)),.13)
   pr.append(None if q is None else round(pb[0][2]-q.z,6))
 inside=tb[0][0]<=pb[0][0]<pb[1][0]<=tb[1][0] and tb[0][1]<=pb[0][1]<pb[1][1]<=tb[1][1] and pb[1][2]<tb[0][2]
 pvish=projection_visibility(pillow,[(0,0),(.55,0),(-.55,0),(0,.15),(0,-.15),(.35,.14),(-.35,-.14)])
 box=box_projection(pv);errors=[];act=None;rep=None
 if hits or P.overlap(F) or P.overlap(Q):errors.append('pillow intersects real table/cloth/floor/rug mesh')
 if not .005<=supportGap<=.075 or not all(x is not None and .005<=x<=.075 for x in pr):errors.append('pillow exact native rug support missing')
 if not inside:errors.append('pillow outside tabletop footprint or intrudes tabletop')
 edgePoint=mesh_point(table,V((3.56,-1.50,2.93)))
 edge=witness(edgePoint,{table})
 # Actual table near-leg silhouette stays in close insert for clear under-table predicate.
 legSamples=[]
 for o in tables:
  if o==table:continue
  q=mesh_point(o,V((3.4,-1.6,1.0)));legSamples.append(witness(q,{o}))
 if actualPhase==0:
  A,ab,av,an,act=physical_actor(GR,[o for o in room if o not in floor_objs()]+tables+cloth+[support])
  pairs=A.overlap(P);rep={'actualMotherPillowPairs':len(pairs),'actualMotherPillowClearance':round(0 if pairs else nearest(A,P,av,pv),6)}
  errors+=act['errors']
  if pairs or rep['actualMotherPillowClearance']<.10:errors.append('mother must remain physically separate from already grounded pillow')
  if not edge['visible']:errors.append('native open table edge unreadable in mother establish shot')
 else:
  if meshes(GR):errors.append('actor should be absent in pillow insert')
  if sum(x['visible'] for x in pvish)<4 or not framed(box,.025):errors.append('grounded pillow insert not visibly clear and framed')
  if not any(x['visible'] for x in legSamples):errors.append('native table leg not readable in floor insert')
 rec=lens_check(f,shot)
 if rec['near_hits']:errors.append('native lens near mesh')
 rec.update({'literalContact':'N/A (intentional ellipsis, no hand placement shown)','editorialPhase':actualPhase,'mother':act,'motherPillow':rep,'pillowWorldBounds':pb,'tableWorldBounds':tb,'pillowNativeSupportGap':round(supportGap,6),'allNineNativeRugSupportRays':pr,'actualPillowHardCollision':hits,'pillowFloorPairs':len(P.overlap(F)),'pillowRugPairs':len(P.overlap(Q)),'pillowInsideActualTableFootprint':inside,'pillowVisible':sum(x['visible'] for x in pvish),'pillowProjectedBounds':box,'tableEdgeVisible':edge,'tableLegVisible':legSamples,'errors':errors})
 return rec
def gate08(f,shot):
 co=dict(shot['contacts']);phase=0 if f<=866 else 1 if f<=895 else 2;assert co['editorial phase']==phase
 defined=[DR] if phase==0 else [PR] if phase==1 else [DR,PR]
 hard=[o for o in room|hall if o.type=='MESH' and not o.hide_render and o not in floor_objs()]
 errors=[];actors=[];geo={}
 for r in defined:
  A,ab,av,an,ar=physical_actor(r,hard);actors.append(ar);geo[r]=(A,ab,av,an);errors+=ar['errors']
 for r in [DR,PR]:
  if r not in defined and meshes(r):errors.append('unexpected actor in intended editorial insert')
 if phase==1:
  if max(x['visibleCount'] for x in actors[0]['gloveSamples'])<4:errors.append('worried native father reach gesture unreadable')
 separation=None
 if phase==2:
  A,ab,av,an=geo[DR];B,bb,bv,bn=geo[PR];pairs=A.overlap(B);d=0 if pairs else nearest(A,B,av,bv)
  separation={'actualActorTrianglePairs':len(pairs),'actualMinimumVertexSurfaceGap':round(d,6),'actualHitMeshes':dict(Counter(an[i]+' vs '+bn[j] for i,j in pairs))}
  if pairs or d<.10:errors.append('actual elder/father must remain safely separated, contact N/A')
 rec=lens_check(f,shot)
 if rec['near_hits']:errors.append('native lens near mesh')
 rec.update({'literalContact':'N/A (editorial reaction/ellipsis, no physical catch contact shown)','editorialPhase':phase,'actors':actors,'actualActorSeparation':separation,'errors':errors})
 return rec
shotid=os.environ['EP03_EDITORIAL_SHOT'];assert shotid in ('s05','s08')
first,last,gate=(619,686,gate05) if shotid=='s05' else (841,922,gate08)
rows=[]
for f in range(first,last+1):
 shot=stage(f);assert shot['id']==shotid
 rec=gate(f,shot);rows.append(rec)
 print('NATIVE EDITORIAL',shotid,f,rec['editorialPhase'],rec['errors'],flush=True)
(out/'dense-native-gate.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==last-first+1 and not any(r['errors'] for r in rows),'One parent-approved editorial staging has not passed all exact native grounding/separation/visibility gates; HOLD'
for f in FR:
 assert first<=f<=last
 t0=time.monotonic();shot=stage(f);rec=gate(f,shot);assert not rec['errors']
 S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
 rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-t0,2),'path':Path(S.render.filepath).name})
 receipts.append(rec);print('NATIVE EDITORIAL HQ FRAME',f,rec['sha256'],flush=True);(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diag,str(source),'exec'))
