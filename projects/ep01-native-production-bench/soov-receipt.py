import pathlib,json,re,sys,hashlib
from PIL import Image
p=pathlib.Path(sys.argv[1]);out=[]
for stage,expected in [('draft',[421,1863,2701,2703,2705,2707,2709,2711,2713,2715,2717,2719,2721,2723,2725,2759]),('final',[420,1862,2724,2822])]:
 d=p/stage;rows=[]
 for line in (d/'render.log').read_text().splitlines():
  m=re.search(r'^SAVED (\d+) (\w+) ([\d.]+)',line)
  if m:
   f=int(m[1]);q=d/f'{f:04}.jpg';a=Image.open(q)
   rows.append({'frame':f,'cut':m[2],'seconds':float(m[3]),'size':a.size,'sha256':hashlib.sha256(q.read_bytes()).hexdigest()})
 assert sorted(v['frame'] for v in rows)==expected,(stage,rows)
 out.append({'stage':stage,'frames':len(rows),'seconds':sum(v['seconds'] for v in rows),'rows':rows})
(p/'benchmark-receipt.json').write_text(json.dumps({'native':'6421b59570ba16600e6f3c11634ad59cf73e80cb','draft':'33% 10 SPP every second frame','final':'75% 28 SPP native plates, post upscale 1080x1920','receipts':out},indent=2)+'\n')
