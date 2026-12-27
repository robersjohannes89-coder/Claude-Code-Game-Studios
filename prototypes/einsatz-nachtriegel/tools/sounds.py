# PROTOTYPE - NOT FOR PRODUCTION
"""All sounds, synthesised. usage: sounds.py <out dir>"""
import sys, numpy as np, wave
OUT=sys.argv[1]; R=44100; rs=np.random.RandomState(5)
t=lambda d:np.arange(int(d*R))/R
nz=lambda d:rs.randn(int(d*R))
def filt(x,lo=0,hi=20000,o=2):
    F=np.fft.rfft(x,len(x)*1); f=np.fft.rfftfreq(len(x),1/R); H=1/(1+(f/hi)**(2*o)); H*=(f/max(lo,1e-3))**(2*o)/(1+(f/max(lo,1e-3))**(2*o)) if lo>0 else 1; return np.fft.irfft(F*np.sqrt(H),len(x))
def verb(x,d=.9,mix=.3,hi=3500):
    ir=nz(d)*np.exp(-t(d)*6/d); ir=filt(ir,120,hi); n=len(x)+len(ir); y=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n); y/=np.abs(y).max()+1e-9; o=np.zeros(n); o[:len(x)]=x; return o+y*mix*np.abs(x).max()
def save(n,x,pk=.9,loop=False):
    x=np.tanh(x/np.abs(x).max()*1.6)/np.tanh(1.6)*pk
    if not loop: k=min(400,len(x)//4); x[-k:]*=np.linspace(1,0,k)
    w=wave.open(f'{OUT}/{n}.wav','wb'); w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32000).astype(np.int16).tobytes());w.close()
def at(L,*parts):
    y=np.zeros(int(L*R))
    for s,x,g in parts: i=int(s*R); m=min(len(x),len(y)-i); y[i:i+m]+=x[:m]*g
    return y
def shot(low,dec,crack,L=.5): T=t(L); return filt(nz(L),300,crack)*np.exp(-T*dec)*1.0+filt(nz(L),60,900)*np.exp(-T*dec*.45)*.9+np.sin(2*np.pi*(low*np.exp(-T*14)+38)*T)*np.exp(-T*17)*1.1
save('rifle',verb(shot(150,42,9000),1.1,.32)); save('pistol',verb(shot(190,60,7000,.4),.9,.28)); save('ak',verb(shot(120,34,6500),1.2,.36))
def click(f,d=.03,b=3): T=t(d); return (np.sin(2*np.pi*f*T)+.6*np.sin(2*np.pi*f*2.76*T)+.8*filt(nz(d),f*.8,9000))*np.exp(-T*(b/d))
save('dry',at(.12,(0,click(2600),1),(.02,click(1500),.5)),.45)
save('reload',at(1.9,(.12,click(900,.06),1),(.16,filt(nz(.12),500,4000)*np.hanning(int(.12*R)),.5),(.95,filt(nz(.14),400,3000)*np.hanning(int(.14*R)),.6),(1.08,click(700,.07),1.3),(1.5,click(1900,.05),1.),(1.56,click(1100,.06),1.2)),.6)
save('switch',at(.4,(0,filt(nz(.25),300,2500)*np.hanning(int(.25*R)),.6),(.2,click(1300,.04),.6)),.35)
def step(hi,lo,th,d=.16,g=.4): T=t(d); return filt(nz(d),lo,hi)*np.exp(-T*38)*g+np.sin(2*np.pi*(th*np.exp(-T*18)+30)*T)*np.exp(-T*34)
for i in range(4):
    k=1+.12*rs.randn()
    save(f'step_wood{i}',verb(step(1500*k,90,130*k),.25,.2,1500),.5); save(f'step_tile{i}',verb(step(4200*k,400,150*k,.12,.7),.4,.25,4000),.42); save(f'step_carpet{i}',step(600*k,60,85*k,.18,.5),.4); save(f'step_ground{i}',filt(nz(.2),300,3800*k)*np.hanning(int(.2*R))**2+step(700,60,80,.2,.3)*.5,.4)
T=t(.9); cr=sum(np.sin(2*np.pi*(240+60*k+25*np.sin(T*5+k))*T+3*np.sin(2*np.pi*31*T))/(k+1) for k in range(5))*np.hanning(len(T))*(.5+.5*np.sign(np.sin(2*np.pi*(26+9*np.sin(T*4))*T))); save('door',at(1.1,(0,click(1200,.05),1.2),(.08,filt(cr,200,2500),.12)),.35)
save('ram',verb(at(.6,(0,step(2500,60,95,.4,1.3),1.5),(.0,filt(nz(.3),200,6000)*np.exp(-t(.3)*22),1.2),(.17,step(1800,80,130,.3,.9),.8)),.7,.35))
T=t(1.); save('bang',verb(at(1.,(0,filt(nz(1.),40,14000)*np.exp(-T*20),1.6),(0,np.sin(2*np.pi*(90*np.exp(-T*8)+30)*T)*np.exp(-T*9),1.4)),1.8,.5,5000),.98)
T=t(4.5); save('ring',(np.sin(2*np.pi*4100*T)+.5*np.sin(2*np.pi*4130*T)+.25*np.sin(2*np.pi*6200*T))*np.exp(-T*.8),.5)
save('pin',at(.35,(0,click(3400,.12,4),1),(.15,click(2500,.08),.6)),.4); save('bounce',at(.2,(0,click(1900,.1,5),1)),.5)
save('zip',at(.7,(0,sum([at(.55,(k*.022,click(2200+30*k,.012),1)) for k in range(20)]),1),(.45,filt(nz(.12),500,5000)*np.hanning(int(.12*R)),1)),.45)
T=t(.4); save('hit',at(.4,(0,np.sin(2*np.pi*(110*np.exp(-T*12)+40)*T)*np.exp(-T*14),1.4),(0,filt(nz(.4),200,1800)*np.exp(-T*30),.8)),.85); save('armor',at(.35,(0,click(620,.16,5),1),(0,step(1200,80,90,.3,.8),1.4)),.8)
T=t(.25); save('impact',filt(nz(.25),700,8000)*np.exp(-T*40)+.4*np.sin(2*np.pi*210*T)*np.exp(-T*50),.55); save('flesh',filt(nz(.2),90,900)*np.exp(-t(.2)*28),.6); save('fall',at(.6,(0,step(500,50,70,.3,.8),1),(.16,step(700,50,85,.3,.8),1.1)),.6)
def radio(d,seed): # squelch + unintelligible band-limited chatter
    r=np.random.RandomState(seed);T=t(d); env=np.interp(T,np.linspace(0,d,int(d*9)),r.rand(int(d*9))**.6); f=np.interp(T,np.linspace(0,d,int(d*6)),r.uniform(95,150,int(d*6))); ph=2*np.pi*np.cumsum(f)/R; v=sum(np.sin(ph*k)*np.exp(-((k*120-r.uniform(500,900))/700)**2) for k in range(1,24)); return filt(v*env+.25*r.randn(len(T)),420,2700)
save('radio',at(1.3,(0,filt(nz(.06),900,4000),.8),(.07,radio(1.05,3),.35),(1.14,filt(nz(.09),900,4000),.9)),.3)
def voice(d,f0,f1,seed,forms=(650,1150,2600)): # hoarse shout: glottal pulses through formants
    r=np.random.RandomState(seed);T=t(d); f=np.interp(T,[0,d*.25,d],[f0,f1,f0*.8])*(1+.012*np.interp(T,np.linspace(0,d,40),r.randn(40))); ph=np.cumsum(f)/R; g=((ph%1)<.32)*np.sin(np.pi*(ph%1)/.32)+.18*r.randn(len(T)); out=0
    for k,q in enumerate(forms): out=out+filt(g,q*.82,q*1.2,3)*[1,.8,.45][k]
    return out*np.clip(T/.03,0,1)*np.clip((d-T)/.09,0,1)
save('shout',verb(at(.95,(0,voice(.26,170,215,1,(700,1100,2500)),1),(.3,voice(.16,190,200,2,(520,1000,2400)),.8),(.5,voice(.38,215,165,3,(480,900,2500)),1.1)),.6,.25),.75)
save('yell0',verb(voice(.42,190,240,7,(750,1250,2700)),.6,.25),.6); save('yell1',verb(at(.6,(0,voice(.2,150,180,8,(500,1500,2500)),1),(.25,voice(.3,185,150,9,(700,1200,2600)),1)),.6,.25),.6); save('pain',verb(voice(.35,180,120,12,(600,1000,2300)),.4,.2),.55); save('gasp',filt(nz(.4),500,3500)*np.hanning(int(.4*R)),.25)
# loops
def loop(x,f=.5): n=int(f*R); y=x[n:].copy(); w=np.linspace(0,1,n); y[-n:]=y[-n:]*(1-w)+x[:n]*w; return y
L=6.5; rn=filt(nz(L),500,9000)*.5+filt(nz(L),100,700)*.5
for i in range(900): s=rs.randint(0,len(rn)-600); rn[s:s+500]+=filt(nz(500/R),1500,8000)*np.exp(-np.arange(500)/70)*rs.uniform(.3,1.6)
save('rain',loop(rn),.5,True); T=t(L); rm=filt(nz(L),40,160)*1.2+.12*np.sin(2*np.pi*50*T)+.06*np.sin(2*np.pi*100*T)+filt(rn,60,500)*.8; save('room',loop(rm),.4,True)
T=t(5.); save('thunder',filt(nz(5.),25,220)*np.exp(-T*.9)*(1+.8*np.interp(T,np.linspace(0,5,30),rs.randn(30)))*np.clip(T/.2,0,1),.8)
b=60/84; T=t(b*8); dr=sum(np.sin(2*np.pi*f*T+.6*np.sin(2*np.pi*.25/b*T*0+k))*a for k,(f,a) in enumerate(((55,.5),(55.4,.4),(82.5,.18),(110.3,.1)))); m=dr*.6
for k in range(16): i=int(k*b/2*R); e=t(.3); h=np.sin(2*np.pi*(80*np.exp(-e*20)+42)*e)*np.exp(-e*13)*(1.2 if k%4==0 else .55 if k%2==0 else .0); m[i:i+len(h)]+=h[:len(m)-i]
for k in range(32): i=int(k*b/4*R); e=t(.05); h=filt(nz(.05),5000,14000)*np.exp(-e*90)*(.22 if k%4==2 else .08); m[i:i+len(h)]+=h[:len(m)-i]
save('tension',m,.55,True)
