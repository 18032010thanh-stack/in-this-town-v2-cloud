"""One native simpler staging per held cut. Actual exterior support-plane IK, no sweep.
Keep original author kit, clock, materials, post profile. Render only after dense native gates."""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text();marker='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]'
assert s.count(marker)==1;prefix=s.split(marker)[0]
a=prefix.index(" if action=='pillow':\n");b=prefix.index("\n if action=='bank':",a)
prefix=prefix[:a]+""" if action=='pillow':
  lower=envelope(0,.80,u);release=envelope(.80,1,u)
  # Kneel outside the open right table end; do not put the head/torso below the tabletop.
  place(GR,.70,biped(lean=36+14*lower+br,r=(-72+32*release,12,0),re=-18,lk=90,rk=90),(5.27,-1.12,1.65),rot=(0,0,-pi/2),support=0);face_at(GR,0)
  pillow.hide_render=False;pillow.location=(3.55-.90*lower,-1.60,.4)
  align_ground(GR)
  floors=[o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
  floor=min((mesh_point(o,V((pillow.location.x,pillow.location.y,.10))) for o in floors),key=lambda q:(q-V((pillow.location.x,pillow.location.y,.10))).length)
  _,pb,_,_=world_geometry([pillow]);pillow.location.z+=floor.z+.025+.45*(1-lower)-pb[0][2];bpy.context.view_layer.update()
  # A single smooth motion: lower and slide, then genuinely withdraw. Full exterior separation is
  # solved from actual native glove/pillow vertex support planes, not from an internal joint mark.
  g=.022+.45*release
  inf=plane_arm(GR,'R',pillow,V((1,0,0)),g,.12*release)
  CONTACT.extend([('actual mother pillow glove surface gap',round(inf['gap'],6)),('actual pillow floor gap',round(floor.z+.025+.45*(1-lower)-floor.z,6)),('placement phase',round(lower,6)),('release phase',round(release,6)),('actual exterior plane gap',round(inf['planeGap'],6)),('support visible contact X',inf['contact'][0]),('support visible contact Y',inf['contact'][1]),('support visible contact Z',inf['contact'][2])])
"""+prefix[b:]
a=prefix.index(" if action=='catch':\n");b=prefix.index(" if action=='handoff':",a)
prefix=prefix[:a]+""" if action=='catch':
  # Gracefully lean in to steady the elder; roots stand apart, the palm reaches the
  # visible exterior shoulder rather than passing into the interior bone.
  place(DR,.85,biped(lean=13+24*k,pitch=20+10*k,rk=16,lk=14),(0,0,2.20),rot=(0,.10+.18*k,0),support=0);face_at(DR,23)
  place(PR,.98,regular(l=(-72,9,0),le=-18,r=(-16,12,0),re=-10,turn=20),(-3.05,-.40,2.4),rot=(0,0,.55),support=0);face_at(PR,14)
  align_ground(DR);align_ground(PR)
  part=next(o for o in native_mesh[DR] if o.type=='MESH' and not o.hide_render and o.name.endswith('RightUpperArm'))
  inf=plane_arm(PR,'L',part,V((-1,0,0)),.030,0)
  CONTACT.extend([('father actual exterior shoulder glove residual',round(inf['gap'],6)),('actual exterior plane gap',round(inf['planeGap'],6)),('support visible contact X',inf['contact'][0]),('support visible contact Y',inf['contact'][1]),('support visible contact Z',inf['contact'][2])])
"""+prefix[b:]
old="if action=='pillow':cp=V((5.8,-6.0,2.2));tg=V((2.85,-1.55,1.0));lens=24"
new="if action=='pillow':cp=V((1.4,-7.5,2.8));tg=V((4.1,-1.55,1.6));lens=19"
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
old="if action=='catch':cp=V((-.8,-11.2,4.4));tg=V((-.9,0,2.58));lens=24"
new="if action=='catch':cp=V((-.9,-12.3,4.4));tg=V((-1.4,0,2.65));lens=22"
assert prefix.count(old)==1;prefix=prefix.replace(old,new)
diag=r'''
import json,time
from collections import Counter
from bpy_extras.object_utils import world_to_camera_view
out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]
def actual_visible(r):
 return [o for o in native_mesh[r] if o.type=='MESH' and not o.hide_render]
def floors():
 return [o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
def align_ground(r):
 F,fb,fv,fn=world_geometry(floors());A,ab,av,an=world_geometry(actual_visible(r))
 r.location.z+=fb[1][2]+.025-ab[0][2];bpy.context.view_layer.update()
def support_face(verts,n,outer,p,band=.015):
 # Geometric face support along one fixed axis. No sampled pose switch.
 dots=[v.dot(n) for v in verts];ext=(max if outer else min)(dots)
 face=[v for v,d in zip(verts,dots) if abs(d-ext)<=band]
 cen=sum(face,V())/len(face);return ext,cen,face
def nearest(av,bv,A,B):
 # Actual nearest native vertex-to-triangle witnesses, not skeletal residual.
 best=(float('inf'),None,None)
 for v in av:
  q,n,i,d=B.find_nearest(v)
  if q is not None and d<best[0]:best=(d,v,q)
 for v in bv:
  q,n,i,d=A.find_nearest(v)
  if q is not None and d<best[0]:best=(d,q,v)
 return best
def plane_arm(r,side,prop,n,gap,lift):
 n=n.normalized();hand=next(iter(glove_group(r,side)))
 P,pb,pv,pn=world_geometry([prop]);ext,pc,pface=support_face(pv,n,True,None)
 # Aim palm's exterior closest face toward the actual support face, with a physical separating plane.
 # Fixed deterministic CCD steps; no search over posture, camera or candidate identity.
 for i in range(12):
  G,gb,gv,gn=world_geometry([hand]);edge,gc,gface=support_face(gv,n,False,None)
  planar=pc-gc;planar-=n*planar.dot(n)
  delta=n*(ext+gap-edge)+planar+V((0,0,lift))
  if delta.length<.004:break
  point_hand(r,side,bone(r,side+'_Wrist',(0,0,0))+delta*.85,14)
 G,gb,gv,gn=world_geometry([hand]);edge,gc,gface=support_face(gv,n,False,None)
 d,v,q=nearest(gv,pv,G,P);cn=(v+q)/2
 return {'gap':d,'planeGap':edge-ext,'contact':list(cn),'glovePoint':list(v),'propPoint':list(q)}
def whole_actor_physics(r):
 obs=actual_visible(r);A,ab,av,an=world_geometry(obs);F,fb,fv,fn=world_geometry(floors());feet=[o for o in obs if o.name.endswith(('LeftFoot','RightFoot','LeftLowerLeg','RightLowerLeg'))]
 _,bb,_,_=world_geometry(feet)
 return A,ab,av,an,{'actorFloorPairs':len(A.overlap(F)),'fullGroundGap':round(ab[0][2]-fb[1][2],6),'actualFeetShinGap':round(bb[0][2]-fb[1][2],6)}
def hand_mesh_gate(r,side,prop):
 hand=next(iter(glove_group(r,side)));G,gb,gv,gn=world_geometry([hand]);P,pb,pv,pn=world_geometry([prop])
 parts=actual_visible(r);excluded=('LeftLowerArm','LeftUpperArm') if side=='L' else ('RightLowerArm','RightUpperArm')
 other=[o for o in parts if o!=hand and not o.name.endswith(excluded)]
 B,bb,bv,bn=world_geometry(other);ph=G.overlap(P);sh=G.overlap(B)
 inside=[]
 for v in gv:
  q,n,i,d=P.find_nearest(v)
  if q is not None and (v-q).dot(n)<-.0005:inside.append(d)
 d,v,q=nearest(gv,pv,G,P)
 return {'glove':hand.name,'prop':prop.name,'glovePropPairs':len(ph),'nativeGloveNonadjacentBodyPairs':len(sh),'nativeBodyHitMeshes':dict(Counter(bn[j] for i,j in sh)),'gloveInsidePropNativeVertices':len(inside),'maximumInsideDepth':round(max(inside,default=0),6),'actualGlovePropGap':round(d,6),'closestHandVertex':list(v),'closestPropVertex':list(q)}
def visible_gate(r,side,prop,face=None):
 eye=CAM.matrix_world.translation.copy();blocked=scene_ray_test();rr=CAM.matrix_world.to_quaternion()@V((1,0,0));uu=CAM.matrix_world.to_quaternion()@V((0,1,0))
 hand=next(iter(glove_group(r,side)))
 def ndc(q):
  pp=world_to_camera_view(S,CAM,q);return [float(pp.x),float(pp.y),float(pp.z)]
 def inside(p):
  return p[2]>0 and .025<p[0]<.975 and .025<p[1]<.975
 def samples(ob,offset):
  c=native_center(ob);v=(eye-c).normalized();result=[]
  for x,y in offset:
   q=mesh_point(ob,c+v*2+rr*x+uu*y);p=ndc(q)
   result.append({'xy':p[:2],'visible':inside(p) and not blocked(eye,q,{ob})})
  return result
 hs=samples(hand,[(0,0),(.19,0),(-.19,0),(0,.15),(0,-.15),(.12,.12),(-.12,-.12)])
 ps=samples(prop,[(0,0),(.35,0),(-.35,0),(0,.18),(0,-.18),(.22,.12),(-.22,-.12)])
 fs=samples(face,[(0,0),(.12,0),(-.12,0)]) if face else []
 G,gb,gv,gn=world_geometry([hand]);P,pb,pv,pn=world_geometry([prop]);dist,v,q=nearest(gv,pv,G,P);cn=(v+q)/2;p=ndc(cn)
 pv2=[ndc(x) for x in pv];bounds=[min(x[0] for x in pv2),min(x[1] for x in pv2),max(x[0] for x in pv2),max(x[1] for x in pv2)]
 return {'handVisible':sum(x['visible'] for x in hs),'propVisible':sum(x['visible'] for x in ps),'faceVisible':sum(x['visible'] for x in fs),'contactOpen':inside(p) and not blocked(eye,cn,{hand,prop}),'contactXY':p[:2],'propProjectedBounds':bounds,'handSamples':hs,'propSamples':ps,'faceSamples':fs}
def gate05(f,shot):
 A,ab,av,an,g=whole_actor_physics(GR);P,pb,pv,pn=world_geometry([pillow]);F,fb,fv,fn=world_geometry(floors())
 tables=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Family table','Table walnut leg'))],key=lambda o:o.name);assert len(tables)==5
 hard=[];cloth=[]
 for o in tables:
  B,bb,bv,bn=world_geometry([o]);pairs=A.overlap(B);pp=P.overlap(B);dist=0 if pairs else nearest(av,bv,A,B)[0]
  hard.append({'object':o.name,'actorPairs':len(pairs),'actorMeshes':dict(Counter(an[i] for i,j in pairs)),'pillowPairs':len(pp),'actorClearance':round(dist,6)})
 for o in under_objects:
  if o.type=='MESH' and not o.hide_render and o.name.startswith(('Woven hanging','Sewn linen')):
   C,cb,cv,cn=world_geometry([o]);pairs=A.overlap(C);pp=P.overlap(C);cloth.append({'object':o.name,'actorPairs':len(pairs),'pillowPairs':len(pp)})
 mesh=hand_mesh_gate(GR,'R',pillow);vis=visible_gate(GR,'R',pillow,bpy.data.objects['Grandma face decal'])
 rec=lens_check(f,shot);co=dict(rec['contacts']);pg=pb[0][2]-fb[1][2];errors=[]
 # Hard native table and soft hanging cloth zero undesirable intersection, unchanged strict physical gate.
 if any(z['actorPairs'] or z['pillowPairs'] for z in hard+cloth):errors.append('native actor or pillow intersects actual table/cloth')
 if min(z['actorClearance'] for z in hard)<.04:errors.append('hard table clearance < .04')
 if g['actorFloorPairs'] or len(P.overlap(F)):errors.append('actual floor triangle intersection')
 if not .005<=g['actualFeetShinGap']<=.075 or g['fullGroundGap']<.005:errors.append('native actual kneeling floor support')
 if abs(pg-co['actual pillow floor gap'])>.002:errors.append('native pillow floor path mismatch')
 if mesh['glovePropPairs'] or mesh['gloveInsidePropNativeVertices']:errors.append('actual glove pillow penetration')
 if mesh['nativeGloveNonadjacentBodyPairs']:errors.append('actual glove nonadjacent body penetration')
 if co['release phase']==0 and not .002<=mesh['actualGlovePropGap']<=.056:errors.append('actual active contact outside original exterior .002..056')
 if f==686 and mesh['actualGlovePropGap']<.20:errors.append('actual final release < .20')
 if vis['handVisible']<4 or vis['propVisible']<4 or vis['faceVisible']<1:errors.append('native glove/pillow/face visibility')
 if co['release phase']==0 and not vis['contactOpen']:errors.append('actual active contact hidden')
 x1,y1,x2,y2=vis['propProjectedBounds']
 if not .025<=x1<x2<=.975 or not .025<=y1<y2<=.975:errors.append('native pillow clipped')
 table=next(o for o in tables if o.name=='Family table');_,tb,_,_=world_geometry([table])
 # The entire upper torso/head (not the reaching glove) must remain at the open table exterior.
 core=[o for o in actual_visible(GR) if any(x in o.name for x in ('Head','Torso','Silver bun','Spectacles'))]
 _,cb,_,_=world_geometry(core);coreClearance=cb[0][0]-tb[1][0]
 if coreClearance<.04:errors.append('mother head/torso not outside table edge')
 # Final pillow fully within tabletop footprint; actual initial outside and continuous move in.
 if f==686 and not (tb[0][0]<=pb[0][0]<pb[1][0]<=tb[1][0] and tb[0][1]<=pb[0][1]<pb[1][1]<=tb[1][1]):errors.append('final pillow not under tabletop')
 if rec['near_hits']:errors.append('native camera near hit')
 rec.update({'actualGround':g,'actualHardParts':hard,'actualSoftParts':cloth,'actualGrip':mesh,'visibility':vis,'actorBounds':ab,'nativePillowBounds':pb,'nativeTableBounds':tb,'actualOutsideCoreClearance':round(coreClearance,6),'nativePillowFloorGap':round(pg,6),'errors':errors})
 return rec
def gate08(f,shot):
 arm=next(o for o in actual_visible(DR) if o.name.endswith('RightUpperArm'))
 A,ab,av,an,g=whole_actor_physics(PR);B,bb,bv,bn,h=whole_actor_physics(DR);pairs=A.overlap(B)
 hand=next(iter(glove_group(PR,'L')));G,gb,gv,gn=world_geometry([hand]);hp=G.overlap(B)
 mesh=hand_mesh_gate(PR,'L',arm);vis=visible_gate(PR,'L',arm)
 rec=lens_check(f,shot);errors=[]
 if hp or pairs:errors.append('native father/elder hard triangle intersection')
 if mesh['glovePropPairs'] or mesh['gloveInsidePropNativeVertices']:errors.append('actual native shoulder penetration')
 if mesh['nativeGloveNonadjacentBodyPairs']:errors.append('native father glove self intersection')
 if not .002<=mesh['actualGlovePropGap']<=.065:errors.append('actual native exterior support outside .002..065')
 for p in (g,h):
  if p['actorFloorPairs'] or not .005<=p['actualFeetShinGap']<=.075 or p['fullGroundGap']<.005:errors.append('actual native grounded actor support')
 if vis['handVisible']<4 or not vis['contactOpen']:errors.append('actual native supporting palm contact hidden')
 if rec['near_hits']:errors.append('native camera near hit')
 rec.update({'actualFatherGround':g,'actualElderGround':h,'actualFatherHandElderPairs':len(hp),'actualFatherElderPairs':len(pairs),'hitPairs':dict(Counter(an[i]+' vs '+bn[j] for i,j in pairs)),'actualSupport':mesh,'visibility':vis,'errors':errors})
 return rec
shotid=os.environ['EP03_SIMPLE_SHOT'];assert shotid in ('s05','s08')
first,last,gate=(619,686,gate05) if shotid=='s05' else (841,922,gate08)
# All actual dense frame metrics first. No rendering if any actual physical or visibility gate fails.
rows=[]
for f in range(first,last+1):
 shot=stage(f);assert shot['id']==shotid
 rec=gate(f,shot);rows.append(rec)
 print('NATIVE SIMPLE',shotid,f,rec['errors'],flush=True)
(out/'dense-native-gate.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==last-first+1 and not any(r['errors'] for r in rows),'One fixed simpler exterior staging did not pass the exact native dense physical/visibility gate, HOLD'
for f in FR:
 assert first<=f<=last
 t0=time.monotonic();shot=stage(f);rec=gate(f,shot);assert not rec['errors']
 S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
 rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-t0,2),'path':Path(S.render.filepath).name})
 receipts.append(rec);print('NATIVE EXACT SIMPLE HQ FRAME',f,rec['sha256'],flush=True);(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diag,str(source),'exec'))
