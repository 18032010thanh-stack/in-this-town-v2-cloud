"""Repair ONLY the unresolved line caches; exact source text, fresh measured alignments, no video."""
import json,shutil,numpy as np,soundfile as sf
from pathlib import Path
from voice_long import PLAN,OUT,SR,N,pick,detect,synth,align_missing,norm
from scipy import signal
def detect_lead(x,tokens):
    # Prepend listening context silence without changing the stored voice audio.
    for lead in (.14,.24,.0):
        inp=np.r_[np.zeros(int(lead*SR),'f'),x]
        rows,got=detect(inp,tokens)
        found=sum(r['start'] is not None for r in rows)
        if found==len(tokens):
            for r in rows:r['start']=max(0,r['start']-lead);r['end']=min(len(x)/SR,r['end']-lead)
            return rows,got,found
    return rows,got,found
def retry(txt,maxdur,depth=0):
    toks=txt.split();best=None
    # Try new, measured natural phrasing first.
    for speed in (1.5,1.65,1.3,1.75,1.4,1.55):
        x=synth(txt,speed)
        if len(x)/SR>maxdur:x=signal.resample(x,int(maxdur*SR)).astype(np.float32)
        r,g,k=detect_lead(x,toks)
        if best is None or k>best[0]:best=(k,x,r,g)
        if k==len(toks):return x,r,g,k
    # Only if unresolved, split at the nearest actual sentence or clause (short pause).
    if depth<2 and len(toks)>=5:
        choices=list(range(2,len(toks)-1));cut=min(choices,key=lambda i:abs(i-len(toks)/2)-(2 if toks[i-1].endswith(('.',',',';',':','”','!','?')) else 0))
        ltxt=' '.join(toks[:cut]);rtxt=' '.join(toks[cut:]);ld=max(1.5,(maxdur-.11)*cut/len(toks));rd=max(1.5,maxdur-ld-.11)
        x1,r1,g1,k1=retry(ltxt,ld,depth+1);x2,r2,g2,k2=retry(rtxt,rd,depth+1)
        gap=.105;shift=len(x1)/SR+gap
        for r in r2:
            if r['start'] is not None:r['start']+=shift;r['end']+=shift
        y=np.r_[x1,np.zeros(int(gap*SR),'f'),x2].astype('f')
        if len(y)/SR<=maxdur and k1+k2>best[0]:best=(k1+k2,y,r1+r2,g1+g2)
    k,x,r,g=best
    return x,align_missing(r,x,toks),g,k
for n in (8,16,17):
    d=OUT/f'{n:02d}';old=json.load(open(d/'receipt.json'));rows=json.load(open(d/'word-timing.json'))
    bad=sorted({x['line'] for x in old['unresolved']})
    if not bad:continue
    hist=d/'repair-history';hist.mkdir(exist_ok=True)
    shutil.copy2(d/'receipt.json',hist/'before.json');shutil.copy2(d/'word-timing.json',hist/'before-word-timing.json')
    for k in bad:
        txt=old['segments'][k-1]['text'];a=old['segments'][k-1]['start'];end=k*7.5-.35
        x,res,got,measured=retry(txt,end-a)
        if measured < len(res):
            print('UNRESOLVED',n,k,measured,len(res),flush=True);continue
        shutil.copy2(d/f'line-{k}.flac',hist/f'line-{k}-before.flac')
        x*=min(.72,.165/(np.sqrt(np.mean(x*x))+1e-6))
        sf.write(d/f'line-{k}.flac',x,SR,subtype='PCM_16')
        repl=[dict(r,start=round(a+r['start'],4),end=round(a+r['end'],4),line=k,original_token=txt.split()[j]) for j,r in enumerate(res)]
        rows=[r for r in rows if r['line']!=k]+repl;rows.sort(key=lambda x:x['line'])
        old['segments'][k-1].update(duration=len(x)/SR,measured=measured,recognized=[w[0] for w in got],repair='measured Vosk retry; only affected line replaced')
        print('REPAIRED',n,k,measured,len(res),'sec',round(len(x)/SR,2),flush=True)
    # Preserve other line caches, rebuild only affected module.
    voice=np.zeros(N,'f')
    for k,seg in enumerate(old['segments'],1):
        x,rate=sf.read(d/f'line-{k}.flac',dtype='float32');assert rate==SR
        start=int(seg['start']*SR);voice[start:start+len(x)]+=x
    sf.write(d/'voice.flac',voice,SR,subtype='PCM_16')
    rows.sort(key=lambda x:x['line'])
    assert ' '.join(r['original_token'] for r in rows)==PLAN['modules'][n-1]['script']
    old['measured']=sum(x['method'].startswith('vosk measured') for x in rows);old['unresolved']=[x for x in rows if not x['method'].startswith('vosk measured')]
    (d/'word-timing.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2));(d/'receipt.json').write_text(json.dumps(old,ensure_ascii=False,indent=2))
    print('MODULE',n,old['measured'],'/',old['count'],flush=True)
