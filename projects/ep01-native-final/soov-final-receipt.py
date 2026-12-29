import pathlib,sys,json,re,hashlib,os
from PIL import Image
out=pathlib.Path(sys.argv[1]);log=pathlib.Path(sys.argv[2]);shard=int(sys.argv[4]);q=json.load(open(sys.argv[3]))[shard];expected=q['frames'];times={};faces={}
for l in log.read_text().splitlines():
 m=re.match(r'^SAVED (\d+) (\w+) ([\d.]+)',l)
 if m:times[int(m[1])]=(m[2],float(m[3]))
 if l.startswith('QA_FACE '):
  f=re.match(r'^QA_FACE (\w+) (\d+) (\w+) (\[.*\])',l)
  if f:faces.setdefault(int(f[2]),[]).append({'role':f[3],'projected':json.loads(f[4])})
actual=sorted(int(f.stem) for f in out.glob('*.jpg'));assert actual==expected,(actual[:4],expected[:4],len(actual),len(expected))
assert set(times)==set(actual),'missing saved timing receipts'
rows=[]
for f in actual:
 p=out/f'{f:04}.jpg';im=Image.open(p);assert im.size==(810,1440),(f,im.size);im.verify();assert times[f][0]==q['id']
 rows.append({'frame':f,'cut':times[f][0],'seconds':times[f][1],'size':[810,1440],'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
r={'source':os.environ.get('GITHUB_SHA'),'native':'6421b59570ba16600e6f3c11634ad59cf73e80cb','set_sha256':'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2','shard':shard,'cut':q['id'],'scale':75,'samples':28,'expected':len(expected),'actual':len(actual),'seconds':sum(x['seconds'] for x in rows),'rows':rows,'native_face_projection':faces}
(out/'receipt.json').write_text(json.dumps(r,indent=1)+'\n');print('verified final',len(rows),'native plates; actual seconds',r['seconds'])
