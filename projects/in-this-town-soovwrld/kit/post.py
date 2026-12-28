"""Captions, light grade, title and encode. python post.py PLATES OUT.mp4 [STEP]"""
import sys,json,math,random,subprocess as sp,os
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
P,OUT=sys.argv[1:3];STEP=int(sys.argv[3]) if len(sys.argv)>3 else 1
W,H=1080,1920
words=json.load(open('words2.json'));FT=lambda s:ImageFont.truetype(os.environ.get('CAPTION_FONT','C:/Windows/Fonts/ariblk.ttf'),s)   # any bold .ttf
CUTS=[1,99,190,270,350,430,510,610,687]
yy,xx=np.mgrid[0:H,0:W].astype('f');vig=1-.30*np.clip(np.hypot((xx-W/2)/(W*.86),(yy-H/2)/(H*.70))-.45,0,1)[...,None]**1.4
rng=np.random.default_rng(4);GR=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype('f'),(0,0),.8)*3.0 for _ in range(6)]
def ss(a,b,x):t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def cap(im,T):
    cur=None
    for i,w in enumerate(words):
        nxt=words[i+1][0] if i+1<len(words) else 99
        if w[0]-.02<=T<min(nxt-.02,w[1]+.04):cur=w
    if not cur or T>28.55:return im
    t=cur[2].strip('.,!?')
    t=t.lower()
    hot={'dối','nước','dâng','đèn','sóng','vỡ','bố','mẹ','rút','biển'};col=(255,214,92) if t in hot else (255,255,255)
    if t in('đứng',):col=(255,120,40)
    age=T-cur[0];k=1+.16*math.exp(-age*16);s=int(112*k)
    while FT(s).getlength(t)>900:s-=2
    d=ImageDraw.Draw(im);f=FT(s);y=1440
    d.text((W/2,y+8),t,font=f,anchor='mm',fill=(4,4,10),stroke_width=15,stroke_fill=(4,4,10));d.text((W/2,y),t,font=f,anchor='mm',fill=col,stroke_width=11,stroke_fill=(8,8,16));d.text((W/2,y),t,font=f,anchor='mm',fill=col);return im
def title(f):
    t=(f-687)/24;im=Image.new('RGB',(W,H));L=Image.new('L',(W,H));d=ImageDraw.Draw(L);k=1+.05*t
    d.text((W/2,860),'IN THIS',font=FT(int(146*k)),anchor='mm',fill=255);d.text((W/2,1060),'TOWN',font=FT(int(220*k)),anchor='mm',fill=255)
    m=np.asarray(L).astype('f')/255
    g=np.clip((yy-760)/400,0,1)[...,None];c=np.array([1.,.80,.36])*(1-g)+np.array([.10,.72,.84])*g
    glow=sum(cv2.GaussianBlur(m,(0,0),s)*a for s,a in((12,.55),(45,.6),(110,.5)));a=ss(0,.10,t)*(1+1.2*math.exp(-t*7))
    x=(m[...,None]*c+glow[...,None]*np.array([1.,.36,.08])*.55)*a
    r=random.Random(9)
    sp_=np.zeros((H,W),'f')
    for i in range(130):
        u=(r.random()+t*r.uniform(.2,.6))%1;X=r.random()*W+30*math.sin(u*9+i);Y=1500-u*1300;cv2.circle(sp_,(int(X),int(Y)),r.choice([1,2,2,3]),math.sin(math.pi*u),-1,cv2.LINE_AA)
    x+=(sp_+cv2.GaussianBlur(sp_,(0,0),6)*2)[...,None]*np.array([1.,.45,.1])*ss(0,.3,t);x*=1-ss(1.22,1.4,t)
    return (np.clip(x,0,1)*255).astype('uint8')
def frame(f):
    T=(f-1)/24
    if f>=687:return title(f).tobytes()
    q=f if STEP==1 else 1+(f-1)//STEP*STEP
    p=f'{P}/{q:04}.jpg'
    while STEP>1 and not os.path.exists(p) and q>1:q-=1;p=f'{P}/{q:04}.jpg'
    a=cv2.cvtColor(cv2.imread(p),cv2.COLOR_BGR2RGB)
    if a.shape[0]!=H:
        a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
        if STEP==1:a=np.clip(a.astype('f')*1.38-cv2.GaussianBlur(a,(0,0),1.5).astype('f')*.38,0,255).astype('uint8')
    x=a.astype('f')*vig;n=max(k for k,c in enumerate(CUTS) if c<=f)
    # Visual twist: one ink frame and one white frame on impact, then readable reveal.
    if f==629:
        l=cv2.cvtColor(np.clip(x,0,255).astype('uint8'),cv2.COLOR_RGB2GRAY).astype('f');l=255*(1/(1+np.exp(-(l-118)/9)));x=np.repeat((255-l)[...,None],3,2)*np.array([1.,.93,.82])
    if f==630:x=x*.35+190
    x+=GR[f%6][...,None]
    im=cap(Image.fromarray(np.clip(x,0,255).astype('uint8')),T);return im.tobytes()
if __name__=='__main__':
    pr=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-',*(['-i','mix2.wav'] if os.path.exists('mix2.wav') else ['-f','lavfi','-i','anullsrc=r=48000:cl=stereo']),'-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','medium','-threads','6','-crf','17' if STEP==1 else '24','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-shortest','-movflags','+faststart',OUT],stdin=sp.PIPE)
    with ThreadPoolExecutor(5) as ex:
        for a in range(1,721,20):
            for b in ex.map(frame,range(a,a+20)):pr.stdin.write(b)
    pr.stdin.close();assert pr.wait()==0;print('done')
