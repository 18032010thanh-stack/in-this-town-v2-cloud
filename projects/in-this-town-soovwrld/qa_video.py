"""Quantitative verification of *every decoded frame* and ordered contact sheets for visual review.
Does not pretend to listen to audio or replace human real-time playback."""
import argparse,json,subprocess,math,hashlib
from pathlib import Path
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scipy import signal
import soundfile as sf
ap=argparse.ArgumentParser();ap.add_argument('video');ap.add_argument('outdir');ap.add_argument('--step',type=int,choices=[1,2],required=True);a=ap.parse_args()
P=Path(__file__).parent;K=P/'kit';Q=Path(a.outdir);Q.mkdir(parents=True,exist_ok=True)
q=subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',a.video]);probe=json.loads(q)
v=next(s for s in probe['streams'] if s['codec_type']=='video');s=next(s for s in probe['streams'] if s['codec_type']=='audio')
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',720)
assert abs(float(probe['format']['duration'])-30)<.06
words=json.load(open(K/'words2.json'));cuts=[1,99,190,270,350,430,510,610,687,721];names=['hook','lie','flood','radio','confess','recede','mom','twist','title']
fnt=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
stats=[];bad=[];capture=cv2.VideoCapture(a.video);old=None;groups={n:[] for n in names};changes=[];caption_hits=[]
def curword(T):
    cur=None
    for i,w in enumerate(words):
        nxt=words[i+1][0] if i+1<len(words) else 99
        if w[0]-.02<=T<min(nxt-.02,w[1]+.04):cur=w
    return cur[2] if cur and T<=28.55 else None
for f in range(1,721):
    ok,img=capture.read();assert ok,('decode fail',f)
    gray=cv2.cvtColor(cv2.resize(img,(270,480)),cv2.COLOR_BGR2GRAY);dark=float((gray<5).mean());med=float(np.median(gray));change=float(np.mean(cv2.absdiff(gray,old))) if old is not None else None;old=gray
    if f<687 and (dark>.93 or med<3):bad.append(f)
    j=max(i for i,c in enumerate(cuts[:-1]) if c<=f);n=names[j];w=curword((f-1)/24)
    stats.append(dict(frame=f,shot=n,dark_fraction=round(dark,4),median=med,delta=change,expected_caption=w))
    if f in cuts[:-1] or (f-cuts[j])%4==0 or f==cuts[j+1]-1:
        thumb=cv2.cvtColor(cv2.resize(img,(144,256)),cv2.COLOR_BGR2RGB)
        groups[n].append((f,w,Image.fromarray(thumb)))
    if change is not None and f<687 and f not in cuts and f not in (629,630,631) and (a.step==1 or f%2==1):changes.append(change)
    # Near-white/gold/orange ink in the exact prescribed caption band; not OCR, so only verify ink exists.
    if w and f<687:
        crop=img[1360:1525,80:1000];b,g,r=cv2.split(crop)
        ink=((r>225)&(g>205)&(b>205))|((r>205)&(g>120)&(b<135))
        caption_hits.append((f,w,int(ink.sum())))
assert not capture.read()[0], 'Extra frames';capture.release()
for n,L in groups.items():
    columns=7;xsize=154;ysize=282;rows=math.ceil(len(L)/columns)
    canvas=Image.new('RGB',(columns*xsize,rows*ysize),(18,24,32));d=ImageDraw.Draw(canvas)
    for i,(f,w,im) in enumerate(L):
        x=(i%columns)*xsize+5;y=(i//columns)*ysize+3;canvas.paste(im,(x,y));d.text((x,y+258),f'{f} {w or ""}',font=fnt,fill='white')
    canvas.save(Q/f'{names.index(n)+1:02}-{n}.jpg',quality=88)
# Confirm AAC decode duration and lock correlation against original lossless mix.
wav=Q/'decoded-audio.wav'
subprocess.run(['ffmpeg','-v','error','-y','-i',a.video,'-vn','-ac','1','-ar','16000',str(wav)],check=True)
ref,rs=sf.read(K/'locked-mix.flac');test,ts=sf.read(wav)
if ref.ndim==2:ref=ref.mean(axis=1)
ref=signal.resample_poly(ref,16000//math.gcd(rs,16000),rs//math.gcd(rs,16000))
k=min(len(ref),len(test));ref=ref[:k];test=test[:k]
corr=float(np.corrcoef(ref,test)[0,1]);peak=float(np.max(np.abs(test)))
assert corr>.96,('audio mismatch',corr)
assert not bad,('unexpected black frames',bad)
summary=dict(file=str(a.video),sha256=hashlib.sha256(Path(a.video).read_bytes()).hexdigest(),resolution=[1080,1920],frame_rate=24,nb_frames=720,duration=float(probe['format']['duration']),decode_ok=720,unexpected_black_frames=bad,audio_duration=len(test)/ts,reference_audio_correlation=corr,audio_peak=peak,motion_delta_median=float(np.median(changes)),caption_ink_missing=[(f,w) for f,w,z in caption_hits if z<14],caption_test='ink presence only; visual contact sheets and aligned words required',visual_review='NOT yet reviewed; all frames decoded numerically, every fourth/cut/last in ordered sheets',human_realtime_playback='NOT performed by this script')
json.dump(stats,open(Q/'frames.json','w'),ensure_ascii=False,indent=1);json.dump(summary,open(Q/'summary.json','w'),ensure_ascii=False,indent=2)
print(json.dumps(summary,ensure_ascii=False,indent=2))
