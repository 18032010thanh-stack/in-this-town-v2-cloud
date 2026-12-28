"""Isolated R1 repair layer: actual evidence-driven shot staging and camera.
Only stills, not motion; base proof retained. First dependency groups: boat/quay,
face-radio, fitted prop inserts, exterior clearance and actual contact.
"""
from bpy_extras.object_utils import world_to_camera_view
OLD_LOCAL_MARK=local_mark;OLD_ACTOR_INFO=actor_info;OLD_CAM_AT=cam_at;OLD_UPDATE=update;OLD_BAKE=bake
OLD_AS,OLD_AD,OLD_AM,OLD_AP=act_s,act_d,mom_pose,pip_pose
# Explicit first repair-class camera intents, each from the approved storyboard.
R1_MODES={
'02.3':'boat-wide','02.4':'boat-wave','03.1':'tower-ots','03.3':'radio-close','03.4':'radio-close',
'04.2':'tide-marker','04.3':'ledger-insert','04.4':'radio-close','05.1':'dock-wide','05.2':'group-wide',
'06.1':'bench-wide','06.2':'group-wave','06.3':'face-close','06.4':'bench-wide',
'07.1':'sign-wide','07.2':'rope-wide','07.3':'exterior-wide','07.4':'exterior-wide',
'08.1':'exterior-wide','08.2':'station-wide','08.4':'door-sequence',
}
R1_SHOTS=set(R1_MODES)
# Supported physical apron moves lower standing actors outside existing balcony overhang.
repair_apron=group('R1 outer timber landing outside balcony');repair_apron.parent=ext
plank_floor(repair_apron,12.0,3.60,.0,(0,7.92))
for xx in (-4.8,4.8):
 for yy in (6.85,9.0):
  cube('R1 landing timber pilings',(xx,yy,-1.45),(.45,.45,2.95),wood2,.055,repair_apron)
# New ground-level traveler sign, not a floating text card.
repair_sign=group('R1 storm route marker');repair_sign.parent=ext
cube('R1 sign post',(-3.9,7.3,1.45),(.24,.24,2.9),wood2,.04,repair_sign)
cube('R1 sign painted timber',(-3.9,7.3,3.3),(2.25,.2,.95),slate2,.07,repair_sign)
textmesh('R1 sign reserve battery','PIN DỰ PHÒNG',.17,(-3.9,7.42,3.42),repair_sign,cream)
textmesh('R1 sign route up','LÊN GÁC ↑',.18,(-3.9,7.42,3.13),repair_sign,cream)
# Gauge stands on dry quay and visibly contrasts water, with actual level stripes.
tide_gauge=group('R1 harbor tide gauge');tide_gauge.location=V((3.1,-.3,0))
cube('Tide gauge bolted base',(0,0,.20),(.85,.7,.40),navy,.055,tide_gauge)
cube('Tide gauge timber post',(0,0,2.30),(.42,.40,4.25),wood2,.05,tide_gauge)
for z in (1.0,1.8,2.6,3.4,4.2):
 cube('Tide measured mark',(0,.24,z),(.64,.09,.13),cream if z<3 else signalred,.025,tide_gauge)
textmesh('Tide danger label','MỰC NƯỚC',.15,(0,.30,4.04),tide_gauge,cream)
# Receiver at working waist height, physically supported on a timber bench.
repairbench=group('R1 dock signal workbench')
cube('R1 workbench top',(0,0,2.28),(4.4,1.8,.24),deck,.09,repairbench)
for xx in (-1.75,1.75):
 for yy in (-.64,.64):cube('R1 workbench leg',(xx,yy,1.23),(.25,.24,2.0),wood2,.035,repairbench)
cube('R1 failed relay body',(0,0,2.72),(1.75,.95,.68),navy,.1,repairbench)
cube('R1 relay switch panel',(0,.50,2.75),(1.4,.08,.51),dark,.03,repairbench)
for xx in (-.42,.42):cyl('R1 relay brass screw',(xx,.57,2.78),.10,.18,copper,repairbench,(pi/2,0,0))
cube('R1 receiver small status light',(0,.57,2.65),(.4,.09,.13),orange,.024,repairbench)
wirec=bpy.data.curves.new('R1 relay actual flexible wire','CURVE');wirec.dimensions='3D';wirec.bevel_depth=.043;wirec.bevel_resolution=2
wsp=wirec.splines.new('POLY');wsp.points.add(4)
wireob=bpy.data.objects.new('R1 relay cable attached to hand terminals',wirec);S.collection.objects.link(wireob);wireob.data.materials.append(copper)
R1_EXTRA=[repair_sign,repair_apron,tide_gauge,repairbench]
tower=O['Lighthouse'];tower_original={i:m for i,m in enumerate(tower.data.materials) if m.name in ('window','sun')}
tower_off={}
for i,m in tower_original.items():
 mm=m.copy();mm.name='R2 tower unlit '+m.name
 for nd in mm.node_tree.nodes:
  if nd.type=='BSDF_PRINCIPLED':
   nd.inputs['Emission Strength'].default_value=0.;nd.inputs['Base Color'].default_value=lin('143542')
  elif nd.type=='EMISSION':nd.inputs['Strength'].default_value=0.
 tower_off[i]=mm
# Radio's real status indicator; darkness is made visible by the same face-held hardware.
rxdisplay=next(o for o in mr.children if o.name.startswith('Mother boat radio display'))
rxnormal=rxdisplay.data.materials[0];rxoff=material('R2 radio no signal dark glass','182938',.26,.12,0)
repair_sign.location=V((-.35,1.65,0))

for g in R1_EXTRA:gv(g,False)
visible(wireob,False)
# Actors never stand beneath a head-height solid overhang in wide exterior shots.
def local_mark(n,role):
 p=OLD_LOCAL_MARK(n,role)
 if n not in R1_SHOTS:return p
 d=DIRECTION[n];stage=d['stage']
 if stage in ('quay','reunion','dawn'):
  if role=='S':p=V((0,.55,.38))
  elif role=='D':p=V((-3.05,-.35,.38))
  elif role=='M':p=V((3.05,-.35,.38))
 if n=='03.3':
  p=V((.65,.55,1.43)) if role=='M' else V((-2.35,-1.7,1.48))
 elif n=='03.4':
  p=V((.35,.65,1.48)) if role=='D' else V((2.1,-1.45,1.43))
 if n=='04.2' and role=='S':p=V((-.7,0,.38))
 if n=='05.1':
  # Two actors supported on actual boat deck near outer quay rather than hovering at stairs.
  p=V((-1.3,-5.1,1.48)) if role=='D' else V((1.35,-5.8,1.48))
 if n=='06.1' or n=='06.4':
  if role=='D':p=V((-2.15,-.8,.38))
  elif role=='S':p=V((1.95,-.75,.38))
  elif role=='M':p=V((4.25,-.2,.38))
 if stage=='exterior' and role in ('S','D','M') and n!='08.4':
  p=V({'S':(.55,7.10,.15),'D':(-2.8,7.7,.15),'M':(3.55,7.7,.15)}[role])
  if n=='07.1' and role=='S':p=V((-.25,7.05,.15))
 return p
# Pose-specific intent with improved eyelines and hand movement. Preserve unmodified passed shots.
def actor_info(role,n,t,T):
 A,p,fa=OLD_ACTOR_INFO(role,n,t,T)
 if n not in R1_SHOTS:return A,p,fa
 d=DIRECTION[n];lead=role==d['lead'];br=1.3*sin(tau*.42*T);dur=max(.1,(d['end']-d['start']+1)/24);a=e(t,.30,dur*.55);b=hit(t,.2,dur*.55,dur*.92)
 # Old actor_info invokes modified local_mark so p already represents the repaired ground marks.
 if n=='02.3' and role=='D':
  A=biped(yaw=162,lean=10+br,pitch=-5,l=(-8,11,0),le=-10,r=(-14,13,0),re=-27,lk=14,rk=16,spread=10);fa=1
 elif n=='02.3' and role=='M':
  A=biped(yaw=168,lean=2+br,pitch=-4,l=(-23,11,0),le=-35,r=(-12,13,0),re=-18,lk=9,rk=9,spread=6);fa=5
 elif n=='02.4':
  A=biped(yaw=4,lean=8+br,pitch=-12-7*b,r=(-20-38*a,12,0),re=-32,l=(-18,11,0),le=-29,lk=17,rk=16,spread=9);fa=14 if role!='D' else 1
 elif n=='03.1':
  A=biped(yaw=175,lean=4+br,pitch=-11,r=(-23-55*a,8,0),re=-32+20*a,l=(-15,12,0),le=-18,lk=10,rk=11,spread=7);fa=14 if role!='D' else 1
 elif n in ('03.3','04.4') and lead:
  A=biped(yaw=168,lean=5+br,pitch=3-7*b,l=(-44-9*a,12,0),le=-57,r=(-22-30*a,8,0),re=-43-15*b,lk=9,rk=9,spread=8);fa=5 if role!='D' else 6
 elif n=='03.4' and role=='D':
  A=biped(yaw=170,lean=7+br,pitch=25,turn=-12,l=(-37,10,0),le=-55,r=(-12,14,0),re=-20,lk=10,rk=10,spread=8);fa=6
 elif n=='04.2' and role=='S':
  A=biped(yaw=125,lean=9+br,pitch=4,turn=14,r=(-27-45*a,7,0),re=-22,l=(-28,10,0),le=-54,lk=11,rk=11,spread=8);fa=14
 elif n=='04.3' and role=='D':
  A=biped(yaw=168,lean=8+br,pitch=14,l=(-50,8,0),le=-65,r=(-48,10,0),re=-58,lk=10,rk=10,spread=8);fa=6
 elif n=='05.1':
  A=biped(yaw=156,lean=9+br,pitch=-4,l=(-35-8*a,10,0),le=-53,r=(-37-9*a,10,0),re=-52,lk=17,rk=15,spread=10);fa=1 if role=='D' else 14
 elif n=='05.2' and role=='S':
  p+=V((0,-.55*(1-a),0));A=biped(yaw=150,lean=8+br,r=(-20-28*a,14,0),re=-32,l=(-14,12,0),le=-28,lk=10+12*b,rk=10,spread=8);fa=14
 elif n in ('06.1','06.4') and role in ('S','D'):
  A=biped(yaw=168,lean=(16 if n=='06.4' and role=='S' else 8)+br,pitch=15,l=(-38-14*a,10,0),le=-48,r=(-43-10*a,10,0),re=-46,lk=22 if n=='06.4' and role=='S' else 13,rk=18 if n=='06.4' and role=='S' else 13,spread=9);fa=22 if role=='S' else 17
 elif n=='06.3' and role=='D':
  A=biped(yaw=166,lean=3+br,pitch=8-9*a,r=(-25-30*a,16,0),re=-28-20*a,l=(-21-24*a,15,0),le=-24-24*a,lk=10,rk=10,spread=8);fa=6
 elif n=='07.1' and role=='S':
  A=biped(yaw=240,lean=7+br,pitch=-9,turn=-12,r=(-27-50*a,10,0),re=-30+14*a,l=(-20,12,0),le=-29,lk=9,rk=9,spread=7);fa=14
 elif n in ('07.3','07.4') and role in ('D','S'):
  A=biped(yaw=160 if role=='D' else 175,lean=8+br,pitch=3,r=(-30-15*b,10,0),re=-43,l=(-35-14*b,10,0),le=-49,lk=14,rk=11,spread=9);fa=1 if role=='D' else 14
 if role=='S':A=cape(A,T,1.05,.17*b)
 return A,p,fa
# Only special representative 08.2 wide approach has changed lower marks; late lock insert remains supported and exact old contact solver.
def act_s(n,t,T):
 A,p,fa,*extra=OLD_AS(n,t,T)
 if n=='08.2' and t<4.30:
  p=p+V((-.35,2.9*(1-e(t,3.2,4.3)),0))
 return A,p,fa,extra[0] if extra else 0
def act_d(n,t,T):
 A,p,fa=OLD_AD(n,t,T)
 if n=='08.2':p=p+V((0,2.8,0))
 return A,p,fa
def mom_pose(n,t,T):
 A,p,fa=OLD_AM(n,t,T)
 if n=='08.2':p=p+V((0,2.65,0))
 return A,p,fa
def pip_pose(n,t,T):return OLD_AP(n,t,T)
# NEW helper: explicit support before prop action, plus actual camera rekey below.
def update(f):
 OLD_UPDATE(f)
 n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS
 for i,mat0 in tower_original.items():tower.data.materials[i]=tower_off[i] if n=='03.1' else mat0
 rxdisplay.data.materials[0]=rxoff if n=='03.3' and t>2.7 else rxnormal
 for g in R1_EXTRA:gv(g,False)
 visible(wireob,False)
 if n not in R1_SHOTS:return
 d=DIRECTION[n];c=base_center(n)
 if d['stage']=='exterior' and n!='08.4':
  gv(repair_apron,True)
  # Golden bounced practical light reaches lower apron actors; keep cold rim from harbor.
  light(WARM,EXT+V((-4.6,11.7,5.6)),1100,'ffab68',EXT+V((0,7.5,3.3)))
  light(FILL,EXT+V((4.8,11.4,6.2)),260,'7db6f4',EXT+V((0,7.5,3.5)))
  if n=='07.1':gv(repair_sign,True);gv(signprop,False)
 if n=='03.1':
  visible(O['Lighthouse'],True)
  for ch in O['Lighthouse'].children_recursive:visible(ch,True)
 if n=='04.2':
  tide_gauge.location=c+V((3.15,.65,.38));gv(tide_gauge,True)
 if n=='05.1':
  boat.location=c+V((0,-8.0,.0));gv(boat,True)
  # Rope actual hand to shore post (real curve).
  r=bone(DR,'R_Wrist',(0,-.1,-.40));a=c+V((4.9,-2.5,1.40));visible(ROPE_STAIR,True)
  for i,q in enumerate((r,r.lerp(a,.35)+V((0,0,-.18)),r.lerp(a,.75)+V((0,0,-.10)),a)):spl.points[i].co=(*q,1)
 if n in ('06.1','06.4'):
  repairbench.location=c+V((0,1.0,.38));gv(repairbench,True)
  show_prop(toolsprop,c+V((1.35,1.0,2.92)))
  rw=bone(SR,'R_Wrist',(0,-.1,-.4));lw=bone(DR,'L_Wrist',(0,-.1,-.4));terminal=c+V((.42,1.57,3.16))
  for i,q in enumerate((lw,lw.lerp(terminal,.65),terminal,terminal.lerp(rw,.65),rw)):wsp.points[i].co=(*q,1)
  visible(wireob,True)
 # Explicit wide-visible actor bodies restore from original shot-specific hides when needed.
# Camera geometry: fit actual evaluated actor rig bounds or lead face/held prop, with source-preserving keyframes.
def role_rig(role):
 return {'S':SR,'D':DR,'M':MOM,'P':PIP,'N':NEIGHBOR,'A':FRIEND_A,'B':FRIEND_B}[role]
def actor_bounds(rr):
 pts=[]
 for ob in rr.children_recursive:
  if ob.type=='MESH' and max(ob.dimensions)>.05:
   pts += [ob.matrix_world@V(x) for x in ob.bound_box]
 return pts
def headpoint(rr):
 # Head bone is lower center; average actual head mesh bounds for face target.
 h=[ob for ob in rr.children_recursive if ob.type=='MESH' and (' • Head' in ob.name or ob.name.endswith('Head'))]
 if h:
  pts=[h[0].matrix_world@V(x) for x in h[0].bound_box];return sum(pts,V((0,0,0)))/len(pts)
 return bone(rr,'Head',(0,0,0))+V((0,0,.75))
def fit_cam(points,target,axis,lens,min_dist,max_dist,roll=0):
 from mathutils import Euler
 axis=V(axis).normalized();target=V(target);dist=min_dist
 for _ in range(15):
  pos=target+axis*dist
  rot=(target-pos).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion()
  CAM.location=pos;CAM.rotation_quaternion=rot;CAM.data.lens=lens;bpy.context.view_layer.update()
  projected=[world_to_camera_view(S,CAM,p) for p in points]
  if projected and all(.075<p.x<.925 and .10<p.y<.90 and p.z>.90 for p in projected):break
  if dist>=max_dist:break
  dist=min(max_dist,dist*1.12)
 return pos,rot,dist
def framepoints_box(c,w,h,dep=.25):
 return [V(c)+V((sx*w/2,sy*dep/2,sz*h/2)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
def bake():
 OLD_BAKE()
 wanted=sorted({round(q,2) for f in FR for q in(f-1,f-.49,f,f+.49,f+1)})
 # Deterministic physical wrist contacts are keyed before camera projection, on both shutter sides.
 fix=[];hp=DR.pose.bones['Hips']
 for f in wanted:
  n,s0,s1=shot(f);t=(f-s0)/FPS
  if n not in ('02.3','07.3','07.4'):continue
  whole=math.floor(f);S.frame_set(whole,subframe=f-whole);bpy.context.view_layer.update()
  if n=='02.3':
   w=bone(DR,'L_Wrist',(0,-.1,-.4));c=base_center(n);target=V((c.x-3.10,w.y,2.57+.05))
  else:
   w=bone(DR,'R_Wrist',(0,-.1,-.4));target=bone(SR,'L_Wrist',(0,-.1,-.4))+V((-.08,0,0))
  delta=V((target.x-w.x,target.y-w.y,0))
  if delta.length>2.0:delta.normalize();delta*=2.0
  pos=hp.location.copy()+hp.bone.matrix_local.to_quaternion().inverted()@(delta/DR.scale[0])
  fix.append((f,pos,target.copy(),w.copy(),n))
 for f,pos,target,w,n in fix:hp.location=pos;hp.keyframe_insert(data_path='location',frame=f,group='Hips')
 from rig import action_curves
 for fc in action_curves(DR):
  if fc.data_path.endswith('Hips"].location'):
   for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 for f,pos,target,w,n in fix:
  whole=math.floor(f);S.frame_set(whole,subframe=f-whole);bpy.context.view_layer.update()
  a=bone(DR,'L_Wrist' if n=='02.3' else 'R_Wrist',(0,-.1,-.4))
  if abs(f-round(f))<.51:print('R2 CONTACT',f,n,'actual wrist',tuple(round(x,3) for x in a),'target',tuple(round(x,3) for x in target),'distance',round((a-target).length,3),flush=True)
 camera=[]
 for f in wanted:
  n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS;mode=R1_MODES.get(n)
  if mode is None:continue
  if n=='08.2' and t>=4.3:continue
  if n=='08.4' and 3.25<=t<=5.05:continue # preserve accepted contact still
  whole=math.floor(f);S.frame_set(whole,subframe=f-whole);bpy.context.view_layer.update()
  d=DIRECTION[n];c=base_center(n);lead=role_rig(d['lead']);k=e(t,0,(s1-s0)/FPS);axis=V((.16,1,.18));lens=26;dist0=9.5;dist1=23.;roll=-2;stop=2.1
  regs=[role_rig(x) for x in d['cast'] if x in ('S','D','M','P')]
  pts=[p for rr in regs for p in actor_bounds(rr)]
  if not pts:continue
  mn=V((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts)));mx=V((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)));target=(mn+mx)*.5
  if mode in ('boat-wide','boat-wave'):
   pts+=framepoints_box(c+V((0,-.7,1.2)),6.7,3.1,10.0)
   target=c+V((0,-.4,3.4));axis=V((.23,1,.22));lens=22;dist0=13;dist1=24
  elif mode=='tower-ots':
   target=c+V((0,13.0,6.7));axis=V((.05,-1,-.06));lens=22;dist0=25;dist1=30
   pts=[c+V((-3.0,0,2.0)),c+V((3.0,0,5.8)),V((0,12.5,18.0))]
  elif mode in ('radio-close','face-close'):
   h=headpoint(lead);lw=bone(lead,'L_Wrist',(0,-.1,-.4));rw=bone(lead,'R_Wrist',(0,-.1,-.4))
   target=h.lerp(lw,.28 if mode=='radio-close' else .12);pts=framepoints_box(h,2.3,2.45,.60)
   if mode=='radio-close':pts+=framepoints_box(lw,1.15,1.45,.50)
   else:pts+=framepoints_box(rw,1.0,1.2,.4)
   axis=V((.06,1,.05));lens=40;dist0=5.8;dist1=14;stop=1.55
  elif mode=='tide-marker':
   g=c+V((3.15,.65,2.4));pts+=framepoints_box(g,1.0,4.3,.42)
   target=(headpoint(SR)+g)*.5;target.z=3.22;axis=V((.12,1,.15));lens=26;dist0=10
  elif mode=='ledger-insert':
   l=bone(DR,'L_Wrist',(0,-.1,-.4));r=bone(DR,'R_Wrist',(0,-.1,-.4));target=l.lerp(r,.5);pts=framepoints_box(target,1.55,1.25,.8)+framepoints_box(l,1.,1.,.6)+framepoints_box(r,1.,1.,.6);axis=V((.08,1,.10));lens=44;dist0=6.6;dist1=6.6;stop=2.0
  elif mode=='dock-wide':
   pts+=framepoints_box(c+V((0,-5.4,1.2)),6.6,2.8,10.)+framepoints_box(c+V((0,-2.0,.38)),8.,.35,2.6);target=c+V((0,-3.1,2.7));axis=V((.58,1,.28));lens=22;dist0=13;dist1=25
  elif mode=='bench-wide':
   pts+=framepoints_box(c+V((0,1.0,2.11)),4.5,2.65,1.8);target=c+V((0,.6,3.0));axis=V((.05,1,.12));lens=28;dist0=16.0;dist1=16.0
  elif mode in ('exterior-wide','sign-wide','station-wide'):
   if mode=='sign-wide':pts+=framepoints_box(EXT+V((-4.25,8.95,3.3)),2.4,1.1,.25)
   if mode=='station-wide':pts+=framepoints_box(EXT+V((0,5.0,8.0)),3.0,4.4,1.6)
   target=EXT+V((-1.4 if mode=='sign-wide' else 0,7.2,5.1 if mode=='station-wide' else 3.55));axis=V((.08,1,.14));lens=26 if mode!='station-wide' else 24;dist0=14.0 if mode!='station-wide' else 17.0;dist1=14.0 if mode!='station-wide' else 20.0
  elif mode=='door-sequence':
   if t<3.25:
    target=bone(SR,'R_Wrist',(0,-.1,-.4))+V((-.35,-.1,.0));pts=framepoints_box(target,1.65,1.3,.8);axis=V((-.6,1,.7));lens=34;dist0=5.0;dist1=10
   else:
    target=EXT+V((.25,3.6,3.2));pts=framepoints_box(target,3.7,5.3,.8)+actor_bounds(SR);axis=V((.55,1,.18));lens=25;dist0=11;dist1=20
  # Slight authored push/pull and tilt, then actual projected fit. No crop caused by arbitrary nominal marks.
  pos,rot,dist=fit_cam(pts,target,axis,lens,dist0*(1.04-.08*k),dist1,roll)
  camera.append((f,pos.copy(),rot.copy(),lens,stop,max(.9,(target-pos).length),n))
 for f,pos,rot,lens,stop,focus,n in camera:
  CAM.location=pos;CAM.rotation_quaternion=rot;CAM.data.lens=lens;CAM.data.dof.aperture_fstop=stop;CAM.data.dof.focus_distance=focus
  for k in ('location','rotation_quaternion'):CAM.keyframe_insert(k,frame=f)
  for k in ('lens','dof.aperture_fstop','dof.focus_distance'):CAM.data.keyframe_insert(k,frame=f)
  if abs(f-round(f))<.001:print('R2 CAMERA',int(f),n,'position',tuple(round(x,2) for x in pos),'lens',lens,flush=True)
 from rig import action_curves
 for ob in (CAM,CAM.data):
  for fc in action_curves(ob):
   for kp in fc.keyframe_points:kp.interpolation='LINEAR'
