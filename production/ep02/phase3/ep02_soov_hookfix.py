"""EP02 native SoovWrld picture. Copy original licensed set and modules. Only listed stills until gate."""
import os,sys,time,math,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import bpy,numpy as np
from mathutils import Vector as V,Euler,Quaternion
from math import sin,cos,tau,pi
import film as F
from rig import insert_bone_keyframe
assert hashlib.sha256(Path('set.blend').read_bytes()).hexdigest()=='ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2'
CUTS=json.loads(Path('stage.json').read_text());assert len(CUTS)==20
mode=os.getenv('EP02_MODE','stills')
if mode=='stills':assert F.SCALE==25 and F.SPP==8 and set(F.FR)<=(set(q['proof24'] for q in CUTS)|{728,1899,1961,2687,2691,2761,2787})
elif mode=='near':assert F.SCALE==10 and F.SPP==1 and all(1<=f<=2880 for f in F.FR)
elif mode=='bakeqa':assert F.SCALE==10 and F.SPP==1 and 0<len(F.FR)<=24 and all(1<=f<=2880 for f in F.FR)
elif mode in ('benchmark','draft','final'):
 assert os.getenv('EP02_RENDER_AUTH')=='OWNER_APPROVED_120S_V1'
 assert F.FR==sorted(set(F.FR)) and all(1<=f<=2880 for f in F.FR)
 assert (F.SCALE,F.SPP) in ((33,10),(75,28))
 if mode=='draft':assert (F.SCALE,F.SPP)==(33,10) and all(f%2==1 for f in F.FR)
 if mode=='final':assert (F.SCALE,F.SPP)==(75,28)
else:raise RuntimeError("Unsupported native production mode")
S=F.S;CAM=S.camera;R=F.SR;D=F.DR;P=bpy.data.objects['Pip_Rig'];G=bpy.data.objects['Grandma_Rig']
# Preserve the native meshes, hair, painted face sheets, glove and cape, and rig.
for r in (R,D,P,G):
 r.animation_data_clear();r.location=(0,0,0);r.rotation_euler=(0,0,0)
 for o in r.children_recursive:o.hide_render=True
CAM.animation_data_clear();CAM.data.animation_data_clear()
base_sc={r.name:r.scale.copy() for r in (R,D,P,G)}
# A second pupil is a lawful duplicate of the native Pip rig, not new geometry.
def duplicate_pupil(src):
 dst=src.copy();dst.data=src.data.copy();S.collection.objects.link(dst);dst.name='EP02_Pupil2_Rig';dst.animation_data_clear()
 copied={src:dst}
 for o in src.children_recursive:
  c=o.copy();S.collection.objects.link(c);copied[o]=c;c.name='Pupil2 '+o.name
 for o,c in copied.items():
  if o==src:continue
  c.parent=copied.get(o.parent,o.parent)
  for mod in c.modifiers:
   if mod.type=='ARMATURE' and mod.object==src:mod.object=dst
 return dst
P2=duplicate_pupil(P);base_sc[P2.name]=P2.scale.copy()
ROLES={R:'Soovierr',D:'Dad',P:'Pip',P2:'Pip',G:'Grandma'}
def see(o,on):
 o.hide_render=not on
 for c in o.children_recursive:c.hide_render=not on
def group(n,loc=(0,0,0)):o=bpy.data.objects.new(n,None);S.collection.objects.link(o);o.location=loc;return o
def mat(n,h,r=.58,metal=.0):
 m,q=F.fx.mat(n);b=q('ShaderNodeBsdfPrincipled',{'Base Color':F.lin(h),'Roughness':r,'Metallic':metal});q('ShaderNodeOutputMaterial',{'Surface':b.outputs[0]});return m
def B(name,loc,dim,m,parent=None,bevel=.055,ry=0):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.location=loc;o.rotation_euler.y=ry
 if parent:o.parent=parent
 o.data.materials.append(m)
 if bevel:q=o.modifiers.new('Worn rounded edge','BEVEL');q.width=bevel;q.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def sphere(name,p,rad,m,parent=None,steps=24):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=steps,ring_count=16,radius=rad);o=bpy.context.object;o.name=name;o.location=p
 if parent:o.parent=parent
 o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def cyl(n,p,r,h,m,a=(0,0,0),parent=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=h);o=bpy.context.object;o.name=n;o.location=p;o.rotation_euler=a
 if parent:o.parent=parent
 o.data.materials.append(m);return o
def txt(n,s,p,size,m,parent=None):
 cu=bpy.data.curves.new(n,'FONT');cu.body=s;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=size;cu.extrude=.006
 fp='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
 if os.path.exists(fp):cu.font=bpy.data.fonts.load(fp,check_existing=True)
 o=bpy.data.objects.new(n,cu);S.collection.objects.link(o);o.location=p;o.rotation_euler=(pi/2,0,0);o.data.materials.append(m)
 if parent:o.parent=parent
 return o
# Story site appended to the original nighttime quay. Keep lighthouse, lanterns, port and FFT water, even in wide views.
woods=[mat('Yard timber '+str(i),c) for i,c in enumerate(['9c6c52','875e49','795644','98694a'])]
tan=mat('Yard amber rails','bb8563');iron=mat('Gate hardware','333a49',.32,.28);lock=mat('Gate brass','d4a253',.33,.32);slate=mat('Road damp stone','485258',.77);cream=mat('Sign ivory','efe4ca');orange=mat('School bus golden paint','f9ae28',.39,.06);dark=mat('Bus tire','1d2831',.79);glass=mat('Cabinet window','507c97',.27,.17);blues=mat('Beach ball blue','4db6b5',.40);rust=mat('Basketball orange','cd7a29',.76)
# Yard identical mark/camera to first proof, now split into a real gate pivot and permanent fence.
fence=group('Gau yard fence');gate=group('Gate hinged pivot',(4.63,1.70,.13))
for j in range(27):
 x=-11+j*.62
 if 1.2<x<=4.7:continue
 z=3.32+.06*sin(j*2.2);B('Neighbor plank',(x,1.70,z/2+.13),(.55,.19,z),woods[j%4],fence)
for a,b in [(-11.2,1.15),(4.7,5.4)]:
 for z in (.75,2.54):B('Fence rail',((a+b)/2,1.91,z),(b-a,.20,.17),woods[3],fence)
for x in (-8.92,-5.20,-1.48,1.0,4.73):B('Capped post',(x,1.72,1.94),(.34,.31,3.67),woods[1],fence)
for j in range(6):
 x=-3.1+j*.54;B('Gate upright',(x,0,1.67),(.49,.19,3.31),woods[j%4],gate)
for z in (.70,2.63):B('Gate horizontal brace',(-1.56,-.14,z),(3.1,.15,.18),tan,gate)
B('Gate diagonal',(-1.52,-.173,1.68),(.16,.15,3.64),tan,gate,.04,-1.04)
for z in (.78,2.58):B('Gate hinge',(-.16,-.22,z),(.58,.13,.16),iron,gate)
B('Gate latch',(-3.13,-.25,1.58),(.82,.19,.16),iron,gate);B('Padlock',(-3.03,-.26,1.35),(.32,.16,.33),lock,gate)
bm=mat('Stitched football','eee5cb',.55);tex=bm.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(Path('ball-panels.png').resolve()));b=next(x for x in bm.node_tree.nodes if x.type=='BSDF_PRINCIPLED');bm.node_tree.links.new(tex.outputs['Color'],b.inputs['Base Color'])
ball=sphere('Last football',(.96,-2.88,.83),.72,bm,steps=48)
# One common ball collection, never thousands of individual duplicated material nodes.
pile=group('Retained balls');rng=np.random.default_rng(2261);sample=[]
base=[ball.data,sphere('Basketball source',(0,0,80),.66,rust).data,sphere('Beach ball source',(0,0,80),.70,blues).data]
for i in range(176):
 obj=bpy.data.objects.new('Ball stored %03d'%i,base[1 if i%5==0 else 2 if i%7==0 else 0]);S.collection.objects.link(obj);obj.parent=pile
 x=-7.6+float(rng.random())*12.3;y=2.8+float(rng.random())*7.2;z=.78+1.22*(i//60);scale=.70+float(rng.random())*.44;obj.scale=(scale,)*3;sample.append((obj,V((x,y,z)),float(rng.random())*tau))
# Quayside road: road rises toward the village and ends at the actual water.
road=group('Street descending to water')
def route_pos(v):return V((v[1]+8.0,-v[0]+.60,v[2]))
def route_yaw(yaw):return yaw-90
def roadZ(y):return .18+max(0,min(5.5,(y+3.6)*.145))
deck=mat('Road cedar edge','815f48',.64)
for j in range(24):
 y=-3.6+j*1.47;z=roadZ(y)
 o=B('Road segment',route_pos((8.5,y,z-.135)),(1.51,9.2,.27),slate,road,.018);o.rotation_euler.y=-.144
 for x in (3.77,13.23):B('Curb timber',route_pos((x,y,z+.03)),(1.49,.27,.12),deck,road,.018)
 if j%2==0:B('Centre stripe',route_pos((8.50,y,z+.013)),(1.00,.10,.018),cream,road,.006)
B('Wood lake edge',route_pos((8.50,-4.34,.18)),(.32,9.50,.32),deck,road)
# genuine support posts below the bridge, reuse dock colors and geometry styling
for j in range(0,24,3):
 y=-3.6+j*1.47;z=roadZ(y)
 for x in (4.5,12.5):B('Bridge timber pile',route_pos((x,y,(z-1.2)*.5)),(.40,.40,z+1.22),woods[2],road,.045)
# A small school stop sign denotes the top of the existing town route; actual bus body is separate.
stop=group('School stop',route_pos((12.0,23.0,roadZ(23))))
B('School stop post',(0,0,1.84),(.21,.21,3.65),iron,stop)
B('School stop sign',(0,0,3.43),(4.0,.20,1.05),iron,stop)
txt('School stop label','TRƯỜNG',(0,-.12,3.43),.62,cream,stop)
# Native merged wharf/port pieces may protrude through this newly assigned lane. Select only
# connected compact components that intersect road volume. Preserve all other source vertices.
def reserve_route():
 import bmesh
 from collections import defaultdict
 for name in ('Outer timber wharves','Port and quays','Quayside • ironwork, planters and lamp posts'):
  o=bpy.data.objects[name];o.data=o.data.copy();me=o.data;v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=np.c_[v.reshape(-1,3),np.ones(len(v)//3)]@np.array(o.matrix_world).T;v=v[:,:3]
  ix=list(range(len(v)))
  def find(i):
   while ix[i]!=i:ix[i]=ix[ix[i]];i=ix[i]
   return i
  for e in me.edges:
   a,b=map(find,e.vertices)
   if a!=b:ix[b]=a
  cc=defaultdict(list)
  for i in range(len(v)):cc[find(i)].append(i)
  gone=set();count=0
  for ids in cc.values():
   vv=v[ids];lo=vv.min(axis=0);hi=vv.max(axis=0);span=hi-lo
   # no alteration of the broad native ground, seawall, lighthouse or buildings.
   if lo[0] >43 or hi[0]<3.7 or hi[1]<-12.5 or lo[1]>-3.7:continue
   x=(lo[0]+hi[0])/2;deckz=roadZ(x-8.)
   if hi[2]<=deckz+.07 or lo[2]>deckz+4.9:continue
   if span[0]>7.0 or span[1]>6.0 or span[2]>10.:continue
   gone.update(ids);count+=1
  if gone:
   bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in sorted(gone)],context='VERTS');bm.to_mesh(me);bm.free();me.update()
  print('LANE_RESERVATION',name,'compact disconnected props cleared',count,'vertices',len(gone),flush=True)
reserve_route()
# Native toy surfacing applied to a new story-specific prop; no compatible bus in original set.
bus=group('Yellow school bus')
B('Bus floor',(0,0,1.05),(3.36,9.72,.6),dark,bus);B('Long rounded body',(0,0,2.51),(3.55,9.9,2.83),orange,bus,.20);B('Roof',(0,0,4.04),(3.55,10,.47),orange,bus,.14)
for x in (-1.795,1.795):
 for j in range(5):B('Bus window',(x,-3.78+j*1.79,3.18),(.10,1.51,1.13),glass,bus,.063)
 B('Side stripe',(x,0,2.17),(.10,9.65,.18),dark,bus,.035);B('Passenger door',(x,-3.73,2.0),(.08,1.35,2.54),iron,bus,.04)
 for y in (-3.24,3.18):
  cyl('Black tire',(x,y,.73),.72,.43,dark,(0,pi/2,0),bus);cyl('Hub',(x*1.11,y,.73),.31,.16,iron,(0,pi/2,0),bus)
B('Front windscreen',(0,-5.0,3.04),(2.84,.12,1.09),glass,bus,.06);B('Rear windscreen',(0,5.0,3.04),(2.73,.11,1.08),glass,bus,.06)
B('Sign top',(0,-5.03,3.79),(2.64,.13,.53),dark,bus,.035);txt('School bus sign','XE BUÝT',(0,-5.12,3.73),.37,cream,bus)
for x in (-1.12,1.12):B('Bus lamp',(x,-5.07,1.74),(.42,.12,.29),cream,bus,.04)
# Window inserted into author harbor street without replacing the native buildings.
window=group('Broken window for opening',(-4.6,4.0,.12));B('Frame',(0,0,3.1),(4.15,.30,3.33),woods[1],window);glass_pane=B('Blue glass',(0,-.19,3.1),(3.72,.10,2.91),glass,window)
window_cracks=[]
for i in range(10):
 a=.68*i;z=3.1+.74*sin(a);x=.74*cos(a);o=B('Window crack',(x,-.255,z),(.025,.022,.91+.26*(i%3)),iron,window,.004);o.rotation_euler.y=(pi/2-a);window_cracks.append(o)
count=group('Counter',(-3.6,.77,.36));B('Count board',(0,0,2.95),(3.4,.22,2.55),iron,count);txt('Lost ball total','11.000+',(0,-.125,3.50),.62,cream,count);txt('Rô count','312',(0,-.125,2.56),.70,cream,count)
shop=group('Toy stall',(-4.75,-.32,.13));B('Stall case',(0,0,1.15),(4.7,1.53,2.3),woods[2],shop,.085);B('Stall sign',(0,-.82,3.1),(4.68,.24,.73),iron,shop);txt('Toy shop label','ĐỒ CHƠI',(0,-.96,3.09),.48,cream,shop)
for j in range(8):sphere('Toy football',(-1.8+j%4*1.1,-.15+(j//4)*.61,2.75),.43,bm,shop,20)
cup=group('Paper coffee cup');cyl('Cup',(0,0,0),.26,.58,cream,parent=cup);cyl('Cup lid',(0,0,.30),.28,.08,iron,parent=cup)
slippers=group('Plush slippers');pink=mat('Slipper velvet','ba98a4',.96)
for x in (-.58,.58):B('Soft slipper',(x,-.27,.10),(.91,1.20,.33),pink,slippers,.13)
props=[pile,bus,window,count,shop,cup,slippers]
active=[];groundMarks={};EP02_FRAMEKEY=1.0;cameratarget=V((0,0,2))
def smooth(x):x=max(0,min(1,x));return x*x*(3-2*x)
def E(x,a,b):return smooth((x-a)/(b-a))
def pose(r,pos,yaw,T,face,body=None,scale=1):
 r.scale=base_sc[r.name]*scale;see(r,True);active.append(r);groundMarks[r.name]=pos[2]
 a=body or F.biped(yaw=yaw,lean=3+1.3*sin(tau*.42*T),l=(-12,14,0),r=(-13,15,0),le=-18,re=-19,lk=9,rk=10,spread=7)
 if r==R:a=F.cape(a,T,.42)
 # Native shared rig bind rotation and hip mark. Key all joints at requested frame, and pose via original helper.
 sc=r.scale[0];z=(V(pos)+V((0,0,sc*2.038)))/sc
 for bone,v in a.items():
  if bone in r.pose.bones:insert_bone_keyframe(r,bone,EP02_FRAMEKEY,v,z if bone=='Hips' else None)
 # original expression atlas; some secondary rigs have fewer cells.
 if r in (R,D):F.face(ROLES[r],face)
 else:
  try:F.face(ROLES[r],min(2,face))
  except:pass
 for k,on in [('27',True),('• X',False)]:
  if r==R:
   for o in F.GL[k]:o.scale=(1.,)*3 if on else (.0001,)*3
def walk(r,pos,yaw,d,T,face,scale=1):
 w=sin(tau*d*.55);a=F.biped(yaw=yaw,lean=9,step=23*w,l=(-12-16*w,13,0),r=(-12+16*w,13,0),le=-18,re=-18,lk=10+14*max(w,0),rk=10+14*max(-w,0));pose(r,pos,yaw,T,face,a,scale)
# Native evaluated limb surfaces for contact-critical story beats. Preserve rig and original poses.
from mathutils.bvhtree import BVHTree
def limb_surface(rig,part):
 dg=bpy.context.evaluated_depsgraph_get();norm=lambda s:s.replace(' ','').lower()
 meshes=[o for o in rig.children_recursive if o.type=='MESH' and not o.hide_render]
 selected=[o for o in meshes if norm(part) in norm(o.name)]
 if not selected and part.endswith('Hand') and rig==R:
  side='R' if part.startswith('Right') else 'L';selected=[o for o in meshes if o.name.startswith(side+' ') and '27' in o.name and max(o.dimensions)>.12]
 if not selected and part.endswith('Hand'):
  side='R' if part.startswith('Right') else 'L';w=F.bone(rig,side+'_Wrist',(0,0,0));nearby=[]
  for o in meshes:
   ev=o.evaluated_get(dg);box=[ev.matrix_world@V(c) for c in ev.bound_box]
   lo=V([min(x[i] for x in box) for i in range(3)]);hi=V([max(x[i] for x in box) for i in range(3)])
   dims=hi-lo;c=(hi+lo)*.5;point=V([min(hi[i],max(lo[i],w[i])) for i in range(3)])
   if max(dims)>.12 and max(dims)<2.8 and (point-w).length<.55 and (c-w).length<1.35 and not any(x in o.name.lower() for x in ('cape','head','hair','eye','face')):
    nearby.append(((c-w).length,o))
  selected=[x[1] for x in sorted(nearby,key=lambda q:q[0])[:3]]
 if not selected:return [],None,[]
 trees=[];points=[];labels=[]
 for o in selected:
  ev=o.evaluated_get(dg);me=ev.to_mesh()
  try:
   co=[ev.matrix_world@v.co for v in me.vertices]
   poly=[tuple(q.vertices) for q in me.polygons]
   if co and poly:
    trees.append(BVHTree.FromPolygons(co,poly,all_triangles=False));points.extend(co);labels.append(o.name)
  finally:ev.to_mesh_clear()
 if not points:return [],None,[]
 c=V([(min(v[i] for v in points)+max(v[i] for v in points))*.5 for i in range(3)])
 return trees,c,labels
def surface_gap(trees,center,radius):
 distances=[tree.find_nearest(V(center))[3] for tree in trees]
 distances=[d for d in distances if d is not None]
 return None if not distances else float(min(distances)-radius)
def contact_sphere(rig,part,desired,radius=.72,floor_z=None):
 bpy.context.view_layer.update();trees,c,labels=limb_surface(rig,part)
 if not trees:raise RuntimeError(f'No evaluated native contact surface: {rig.name}/{part}')
 wanted=V(desired);origin=c.copy()
 if floor_z is not None:origin.z=floor_z;wanted.z=floor_z
 vec=wanted-origin
 if vec.length<1e-6:vec=V((1,0,0))
 vec.normalize()
 # The sphere center starts at the actual limb bound center; move outward until true mesh surface is tangent.
 # Exact same deterministic contact anchor is used at all launch frames; no collision simulation claims.
 lo=0.;hi=4.
 if surface_gap(trees,origin,radius) is None or surface_gap(trees,origin,radius)>.02:
  # Floor-plane origin can be vertically offset. Anchor on closest point to desired, constrain foot ball floor.
  hit=min((t.find_nearest(wanted) for t in trees),key=lambda v:v[3]);origin=hit[0].copy()
  if floor_z is not None:origin.z=floor_z
  vec=wanted-origin
  if vec.length<1e-6:vec=V((1,0,0))
  vec.normalize()
 if surface_gap(trees,origin,radius)>.03:raise RuntimeError(f'No physical tangent at {rig.name}/{part} floor plane')
 for _ in range(24):
  mid=(lo+hi)*.5;at=origin+vec*mid;gap=surface_gap(trees,at,radius)
  if gap is None:raise RuntimeError('BVH lost actual contact surface')
  if gap<.008:lo=mid
  else:hi=mid
 q=origin+vec*hi
 assert abs(surface_gap(trees,q,radius))<.015
 return q

# This 01c camera deliberately excludes evaluated head/hair geometry, without hiding native meshes.
# Owner pose and prop remain identical to the accepted tangent proof. Choose one stable camera from
# nearby native cinematic lenses; inspect actual head/ball projections before any still is made.
MYSTERY_CAMERA=None
MYSTERY_HOLD_DIRECTION=None
def mystery_other_trees():
 dg=bpy.context.evaluated_depsgraph_get();out={}
 for o in G.children_recursive:
  if o.type!='MESH' or o.hide_render or 'righthand' in o.name.lower().replace(' ',''):continue
  ev=o.evaluated_get(dg);me=ev.to_mesh()
  try:
   vv=[ev.matrix_world@v.co for v in me.vertices];pp=[tuple(v.vertices) for v in me.polygons]
   if not vv or not pp:continue
   out[o.name]=BVHTree.FromPolygons(vv,pp,all_triangles=False)
  finally:ev.to_mesh_clear()
 return out
def mystery_other_clearances(center,trees=None):
 out={}
 for name,t in (trees or mystery_other_trees()).items():
  d=t.find_nearest(V(center))[3]
  if d is not None:out[name]=float(d-.72)
 return out
def mystery_hold():
 global MYSTERY_HOLD_DIRECTION
 bpy.context.view_layer.update();_,hc,_=limb_surface(G,'RightHand')
 assert hc is not None
 if MYSTERY_HOLD_DIRECTION is not None:return contact_sphere(G,'RightHand',hc+MYSTERY_HOLD_DIRECTION)
 # Keep the same native hand pose, but present the ball below the wrist rather
 # than up into the owner's head. Solve the true tangent and clear all other body mesh triangles.
 desired=V((-.65,-.35,-.75)).normalized();options=[];trees=mystery_other_trees()
 for dx in (-1.,-.65,-.3,0.,.3,.65,1.):
  for dy in (-.8,-.4,0.,.4,.8):
   for dz in (-1.,-.65,-.35):
    d=V((dx,dy,dz)).normalized();point=contact_sphere(G,'RightHand',hc+d)
    if not 1.05<=point.z<=2.12:continue
    clear=mystery_other_clearances(point,trees)
    if not clear or min(clear.values())<.005:continue
    options.append(((d-desired).length+abs(point.z-1.9)*.12,d.copy(),point.copy(),min(clear.values())))
 assert options,'No native right-hand tangent below identity with body clearance'
 _,direction,point,clearance=min(options,key=lambda q:q[0]);MYSTERY_HOLD_DIRECTION=direction
 print('MYSTERY_LOWER_CARRY',list(point),list(direction),'otherBodyGap',round(clearance,5),flush=True)
 return point
def mystery_head_boxes():
 dg=bpy.context.evaluated_depsgraph_get();out={}
 for o in G.children_recursive:
  if o.type!='MESH' or o.hide_render:continue
  name=o.name.lower().replace(' ','')
  if not any(k in name for k in ('head','hair','face','eyelash','eyebrow','glasses','hat','eye','bun')):continue
  ev=o.evaluated_get(dg);out[o.name]=[ev.matrix_world@V(c) for c in ev.bound_box]
 assert out,'Native Grandma head/hair geometry required for mystery framing'
 return out
def mystery_ball_points():
 c=V(ball.location)
 return [c+V((x,y,z)).normalized()*.72 for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if (x,y,z)!=(0,0,0)]
def mystery_project(points,pos,rot,fr):
 inv=rot.inverted();q=[inv@(v-pos) for v in points]
 if any(v.z>=-0.8 for v in q):return None
 a=[(v.x/-v.z,v.y/-v.z) for v in q]
 return ((min(x for x,y in a)-fr[0])/(fr[1]-fr[0]),(max(x for x,y in a)-fr[0])/(fr[1]-fr[0]),(min(y for x,y in a)-fr[2])/(fr[3]-fr[2]),(max(y for x,y in a)-fr[2])/(fr[3]-fr[2]))
def mystery_intersects(box,margin=.02):
 return box is None or (box[1]>=-margin and box[0]<=1+margin and box[3]>=-margin and box[2]<=1+margin)
def mystery_camera_clear(pos,target,roll):
 # Match the author-near 0.8 native near-clip geometry gate against actual visible meshes.
 dg=bpy.context.evaluated_depsgraph_get();rot=(target-pos).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion();inv=rot.inverted()
 for o in S.objects:
  if o.type not in ('MESH','CURVE') or o.hide_render or o.name.startswith(('Mist','Smoke','Wave','Sea','Core','Ring')) or o in (F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.MIST,F.SMOKE,F.CORE,F.EYE,F.BED):continue
  ev=o.evaluated_get(dg);bb=[inv@(ev.matrix_world@V(v)-pos) for v in ev.bound_box];z=[-v.z for v in bb]
  if max(z)<=0 or min(z)>.8:continue
  me=ev.to_mesh()
  try:
   for v in me.vertices:
    q=inv@(ev.matrix_world@v.co-pos);d=-q.z
    if 0<d<=.8 and abs(q.x)<d*.6 and abs(q.y)<d:return False,o.name
  finally:ev.to_mesh_clear()
 return True,None
def mystery_camera():
 global MYSTERY_CAMERA
 if MYSTERY_CAMERA is not None:return MYSTERY_CAMERA
 dg=bpy.context.evaluated_depsgraph_get();head=mystery_head_boxes()
 hand=[]
 for o in G.children_recursive:
  if o.type=='MESH' and not o.hide_render and 'righthand' in o.name.lower().replace(' ',''):
   ev=o.evaluated_get(dg);hand.extend(ev.matrix_world@V(c) for c in ev.bound_box)
 assert hand,'No native right hand geometry'
 hc=V([(min(q[i] for q in hand)+max(q[i] for q in hand))*.5 for i in range(3)])
 bc=V(ball.location);focus=bc.lerp(hc,.32);bpoints=mystery_ball_points();choices=[];counts=[0,0,0,0]
 print('MYSTERY_NATIVE_BOUNDS',list(bc),list(hc),{k:[[round(min(v[i] for v in vs),3),round(max(v[i] for v in vs),3)] for i in range(3)] for k,vs in head.items()},flush=True)
 az0=math.atan2(2.8,4.55)
 for lens in (32,40,48,56,64,76,88):
  CAM.data.lens=lens;vf=CAM.data.view_frame(scene=S);vs=[(p.x/-p.z,p.y/-p.z) for p in vf]
  fr=(min(x for x,y in vs),max(x for x,y in vs),min(y for x,y in vs),max(y for x,y in vs))
  for da in (0,-15,15,-30,30,-45,45,-60,60,-75,75,-90,90,-105,105,-120,120,-150,150,180):
   az=az0+math.radians(da);direction=V((cos(az),sin(az),0));right=V((-sin(az),cos(az),0))
   for dist in (4.7,5.8,7.0,8.4):
    for el in (-1.1,-.9,-.7,-.5,-.2,.3,.9,1.8):
     pos=focus+direction*dist+V((0,0,el))
     if pos.z<.98:continue
     for dx in (-1.0,-.65,-.3,0,.3,.65,1.0):
      for dz in (-1.05,-.65,-.3,0,.35,.7):
       target=focus+right*dx+V((0,0,dz));rot=(target-pos).to_track_quat('-Z','Y')@Euler((0,0,math.radians(-1))).to_quaternion()
       counts[0]+=1;bb=mystery_project(bpoints,pos,rot,fr);hb=mystery_project(hand,pos,rot,fr)
       if bb is None or hb is None or min(bb[0],bb[2])<.05 or max(bb[1],bb[3])>.95:continue
       if not .23<=bb[1]-bb[0]<=.83:continue
       counts[1]+=1
       hx=(hb[0]+hb[1])*.5;hy=(hb[2]+hb[3])*.5
       if not (.055<hx<.945 and .055<hy<.945):continue
       counts[2]+=1
       if any(mystery_intersects(mystery_project(v,pos,rot,fr)) for v in head.values()):continue
       counts[3]+=1
       bx=(bb[0]+bb[1])*.5;by=(bb[2]+bb[3])*.5
       # Keep enough environment and favor existing reverse camera side and a medium close-up.
       score=abs(da)*.005+abs(lens-48)*.003+abs(bx-.42)+abs(by-.57)*.5+abs(hx-.6)*.35+abs(hy-.4)*.4+abs((bb[1]-bb[0])-.45)*.5
       choices.append((score,pos.copy(),target.copy(),lens,5.0,-1))
 print('MYSTERY_CANDIDATE_COUNTS',counts,flush=True)
 assert choices,'No compliant native hand-only camera, keep still gate closed'
 blocked=[]
 for _,pos,target,lens,fs,roll in sorted(choices,key=lambda a:a[0]):
  ok,why=mystery_camera_clear(pos,target,roll)
  if not ok:blocked.append(why);continue
  MYSTERY_CAMERA=(pos,target,lens,fs,roll)
  print('MYSTERY_NATIVE_CAMERA',list(pos),list(target),lens,'headParts',sorted(head),'excludedNear',len(blocked),flush=True)
  return MYSTERY_CAMERA
 raise RuntimeError(f'No camera passed actual near-clip: {sorted(set(blocked))}')

def stage(f):
 global EP02_FRAMEKEY
 EP02_FRAMEKEY=float(f);T=(f-1)/24;mark=(max(1,min(2880,int(math.floor(float(f)+.5))))-1)/24;q=next((a for a in CUTS if a['start']<=mark<a['end']),CUTS[-1]);T=max(q['start'],min(q['end']-1e-7,T));p=(T-q['start'])/q['duration'];d=T-q['start'];key=q['id'];active.clear()
 for r in (R,D,P,P2,G):see(r,False)
 for o in props:see(o,False)
 gate.rotation_euler.z=0;see(gate,True);see(fence,True);see(ball,True);ball.location=(.96,-2.88,.83);ball.rotation_euler=(.09,.13,.36)
 def hero(pos=(-.55,-1.60,.14),yaw=18,fc=2,A=None):pose(R,pos,yaw,T,fc,A)
 def owner(pos=(-3.0,.25,.14),yaw=-10,fc=0):
  pose(G,pos,yaw,T,fc,F.biped(yaw=yaw,lean=3,l=(-13,14,0),r=(-16,14,0),le=-31,re=-36,lk=8,rk=8),.78)
 def pileAt(flow=0):
  see(pile,True)
  for i,(o,v,phase) in enumerate(sample):
   o.location=v.lerp(V((4.25+(i%18)*.58,-6.3+(i//18)*.48,.62+(i%5)*.23+roadZ(4.25+(i%18)*.58-8.0))),flow);o.location.z+=.27*abs(sin(flow*7.1+phase))*sin(pi*flow);o.rotation_euler=(phase+flow*3,flow*7,phase*.5)
 def busAt(y,lift=0):
  see(bus,True);bus.location=route_pos((8.5,y,roadZ(y)+lift));bus.rotation_euler=(.145 if y>-3.5 else 0,0,-pi/2)
 def shot(pos,target,lens=42,fstop=3.0,roll=-1.5):return V(pos),V(target),lens,fstop,roll
 v=shot((3.55,-15.05,3.74),(.70,-1.45,2.90),37,3.1)
 if key in ('01a','01b'):
  see(window,True)
  # Reverse shot inside the yard: camera sits on the yard side of fence, avoids foreground planks.
  window.location=(-4.6,6.0,.12)
  # Exact original sphere radius .72, actual glass front at 5.76; tangent
  # at the locked 1.0s glass tick, .008 Blender-unit contact clearance.
  # A visibly lodged football sits against the pane until the locked 4.1s
  # release tick; continuous across the 3.5s shot cut. No teleport or penetration.
  front=5.76;tangent=front-.72-.008
  fly=E(T,0,1.0);hold=max(0,T-1.0);release=max(0,T-4.1);fall=min(1.,release/.62)
  y=4.48+(tangent-4.48)*fly
  if T>=1.0:y=tangent-.012*abs(sin(tau*6*hold))*math.exp(-hold*5)
  if T>=4.1:y=tangent-.48*E(release,0,.9)
  z=3.1-2.28*fall*fall
  if release>=.62:z=.82+.17*sin(pi*E(release,.62,.99))
  ball.location=(-4.55,y,z)
  ball.rotation_euler.y=.13+1.1*fly+.10*sin(tau*5*hold)*math.exp(-hold*5)+2.8*E(release,0,1.15)
  for i,o in enumerate(window_cracks):see(o,i<4 or T>=1.0+(i-4)*.012)
  # Author-native exact wob camera formula, small motivated push and impact
  # at story Foley cues. Native cut-safe bake keys these same transforms.
  k=E(T,0,1.4);down=E(T,4.1,4.8)
  cp,ct,ln,fs,rr=shot((-4.5,2.04-.06*k,3.08-.17*down),(-4.6,5.72,2.25-.22*down),21 if key=='01b' else 24,4.8,-.5)
  hh=.05;imp=.055*math.exp(-max(0,T-1.0)*5)*(T>=1.0)+.035*math.exp(-max(0,T-4.1)*5)*(T>=4.1)
  wob=F.wob;dist=(ct-cp).length
  ct=ct+dist*V((wob(T,1,.9)*hh+wob(T,21,8)*imp*.5,wob(T,5,.7)*hh*.4,wob(T,2,1.1)*hh+wob(T,22,9)*imp*.5))*.12*1.6
  cp=cp+V((wob(T,3,.6),wob(T,4,.5),wob(T,6,.8)))*hh+V((wob(T,31,9),0,wob(T,32,10)))*imp*.35
  v=cp,ct,ln,fs,rr+imp*4*wob(T,33,7)
 elif key=='01c':
  # Inside yard: owner closes gate while lifting the ball; crop at wrist/waist, no face reveal.
  pose(G,(2.2,4.8,.14),6,T,0,F.biped(yaw=6,lean=18,pitch=22,l=(-27,18,0),r=(-66,22,0),le=-42,re=-62,lk=17,rk=18),.78)
  bpy.context.view_layer.update();h=F.bone(G,'R_Wrist',(0,-.22,-.42));ball.location=mystery_hold();v=mystery_camera()
 elif key=='02a':
  pileAt();see(shop,True);ball.hide_render=True
  for i,(o,_,__) in enumerate(sample):see(o,i<44+int(132*E(p,0,.96)))
  v=shot((1.5,-16.1,8.5),(-3.9,2.8,2.75),34,5)
 elif key=='02b':
  see(count,True);pileAt();hero((.3,-1.65,.14),14,14,F.biped(yaw=14,lean=8,pitch=19,l=(-12,14,0),r=(-9,12,0)));ball.hide_render=True;v=shot((2.0,-17.8,4.0),(-1.0,.0,2.95),36,4.2)
 elif key in ('03a','06b'):
  def kicker(pp):
   k=E(pp,.25,.70);s=sin(pi*k)
   A=F.biped(yaw=18,lean=-8-6*s,twist=12*s,pitch=-12,turn=-13,l=(-18+24*s,15,0),r=(-16-18*s,17,0),le=-16,re=-16,lk=10,rk=12,step=18+22*s,spread=8)
   hero((-.55-.42*s,-1.6+.22*E(pp,.10,.40),.14),18,14 if key=='03a' else 2,A)
  # Physical boot tangent at exact release pose p=.26. Stage actual requested pose last.
  kicker(.26);launch=contact_sphere(R,'RightFoot',(.96,-2.88,.86),.72,.86);active.remove(R);kicker(p)
  rr=E(p,.26,.88);ball.location=launch.lerp(V((2.92,5.95,.87)),rr)+V((0,0,8.1*4*rr*(1-rr)));ball.rotation_euler.y=rr*6.5
  v=shot((4.5,-19.3,5.5),(.22,.45,4.35),34,4.2)
 elif key=='03b':
  hero((-1.7,-1.3,.14),-15,14,F.biped(yaw=-15,lean=6,pitch=22))
  pose(P,(2.1,-1.05,.14),-28,T,1,F.biped(yaw=-28,l=(-49,17,0),r=(-49,17,0),le=-55,re=-46))
  bpy.context.view_layer.update();ball.location=contact_sphere(P,'LeftHand',F.bone(P,'L_Wrist',(0,-.35,-.35))+V((.2,-.11,-.65)));v=shot((4.4,-18.1,4.0),(.1,-1.3,2.7),35,3.8)
 elif key=='04a':
  busAt(24);ball.hide_render=True;v=shot((-12.6,-18.5,36.5),(17.5,-5.1,2.8),26,8.0,-.5)
 elif key=='04b':
  busAt(24);see(ball,False);v=shot((20.5,6.4,12.3),(8.5,24,roadZ(24)+2.5),36,4.8)
 elif key=='05a':
  y=24-5*E(p,.22,.9);busAt(y);pose(D,route_pos((12.54,20.8-p*1.6,roadZ(20.8-p*1.6))),route_yaw(16),T,8,F.biped(yaw=route_yaw(16),lean=9,l=(-20,14,0),r=(-45,17,0),le=-23,re=-52,lk=10,rk=10))
  bpy.context.view_layer.update();see(cup,True);cup.location=F.bone(D,'R_Wrist',(0,-.38,-.39))+V((0,-.27,.14));ball.hide_render=True;v=shot((23.2,5.7,12.5),(10.65,22.0,roadZ(22)+2.9),36,4.1)
 elif key=='05b':
  y=19-7*E(p,0,1);busAt(y);walk(D,route_pos((12.1,y+6.1,roadZ(y+6.1))),route_yaw(0),7*p,T,8);ball.hide_render=True;v=shot((24.0,y-17.5,roadZ(y)+10.3),(10.2,y+2.0,roadZ(y)+2.4),31,4.8)
 elif key=='05c':
  busAt(12-6*E(p,0,1));hero(A=F.biped(yaw=18,lean=5,pitch=18,l=(-42,13,0),r=(-47,14,0),le=-60,re=-61),fc=10);bpy.context.view_layer.update();ball.location=contact_sphere(R,'RightHand',(F.bone(R,'R_Wrist',(0,-.32,-.40))+F.bone(R,'L_Wrist',(0,-.32,-.40)))*.5+V((0,0,-.75)));v=shot((2.0,-16.7,4.3),(.1,-1.1,3.0),37,3.8);see(bus,False)
 elif key=='06a':
  hero(A=F.biped(yaw=18,lean=5,twist=8,pitch=6,turn=-13,tilt=2,l=(-17,13,0),r=(-13,16,-6),le=-16,re=-24,lk=9,rk=18,step=11,spread=7));v=shot((3.55,-15.05,3.74),(.70,-1.45,2.90),37,3.1)
 elif key=='07a':
  hero((-.55,-1.6,.14),18,10);ball.hide_render=True;pileAt();gate.rotation_euler.z=-1.33*E(p,.18,.94);v=shot((3.7,-18.0,5.1),(.6,.4,2.9),37,4.5)
 elif key=='07b':
  ball.hide_render=True;gate.rotation_euler.z=-1.33;pileAt(E(p,.10,.94));busAt(6-3*E(p,0,1));v=shot((20.1,-18.8,12.8),(6.6,3.1,2.8),33,5.0)
 elif key=='07c':
  gate.rotation_euler.z=-1.33;ball.hide_render=True;pileAt(1);busAt(3-E(p,0,.46)*2.25,.31*sin(pi*E(p,0,.53)))
  for i,(o,_,phase) in enumerate(sample[:32]):
   xx=4.4+(i%8)*.72;yy=-9.95+(i//8)*.83;o.location=(xx,yy,roadZ(xx-8)+.58+(i%3)*.15)
  v=shot((20.0,-21.6,10.8),(8.2,.25,1.65),40,5)
 elif key=='07d':
  gate.rotation_euler.z=-1.33;ball.hide_render=True;pileAt(1);busAt(.75);walk(P,route_pos((12.16,.55-1.7*E(p,.10,.9),roadZ(.55-1.7*E(p,.10,.9)))),route_yaw(24),2*p,T,1);walk(P2,route_pos((12.25,3.30-1.1*E(p,.14,.88),roadZ(3.30-1.1*E(p,.14,.88))+.25)),route_yaw(18),1.6*p,T,1,.87);groundMarks[P2.name]-=.25;v=shot((23.2,-15.0,8.8),(10.9,1.1,2.4),38,4.5)
 elif key=='08a':
  gate.rotation_euler.z=-1.33;ball.hide_render=True;owner((2.2+1.2*p,-1.05,.14),14);see(slippers,True);slippers.location=(2.2+1.2*p,-1.05,.14);v=shot((2.1,-7.9,1.44),(2.9,-1.02,.56),48,3.4)
 elif key=='08b':
  gate.rotation_euler.z=-1.33;ball.hide_render=True;owner((2.4,-1.0,.14),-8);hero((-.80,-1.7,.14),23,0 if p>.50 else 14);see(slippers,True);slippers.location=(2.4,-1.0,.14);v=shot((3.1,-18.0,4.3),(.80,-1.55,2.5),37,4.1)
 if key in ('04b','05a','05b','07b','07c','07d'):
  v=(route_pos(v[0]),route_pos(v[1]),v[2],v[3],v[4])
 return q,v
# Use the original native FFT ocean, painted expressions, haze, scene compositor, Cycles settings.
F.setup();S.render.compositor_device='CPU';S.render.compositor_denoise_device='CPU';S.render.threads_mode='FIXED';S.render.threads=int(os.getenv('EP02_THREADS','2'));S.cycles.device='CPU';S.cycles.adaptive_min_samples=min(12,F.SPP) if mode in ('benchmark','draft','final') else 8;S.render.fps=24;S.frame_start=1;S.frame_end=2880
for ob in (F.WAVE,F.CL,F.CR,F.BW,F.DROP,F.SPARK,F.COLD,F.MIST,F.SMOKE,F.CORE,F.EYE,*F.RING,*[v[0] for v in F.FL.values()]):see(ob,False)
F.SEA.hide_render=False;F.BED.hide_render=True
for o in F.CROWD:o.hide_render=True
for o in F.FERRY:see(o,False)
for l in (F.P1,F.P2,F.P3):l.data.energy=0
F.SKY['moon'].inputs[0].default_value,F.SKY['moon'].inputs[1].default_value,F.SKY['moon'].inputs[2].default_value=V((.30,-1,.62)).normalized()
F.SKY['sky'].default_value=.55;F.SKY['flash'].default_value=0
S.view_settings.exposure=.44;F.CMP['fog'].default_value=(.03,.05,.085,1);F.CMP['amt'].default_value=.32;S.world.mist_settings.start=16;S.world.mist_settings.depth=120
F.CMP['glare'].inputs['Strength'].default_value=.32;F.CMP['lens'].inputs['Dispersion'].default_value=.006;F.CMP['lens'].inputs['Distortion'].default_value=-.012
F.KEY.data.color=(.55,.75,1.);F.fx.aim(F.KEY,(20,-60,45),(0,0,0));F.KEY.data.energy=1.1;F.light(F.BEACON,(0,12.5,15.6),2600)
F.GLOW.default_value=.55
def update(f,near_only=False):
 S.frame_set(int(math.floor(f)),subframe=float(f)-math.floor(f));q,v=stage(f);p,t,lens,fs,roll=v
 CAM.rotation_mode='QUATERNION';CAM.location=p;CAM.rotation_quaternion=(t-p).to_track_quat('-Z','Y')@Euler((0,0,math.radians(roll))).to_quaternion();CAM.data.lens=lens;CAM.data.dof.aperture_fstop=fs;CAM.data.dof.focus_distance=(t-p).length
 if not near_only:F.W.tick((f-1)/24);F.water(F.SEA,F.W.sea(0,-10,rough=.82))
 for node,k in F.fx.CLOCK:node.default_value=(f-1)/24*k
 F.light(F.RIM,p+V((-5,4,7)),700,'7fd6ff',t);F.light(F.FILL,p+V((-3,3.5,3.7)),280,'8fb4ff',t);F.light(F.WARM,t+V((2.2,-4.1,3.7)),580,'ffba83',t)
 bpy.context.view_layer.update()
 return q
out=Path(F.OUT);out.mkdir(parents=True,exist_ok=True)
# Native still batch only. Lens/project checks produce receipt for each requested frame.
if mode=='near':exec(compile(Path('ep02_near.py').read_text(),'ep02_near.py','exec'));sys.exit(0)
if mode=='bakeqa':exec(compile(Path('ep02_bake_probe.py').read_text(),'ep02_bake_probe.py','exec'));sys.exit(0)
if mode in ('benchmark','draft','final'):
 # Original native bake/shutter and exact evaluated near/contact helpers already proven in preflight.
 exec(compile(Path('ep02_bake_probe.py').read_text().split('frames=sorted(set(F.FR));want=selected_samples(frames);expected={}')[0],'ep02_native_production_qa','exec'))
 bake=ep02_bake_motion(F.FR);print('NATIVE_PRODUCTION_BAKE',json.dumps(bake),flush=True)
 rows=[];t0=time.time()
 for f in F.FR:
  st=time.time();q=update(f)
  rigs=[r.name for r in active];probe_props=[o.name for o in (ball,gate,bus,cup,slippers,*pile.children) if not o.hide_render]
  check=float_contact(rigs,probe_props,f);contact=contacts_on_stage(f);reveal=reveal_geometry(f,q['id'])
  row={'frame':f,'shot':q['id'],'flags':check['flags'],'soles':check['soles'],'wheels':check['wheels'],'near':check['near'],'prop_contact':contact,'reveal':reveal,'ball_center':[round(x,4) for x in ball.matrix_world.translation],'bus_center':[round(x,4) for x in bus.matrix_world.translation]};rows.append(row)
  if q['id'] in ('01a','01b'):
   T=(f-1)/24;verts=verts_world(glass_pane,bpy.context.evaluated_depsgraph_get());front=float(verts[:,1].min());gap=front-(float(ball.matrix_world.translation.y)+.72);cracks=sum(not o.hide_render for o in window_cracks)
   row['glass_contact']={'actual_pane_front':round(front,5),'sphere_signed_gap':round(gap,5),'visible_cracks':cracks,'event_time':T}
   if gap<-.001 or (f==25 and not .001<=gap<=.015):row['flags'].append({'kind':'ball-glass-contact','gap':gap})
   if T<1.0 and cracks!=4:row['flags'].append({'kind':'early-crack-event','cracks':cracks})
   if T>1.12 and cracks!=10:row['flags'].append({'kind':'missed-glass-event','cracks':cracks})
  # Check true native prop contact only where required by the approved staging (not airborne football).
  for key in ({'01c':['Grandma_Rig:RightHand'],'03b':['Pip_Rig:LeftHand'],'05c':['Soovierr_Rig:RightHand']}.get(q['id'],[])):
   gap=contact.get(key,{}).get('signed_surface_gap')
   if gap is None or not -.001<=gap<=.015:row['flags'].append({'kind':'held-ball-contact','part':key,'gap':gap})
  if f in (728,1899):
   key='Soovierr_Rig:RightFoot';gap=contact.get(key,{}).get('signed_surface_gap')
   if gap is None or not -.001<=gap<=.025:row['flags'].append({'kind':'kick-contact','part':key,'gap':gap})
  if q['id']=='01c' and (reveal.get('head_intersections') or not reveal.get('ball_inside') or reveal.get('other_body_gap_min',0)<.0049):row['flags'].append({'kind':'mystery-framing'})
  if q['id']=='08a' and (reveal.get('owner_head',{}).get('in_frame') or not all(v['in_frame'] for v in reveal.get('slippers',[]))):row['flags'].append({'kind':'slipper-mystery-framing'})
  if q['id']=='08b' and not (reveal.get('owner_head',{}).get('in_frame') and reveal.get('hero_head',{}).get('in_frame')):row['flags'].append({'kind':'reveal-framing'})
  if row['flags']:
   (out/'native-motion-qa.json').write_text(json.dumps({'mode':mode,'bake':bake,'rows':rows,'failed_frame':f},indent=2));raise RuntimeError(f'Native gate failed frame {f}: {row["flags"]}')
  path=out/f'{f:04}.jpg';S.render.filepath=str(path.resolve());bpy.ops.render.render(write_still=True)
  row['sha256']=hashlib.sha256(path.read_bytes()).hexdigest();row['seconds']=round(time.time()-st,4)
  print('NATIVE_SAVED',q['id'],f,row['sha256'],row['seconds'],flush=True)
  (out/'native-motion-qa.json').write_text(json.dumps({'mode':mode,'scale':F.SCALE,'samples':F.SPP,'threads':S.render.threads,'bake':bake,'rows':rows,'wall_seconds':round(time.time()-t0,3)},indent=1))
 sys.exit(0)
if mode=='stills' and os.getenv('EP02_BAKED_STILLS')=='1':
 exec(compile(Path('ep02_bake_probe.py').read_text().split('# Read only author-near')[0],'ep02_bake_native','exec'));print('NATIVE_STILL_BAKE',json.dumps(ep02_bake_motion(F.FR)),flush=True)
for f in F.FR:
 st=time.time();q=update(f);path=out/(f"{q['id']}-{f:04}.jpg" if os.getenv('EP02_LABEL_FRAME')=='1' else f"{q['id']}.jpg")
 from bpy_extras.object_utils import world_to_camera_view
 visible={o.name:list(round(x,4) for x in world_to_camera_view(S,CAM,o.matrix_world.translation)) for o in [ball,bus,gate] if not o.hide_render}
 print('QA_STILL',q['id'],f,json.dumps(visible),'rigs',','.join(r.name for r in active),flush=True)
 S.render.filepath=str(path.resolve());bpy.ops.render.render(write_still=True)
 print('SAVED',q['id'],f,hashlib.sha256(path.read_bytes()).hexdigest(),round(time.time()-st,1),flush=True)
