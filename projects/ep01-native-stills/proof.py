"""EP01-C2 one still only. Use upstream original rig, set, bake, mist, AgX, materials and lights."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
import film as F
from mathutils import Vector as V
from math import pi,sin,tau
from bpy_extras.object_utils import world_to_camera_view
from math import radians
S=F.S;DR=F.DR;CAM=F.CAM
F.setup();S.render.compositor_device='CPU';S.render.compositor_denoise_device='CPU';S.cycles.adaptive_min_samples=min(12,F.SPP)
F.CUT=[('bulletin',1),('end',361)]
F.shot=lambda f: ('bulletin',1,361)
F.act_s=lambda n,t,T:(F.biped(),V((0,62,0)),0,0)
def acting(n,t,T):
 brace=F.e(t,.8,2.15);pulse=.5*sin(tau*.42*t)
 return F.biped(yaw=6,lean=2+3*brace+pulse,turn=-13,pitch=5,tilt=-3,
  l=(-20,10,1),r=(-36,12,1),le=-27,re=-46,lk=10,rk=6,step=2),V((.35,-2.1,0)),14
F.act_d=acting
def cam(n,t,T,d):
 a=F.e(t,0,12);return V((-.6+.25*a,-12.9+.6*a,3.65)),V((-.35,-2.25,3.48)),36+2*a,1.8,1.6,V((0,-2.7,3.57)),.05,0
F.cam_at=cam;F.bake();f=57;S.frame_set(f);bpy.context.view_layer.update()
for o in(F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.DROP,F.SPARK,F.COLD,F.MIST,F.SMOKE,F.CORE,F.EYE,*F.RING,*[v[0] for v in F.FL.values()]):o.hide_render=True
for o in F.CROWD:o.hide_render=True
for o in F.FERRY:
 o.hide_render=True
 for ch in o.children_recursive:ch.hide_render=True
for o in F.SR.children_recursive:o.hide_render=True
for o in F.DR.children_recursive:o.hide_render=False
for o in F.TOWN:o.hide_render=False
F.BED.hide_render=True;F.FARP.hide_render=False
for l in (F.RIM,F.FILL,F.WARM,F.P1,F.P2,F.P3,F.BEACON,F.KEY):l.data.energy=0
for k in F.GL:
 for o in F.GL[k]:o.hide_render=True
F.face('Dad',14);F.SKY['sky'].default_value=.5;F.SKY['flash'].default_value=0;F.SKY['moon'].inputs[0].default_value,F.SKY['moon'].inputs[1].default_value,F.SKY['moon'].inputs[2].default_value=V((.3,-1,.62)).normalized()
S.view_settings.exposure=.18;F.CMP['fog'].default_value=(.030,.050,.085,1);F.CMP['amt'].default_value=.30
S.world.mist_settings.start=16;S.world.mist_settings.depth=120;S.world.mist_settings.falloff='LINEAR'
F.KEY.data.color=(.55,.75,1);F.fx.aim(F.KEY,(20,-60,45),(0,0,0));F.KEY.data.energy=.95
F.light(F.WARM,(-3.45,-5,5.05),940,'ffb26d',(.35,-2.1,3.4));F.light(F.RIM,(3.3,.5,6.5),1650,'89bdff',(.35,-2.1,3.4));F.light(F.FILL,(1.8,-7.6,3.9),365,'9dc0ff',(.35,-2.1,3.2))
F.CMP['glare'].inputs['Strength'].default_value=.32;F.CMP['lens'].inputs['Distortion'].default_value=-.012;F.CMP['lens'].inputs['Dispersion'].default_value=.006
def mat(n,c,m=.0):
 a=bpy.data.materials.new(n);a.diffuse_color=F.lin(c);a.use_nodes=True;bs=a.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=F.lin(c);bs.inputs['Roughness'].default_value=.44;bs.inputs['Metallic'].default_value=m;return a
def cube(n,p,d,ma,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 if bevel:mod=o.modifiers.new('Soft toy edges','BEVEL');mod.width=bevel;mod.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
wood=mat('Bakery counter walnut','63382a');trim=mat('Warm counter trim','c39967',.18);cream=mat('Ivory enamel','cfc49f');gold=mat('Bread loaf','c28352');light=mat('Lantern paper','ffcc76');b=light.node_tree.nodes.get('Principled BSDF');b.inputs['Emission Color'].default_value=F.lin('ffbf54');b.inputs['Emission Strength'].default_value=2.0
top=1.9
cube('Counter on native quay',(-.30,-3.7,top/2),(5.9,1.17,top),wood,.075);cube('Counter edge',(-.30,-3.7,top),(6.05,1.29,.16),cream,.06)
for x in [-1.7,-.3,1.1]:cube('Counter rail',(x,-4.29,.98),(.12,.11,1.66),trim,.015)
for y in (0,1):
 for j in range(3):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,location=(.35+j*.54,-4.0+y*.32,2.10));o=bpy.context.object;o.name='Bakery rolls';o.scale=(.32,.20,.145);o.data.materials.append(gold)
# Newspaper is a physical, front-facing surface sitting in a wooden holder (not floating).
pos=V((-1.26,-4.16,3.28));w=1.67;h=2.0875
cube('Newspaper rail',(pos.x,pos.y+.075,2.15),(w+.19,.30,.25),trim,.035)
verts=[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)];me=bpy.data.meshes.new('Page mesh');me.from_pydata(verts,[],[(0,1,2,3)]);me.update()
uv=me.uv_layers.new(name='Print');uvs=[(0,0),(1,0),(1,1),(0,1)]
for lp in me.loops:uv.data[lp.index].uv=uvs[lp.vertex_index]
ob=bpy.data.objects.new('Tomorrow newsprint',me);S.collection.objects.link(ob);ob.location=pos;ob.rotation_euler.z=radians(3)
paper=mat('Ink on paper','fff0c5');bs=paper.node_tree.nodes['Principled BSDF'];tex=paper.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.join(os.path.dirname(__file__),'gazette.png'));paper.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82;me.materials.append(paper)
cube('Quay shop lamp',(2.23,-2.95,3.55),(.41,.38,.56),light,.04);cube('Lamp roof',(2.23,-2.95,3.90),(.55,.50,.12),wood,.055)
F.light(F.P1,(2.23,-3.15,3.52),110,'ffc576')
bpy.context.view_layer.update()
for n,p in [('face',F.bone(DR,'Head',(0,-.5,.05))),('newspaper',pos),('paper-top',pos+V((0,0,h/2))),('paper-bottom',pos-V((0,0,h/2)))]:
 z=world_to_camera_view(S,CAM,p);print('QA PROJECT',n,[round(v,3) for v in z],flush=True)
# Raycast on render-visible meshes, camera origin for a diagnostic only.
import json
from bpy_extras.object_utils import world_to_camera_view
deps=bpy.context.evaluated_depsgraph_get()
for name,target in [('face',F.bone(DR,'Head',(0,-.6,.05))),('news',pos),('center', V((-.35,-2.3,3.5)))]:
 origin=CAM.matrix_world.translation.copy(); dr=(target-origin).normalized(); hits=[]
 for _ in range(20):
  ok,loc,norm,index,ob,matrix=S.ray_cast(deps,origin,dr)
  if not ok: break
  hits.append((ob.name,round((loc-CAM.matrix_world.translation).length,3),ob.hide_render))
  if not ob.hide_render:break
  origin=loc+dr*.05
 print('LENS',name,hits,flush=True)
print('LIGHTS',[(l.name,l.data.type,l.data.energy) for l in S.objects if l.type=='LIGHT' and not l.hide_render],flush=True)
print('SCENE',S.name,CAM.name, [m.name for m in S.timeline_markers], S.view_settings.exposure,S.render.film_transparent, flush=True)
os.makedirs(F.OUT,exist_ok=True);S.render.filepath=os.path.abspath(os.path.join(F.OUT,'SoovWrld-EP01-S02.jpg'));bpy.ops.render.render(write_still=True)
