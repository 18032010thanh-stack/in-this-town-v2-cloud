"""Sampled geometry/lens QA for the episode, based on original SoovWrld near.py.
No picture rendering, no motion export, no narration. Narrow physically mounted tread clearance iteration. Run with -- OUT 25 8 list FRAMES.
"""
from pathlib import Path
import json, math, numpy as np
# Use the current approved source staging, rig bake, scene, native props and effects.
src=Path(__file__).with_name('full_town.py').read_text(encoding='utf-8')
marker='# Validate exact native 24-fps cut receipts'
assert marker in src
exec(compile(src.split(marker,1)[0], 'full_town.py', 'exec'),globals())
cache={}
near=[];physical=[];temporal=[];reveal=[];planted=[];cue_trace=[]
rigs={'hero':SR,'dad':DR,'grandma':EXTRAS[0],'pip':EXTRAS[1]}
def visible_foot(rig):
 return [o for o in rig.children_recursive if o.type=='MESH' and not o.hide_render and any(k in o.name.lower() for k in ('foot','boot','shoe'))]
def skip_near(o):
 return o.type not in ('MESH','CURVE') or o.hide_render or o.name.startswith(('Mist','Smoke','Wave','Sea','Core','Ring')) or o in (F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.MIST,F.SMOKE,F.CORE,F.EYE,F.BED)
def native_near(frame,n):
 m=np.array(CAM.matrix_world);inv=np.linalg.inv(m)
 dg=bpy.context.evaluated_depsgraph_get()
 for o in S.objects:
  if skip_near(o): continue
  if o not in cache:
   try:
    eo=o.evaluated_get(dg);me=eo.to_mesh()
    a=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',a)
    cache[o]=np.c_[a.reshape(-1,3),np.ones(len(me.vertices))]
    eo.to_mesh_clear()
   except Exception: continue
  # Exact original near.py thresholds in evaluated world camera space.
  q=(cache[o]@(inv@np.array(o.matrix_world)).T)[:,:3];z=-q[:,2]
  ok=(z>.8)&(z<3.)&(abs(q[:,0])<z*.6)&(abs(q[:,1])<z*1.0)
  if ok.any():near.append({'frame':frame,'cut':n,'object':o.name,'near_z':float(z[ok].min()),'vertices':int(ok.sum())})
support_candidates=[]
def prepare_support(exclude):
 # Render-hidden props from earlier/later cuts remain in the viewport evaluated
 # scene. Repeated scene ray casts can skip coplanar visible support when a
 # hidden prop is hit first. Cast directly into only visible evaluated meshes.
 support_candidates.clear()
 dg=bpy.context.evaluated_depsgraph_get()
 for ob in S.objects:
  if ob.type!='MESH' or ob.hide_render or ob.name in exclude or ob.name.startswith(('Flame','Mist','Smoke','Sparks','Core','Droplets','Ring')) or ob in (F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.MIST,F.SMOKE,F.EYE):continue
  if not ob.name.startswith(('Port and quays','Festival platform','Climb foothold','Stair','Native quay service footing','Quay coach approach decking','Quay dam approach decking')):continue
  eo=ob.evaluated_get(dg);m=eo.matrix_world.copy();inv=m.inverted_safe()
  corners=[m@V(c) for c in eo.bound_box]
  if not corners:continue
  bbox=(min(c.x for c in corners),max(c.x for c in corners),min(c.y for c in corners),max(c.y for c in corners),min(c.z for c in corners),max(c.z for c in corners))
  support_candidates.append((ob.name,eo,m,inv,bbox))
def support_hit(x,y,z,exclude):
 origin=V((x,y,z+.12));world_down=V((0,0,-1));best=None
 for name,eo,m,inv,(x0,x1,y0,y1,z0,z1) in support_candidates:
  if not(x0-.002<=x<=x1+.002 and y0-.002<=y<=y1+.002 and z0<=origin.z+.002 and z1>=origin.z-10):continue
  local_down=inv.to_3x3()@world_down
  if local_down.length<1e-8:continue
  ok,loc,norm,index=eo.ray_cast(inv@origin,local_down.normalized(),distance=10*local_down.length)
  if not ok:continue
  # Undersides and steep sides cannot support a foot.
  wn=(inv.to_3x3().transposed()@norm).normalized()
  if wn.z<.45:continue
  world=m@loc
  if world.z<=origin.z+.003 and (best is None or world.z>best[1]):best=(name,float(world.z))
 return best
exclude={o.name for r in rigs.values() for o in r.children_recursive}
def sole_samples(o):
 # Use lowest actual evaluated FOOT mesh vertices, not a bounding-box center ray.
 dg=bpy.context.evaluated_depsgraph_get();eo=o.evaluated_get(dg);mesh=eo.to_mesh()
 xyz=[eo.matrix_world@v.co for v in mesh.vertices];eo.to_mesh_clear()
 if not xyz:return []
 low=min(v.z for v in xyz);pts=[v for v in xyz if v.z<=low+.09]
 if not pts:return []
 center=sum(pts,V((0,0,0)))/len(pts)
 picks=[min(pts,key=lambda p:p.x),max(pts,key=lambda p:p.x),min(pts,key=lambda p:p.y),max(pts,key=lambda p:p.y),min(pts,key=lambda p:(p-center).length)]
 uniq=[]
 for v in picks:
  if not any((v-w).length<.025 for w in uniq):uniq.append(v)
 return uniq
def foot_contact(frame,n,role,o):
 pts=sole_samples(o);details=[]
 for p in pts:
  hit=support_hit(p.x,p.y,p.z,exclude)
  gap=(p.z-hit[1]) if hit else None
  details.append({'point':[round(v,4) for v in p],'surface':hit[0] if hit else None,'gap':round(gap,4) if gap is not None else None})
 good=[q for q in details if q['gap'] is not None and abs(q['gap'])<=.10]
 # A foot with just one tiny edge ray is not a planted sole.
 mindemand=min(2,len(pts));support=bool(pts) and len(good)>=mindemand and len(good)/len(pts)>=.40
 return {'frame':frame,'cut':n,'role':role,'foot':o.name,'supported':support,'sample_count':len(pts),'contact_rays':len(good),'rays':details}

def actual_meshes(o):
 return [q for q in ([o] if o.type=='MESH' else o.children_recursive) if q.type=='MESH' and not q.hide_render]
def mesh_bvh(ob):
 from mathutils.bvhtree import BVHTree
 dg=bpy.context.evaluated_depsgraph_get();eo=ob.evaluated_get(dg);me=eo.to_mesh();xyz=[eo.matrix_world@v.co for v in me.vertices];idx=[tuple(p.vertices) for p in me.polygons];eo.to_mesh_clear()
 return (xyz,BVHTree.FromPolygons(xyz,idx)) if xyz and idx else ([],None)
def actual_grip(rig,prop,side='R'):
 # Compare evaluated actual hand surface to actual story prop; don't
 # confuse an arbitrary wrist bone center with a contact surface.
 label='RightHand' if side=='R' else 'LeftHand'
 hand=next((q for q in rig.children_recursive if q.type=='MESH' and label in q.name and not q.hide_render),None)
 wrist=F.bone(rig,side+'_Wrist',(0,-.20,0));hm=mesh_bvh(hand) if hand else ([],None)
 closest=None;touching_triangles=0;wrist_distance=None
 for ob in actual_meshes(prop):
  pts,tree=mesh_bvh(ob)
  if tree is None:continue
  hit=tree.find_nearest(wrist)
  if hit[3] is not None:wrist_distance=hit[3] if wrist_distance is None else min(wrist_distance,hit[3])
  if hm[1] is not None:
   overlaps=hm[1].overlap(tree);touching_triangles+=len(overlaps)
   if overlaps:closest=0.
   else:
    for p in hm[0]:
     hit=tree.find_nearest(p)
     if hit[3] is not None:closest=hit[3] if closest is None else min(closest,hit[3])
    for p in pts:
     hit=hm[1].find_nearest(p)
     if hit[3] is not None:closest=hit[3] if closest is None else min(closest,hit[3])
 return {'hand_mesh':hand.name if hand else None,'actual_surface_gap':round(closest,5) if closest is not None else None,'surface_intersection_pairs':touching_triangles,'wrist_surface_gap':round(wrist_distance,5) if wrist_distance is not None else None}
def obj_bounds(o):
 pts=[q.matrix_world@V(v) for q in actual_meshes(o) for v in q.bound_box]
 return {'min':[round(min(q[k] for q in pts),4) for k in range(3)],'max':[round(max(q[k] for q in pts),4) for k in range(3)]} if pts else None
def cue_state(fr,n,t):
 row={'frame':fr,'cut':n,'t':round(t,6)}
 if n=='s02d':
  cb=obj_bounds(cakeRoot);inter=[]
  for c in actual_meshes(cakeRoot):
   _,ctree=mesh_bvh(c)
   for stair in [o for o in props[n] if o.name.startswith('Stair') and not o.hide_render]:
    _,stree=mesh_bvh(stair)
    if ctree is not None and stree is not None:
     q=ctree.overlap(stree)
     if q:inter.append({'part':c.name,'stair':stair.name,'surface_intersections':len(q)})
  row.update({'phase':round(F.e(t,.36,.95),5),'cake_position':[round(x,4) for x in cakeRoot.matrix_world.translation],'cake_bounds':cb,'pre_release':t<=.36,'grip':actual_grip(DR,cakeRoot),'release_anchor':[round(x,4) for x in cake_release],'settled':abs(cakeRoot.location.z-cake_rest)<.002,'lower_support_z':round(cake_floor,5),'ground_gap':round(cb['min'][2]-cake_floor,5),'stair_intersections':inter})
 if n=='s07':
  tb=obj_bounds(torch);row.update({'phase':round(min(1,max(0,(t-1.56)/.69)),5),'torch_position':[round(x,4) for x in torch.matrix_world.translation],'torch_bounds':tb,'pre_release':t<=1.56,'grip':actual_grip(DR,torch),'release_anchor':[round(x,4) for x in torch_release],'settled':t>=2.25,'stage_surface_z':.4,'stage_gap':round(tb['min'][2]-.4,5)})
 if n=='s07c':row.update({'water_visible':not F.SEA.hide_render,'expected_visible':t>=4.78,'water_bounds':obj_bounds(F.SEA)})
 if n=='s08b':
  row.update({'water_visible':not F.SEA.hide_render,'water_bounds':obj_bounds(F.SEA),'water_level_expected':round(.12+.48*F.e(t,.39,2.16),5),'flames':[{'key':k,'visible':not F.FL[k][0].hide_render,'scale':round(F.FL[k][0].scale.x,5)} for k in ['fire0','fire1']],'expected_flames_visible':t<2.30})
 if n in ['s04','s04c']:
  row['notice_posts']=[{'name':o.name,'bounds':obj_bounds(o)} for o in props[n] if o.name.startswith(('Notice board backing','Notice support pedestal','Notice timber post','Notice cross brace'))]
 return row

for fr in F.FR:
 n,s0,s1=shot(fr);t=(fr-s0)/24;T=(fr-1)/24;S.frame_set(fr);bpy.context.view_layer.update();update(n,t,T);bpy.context.view_layer.update()
 native_near(fr,n)
 prepare_support(exclude)
 cue_trace.append(cue_state(fr,n,t))
 for role,rig in rigs.items():
  if role=='hero' and pose(n,t,T,'hero')[1].y>=50:continue
  if role=='dad' and pose(n,t,T,'dad')[1].y>=50:continue
  if role in ('grandma','pip') and n not in crowd_cuts:continue
  feet=[foot_contact(fr,n,role,o) for o in visible_foot(rig)];physical.extend(feet)
  required=1 if n in ('s01b','s02d') or (n=='s03b' and role=='dad') else 2
  expected=None
  if n=='s06b' and role=='hero':
   _,tar=climb_contacts(t);expected=[side for side,(_,attached) in tar.items() if attached];required=len(expected)
   for side,(target,attached) in tar.items():
    h=sole_center(SR,side);xyz=foot_vertices(SR,side);inner=[]
    for rung in [o for o in props[n] if o.name.startswith('Climb foothold') and not o.hide_render]:
     bb=[rung.matrix_world@V(w) for w in rung.bound_box];lo=V(tuple(min(v[i] for v in bb) for i in range(3)));hi=V(tuple(max(v[i] for v in bb) for i in range(3)))
     # Count true evaluated foot vertices strictly inside a tread's solid
     # interior. Exclude shallow .035 bevel/top contact, not deep collision.
     count=sum(all(lo[i]+.035<v[i]<hi[i]-.035 for i in range(3)) for v in xyz)
     if count:inner.append({'rung':rung.name,'interior_vertices':count})
    temporal.append({'frame':fr,'cut':n,'foot':side,'planted':attached,'target_gap':round((h-target).length,5),'target_xyz':[round(v,4) for v in target],'actual_xyz':[round(v,4) for v in h],'rung_solid_interior':inner})
   supported=sum(f['supported'] for f in feet if ('L' if 'LeftFoot' in f['foot'] else 'R') in expected)
  else:supported=sum(x['supported'] for x in feet)
  planted.append({'frame':fr,'cut':n,'role':role,'required_planted_feet':required,'expected_side':expected,'supported_feet':supported,'pass':supported>=required})
 if n=='s05c':
  front=-2.421+1.65*F.e(progress(n,t))
  for hd in ['L_Wrist','R_Wrist']:
   H=F.bone(DR,hd,(0,-.25,0));dx=max(0,abs(H.x)-1.775);dz=max(0,abs(H.z-4.282)-.16);dy=abs(H.y-front)
   temporal.append({'frame':fr,'cut':n,'hand':hd,'finite_surface_gap':round(math.sqrt(dx*dx+dy*dy+dz*dz),5)})
 if n=='s08':
  spin,targets=valve_contacts(t);attached_group=[]
  for side,(target,attached,theta) in targets.items():
   H=F.bone(SR,side+'_Wrist',(0,-.25,0));d=H-valve.location;target_gap=(H-target).length
   radial=math.hypot(math.hypot(d.x,d.z)-1.314,d.y);actual=math.atan2(-d.z,d.x)
   row={'frame':fr,'cut':n,'hand':side+'_Wrist','attached':attached,'target_gap':round(target_gap,5),'radial_gap':round(radial,5),'hand_angle':round(actual,4),'planned_angle':round(math.atan2(sin(theta),cos(theta)),4),'wheel_angle':round(spin,4)}
   temporal.append(row)
   if attached:attached_group.append(target_gap)
  temporal.append({'frame':fr,'cut':n,'type':'at_least_one_attached_contact','pass':bool(attached_group) and min(attached_group)<.10})
 if n=='s07c':
  reveal.append({'frame':fr,'seconds':round(t,3),'lake_visible':not F.SEA.hide_render,'expected':t>=4.78})
 print('SAMPLE',fr,n,'t',round(t,3),flush=True)
root=Path(F.OUT);root.mkdir(parents=True,exist_ok=True)
report={'status':'sampled native near/lens and named geometric checks only; no motion/audio approval','frames':F.FR,'cut_count':len(set(shot(f)[0] for f in F.FR)),'support_method':'evaluated visible-only upward-facing structural support raycast; same sole vertices/.10 & >=2/>=.40 thresholds; climb checks specifically planned planted side','near_threshold':'original near.py z>.8 <3, abs(x)<.6z abs(y)<z','near_hits':near,'foot_support':physical,'planted_phase':planted,'named_contact_timeline':temporal,'dam_reveal':reveal,'critical_cue_trace':cue_trace}
(root/'sampled-qa.json').write_text(json.dumps(report,indent=2))
print('NEAR_HITS',len(near),'FOOT_SAMPLES',len(physical),'PLANTED_FAIL',sum(not x['pass'] for x in planted),'HAND_SAMPLES',len(temporal),'REVEAL',reveal,flush=True)
