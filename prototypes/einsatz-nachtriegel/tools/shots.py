# PROTOTYPE - NOT FOR PRODUCTION
"""Gun shots mixed from the unprocessed master tracks of The Free Firearm Sound Library (CC0) by Ben Jaszczak, Brian Nelson,
Kevin Heras and Matthew Nanney (mirror: github.com/buddingmonkey/FreeFirearmsSFXLibrary). Every shot is one real shot heard by
several microphones: near the muzzle (crack), behind the shooter (body) and farther off (echo of the land).
Out of it come: outdoors (name), in a room (name_i), from far away (name_f). usage: shots.py <dir of master wavs> <out dir>"""
import sys, wave, warnings, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
warnings.simplefilter('ignore'); IN,OUT=sys.argv[1:3]; R=44100
def band(x,lo=0,hi=0,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=R,output='sos'),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,'low',fs=R,output='sos'),x,axis=0)
    return x
_c={}
def takes(n):
    """all single shots of a master track, each starting 3 ms before its onset, peak 1"""
    if n in _c: return _c[n]
    r,x=wavfile.read(f'{IN}/{n}.wav'); x=x.astype(np.float32)/(1 if x.dtype==np.float32 else np.iinfo(x.dtype).max); x=x.reshape(len(x),-1); x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
    x=band(resample_poly(x,147,640,axis=0) if r==192000 else resample_poly(x,R,r,axis=0),32); y=np.abs(x).max(1); pk=y.max(); hot=np.where(y>pk*.3)[0]; o=[]; last=-R
    for i in hot:
        if i-last>.35*R: o.append(i)
        last=i
    l=[]
    for k,i in enumerate(o):
        j=i
        w=y[max(0,i-400):i]; q=np.where(w>pk*.06)[0]; j=i-400+q[0] if len(q) and i>400 else i
        e=min(len(x),o[k+1]-2000 if k+1<len(o) else len(x),j+int(2.6*R)); s=x[max(0,j-132):e].copy(); s[:60]*=np.linspace(0,1,60)[:,None]
        if len(s)>.9*R: l.append(s/np.abs(s).max())
    _c[n]=l; return l
def pick(names,k): l=[s for n in names for s in takes(n)]; return l[k%len(l)]
def pitch(x,f):
    if f==1: return x
    q=int(round(100/f)); g=np.gcd(q,100); return resample_poly(x,q//g,100//g,axis=0)
def add(*p):
    n=max(len(x) for x,g in p); y=np.zeros((n,2))
    for x,g in p: y[:len(x)]+=x*g
    return y
def fade(x,a,b): t=np.arange(len(x))/R; return x*np.clip((t-a)/(b-a),0,1)[:,None]
def end(x,L,floor=.0):
    x=x[:int(L*R)].copy(); m=len(x); x*=(np.linspace(1,0,m)**.6)[:,None]*1.0; return x
def squeeze(x,thr=.055,ratio=2.6,rel=.09):
    """a loud shot is over within a hundredth of a second; the ear closes and opens again. Look-ahead gain, no clipping"""
    e=maximum_filter1d(np.abs(x).max(1),int(.003*R)); a=np.exp(-32/(rel*R)); d=e[::32].copy()
    for i in range(1,len(d)): d[i]=max(d[i],d[i-1]*a)
    e=np.interp(np.arange(len(x)),np.arange(len(d))*32,d); g=np.minimum(1,(thr/np.maximum(e,1e-6))**(1-1/ratio)); g=np.convolve(np.pad(g,(44,44),'edge'),np.ones(89)/89,'valid')[:len(x)]; y=x*g[:,None]; return y/np.abs(y).max()
rs=np.random.RandomState(8)
def room(L,W,H,rt,n=11):
    """impulse response of a real box: mirror images of the source, walls that swallow highs, then the dense rest"""
    m=int((rt+.1)*R); ir=np.zeros((m,2)); s=np.array([L*.42,1.55,W*.4]); ear=[np.array([L*.42-.09,1.68,W*.4+.32]),np.array([L*.42+.09,1.68,W*.4+.32])]; al=np.exp(-13.8*.0029*0)
    vol=L*W*H; sf=2*(L*W+L*H+W*H); beta=np.sqrt(max(.05,1-min(.95,.161*vol/(sf*rt))))
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            for k in range(-n,n+1):
                p=np.array([i*L+(s[0] if i%2==0 else L-s[0]),j*H+(s[1] if j%2==0 else H-s[1]),k*W+(s[2] if k%2==0 else W-s[2])]); c=abs(i)+abs(j)+abs(k)
                if c==0: continue
                for q in(0,1):
                    d=np.linalg.norm(p-ear[q])*(1+rs.rand()*.012); t=int(d/343*R)
                    if t<m: ir[t,q]+=beta**c/max(d,.6)*rs.choice((-1,1),p=(.2,.8))
    t=np.arange(m)/R; lo=band(ir,0,1700); mid=band(ir,0,6200); w=np.exp(-t*9/rt)[:,None]; ir=mid*w+lo*(1-w); ir*=np.exp(-t*2.2/rt)[:,None]; return ir/np.sqrt((ir**2).sum(0).max())
ROOM=room(6.4,5.2,2.8,.55)
def wet(d): w=fftconvolve(end(d,.34),ROOM,axes=0); return w/np.abs(w).max()
def thump(x):
    """the push of air: the low end of the same recording, held a little longer"""
    y=squeeze(band(x,42,190),.08,3,.07); return y*np.exp(-np.arange(len(y))/R*11)[:,None]
def land(c):
    """the echo alone, single claps from the backstop rounded off, dying away evenly"""
    y=squeeze(fade(c,.008,.03),.03,5,.12); y=y/np.sqrt((y[:int(.5*R)]**2).mean()); y=np.tanh(y/2.2)*2.2; t=np.arange(len(y))/R; return y*np.exp(-t*2.6)[:,None]
def save(n,x,loud,pk=.96):
    """same loudness for all takes: the first 0.2 s count"""
    x=x/np.abs(x).max(); r=np.sqrt((x[:int(.2*R)]**2).mean()); x=x*(loud/r); a=np.abs(x); k=.72; x=np.where(a>k*pk,np.sign(x)*(k*pk+(1-k)*pk*np.tanh((a-k*pk)/((1-k)*pk))),x)
    e=np.abs(x).max(1); last=np.where(e>.0016)[0][-1]; x=x[:last+1]; m=min(int(.05*R),len(x)//3); x[-m:]*=np.linspace(1,0,m)[:,None]
    w=wave.open(f'{OUT}/{n}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32000).astype('<i2').tobytes()); w.close()
S=lambda c,*l:[f'{c}_{i}' for i in l]
# name: near, behind, middle, far, pitch, loudness, length outdoors, share of the echo
G={'pistol':(S('X',39,41),S('X',38,40),S('X',30,32),S('X',31,33),1,.25,1.3,.5),
 'p45':(S('A',41,42),S('A',35,36),S('A',33,34),S('A',39,40),1,.26,1.3,.5),
 'rifle':(S('D',31,32),S('D',27,29),S('D',23,24),S('D',25,26),1,.29,1.7,.6),
 'ak':(S('C',25,28),S('C',39,42),S('C',31,37),S('C',17,23),1,.30,1.7,.6),
 'mp':(S('G',25,31),S('G',26,32),S('G',14),S('G',13),1,.25,1.3,.5),
 'pdw':(S('D',31,32),S('G',26,32),S('D',23,24),S('D',25,26),1.2,.26,1.2,.45),
 'heavy':(S('M',19),S('M',20),S('M',24),S('M',25),1,.31,2.0,.65),
 'mg':(S('C',25,28),S('D',27,29),S('C',31,37),S('D',25,26),1.06,.29,1.4,.55),
 'sr':(S('W',27,29),S('W',26,28),S('W',22,24),S('W',23,25),1,.33,2.5,.75),
 'shotgun':(S('N',28,30),S('N',27,29),S('N',23,25),S('N',24,26),1,.33,1.8,.6),
 'rifle_s':(S('T',29,31),S('T',28,30),S('T',20),None,1.06,.15,.8,.25),
 'mp_s':(S('X',45,43),S('X',42),S('X',34),None,.94,.12,.6,.2),
 'pistol_s':(S('X',43,45),S('X',42),S('X',34),None,1,.12,.6,.2),
 'sr_s':(S('T',29,31),S('T',28,30),S('T',20),None,.88,.18,1.3,.4),
 'shotgun_s':(S('N',28,30),S('T',28,30),S('T',20),None,.8,.18,.8,.25)}
def one(n):
    near,back,mid,far,f,loud,L,echo=G[n]; quiet=n.endswith('_s')
    for k in range(3):
        a=pitch(pick(near,k),f); b=pitch(pick(back,k),f); c=pitch(pick(mid,k),f); t='' if k==0 else str(k)
        if n=='shotgun_s': a=band(a,0,1500)
        d=add((a,1),(b,.85)); low=thump(d); d=squeeze(d,.05,2.4,.03) if not quiet else squeeze(d,.09,2,.03) # the shot itself, without the land
        d=d*np.exp(-np.maximum(np.arange(len(d))/R-.05,0)*(3 if not quiet else 9))[:,None] # the hit on the backstop stays in the background
        d=add((d,1),(low,.55 if not quiet else .12))
        save(n+t,end(add((d,1),(wet(d),.16),(land(c),echo*(.085 if not quiet else .035))),L),loud)
        save(n+'_i'+t,end(add((end(d,.34),1),(wet(d),.5 if not quiet else .3)),.95 if not quiet else .6),loud*1.02)
    if far:
        for k in range(2): x=pitch(pick(far,k),f); y=band(x,60,4200); save(n+'_f'+('' if k==0 else str(k)),end(add((squeeze(y,.05,2.6,.04),1),(thump(y),.5),(land(y),echo*.12)),min(2.4,L+.5)),.2)
    return n
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p: print(*p.map(one,G))
