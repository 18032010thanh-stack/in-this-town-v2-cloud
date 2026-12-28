"""Check exact still artifact receipt, then make review plates; no movie or automated semantic approval."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
a=argparse.ArgumentParser();a.add_argument('artifact');a.add_argument('output');x=a.parse_args()
dst=Path(x.output);dst.mkdir(exist_ok=True);artifact=Path(x.artifact)
root=Path(__file__).parent; m=json.load(open(root/'kit/long-still-gate-manifest.json'))
receipt=json.load(open(artifact/'receipt.json'));expected={f'{f:05}.jpg' for f in m['render_requested']}
assert expected==set(receipt['sha256'])=={q.name for q in artifact.glob('*.jpg')}
assert receipt['stills_only'] and receipt['frame_count']==len(expected)
frames={f:int(f[:5]) for f in expected}
rev={}
for f in expected:
 p=artifact/f;h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==receipt['sha256'][f]
 with Image.open(p) as im0:
  im=im0.convert('RGB');assert im.size==(270,480)
  ar=np.array(im);luma=np.mean(ar,2)
  rev[int(f[:5])]=dict(sha256=h,dims=list(im.size),mean_luma=float(luma.mean()),std_luma=float(luma.std()),black_fraction=float((luma<3).mean()),visual='PENDING manual inspection')
# Source exact frame assignment and explicitly validated raw files; previous proof raw paths are not assumed.
for s in m['all']:
 for f in s['frames']:
  if f in rev:rev[f]['shot']=s['shot']
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15)
font2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21)
for module in range(1,21):
 items=[(p['shot'],f) for p in m['all'] if int(p['shot'].split('.')[0])==module for f in p['frames'] if f in rev]
 if not items:continue
 cols=min(4,len(items));rows=math.ceil(len(items)/cols)
 out=Image.new('RGB',(cols*224+10,rows*414+53),(12,21,31));d=ImageDraw.Draw(out)
 d.text((10,10),f'MODULE {module:02} | ACTUAL STILL QA · no video',font=font2,fill=(244,243,239))
 for i,(shot,f) in enumerate(items):
  x=10+(i%cols)*224;y=43+(i//cols)*414
  im=Image.open(artifact/f'{f:05}.jpg').convert('RGB');out.paste(im.resize((216,384),Image.Resampling.LANCZOS),(x,y))
  d.text((x,y+386),f'{shot} / F{f:05}',font=font,fill=(151,218,204))
 out.save(dst/f'module-{module:02}.jpg',quality=93)
json.dump(dict(status='Technical receipt verified; semantic manual QA pending',source_sha=m['current_source_sha256'],expected=len(expected),frames=rev,possible_blank=[f for f,q in rev.items() if q['mean_luma']<5 or q['std_luma']<2]),open(dst/'technical-proof.json','w'),indent=2)
print('EXACT decoded/JPG hash matches',len(rev),'possible blank',[f for f,q in rev.items() if q['mean_luma']<5 or q['std_luma']<2])
