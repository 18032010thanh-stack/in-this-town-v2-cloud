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
 return (3.55,-15.05,3.74),(.70,-1.45,2.90),37.,-1.5,3.1,(-.18,-2.5,2.75),.045,0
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
for j in range(27):
 x=-11+.62*j;z=3.32+.06*math.sin(j*2.2)
 woodmesh("Neighbor's yard %02d"%j,(x,1.70,z/2+.13),(.55,.19,z),wood[j%4],.008*math.sin(j))
for z in (.75,2.54):woodmesh('Fence rear rail',(-3.0,1.91,z),(16.55,.2,.17),wood[3])
for x in (-8.92,-5.20,-1.48,1.0,4.73):woodmesh('Capped post',(x,1.72,1.94),(.34,.31,3.67),wood[1])
# The target reads as a real hinged wood gate, not an undifferentiated backdrop.
gatewood=material('Lighter top rails','bb8563')
metal=material('Forged gate furniture','333a49',.31);brass=material('Padlock brass','d4a253',.31)
for z in (.83,2.77):woodmesh('Hinge strap',(2.88,1.52,z),(3.61,.15,.18),gatewood)
woodmesh('Diagonal brace',(2.87,1.50,1.80),(.16,.16,3.97),gatewood,-1.051)
for z in (.88,2.71):woodmesh('Hinge plate',(4.37,1.35,z),(.63,.15,.16),metal)
woodmesh('Slide latch',(1.27,1.37,1.72),(.82,.19,.16),metal)
woodmesh('Brass padlock',(1.37,1.24,1.48),(.32,.16,.33),brass)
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
