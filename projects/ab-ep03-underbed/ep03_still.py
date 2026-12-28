"""Native SoovWrld still gate: episode 03, clock position 06A. No animation export."""
from pathlib import Path
import os,sys,ast,math,hashlib
from math import sin,cos,pi,exp,tau
import bpy
from mathutils import Vector as V, Euler, Matrix
S=bpy.context.scene
K=Path(os.environ.get('SOOV_KIT',str(Path(__file__).resolve().parent/'kit'))).resolve()
assert hashlib.sha256((K/'set.blend').read_bytes()).hexdigest()=='ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2'
sys.path.insert(0,str(K));import fx
from fx import lin
from rig import insert_bone_keyframe
args=sys.argv[sys.argv.index('--')+1:];OUT,SCALE,SPP=args[:3]; SCALE=int(SCALE);SPP=int(SPP)
if (SCALE,SPP,args[3:])!=(25,8,['list','1']):raise RuntimeError('stills gate: only stills 25 8 list 1')
CAM=S.camera; SR=bpy.data.objects['Soovierr_Rig'];DR=bpy.data.objects['Dad_Rig'];PR=bpy.data.objects['Pip_Rig']
src=ast.parse((K/'film.py').read_text());use=[]
for node in src.body:
 if isinstance(node,ast.FunctionDef) and node.name in ('biped','wob','cape','face','bone','setup'):
  # No ocean in a dining room. Only remove visibility settings for unused sea/particle geometries.
  if node.name=='setup':node.body=[x for x in node.body if 'cycles.use_motion_blur=False' not in ast.unparse(x).replace(' ','') and 'visible_shadow=False' not in ast.unparse(x).replace(' ','')]
  use.append(node)
exec(compile(ast.fix_missing_locations(ast.Module(body=use,type_ignores=[])),str(K/'film.py'),'exec'))
for o in list(S.objects):o.hide_render=o not in (CAM,SR,DR,PR) and not any(o in rig.children_recursive for rig in (SR,DR,PR))
for r in (SR,DR,PR):
 r.animation_data_clear();r.location=(0,0,0);r.rotation_euler=(0,0,0)
 for b in r.pose.bones:b.matrix_basis.identity()
 for o in r.children_recursive:o.hide_render=False
CAM.animation_data_clear();CAM.data.animation_data_clear()
skey=fx.world();CMP=fx.compositor((.02,.05,.09,1));setup();S.render.compositor_device="CPU";S.render.compositor_denoise_device="CPU";S.cycles.denoising_use_gpu=False;S.cycles.adaptive_min_samples=min(12,SPP);S.render.fps=24;S.view_settings.exposure=.15
CMP['amt'].default_value=.25;CMP['glare'].inputs['Strength'].default_value=.32
CMP['lens'].inputs['Dispersion'].default_value=.006;CMP['lens'].inputs['Distortion'].default_value=-.012
S.world.mist_settings.start=16;S.world.mist_settings.depth=100
def M(name,h,rough=.55,metal=.05):
 m,n=fx.mat(name);b=n('ShaderNodeBsdfPrincipled',{'Base Color':lin(h),'Roughness':rough,'Metallic':metal});n('ShaderNodeOutputMaterial',{'Surface':b.outputs[0]});return m
def B(name,loc,dim,mat,b=.03):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if b:
  md=o.modifiers.new('Toy chamfer','BEVEL');md.width=b;md.segments=3;o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return o
def E(name,loc,sc,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=1,location=loc);o=bpy.context.object;o.name=name;o.scale=sc;o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
def area(n,loc,tgt,col,watts,size):
 l=fx.lamp(n,'AREA',col);l.data.shape='DISK';l.data.size=size;l.data.energy=watts;fx.aim(l,loc,tgt);return l
def pose(r,angles,rot,scale,which,anchor):
 r.scale=scale;r.rotation_mode='XYZ';r.rotation_euler=rot
 for nm,ang in angles.items():
  if nm in r.pose.bones:insert_bone_keyframe(r,nm,1,ang,(0,0,2.038) if nm=='Hips' else None)
 S.frame_set(1);bpy.context.view_layer.update();pt=bone(r,which,(0,0,0));r.location+=V(anchor)-pt;bpy.context.view_layer.update()
def ground(r,which):
 obs=[x for x in r.children_recursive if which in x.name and x.type=='MESH']
 if not obs:return
 d=bpy.context.evaluated_depsgraph_get();pts=[(v.matrix_world @ V(q)).z for o in obs for v in [o.evaluated_get(d)] for q in v.bound_box];r.location.z-=min(pts);bpy.context.view_layer.update()
# Matched floor POV, toe peeks beyond the hanging tablecloth.
wood=M('Honeyed oak','79604d');dark=M('Table walnut','48403e');hem=M('Woven teal cloth','297371',.82);trim=M('Linen piping','d8b58b',.78);rug=M('Rug indigo','33495c',.89);rstripe=M('Rug piping','718c93',.84)
for i in range(-12,13):B('Tight timber floorboard',(i*.76,.9,-.085),(.749,29,.17),wood,.013)
B('Rug textile',(.75,-1.63,.025),(3.80,5.42,.06),rug,.10)
for side in [-1,1]:
 B('Rug woven border',(.75+side*1.78,-1.64,.061),(.047,5.0,.013),rstripe,.003)
 for x in [-3.33,3.33]:B('Table walnut leg',(x,-2.04+side*1.88,1.45),(.32,.32,2.90),dark,.045)
B('Family table',(0,-2.04,2.93),(7.12,4.22,.16),dark,.07)
def clothmesh(n,j0,j1,m):
 nx=75;ny=8;verts=[];f=[]
 for j in range(ny+1):
  v=j0+(j1-j0)*j/ny
  for i in range(nx+1):
   x=-3.56+7.12*i/nx;edge=1.45+.43*exp(-((x-.18)**2)/1.8)+.076*cos(7*x);verts.append((x,.083-cos(7*x)*.10*(1-.6*v),edge+(2.99-edge)*v))
 for j in range(ny):
  for i in range(nx):
   k=j*(nx+1)+i;f.append([k,k+1,k+nx+2,k+nx+1])
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],f);me.update();o=fx.obj(n,me,m);return o
clothmesh('Woven hanging cloth',0,1,hem);edge=clothmesh('Sewn linen stripe',.07,.10,trim);edge.location.y=-.009
# Kit harbor behind the house visible through door; main cast/materials from set.blend.
for nam in ('Port and quays','Lighthouse','Distant port'):
 ob=bpy.data.objects.get(nam)
 if ob:
  # Relocate the original scenery to background, never over the floor/camera.
  ob.hide_render=False;ob.location.y+=82;ob.location.z-=2
back=M('Interior navy plaster','26384d')
B('Rear plaster',(0,6.0,4.2),(15,.23,8.4),back,.04)
for x in [-2.6,2.75]:B('Rear timber panel',(x,5.82,4.15),(.16,.22,8.30),wood,.02)
B('Door inset',(-.65,5.77,3.04),(3.75,.12,6.08),dark,.04)
B('Door threshold',(-.65,5.67,.16),(3.85,.31,.3),wood,.03)
B('Baseboard',(0,5.80,.23),(15,.25,.45),wood,.03)
# Three native source actors, the immediate family and a tall rigid-kneed visitor.
pose(DR,biped(lk=6,rk=23,turn=-8,tilt=-3),(-pi/2,0,-1.58),(.85,.85,.85),'R_Ankle',(.88,.57,.53));face('Dad',0)
pose(SR,cape(biped(r=(-104,12,5),re=-12,l=(-24,23,0),turn=-13,lk=13,rk=17),.4,.22),(-pi/2,0,1.72),(.80,)*3,'R_Wrist',(-.84,-.28,.39));face('Soovierr',14)
pose(PR,biped(lk=-5,rk=-5,spread=5,l=(-4,10,0),r=(-4,11,0)),(0,0,.14),(.80,.88,1.48),'Hips',(-.32,2.28,3.00));ground(PR,'Foot');face('Pip',0)
# The narrator occupies this lens. The hero does not intersect his own field of view.
for ob in SR.children_recursive: ob.hide_render=True
sockmat=M('Elder wool sock','e8d7b7',.91)
for ob in DR.children_recursive:
 if ob.type=='MESH' and ob.name.endswith('RightFoot'):
  for k in range(len(ob.data.materials)):ob.data.materials[k]=sockmat
# Story-specific grey visitor shoes; keep the native geometric silhouette and armature.
charcoal=M('Visitor charcoal felt','54616d',.6,.03)
for ob in PR.children_recursive:
 if ob.type=='MESH' and ('Foot' in ob.name or 'LowerLeg' in ob.name):
  for k in range(len(ob.data.materials)):ob.data.materials[k]=charcoal
print('ACTORS',[(r.name,tuple(r.location),[ob.name for ob in r.children_recursive if any(w in ob.name.lower() for w in ['shoe','foot','boot'])][:9]) for r in (DR,PR,SR)],flush=True)
# Original red slipper, tactile sole and seams; no rig is replaced by proxy meshes.
red=M('Red wool','ae4034',.91);sole=M('Soft dark rubber','492d31',.77)
# A slip-on: open heel to the right, domed toe toward frame left, full outsole, rolled cream lip.
cx=.15;cy=.40
E('Slipper long sole',(cx,cy,.15),(.78,.45,.14),sole)
E('Crimson wool footbed',(cx,cy,.23),(.75,.43,.14),red)
E('Round slipper toe',(cx-.26,cy,.43),(.52,.44,.35),red)
E('Raised cuff piping',(cx+.04,cy,.485),(.112,.45,.26),trim)
E('Sock behind the cuff',(cx+.25,cy,.45),(.21,.32,.19),sockmat)
for j in (-1,1):E('Pair of cream toe stitches',(cx-.37+.10*j,cy-.32,.54),(.050,.025,.058),trim)
area('Warm domestic pool',(-2.6,-1.8,2.7),(.2,.3,.45),(1,.66,.38),250,4.0)
area('Blue hall moon',(1.4,4.25,4.8),(-.25,2.1,.4),(.33,.68,1),780,5.0)
area('Soft bounce behind camera',(-3,-3,1.65),(0,.2,1),(.54,.7,.86),110,3.0)
CAM.location=(-.52,-2.45,.73);target=V((.04,.70,.80));CAM.rotation_mode='QUATERNION';CAM.rotation_quaternion=(target-CAM.location).to_track_quat('-Z','Y')
CAM.data.sensor_fit='VERTICAL';CAM.data.sensor_height=24;CAM.data.lens=24/(2*math.tan(math.radians(62)/2));CAM.data.dof.aperture_fstop=1.6;CAM.data.dof.focus_distance=(V((.28,.60,.45))-CAM.location).length
S.frame_set(1);bpy.context.view_layer.update()
path=Path(OUT);path.mkdir(parents=True,exist_ok=True);S.render.filepath=str((path/'soov-06a-v2.jpg').resolve());bpy.ops.render.render(write_still=True)
print('IMAGE',S.render.filepath,S.render.resolution_percentage,S.cycles.samples,flush=True)
