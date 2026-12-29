import pathlib,sys,json,re,hashlib,os
from PIL import Image
out=pathlib.Path(sys.argv[1]);log=pathlib.Path(sys.argv[2]);a,z,step,scale,spp,shard=map(int,sys.argv[3:])
expected=list(range(a,z+1,step));times={}
for l in log.read_text().splitlines():
 m=re.match(r'^SAVED (\d+) (\w+) ([\d.]+)',l)
 if m:times[int(m[1])]=(m[2],float(m[3]))
actual=sorted(int(f.stem) for f in out.glob('*.jpg'));assert actual==expected,(actual[:4],expected[:4],len(actual),len(expected))
assert set(times)==set(actual),'missing saved timing receipts'
rows=[]
for f in actual:
 q=out/f'{f:04}.jpg';im=Image.open(q);w,h=im.size;im.verify()
 assert abs(w-1080*scale/100)<=1 and abs(h-1920*scale/100)<=1,(f,w,h)
 rows.append({'frame':f,'cut':times[f][0],'seconds':times[f][1],'size':[w,h],'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
r={'source':os.environ.get('GITHUB_SHA'),'native':'6421b59570ba16600e6f3c11634ad59cf73e80cb','set_sha256':'ad5002ddf620d8012795002369ba5d0a5f1fa29c0ceae105045b9f6fcfe9ccf2','shard':shard,'from':a,'to':z,'step':step,'scale':scale,'samples':spp,'expected':len(expected),'actual':len(actual),'seconds':sum(x['seconds'] for x in rows),'rows':rows}
(out/'receipt.json').write_text(json.dumps(r,indent=1)+'\n');print('verified',len(rows),'native plates; actual render seconds',r['seconds'])
