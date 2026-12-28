"""R3 targeted dependency proof, original props and geometry; STILL ONLY.
Includes first R2 partials plus representative later action classes. No broad gate claim.
"""
R2_LOCAL=local_mark;R2_INFO=actor_info;R2_UPDATE=update;R2_BAKE=bake;R2_CLONE=place_clone
R3_NEW={'09.1':'attic-entry','10.1':'battery-place','11.2':'hand-mic','12.2':'keeper-key',
'13.3':'cart-ramp','15.1':'shard-box','16.3':'beam-rock','19.1':'honest-book',
'20.4':'ending-run'}
R1_MODES.update({k:v for k,v in R3_NEW.items() if k!='10.1'});R1_SHOTS.update(k for k in R3_NEW if k!='10.1')
R3_SHOTS=set(R3_NEW)|{'02.3','03.1','07.1'}
# Add authored physical aids only in affected shots; all other frames hide them.
micprop=group('R3 held microphone');cyl('R3 mic black handle',(0,0,-.08),.11,.64,dark,micprop)
cyl('R3 microphone copper collar',(0,0,.15),.15,.14,copper,micprop)
cyl('R3 handheld mic round head',(0,0,.30),.23,.28,navy,micprop)
for z in (.24,.30,.36):torus('R3 microphone grille',(0,0,z),.20,.018,copper,micprop,(0,0,0))
ramp=group('R3 real cart ramps');ramp.location=ST
# Rail surface ascends lower staircase toward landing, two tracks exactly under cart wheels.
ra=math.atan2(2.21,4.15)
for x in (-1.42,1.42):
 p=cube('R3 cart ramp cedar track',(x,3.09,1.67),(.83,4.72,.17),deck,.04,ramp);p.rotation_euler.x=-ra
for y,z in ((4.70,.82),(3.33,1.53),(1.98,2.25)):
 for x in (-1.42,1.42):cube('R3 ramp grounded brace',(x,y,z-.23),(.32,.36,.46),wood2,.035,ramp)
shardbox=group('R3 supported broken glass box')
cube('R3 open shard box base',(0,0,.11),(1.50,1.12,.22),wood2,.055,shardbox)
for x in (-.69,.69):cube('R3 shard box side',(x,0,.39),(.12,1.12,.55),wood2,.045,shardbox)
for y in (-.50,.50):cube('R3 shard box rim',(0,y,.33),(1.40,.12,.46),wood2,.045,shardbox)
rockprop=group('R3 dark offshore misaligned rock')
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1.0);rr0=bpy.context.object;rr0.name='R3 original irregular sea rock';rr0.scale=(2.5,1.8,1.65);rr0.data.materials.append(slate2);rr0.parent=rockprop
penprop=group('R3 honest record pen');cyl('R3 pen shaft',(0,0,0),.045,.75,wood2,penprop)
cyl('R3 pen brass tip',(0,0,-.38),.036,.13,copper,penprop)
R3_EXTRA=[micprop,ramp,shardbox,rockprop,penprop]
for g in R3_EXTRA:gv(g,False)
# Strongly readable text on the sign, move sign in front of camera rather than in Dad's hand.
for o in repair_sign.children_recursive:
 if o.type=='FONT':o.data.size=.22
repair_sign.location=V((-.55,1.78,0))
# Preserve original upright ledger text placement and use non-overlapping honest label.
record_old_pos=txtnew.location.copy()
mic_stand_head=[o for o in ext.children if o.name.startswith('Receiver microphone') and not 'stand' in o.name]
def local_mark(n,role):
 p=R2_LOCAL(n,role)
 if n=='07.1':p=V({'S':(-1.5,7.4,.15),'D':(1.8,7.55,.15),'M':(4.2,7.7,.15)}.get(role,tuple(p)))
 if n=='09.1':p=V({'D':(0,2.2,.13),'S':(-2.45,4.0,.13),'M':(2.7,4.6,.13)}.get(role,tuple(p)))
 if n=='11.2':p=V({'D':(0,.15,.03),'S':(-3.1,-.55,.03),'M':(3.1,-.55,.03)}.get(role,tuple(p)))
 if n=='12.2' and role=='N':p=V((0,.45,.38))
 if n=='13.3':p=V({'D':(0,5.1,.45),'S':(-1.25,1.65,2.55),'M':(1.5,3.55,1.35)}.get(role,tuple(p)))
 if n=='15.1':p=V({'S':(2.25,1.3,.04),'D':(-2.75,.45,.04),'M':(3.55,-1.9,.04)}.get(role,tuple(p)))
 if n=='20.4':p=V({'S':(-.9,.7,.38),'D':(-3.2,-.9,.38),'M':(3.35,-.70,.38)}.get(role,tuple(p)))
 return p
def actor_info(role,n,t,T):
 A,p,fa=R2_INFO(role,n,t,T);br=1.3*sin(tau*.42*T);d=DIRECTION[n];dur=(d['end']-d['start']+1)/24;k=e(t,0,dur);a=e(t,.30,dur*.53);b=hit(t,.1,dur*.5,dur*.92)
 if n=='02.3' and role=='D':
  A=biped(yaw=162,lean=17+br,pitch=6,l=(-2,11,0),le=-5,r=(-13,14,0),re=-18,lk=35,rk=35,spread=10);fa=1
 elif n=='03.1':
  if role=='D':A=biped(yaw=175,lean=4+br,pitch=-12,l=(-22-64*a,8,0),le=-8,r=(-11,13,0),re=-18,lk=10,rk=10,spread=7);fa=1
  else:A=biped(yaw=174,lean=3+br,pitch=-8,l=(-12,13,0),le=-20,r=(-11,14,0),re=-20,lk=9,rk=9,spread=7);fa=14
 elif n=='07.1' and role=='S':
  A=biped(yaw=240,lean=5+br,turn=-10,pitch=-5,r=(-24-53*a,8,0),re=-22,l=(-14,10,0),le=-25,lk=9,rk=9,spread=8);fa=14
 elif n=='09.1':
  p=base_center(n)+local_mark(n,role)+V((0,-1.15*k,0))
  phase=tau*1.10*t;step=14*sin(phase)*sin(pi*k)
  A=biped(yaw=5 if role=='D' else 15 if role=='S' else -8,lean=8+br,pitch=-4,l=(-10+step,12,0),le=-22,r=(-10-step,12,0),re=-22,lk=10+11*max(0,sin(phase)),rk=10+11*max(0,-sin(phase)),step=step,spread=7);fa=14 if role!='D' else 1
 elif n=='10.1' and role in ('D','S') and t>4.1:
  A=biped(yaw=170,lean=12+br,pitch=10,l=(-32,9,0),le=-33,r=(-35,10,0),re=-34,lk=14,rk=14,spread=9);fa=22 if role=='S' else 17
 elif n=='11.2' and role=='D':
  A=biped(yaw=171,lean=6+br,pitch=6-10*a,turn=-9,l=(-45-9*a,11,0),le=-61,r=(-16,13,0),re=-30,lk=9,rk=11,spread=7);fa=6
 elif n=='12.2' and role=='N':
  A=biped(yaw=166,lean=6+br,pitch=8,l=(-17,10,0),le=-30,r=(-44,9,0),re=-63,lk=11,rk=10,spread=8);fa=5
 elif n=='13.3':
  if role=='D':
   y=lerp(3.85,2.05,k)+1.95;p=ST+V((0,y,max(.45, .45+(5-y)*.62)))
   A=biped(yaw=3,lean=15+br,pitch=-7,l=(-40,8,0),le=-55,r=(-42,8,0),re=-53,lk=15,rk=15,spread=9);fa=17
  elif role=='S':
   y=lerp(2.45,1.3,k);p=ST+V((-1.05,y,min(2.7,.45+(5-y)*.62)))
   A=biped(yaw=3,lean=8+br,pitch=-10,l=(-21,11,0),le=-28,r=(-28,12,0),re=-30,lk=12+10*b,rk=13,spread=8);fa=14
  elif role=='M':
   y=lerp(4.7,3.5,k);p=ST+V((1.48,y,.45+(5-y)*.62))
   A=biped(yaw=5,lean=9+br,pitch=3,l=(-18,12,0),le=-24,r=(-22,11,0),re=-29,lk=12,rk=13,spread=8);fa=14
 elif n=='15.1' and role=='S':
  A=biped(yaw=-48,lean=17+br,pitch=16,l=(-21,10,0),le=-38,r=(-35-22*a,10,0),re=-48,lk=26,rk=22,spread=11);fa=14
 elif n=='19.1' and role=='D':
  A=biped(yaw=168,lean=16+br,pitch=15,l=(-41,11,0),le=-51,r=(-47,10,0),re=-58,lk=13,rk=14,spread=9);fa=6
 elif n=='20.4' and role=='S':
  run=e(t,1.8,6.7);phase=tau*1.40*t;step=(18*sin(phase))*min(1,5*run)
  p=base_center(n)+V((-.9-3.0*run,.7+1.10*run,.38))
  A=biped(yaw=170-48*run,lean=5+16*run+br,pitch=-3,turn=8*(1-run),l=(-18+step,12,0),le=-38,r=(-18-step,13,0),re=-40,lk=10+15*max(0,sin(phase))*run,rk=10+15*max(0,-sin(phase))*run,step=step,spread=8);fa=14 if t<1.8 else 24
 if role=='S' and n in R3_SHOTS and (n!='10.1' or t>4.1):A=cape(A,T,1.15,.40*e(t,1.8,5.8) if n=='20.4' else .18*b)
 return A,p,fa
def place_clone(rr,role,p,f,yaw,expression,lean=4,pitch=0):
 n,s0,s1=shot(f)
 if n!='12.2':return R2_CLONE(rr,role,p,f,yaw,expression,lean,pitch)
 cod={'Neighbor keeper':'N','Friend A':'A','Friend B':'B'}.get(role,'N');t=(f-s0)/FPS;T=(f-1)/FPS;A,pp,fa=actor_info(cod,n,t,T)
 for ob in rr.children_recursive:ob.hide_render=False
 face(role,fa);sc=rr.scale[0];bn=(pp+V((0,0,sc*2.038)))/sc
 for nm,ang in A.items():
  if nm in rr.pose.bones:insert_bone_keyframe(rr,nm,f,ang,bn if nm=='Hips' else None)
def update(f):
 R2_UPDATE(f);n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS
 for g in R3_EXTRA:gv(g,False)
 txtnew.location=record_old_pos
 if n not in R3_NEW:return
 d=DIRECTION[n];c=base_center(n);k=e(t,0,(s1-s0)/FPS)
 if n=='10.1' and t>4.1:
  # actual desk top z7.76; battery half-height .38; placement target preserves prior early plate dependencies
  p=bone(SR,'L_Wrist',(0,-.1,-.40)).lerp(bone(SR,'R_Wrist',(0,-.1,-.40)),.5)
  dst=EXT+V((.15,5.55,8.14));show_prop(batteryprop,p.lerp(dst,e(t,4.1,5.55)))
 elif n=='11.2':
  show_prop(micprop,bone(DR,'L_Wrist',(0,-.1,-.4))+V((0,.04,.10)),(.12,0,pi))
  for o in mic_stand_head:o.hide_render=True
 elif n=='13.3':
  gv(ramp,True);y=lerp(3.85,2.05,k);z=.45+(5-y)*.62
  show_prop(cartprop,c+V((0,y,z+.08)),(-ra,0,0));show_prop(batteryprop,c+V((0,y+.08,z+1.22)),(-ra,0,0))
  gv(lenscarry,False)
 elif n=='15.1':
  dst=LENS+V((1.45,1.85,.03));show_prop(shardbox,dst)
  rw=bone(SR,'R_Wrist',(0,-.1,-.4));visible(frag,True);frag.location=rw.lerp(dst+V((0,0,.47)),e(t,4.0,5.8));frag.rotation_euler=(.05,.30,.05)
 elif n=='16.3':
  dst=LENS+V((-6.8,-27,-3.65));show_prop(rockprop,dst)
  beam_strength.outputs[0].default_value=.038;place_beam(LENS+V((0,0,3.82)),dst+V((0,.4,1.2)),.85)
 elif n=='19.1':
  txtnew.location.z=.23;txtnew.hide_render=False;txtold.hide_render=True
  show_prop(penprop,bone(DR,'R_Wrist',(0,-.1,-.4))+V((.0,-.06,-.18)),(-.5,.3,0))
 elif n=='20.4':
  # Physically shaped local callback ripple outside the shore; small, not apocalypse.
  cx,cy=c.x-1.1,c.y+5.1;v=e(t,.5,1.75)*(1-e(t,4.45,6.6));radius=.55+3.4*e(t,1.0,6.2)
  def ripple(X,Y,P,A):
   r=np.sqrt((X-cx)**2+(Y-cy)**2);g=np.exp(-((r-radius)/.40)**2);P[...,2]+=.45*v*g;A['foam']+=.035*v*g
  water(SEA,W.sea(c.x,c.y-8,rough=.47,level=-2.7,mod=ripple))
def bake():
 R2_BAKE();wanted=sorted({round(q,2) for f in FR for q in(f-1,f-.49,f,f+.49,f+1)})
 # Actual lower crouch ground correction: no foot penetration while rail is gripped.
 hip=DR.pose.bones['Hips'];zfix=[]
 for f in wanted:
  n,s0,s1=shot(f)
  if n!='02.3':continue
  whole=math.floor(f);S.frame_set(whole,subframe=f-whole);bpy.context.view_layer.update()
  feet=[ob for ob in DR.children_recursive if ob.type=='MESH' and ('Foot' in ob.name)]
  if feet:
   z=min((ob.matrix_world@V(v)).z for ob in feet for v in ob.bound_box)
   dz=1.51-z;pos=hip.location.copy()+hip.bone.matrix_local.to_quaternion().inverted()@(V((0,0,dz))/DR.scale[0]);zfix.append((f,pos))
 for f,pos in zfix:hip.location=pos;hip.keyframe_insert(data_path='location',frame=f,group='Hips')
 # Clone selector actual key pose at each shutter frame, not integer-only visibility.
 for f in wanted:
  n,s0,s1=shot(f)
  if n!='12.2':continue
  t=(f-s0)/FPS;T=(f-1)/FPS;A,p,fa=actor_info('N',n,t,T);sc=NEIGHBOR.scale[0];bn=(p+V((0,0,sc*2.038)))/sc
  for name,ang in A.items():
   if name in NEIGHBOR.pose.bones:insert_bone_keyframe(NEIGHBOR,name,f,ang,bn if name=='Hips' else None)
 camera=[]
 for f in wanted:
  n,s0,s1=shot(f);t=(f-s0)/FPS;T=(f-1)/FPS
  if n not in R3_SHOTS:continue
  if n=='10.1' and t<4.1:continue # preserve earlier accepted carry plate dependencies
  whole=math.floor(f);S.frame_set(whole,subframe=f-whole);bpy.context.view_layer.update()
  d=DIRECTION[n];c=base_center(n);k=e(t,0,(s1-s0)/FPS);axis=V((.1,1,.15));lens=28;dist=14;stop=2.25;target=c+V((0,.5,3.4))
  if n=='02.3':
   w=bone(DR,'L_Wrist',(0,-.1,-.4));print('R3 GROUNDED RAIL',f,'wrist',tuple(round(x,3) for x in w),'rail top',2.62,flush=True)
   continue
  elif n=='03.1':
   target=c+V((0,13.1,6.7));axis=V((-.14,-1,-.06));lens=22;dist=26;stop=3.2
  elif n=='07.1':
   target=EXT+V((-2.85,8.2,3.75));axis=V((.06,1,.06));lens=34;dist=9.5;stop=2.0
  elif n=='09.1':
   target=c+V((0,2.0,3.25));axis=V((.35,1,.10));lens=25;dist=12.8;stop=2.3
  elif n=='10.1':
   target=EXT+V((.0,5.55,8.45));axis=V((.08,1,.18));lens=35;dist=9;stop=2.0
  elif n=='11.2':
   h=headpoint(DR);w=bone(DR,'L_Wrist',(0,-.1,-.4));target=h.lerp(w,.30);axis=V((.08,1,.03));lens=39;dist=8.0;stop=1.65
  elif n=='12.2':
   h=headpoint(NEIGHBOR);w=bone(NEIGHBOR,'R_Wrist',(0,-.1,-.4));target=h.lerp(w,.32);axis=V((.08,1,.025));lens=39;dist=8.0;stop=1.65
  elif n=='13.3':
   target=c+V((0,3.2,3.0));axis=V((.72,.68,.20));lens=24;dist=13.;stop=2.6
  elif n=='15.1':
   w=bone(SR,'R_Wrist',(0,-.1,-.4));dst=LENS+V((1.45,1.85,.38));target=w.lerp(dst,.43);axis=V((-.4,1,.22));lens=36;dist=7.8;stop=2.1
  elif n=='16.3':
   pos=c+V((5.2,-9.5,6.7));target=c+V((-5.2,-24,-.6));lens=23;stop=3.3
  elif n=='19.1':
   target=ATT+V((.9,.85,3.17));axis=V((.08,1,.17));lens=46;dist=5.2;stop=2.0
  elif n=='20.4':
   target=headpoint(SR).lerp(c+V((0,1.4,.55)),.48);axis=V((.08,1,.24));lens=23;dist=13.4;stop=2.5
  if n!='16.3':pos=V(target)+axis.normalized()*dist
  rot=(V(target)-pos).to_track_quat('-Z','Y')@Euler((0,0,math.radians(-2))).to_quaternion()
  camera.append((f,pos,rot,lens,stop,(V(target)-pos).length,n))
 for f,pos,rot,lens,stop,focus,n in camera:
  CAM.location=pos;CAM.rotation_quaternion=rot;CAM.data.lens=lens;CAM.data.dof.aperture_fstop=stop;CAM.data.dof.focus_distance=max(.9,focus)
  for field in ('location','rotation_quaternion'):CAM.keyframe_insert(field,frame=f)
  for field in ('lens','dof.aperture_fstop','dof.focus_distance'):CAM.data.keyframe_insert(field,frame=f)
  if abs(f-round(f))<.001:print('R3 CAMERA',int(f),n,tuple(round(q,2) for q in pos),lens,flush=True)
 from rig import action_curves
 for ob in (CAM,CAM.data,DR,NEIGHBOR):
  for fc in action_curves(ob):
   for kp in fc.keyframe_points:kp.interpolation='LINEAR'
