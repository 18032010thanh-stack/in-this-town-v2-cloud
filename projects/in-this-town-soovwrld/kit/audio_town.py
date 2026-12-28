"""Original Vietnamese narration and procedural Foley. CPU, no API keys.
Piper voice: rhasspy/piper-voices vi_VN-vais1000-medium; underlying VAIS1000 corpus CC BY 4.0.
Vosk aligns measured waveform when available. Explicit uncertainty is recorded per token."""
import json,sys,re,os,subprocess,math, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from scipy import signal
from piper import PiperVoice
from piper.config import SynthesisConfig
ROOT=Path(os.environ.get('TOWN_TOOLS','../../tools'))
MODEL=ROOT/'voices/vi_VN-vais1000-medium.onnx'
LINES=[
 (1,99,'Ở thị trấn tôi, cứ nói dối là nước dâng.'),
 (99,190,'Tôi bảo bố đèn biển sáng rồi.'),
 (190,270,'Sóng lập tức tràn qua mái nhà.'),
 (270,350,'Tôi chộp bộ đàm:'),
 (350,430,'Bố ơi, con làm vỡ đèn.'),
 (430,510,'Nước rút. Thuyền bố thoát ra.'),
 (510,610,'Mẹ gọi về: Mẹ không sợ chút nào!'),
 (610,687,'Sau lưng mẹ, cả mặt biển bỗng dựng đứng.'),
]
SR=48000;N=SR*30;rng=np.random.default_rng(7231)
voice=PiperVoice.load(MODEL)
mix=np.zeros(N,dtype=np.float32);spoken=np.zeros(N,dtype=np.float32);words=[];audits=[]
def resamp(x,fr,to=SR):return signal.resample_poly(x,to//math.gcd(fr,to),fr//math.gcd(fr,to)).astype(np.float32)
def piper(text,length=1):
    chunks=list(voice.synthesize(text,SynthesisConfig(length_scale=length,noise_scale=.5,noise_w_scale=.333)))
    return resamp(np.concatenate([c.audio_float_array for c in chunks]),chunks[0].sample_rate)
def norm_token(w):return re.sub(r'[.,!?:;“”‘’"]','',w).lower()
try:
    from vosk import Model,KaldiRecognizer,SetLogLevel
    SetLogLevel(-1);vr=Model(str(ROOT/'vosk-model-small-vn-0.4'))
except Exception as er:print('VOSK unavailable',er);vr=None
def aligned(x,text):
    toks=[norm_token(w) for w in text.split()]
    if vr:
        import difflib
        a=resamp(x,SR,16000); rec=KaldiRecognizer(vr,16000,json.dumps([' '.join(toks),'[unk]'],ensure_ascii=False));rec.SetWords(True)
        b=(np.clip(np.r_[a,np.zeros(8000)],-1,1)*32767).astype('<i2').tobytes();res=[]
        if rec.AcceptWaveform(b):res+=json.loads(rec.Result()).get('result',[])
        res+=json.loads(rec.FinalResult()).get('result',[])
        # Vosk Vietnamese sometimes treats multi-syllable lexical words as one token; map to space-separated syllables.
        got=[]
        for w in res:
            tt=w['word'].split()
            for j,s in enumerate(tt):got.append((s,w['start']+(w['end']-w['start'])*j/len(tt),w['start']+(w['end']-w['start'])*(j+1)/len(tt),w.get('conf',0)))
        if len(got)==len(toks) and all(t==w[0] for t,w in zip(toks,got)):
            return [(w[1],w[2],t,'vosk measured') for t,w in zip(toks,got)]
        print('ALIGN FALLBACK',toks,got)
    # Use measured syllable waveform lengths as fallback, never falsely call it exact.
    weights=np.array([max(.065,len(piper(w))/SR-.07) for w in toks])
    b=np.r_[0,np.cumsum(weights)/weights.sum()*len(x)/SR]
    return [(b[i],b[i+1],w,'estimated from measured syllable lengths') for i,w in enumerate(toks)]
# Sound mix. One narration performer, exact approved spoken text. No API use.
for k,(f0,f1,txt) in enumerate(LINES):
    a=(f0-1)/24+(.07 if k==0 else .12);end=(f1-1)/24-.18
    x=piper(txt,1.45 if k not in (0,7) else 1.33)
    pieces=None
    if k==5:
        pieces=[]
        for phrase in ('Nước rút.','Thuyền bố thoát ra.'):
            clip=piper(phrase,1.5);pieces.append((clip,phrase))
        x=np.concatenate([pieces[0][0],np.zeros(int(.22*SR)),pieces[1][0]]).astype(np.float32)
    if len(x)/SR>end-a:x=piper(txt,max(.62,(end-a)/(len(x)/SR)*1.06))
    if len(x)/SR>end-a:x=signal.resample(x,int((end-a)*SR)).astype(np.float32)
    # Radio filtering for dialogue lines, not narration; all one voice.
    if k in (4,6):
        x=signal.sosfilt(signal.butter(2,[180,5200],btype='bandpass',fs=SR,output='sos'),x).astype(np.float32)
    x*=min(.72,.18/(np.sqrt(np.mean(x*x))+1e-6));i=int(a*SR);spoken[i:i+len(x)]+=x
    if pieces is not None:
        offset=0.;al=[]
        for clip,phrase in pieces:
            al += [(s+offset,e+offset,w,m) for s,e,w,m in aligned(clip,phrase)]
            offset+=len(clip)/SR+.22
    else:al=aligned(x,txt)
    for s,e,w,method in al:words.append([round(a+s,4),round(a+e,4),w]);audits.append(dict(word=w,start=round(a+s,4),end=round(a+e,4),method=method,line=k+1))
    print(k+1,round(a,3),round(len(x)/SR,3),al[0][3],flush=True)
Path('words2.json').write_text(json.dumps(words,ensure_ascii=False,indent=2));Path('voice-alignment.json').write_text(json.dumps(audits,ensure_ascii=False,indent=2))
sf.write('voice.wav',spoken,SR,subtype='PCM_16')
def filt(x,lo,hi):return signal.sosfilt(signal.butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),x)
def noise(sec,lo,hi):
    x=filt(rng.normal(size=int(sec*SR)),lo,hi);return x/(np.std(x)+1e-6)
def add(time,x,gain=1):
    i=max(0,int(time*SR));x=x[:N-i];mix[i:i+len(x)]+=gain*x
def burst(time,dur,lo,hi,amp,atk=.035,dec=.8):
    x=noise(dur,lo,hi);t=np.arange(len(x))/SR;env=np.minimum(1,t/atk)*np.exp(-t/dec)*(1-np.clip((t-(dur-.04))/.04,0,1))
    add(time,x*env,amp)
def thump(time,pitch=49,amp=.15,dur=.7):
    t=np.arange(int(SR*dur))/SR;x=np.sin(2*np.pi*(pitch*t+(95/pitch)*(1-np.exp(-12*t))))*np.exp(-6*t)*np.minimum(1,t/.009);add(time,x,amp)
# wind and ocean bed, modulated around the confession / twist.
t=np.arange(N)/SR;wind=noise(30,65,1000);surf=noise(30,210,4900)
lift=np.interp(t,[0,4,10,13,15,16.8,18.4,22,25.5,27,29.6,30],[.5,.7,1.2,1.3,.65,.08,.15,.4,.4,1.35,.15,0])
beds=(wind*.024+surf*.012)*lift*(.76+.24*np.sin(2*np.pi*.38*t));mix+=beds
# glass grit and clink, radio buttons, wood stress and spray. Original generated sound, never imported recordings.
for it,f in enumerate((850,1790,3250,4820)):
    q=np.arange(int(.33*SR))/SR;add(.16+it*.027,np.sin(2*np.pi*f*q)*np.exp(-q*(13+it*5))*np.minimum(1,q/.004),.032)
burst(4.15,.45,900,5300,.046,.004,.10);burst(7.95,2.1,60,4400,.065,.3,.95);thump(8.15,43,.16,.85)
for k in range(5):burst(9.25+k*.35,.39,200,2700,.037,.005,.09)
burst(11.45,.22,500,4500,.028,.008,.08);burst(11.92,.12,1000,6000,.04,.002,.035)
burst(12.1,.36,760,3400,.022,.006,.1)
burst(16.2,2.8,80,3500,.045,.35,.9);burst(18.0,2.1,100,4500,.050,.18,1.15)
burst(21.2,.32,900,4500,.023,.01,.09);burst(22.9,.18,650,5000,.028,.008,.06)
thump(26.15,39,.19,1.25);burst(26.18,2.5,50,3000,.11,.09,1.45)
# Original sparse orchestral-style percussion, no melody/reused score: drops out under confession.
for tm in (1.65,3.3,5.1,6.6,8.3,9.6,10.75,12.0,13.0,13.8,19.1,20.5,23.3,24.6,27.06):
    thump(tm,73,.041,.5);burst(tm,.18,100,680,.017,.008,.05)
# Sidechain duck Foley and percussion under speech.
en=signal.sosfilt(signal.butter(2,14,fs=SR,output='sos'),abs(spoken));duck=1-.40*np.clip(en/.035,0,1)
master=np.tanh(spoken+mix*duck);stereo=np.c_[master,master]
sf.write('pre-norm.wav',stereo,SR,subtype='PCM_16')
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','pre-norm.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-t','30','mix2.wav'],check=True)
print('duration',len(master)/SR,'words',len(words),flush=True)
