"""Native SoovWrld still gate: episode 03, clock position 06A. No animation export."""
from pathlib import Path
import os,sys,ast,math,hashlib
from math import sin,cos,pi,exp,tau
import bpy
from mathutils import Vector as V, Euler, Matrix
S=bpy.context.scene
K=Path(os.environ.get('SOOV_KIT','/workspace/shared/in-this-town-video/soovwrld-ultimate-animation-kit-main/kit')).resolve()
assert hashlib.sha256((K/'set.blend').read_bytes()).hexdigest()=='ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2'
sys.path.insert(0,str(K));import fx
from fx import lin
from rig import insert_bone_keyframe
args=sys.argv[sys.argv.index('--')+1:];OUT,SCALE,SPP=args[:3]; SCALE=int(SCALE);SPP=int(SPP)
if (SCALE,SPP) not in ((25,8),(33,10),(75,28)):raise RuntimeError('Only pinned native still/draft/final profiles')
if args[3]=='list': FR=[int(x) for x in args[4].split(',')]
else:
    first,last,step=map(int,args[3:6]);assert step==(2 if SCALE==33 else 1);FR=list(range(first,last+1,step))
CAM=S.camera; SR=bpy.data.objects['Soovierr_Rig'];DR=bpy.data.objects['Dad_Rig'];PR=bpy.data.objects['Pip_Rig']; GR=bpy.data.objects['Grandma_Rig']
src=ast.parse((K/'film.py').read_text());use=[]
for node in src.body:
 if isinstance(node,ast.FunctionDef) and node.name in ('biped','wob','cape','face','bone','setup'):
  # No ocean in a dining room. Only remove visibility settings for unused sea/particle geometries.
  if node.name=='setup':node.body=[x for x in node.body if 'cycles.use_motion_blur=False' not in ast.unparse(x).replace(' ','') and 'visible_shadow=False' not in ast.unparse(x).replace(' ','')]
  use.append(node)
exec(compile(ast.fix_missing_locations(ast.Module(body=use,type_ignores=[])),str(K/'film.py'),'exec'))
for o in list(S.objects):o.hide_render=o not in (CAM,SR,DR,PR,GR) and not any(o in rig.children_recursive for rig in (SR,DR,PR,GR))
for r in (SR,DR,PR,GR):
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
PIP_ORIGINAL={o:tuple(o.data.materials) for o in PR.children_recursive if o.type=='MESH'}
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
# Additional native staging, 22-cut episode. No motion export before the review gate.
import json,time
from mathutils import Quaternion
CLOCK=json.loads(Path(os.environ.get('EP03_CLOCK',str(Path(__file__).with_name('public-clock.json')))).read_text())
PULL_PLAN={'side': 'L', 'glove': 'L • X', 'glove_group': ['L • 27', 'L • X'], 'goal': [0.9416324496269226, -0.4160231947898865, 0.7061481475830078], 'position': [0.862147331237793, -2.3077433109283447, 1.3112012147903442], 'rotation': [1.6907963752746582, -0.20000000298023224, 2.5132741928100586], 'scale': [0.6000000238418579, 0.6000000238418579, 0.6000000238418579], 'bones': {'Hips': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 2.0380003452301025], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Chest': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Neck': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Head': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Hair': [[0.9998471736907959, -6.700993253616616e-05, -0.017477067187428474, 0.0], [-2.3693424999748913e-10, 0.9999926686286926, -0.0038341484032571316, 0.0], [0.01747719570994377, 0.0038335630670189857, 0.9998398423194885, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Hood': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9997459650039673, 0.022539610043168068, 0.0], [0.0, -0.022539610043168068, 0.9997459650039673, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape0': [[0.9994096755981445, 0.000877411337569356, 0.03434499725699425, 0.0], [-2.6227509053455833e-09, 0.9996738433837891, -0.02553858421742916, 0.0], [-0.03435620293021202, 0.025523507967591286, 0.9990836977958679, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape1': [[0.9986639022827148, 0.014517010189592838, 0.04959489405155182, 0.0], [-0.011639470234513283, 0.9982588887214661, -0.057824838906526566, 0.0], [-0.050347987562417984, 0.057170320302248, 0.9970940947532654, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape2': [[0.9975541830062866, -0.030585231259465218, 0.06284919381141663, 0.0], [0.03298921510577202, 0.9987491369247437, -0.03757505491375923, 0.0], [-0.06162133067846298, 0.03955649957060814, 0.9973154664039612, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape3': [[0.9920566082000732, -0.11069931834936142, 0.05974426493048668, 0.0], [0.10699902474880219, 0.9923275709152222, 0.061945635825395584, 0.0], [-0.0661432147026062, -0.05506100133061409, 0.9962897896766663, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape4': [[0.9878196716308594, -0.147908017039299, 0.04832715168595314, 0.0], [0.14228953421115875, 0.9843292236328125, 0.10416098684072495, 0.0], [-0.06297607719898224, -0.0960158184170723, 0.9933856129646301, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Shoulder': [[0.9925460815429688, 0.09603431820869446, 0.07503025978803635, 0.0], [-0.12186931073665619, 0.7821369767189026, 0.6110725402832031, 0.0], [-6.019563958403751e-09, -0.61566162109375, 0.7880106568336487, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Elbow': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.8987940549850464, 0.43837109208106995, 0.0], [0.0, -0.43837109208106995, 0.8987940549850464, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Wrist': [[0.9961947202682495, -0.08650609105825424, -0.010621616616845131, 0.0], [0.08715573698282242, 0.9887692332267761, 0.12140563130378723, 0.0], [6.440381561390041e-10, -0.12186937779188156, 0.9925461411476135, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Shoulder': [[0.9925461411476135, -0.11133326590061188, -0.04956876114010811, 0.0], [0.12186942994594574, 0.9067360162734985, 0.40370500087738037, 0.0], [-4.512397122624634e-09, -0.4067367613315582, 0.9135454297065735, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Elbow': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9396926164627075, 0.3420202434062958, 0.0], [0.0, -0.3420202434062958, 0.9396926164627075, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Wrist': [[0.9961947202682495, 0.08650609105825424, 0.010621616616845131, 0.0], [-0.08715573698282242, 0.9887692332267761, 0.12140563130378723, 0.0], [-6.440381561390041e-10, -0.12186937779188156, 0.9925461411476135, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Hip': [[0.993768036365509, 0.09088236093521118, -0.06454086303710938, 0.0], [-0.08715575188398361, 0.994482159614563, 0.058386288583278656, 0.0], [0.06949102878570557, -0.052397314459085464, 0.9962055683135986, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Knee': [[1.0, 1.3557788289462439e-15, -1.305465839502947e-16, 0.0], [-1.3557788289462439e-15, 0.9816272258758545, -0.19080890715122223, 0.0], [-1.305465839502947e-16, 0.19080890715122223, 0.9816272258758545, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Ankle': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9988399744033813, 0.04815249890089035, 0.0], [0.0, -0.04815249890089035, 0.9988399744033813, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Hip': [[0.993768036365509, -0.09088236093521118, 0.06454085558652878, 0.0], [0.08715575188398361, 0.994482159614563, 0.05838628113269806, 0.0], [-0.06949102133512497, -0.05239730700850487, 0.9962055683135986, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Knee': [[1.0, 1.3557788289462439e-15, -1.305465839502947e-16, 0.0], [-1.3557788289462439e-15, 0.9816272258758545, -0.19080890715122223, 0.0], [-1.305465839502947e-16, 0.19080890715122223, 0.9816272258758545, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Ankle': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9988399744033813, 0.04815249890089035, 0.0], [0.0, -0.04815249890089035, 0.9988399744033813, 0.0], [0.0, 0.0, 0.0, 1.0]]}, 'camera': [-1.25, -3.200000047683716, 0.800000011920929], 'target': [0.5299835801124573, 0.008308842778205872, 0.6499999761581421], 'lens': 17, 'k': 0.4796585439499116}  # actual approved F2160 native canonical rig, 7ca79c69 SHA
S.frame_end=CLOCK[-1]['end24']
assert all(1<=x<=S.frame_end for x in FR)
S.render.use_motion_blur=(SCALE!=25) # original native .42 centered shutter for moving render
# keep the exact prior still setup as the under-table set and camera.
native_rigs=(SR,DR,PR,GR)
native_mesh={r:tuple(r.children_recursive) for r in native_rigs}
under_objects=set(o for o in S.objects if not o.hide_render and o.type=='MESH' and not any(o in native_mesh[r] for r in native_rigs))
baseline={r:(r.location.copy(),r.rotation_euler.copy(),r.scale.copy(),{b.name:b.matrix_basis.copy() for b in r.pose.bones}) for r in native_rigs}
under_lights=[o for o in S.objects if o.type=='LIGHT' and not o.hide_render]
under_cam=(CAM.location.copy(),CAM.rotation_quaternion.copy(),CAM.data.lens,CAM.data.dof.focus_distance)
sock=next(o for o in DR.children_recursive if o.type=='MESH' and o.name.endswith('RightFoot'))
sock_original=bpy.data.materials.get('Plastic Dad') or None
shoe_parts=[o for o in under_objects if o.name.startswith(('Slipper long sole','Crimson wool footbed','Round slipper toe','Raised cuff piping','Sock behind the cuff','Pair of cream toe stitches'))]
shoe_home={o:o.location.copy() for o in shoe_parts}
# Reuse native harbor wall and author rigs; modular new interior only because source harbor has no beds/sofas.
navy=M('Interior blue','294759');blue=M('Quilt midnight blue','345c86');cream=M('Soft ivory','e6d6b4',.80);green=M('Sofa petrol','34575a',.78);warm=M('Honey trim','ca9c69',.65);silver=M('Brass clock','d7b17c',.43,.46);gray=M('Slate bank bench','647789',.75);glass=M('Television blue','1b3756',.28)
def collection(f):
 before=set(S.objects);f();new=set(S.objects)-before;return new
def parent_room():
 for i in range(-10,11):B('Floor timber',(i*.8,0,-.085),(.79,19,.17),wood,.012)
 B('Blue wall',(0,4.6,4.5),(24,.25,9),navy,.06)
 B('House ceiling',(0,.6,9.15),(24,11.5,.2),navy,.04)
 B('Right wall return',(11.7,.6,4.5),(.25,9.5,9),navy,.04)
 B('Panel frame',(0,4.42,4.25),(16,.12,.18),warm,.025)
 for x in [-6.5,6.5]:B('Wall timber upright',(x,4.4,4.5),(.2,.2,9),wood,.03)
 B('Window moon panel',(-4.35,4.38,5.55),(3.5,.18,3.0),glass,.04)
 for x in [-6.1,-4.35,-2.6]:B('Window mullion',(x,4.25,5.55),(.14,.14,3.12),cream,.028)
 for z in [4.03,5.55,7.07]:B('Window mullion',(-4.35,4.25,z),(3.6,.14,.14),cream,.025)
 B('Warm wood base',(0,4.40,.22),(16.8,.18,.40),warm,.02)
 for i in range(4):B('Side shelving',(5.2,4.17,1.3+i*1.2),(2.1,.86,.12),wood,.025)
 for i in range(5):
  B('Color book',(4.55+i*.23,4.07,3.0),(.18,.36,.83),[blue,cream,red,warm,navy][i],.02)
room=collection(parent_room)
def bedset():
 # Bed posts lift the native toy-style structure for a real open sleeping space.
 for x in [-2.45,2.45]:
  for y in [-2.9,2.9]:B('High bed pole',(x,y,1.5),(.40,.40,3.0),dark,.065)
 B('Bed support',(0,0,2.99),(5.25,6.35,.25),wood,.10)
 B('Ivory mattress',(0,0,3.35),(4.96,6.04,.60),cream,.18)
 B('Blue folded quilt',(0,-1.15,3.74),(5.02,3.44,.32),blue,.14)
 B('Bed headboard',(0,3.05,3.83),(5.4,.32,2.05),wood,.09)
 B('Pillow on bed',(0,1.89,3.74),(2.4,1.36,.34),cream,.16)
 for x in [-3.55,3.55]:
  B('Night cabinet',(x,2.1,.90),(1.43,1.45,1.80),wood,.09)
  B('Cabinet handle',(x,1.33,1.1),(.5,.1,.12),silver,.025)
bed=collection(bedset)
def dogset():
 dogmat=M('Dog honey fur','ab764d',.85);earmat=M('Dark puppy ears','543e30',.86)
 E('Puppy tummy',(0,-.2,4.2),(.67,1.05,.38),dogmat)
 E('Puppy head',(0,.79,4.23),(.51,.52,.46),dogmat)
 E('Puppy muzzle',(0,1.11,4.31),(.38,.30,.22),cream)
 E('Puppy nose',(0,1.37,4.40),(.18,.12,.10),earmat)
 for x in [-.23,.23]:E('Puppy dark eye',(x,1.19,4.46),(.068,.038,.075),earmat)
 for x in [-.38,.38]:
  E('Puppy floppy ear',(x,.88,4.06),(.19,.40,.16),earmat)
  for y in [-.83,.34]:
   E('Puppy paw',(x,y,4.56),(.17,.19,.53),dogmat)
 E('Puppy tail',(0,-1.14,4.18),(.21,.44,.18),dogmat)
dog=collection(dogset)
for o in dog:
 o.location.x=-o.location.x;o.location.y=-o.location.y;o.rotation_euler.z+=pi
def living_set():
 B('Sofa block base',(0,1.07,.67),(5.85,2.57,1.34),green,.19)
 B('Sofa seat upholstery',(0,.61,1.48),(5.2,1.83,.48),green,.16)
 B('Sofa back',(0,2.17,2.32),(5.85,.55,2.53),green,.18)
 for x in [-2.73,2.73]:B('Sofa arm',(x,.79,1.36),(.63,2.47,1.05),green,.16)
 B('Woven rug',(0,-2.06,.065),(5.95,4.2,.09),rug,.12)
 B('Rug border',(0,-3.98,.12),(5.63,.10,.013),rstripe,.004)
 B('TV housing',(-4.48,3.6,2.93),(3.85,.43,2.54),dark,.09)
 B('TV football green',(-4.48,3.36,3.05),(3.55,.065,2.18),M('Football pitch','32966b',.40),.05)
 for x in [-5.8,-3.1]:
  for z in [2.6,3.15,3.7]:B('TV player',(x,3.31,z),(.13,.035,.20),cream,.025)
 for x in [-5.88,-3.08]:B('TV sideline',(x,3.31,3.05),(.04,.04,1.96),cream,.005)
 B('TV half line',(-4.48,3.31,3.05),(.03,.04,1.96),cream,.005)
 B('TV side cabinet',(-4.48,3.6,.75),(4.0,1.08,1.5),wood,.08)
 E('Wall clock face',(3.0,4.36,5.65),(.69,.10,.69),cream)
 for i in range(12):
  a=tau*i/12;E('Clock hour tick',(3+.56*sin(a),4.24,5.65+.56*cos(a)),(.033,.016,.033),dark)
 B('Clock minute',(3,4.22,5.89),(.065,.03,.50),dark,.007)
 B('Clock hour',(3,4.20,5.77),(.10,.03,.28),dark,.008)
living=collection(living_set)
def bankset():
 # Three queue seats, ticket desk. Same licensed native family actors.
 for x in [-2.7,0,2.7]:
  B('Bank seat',(x,.80,1.30),(2.45,1.75,.30),gray,.10)
  B('Bank backrest',(x,1.56,2.12),(2.45,.22,1.75),gray,.08)
  for j in [-.85,.85]:B('Bank bench leg',(x+j,.8,.62),(.22,1.25,1.24),dark,.04)
 B('Queue ticket kiosk',(-4.75,1.7,2.15),(1.5,1.20,4.3),dark,.12)
 B('Queue ticket display',(-4.75,.99,3.15),(1.15,.08,.65),blue,.03)
 B('Counter ticket slot',(-4.75,.98,2.52),(.71,.06,.13),cream,.012)
bank=collection(bankset)
def dining_set():
 for x in [-3.1,3.1]:
  for y in [-2.7,.85]:B('Dining table leg',(x,y,1.43),(.25,.25,2.86),dark,.05)
 B('Dining table top',(0,-.93,2.98),(6.8,4.1,.24),wood,.08)
 for x in [-2.1,2.1]:
  B('Dining chair seat',(x,2.0,1.36),(1.80,1.43,.22),gray,.08)
  B('Dining chair back',(x,2.62,2.25),(1.80,.18,1.82),wood,.03)
  for j in [-.72,.72]:B('Dining chair foot',(x+j,2.1,.61),(.16,.86,1.22),dark,.03)
  E('Dinner plate',(x,-.18,3.14),(.56,.56,.045),cream)
  E('Food on plate',(x,-.18,3.24),(.27,.28,.10),red)
dining=collection(dining_set)
def hallset():
 B('Front door',(.1,4.38,3.5),(3.15,.18,7.0),dark,.08)
 B('Door frame left',(-1.57,4.18,3.5),(.20,.21,7.1),warm,.045)
 B('Door frame right',(1.77,4.18,3.5),(.20,.21,7.1),warm,.045)
 E('Door handle',(1.28,4.16,2.8),(.10,.13,.10),silver)
hall=collection(hallset)
def stairset():
 for i in range(8):
  B('Stair solid tread',(i*.63-2.1,2.0,.26+i*.31),(.64,2.4,.52+i*.62),wood,.028)
  B('Stair nosing',(i*.63-2.1,.77,.54+i*.62),(.64,.17,.12),warm,.025)
stairs=collection(stairset)
pillow=B('Travel pillow',(0,0,.4),(1.7,.95,.43),cream,.20)
fingers=[B('Long visitor finger '+str(i),(0,0,0),(.17,.16,1.0),charcoal,.055) for i in range(3)]
for o in fingers:o.hide_render=True
endfill=area('Under-table practical bounce',(-3,-4,1.1),(0,-1.2,1.4),(1,.66,.38),165,3.4);endfill.hide_render=True
drag_rug=B('Movable drag rug',(0,-2,.07),(5.1,3.30,.1),rug,.09)
fold_mesh=bpy.data.meshes.new('Lifted rug continuous mesh');fold_rug=fx.obj('Lifted rug continuous edge',fold_mesh,rug);fold_rug.hide_render=True
solid=fold_rug.modifiers.new('Rug thickness','SOLIDIFY');solid.thickness=.045;solid.offset=-1
orig_cloth=next(o for o in under_objects if o.name.startswith('Woven hanging cloth'));orig_stripe=next(o for o in under_objects if o.name.startswith('Sewn linen stripe'))
lifts={}
for src in (orig_cloth,orig_stripe):
 dup=src.copy();dup.data=src.data.copy();dup.name=src.name+' raised edge';S.collection.objects.link(dup);dup.hide_render=True;lifts[src]=dup
def folded_rug(center,points):
 # One contiguous textile, main bed remains flat beneath the elder. Raised left edge interpolates to the real hands.
 yy0,yy1=center-1.65,center+1.65
 if not all(-3.35<p.x<-1.70 and yy0+.05<p.y<yy1-.05 and .07<p.z<1.05 for p in points):return False
 pp=sorted(points,key=lambda p:p.y)
 if abs(pp[1].y-pp[0].y)<.10:return False
 anchors=[V((-2.55,yy0,.13)),*pp,V((-2.55,yy1,.13))]
 # Mathutils V stores IEEE float32; Python yy0/yy1 are float64. Build interpolation coordinates from
 # the actual same stored native anchors so a rounded endpoint cannot escape its own interval.
 from bisect import bisect_right
 ay=[float(p.y) for p in anchors]
 assert all(math.isfinite(y) for y in ay) and all(a<b for a,b in zip(ay,ay[1:])),ay
 ys=sorted(set([ay[0]+(ay[-1]-ay[0])*i/20 for i in range(1,20)]+ay));us=[0,.08,.16,.24,.36,.52,.72,1.0]
 verts=[];faces=[]
 for y in ys:
  assert ay[0]<=y<=ay[-1]
  j=max(0,min(len(ay)-2,bisect_right(ay,y)-1))
  a,b=anchors[j],anchors[j+1];t=max(0.,min(1.,(y-ay[j])/(ay[j+1]-ay[j])));t=t*t*(3-2*t);edge=a.lerp(b,t)
  for u in us:
   w=max(0,1-u/.22);w=w*w*(3-2*w)
   verts.append((-2.55+5.10*u+(edge.x+2.55)*w,y,.13+(edge.z-.13)*w))
 for j in range(len(ys)-1):
  for i in range(len(us)-1):
   n=j*len(us)+i;faces.append((n,n+1,n+1+len(us),n+len(us)))
 fold_mesh.clear_geometry();fold_mesh.from_pydata(verts,[],faces);fold_mesh.update();fold_rug.hide_render=False;bpy.context.view_layer.update();return True
def raised_cloth(goal,point):
 delta=V(point)-V(goal)
 if delta.length>.75 or point.z<1.15 or point.z>2.4:return False
 for src,dup in lifts.items():
  inv=dup.matrix_world.inverted().to_3x3();d=inv@delta
  for sv,v in zip(src.data.vertices,dup.data.vertices):
   p=sv.co;w=exp(-((p.x-goal.x)/.45)**2)*max(0,min(1,(2.99-p.z)/1.35))**1.2
   v.co=p+d*w
  dup.data.update();src.hide_render=True;dup.hide_render=False
 bpy.context.view_layer.update();return True
def animated_cloth(base,anchor,point,lift,release):
 # Exact native cloth vertices, fixed upper seam, continuous broad raise/lower, localized actual glove contact.
 # Both original linen stripe and woven shell share the same smooth textile displacement.
 held=1-release;delta=(V(point)-V(anchor))*held
 if delta.length>.75:print('CURTAIN_ACTIVE_UNREACHABLE',delta.length,flush=True)
 seam=0.
 for src,dup in lifts.items():
  for sv,v in zip(src.data.vertices,dup.data.vertices):
   p=sv.co;x=p.x;edge=1.45+.43*exp(-((x-.18)**2)/1.8)+.076*cos(7*x)
   t=max(0.,min(1.,(2.99-p.z)/(2.99-edge)))
   spread=.12+.88*exp(-((x-base.x)/1.70)**2)
   d=V((0,-.10*lift*spread*t**1.5,lift*spread*t**1.5))
   gripW=exp(-((x-base.x)/.52)**2)*t**1.4
   v.co=p+d+delta*gripW
   if abs(p.z-2.99)<1e-5:seam=max(seam,(v.co-p).length)
  dup.data.update();src.hide_render=True;dup.hide_render=False
 bpy.context.view_layer.update()
 return seam
for groups in [room,bed,dog,living,bank,dining,hall,stairs,{pillow,drag_rug,fold_rug}|set(lifts.values())]:
 for o in groups:o.hide_render=True
# Native direction helpers set author shared-axis quaternion directly. Anchor pose to actual joints.
def clear_pose(r):
 r.animation_data_clear();r.location=(0,0,0);r.rotation_mode='XYZ';r.rotation_euler=(0,0,0);r.scale=(1,)*3
 for b in r.pose.bones:b.matrix_basis.identity()
def show(r,on):
 for o in native_mesh[r]:o.hide_render=not on
 r.hide_render=not on
def place(r,sc,angles,loc,rot=(0,0,0),anchor='Hips',support=None):
 clear_pose(r);show(r,True)
 r.scale=(sc,)*3 if isinstance(sc,(int,float)) else sc;r.rotation_euler=rot
 for name,ang in angles.items():
  if name not in r.pose.bones:continue
  p=r.pose.bones[name];b=p.bone.matrix_local.to_quaternion()
  p.rotation_mode='QUATERNION';p.rotation_quaternion=b.inverted()@Euler([math.radians(a) for a in ang],'XYZ').to_quaternion()@b
  if name=='Hips':p.location=b.inverted()@V((0,0,2.038))
 bpy.context.view_layer.update()
 r.location+=V(loc)-bone(r,anchor,(0,0,0));bpy.context.view_layer.update()
 if support is not None:
  obs=[o for o in native_mesh[r] if o.type=='MESH' and not o.hide_render and ('Foot' in o.name or 'LowerLeg' in o.name or 'Head' in o.name or 'Torso' in o.name or 'Hand' in o.name)]
  d=bpy.context.evaluated_depsgraph_get();pts=[(v.matrix_world@V(q)).z for o in obs for v in [o.evaluated_get(d)] for q in v.bound_box]
  if pts:r.location.z+=support-min(pts)
 bpy.context.view_layer.update()
def seated(br=0):
 a=biped(lean=10+br,pitch=25+br,l=(-18,9,0),r=(-18,9,0),le=-31,re=-31,lk=65,rk=65,spread=5)
 for lab in ('L','R'):
  a[lab+'_Hip']=(-86,0,0);a[lab+'_Knee']=(91,0,0);a[lab+'_Ankle']=(-5,0,0)
 return a
def point_hand(r,side,target,steps=8):
 # Native armature CCD in actual joint space. No hand proxy, report residual after bounded rotations.
 target=V(target);w=side+'_Wrist'
 for i in range(steps):
  for name in (side+'_Elbow',side+'_Shoulder'):
   pb=r.pose.bones[name];a=bone(r,w,(0,0,0));p=bone(r,name,(0,0,0))
   aa=a-p;bb=target-p
   if aa.length<1e-5 or bb.length<1e-5:continue
   delta=aa.rotation_difference(bb);qg=r.matrix_world.to_quaternion()@pb.matrix.to_quaternion()
   delta=Quaternion(delta.axis,min(delta.angle,.38))
   pb.rotation_quaternion=pb.rotation_quaternion@(qg.inverted()@delta@qg)
   bpy.context.view_layer.update()
 return (bone(r,w,(0,0,0))-target).length
def hand_surface_detail(r,side,target):
 target=V(target);suffix='LeftHand' if side=='L' else 'RightHand'
 d=bpy.context.evaluated_depsgraph_get();wrist=bone(r,side+'_Wrist',(0,0,0))
 obs=[o for o in native_mesh[r] if o.type=='MESH' and o.name.endswith(suffix)]
 # Source Soovierr gloves use 27 and • X, rather than LeftHand/RightHand.
 if not obs and r==SR:
  gloves=[o for o in native_mesh[r] if o.type=='MESH' and ('27' in o.name or '• X' in o.name)]
  def center(o):
   ev=o.evaluated_get(d);return sum((ev.matrix_world@V(q) for q in ev.bound_box),V())/8
  if gloves:obs=[min(gloves,key=lambda o:(center(o)-wrist).length)]
 if not obs:raise RuntimeError('Native hand mesh unresolved for '+r.name+' '+side)
 best=1e9;chosen=None;world=None
 for o in obs:
  ev=o.evaluated_get(d);local=ev.matrix_world.inverted()@target
  hit,point,normal,index=ev.closest_point_on_mesh(local)
  if hit:
   dist=(ev.matrix_world@point-target).length
   if dist<best:best=dist;chosen=o.name;world=ev.matrix_world@point
 if chosen is None:raise RuntimeError('No actual evaluated hand surface '+r.name+' '+side)
 return best,world,chosen
def hand_surface(r,side,target):
 best,world,chosen=hand_surface_detail(r,side,target)
 print('NATIVE CONTACT',r.name,side,chosen,round(best,4),flush=True)
 return best
def precise(r,side,goal,shift=0,wristup=.17):
 # Minimize the actual evaluated native glove surface distance, not just the wrist bone.
 goal=V(goal);point_hand(r,side,goal+V((0,0,wristup)),14)
 best=None
 for j in range(8):
  e,point,name=hand_surface_detail(r,side,goal)
  state=(e,r.location.copy(),{n:r.pose.bones[n].matrix_basis.copy() for n in (side+'_Shoulder',side+'_Elbow',side+'_Wrist')},name)
  if best is None or e<best[0]:best=state
  if e<.035:break
  delta=goal-point
  if j<2 and shift:
   horizontal=V((delta.x,delta.y,0))
   if horizontal.length>.05:r.location+=horizontal.normalized()*min(shift/2,horizontal.length*.55);bpy.context.view_layer.update()
  point_hand(r,side,bone(r,side+'_Wrist',(0,0,0))+delta*.93,14)
 r.location=best[1]
 for n,m in best[2].items():r.pose.bones[n].matrix_basis=m
 bpy.context.view_layer.update()
 e,point,name=hand_surface_detail(r,side,goal)
 print('NATIVE PRECISION',r.name,side,name,round(e,4),flush=True)
 return e
def mesh_point(o,target):
 d=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(d);hit,p,n,i=ev.closest_point_on_mesh(ev.matrix_world.inverted()@V(target))
 if not hit:raise RuntimeError('Native prop closest surface failed '+o.name)
 return ev.matrix_world@p
def actor_bounds(r):
 d=bpy.context.evaluated_depsgraph_get();pts=[v.matrix_world@V(q) for o in native_mesh[r] if o.type=='MESH' and not o.hide_render for v in [o.evaluated_get(d)] for q in v.bound_box]
 return min(p.z for p in pts),max(p.z for p in pts)
def native_center(ob):
 d=bpy.context.evaluated_depsgraph_get();ev=ob.evaluated_get(d)
 return sum((ev.matrix_world@V(q) for q in ev.bound_box),V())/8

def glove_group(r,side):
 # Exact source wrist mesh grouping verified in prior canonical receipt, not arbitrary overlapping layers.
 if r==SR: return {bpy.data.objects[n] for n in (side+' • 27',side+' • X')}
 suffix='LeftHand' if side=='L' else 'RightHand'
 return {o for o in native_mesh[r] if o.type=='MESH' and o.name.endswith(suffix)}

def scene_ray_test():
 from mathutils.bvhtree import BVHTree
 dg=bpy.context.evaluated_depsgraph_get();trees=[]
 for ob in S.objects:
  if ob.type!='MESH' or ob.hide_render:continue
  ev=ob.evaluated_get(dg)
  if len(ev.data.vertices)==0:continue
  tree=BVHTree.FromObject(ob,dg)
  if tree:trees.append((ob,tree,ev.matrix_world.copy(),ev.matrix_world.inverted()))
 def blocked(eye,q,excepts):
  total=(q-eye).length
  for ob,tree,m,inv in trees:
   if ob in excepts:continue
   a=inv@eye;delta=inv@q-a
   if delta.length<1e-6:continue
   hit,n,index,dist=tree.ray_cast(a,delta.normalized(),delta.length)
   if hit is not None and (m@hit-eye).length<total-.045:return True
  return False
 return blocked

def pull_visibility(eye,blocked,sides=('L',)):
 sc=native_center(sock)
 sockpts=[mesh_point(sock,sc+(eye-sc).normalized()*2),mesh_point(sock,sc+V((-.5,0,.14))),mesh_point(sock,sc+V((.5,0,.14))),mesh_point(sock,sc+V((0,-.5,.12)))]
 ss=sum(not blocked(eye,q,{sock}) for q in sockpts)
 gg={}
 for side in sides:
  gs=glove_group(SR,side);gl=bpy.data.objects[side+' • X'];gc=native_center(gl)
  pts=[mesh_point(gl,gc+(eye-gc).normalized()*2),mesh_point(gl,gc+V((0,-.5,0)))]
  for layer in gs-{gl}:
   c=native_center(layer);pts.append(mesh_point(layer,c+(eye-c).normalized()*2))
  gg[side]=min(2,sum(not blocked(eye,q,gs) for q in pts))
 shoepts=[V((.15,.40,.43)),V((-.15,.40,.62)),V((.28,.40,.23))]
 vv=sum(not blocked(eye,q,set(shoe_parts)) for q in shoepts)
 return ss,gg,vv

HOLD_PLAN={'rank': 0.5481894744823619, 'left': [0.8052787780761719, -1.6872636079788208, 0.9839103817939758], 'right': [0.7897325754165649, -0.9068650603294373, 0.9321523904800415], 'errorL': 0.03071824357479934, 'errorR': 0.0456824467694614, 'floorGap': 2.2649765014925993e-08, 'height': 2.807966947555542, 'apart': 1.8507486156132267, 'hip': [1.3382625579833984, -1.3199394941329956, 1.3336607217788696], 'position': [1.7378790378570557, -1.3199394941329956, -0.214254230260849], 'rotation': [0.0, 0.0, 4.71238899230957], 'scale': [0.6000000238418579, 0.6000000238418579, 0.6000000238418579], 'bones': {'Hips': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 2.0380003452301025], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Chest': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.45399054884910583, -0.891006588935852, 0.0], [0.0, 0.891006588935852, 0.45399054884910583, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Neck': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9387338757514954, 0.3446429371833801, 0.0], [0.0, -0.3446429371833801, 0.9387338757514954, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Head': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9945219159126282, -0.10452838242053986, 0.0], [0.0, 0.10452838242053986, 0.9945219159126282, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Hair': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Hood': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape0': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape1': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape2': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape3': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'Cape4': [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Shoulder': [[0.8318598866462708, -0.5299692749977112, 0.16474764049053192, 0.0], [-0.1796099841594696, 0.023795129731297493, 0.9834502935409546, 0.0], [-0.5251184701919556, -0.8476831912994385, -0.07539355754852295, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Elbow': [[0.9789164066314697, -0.1045658215880394, 0.17546655237674713, 0.0], [0.07368815690279007, 0.9819697737693787, 0.17408403754234314, 0.0], [-0.19050611555576324, -0.15748392045497894, 0.9689716696739197, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Wrist': [[0.9961947202682495, -0.08650609105825424, -0.010621616616845131, 0.0], [0.08715573698282242, 0.9887692332267761, 0.12140563130378723, 0.0], [6.440381561390041e-10, -0.12186937779188156, 0.9925461411476135, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Shoulder': [[0.8456817865371704, 0.5137920379638672, -0.14436087012290955, 0.0], [0.18361108005046844, -0.02611968107521534, 0.9826520085334778, 0.0], [0.5011080503463745, -0.8575171828269958, -0.11642685532569885, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Elbow': [[0.9913724064826965, 0.00933761801570654, -0.1307424008846283, 0.0], [-0.00662864139303565, 0.9997545480728149, 0.02113984525203705, 0.0], [0.13090769946575165, -0.02009081467986107, 0.9911909699440002, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Wrist': [[0.9961947202682495, 0.08650609105825424, 0.010621616616845131, 0.0], [-0.08715573698282242, 0.9887692332267761, 0.12140563130378723, 0.0], [-6.440381561390041e-10, -0.12186937779188156, 0.9925461411476135, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Hip': [[1.0, -7.986468375520417e-08, -5.1864731176465284e-08, 0.0], [7.986468375520417e-08, 0.4067366123199463, 0.9135454893112183, 0.0], [-5.186473828189264e-08, -0.9135454893112183, 0.4067366123199463, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Knee': [[1.0, 7.104345696527358e-15, -7.229435522177873e-15, 0.0], [-7.104345696527358e-15, -0.017452603206038475, -0.9998477697372437, 0.0], [-7.229435522177873e-15, 0.9998477697372437, -0.017452603206038475, 0.0], [0.0, 0.0, 0.0, 1.0]], 'L_Ankle': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9925461411476135, 0.1218692883849144, 0.0], [0.0, -0.1218692883849144, 0.9925461411476135, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Hip': [[1.0, -7.986468375520417e-08, -5.1864731176465284e-08, 0.0], [7.986468375520417e-08, 0.4067366123199463, 0.9135454893112183, 0.0], [-5.186473828189264e-08, -0.9135454893112183, 0.4067366123199463, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Knee': [[1.0, 7.104345696527358e-15, -7.229435522177873e-15, 0.0], [-7.104345696527358e-15, -0.017452603206038475, -0.9998477697372437, 0.0], [-7.229435522177873e-15, 0.9998477697372437, -0.017452603206038475, 0.0], [0.0, 0.0, 0.0, 1.0]], 'R_Ankle': [[1.0, 0.0, 0.0, 0.0], [0.0, 0.9925461411476135, 0.1218692883849144, 0.0], [0.0, -0.1218692883849144, 0.9925461411476135, 0.0], [0.0, 0.0, 0.0, 1.0]]}, 'meshL': 'L • X', 'meshR': 'R • X', 'camera': [-2.5, -0.7199394702911377, 2.200000047683716], 'target': [0.9056570529937744, -1.3016393184661865, 1.033157229423523], 'lens': 17, 'visibleSock': 2, 'visibleGlove': {'L': 2, 'R': 2}, 'visibleShoe': 3, 'frame': 2410} # exact native canonical still F2410 source 251cc7d31f68a6b399c20b3799b341bb780979b7, archive18105314900; no per-frame selection

def choose_hold_candidate(f):
 q=HOLD_PLAN;show(SR,True);SR.rotation_mode='XYZ';SR.location=q['position'];SR.rotation_euler=q['rotation'];SR.scale=q['scale']
 for pb in SR.pose.bones:pb.matrix_basis=Matrix(q['bones'][pb.name])
 bpy.context.view_layer.update()
 a,b=mesh_point(sock,V(q['left'])),mesh_point(sock,V(q['right']))
 mn,mx=actor_bounds(SR);hm=bone(SR,'Hips',(0,0,0)).lerp(bone(SR,'Neck',(0,0,0)),.5);em=bone(DR,'Hips',(0,0,0)).lerp(bone(DR,'Neck',(0,0,0)),.5)
 eL,_,glL=hand_surface_detail(SR,'L',a);eR,_,glR=hand_surface_detail(SR,'R',b)
 return {**q,'errorL':eL,'errorR':eR,'floorGap':abs(mn-.055),'height':mx,'apart':V((hm.x-em.x,hm.y-em.y,0)).length,'meshL':glL,'meshR':glR,'surfaceDrift':max((a-V(q['left'])).length,(b-V(q['right'])).length)}
def grip(r,side,goal,shift=.5,wristup=.35):
 goal=V(goal);wtarget=goal+V((0,0,wristup))
 for j in range(3):
  point_hand(r,side,wtarget,10)
  off=wtarget-bone(r,side+'_Wrist',(0,0,0))
  if j<2 and shift:
   horizontal=V((off.x,off.y,0))
   if horizontal.length>.08:r.location+=horizontal.normalized()*min(horizontal.length*.65,shift/2);bpy.context.view_layer.update()
 return round(hand_surface(r,side,goal),3)
def visitor_wardrobe(visitor):
 for o,mats in PIP_ORIGINAL.items():
  for i,m in enumerate(mats):
   if visitor and not 'Head' in o.name and not 'Face' in o.name:
    o.data.materials[i]=charcoal
   else:o.data.materials[i]=m
def face_at(r,i):
 role=r.name.split('_')[0];face(role,i)
def envelope(a,b,u):
 q=max(0,min(1,(u-a)/max(.0001,b-a)));return q*q*(3-2*q)
def enable(group):
 for o in group:o.hide_render=False
def restored(r):
 clear_pose(r);r.location,r.rotation_euler,r.scale,bones=baseline[r]
 for b in r.pose.bones:b.matrix_basis=bones[b.name]
def stage(f):
 shot=next(s for s in CLOCK if s['start24']<=f<=s['end24'])
 action=shot['action'];kind=shot['stage'];T=(f-1)/24;u=(f-shot['start24'])/max(1,shot['end24']-shot['start24']);br=1.1*sin(tau*.42*T);k=envelope(.18,.83,u);ramp=envelope(.05,.8,u)
 if action=='exit' and u<.40:action='hold' # intentional internal cut at heard slipper cue, first show both hands
 S.frame_set(f);endfill.hide_render=True;pillow.rotation_mode='XYZ';pillow.rotation_euler=(0,0,0);pillow.scale=(1,1,1);fold_rug.hide_render=True
 for dup in lifts.values():dup.hide_render=True
 for o in fingers:o.hide_render=True
 visitor_wardrobe(action in ('bed-danger','tall','knees','under','reach','pull','hold','exit'));CONTACT=[]
 for o in room|bed|dog|living|bank|dining|hall|stairs|{pillow,drag_rug}|under_objects:o.hide_render=True
 for r in native_rigs:show(r,False)
 for o in shoe_parts:o.location=shoe_home[o]
 # Under-table stage is the original accepted actual still; variants preserve the position.
 if kind=='under':
  enable(under_objects);restored(DR);restored(PR);restored(SR)
  show(DR,True);show(PR,True);show(SR,False)
  if action=='under':pass
  if action=='reach':
   # Rigged native arm reaches, knees still straight. Lean from hips, not a knee bend.
   place(PR,(.80,.88,1.48),biped(lean=78+12*k,r=(-102,3,0),re=-5,lk=-5,rk=-5,spread=5),(-.32,2.28,3.00),rot=(0,0,.14),support=None)
   ground(PR,'Foot')
   PR.pose.bones['R_Elbow'].scale=(1,1.42,1);bpy.context.view_layer.update()
   goal=(.30,.48,.58)
   point_hand(PR,'R',goal,14)
   palm=bone(PR,'R_Wrist',(0,0,0));reach=V(goal)-palm
   for i,fo in enumerate(fingers):
    start=palm+V(((i-1)*.14,0,0));final=V(goal)+V(((i-1)*.19,0,.10));tip=start.lerp(final,.12+.88*envelope(.03,.43,u));d=tip-start
    fo.hide_render=False;fo.location=(start+tip)/2;fo.scale.z=d.length;fo.rotation_mode='QUATERNION';fo.rotation_quaternion=d.to_track_quat('Z','Y')
   bpy.context.view_layer.update()
   CONTACT.append(('center finger tip gap' if u>=.43 else 'intentional reach progress',round(((fingers[1].matrix_world@V((0,0,.5)))-V(goal)).length,3) if u>=.43 else round(envelope(.03,.43,u),3)))
  if action in ('pull','hold'):
   actual_k=1 if action=='hold' else k
   DR.location.y-=1.9*actual_k;bpy.context.view_layer.update()
   for o in shoe_parts:
    if o.name.startswith('Sock behind'):o.hide_render=actual_k>.4
   if action=='hold':
    hold=choose_hold_candidate(f);pull_view=(V(hold['camera']),V(hold['target']),hold['lens'])
    CONTACT.extend([('two actual native glove surface L',round(hold['errorL'],3)),('two actual native glove surface R',round(hold['errorR'],3)),('hero support floor gap',round(hold['floorGap'],3)),('native rig max height',round(hold['height'],3)),('hero elder torso separation',round(hold['apart'],3)),('frozen both sock exterior drift',round(hold['surfaceDrift'],6))])
   elif actual_k<.82:
    delta=V((0,-1.9*(actual_k-PULL_PLAN['k']),0));goal=V(PULL_PLAN['goal'])+delta
    # Same canonical actual bone matrices, full camera translation maintains the true actor/sock relation.
    show(SR,True);SR.rotation_mode='XYZ';SR.location=V(PULL_PLAN['position'])+delta;SR.rotation_euler=PULL_PLAN['rotation'];SR.scale=PULL_PLAN['scale']
    for pb in SR.pose.bones:pb.matrix_basis=Matrix(PULL_PLAN['bones'][pb.name])
    bpy.context.view_layer.update();side=PULL_PLAN['side'];mn,mx=actor_bounds(SR)
    surface=mesh_point(sock,goal);CONTACT.append(('frozen sock exterior position drift',round((surface-goal).length,5)))
    CONTACT.append(('frozen canonical glove to actual sock exterior',round(hand_surface(SR,side,goal),3)))
    CONTACT.append(('hero support floor gap',round(abs(mn-.055),3)))
    pull_view=(V(PULL_PLAN['camera'])+delta,V(PULL_PLAN['target'])+delta,PULL_PLAN['lens'])
   # Brief closing fingers after tug begins, before the deliberate empty-shoe camera cut; not active at canonical midpoint.
   if action=='pull' and .57<k<.80:
    q=min(1,(k-.57)/.10)*min(1,(.80-k)/.08)
    place(PR,(.80,.88,1.48),biped(lean=78+12*q,r=(-102,3,0),re=-5,lk=-5,rk=-5,spread=5),(-.32,2.28,3.00),rot=(0,0,.14),support=None);ground(PR,'Foot')
    PR.pose.bones['R_Elbow'].scale=(1,1.42,1);bpy.context.view_layer.update();point_hand(PR,'R',(.30,.48,.58),14)
    palm=bone(PR,'R_Wrist',(0,0,0))
    for i,fo in enumerate(fingers):
     start=palm+V(((i-1)*.14,0,0));dest=V((.30+(i-1)*.14,.48,.63));tip=start.lerp(dest,.35+.65*q);d=tip-start;fo.hide_render=False;fo.location=(start+tip)/2;fo.scale.z=d.length;fo.rotation_mode='QUATERNION';fo.rotation_quaternion=d.to_track_quat('Z','Y')
    CONTACT.append(('intentional fingers closing phase',round(q,3)))
   for o in shoe_parts:
    if o.name.startswith('Sock behind'):o.hide_render=actual_k>.4
   show(SR,actual_k<.82 or action=='hold')
   if actual_k<.82 or action=='hold':
    bpy.context.view_layer.update();ss,gg,vv=pull_visibility(pull_view[0],scene_ray_test(),('L','R') if action=='hold' else ('L',))
    CONTACT.append(('actual rendered sock visible /4',ss));CONTACT.append(('actual rendered left glove visible /2',gg['L']));CONTACT.append(('actual rendered slipper visible /3',vv))
    if action=='hold':CONTACT.append(('actual rendered right glove visible /2',gg['R']))

  if action=='exit':
   DR.location.y-=1.9
   place(PR,(.80,.88,1.48),biped(lean=3,pitch=0,lk=-5,rk=-5,step=6*sin(tau*T*.7),r=(-14,3,0),re=-10),(-.32,2.28+3.7*k,3),support=.02)
   hand=bone(PR,'R_Wrist',(0,0,0));shift=hand-V((.15,.4,.48));shift.z-=.12
   for o in shoe_parts:
    o.location=shoe_home[o]+shift
    if o.name.startswith('Sock behind'):o.hide_render=True
   bpy.context.view_layer.update();cuff=next(o for o in shoe_parts if o.name.startswith('Raised cuff piping'));nominal=cuff.location.copy();_,glove_pt,_=hand_surface_detail(PR,'R',nominal);surface=mesh_point(cuff,glove_pt);correction=glove_pt-surface
   if correction.length<.75:
    for o in shoe_parts:o.location+=correction
    bpy.context.view_layer.update()
   surface=mesh_point(cuff,glove_pt);CONTACT.append(('actual carried cuff to native glove',round(hand_surface(PR,'R',surface),3)))
  CAM.location=under_cam[0]+V((.035*wob(T,3,.6),-.055*k,.025*wob(T,6,.7)))
  CAM.rotation_quaternion=under_cam[1];CAM.data.lens=under_cam[2];CAM.data.dof.focus_distance=under_cam[3];CAM.data.dof.aperture_fstop=1.6
  # 06a remains the same exact camera at the shot midpoint; no geometry change.
  if action=='under':CAM.location=under_cam[0]
  if action in ('pull','hold'):
   if k<.82 or action=='hold':
    CAM.location,tg,CAM.data.lens=pull_view;CAM.rotation_quaternion=(tg-CAM.location).to_track_quat('-Z','Y');CAM.data.dof.focus_distance=(tg-CAM.location).length
   else:
    CAM.location=under_cam[0];CAM.rotation_quaternion=under_cam[1];CAM.data.lens=under_cam[2];CAM.data.dof.focus_distance=under_cam[3]
  if action=='exit':
   CAM.location=V((-4.8,1.1,2.3));tg=V((-.32,2.28+3.7*k,3.0));CAM.rotation_quaternion=(tg-CAM.location).to_track_quat('-Z','Y');CAM.data.lens=21;CAM.data.dof.focus_distance=(tg-CAM.location).length
  shot['contacts']=CONTACT;bpy.context.view_layer.update();return shot
 enable(room)
 if kind in ('hall','stairs'):enable(hall)
 if kind=='stairs':enable(stairs)
 if kind=='bed':enable(bed)
 if kind=='living' or kind=='drag':enable(living)
 if kind=='bank':enable(bank)
 if kind=='dining-open':enable(dining)
 if kind in ('dining','ending'):
  for o in under_objects:
   if any(o.name.startswith(z) for z in ('Woven hanging','Sewn linen','Table walnut leg','Family table','Rug textile','Rug woven border')):o.hide_render=False
 # Put the three lights in proper cinematic locations for larger scenes.
 for o in under_lights:
  if o.name.startswith('Warm domestic'):fx.aim(o,(-4,-3,6),(0,0,2));o.data.energy=670
  elif o.name.startswith('Blue hall'):fx.aim(o,(2.7,3.6,7.8),(0,0,3));o.data.energy=1600
  elif o.name.startswith('Soft bounce'):fx.aim(o,(-4,-6,3.5),(0,0,2));o.data.energy=155
 sleepy=lambda: biped(lean=9+br, pitch=20+br,l=(-15,12,0),r=(-18,12,0),le=-30,re=-32,lk=65,rk=65,step=0,spread=5)
 regular=lambda **kwargs: biped(lean=br,**kwargs)
 if action=='bed-danger':
  # Exact native actual world mesh bounds of the broad quilt and hard mattress.
  # A little extra translation is needed: original trail clearance remained -.264 and cut through mattress/child.
  sl=envelope(.68,.86,u);travel=5.80;mark=-travel*sl
  place(DR,.70,biped(lean=0,pitch=9),(mark,-.35,4.4),(-pi/2,0,-pi/2),support=3.85);face_at(DR,23)
  quilt,qb,qv,qn=world_geometry([bpy.data.objects['Blue folded quilt']])
  mattress,mb,mv,mn=world_geometry([bpy.data.objects['Ivory mattress']])
  _,eb,poseVerts,_=world_geometry(native_mesh[DR])
  trail=eb[1][0]-mark;bedEdge=min(qb[0][0],mb[0][0])
  # Solve last actual load-bearing quilt contact by replaying the same fixed native horizontal pose
  # through its slide path, testing evaluated low vertices against real quilt triangles. Hair bbox is not support.
  loaded=[v.copy() for v in poseVerts if v.z<=eb[0][2]+.28 and qb[0][1]-.001<=v.y<=qb[1][1]+.001]
  def has_support(test):
   supportZ=qb[1][2]-.05-.05*envelope(.30,.92,test);dz=supportZ-eb[0][2]
   for v in loaded:
    w=V((v.x-mark-travel*test,v.y,v.z+dz))
    if not(qb[0][0]-.001<=w.x<=qb[1][0]+.001):continue
    loc,nrm,idx,d=quilt.ray_cast(w+V((0,0,1.3)),V((0,0,-1)),1.8)
    if loc is not None and -.24<=w.z-loc.z<=.12:return True
   return False
  lo=.0;hi=1.
  if not has_support(lo):raise RuntimeError('Initial exact native quilt support missing')
  for _ in range(18):
   q=(lo+hi)/2
   if has_support(q):lo=q
   else:hi=q
  releaseSlide=(lo+hi)/2
  lo=0.;hi=1.
  for _ in range(24):
   q=(lo+hi)/2
   if q*q*(3-2*q)<releaseSlide:lo=q
   else:hi=q
  releaseU=.68+.18*(lo+hi)/2;fl=envelope(releaseU,1,u)
  floorObjects=[o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
  floor=min((mesh_point(o,V((mark,-.35,.10))) for o in floorObjects),key=lambda q:(q-V((mark,-.35,.1))).length)
  compress=.05*envelope(.30,.92,sl);support=(qb[1][2]-.05-compress)*(1-fl)+(floor.z+.025)*fl
  # Only tilt after actual clearance, never rotate through the bed.
  clearance=bedEdge-eb[1][0];tilt=-.14*sin(pi*fl)*envelope(0,.40,clearance)
  DR.rotation_euler=(Quaternion((0,1,0),tilt)@DR.rotation_euler.to_quaternion()).to_euler('XYZ')
  bpy.context.view_layer.update();hip=bone(DR,'Hips',(0,0,0));DR.location.x+=mark-hip.x;DR.location.y+=-.35-hip.y
  bpy.context.view_layer.update();_,b,_,_=world_geometry(native_mesh[DR]);DR.location.z+=support-b[0][2]
  # Child visibly steps back from the path, with native hips/legs doing the sidestep, not a teleport.
  back=envelope(.03,.68,sl);step=15*sin(tau*sl*1.4)*sin(pi*sl)
  place(SR,.70,cape(regular(r=(-70+10*back,12,0),re=-42,turn=15,step=step),T,.18),(-3.25-4.50*sl,-1.18-2.32*back,2.4),rot=(0,0,.25*back),support=0);face_at(SR,14)
  _,hb,_,_=world_geometry(native_mesh[SR]);childFloor=min((mesh_point(o,V((-3.25-4.50*sl,-1.18-2.32*back,.1))) for o in floorObjects),key=lambda q:(q-V((-3.25-4.50*sl,-1.18-2.32*back,.1))).length);SR.location.z+=childFloor.z+.025-hb[0][2]
  place(PR,(.8,.88,1.48),regular(lk=-5,rk=-5),(.3,3.55,3),support=0)
  bpy.context.view_layer.update()
  elder,eb,ev,en=world_geometry(native_mesh[DR]);hero,hb,hv,hn=world_geometry(native_mesh[SR])
  hits=elder.overlap(hero);hard=elder.overlap(mattress);soft=elder.overlap(quilt)
  actualSupport=[]
  for v in ev:
   if v.z>eb[0][2]+.28 or not(qb[0][0]-.001<=v.x<=qb[1][0]+.001 and qb[0][1]-.001<=v.y<=qb[1][1]+.001):continue
   loc,normal,index,dist=quilt.ray_cast(v+V((0,0,1.3)),V((0,0,-1)),1.8)
   if loc is not None and -.24<=v.z-loc.z<=.12:actualSupport.append(float(v.z-loc.z))
  CONTACT.extend([('off-bed slide phase',round(sl,6)),('deliberate fall phase',round(fl,6)),('native exact release U',round(releaseU,6)),('native exact load-bearing release slide',round(releaseSlide,6)),('actual trailing mattress clearance',round(bedEdge-eb[1][0],6)),('actual elder minimum z',round(eb[0][2],6)),('actual floor z',round(floor.z,6)),('actual quilt support vertices',len(actualSupport)),('hard mattress triangle intersections',len(hard)),('elder child triangle intersections',len(hits)),('soft quilt contact triangle intersections',len(soft)),('actual child retreat',round(back,6)),('actual child floor gap',round(hb[0][2]-childFloor.z,6))])
  if actualSupport:CONTACT.append(('actual supported native elder vertex gap',round(min(actualSupport,key=lambda q:abs(q+.05)),6)))
  if fl>.99:CONTACT.append(('actual elder minimum floor gap',round(eb[0][2]-floor.z,6)))
 if action in ('tall','knees'):
  place(PR,(.80,.88,1.48),biped(lean=(8+42*sin(u*pi)) if action=='knees' else br,lk=-5,rk=-5,spread=5,l=(-4,10,0),r=(-4,11,0),step=0),(0,1.8,3),support=0);face_at(PR,17)
 if action=='dog':enable(dog)
 if action=='heels':
  place(SR,.76,cape(regular(pitch=6,lk=0,rk=0),T,.10),(0,-1.9,1.0),(-pi/2,0,0),support=.06);face_at(SR,16)
  place(GR,.76,biped(lean=32,r=(-73,9,0),re=-30,turn=-14,lk=48,rk=48),(2.4,-3.0,1.65),rot=(0,0,-.65),support=0);face_at(GR,14);point_hand(GR,'R',bone(SR,'R_Ankle',(0,0,0))+V((.25,0,.35)),10)
 if action=='pillow':
  lower=envelope(0,.80,u);release=envelope(.80,1,u)
  place(GR,.70,biped(lean=53+br+22*lower-12*release,r=(-90+76*release,8,0),re=-14+8*release,lk=90,rk=90),(4.12-.42*lower,-1.55,1.65),rot=(0,0,-.75),support=0);face_at(GR,0)
  pillow.hide_render=False;pillow.location=(2.85-.10*lower,-1.60,.4)
  bpy.context.view_layer.update()
  floors=[o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
  floor= min((mesh_point(o,V((pillow.location.x,pillow.location.y,.10))) for o in floors), key=lambda q:(q-V((pillow.location.x,pillow.location.y,.10))).length)
  dg=bpy.context.evaluated_depsgraph_get();ev=pillow.evaluated_get(dg);mn=min((ev.matrix_world@V(q)).z for q in ev.bound_box)
  pillow.location.z+=floor.z+.025+.45*(1-lower)-mn;bpy.context.view_layer.update()
  goal=mesh_point(pillow,pillow.location+V((1.3,0,.34)))
  rest=bone(GR,'R_Wrist',(0,0,0));rootOffset=V()
  if release<1:
   for _ in range(2):
    precise(GR,'R',goal,0,.14);_,gp,_=hand_surface_detail(GR,'R',goal)
    delta=(goal-gp);delta.z=0;delta*=.90*(1-release)
    if delta.length>.18:delta=delta.normalized()*.18
    GR.location+=delta;rootOffset+=delta;bpy.context.view_layer.update()
   precise(GR,'R',goal,0,.14)
   if release>0:point_hand(GR,'R',bone(GR,'R_Wrist',(0,0,0)).lerp(rest+rootOffset,release),14)
  print('PILLOW_ROOT_CORRECTION',list(rootOffset),flush=True)

  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ev=pillow.evaluated_get(dg);mn=min((ev.matrix_world@V(q)).z for q in ev.bound_box)
  _,gp,n=hand_surface_detail(GR,'R',goal);surf=mesh_point(pillow,gp);gap=hand_surface(GR,'R',surf)
  CONTACT.extend([('actual mother pillow glove surface gap',round(gap,3)),('actual pillow floor gap',round(mn-floor.z,3)),('placement phase',round(lower,3)),('release phase',round(release,3))])

 if action=='bank':
  place(DR,.80,seated(br),(0,.76,1.95),support=None);face_at(DR,23)
  place(GR,.80,regular(turn=-10),(3.8,.3,2.4),support=0);face_at(GR,0)
 if action=='eat':
  place(DR,.80,seated(br),(-1.85,1.95,1.99));face_at(DR,23)
  wakepose=seated(0);wakepose['Head']=(-10,0,12);wakepose['Chest']=(0,0,0);place(SR,.70,cape(wakepose,T,.1),(1.85,1.95,2.14));face_at(SR,14)
 if action=='catch':
  place(DR,.85,biped(lean=13+24*k,pitch=20+10*k,rk=16,lk=14),(0,0,2.20),rot=(0,.10+.18*k,0),support=0);face_at(DR,23)
  place(PR,.98,regular(r=(-88,12,0),re=-24,turn=20),(-2.05,-.3,2.4),rot=(0,0,.55),support=0);face_at(PR,14)
  CONTACT.append(('father support elder',round(point_hand(PR,'L',bone(DR,'R_Shoulder',(0,0,0))),3)))
 if action=='handoff':
  enter=envelope(0,.30,u);release=envelope(.70,1,u)
  place(SR,.72,cape(regular(l=(-14-56*enter,9,0),r=(-14-65*enter,9,0),le=-8-24*enter,re=-8-27*enter),T,.12),(-1.70,-.40,2.0),rot=(0,0,pi/2),support=0);face_at(SR,0)
  place(PR,.95,regular(l=(-73+65*release,5,0),r=(-84+76*release,6,0),le=-24+20*release,re=-26+22*release),(1.72,-.25,2.4),rot=(0,0,-pi/2),support=0);face_at(PR,0)
  place(GR,.90,regular(turn=-8),(3.55,2,2.5),support=0);face_at(GR,0)
  pillow.hide_render=False;pillow.location=(.0,-.32,1.95);pillow.rotation_euler=(0,0,0)
  ta=pillow.location+V((-.62-.42*(1-enter),-.12,.20-.16*(1-enter)));tb=pillow.location+V((.62+.42*release,-.12,.20-.16*release))
  hfree=bone(SR,'R_Wrist',(0,0,0));ffree=bone(PR,'L_Wrist',(0,0,0))
  if enter>.97:precise(SR,'R',ta,.20,.15)
  elif enter>0:point_hand(SR,'R',hfree.lerp(ta+V((0,0,.15)),enter),10)
  if release<.03:precise(PR,'L',tb,.20,.15)
  elif release<1:point_hand(PR,'L',(tb+V((0,0,.15))).lerp(ffree,release),10)
  _,pa,_=hand_surface_detail(SR,'R',pillow.location);_,pb,_=hand_surface_detail(PR,'L',pillow.location)
  # Original both-grip spacing solver, apportioned smoothly to actual shared-contact phase.
  both=enter*(1-release)
  for _ in range(2):
   vec=pb-pa;flat=V((vec.x,vec.y,0))
   if flat.length<.1:break
   delta=max(-.40,min(.40,(1.65-vec.length)/2))*both;SR.location-=flat.normalized()*delta;PR.location+=flat.normalized()*delta
   bpy.context.view_layer.update();_,pa,_=hand_surface_detail(SR,'R',pillow.location);_,pb,_=hand_surface_detail(PR,'L',pillow.location)
  diff=pb-pa;span=diff.length
  if .95<span<2.10:
   pillow.location=(pa+pb)/2;pillow.rotation_euler=diff.to_track_quat('X','Z').to_euler();pillow.scale.x=max(.85,min(1.15,span/1.7))
  direction=diff.normalized() if diff.length>.1 else V((1,0,0));pillow.location=pillow.location.lerp(pb-direction*(.85*pillow.scale.x),1-enter).lerp(pa+direction*(.85*pillow.scale.x),release)
  if release>0:
   # Child turns the native pillow toward own chest after transfer, so father visibly releases.
   held_dir=direction.lerp(V((.12,-.99,0)).normalized(),release).normalized()
   pillow.rotation_euler=held_dir.to_track_quat('X','Z').to_euler()
   pillow.location=pillow.location.lerp(pa+held_dir*(.85*pillow.scale.x),release)
   bpy.context.view_layer.update()
   contact=mesh_point(pillow,pa);shift=pa-contact
   if shift.length<.45:pillow.location+=shift*release
  bpy.context.view_layer.update()
  # Use actual evaluated pillow surface, measuring departing free glove rather than a phase flag.
  ta=mesh_point(pillow,pa);tb=mesh_point(pillow,pb)
  CONTACT.append(('hero glove actual pillow surface gap',round(hand_surface(SR,'R',ta),3)))
  CONTACT.append(('father glove actual pillow surface gap',round(hand_surface(PR,'L',tb),3)))
  CONTACT.append(('hero approach',round(enter,3)));CONTACT.append(('father release',round(release,3)))
 if action in ('sofa','shake','clock'):
  if action=='sofa':
   sleepMix=envelope(.22,.44,u);pose_watch=seated(br);pose_watch['Head']=(7+(18+br)*sleepMix,0,-42+30*sleepMix);place(DR,.80,pose_watch,(0,.70,1.99),rot=(0,0,-.78));face_at(DR,0 if u<.32 else 23)
  else:place(DR,.80,seated(br),(0,.70,1.99));face_at(DR,23)
  place(SR,.70,cape(regular(r=(-90-15*sin(tau*T),10,0),re=-35,turn=15),T,.12),(1.85,-.75,2.3),rot=(0,0,-.55),support=0);face_at(SR,14)
  if action=='shake':
   # Facing left makes the right glove the near-camera limb, not the previous obscured far glove.
   place(SR,.70,cape(regular(r=(-90-12*sin(tau*T),10,0),re=-30,turn=12),T,.12),(1.88,-.45,2.3),rot=(0,0,-pi/2),support=0);face_at(SR,14)
   ls=bone(DR,'L_Shoulder',(0,0,0));rs=bone(DR,'R_Shoulder',(0,0,0));base=bone(SR,'Hips',(0,0,0))
   shoulder,which=min(((ls,'LeftUpperArm'),(rs,'RightUpperArm')),key=lambda q:(q[0]-base).length)
   upper=[o for o in native_mesh[DR] if o.type=='MESH' and ('UpperArm' in o.name or which in o.name)]
   if not upper:raise RuntimeError('Native elder upper arm surface unresolved')
   # Use actual outer arm geometry toward camera, not an interior skeleton joint marker.
   d=bpy.context.evaluated_depsgraph_get()
   def center(o):
    ev=o.evaluated_get(d);return sum((ev.matrix_world@V(q) for q in ev.bound_box),V())/8
   ob=min(upper,key=lambda o:(center(o)-shoulder).length)
   tgt=mesh_point(ob,shoulder+V((.12,-.50,.08)))
   side='R'
   precise(SR,side,tgt,.32,.05);CONTACT.append(('hero glove to actual elder shoulder mesh',round(hand_surface(SR,side,tgt),3)))

 if action=='stairs':
  place(SR,.74,cape(regular(pitch=-20,turn=8),T,.2),(-1.95,-1.15,2.2),rot=(0,0,.3),support=0);face_at(SR,14)
 if action=='drag':
  drag_rug.hide_render=False;drag_rug.location=(.0,-.25-2*k,.08)
  place(DR,.85,biped(lk=4,rk=10,pitch=10),(0,-.25-2*k,.85),(-pi/2,0,-pi/2),support=.15);face_at(DR,23)
  place(SR,.68,cape(biped(lean=65+4*sin(tau*T),l=(-88,13,0),r=(-88,13,0),le=-24,re=-24,lk=101,rk=101),T,.12),(-3.45,-.42-2*k,1.45),rot=(0,0,pi/2),support=.02);face_at(SR,17)
  goals={'L':V((-2.49,-.25-2*k+.48,.35)),'R':V((-2.49,-.25-2*k-.48,.35))}
  for side,goal in goals.items():precise(SR,side,goal,0,.20)
  points=[hand_surface_detail(SR,side,goal)[1] for side,goal in goals.items()]
  lifted=folded_rug(-.25-2*k,points)
  if lifted:drag_rug.hide_render=True
  for (side,goal),pt in zip(goals.items(),points):
   surface=mesh_point(fold_rug if lifted else drag_rug,pt)
   CONTACT.append(('rug '+side+' actual cloth surface',round(hand_surface(SR,side,surface),3)))
  print('RUG_EDGE',lifted,[list(p) for p in points],flush=True)
 if action=='curtain':
  # Same actual L glove as all 45 native original draft frames; no phase-by-phase rig choice.
  drop=envelope(.10,.82,u);release=envelope(.74,.98,u);lift=.63*(1-drop)
  place(SR,.72,cape(regular(l=(-25*(1-release),9,0),r=(-55-33*(1-k),9,0),re=-35,le=-18*(1-release)),T,.12),(3.75,.72,2.0),rot=(0,0,-pi/2),support=0);face_at(SR,14)
  # Choose actual bottom-row vertex nearest the existing composition anchor. This is deterministic from the native mesh.
  anchorIndex=min(range(76),key=lambda i:abs(orig_cloth.data.vertices[i].co.x-3.0))
  base=orig_cloth.data.vertices[anchorIndex].co.copy()
  anchor=base+V((0,-.10*lift,lift))
  side='L'
  _,free,_=hand_surface_detail(SR,side,anchor)
  target=anchor.lerp(free,release)
  if release<1:precise(SR,side,target,0,.08)
  _,pt,meshName=hand_surface_detail(SR,side,target)
  seam=animated_cloth(base,anchor,pt,lift,release)
  actual=lifts[orig_cloth].matrix_world@lifts[orig_cloth].data.vertices[anchorIndex].co
  gap=hand_surface(SR,side,actual)
  CONTACT.extend([('curtain actual cloth anchor to native glove gap',round(gap,6)),('curtain hem raise from original',round(actual.z-base.z,6)),('curtain intended lift',round(lift,6)),('curtain drop progress',round(drop,6)),('curtain release progress',round(release,6)),('curtain fixed native upper seam drift',round(seam,8)),('curtain active pinch correction',round((pt-anchor).length*(1-release),6)),('curtain hero actual lowest mesh height',round(actor_bounds(SR)[0],6))])
  print('HEM_MOTION',meshName,'anchor',list(actual),'glove',list(pt),'release',release,'seam',seam,flush=True)
  drag_rug.hide_render=False;drag_rug.location=(0,-2.0,.08)
 if action in ('wake','punchline'):
  endfill.hide_render=False
  # camera looks into low opposite side of the table, no high mesh blocks the face.
  pay=envelope(0,.45,u) if action=='punchline' else 0;endpose=seated(0);endpose['Head']=(-6,0,-6+21*pay);endpose['Chest']=(5,0,0);place(DR,.51,endpose,(.86,-1.40,.92),rot=(0,0,.10+.30*pay),support=.10);face_at(DR,16 if action=='punchline' else 23 if u<.18 else 0)
  heroend=seated(0);heroend['Head']=(-5,0,-5);heroend['Chest']=(0,0,0);place(SR,.48,cape(heroend,T,.10),(-.90,-1.35,.93),rot=(0,0,-.08),support=.10);face_at(SR,14)
 # Motion/camera direction sampled from measured clock. Native 24mm-height vertical lens.
 cp=V(shot['camera']);tg=V(shot['target']);lens=shot['lens']
 if action=='bed-danger':cp=V((-5.1-3.0*envelope(.68,.86,u),-11.8,6.35-1.25*envelope(.86,1,u)));tg=V((-.65-4.9*envelope(.68,.86,u),-.10,4.60-1.8*envelope(.86,1,u)));lens=21-3.5*envelope(.68,.86,u)
 if action in ('sofa','shake','clock'):cp=V((-3.5,-11.2,4.10));tg=V((.6,.8,2.65));lens=25
 if action=='dog':cp=V((-4.1,-8.3,6.7));tg=V((0,0,3.5));lens=29
 if action=='heels':cp=V((-.4,-8.8,1.42));tg=V((.65,-3.25,1.1));lens=22
 if action=='pillow':cp=V((5.8,-6.0,2.2));tg=V((2.85,-1.55,1.0));lens=24
 if action=='bank':cp=V((-2.9,-11.3,3.4));tg=V((-1.55,.8,2.45));lens=23
 if action=='eat':cp=V((0,-10.4,5.2));tg=V((0,1.2,3.0));lens=23
 if action=='catch':cp=V((-.8,-11.2,4.4));tg=V((-.9,0,2.58));lens=24
 if action=='handoff':cp=V((-.8,-12,4.25));tg=V((.45,-.2,2.40));lens=23
 if action=='sofa':cp=V((-4.8,-11.5,4.4));tg=V((-1.2,.65,2.65));lens=20
 if action=='shake':cp=V((-.9,-9.0,4.05));tg=V((.75,.18,2.65));lens=23
 if action=='clock':
  cp=V((.45,-7.5,5.6)) if u<.45 else V((-3.9,-8.4,2.35));tg=V((3,4.3,5.65)) if u<.45 else V((0,-2.0,.55));lens=25
 if action=='drag':cp=V((-3.8,-11.8,4.5));tg=V((-1.1,-1.7,1.15));lens=24
 if action=='curtain':cp=V((.28,1.82,2.37));tg=V((3.05,.28,1.78));lens=16.5
 if action=='knees':cp=V((4.2,-7.2,1.4));tg=V((0,1.55,2.05));lens=28
 if action in ('wake','punchline'):cp=V((.0,-6.2,1.52));tg=V((-.05,-1.3,1.38));lens=17.5

 cp+=(tg-cp).normalized()*(.25*k)+V((.045*wob(T,3,.6),.032*wob(T,4,.5),.045*wob(T,6,.8)))
 CAM.location=cp;CAM.rotation_quaternion=(tg-cp).to_track_quat('-Z','Y')@Euler((0,0,math.radians(-1.5 if action in ('tall','knees','drag') else .6))).to_quaternion()
 CAM.data.lens=lens;CAM.data.dof.focus_distance=(tg-cp).length;CAM.data.dof.aperture_fstop=1.6
 shot['contacts']=CONTACT;bpy.context.view_layer.update();return shot
# restore original close lighting for each under shot even when previous still was wide
old_stage=stage
def stage(f):
 p=next(s for s in CLOCK if s['start24']<=f<=s['end24'])
 if p['stage']=='under':
  for o in under_lights:
   if o.name.startswith('Warm domestic'):fx.aim(o,(-2.6,-1.8,2.7),(.2,.3,.45));o.data.energy=250
   elif o.name.startswith('Blue hall'):fx.aim(o,(1.4,4.25,4.8),(-.25,2.1,.4));o.data.energy=780
   elif o.name.startswith('Soft bounce'):fx.aim(o,(-3,-3,1.65),(0,.2,1));o.data.energy=110
 return old_stage(f)
def lens_check(f,shot):
 from bpy_extras.object_utils import world_to_camera_view
 from mathutils.bvhtree import BVHTree
 # Nine points sampled across near viewport. Actual triangle BVH test for nearest blocker.
 d=bpy.context.evaluated_depsgraph_get();inv=CAM.matrix_world
 res=[]; origin=CAM.matrix_world.translation
 frame=CAM.data.view_frame(scene=S)
 mnx,mxx=min(v.x for v in frame),max(v.x for v in frame);mny,mxy=min(v.y for v in frame),max(v.y for v in frame);z=frame[0].z
 for a in [.18,.5,.82]:
  for b in [.20,.5,.80]:
   p=inv@V((mnx+(mxx-mnx)*a,mny+(mxy-mny)*b,z))
   hit,loc,normal,index,obj,matrix=S.ray_cast(d,origin,(p-origin).normalized(),distance=.82)
   if hit and not obj.hide_render:res.append({'ray':[a,b],'object':obj.name,'depth':round((loc-origin).length,4)})
 return {'frame':f,'shot':shot['id'],'clip_start':CAM.data.clip_start,'near_hits':res,'contacts':shot.get('contacts',[])}
from mathutils.bvhtree import BVHTree
def world_geometry(objects):
    deps=bpy.context.evaluated_depsgraph_get()
    verts=[];faces=[];names=[]
    for o in objects:
        if o.type!='MESH' or o.hide_render:continue
        ev=o.evaluated_get(deps);mesh=ev.to_mesh()
        if not mesh:continue
        offset=len(verts);verts.extend(ev.matrix_world@v.co for v in mesh.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in mesh.polygons)
        names.extend([o.name]*len(mesh.polygons));ev.to_mesh_clear()
    if not verts or not faces:raise RuntimeError('Native geometry missing')
    bounds=([min(v[i] for v in verts) for i in range(3)],[max(v[i] for v in verts) for i in range(3)])
    return BVHTree.FromPolygons(verts,faces,all_triangles=False,epsilon=0.0),bounds,verts,names
# Native extension of the existing same-material timber boards: s01 only.
# Full original pose/animation, fixed lights, lens, environment and post remain unchanged.
# The actual F110–138 originals show the exterior HDRI through the finite left floor.
floor_extension=collection(lambda:[B('S01 left timber continuation',(i*.8,0,-.085),(.79,19,.17),wood,.012) for i in range(-21,-10)])
for o in floor_extension:o.hide_render=True
def actual_floor_extent_audit(f,shot):
    if shot['id']!='s01':raise RuntimeError('Floor extension is scoped strictly to s01')
    original=[o for o in room if o.name.startswith('Floor timber') and not o.hide_render]
    originalBVH,origBounds,_,_=world_geometry(original)
    combinedBVH,combinedBounds,_,_=world_geometry(original+list(floor_extension))
    hero,hb,_,_=world_geometry(native_mesh[SR]);elder,eb,_,_=world_geometry(native_mesh[DR])
    # Native camera rays to exact rendered geometry, including formerly exposed left foreground.
    inv=CAM.matrix_world;origin=inv.translation;fr=CAM.data.view_frame(scene=S)
    mnx,mxx=min(v.x for v in fr),max(v.x for v in fr);mny,mxy=min(v.y for v in fr),max(v.y for v in fr);z=fr[0].z
    oldCount=newCount=0
    for x in [.005,.025,.05,.075,.10,.15]:
      for y in [.015,.06,.11,.16,.21,.26]:
       p=inv@V((mnx+(mxx-mnx)*x,mny+(mxy-mny)*y,z));v=(p-origin).normalized()
       oldCount+=originalBVH.ray_cast(origin,v,100)[0] is not None
       newCount+=combinedBVH.ray_cast(origin,v,100)[0] is not None
    shot['contacts'].extend([('old real floor rays out of 36',oldCount),('extended real floor rays out of 36',newCount),
      ('extended real floor minimum x',round(combinedBounds[0][0],6)),('actual hero floor triangle intersections',len(hero.overlap(combinedBVH))),
      ('actual elder floor triangle intersections',len(elder.overlap(combinedBVH))),('actual hero mesh floor height gap',round(hb[0][2]-combinedBounds[1][2],6)),
      ('actual elder mesh floor height gap',round(eb[0][2]-combinedBounds[1][2],6))])
out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]
# Native author profiles; deterministic global clock, inclusive range or representative list.
for f in FR:
 start=time.monotonic();shot=stage(f)
 assert 109<=f<=138 and shot['id']=='s01','Only confirmed affected floor range'
 for o in floor_extension:o.hide_render=False
 bpy.context.view_layer.update();actual_floor_extent_audit(f,shot)
 S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
 rec=lens_check(f,shot);rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-start,2),'path':Path(S.render.filepath).name})
 receipts.append(rec);print('FRAME',f,'seconds',rec['seconds'],flush=True)
 (out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
