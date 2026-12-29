"""EP02 adaptation of original kit/near.py.
Original near thresholds preserved: depth .8..3 studs, abs(x)<z*.6, abs(y)<z*1.
No render call. Checks same actual camera and staged scene at every 4th frame
plus all cut endpoints and still proof frames; source-author pin in receipt.
"""
from collections import defaultdict
from bpy_extras.object_utils import world_to_camera_view
from itertools import product
cache={}
records={}
groundObjects=[o for n in ('Port and quays','Outer timber wharves') if (o:=bpy.data.objects.get(n)) is not None]+[o for o in road.children if o.type=='MESH' and o.name.startswith('Road segment')]
def verts_world(o,dg):
 ev=o.evaluated_get(dg);me=ev.to_mesh()
 try:
  a=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',a)
  return np.c_[a.reshape(-1,3),np.ones(len(me.vertices))]@np.array(ev.matrix_world).T
 finally:ev.to_mesh_clear()
def floor_hit(x,y,z):
 best=None
 for o in groundObjects:
  # Probe the actually rendered native deck/road from just above authored floor mark.
  inv=o.matrix_world.inverted();p=inv@V((x,y,z+1.25));d=inv.to_3x3()@V((0,0,-1))
  try:ok,hit,_,_=o.ray_cast(p,d,distance=3.0*max(.01,d.length))
  except RuntimeError:continue
  if ok:
   w=o.matrix_world@hit
   if abs(w.z-z)<=.85 and (best is None or w.z>best[0]):best=(float(w.z),o.name)
 return best
def agg(d,k,z,f,count=1):
 old=d.get(k)
 if old is None:d[k]={'min':round(float(z),4),'frame':f,'frames':1,'vertices':int(count)}
 else:
  old['frames']+=1;old['vertices']+=int(count)
  if z<old['min']:old['min']=round(float(z),4);old['frame']=f
for f in F.FR:
 q=update(f,near_only=True);key=q['id'];dg=bpy.context.evaluated_depsgraph_get()
 r=records.setdefault(key,{'frames':[],'near':{},'clip':{},'feet':{},'bus':{},'contact_flags':[]})
 r['frames'].append(int(f)); inv=np.linalg.inv(np.array(CAM.matrix_world))
 # Native near.py exact perspective thresholds. Conservative broad-phase only removes
 # meshes whose entire camera-space bound box is outside the original depth interval.
 for o in S.objects:
  if o.type not in ('MESH','CURVE') or o.hide_render or o.name.startswith(('Mist','Smoke','Wave','Sea','Core','Ring')) or o in (F.SEA,F.WAVE,F.CL,F.CR,F.BW,F.MIST,F.SMOKE,F.CORE,F.EYE,F.BED):continue
  ev=o.evaluated_get(dg);matw=np.array(ev.matrix_world);bb=np.c_[np.array(ev.bound_box),np.ones(8)]@(inv@matw).T;depth=-bb[:,2]
  if depth.max()<=0 or depth.min()>=3.:continue
  # Dynamic armatures/meshes always evaluated freshly. Static native meshes cached as in author near.py.
  dyn=any(m.type=='ARMATURE' for m in o.modifiers) or o.parent in active
  if dyn or o not in cache:
   try:
    me=ev.to_mesh();a=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',a);a=np.c_[a.reshape(-1,3),np.ones(len(me.vertices))]
   except Exception:continue
   finally:
    try:ev.to_mesh_clear()
    except:pass
   if not dyn:cache[o]=a
  else:a=cache[o]
  v=(a@(inv@matw).T)[:,:3];z=-v[:,2];fr=(abs(v[:,0])<z*.6)&(abs(v[:,1])<z*1.)
  h=(z>.8)&(z<3.)&fr;c=(z>0)&(z<=.8)&fr
  if h.any():agg(r['near'],o.name,z[h].min(),int(f),int(h.sum()))
  if c.any():agg(r['clip'],o.name,z[c].min(),int(f),int(c.sum()))
 for rig in active:
  # Use evaluated, bone-deformed mesh vertices around actual ankle joints, not pose numbers alone.
  Wvs=[]
  for o in rig.children_recursive:
   if o.type=='MESH' and not o.hide_render:
    try:Wvs.append(verts_world(o,dg)[:,:3])
    except Exception:pass
  if not Wvs:continue
  dat=np.concatenate(Wvs);feet=[]
  for side in ('L','R'):
   a=np.array(F.bone(rig,side+'_Ankle',(0,0,0)),dtype=float)
   sel=((dat[:,0]-a[0])**2+(dat[:,1]-a[1])**2)<(.95*max(.7,float(rig.scale.x)))**2
   sel&=(dat[:,2]<a[2]+.24)&(dat[:,2]>a[2]-1.8)
   if sel.any():
    verts=dat[sel];zmin=float(verts[:,2].min());sole=verts[verts[:,2]<=zmin+.08]
    # Actual sole vertices, both feet; one corner can be over a plank seam.
    if len(sole)>16:sole=sole[np.linspace(0,len(sole)-1,16,dtype=int)]
    feet.append((verts[np.argmin(verts[:,2])],sole))
  if not feet:r['contact_flags'].append({'f':int(f),'rig':rig.name,'kind':'NO_EVALUATED_SOLE'});continue
  foot=min((x[0] for x in feet),key=lambda v:v[2]);mark=groundMarks.get(rig.name,.14)
  candidates=[]
  for minimum,sole in feet:
   for v in sole:
    h=floor_hit(float(v[0]),float(v[1]),mark)
    if h:candidates.append((float(v[2]-h[0]),h,v))
  supported=[x for x in candidates if -.40<=x[0]<=.45]
  if supported:gap,hit,foot=min(supported,key=lambda v:abs(v[0]))
  elif candidates:gap,hit,foot=min(candidates,key=lambda v:abs(v[0]))
  else:gap,hit=float(foot[2]-mark),None
  st=r['feet'].setdefault(rig.name,{'min':gap,'max':gap,'minframe':int(f),'maxframe':int(f),'supportHits':0,'samples':0,'actualSoleRayHits':0})
  st['samples']+=1;st['supportHits']+=bool(hit);st['actualSoleRayHits']+=len(candidates)
  if candidates:
   physical_min=min(v[0] for v in candidates);st['allSoleMin']=min(st.get('allSoleMin',physical_min),physical_min)
   if physical_min<-.40:r['contact_flags'].append({'f':int(f),'rig':rig.name,'kind':'SOLE_PENETRATION','gap':round(physical_min,4)})
  if gap<st['min']:st['min']=round(gap,4);st['minframe']=int(f)
  if gap>st['max']:st['max']=round(gap,4);st['maxframe']=int(f)
  if not hit or gap<-.40 or gap>.45:r['contact_flags'].append({'f':int(f),'rig':rig.name,'kind':'SOLE_GAP' if hit else 'SUPPORT_RAY_MISS','gap':round(gap,4),'support':hit,'soleXY':[round(float(foot[0]),4),round(float(foot[1]),4)]})
 if not bus.hide_render:
  for o in bus.children:
   if o.type!='MESH' or not o.name.startswith('Black tire'):continue
   w=verts_world(o,dg);v=w[np.argmin(w[:,2]),:3];mark=roadZ(v[0]-8.0);hit=floor_hit(float(v[0]),float(v[1]),mark);gap=float(v[2]-(hit[0] if hit else mark))
   st=r['bus'].setdefault(o.name,{'min':gap,'max':gap,'supportHits':0,'samples':0,'worst':int(f)})
   st['samples']+=1;st['supportHits']+=bool(hit);st['min']=min(st['min'],round(gap,4))
   if gap>st['max']:st['max']=round(gap,4);st['worst']=int(f)
   # Fictional 07c bump is authored and must be identified, not mistaken for grounded frame.
   if not hit or gap<-.45 or gap>(.64 if key=='07c' else .42):r['contact_flags'].append({'f':int(f),'rig':o.name,'kind':'WHEEL_GAP' if hit else 'ROAD_RAY_MISS','gap':round(gap,4),'support':hit})
 if f%80==1:print('NEAR_SAMPLE',f,key,flush=True)
receipt={'source':'native kit/near.py thresholds, actual EP02 source and evaluated mesh support','author':'6421b59570ba16600e6f3c11634ad59cf73e80cb','set_sha':'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2','no_render':True,'sample_count':len(F.FR),'shots':records}
Path(F.OUT).mkdir(parents=True,exist_ok=True)
(Path(F.OUT)/'near.json').write_text(json.dumps(receipt,indent=2))
print('NEAR_RECEIPT',len(F.FR),'frames',sum(len(q['near']) for q in records.values()),'near object groups',sum(len(q['contact_flags']) for q in records.values()),'contact flags')
