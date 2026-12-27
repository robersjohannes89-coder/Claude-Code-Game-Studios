# PROTOTYPE - NOT FOR PRODUCTION
"""Shots and handling cut from real field recordings: The Free Firearm Sound Library (CC0) by Ben Jaszczak, Brian Nelson,
Kevin Heras and Matthew Nanney. usage: guns.py <dir with the takes as mono 44.1 kHz wav> <out dir>"""
import sys, wave, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt
IN,OUT=sys.argv[1:3]; R=44100
def load(n): r,x=wavfile.read(f'{IN}/{n}.wav'); return x.astype(np.float64)
def env(x,h=220): return np.abs(x[:len(x)//h*h]).reshape(-1,h).max(1)
def shots(n,gap=.8,th=.45):
    """start of every separate shot of a take"""
    x=load(n); e=env(x); pk=e.max(); o=[]; last=-9e9
    for i in np.where(e>pk*th)[0]:
        if (i-last)*220/R>gap: o.append(i*220)
        last=i
    return x,o
def cut(n,k=0,l=1.0,pre=.004,gap=.8,th=.45):
    x,o=shots(n,gap,th); a=max(0,o[min(k,len(o)-1)]-int(pre*R)); y=x[a:a+int(l*R)].copy(); m=int(.002*R); y[:m]*=np.linspace(0,1,m); y*=np.minimum(1,(len(y)-np.arange(len(y)))/(len(y)*.45)); return y/np.abs(y).max()
def pitch(x,f): q=int(round(1000/f)); g=np.gcd(q,1000); return resample_poly(x,q//g,1000//g)
def band(x,lo=0,hi=0,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=R,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'low',fs=R,output='sos'),x)
    return x
def mix(*p):
    n=max(int(s*R)+len(x) for s,x,g in p); y=np.zeros(n)
    for s,x,g in p: i=int(s*R); y[i:i+len(x)]+=x*g
    return y
rs=np.random.RandomState(3)
def room(x,d=.5,g=.12,hi=2800):
    """the shots were fired outdoors: a short dense room around them"""
    t=np.arange(int(d*R))/R; ir=band(rs.randn(len(t))*np.exp(-t*7/d),140,hi); ir[:int(.006*R)]*=.2; n=len(x)+len(ir); y=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n); y/=np.abs(y).max()+1e-9; o=np.zeros(n); o[:len(x)]=x; return o+y*g
def save(n,x,pk,drive=1.0):
    x=x/np.abs(x).max(); x=np.tanh(x*drive)/np.tanh(drive)*pk; e=env(x); last=np.where(e>pk*.0025)[0][-1]; x=x[:(last+1)*220]; k=min(int(.03*R),len(x)//3); x[-k:]*=np.linspace(1,0,k)
    w=wave.open(f'{OUT}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x,-1,1)*32000).astype(np.int16).tobytes()); w.close(); print(n,round(len(x)/R,2),end='  ')
def grab(n,k=-1,l=.6,th=.25,gap=.3):
    """one movement of the hand: from just before it is heard until it is still"""
    x,o=shots(n,gap,th); a=o[k]; b=max(0,a-int(.07*R)); y=x[b:b+int(l*R)].copy(); m=int(.01*R); y[:m]*=np.linspace(0,1,m); y[-m*6:]*=np.linspace(1,0,m*6); return y/np.abs(y).max()
bolt=band(grab('D_13',0,.25),500)
# suppressed: recorded with a suppressor, plus the working action one hears because nothing drowns it
for k in range(3):
    save(f'rifle_s{k or ""}',room(mix((0,cut(*[('T_28',0),('T_31',1),('T_28',1)][k],.9),1),(.052,bolt,.16)),.35,.05),.62,1.6)
    save(f'mp_s{k or ""}',room(mix((0,pitch(cut('X_42',k,.7),1.0),1),(.040,band(grab('G_10',1,.2),700),.14)),.3,.05),.52,1.5)
    save(f'pistol_s{k or ""}',room(cut('X_43',k,.7),.3,.05),.52,1.5)
save('sr_s',room(cut('T_31',0,1.3),.8,.08),.72,1.8)
save('shotgun_s',room(mix((0,pitch(cut('T_28',1,1.0),.74),1),(0,band(cut('N_30P',0,.6),0,900),.8)),.5,.08),.74,1.8)
# loud
for k in range(2):
    save(f'rifle{k or ""}',room(cut('D_32P',k,1.1),.8,.10),.93,2.0); save(f'ak{k or ""}',room(cut('C_34P',k+1,1.1),.8,.10),.93,2.0); save(f'pistol{k or ""}',room(cut('X_39P',k+1,.9),.7,.10),.9,2.0)
    save(f'mp{k or ""}',room(pitch(cut('X_31P',k,.8),1.04),.6,.10),.9,2.0); save(f'heavy{k or ""}',room(mix((0,cut('C_36P',k,1.2),1),(0,band(cut('W_29P',k,1.2),0,1400),.7)),.9,.11),.95,2.2)
    save(f'pdw{k or ""}',room(pitch(mix((0,cut('X_31P',k,.7),1),(0,band(cut('D_24P',k,.7),1500),.55)),1.16),.5,.09),.9,2.0)
save('sr',room(cut('W_29P',0,2.2),1.6,.10,2200),.97,2.2); save('shotgun',room(cut('N_30P',0,1.4),.9,.11),.95,2.2)
# hands: magazine out, magazine in, action
for n,o,i,b in(('ar','D_5','D_4','D_13'),('akm','C_11','C_10','C_13'),('smg','G_9','G_8','G_10'),('side','X_5','X_4','X_17'),('long','W_5','W_4','W_6')):
    save(n+'_out',grab(o,-1),.5,1.2); save(n+'_in',grab(i,0 if n in('side','smg') else -1),.62,1.3); save(n+'_bolt',grab(b,0 if n=='ar' else -1,.5),.62,1.3)
save('shell',grab('O_7',-1,.4),.5,1.2); save('pump',grab('O_6',0,.75),.62,1.3); save('bolt',cut('W_16',0,1.0,.12,.9,.3),.6,1.2); save('dry',grab('D_16',-1,.25),.4)
print()
