"""Native SoovWrld adaptation: one and only one matched story still. In project copy with original kit modules."""
import os,sys,math,hashlib
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
assert hashlib.sha256(Path('set.blend').read_bytes()).hexdigest()=='ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2'
import bpy
from mathutils import Vector
import film as F
assert (F.SCALE,F.SPP,F.FR)==(25,8,[185])
# Native face-shot timing chooses the kit's quay geometry, FFT water, warm face-light / cold fill.
# A single pose uses original cape solver, ground mark, Rô played by original Soovierr_Rig.
def pose(n,t,T):
 a=F.biped(yaw=18,lean=5,twist=8,pitch=6,turn=-13,tilt=2,l=(-17,13,0),r=(-13,16,-6),le=-16,re=-24,lk=9,rk=18,step=11,spread=7)
 return F.cape(a,T,.42),F.QUAY+Vector((-.55,.75,.14)),2,0
F.act_s=pose
def view(n,t,T,d):
 return (3.60,-12.35,3.05),(-.13,-1.75,2.61),43.,-2.0,2.7,(-.18,-2.5,2.75),.045,0
F.cam_at=view
# Reuse native port at the original quay; add a short run of weathered timber fence, in the visual
# vocabulary of the existing set. Actual background remains Port and quays, lighthouse, wharves and skyline.
def material(name,color,rough=.58):
 m=bpy.data.materials.new(name);m.use_nodes=True
 s=m.node_tree.nodes.get('Principled BSDF');s.inputs['Base Color'].default_value=F.lin(color);s.inputs['Roughness'].default_value=rough
 return m
def woodmesh(name,loc,dim,mat,angle=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.y=angle
 o.data.materials.append(mat);d=o.modifiers.new("Worn edges","BEVEL");d.width=.044;d.segments=2
 o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');return o
wood=[material('Fence timber '+str(i),c) for i,c in enumerate(['9c6c52','875e49','795644','98694a'])]
for j in range(20):
 x=-11+.62*j;z=2.35+.04*math.sin(j*2.2)
 o=woodmesh("Neighbor's fence %02d"%j,(x,1.70,z/2+.13),(.55,.19,z),wood[j%4],.013*math.sin(j))
for z in (.73,1.81):woodmesh('Fence rail',(-5.16,1.91,z),(12.35,.20,.17),wood[3])
for x in (-9.45,-5.75,-2.03,1.32):woodmesh('Fence post',(x,1.76,1.42),(.3,.30,2.63),wood[1])
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=28,radius=.72,location=(.96,-2.88,.83));ball=bpy.context.object;ball.name="Rô · last football";ball.rotation_euler=(.09,.13,.36)
bm=material('Stitched football','eee5cb',.55);ball.data.materials.append(bm);tex=bm.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(Path('ball-panels.png').resolve()));bm.node_tree.links.new(tex.outputs['Color'],bm.node_tree.nodes['Principled BSDF'].inputs['Base Color']);bpy.ops.object.shade_smooth()
F.setup();F.S.render.compositor_device='CPU';F.S.render.compositor_denoise_device='CPU';F.S.cycles.adaptive_min_samples=8;F.S.render.threads_mode='FIXED';F.S.render.threads=2;F.bake()
f=185;F.S.frame_set(f);F.update(f)
for ch in F.DR.children_recursive:ch.hide_render=True
# Quay hero Gaze, keep the full original head/torso/costume and face.
F.S.view_settings.exposure=.44
F.light(F.FILL,(-3.5,-7,4.5),280,'8fb4ff',(-.33,-1.8,3.))
F.light(F.WARM,(2.1,-5.7,5.2),300,'ffba83',(-.15,-2.1,2.6))
bpy.context.view_layer.update()
print('EVIDENCE: exact set.blend; actor: '+F.SR.name+'; harbor: '+','.join(o.name for o in F.TOWN)+'; ball:'+ball.name+'; 185 = native lab frame, not final timeline',flush=True)
F.S.render.filepath=str(Path(F.OUT,'EP02-SoovWrld-s06.jpg').resolve());Path(F.OUT).mkdir(parents=True,exist_ok=True);bpy.ops.render.render(write_still=True)
