"""Voice-first 10 minute modules. CPU only, exact approved Vietnamese text. Vosk measured per token.
No video output. Locked hook stays byte/sample consistent. Every output is restartable by module."""
import os,sys,json,re,math,argparse,hashlib,difflib,subprocess
from pathlib import Path
import numpy as np,soundfile as sf
from scipy import signal
from piper import PiperVoice
from piper.config import SynthesisConfig
from vosk import Model,KaldiRecognizer,SetLogLevel
P=Path(__file__).parent
TOOLS=Path(os.environ.get('TOWN_TOOLS','../../tools'))
SR=48000;N=SR*30;OUT=Path('voice-long-cache');OUT.mkdir(exist_ok=True)
PLAN=json.load(open('long-voice-plan.json'));model=TOOLS/'voices/vi_VN-vais1000-medium.onnx'
SetLogLevel(-1);V=PiperVoice.load(model);K=Model(str(TOOLS/'vosk-model-small-vn-0.4'))
def norm(t):return re.sub(r'[.,!?:;…“”‘’"()]','',t).casefold().strip()
# Pronunciation-only mappings of proper name / loanwords, retain approved caption labels.
ALIASES={'pip':'bíp','micro':'mi cờ rô','radio':'ra đi ô','ăng-ten':'ăng ten'}
def expand(token):return ALIASES.get(norm(token),norm(token)).split()
def tts_text(s):
    for a,b in [('Pip','Píp'),('micro','mi cờ rô'),('radio','ra đi ô'),('ăng-ten','ăng ten')]:s=re.sub(r'\b'+re.escape(a)+r'\b',b,s,flags=re.IGNORECASE)
    return s
def rs(x,fr,to=SR):return signal.resample_poly(x,to//math.gcd(fr,to),fr//math.gcd(fr,to)).astype(np.float32)
def synth(text,length):
    chunks=list(V.synthesize(tts_text(text),SynthesisConfig(length_scale=length,noise_scale=.5,noise_w_scale=.333)))
    x=np.concatenate([c.audio_float_array for c in chunks]);return rs(x,chunks[0].sample_rate)
def detect(x,toks):
    exp=[w for tok in toks for w in expand(tok)]
    rec=KaldiRecognizer(K,16000,json.dumps([' '.join(exp),'[unk]'],ensure_ascii=False));rec.SetWords(True)
    a=rs(x,SR,16000);a=np.r_[a,np.zeros(8000)];b=(np.clip(a,-1,1)*32767).astype('<i2')
    res=[]
    # chunk every 0.25s to retain intermediate completed phrases.
    for start in range(0,len(b),4000):
        if rec.AcceptWaveform(b[start:start+4000].tobytes()):res+=json.loads(rec.Result()).get('result',[])
    res+=json.loads(rec.FinalResult()).get('result',[])
    got=[]
    for w in res:
        ts=norm(w['word']).split()
        for j,u in enumerate(ts):got.append((u,w['start']+(w['end']-w['start'])*j/max(1,len(ts)),w['start']+(w['end']-w['start'])*(j+1)/max(1,len(ts))))
    a1=[w[0] for w in got]
    mapping={}
    for block in difflib.SequenceMatcher(a=exp,b=a1,autojunk=False).get_matching_blocks():
        for j in range(block.size):mapping[block.a+j]=block.b+j
    cursor=0;rows=[]
    for tok in toks:
        z=expand(tok);indices=list(range(cursor,cursor+len(z)));cursor+=len(z)
        if z and all(i in mapping for i in indices):
            q=[got[mapping[i]] for i in indices]
            rows.append(dict(word=norm(tok),start=max(0,q[0][1]),end=min(len(x)/SR,q[-1][2]),method='vosk measured phonetic proxy' if norm(tok)=='pip' else 'vosk measured phonetic map' if norm(tok) in ALIASES else 'vosk measured'))
        else:rows.append(dict(word=norm(tok),start=None,end=None,method='estimated unresolved; review required'))
    return rows,got
def align_missing(rows,x,toks):
    # Interpolation is never called measured. Explicitly preserve unresolved timing status for QA.
    n=len(rows);last=0.;dur=len(x)/SR;i=0
    while i<n:
        if rows[i]['start'] is not None:
            rows[i]['start']=max(last,min(dur,rows[i]['start']));rows[i]['end']=max(rows[i]['start']+.03,min(dur,rows[i]['end']));last=rows[i]['end'];i+=1;continue
        j=i
        while j<n and rows[j]['start'] is None:j+=1
        end=rows[j]['start'] if j<n else dur
        ws=np.array([max(1,len(norm(toks[k]))) for k in range(i,j)],float);b=np.r_[0,np.cumsum(ws)/ws.sum()]*max(.03,end-last)+last
        for z,k in enumerate(range(i,j)):rows[k]['start']=float(b[z]);rows[k]['end']=float(b[z+1])
        last=float(b[-1]);i=j
    return rows
def pick(text,maxdur):
    toks=text.split();best=None
    for length in (1.40,1.58,1.25,1.48):
        x=synth(text,length)
        if len(x)/SR>maxdur:
            x=synth(text,max(.7,length*maxdur/(len(x)/SR)*.98))
        if len(x)/SR>maxdur:x=signal.resample(x,int(maxdur*SR)).astype(np.float32)
        rows,got=detect(x,toks);matched=sum(r['start'] is not None for r in rows)
        s=(matched,-abs(len(x)/SR-4.35))
        if best is None or s>best[0]:best=(s,x,rows,got)
        if matched==len(toks):break
    _,x,rows,got=best
    return x,align_missing(rows,x,toks),got
def render_module(m):
    n=m['number'];folder=OUT/f'{n:02d}';folder.mkdir(exist_ok=True)
    receipt=folder/'receipt.json'
    digest=hashlib.sha256(json.dumps({'script':m['script'],'segments':m['voice_segments'],'voice':'vi_VN-vais1000-medium Piper1.5','version':2 if any(t in m['script'].casefold() for t in ('pip','micro')) else 1},ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    if receipt.exists() and (folder/'voice.flac').exists():
        old=json.load(open(receipt))
        if old['source_sha256']==digest:return old
    assert ' '.join(m['voice_segments'])==m['script']
    voice=np.zeros(N,'f');words=[];segments=[]
    for i,txt in enumerate(m['voice_segments']):
        a=i*7.5+.15;end=(i+1)*7.5-.35
        if n==20 and i==3:end=28.4
        x,rows,got=pick(txt,end-a);x*=min(.72,.165/(np.sqrt(np.mean(x*x))+1e-6))
        k=int(a*SR);voice[k:k+len(x)]+=x
        sf.write(folder/f'line-{i+1}.flac',x,SR,subtype='PCM_16')
        for j,r in enumerate(rows):
            words.append(dict(r,start=round(a+r['start'],4),end=round(a+r['end'],4),line=i+1,original_token=txt.split()[j]))
        measured=sum(r['method'].startswith('vosk measured') for r in rows)
        segments.append(dict(line=i+1,text=txt,start=a,duration=len(x)/SR,token_count=len(rows),measured=measured,recognized=[w[0] for w in got]))
        print('MODULE',n,'LINE',i+1,'sec',round(len(x)/SR,2),'measured',measured,'/',len(rows),flush=True)
    assert ' '.join(r['original_token'] for r in words)==m['script']
    sf.write(folder/'voice.flac',voice,SR,subtype='PCM_16')
    rows={ 'module':n,'source_sha256':digest,'count':len(words),'measured':sum(r['method'].startswith('vosk measured') for r in words),'unresolved':[r for r in words if not r['method'].startswith('vosk measured')],'segments':segments}
    (folder/'word-timing.json').write_text(json.dumps(words,ensure_ascii=False,indent=2))
    receipt.write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    return rows
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--modules',type=int,nargs='+',default=list(range(2,21)));a=ap.parse_args()
    recs=[render_module(PLAN['modules'][n-1]) for n in a.modules]
    print('TOTAL',sum(x['measured'] for x in recs),'/',sum(x['count'] for x in recs),flush=True)
