"""Lens-only full-timeline checker for 10min storyboard. No renders, no movie.
Usage: blender -b set.blend -P near_long.py -- START END OUT_JSON
Samples every 4 frames plus exact shot starts/ends, excluding title cards.
"""
import sys,json,os
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];lo,hi,out=int(a[0]),int(a[1]),a[2]
plan=json.load(open('long-plan.json'))
shots=[q for m in plan['modules'] for q in m['shots']]
want=set(range(lo,hi+1,4))
for s in shots:
 for f in (s['start'],s['end']):
  if lo<=f<=hi:want.add(f)
want=sorted(f for f in want if not(687<=f<=720 or 14367<=f<=14400))
assert want
sys.argv=['blender','--','near-unused','25','8','list',','.join(map(str,want))]
src=Path('long_still_engine.py').read_text().split('# Stills gate ONLY.')[0]
exec(compile(src,'long_still_engine.py','exec'))
setup();S.frame_start=1;S.frame_end=14400;bake()
cache={};hits=[];checked=[]
def excluded(o):
 return o.hide_render or o.type not in ('MESH','CURVE') or o in(SEA,WAVE,CL,CR,BW,MIST,SMOKE,CORE,EYE,BED,beam_obj) or o.name.startswith(('Mist','Smoke','Wave','Sea','Core','Ring','Droplets','Sparks','Cold sparks','Flame'))
for f in want:
 S.frame_set(f);update(f);bpy.context.view_layer.update();inv=np.linalg.inv(np.array(CAM.matrix_world));tx=math.tan(CAM.data.angle_x/2)*1.06;ty=math.tan(CAM.data.angle_y/2)*1.06
 for o in S.objects:
  if excluded(o):continue
  mat=inv@np.array(o.matrix_world)
  try:
   corners=np.c_[np.asarray(o.bound_box),np.ones(8)]@mat.T
   zz=-corners[:,2]
   if zz.min()>3 or zz.max()<.015:continue
  except:continue
  if o not in cache:
   try:
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh()
    a=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',a);cache[o]=np.c_[a.reshape(-1,3),np.ones(len(me.vertices))];ev.to_mesh_clear()
   except:continue
  q=(cache[o]@mat.T)[:,:3];z=-q[:,2]
  ok=(z>.015)&(z<3.)&(abs(q[:,0])<z*tx)&(abs(q[:,1])<z*ty)
  if ok.any():
   hit=dict(frame=f,shot=shot(f)[0],object=o.name,min_depth=round(float(z[ok].min()),3),vertices=int(ok.sum()),below_clip=bool(z[ok].min()<CAM.data.clip_start));hits.append(hit)
 checked.append(f)
 if len(checked)%40==0:print('LENS CHECK',len(checked),'/',len(want),flush=True)
Path(out).write_text(json.dumps(dict(range=[lo,hi],frames_checked=checked,clip=CAM.data.clip_start,hits=hits,below_clip_hits=sum(x['below_clip'] for x in hits),note='Review every meaningful foreground hit; below clip is not automatic acceptable.'),indent=2))
print('LENS REPORT',len(checked),'frames',len(hits),'hits',sum(x['below_clip'] for x in hits),'below clip',flush=True)
