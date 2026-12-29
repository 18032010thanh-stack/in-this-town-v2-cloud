"""EP01 adaptation on pinned SoovWrld film/rig/fx/water. Render any cut-local/global frame independently."""
import os,sys,json,time,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import bpy
from mathutils import Vector as V
from math import sin,cos,pi,tau,radians
from bpy_extras.object_utils import world_to_camera_view
import film as F
E=Path(__file__).parent
timeline=E/'full-timing.json'
if not timeline.exists():timeline=E.parent/'full-timing.json'
cuts=json.loads(timeline.read_text());D={c['id']:c for c in cuts};S=F.S;CAM=F.CAM;SR=F.SR;DR=F.DR
F.CUT=[(q['id'],1+q['frame24']) for q in cuts]+[('end',1+cuts[-1]['end12']*2)]
def shot(f):
 idx=max(0,max((i for i,(_,b) in enumerate(F.CUT[:-1]) if f>=b-.5),default=0));return F.CUT[idx][0],F.CUT[idx][1],F.CUT[idx+1][1]
F.shot=shot
def progress(n,t):return min(1,max(0,t/D[n]['seconds']))
def valve_contacts(t):
 # A material-point grip on the turning ring. Stagger the two release/re-grip windows:
 # at least one hand stays attached at all times. Returning targets is native R15-like
 # rig contact planning, not animation of the prop independently of both hands.
 spin=2.2*F.e(t,1.2,2.3);out={}
 # Left hand cannot follow a material point above its native reach envelope.
 # Use two early/late regrips, neither overlaps the right hand release.
 for side,base,windows in [('R',0.,[(.94,1.24,1.45)]),('L',pi-.50,[(.42,.75,.67),(1.33,1.70,.82)])]:
  phase=spin;lift=0.;released=False;acc=0.
  for a,b,offset in windows:
   if spin>=b:acc+=offset;continue
   if a<spin<b:
    u=F.e(spin,a,b);phase=F.lerp(a-acc,spin-acc-offset,u);lift=.26*sin(pi*u);released=True
   else:phase=spin-acc
   break
  else:phase=spin-acc
  theta=base+phase;target=V((.25+1.314*cos(theta),-2.4-lift,4.046-1.314*sin(theta)))
  out[side]=(target,not released,theta)
 return spin,out
def solve_native_wrist(rig,side,target):
 # Constrained per-joint CCD in original bone hierarchy: rotate shoulders/elbows
 # only; never alter local positions, scale, bone lengths, mesh or bind shape.
 from mathutils import Quaternion
 for it in range(22):
  for name in [side+'_Elbow',side+'_Shoulder']:
   pb=rig.pose.bones[name];origin=rig.matrix_world@pb.head
   H=F.bone(rig,side+'_Wrist',(0,-.25,0));v=H-origin;w=target-origin
   if v.length<1e-5 or w.length<1e-5:continue
   delta=v.normalized().rotation_difference(w.normalized())
   if delta.angle>.35:delta=Quaternion().slerp(delta,.35/delta.angle)
   q=(rig.matrix_world@pb.matrix).to_quaternion();loc=q.inverted()@delta@q
   pb.rotation_quaternion=(pb.rotation_quaternion@loc).normalized()
   bpy.context.view_layer.update()
  if (F.bone(rig,side+'_Wrist',(0,-.25,0))-target).length<.014:break
 return (F.bone(rig,side+'_Wrist',(0,-.25,0))-target).length
def bake_valve_grip():
 from rig import action_curves
 want=set()
 for frame in F.FR:
  if shot(frame)[0]=='s08':want.update(round(a,2) for a in (frame-1,frame-.49,frame,frame+.49,frame+1) if shot(a)[0]=='s08')
 for f in sorted(want):
  n,s0,s1=shot(f);S.frame_set(math.floor(f),subframe=f-math.floor(f));bpy.context.view_layer.update();spin,targets=valve_contacts((f-s0)/24)
  for side,(target,attached,theta) in targets.items():
   gap=solve_native_wrist(SR,side,target)
   for nm in [side+'_Shoulder',side+'_Elbow']:
    pb=SR.pose.bones[nm];pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=nm)
  if abs(f-round(f))<.01:print('BAKE_VALVE_GRIP',round(f),round(spin,4),flush=True)
 for fc in action_curves(SR):
  for k in fc.keyframe_points:k.interpolation='LINEAR'
def climb_contacts(t):
 # Alternate a REAL planted foot and a three-phase swing. Pull off the
 # protruding tread, lift in front of it, then return and plant on the next.
 u=4*F.e(progress('s06b',t));j=min(3,int(u));f=u-j;low=.515+.70*j;target={}
 def swing(v):
  # Narrow real foothold: withdraw just enough to clear its measured front,
  # lift outside its volume to the next top, return at that exact height.
  if v<.27:return -2.48-.43*F.e(v,0,.27),low+.008
  if v<.73:return -2.91,low+.008+.70*F.e(v,.27,.73)
  return -2.91+.43*F.e(v,.73,1.),low+.708
 if f<=.5:
  v=2*f;y,z=swing(v);pelvis=low-.41+.025*F.e(v)
  target={'L':(V((-1.58,-2.48,low+.008)),True),'R':(V((-.22,y,z)),v<=.001 or v>=.999)}
 else:
  v=2*(f-.5);y,z=swing(v);pelvis=low-.385+.675*F.e(v)
  target={'R':(V((-.22,-2.48,low+.708)),True),'L':(V((-1.58,y,z)),v<=.001 or v>=.999)}
 return pelvis,target
def foot_vertices(rig,side):
 label=('LeftFoot' if side=='L' else 'RightFoot');ob=next(o for o in rig.children_recursive if o.type=='MESH' and label in o.name)
 dg=bpy.context.evaluated_depsgraph_get();eo=ob.evaluated_get(dg);me=eo.to_mesh();xyz=[eo.matrix_world@v.co for v in me.vertices];eo.to_mesh_clear();return xyz
def sole_center(rig,side):
 xyz=foot_vertices(rig,side);low=min(v.z for v in xyz);pts=[v for v in xyz if v.z<=low+.06]
 return sum(pts,V((0,0,0)))/len(pts)
def solve_native_sole(rig,side,target):
 hip=rig.pose.bones[side+'_Hip'];knee=rig.pose.bones[side+'_Knee'];ankle=rig.pose.bones[side+'_Ankle']
 H=rig.matrix_world@hip.head;K=rig.matrix_world@knee.head;A=rig.matrix_world@ankle.head
 desired=(rig.matrix_world@ankle.matrix).to_quaternion();target_head=target+A-sole_center(rig,side)
 a=(K-H).length;b=(A-K).length;v=target_head-H;want=v.length
 if want<1e-6:return 999.
 # Closed-form two-bone solve, preserving actual bind segment lengths.
 # Bend in the native leg's current knee plane; no translation of child bones.
 d=min(a+b-.0001,max(abs(a-b)+.0001,want));axis=v.normalized()
 along=(a*a-b*b+d*d)/(2*d)
 bend=(K-H)-axis*(K-H).dot(axis)
 if bend.length<1e-5:
  bend=V((0,1,0))-axis*axis.y
  if bend.length<1e-5:bend=V((1,0,0))-axis*axis.x
 desired_knee=H+axis*along+bend.normalized()*math.sqrt(max(0.,a*a-along*along))
 target_clamped=H+axis*d
 def turn(pb,old,new):
  if old.length<1e-6 or new.length<1e-6:return
  dq=old.normalized().rotation_difference(new.normalized());q=(rig.matrix_world@pb.matrix).to_quaternion()
  pb.rotation_quaternion=(pb.rotation_quaternion@q.inverted()@dq@q).normalized();bpy.context.view_layer.update()
 turn(hip,K-H,desired_knee-H)
 K2=rig.matrix_world@knee.head;A2=rig.matrix_world@ankle.head
 turn(knee,A2-K2,target_clamped-K2)
 aq=(rig.matrix_world@ankle.matrix).to_quaternion();ankle.rotation_quaternion=(ankle.rotation_quaternion@aq.inverted()@desired).normalized();bpy.context.view_layer.update()
 gap=(sole_center(rig,side)-target).length
 print('CLIMB_SOLVER',side,'lengths',round(a,4),round(b,4),'desired_reach',round(want,4),'clamped',round(d,4),'actual_endpoint_gap',round((rig.matrix_world@ankle.head-target_head).length,4),'sole_gap',round(gap,4),flush=True)
 return gap
def bake_climb_grip():
 from rig import action_curves
 want=set()
 for fr in F.FR:
  if shot(fr)[0]=='s06b':want.update(round(a,2) for a in (fr-1,fr-.49,fr,fr+.49,fr+1) if shot(a)[0]=='s06b')
 for f in sorted(want):
  n,s0,s1=shot(f);S.frame_set(math.floor(f),subframe=f-math.floor(f));bpy.context.view_layer.update();_,tar=climb_contacts((f-s0)/24)
  for side,(target,planted) in tar.items():
   gap=solve_native_sole(SR,side,target)
   for nm in [side+'_Hip',side+'_Knee',side+'_Ankle']:
    pb=SR.pose.bones[nm];pb.keyframe_insert(data_path='rotation_quaternion',frame=f,group=nm)
   if abs(f-round(f))<.01:print('BAKE_CLIMB',round(f),side,'planted',planted,'gap',round(gap,4),flush=True)
 for fc in action_curves(SR):
  for key in fc.keyframe_points:key.interpolation='LINEAR'
def pose(n,t,T,role):
 p=progress(n,t);br=sin(tau*.43*T);st=sin(tau*1.5*t);a=F.biped(lean=2+1.6*br,l=(-8,12,0),r=(-8,12,0),le=-13,re=-13,lk=8,rk=8);x,y,z=0,-2.1,0;fc=0;vis=False
 def action(kind):
  if kind=='sad':return F.biped(lean=-5,pitch=-21,turn=4,l=(-13,8,0),r=(-13,8,0),lk=12,rk=11)
  if kind=='fear':return F.biped(lean=6+br,pitch=9,l=(-45,22,-8),r=(-49,21,-11),le=-45,re=-55,lk=15,rk=13,spread=8)
  if kind=='walk':return F.biped(lean=5,step=22*st,l=(-10+20*st,10,0),r=(-10-20*st,10,0),lk=13+10*max(st,0),rk=13+10*max(-st,0))
  if kind=='read':return F.biped(lean=3+br,pitch=-14,turn=-15,l=(-30,9,0),r=(-35,10,0),le=-43,re=-47,lk=8,rk=8)
  if kind=='point':return F.biped(lean=2,r=(-70,9,-5),re=-20,l=(-9,12,0),le=-12,turn=-8)
  if kind=='push':return F.biped(lean=-14,pitch=7,l=(-85,12,0),r=(-85,12,0),le=-12,re=-12,step=24*st,lk=12,rk=14)
  if kind=='celebrate':return F.biped(lean=3,pitch=4+br,l=(-100-12*st,35,0),r=(-100+12*st,36,0),le=-35,re=-34,lk=14,rk=13)
  return a
 if role=='hero':
  if n in ['s01','s01c','s03','s03c','s04','s04c','s05','s05b','s05c','s06','s06b','s07c','s08','s08d']:
   vis=True;x=1.5;fc=14;a=action('read')
  if n in ['s03','s03c','s04','s04c','s06','s05c']:fc=5;a=action('sad')
  if n in ['s03c','s04','s04c','s06']:x=-1.65;y=-2.05
  if n=='s05b':x=2.65;fc=5;a=action('fear')
  if n=='s05c':x=-4.25;y=-2.05
  if n=='s06b':x=-.9;y=-2.50;z=climb_contacts(t)[0];a=F.biped(yaw=180,lean=0,pitch=5,l=(-65,9,0),r=(-65,9,0),le=-35,re=-35,lk=8,rk=8,step=0)
  if n=='s07c':x=1.1;y=-2.37;fc=5;a=action('fear')
  if n=='s08':x=.25;y=-3.35;z=.0463;fc=0;a=F.biped(yaw=180,lean=-7,pitch=3,l=(-80,16,0),r=(-80,16,0),le=-32,re=-32,lk=14,rk=14)
  if n=='s08d':x=.65;y=-2.1;fc=25;a=F.biped(lean=2,pitch=8,turn=16,l=(-21,12,0),r=(-38,13,3),le=-18,re=-44)
  if n=='s01b':vis=True;x=-2;y=-1.27-F.e(p)*.42;z=-.095*abs(st)**1.4;a=action('walk');fc=24
  if n in ['s06c','s07b','s08b','s08c']:vis=False
  return F.cape(a,T,.45),V((x,y if vis else 62,z)),fc,0
 if n=='s02':
  a=F.biped(yaw=-4,lean=2+3*F.e(t,.8,2.15)+.5*sin(tau*.42*t),turn=-12,pitch=12,tilt=-4,l=(-20,10,1),r=(-36,12,1),le=-27,re=-46,lk=10,rk=6,step=2)
  return a,V((.35,-2.1,0)),5
 if n in ['s01b','s02b','s02c','s02d','s03b','s03c','s04','s04b','s04c','s05c','s06','s06c','s07','s07b','s08b','s08c','s08d']:
  vis=True;x=.8;fc=0;a=action('point')
 if n=='s01b':x=1.5;y=-1.31-F.e(p)*.42;z=-.095*abs(st)**1.4;fc=14;a=action('walk')
 if n=='s02b':x=.94;y=-.55;fc=5;a=F.biped(lean=-5,pitch=8,turn=12,l=(-5,6,0),r=(-5,6,0),le=-10,re=-12,lk=9,rk=9)
 if n=='s02c':x=1.6;fc=5;a=action('read')
 if n=='s02d':x=0;y=-.85-.55*F.e(p);fc=5;a=action('walk' if t<.36 else 'fear');z=.50-.075*abs(st)**1.4 if t<.36 else .50;a['Chest']=(-32*F.e(t,.36,1.0),0,9)
 if n=='s03b':x=0;y=-1.65;z=-.075*abs(st)**1.5;fc=0;a=action('push')
 if n in ['s03c','s04','s04c']:x=1.5;y=-1.3;fc=0;a=action('point')
 if n=='s04b':x=2.1;y=-1.4;fc=12
 if n=='s04c':a['Head']=(3,0,-18+12*sin(tau*t))
 if n=='s05c':x=0;y=-3.48+1.65*F.e(p);a=F.biped(yaw=180,lean=-7,l=(-82,15,0),r=(-82,15,0),le=-25,re=-25,lk=11,rk=11);fc=4
 if n=='s06':x=1.8;y=-1.8;fc=0;a=action('point')
 if n=='s06c':x=.1;y=-2.1;fc=14;z=.4;a=action('celebrate')
 if n=='s07':x=.25;y=-2.3;fc=14 if p<.28 else 5;a=action('celebrate' if p<.28 else 'fear');z=.4
 if n=='s07b':x=1.7;y=-2.2;fc=5;a=action('fear')
 if n=='s08b':x=1.6;y=-2;fc=5 if p<.64 else 14;a=action('fear')
 if n=='s08c':x=1.4;y=-2.5;fc=14;a=action('celebrate')
 if n=='s08d':x=3.25;y=-1.7;fc=14;a=F.biped(lean=2,pitch=2,turn=-12,l=(-8,8,0),r=(-58,24,5),le=-20,re=-18)
 return a,V((x,y if vis else 64,z)),fc
F.act_s=lambda n,t,T:pose(n,t,T,'hero')
F.act_d=lambda n,t,T:pose(n,t,T,'dad')
def cam(n,t,T,d):
 p=F.e(t,0,d);pos=V((.35+.35*p,-13.9+.6*p,4.4));tar=V((0,-2.75,3.05));lens=37;stop=3.0
 if n in ['s01','s03','s01c','s05','s08d']:
  pos=V((-.1,-16.6+.5*p,4.5));tar=V((-.65,-2.75,3.2));lens=35
 if n=='s02':return V((-.97+.25*F.e(t,0,12),-12.15+.60*F.e(t,0,12),3.72)),V((-.35,-2.25,3.48)),38+2*p,1.8,1.6,V((0,-2.7,3.57)),.05,0
 if n in ['s01b','s02c','s03b','s05b','s05c','s06c','s07b','s08b','s08c']:pos=V((.8,-18.2+.5*p,6.4));tar=V((0,-2.5,3));lens=34
 if n=='s04b':pos=V((.4,-15.2,5.0));tar=V((.15,-2.5,3.7));lens=34
 if n in ['s02b','s04','s04c']:pos=V((-1.7,-15.1+.45*p,4.85));tar=V((.05,-2.3,3.15));lens=33
 if n in ['s02c','s05b','s05c']:pos=V((8.1,-16.9+.6*p,5.8));tar=V((0,-.8,2.6));lens=31
 if n=='s05':pos=V((-.1,-15.8,4.8));tar=V((-.7,-2.75,3.1));lens=34
 if n=='s05b':pos=V((7.5,-18.0,6.0));tar=V((-.35,-1.25,3.30));lens=32
 if n=='s05c':pos=V((15.0,-13.2,6.8));tar=V((-.35,-.6,3.05));lens=29
 if n=='s08d':pos=V((.9,-19.2,4.8));tar=V((.5,-2.7,3.15));lens=31
 if n=='s06':pos=V((.3,-15.5,5.25));tar=V((0,-2.65,3.45));lens=35
 if n=='s06b':pos=V((1.0,-13.8,4.8+2.1*p));tar=V((-.7,-2.5,3.7+1.6*p))
 if n=='s02d':pos=V((2.7,-14.6,5.2));tar=V((0,-2.8,2.6));lens=38
 if n=='s07c':pos=V((1.8+5.0*F.e(t,4.75,5.75),-13-1.4*F.e(t,4.75,5.75),5.1+7.0*F.e(t,4.75,5.75)));tar=V((0,-1.0,3.9));lens=31
 if n=='s08':pos=V((8.25,-9.9,5.65));tar=V((.25,-2.45,3.55));lens=35
 return pos,tar,lens,0,stop,tar,.035,0
F.cam_at=cam
F.setup();S.render.compositor_device='CPU';S.render.compositor_denoise_device='CPU';S.cycles.adaptive_min_samples=min(F.SPP,12)
S.frame_end=cuts[-1]['end12']*2
for o in(F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.DROP,F.SPARK,F.COLD,F.MIST,F.SMOKE,F.CORE,F.EYE,*F.RING,*[v[0] for v in F.FL.values()]):o.hide_render=True
for o in F.CROWD:o.hide_render=True
for o in F.FERRY:o.hide_render=True
for o in F.FERRY:
 for ch in o.children_recursive:ch.hide_render=True
for o in F.SR.children_recursive:o.hide_render=False
for o in F.DR.children_recursive:o.hide_render=False
for o in F.TOWN:o.hide_render=False
F.BED.hide_render=True;F.FARP.hide_render=False
for k in F.GL:
 for o in F.GL[k]:o.hide_render=True
def mat(n,c,m=0):
 ma=bpy.data.materials.new(n);ma.diffuse_color=F.lin(c);ma.use_nodes=True;bs=ma.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=F.lin(c);bs.inputs['Roughness'].default_value=.43;bs.inputs['Metallic'].default_value=m;return ma
wood=mat('Town wood','63382a');trim=mat('Brass trim','be9b66',.18);cream=mat('Ceramic','e0d6b7');sand=mat('Sandbag linen','b5a080');steel=mat('Workshop steel','7a91a1',.5);stone=mat('Dam stone','84949d');rubber=mat('Tire','393c45');orange=mat('Coach enamel','cba156');glass=mat('Coach windows','506b7c',.24);red=mat('Flags','b64e54');blue=mat('Water bottle','73a8bd');bread=mat('Bread','c28352')
props={};anims={}
def add(id,o):
 props.setdefault(id,[]).append(o);return o
def cube(id,n,p,d,ma,bevel=.045):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 if min(d)>.02 and bevel:mod=o.modifiers.new('Soft toy edges','BEVEL');mod.width=min(bevel,min(d)*.23);mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return add(id,o)
def cylinder(id,n,p,r,d,ma,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=d,location=p,rotation=rot);o=bpy.context.object;o.name=n;o.data.materials.append(ma);return add(id,o)
def page(id,key,p,w,h):
 verts=[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)];me=bpy.data.meshes.new('Newsprint mesh');me.from_pydata(verts,[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new(name='Print')
 for lp in me.loops:uv.data[lp.index].uv=[(0,0),(1,0),(1,1),(0,1)][lp.vertex_index]
 ob=bpy.data.objects.new('Newspaper: '+key,me);S.collection.objects.link(ob);ob.location=p;ma=mat('Ink '+key,'fff0c5');bs=ma.node_tree.nodes['Principled BSDF'];tex=ma.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(E/('gazette.png' if key=='cake' else 'town-pages/'+key+'.png')),check_existing=True);ma.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.85;me.materials.append(ma);return add(id,ob)
def mounted_notice(id,key):
 # Real timber sign frame: backing front face carries print, posts bear onto
 # physical feet at quay height; staged BEHIND speakers rather than in a face.
 y=.365;z=6.03;w=3.08;h=2.75
 cube(id,'Notice board backing',(0,y,z),(w+.10,.14,h+.10),wood,.025)
 page(id,key,(0,y-.071,z),w,h)
 for x in [-1.22,1.22]:
  cube(id,'Notice support pedestal',(x,y+.13,.075),(.52,.55,.15),steel,.025)
  cube(id,'Notice timber post',(x,y+.13,2.62),(.18,.24,5.24),trim,.025)
 cube(id,'Notice cross brace',(0,y+.12,5.15),(w+.08,.20,.18),trim,.025)
def desk(id,x=0,y=-3.7):
 cube(id,'Counter', (x,y,.95),(5.9,1.18,1.9),wood,.075);cube(id,'Counter trim',(x,y,1.9),(6.05,1.3,.16),cream,.06)
 for j in [-1,0,1]:cube(id,'Counter slat',(x+j*1.5,y-.59,.98),(.12,.11,1.65),trim)
def wall(id,y=-1.35,h=4.8,w=11):
 cube(id,'Old stone wall',(0,y,h/2),(w,.7,h),stone)
 for i in range(3):
  for j in range(int(w/1.7)):cube(id,'Masonry facing',(-w/2+.85+j*1.7,y-.4,(i+.5)*h/3),(1.62,.12,h/3-.06),stone)
def festival(id):
 cube(id,'Festival platform',(0,-1.25,.2),(10,4.8,.4),wood)
 for x in [-4.85,4.85]:cube(id,'Banner post',(x,.8,2.9),(.22,.23,5.6),trim)
 cube(id,'Banner top',(0,.8,5.6),(9.8,.14,.12),trim)
 for k in range(7):cube(id,'Festival flags',(-4+k*1.33,.8,5.15),(.72,.08,.92),red if k%2 else orange)
def bus(id,y=-.3):
 kids=[];kids.append(cube(id,'Coach chassis',(0,y,.87),(4.5,6.5,.65),steel,.12));kids.append(cube(id,'Coach body',(0,y,2.25),(4.3,6.2,2.9),orange,.12))
 for k in range(3):
  for x in [-2.18,2.18]:kids.append(cube(id,'Coach window',(x,y-1.95+k*1.95,2.95),(.10,1.45,1.05),glass,.08))
 for x in [-2.16,2.16]:
  for a in [-2.0,2.0]:kids.append(cylinder(id,'Coach wheel',(x,y+a,.6),.63,.45,rubber,(0,pi/2,0)))
 kids.append(cube(id,'Coach front window',(0,y-3.13,2.95),(3.6,.10,1.02),glass,.05));kids.append(cube(id,'Coach bumper',(0,y-3.24,1),(4.4,.28,.28),steel))
 for x in [-1.45,1.45]:kids.append(cube(id,'Head lamp',(x,y-3.19,1.58),(.63,.13,.40),cream,.08))
 for x in [-2.22,2.22]:
  kids.append(cube(id,'Travel coach painted waistline',(x,y,2.1),(.09,5.7,.26),cream))
  for a in [-2.0,2.0]:kids.append(cylinder(id,'Wheel hub',(x+(0.26 if x>0 else -.26),y+a,.62),.29,.08,steel,(0,pi/2,0)))
 kids.append(cube(id,'Vent grille',(0,y-3.23,1.46),(1.51,.08,.37),steel))
 return [(o,o.location.copy()) for o in kids]
def wheel(id,center,rad=1.03):
 bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.10,major_segments=48,minor_segments=12,location=center,rotation=(pi/2,0,0));o=bpy.context.object;o.name='Iron valve';o.data.materials.append(trim);add(id,o);g=bpy.data.objects.new('Valve axis',None);S.collection.objects.link(g);g.location=center;add(id,g);bpy.context.view_layer.update();o.parent=g;o.matrix_parent_inverse=g.matrix_world.inverted()
 for j in range(6):
  spoke=cube(id,'Valve spoke',center,(.12,.13,rad*1.96),steel);spoke.rotation_euler.y=j*pi/3;spoke.parent=g;spoke.matrix_parent_inverse=g.matrix_world.inverted()
 return g
desk('s01',-1.2);page('s01','rain',(-1.7,-4.16,3.15),2.0,2.45)
umbrellas=[]
for i,who in enumerate([SR,DR]):
 pole=cylinder('s01b','Umbrella shaft',(0,0,0),.045,3.75,steel)
 bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=1.53,radius2=.05,depth=.73,location=(0,0,0));canopy=bpy.context.object;canopy.data.materials.append(red if i==0 else blue);add('s01b',canopy)
 umbrellas.append((who,pole,canopy))
desk('s01c',-1.4);page('s01c','lottery',(-1.7,-4.16,3.37),2.3,2.65)
desk('s02',-.30);cube('s02','Paper holder',(-1.26,-4.085,2.15),(1.86,.30,.25),trim,.035);p=page('s02','cake',(-1.26,-4.16,3.28),1.67,2.0875);p.rotation_euler.z=radians(3)
for y in (0,1):
 for j in range(3):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,location=(.35+j*.54,-4.0+y*.32,2.10));o=bpy.context.object;o.scale=(.32,.20,.145);o.data.materials.append(bread);add('s02',o)
cube('s02b','Bakery wall left',(-4.15,-1.6,3.2),(3.0,.65,6.4),stone);cube('s02b','Bakery wall right',(4.15,-1.6,3.2),(3.0,.65,6.4),stone);cube('s02b','Bakery lintel',(0,-1.6,6.15),(5.4,.65,.50),stone);cube('s02b','Closed door',(-1.5,-2.05,2.8),(2.20,.24,5.6),wood);page('s02b','closed',(-1.50,-2.2,3.8),1.6,1.95);cylinder('s02b','Door handle',(-.52,-2.22,2.7),.15,.16,trim,(pi/2,0,0))
bus('s02c',y=1.1);parcel=cube('s02c','Wedding cake box',(.7,-3.35,2.3),(1.8,1.6,1.15),cream,.06)
cube('s02d','Stair standing tread',(0,-1.25,.275),(4.9,2.30,.55),stone)
for i,hg in enumerate([.28,.12]):cube('s02d','Stair',(0,-2.75-i*.66,hg/2),(4.9,.66,hg),stone)
cakeRoot=bpy.data.objects.new('Wedding cake assembly',None);S.collection.objects.link(cakeRoot);add('s02d',cakeRoot)
for i in range(3):
 o=cylinder('s02d','Cake tier',(0,0,.25+i*.43),.94-i*.22,.42,cream if i%2==0 else red);o.parent=cakeRoot
plate=cylinder('s02d','Cake plate',(0,0,.04),1.07,.08,trim);plate.parent=cakeRoot
desk('s03',-1.5);page('s03','flood',(-1.9,-4.2,3.33),2.2,2.7)
for r in range(2):
 for j in range(4):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=(-2.9+j*1.74+r*.3,-3.7,.32+r*.59));o=bpy.context.object;o.name='Tied cloth sandbag';o.scale=(.90,.50,.34);o.data.materials.append(sand);add('s03b',o)

desk('s03c');cylinder('s03c','Glass bottle',(0,-3.6,2.36),.23,.85,blue);cylinder('s03c','Bottle stopper',(0,-3.6,2.86),.175,.14,steel)
desk('s04');mounted_notice('s04','editor')
desk('s04b');cube('s04b','Printing machine',(0,-3.1,3.3),(3.3,.5,2.5),steel,.1)
rollers=[cylinder('s04b','Ink roller',(0,-3.5,2.77+i*.79),.35,2.9,trim,(0,pi/2,0)) for i in range(2)];news=page('s04b','rain',(0,-3.9,2.9),1.72,1.7);page('s04b','clock',(0,-3.1,5.5),1.85,1.85)
desk('s04c');mounted_notice('s04c','archive')
for j in range(5):cube('s04c','Saved editions',(0,-3.7,2.02+j*.06),(2.9,1.0,.05),cream)
desk('s05',-1.8);page('s05','ticket',(-1.8,-4.15,3.3),1.75,2.25);hand_ticket=page('s05','ticket',(0,0,0),.68,.82)
coach=bus('s05b',.5);page('s05b','exit',(-3.5,-1.7,5.45),2.55,2.9);coachpush=bus('s05c',.6)
# Front roof grab rail attached to the actual coach body at the measured native wrist height.
for xx in [-1.48,1.48]:
 railpost=cube('s05c','Coach front rail mount',(xx,-2.351,3.96),(.20,.19,.56),steel,.035);coachpush.append((railpost,railpost.location.copy()))
rail=cube('s05c','Coach front push rail',(0,-2.351,4.282),(3.55,.14,.32),trim,.05);coachpush.append((rail,rail.location.copy()))
cube('s05c','Quay coach approach decking',(0,-3.30,-.10),(3.30,2.10,.20),wood,.045)
for xx in [-1.2,1.2]:cube('s05c','Quay approach timber pile',(xx,-4.05,-2.57),(.24,.27,5.12),wood,.025)
cube('s06','Fest gate rail',(0,-1.1,2.9),(7.4,.23,.24),orange);page('s06','festival',(0,-1.5,5.7),2.3,2.5)
wall('s06b',y=-1.6,h=3.8,w=10)
for j in range(5):
 cz=.39+j*.70
 cube('s06b','Climb foothold',(-.9,-2.47,cz),(3.4,.56,.25),stone,.025)
 for xx in [-2.08,.28]:cube('s06b','Climb foothold bracket',(xx,-1.95,cz),(.45,.54,.20),stone,.025)
for id in ['s06c','s07','s07b','s08b','s08c']:festival(id)
torch=cylinder('s07','Juggler torch',(0,-2.8,3.4),.085,1.4,wood)
wall('s07c',h=4.6,w=11);wheel('s07c',(-1.0,-1.85,2.9));cube('s07c','Quay dam approach decking',(1.1,-2.55,-.10),(3.2,1.7,.20),wood,.04)
for xx in [.05,2.15]:cube('s07c','Quay dam timber pile',(xx,-3.23,-2.57),(.24,.27,5.12),wood,.025)
wall('s08',h=4.6,w=11);valve=wheel('s08',(.25,-2.4,4.046),1.314);cylinder('s08','Axle to dam',(.25,-1.95,4.046),.22,.93,steel,(pi/2,0,0));cube('s08','Native quay service footing',(.25,-3.35,-.11),(4.8,2.65,.22),wood,.055)
for x in [-1.58,.25,2.08]:cube('s08','Quay footing timber pile',(x,-4.2,-2.57),(.27,.30,5.12),wood,.025)
desk('s08d',-1.5);page('s08d','flood',(-1.85,-4.2,3.18),2.1,2.4)
# Include exact release cue neighbours in the native pose bake even when
# rendering a single independent proof still; released props never chase a
# changing wrist after release.
proof_frames=list(F.FR)
cake_rf=1+D['s02d']['frame24']+.36*24;torch_rf=1+D['s07']['frame24']+1.56*24
F.FR=sorted(set(F.FR+[math.floor(cake_rf),math.ceil(cake_rf),math.floor(torch_rf),math.ceil(torch_rf)]))
F.bake();F.FR=proof_frames;bake_valve_grip();bake_climb_grip()
def at_release(f,rig,offset):
 S.frame_set(math.floor(f),subframe=f-math.floor(f));bpy.context.view_layer.update();return F.bone(rig,'R_Wrist',offset).copy()
cake_release=at_release(cake_rf,DR,(0,-.20,0))+V((0,-.20,.20))
torch_release=at_release(torch_rf,DR,(0,-.10,.05))
# Measure the actual rotated native story meshes and actual lower quay ray,
# not a guessed bounding-plane offset.
cakeRoot.location=(0,0,0);cakeRoot.rotation_euler.y=-1.25;bpy.context.view_layer.update()
cake_offset=min((o.matrix_world@V(v)).z for o in cakeRoot.children_recursive if o.type=='MESH' for v in o.bound_box)
quay=bpy.data.objects['Port and quays'];dg=bpy.context.evaluated_depsgraph_get();qe=quay.evaluated_get(dg);qm=qe.matrix_world.copy();qi=qm.inverted_safe();qd=qi.to_3x3()@V((0,0,-1))
ok,loc,normal,idx=qe.ray_cast(qi@V((.60,-5.20,2)),qd.normalized(),distance=12*qd.length)
assert ok,'No actual lower-quay support for cake fall'
cake_floor=(qm@loc).z;cake_rest=cake_floor-cake_offset;cakeRoot.rotation_euler.y=0
torch.location=(0,0,0);torch.rotation_euler.y=2.;bpy.context.view_layer.update()
torch_offset=min((torch.matrix_world@V(v)).z for v in torch.bound_box);torch_rest=.4-torch_offset;torch.rotation_euler.y=0
print('QA_RELEASE_ANCHORS',cake_release.to_tuple(),torch_release.to_tuple(),'cake_support',round(cake_floor,5),'cake_rest',round(cake_rest,5),'torch_rest',round(torch_rest,5),flush=True)
EXTRAS=[bpy.data.objects['Grandma_Rig'],bpy.data.objects['Pip_Rig']]
crowd_cuts={'s03b','s05c','s06c','s07b','s08b','s08c'}
from rig import insert_bone_keyframe,action_curves
for k,r in enumerate(EXTRAS):
 r.location=(0,0,0);r.animation_data_clear();sc=r.scale[0]
 want=set()
 for fr in F.FR:
  if shot(fr)[0] in crowd_cuts:
   want.update([fr-1,fr-.49,fr,fr+.49,fr+1])
 for f in sorted(want):
  n,s0,s1=shot(f);t=(f-s0)/24;T=(f-1)/24
  cheer=n in {'s06c','s08c'};panic=n in {'s07b','s08b'};v=sin(tau*.92*t+k)
  a=F.biped(lean=2+v,turn=-6+7*k,l=(-90-8*v if cheer else -46 if panic else -31,23,0),r=(-91+8*v if cheer else -52 if panic else -29,20,0),le=-25,re=-37,lk=9,rk=9)
  # Native small and old actor rigs have their own scales. Marks behind foreground performers.
  pos=V((-3.65+6.6*k,.12+k*.62,.40 if n=='s06c' else 0))
  b=(pos+V((0,0,sc*2.038)))/sc
  for nm,ang in a.items():
   if nm in r.pose.bones:insert_bone_keyframe(r,nm,f,ang,b if nm=='Hips' else None)
 for fc in action_curves(r):
  for key in fc.keyframe_points:key.interpolation='LINEAR'
def update(n,t,T):
 p=progress(n,t)
 for r in EXTRAS:
  for o in r.children_recursive:o.hide_render=n not in crowd_cuts
 for id,obs in props.items():
  for o in obs:o.hide_render=id!=n
 for o in (F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.DROP,F.SPARK,F.COLD,F.MIST,F.SMOKE,*[v[0] for v in F.FL.values()]):o.hide_render=True
 for l in (F.RIM,F.FILL,F.WARM,F.P1,F.P2,F.P3,F.BEACON,F.KEY):l.data.energy=0
 F.face('Soovierr',pose(n,t,T,'hero')[2]);F.face('Dad',pose(n,t,T,'dad')[2])
 F.SKY['sky'].default_value=.5 if n=='s02' else .47;F.SKY['flash'].default_value=0
 F.SKY['moon'].inputs[0].default_value,F.SKY['moon'].inputs[1].default_value,F.SKY['moon'].inputs[2].default_value=V((.3,-1,.62)).normalized()
 S.view_settings.exposure=.18;F.CMP['fog'].default_value=(.030,.050,.085,1);F.CMP['amt'].default_value=.30;S.world.mist_settings.start=16;S.world.mist_settings.depth=120;S.world.mist_settings.falloff='LINEAR'
 F.KEY.data.color=(.55,.75,1);F.fx.aim(F.KEY,(20,-60,45),(0,0,0));F.KEY.data.energy=.95
 F.light(F.WARM,(-3.45,-5,5.05),940,'ffb26d',(0,-2.1,3.4));F.light(F.RIM,(3.3,.5,6.5),1650,'89bdff',(0,-2.1,3.4));F.light(F.FILL,(1.8,-7.6,3.9),365,'9dc0ff',(0,-2.1,3.2))
 F.CMP['glare'].inputs['Strength'].default_value=.32;F.CMP['lens'].inputs['Distortion'].default_value=-.012;F.CMP['lens'].inputs['Dispersion'].default_value=.006
 for chain,sh in [(coach,'s05b'),(coachpush,'s05c')]:
  if n==sh:
   for o,v in chain:o.location=v+V((0,1.65*F.e(p) if n=='s05c' else -2*F.e(t,0,2.04),0))
 if n=='s02c':parcel.location=F.bone(DR,'R_Wrist',(0,-.25,0))+V((-.4,-.2,.3))
 if n=='s01b':
  for who,pole,canopy in umbrellas:
   h=F.bone(who,'R_Wrist',(0,-.2,0));pole.location=h+V((0,0,1.80));canopy.location=h+V((0,0,3.70))
 if n=='s02d':
  h=F.bone(DR,'R_Wrist',(0,-.2,0))
  if t<=.36:
   cakeRoot.location=h+V((0,-.2,.2));cakeRoot.rotation_euler.y=0
  elif t<=.95:
   u=F.e(t,.36,.95);cakeRoot.location=cake_release.lerp(V((.60,-4.95,1.45)),u);cakeRoot.rotation_euler.y=-1.25*u
  else:
   # Clear the protruding stair, then drop under gravity to a REAL lower
   # quay support. Stop only once lowest rotated cake surface contacts it.
   dt=max(0,t-.95);hit_dt=max(0.,(-1.80+math.sqrt(1.80**2+2*9.81*max(0.,1.45-cake_rest)))/9.81);q=min(1.,dt/max(hit_dt,.001))
   cakeRoot.location=V((.60,-4.95-.25*q,max(cake_rest,1.45-1.8*dt-4.905*dt*dt)));cakeRoot.rotation_euler.y=-1.25
 if n=='s04b':
  from mathutils import Quaternion
  news.location.z=2.66-.37*F.e(p)
  for o in rollers:o.rotation_mode='QUATERNION';o.rotation_quaternion=Quaternion((0,1,0),pi/2)@Quaternion((0,0,1),t*4)
 if n=='s07':
  u=min(1.,max(0.,(t-1.56)/.69));h=F.bone(DR,'R_Wrist',(0,-.1,.05))
  if t<=1.56:torch.location=h;torch.rotation_euler.y=0
  else:
   dest=V((-2,-3.5,torch_rest));pos=torch_release.lerp(dest,u);pos.z=F.lerp(torch_release.z,torch_rest,u*u);torch.location=pos;torch.rotation_euler.y=2.0*u
  F.flame('fire0',torch.location+V((.35*sin(2*u),0,.8-.5*u)),.46);F.light(F.P1,torch.location,180,'ff9e39')
 if n=='s07b':
  for i,x in enumerate([-2.8,2.7]):F.flame('fire'+str(i),V((x,-3.1,.95)),1.05+.2*sin(t*4+i),1.2)
  F.light(F.P1,(-2.6,-3,1.4),650,'ff922e');F.light(F.P2,(2.6,-3,1.4),680,'ff9f36')
 if n=='s05':
  hand_ticket.location=F.bone(SR,'R_Wrist',(0,-.25,0))+V((0,-.08,.33))
 if n=='s05c':
  front=-2.421+1.65*F.e(p)
  for hand in ['L_Wrist','R_Wrist']:
   H=F.bone(DR,hand,(0,-.25,0));dx=max(0,abs(H.x)-1.775);dz=max(0,abs(H.z-4.282)-.16);dy=abs(H.y-front)
   print('QA_COACH_GRIP',hand,'finite_surface_gap',round(math.sqrt(dx*dx+dy*dy+dz*dz),4),'position',[round(i,3) for i in H],'front_plane',round(front,3),flush=True)
 if n=='s06b':
  # Audit real evaluated native foot meshes against the chosen foothold top.
  rung=.515+.70*min(4,int(4.99*F.e(p)))
  for foot in SR.children_recursive:
   if foot.type=='MESH' and any(t in foot.name.lower() for t in ('foot','boot','shoe')):
    xyz=[foot.matrix_world@V(v) for v in foot.bound_box]
    print('QA_FOOT',foot.name,'bottom',round(min(v.z for v in xyz),3),'rung_top',round(rung,3),'gap',round(min(v.z for v in xyz)-rung,3),flush=True)
 if n=='s08':
  spin,targets=valve_contacts(t);valve.rotation_euler.y=spin
  for side,(target,attached,theta) in targets.items():
   H=F.bone(SR,side+'_Wrist',(0,-.25,0));d=H-valve.location;gap=(H-target).length
   print('QA_GRIP',n,side,'attached',attached,'target_gap',round(gap,4),'rim_gap',round(math.hypot(math.hypot(d.x,d.z)-1.314,d.y),4),'hand_angle',round(math.atan2(-d.z,d.x),4),'wheel_angle',round(spin,4),flush=True)
 if n in ['s08b','s08c'] or (n=='s07c' and t>=4.78):
  # Native FFT SWELL/CHOP and shader water from author's current pinned kit.
  F.W.tick(T)
  level=3.3 if n=='s07c' else (.12+.48*F.e(t,.39,2.16))
  cy=3.4 if n=='s07c' else -4.2
  def reservoir_only(X,Y,P,A):
   P[...,1]=-.86+((Y-cy)/14+1)*5.0
  F.water(F.SEA,F.W.sea(0,cy,span=14 if n=='s07c' else 19,n=560,level=level,rough=.12,mod=reservoir_only if n=='s07c' else None))
  if n=='s08b' and t<2.3:
   for i,x in enumerate([-2.8,2.7]):F.flame('fire'+str(i),V((x,-3.1,.75)),max(.03,1.15*(1-F.e(t,1.5,2.16))))
   F.light(F.P1,(0,-3.2,1),600*(1-F.e(t,1.5,2.16)),'ff922e')
 for v,k in F.fx.CLOCK:v.default_value=T*k
# Validate exact native 24-fps cut receipts and render only requested still/frame ranges.
os.makedirs(F.OUT,exist_ok=True)
for fr in F.FR:
 n,s0,s1=shot(fr);t=(fr-s0)/24;T=(fr-1)/24;t0=time.time();S.frame_set(fr);bpy.context.view_layer.update();update(n,t,T);bpy.context.view_layer.update()
 for role,rig in [('hero',SR),('dad',DR)]:
  if pose(n,t,T,role)[1].y<50:
   h=F.bone(rig,'Head',(0,-.55,.05));q=world_to_camera_view(S,CAM,h);print('QA_FACE',n,fr,role,[round(v,3) for v in q],flush=True)
 p=f'{F.OUT}/{fr:04}.jpg';S.render.filepath=os.path.abspath(p);bpy.ops.render.render(write_still=True);print('SAVED',fr,n,round(time.time()-t0,2),flush=True)
