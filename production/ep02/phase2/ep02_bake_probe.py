"""Deferred native SoovWrld motion bake candidate; DO NOT execute before owner and root full gate.
Adaptation of author kit/film.py bake() at pin 6421b59570ba16600e6f3c11634ad59cf73e80cb.
Motion sample keys at f±1, f±.49, f, clipped to each actual subshot, so .42-shutter never smears a cut.
Requires the adjacent integration patch. No render/export is performed here.
"""
def ep02_beat_frame(f):
    n=max(1,min(2880,int(math.floor(float(f)+.5))))
    time=(n-1)/24
    return next((q for q in CUTS if q['start']<=time<q['end']),CUTS[-1])
def ep02_bake_motion(frames):
    frames=sorted(set(map(int,frames)))
    assert frames and min(frames)>=1 and max(frames)<=2880
    want=set()
    for f in frames:
        shot=ep02_beat_frame(f)['id']
        for x in (f-1,f-.49,float(f),f+.49,f+1):
            if .5<=x<=2880.49 and ep02_beat_frame(x)['id']==shot:want.add(round(x,2))
    CAM.animation_data_clear();CAM.data.animation_data_clear();CAM.rotation_mode='QUATERNION';prev=None
    key_count=0
    for frame in sorted(want):
        q=update(frame,near_only=True)
        assert q['id']==ep02_beat_frame(frame)['id']
        rot=CAM.rotation_quaternion.copy()
        if prev is not None and rot.dot(prev)<0:rot.negate()
        CAM.rotation_quaternion=rot;prev=rot.copy()
        CAM.keyframe_insert(data_path='location',frame=frame)
        CAM.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        CAM.data.keyframe_insert(data_path='lens',frame=frame)
        CAM.data.keyframe_insert(data_path='dof.focus_distance',frame=frame)
        CAM.data.keyframe_insert(data_path='dof.aperture_fstop',frame=frame)
        # Armature bone rotations/hips are keyed by original rig.insert_bone_keyframe
        # at EP02_FRAMEKEY inside pose(). Preserve original rig, attachments, face atlas.
        for rig in active:
            rig.keyframe_insert(data_path='location',frame=frame)
            rig.keyframe_insert(data_path='scale',frame=frame)
        # Stage props keyed across shutter samples, not rebuilt or rig substituted.
        for o in (ball,gate,bus,cup,slippers,*pile.children):
            if o.hide_render:continue
            o.keyframe_insert(data_path='location',frame=frame)
            o.keyframe_insert(data_path='rotation_euler',frame=frame)
            o.keyframe_insert(data_path='scale',frame=frame)
            key_count+=3
    # Match author linear interpolated camera/pose tracks after dense bake.
    from rig import action_curves
    for o in (CAM,CAM.data,R,D,P,P2,G,ball,gate,bus,cup,slippers,*pile.children):
        for fc in action_curves(o):
            for point in fc.keyframe_points:point.interpolation='LINEAR'
    return {'render_frames':len(frames),'baked_subsamples':len(want),'prop_keys':key_count,'cut_safe':True,'range':[frames[0],frames[-1]]}


# Read only author-near evaluated mesh and actual deck ray helpers, not its rendering/loop.
helper=Path('ep02_near.py').read_text().split('for f in F.FR:')[0]
exec(compile(helper,'ep02_near_helpers','exec'))
def frame_set_float(f):
 S.frame_set(int(math.floor(f)),subframe=float(f)-math.floor(f));bpy.context.view_layer.update()
def mat_obj(o):return np.array(o.matrix_world,dtype=float).reshape(-1)
def snapshot(rigs=None,props=None):
 if rigs is None:rigs=[r.name for r in active]
 if props is None:props=[o.name for o in (ball,gate,bus,cup,slippers,*pile.children) if not o.hide_render]
 vals={'camera':mat_obj(CAM),'lens':np.array([CAM.data.lens,CAM.data.dof.focus_distance,CAM.data.dof.aperture_fstop])}
 for name in rigs:
  r=bpy.data.objects[name]
  vals['rig:'+name]=mat_obj(r)
  for bone in r.pose.bones:vals['bone:'+name+':'+bone.name]=np.array(r.matrix_world@bone.matrix,dtype=float).reshape(-1)
 for name in props:
  o=bpy.data.objects[name];vals['prop:'+name]=mat_obj(o)
 return rigs,props,vals
def selected_samples(frames):
 want=set()
 for f in frames:
  shot=ep02_beat_frame(f)['id']
  for x in (f-1,f-.49,f,f+.49,f+1):
   if .5<=x<=2880.49 and ep02_beat_frame(x)['id']==shot:want.add(round(x,2))
 return sorted(want)
def float_contact(rigs,props,f):
 dg=bpy.context.evaluated_depsgraph_get();flags=[];soles={};wheels={}
 for name in rigs:
  rig=bpy.data.objects[name];data=[]
  for o in rig.children_recursive:
   if o.type=='MESH' and not o.hide_render:
    try:data.append(verts_world(o,dg)[:,:3])
    except Exception:pass
  if not data:continue
  a=np.concatenate(data);allgaps=[]
  for side in ('L','R'):
   c=np.array(F.bone(rig,side+'_Ankle',(0,0,0)),dtype=float);sel=((a[:,0]-c[0])**2+(a[:,1]-c[1])**2)<(.95*max(.7,float(rig.scale.x)))**2;sel&=(a[:,2]<c[2]+.24)&(a[:,2]>c[2]-1.8)
   if not sel.any():continue
   x=a[sel];sole=x[x[:,2]<=float(x[:,2].min())+.08];sole=sole[np.linspace(0,len(sole)-1,min(16,len(sole)),dtype=int)]
   for v in sole:
    mark=roadZ(v[0]-8.) if name in (D.name,P.name,P2.name) and v[1]<-3.7 else .14
    hit=floor_hit(float(v[0]),float(v[1]),mark)
    if hit:allgaps.append(float(v[2]-hit[0]))
  if not allgaps:flags.append({'who':name,'kind':'no-sole-support'});continue
  best=min(allgaps,key=abs);soles[name]={'rays':len(allgaps),'nearest':round(best,4),'min':round(min(allgaps),4)}
  if best<-.40 or best>.45 or min(allgaps)<-.40:flags.append({'who':name,'kind':'sole-gap','min':round(min(allgaps),4),'nearest':round(best,4)})
 if bus.name in props:
  for o in bus.children:
   if o.type!='MESH' or not o.name.startswith('Black tire'):continue
   a=verts_world(o,dg);x=a[np.argmin(a[:,2]),:3];ground=roadZ(x[0]-8.);hit=floor_hit(float(x[0]),float(x[1]),ground);gap=float(x[2]-(hit[0] if hit else ground))
   wheels[o.name]={'gap':round(gap,4),'support':bool(hit)}
   if not hit or gap<-.45 or gap>(.64 if ep02_beat_frame(f)['id']=='07c' else .42):flags.append({'who':o.name,'kind':'wheel-gap','gap':round(gap,4)})
 # Actual lens test at baked camera: exact author near.py thresholds for near and clip.
 ci=np.linalg.inv(np.array(CAM.matrix_world));near=[];clip=[]
 for o in S.objects:
  if o.type not in ('MESH','CURVE') or o.hide_render or o.name.startswith(('Mist','Smoke','Wave','Sea','Core','Ring')) or o in (F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.MIST,F.SMOKE,F.CORE,F.EYE,F.BED):continue
  ev=o.evaluated_get(dg);mat=np.array(ev.matrix_world);bb=np.c_[np.array(ev.bound_box),np.ones(8)]@(ci@mat).T;z=-bb[:,2]
  if z.max()<=0 or z.min()>=3.:continue
  try:v=(verts_world(o,dg)@ci.T)[:,:3]
  except Exception:continue
  z=-v[:,2];fr=(abs(v[:,0])<z*.6)&(abs(v[:,1])<z*1.0);h=(z>.8)&(z<3)&fr;c=(z>0)&(z<=.8)&fr
  if h.any():near.append([o.name,round(float(z[h].min()),4)])
  if c.any():clip.append([o.name,round(float(z[c].min()),4)])
 if clip:flags.append({'who':'camera','kind':'near-clip','objects':clip})
 return {'soles':soles,'wheels':wheels,'near':near,'flags':flags}
def contacts_on_stage(f):
 q=ep02_beat_frame(f);key=q['id'];out={}
 contact=[]
 if key in ('03a','06b') and .20<((f-1)/24-q['start'])/q['duration']<.37:contact.append((R,'RightFoot',ball,.72))
 if key=='01c':contact.append((G,'RightHand',ball,.72))
 if key=='03b':contact.append((P,'LeftHand',ball,.72))
 if key=='05c':contact.extend(((R,'RightHand',ball,.72),(R,'LeftHand',ball,.72)))
 for rig,part,prop,r in contact:
  trees,c,labels=limb_surface(rig,part)
  signed=surface_gap(trees,V(prop.matrix_world.translation),r) if trees else None
  out[rig.name+':'+part]={'signed_surface_gap':round(signed,5) if signed is not None else None,'meshes':labels,'ball_or_prop_center':[round(x,4) for x in prop.matrix_world.translation]}
 if key=='05a':
  trees,_,labels=limb_surface(D,'RightHand');gaps=[];depths=[];overlap=0
  if trees:
   dg=bpy.context.evaluated_depsgraph_get()
   for o in cup.children_recursive:
    if o.type!='MESH' or o.hide_render:continue
    ev=o.evaluated_get(dg);mesh=ev.to_mesh()
    try:
     co=[ev.matrix_world@v.co for v in mesh.vertices];poly=[tuple(q.vertices) for q in mesh.polygons]
     if not co or not poly:continue
     bt=BVHTree.FromPolygons(co,poly,all_triangles=False)
     for tree in trees:
      overlap+=len(tree.overlap(bt))
      for v in co:
       h,n,_,dist=tree.find_nearest(v)
       if dist is None:continue
       gaps.append(float(dist));depths.append(max(0.,float(-(v-h).dot(n))))
    finally:ev.to_mesh_clear()
  out['Dad_Rig:cup']={'meshes':labels,'closest_vertex_gap':round(min(gaps),5) if gaps else None,'triangle_overlap_pairs':overlap,'max_vertex_interior_depth':round(max(depths),5) if depths else None}
 return out
def reveal_geometry(frame,key):
 if key=='01c':
  def bb(points):
   q=[world_to_camera_view(S,CAM,v) for v in points]
   return [round(min(v.x for v in q),4),round(max(v.x for v in q),4),round(min(v.y for v in q),4),round(max(v.y for v in q),4)]
  head={k:bb(v) for k,v in mystery_head_boxes().items()};ballbb=bb(mystery_ball_points())
  return {'head_parts':head,'head_intersections':[k for k,v in head.items() if mystery_intersects(v)],'ball_box':ballbb,'ball_inside':min(ballbb[0],ballbb[2])>=.04 and max(ballbb[1],ballbb[3])<=.96,'other_body_gap_min':round(min(mystery_other_clearances(ball.matrix_world.translation).values()),5)}
 if key not in ('08a','08b'):return {}
 def proj(p):
  q=world_to_camera_view(S,CAM,V(p));return {'x':round(q.x,4),'y':round(q.y,4),'depth':round(q.z,4),'in_frame':bool(q.z>0 and 0<=q.x<=1 and 0<=q.y<=1)}
 return {'slippers_visible':not slippers.hide_render,'slippers':[proj(o.matrix_world.translation) for o in slippers.children if not o.hide_render],'owner_head':proj(F.bone(G,'Head',(0,0,0))),'hero_head':proj(F.bone(R,'Head',(0,0,0))) if key=='08b' else None,'reaction_after_praise':bool((frame-1)/24>116.)}
frames=sorted(set(F.FR));want=selected_samples(frames);expected={}
# Direct stage numeric reference for exactly these shutter samples. Store visibility and pose after actual view-layer update.
for f in want:
 q=update(f,near_only=True);rig_names,prop_names,values=snapshot()
 expected[f]=(rig_names,prop_names,values,contacts_on_stage(f),q['id'])
# Clear keyframes from the direct reference to compare an independent actual bake.
for o in (CAM,CAM.data,R,D,P,P2,G,ball,gate,bus,cup,slippers,*pile.children):o.animation_data_clear()
baked=ep02_bake_motion(frames);rows=[];worst=0
# IMPORTANT: stage once for visibility state of each shot, then re-evaluate actual keys at float frame.
# Do not call stage during sampled comparison: direct stage would overwrite evaluated transforms.
for f in want:
 rig_names,prop_names,ex,contact,key=expected[f];frame_set_float(f)
 # set hidden flags from reference only (doesn't alter pose or keyframes).
 for r in (R,D,P,P2,G):see(r,r.name in rig_names)
 for o in (ball,gate,bus,cup,slippers):see(o,o.name in prop_names)
 see(pile,any(o.name in prop_names for o in pile.children))
 for o in pile.children:see(o,o.name in prop_names)
 bpy.context.view_layer.update();_,_,got=snapshot(rig_names,prop_names);errors={k:float(np.max(np.abs(got[k]-v))) for k,v in ex.items() if k in got}
 e=max(errors.values(),default=0);worst=max(worst,e);contacts=contacts_on_stage(f);q=float_contact(rig_names,prop_names,f)
 rows.append({'frame':f,'shot':key,'matrix_max_error':round(e,8),'matrix_worst':max(errors,key=errors.get) if errors else None,'same_pose':e<.002,'contact':q,'prop_contact_direct':contact,'prop_contact_baked':contacts,'ball_center':[round(x,4) for x in ball.matrix_world.translation],'gate_angle':round(gate.rotation_euler.z,4),'bus_center':[round(x,4) for x in bus.matrix_world.translation],'reveal':reveal_geometry(f,key),'at_proof':f in frames})
# The renderer remains gated. Native motion blur samples all verified transforms; no image emitted here.
out={'native_author':'6421b59570ba16600e6f3c11634ad59cf73e80cb','gate':'closed; numeric bake only; never called bpy.ops.render','selected_frames':frames,'sample_count':len(want),'bake':baked,'max_matrix_error':round(worst,8),'bad_pose':sum(not r['same_pose'] for r in rows),'near_contact_flags':sum(len(r['contact']['flags']) for r in rows),'rows':rows}
Path(F.OUT).mkdir(parents=True,exist_ok=True);(Path(F.OUT)/'bakeqa.json').write_text(json.dumps(out,indent=2));print('BAKE_QA_SAMPLES',len(want),'BAD_POSE',out['bad_pose'],'CONTACT_FLAGS',out['near_contact_flags'],'MAX_MATRIX_ERROR',out['max_matrix_error'])
