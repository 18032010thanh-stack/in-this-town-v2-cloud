"""One bounded original native S20 stop-before-door correction.
Original f<=2464 is unchanged and not re-rendered. No geometry/world/material changes; one continuous path and gait ramp.
All94 must match actual previously approved native mesh/grounding/prop and near-lens dense proof before exact missing89 native HQ. Retain all five actual accepted donors.
"""
import os,hashlib
from pathlib import Path
source=Path(os.environ['EP03_BASE_FILM'])
assert hashlib.sha256(source.read_bytes()).hexdigest()=='d99acfa7eaf360fd6be83e5ccf68884abc5993823a25bbb9b44d57b73c8361d5'
s=source.read_text()
old="if action=='exit' and u<.40:action='hold' # intentional internal cut at heard slipper cue, first show both hands"
new=old+"""
 exit_gait=1.0
 if action=='exit' and f>=2465:
  # Start at exact prior global F2464 with the original per-frame path speed, then ease to rest
  # over ten frames. Native actor and camera use this same k; the step oscillation fades smoothly.
  k0=envelope(.18,.83,(2464-shot['start24'])/max(1,shot['end24']-shot['start24']))
  kprev=envelope(.18,.83,(2463-shot['start24'])/max(1,shot['end24']-shot['start24']))
  t=min(1,max(0,(f-2464)/10))
  k=k0+(k0-kprev)*10*(t-.5*t*t)
  exit_gait=1-envelope(0,1,t)
"""
assert s.count(old)==1;s=s.replace(old,new)
old="step=6*sin(tau*T*.7),r=(-14,3,0)"
new="step=6*sin(tau*T*.7)*exit_gait,r=(-14,3,0)"
assert s.count(old)==1;s=s.replace(old,new)
mark='out=Path(OUT);out.mkdir(parents=True,exist_ok=True);receipts=[]'
assert s.count(mark)==1
prefix=s.split(mark)[0]
diagnostic=r'''
from collections import Counter
out=Path(OUT);out.mkdir(parents=True,exist_ok=True)
assert FR in [[2466, 2467, 2468, 2469, 2471, 2472, 2473, 2475, 2476, 2477, 2478, 2479, 2480, 2481, 2482, 2483, 2484, 2485, 2486, 2487, 2488, 2489, 2490], [2491, 2492, 2493, 2494, 2495, 2496, 2497, 2498, 2499, 2500, 2501, 2502, 2503, 2504, 2505, 2506, 2507, 2508, 2509, 2510, 2511, 2512], [2513, 2514, 2516, 2517, 2518, 2519, 2520, 2521, 2522, 2523, 2524, 2525, 2526, 2527, 2528, 2529, 2530, 2531, 2532, 2533, 2534, 2535], [2536, 2537, 2538, 2539, 2540, 2541, 2542, 2543, 2544, 2545, 2546, 2547, 2548, 2549, 2550, 2551, 2552, 2553, 2554, 2555, 2556, 2557]],FR
assert (SCALE,SPP)==(75,28)
rows=[]
for f in range(2465,2559):
    sh=stage(f);assert sh['id']=='s20'
    actor=[o for o in PR.children_recursive if o.type=='MESH' and not o.hide_render]
    shoes=[o for o in shoe_parts if not o.hide_render]
    A,ab,av,an=world_geometry(actor);P,pb,pv,pn=world_geometry(shoes)
    hard=sorted([o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith(('Rear plaster','Rear timber panel','Door inset','Door threshold','Baseboard','Family table','Table walnut leg'))],key=lambda o:o.name)
    assert sum(o.name.startswith('Rear plaster') for o in hard)==1 and sum(o.name.startswith('Door inset') for o in hard)==1
    parts=[]
    for o in hard:
        B,bb,bv,bn=world_geometry([o]);pairs=A.overlap(B);shoePairs=P.overlap(B)
        # Actual world BVH contact, plus actual maximum-y clearance relative to hard front planes.
        # Mesh occupancy crossing plane is not a claim that a non-overlapping other-x object intersects.
        parts.append({'object':o.name,'bounds':bb,'actorTrianglePairs':len(pairs),'actorMeshHits':dict(Counter(an[i] for i,j in pairs)),'shoeTrianglePairs':len(shoePairs),'shoeMeshHits':dict(Counter(pn[i] for i,j in shoePairs)),'actorFrontPlaneGap':round(bb[0][1]-ab[1][1],6),'shoeFrontPlaneGap':round(bb[0][1]-pb[1][1],6)})
    # Actual local floor pose and receipt: no contact claim by visual overlap alone.
    floor=[o for o in under_objects if o.type=='MESH' and not o.hide_render and o.name.startswith('Tight timber floorboard')]
    F,fb,fv,fn=world_geometry(floor)
    feet=[o for o in actor if 'Foot' in o.name or 'Boot' in o.name]
    assert feet
    _,feetBounds,_,_=world_geometry(feet)
    rec=lens_check(f,sh);rec.update({'actorBounds':ab,'shoeBounds':pb,'hardParts':parts,'actorHardPairs':sum(x['actorTrianglePairs'] for x in parts),'shoeHardPairs':sum(x['shoeTrianglePairs'] for x in parts),'actorFloorPairs':len(A.overlap(F)),'shoeFloorPairs':len(P.overlap(F)),'actorFloorGap':round(ab[0][2]-fb[1][2],6),'feetFloorGap':round(feetBounds[0][2]-fb[1][2],6),'floorZ':fb[1][2],'carryContact':dict(rec['contacts']).get('actual carried cuff to native glove'),'visitorRigPosition':[float(v) for v in PR.location],'cameraPosition':[float(v) for v in CAM.location]})
    errors=[]
    if rec['actorHardPairs'] or rec['shoeHardPairs']:errors.append('actual native actor or slipper hard intersection')
    if rec['actorFloorPairs'] or rec['shoeFloorPairs']:errors.append('actual native actor or slipper floor triangle intersection')
    if not .005<=rec['feetFloorGap']<=.075 or not .005<=rec['actorFloorGap']<=.075:errors.append('native planted foot support gap')
    if rec['carryContact'] is None or rec['carryContact']>.02:errors.append('native carried slipper cuff grip')
    if rec['near_hits']:errors.append('actual native near-lens collision')
    threshold=next(x for x in parts if x['object'].startswith('Door threshold'))
    if min(threshold['actorFrontPlaneGap'],threshold['shoeFrontPlaneGap'])<.10:errors.append('actual actor and slipper must stay on safe side of hard threshold')
    rec['errors']=errors
    rows.append(rec)
    print('NATIVE S20 STOP',f,'actor',rec['actorHardPairs'],'shoe',rec['shoeHardPairs'],'floor',rec['actorFloorPairs'],'feet',rec['feetFloorGap'],'clearance',threshold['actorFrontPlaneGap'],'errors',errors,flush=True)
    (out/'dense-native-door-stop.json').write_text(json.dumps(rows,indent=2))
assert len(rows)==94
(out/'door-stop-summary.json').write_text(json.dumps({'scope':'one bounded continuous native stop trajectory; all94 must physically pass before five exact HQ proof images','count':len(rows),'failedFrames':[r['frame'] for r in rows if r['errors']],'maximumActorHardPairs':max(r['actorHardPairs'] for r in rows),'maximumShoeHardPairs':max(r['shoeHardPairs'] for r in rows),'minimumThresholdFrontPlaneGap':min(next(x for x in r['hardParts'] if x['object'].startswith('Door threshold'))['actorFrontPlaneGap'] for r in rows)},indent=2))
assert not any(r['errors'] for r in rows),'actual bounded native stop gate failed; no proof render'
assert hashlib.sha256((out/'dense-native-door-stop.json').read_bytes()).hexdigest()=='8de0fe124a19c1c3a172dd0476c69b5fec58d268fefe6dc77d3a99ec991d7a0e','Dense native exact geometry proof differs; HOLD'
receipts=[]
for f in FR:
    t0=time.monotonic();sh=stage(f);ref=rows[f-2465];rec=lens_check(f,sh)
    assert rec['contacts']==ref['contacts'] and rec['near_hits']==ref['near_hits']
    S.render.filepath=str((out/f'{f:05}.jpg').resolve());bpy.ops.render.render(write_still=True)
    rec.update({'sha256':hashlib.sha256(Path(S.render.filepath).read_bytes()).hexdigest(),'seconds':round(time.monotonic()-t0,2),'path':Path(S.render.filepath).name,'physicalGateFrame':f,'thresholdFrontPlaneGap':next(x for x in ref['hardParts'] if x['object'].startswith('Door threshold'))['actorFrontPlaneGap']})
    receipts.append(rec);(out/'stills-receipts.json').write_text(json.dumps(receipts,indent=2))
'''
exec(compile(prefix+diagnostic,str(source),'exec'))
