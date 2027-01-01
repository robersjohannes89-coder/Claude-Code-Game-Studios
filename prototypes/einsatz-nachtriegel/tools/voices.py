# PROTOTYPE - NOT FOR PRODUCTION
"""Spoken German lines. usage: voices.py <model dir> <out dir> [whisper dir to check the words]
Needs sherpa-onnx, numpy, soundfile. Models: sherpa-onnx release 'tts-models'.
A group with "name" writes its files under that name (the war groups add to hq, rep, mate, foe without a second key
in the old group). With a whisper dir a line that is heard wrong is spoken again at another speed; the best take stays.
ONLY="hq_war mate_war" renders single groups, LINES="hq_art_ok foe1_w_gren" single files."""
import os, sys, glob, json, re, difflib, numpy as np, soundfile as sf, sherpa_onnx as so
MD,OUT=sys.argv[1:3]; R=44100
su=glob.glob(f'{MD}/sherpa-onnx-supertonic-3*/')[0]
def mk(**k): return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(num_threads=2,**k)))
SU=mk(supertonic=so.OfflineTtsSupertonicModelConfig(duration_predictor=su+'duration_predictor.int8.onnx',text_encoder=su+'text_encoder.int8.onnx',vector_estimator=su+'vector_estimator.int8.onnx',vocoder=su+'vocoder.int8.onnx',tts_json=su+'tts.json',unicode_indexer=su+'unicode_indexer.bin',voice_style=su+'voice.bin'))
def say(who,text,speed=1.0):
    g=so.GenerationConfig(); g.sid=int(who); g.num_steps=12; g.speed=speed; g.extra={'lang':'de'}; a=SU.generate(text,g); x,sr=np.array(a.samples),a.sample_rate
    n=int(len(x)*R/sr); x=np.interp(np.arange(n)*sr/R,np.arange(len(x)),x)
    e=np.convolve(np.abs(x),np.ones(400)/400,'same'); w=np.where(e>e.max()*.03)[0]; return x[max(0,w[0]-500):w[-1]+2500]
def filt(x,lo,hi):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/R)+1e-6; return np.fft.irfft(F/np.sqrt(1+(lo/f)**6)/np.sqrt(1+(f/hi)**6),len(x))
def room(x,mix=.18,d=.35):
    r=np.random.RandomState(2); t=np.arange(int(d*R))/R; ir=filt(r.randn(len(t))*np.exp(-t*7/d),200,3800); n=len(x)+len(ir); w=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n); o=np.zeros(n); o[:len(x)]=x; return o+w/np.abs(w).max()*np.abs(x).max()*mix
def level(x,win=.03): # even loudness, as in a raised voice
    e=np.sqrt(np.convolve(x*x,np.ones(int(win*R))/int(win*R),'same')); return x/(e+.25*e.max())
def shout(x): # pushed voice: more 1-4 kHz, less chest, driven
    x=level(x); y=filt(x,170,9000)+.9*filt(x,1100,4200); return room(np.tanh(y/np.abs(y).max()*2.6))
def plain(x): return room(level(x,.08),.14)
def radio(x):
    x=level(x); y=np.tanh(filt(x,420,2900)*3/np.abs(x).max()); r=np.random.RandomState(4); y=filt(y,380,3100); h=lambda s:filt(r.randn(int(s*R)),700,3600)*.16
    y=y/np.abs(y).max()+filt(r.randn(len(y)),500,3000)*.03; return np.concatenate([h(.05),np.zeros(1800),y,h(.09)])
def save(n,x,pk=.85): x=x/np.abs(x).max()*pk; k=300; x[-k:]*=np.linspace(1,0,k); x[:90]*=np.linspace(0,1,90); sf.write(f'{OUT}/{n}.wav',x,R,subtype='PCM_16')
if __name__=='__main__':
    L=json.load(open(__file__.rsplit('/',2)[0]+'/data/voices.json')); FX={'shout':shout,'plain':plain,'radio':radio}
    rec=None
    if len(sys.argv)>3: w=sys.argv[3]; rec=so.OfflineRecognizer.from_whisper(encoder=w+'/small-encoder.int8.onnx',decoder=w+'/small-decoder.int8.onnx',tokens=w+'/small-tokens.txt',language='de',num_threads=2)
    only=os.environ.get('ONLY','').split(); lines=os.environ.get('LINES','').split()
    norm=lambda t:' '.join(re.sub(r'[^a-zäöüß ]',' ',t.lower()).split())
    def hear(x):
        s=rec.create_stream(); m=int(len(x)*16000/R); y=np.interp(np.arange(m)*R/16000,np.arange(len(x)),x/np.abs(x).max()); s.accept_waveform(16000,np.concatenate([y,np.zeros(8000)]).astype(np.float32)); rec.decode_stream(s); return s.result.text.strip()
    for k,g in L.items():
        if only and k not in only: continue
        base=g.get('name',k)
        for v,who in enumerate(g['voices']):
            for n,t in g['lines'].items():
                name=f'{base}{v}_{n}' if len(g['voices'])>1 else f'{base}_{n}'
                if lines and name not in lines: continue
                if os.environ.get('NEW') and os.path.exists(f"{OUT}/{name}.wav"): continue
                said,shown=t.split('|')[0],t.split('|')[-1]; sp=g.get('speed',1.0); best=None
                for i,f in enumerate((1,1,.95,1.04,.9,.97,1.08,.86,1,.92,1.02,.83) if rec else (1,)):
                    x=FX[g['fx']](say(who,said,sp*f))
                    if not rec: best=(0,x,'',i); break
                    h=hear(x/np.abs(x).max()*.85); q=difflib.SequenceMatcher(None,norm(shown).replace(' ',''),norm(h).replace(' ','')).ratio()
                    if best is None or q>best[0]: best=(q,x,h,i)
                    if q==1: break
                q,x,h,i=best; save(name,x)
                if rec: print(f'{name:22s} {len(x)/R:4.1f}s take{i} {q:.2f}  {shown}  ->  {h}',flush=True)
