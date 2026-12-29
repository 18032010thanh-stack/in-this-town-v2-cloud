import json,sys,hashlib,re,math,os
from pathlib import Path
from PIL import Image
mode=sys.argv[1];out=Path(sys.argv[2]);log=Path(sys.argv[3]);A,Z=map(int,sys.argv[4:6]);expected=list(range(A,Z+1));records={};faces={};times={}
for l in log.read_text().splitlines():
 if l.startswith('QA_PRESS '):
  q=json.loads(l[len('QA_PRESS '):]);assert q['frame'] not in records;records[q['frame']]=q
 if l.startswith('QA_FACE '):
  f=re.match(r'^QA_FACE (\w+) (\d+) (\w+) (\[.*\])',l)
  if f:faces.setdefault(int(f[2]),[]).append({'cut':f[1],'role':f[3],'projected':json.loads(f[4])})
 if l.startswith('SAVED '):
  m=re.match(r'^SAVED (\d+) (\w+) ([\d.]+)',l)
  if m:times[int(m[1])]=(m[2],float(m[3]))
assert sorted(records)==expected,(len(records),len(expected),sorted(records)[:3],expected[:3])
rr=[records[f] for f in expected]
for i,q in enumerate(rr):
 assert q['bottomGap']>=.006 and .005<=q['rollerGap']<=.025 and q['onDesk'] and q['withinRollerLength'] and q['withinRollerFeedHeight'] and all(math.isfinite(q[k]) for k in ('deskTop','paperMin','bottomGap','rollerGap')),q
 if i:assert q['bottomGap']<=rr[i-1]['bottomGap']+.0001,('not smooth monotone',q)
if Z==1436:assert rr[-1]['bottomGap']<=.011
picks=[1293,1365,1436] if mode=='proof' else [f for f in expected if f not in (1293,1365,1436)] if mode=='full-donated' else expected
actual=sorted(int(f.stem) for f in out.glob('*.jpg'));assert actual==picks and sorted(times)==picks
rows=[]
for f in picks:
 p=out/f'{f:04}.jpg';im=Image.open(p);assert im.size==(810,1440) and times[f][0]=='s04b';im.verify()
 rows.append({'frame':f,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'size':[810,1440],'seconds':times[f][1]})
 for v in faces.get(f,[]):assert v['cut']=='s04b' and len(v['projected'])==3 and all(math.isfinite(x) for x in v['projected']) and v['projected'][2]>0
r={'scope':'Actual evaluated native printer paper/roller/desk clearance every affected frame; same original native camera and world, HQ 75%28SPP actual sampled/full plates','mode':mode,'source':os.environ['GITHUB_SHA'],'native':'6421b59570ba16600e6f3c11634ad59cf73e80cb','set_sha256':'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2','expected':len(expected),'actual':len(records),'frames':expected,'records':rr,'issues':[],'scale':75,'samples':28,'renderedFrames':picks,'actualRows':rows,'nativeFaceProjection':faces,'bottomGapRange':[min(q['bottomGap'] for q in rr),max(q['bottomGap'] for q in rr)],'rollerGapRange':[min(q['rollerGap'] for q in rr),max(q['rollerGap'] for q in rr)],'terminalGap':rr[-1]['bottomGap'],'status':'PASS'}
(out/'native-press-contact.json').write_text(json.dumps(r,indent=1)+'\n');print('Actual native press contact',len(rr),'/',len(expected),'PASS, actual HQ plates',len(rows),r['bottomGapRange'],r['rollerGapRange'])
