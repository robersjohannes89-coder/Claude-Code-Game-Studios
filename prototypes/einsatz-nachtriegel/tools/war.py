# PROTOTYPE - NOT FOR PRODUCTION
"""Sounds of the war map: artillery, grenades, passing bullets, designator, whistle, footsteps and three seamless loops.
The weight of every explosion comes from real recordings (masters of The Free Firearm Sound Library, CC0, slowed down;
for the loops also the shot files of the game), the rest is synthesised. usage: war.py <dir of master wavs> <assets/sounds> <out dir>"""
import sys, wave, warnings, numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt, fftconvolve
warnings.simplefilter('ignore'); IN,REAL,OUT=sys.argv[1:4]; R=44100; rs=np.random.RandomState(13)
t=lambda d:np.arange(int(d*R))/R
nz=lambda d:rs.randn(int(d*R))
def filt(x,lo=0,hi=20000,o=2):
    """zero phase, circular: a filtered loop stays a loop"""
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/R); H=1/(1+(f/hi)**(2*o))
    if lo>0: q=(f/lo)**(2*o); H*=q/(1+q)
    return np.fft.irfft(F*np.sqrt(H),len(x))
def causal(x,lo=0,hi=0,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=R,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'low',fs=R,output='sos'),x)
    return x
def norm(x): return x/(np.abs(x).max()+1e-9)
def env(d,a,dec): T=t(d); return np.minimum(1,T/max(a,1e-5))*np.exp(-T*dec)
def at(L,*parts):
    y=np.zeros(int(L*R))
    for s,x,g in parts:
        i=int(s*R); m=min(len(x),len(y)-i)
        if m>0: y[i:i+m]+=x[:m]*g
    return y
def circ(y,s,x,g=1.):
    """lay an event into a loop: what runs over the end comes back at the start"""
    i=int(s*R)%len(y); np.add.at(y,(i+np.arange(len(x)))%len(y),x*g)
def ir(d,dec,lo,hi): x=filt(nz(d),lo,hi)*np.exp(-t(d)*dec); x[:int(.012*R)]=0; return x/np.sqrt((x**2).sum())
def verb(x,d,mix,lo=80,hi=2500,dec=None):
    w=fftconvolve(x,ir(d,dec or 5/d,lo,hi)); o=np.zeros(len(w)); o[:len(x)]=x; return o+norm(w)*mix*np.abs(x).max()
_m={}
def real(n,k=0,speed=1.,L=1.4):
    """one real shot of a master track, peak 1; speed<1 plays it slower and deeper"""
    if n not in _m:
        r,x=wavfile.read(f'{IN}/{n}.wav'); x=x.astype(np.float64).reshape(len(x),-1)[:,:2].mean(1); x=norm(x)
        x=resample_poly(x,147,640) if r==192000 else resample_poly(x,R,r); hot=np.where(np.abs(x)>.3*np.abs(x).max())[0]; on=[]; last=-R
        for i in hot:
            if i-last>.35*R: on.append(i)
            last=i
        l=[]
        for j,i in enumerate(on):
            e=min(len(x),on[j+1]-2000 if j+1<len(on) else len(x),i+int(2.6*R)); s=x[max(0,i-130):e].copy(); s[:100]*=np.linspace(0,1,100); m=min(2000,len(s)//4); s[-m:]*=np.linspace(1,0,m); l.append(norm(s))
        _m[n]=[s for s in l if len(s)>.5*R] or l
    s=_m[n][k%len(_m[n])]
    if speed!=1: q=int(round(speed*100)); g=np.gcd(q,100); s=resample_poly(s,100//g,q//g)
    return norm(s[:int(L*R)])
def write(n,x,pk=.9,drive=1.6,fin=.001,fout=.03):
    x=np.tanh(x/np.abs(x).max()*drive)/np.tanh(drive)*pk
    if fin: k=int(fin*R); x[:k]*=np.linspace(0,1,k)
    if fout: k=min(int(fout*R),len(x)//3); x[-k:]*=np.linspace(1,0,k)
    w=wave.open(f'{OUT}/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32000).astype('<i2').tobytes()); w.close()
def sweep(f0,f1,k,d): T=t(d); return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-T*k))/R)
def pip(f,d,edge=.006): T=t(d); return (np.sin(2*np.pi*f*T)+.18*np.sin(4*np.pi*f*T))*np.clip(np.minimum(T,d-T)/edge,0,1)
def click(f,d=.03,b=5): T=t(d); return (np.sin(2*np.pi*f*T)+.6*np.sin(2*np.pi*f*2.76*T)+.8*causal(nz(d),f*.8,9000))*np.exp(-T*(b/d))

# ---------------------------------------------------------------- earth, splinters, shells
def clod(big):
    d=rs.uniform(.015,.05)*(1+big); lo=rs.uniform(90,500); return norm(causal(nz(d),lo,lo*rs.uniform(4,12)))*env(d,.001,rs.uniform(50,130)/(1+big))
def phone(y,f=140,g=.5):
    """less of the lowest octaves, which a phone cannot play and which would only eat the headroom"""
    return y-g*causal(y,0,f,1)
def rain_of_dirt(d,t0,peak,n,fade=1.6):
    """clods and stones coming down: many at first after the peak, then fewer and fewer"""
    y=np.zeros(int(d*R))
    for i in range(n):
        s=t0+rs.gamma(2.2,(peak-t0)/1.2) if peak>t0 else t0+rs.exponential(.3)
        if s>d-.1: continue
        g=rs.lognormal(-1.6,.7)*np.exp(-max(s-peak,0)*fade)
        x=clod(rs.rand()<.08) if rs.rand()<.82 else click(rs.uniform(700,2600),rs.uniform(.008,.025))*.45   # stones, wood
        i0=int(s*R); m=min(len(x),len(y)-i0); y[i0:i0+m]+=x[:m]*g
    hs=filt(nz(d),900,7000)*np.clip((t(d)-t0)/.25,0,1)*np.exp(-np.maximum(t(d)-peak,0)*(fade+.6))
    return norm(y+norm(hs)*np.abs(y).max()*.16)

def art_hit(k):
    L=3.8
    crack=norm(causal(real('N_28',k,1.0,.5),500)+causal(real('W_27',k,.8,.5),900)*.8+at(.5,(0,norm(nz(.02))*env(.02,.0002,240),.9)))
    body=norm(causal(real('N_28',k+1,.34,2.2),22,700)*1.0+causal(real('W_28',k,.45,2.2),25,1400)*.7)
    sub=sweep(95-6*k,27,6,2.0)*env(2.0,.004,2.4)
    blast=norm(causal(nz(1.6),35,1600))*env(1.6,.002,4.2)
    roll=norm(filt(nz(L),25,240))*env(L,.08,1.1)*(1+.5*np.interp(t(L),np.linspace(0,L,24),rs.randn(24)))
    hit=np.tanh(at(L,(0,body,1.0),(0,sub,.8),(0,blast,1.0),(0,norm(causal(nz(1.2),250,3200))*env(1.2,.001,6.5),.75))*1.2)
    y=at(L,(0,crack,1.8),(.004,hit,.9),(.05,roll,.22),(.12,rain_of_dirt(L-.12,.1,.75,420,1.5),.55),
         (.09,norm(causal(real('N_23',k,.55,1.8),40,900)),.3))
    for i in range(7): s=rs.uniform(.25,1.6); y+=at(L,(s,click(rs.uniform(1500,5200),rs.uniform(.03,.12),4),rs.uniform(.03,.1)))  # splinters ringing
    return phone(y)*np.clip((L-t(L))/.8,0,1)
def art_far(k):
    L=3.6
    b=norm(causal(real('N_23',k,.3,2.6),22,330,2))+norm(causal(real('N_23',k,.5,2.6),180,800,2))*.8; s=sweep(62,28,4,1.8)*env(1.8,.03,2.6); r=norm(filt(nz(L),24,190))*env(L,.18,1.15)*(1+.6*np.interp(t(L),np.linspace(0,L,20),rs.randn(20)))
    y=at(L,(0,b,1.),(0,s,.7),(.06,r,.6),(.34+.1*k,norm(causal(real('W_22',k,.34,2.4),30,420)),.4))
    return phone(causal(verb(y,1.6,.5,60,900)[:int(L*R)],45,800),110,.4)*np.clip((L-t(L))/1.,0,1)
def frag(k):
    L=2.0
    crack=norm(causal(real('N_28',k+1,1.18,.35),700)+causal(real('W_29',k,1.1,.35),1200)*.7+at(.35,(0,norm(nz(.012))*env(.012,.0001,330),1.1)))
    body=norm(causal(real('N_30',k,.62,1.2),45,2400)); sub=sweep(150-10*k,45,14,.6)*env(.6,.002,8)
    blast=norm(causal(nz(.7),120,5000))*env(.7,.001,11)
    y=at(L,(0,crack,1.2),(.002,np.tanh(at(1.3,(0,body,1.1),(0,sub,.9),(0,blast,.9))*1.5),1.),(.16,rain_of_dirt(L-.16,.08,.3,140,3.),.22))
    for i in range(10): y+=at(L,(rs.uniform(.01,.25),click(rs.uniform(2500,7500),rs.uniform(.015,.05),4),rs.uniform(.05,.16)))
    return phone(verb(y,.9,.2,100,2800))[:int(L*R)]*np.clip((L-t(L))/.5,0,1)
def battery(k):
    """own or enemy guns far behind: two to four dull reports, rolling over the land"""
    L=(2.6,2.9,2.4)[k]; on=((.05,.42,.93),(.05,.3,.78,1.25),(.05,.55))[k]; y=np.zeros(int(L*R))
    for i,s in enumerate(on):
        g=rs.uniform(.65,1.); b=norm(causal(real('N_23',k+i,.36+.03*rs.rand(),1.8),28,430))+norm(causal(real('N_23',k+i,.62,1.8),200,1000))*.75; p=sweep(78,34,9,.8)*env(.8,.008,5.5)
        y+=at(L,(s,b,g),(s,p,.8*g),(s+rs.uniform(.16,.3),norm(causal(real('W_23',k+i,.4,1.8),40,300)),.3*g))
    y=y+norm(filt(nz(L),25,150))*np.interp(t(L),[0,.3,1.2,L],[0,.12,.1,0])
    return phone(causal(verb(y,1.3,.45,60,800)[:int(L*R)],40,1000),110,.4)*np.clip((L-t(L))/.7,0,1)
W_LEN=1.9
def whistle(k):
    """incoming heavy shell: the tone falls and grows, the air roars; the last sample is the impact"""
    L=W_LEN; T=t(L); u=T/L
    f0,f1=((1900,560),(2250,640),(1600,480))[k]
    f=f1+(f0-f1)*(1-u**1.7)+f0*.012*np.sin(2*np.pi*(9+2*k)*T)+f0*.006*np.interp(T,np.linspace(0,L,50),rs.randn(50))
    ph=2*np.pi*np.cumsum(f)/R; tone=np.sin(ph)+.28*np.sin(2.01*ph)+.1*np.sin(3.03*ph)
    n=nz(L); band=sosfiltfilt(butter(2,90,'low',fs=R,output='sos'),n); n2=sosfiltfilt(butter(2,90,'low',fs=R,output='sos'),nz(L))
    hiss=norm(band*np.cos(ph)-n2*np.sin(ph))   # noise in a narrow band around the falling tone
    amp=(.05+.95*u**2.6)*np.minimum(1,T/.25)
    air=norm(filt(nz(L),250,3200))*u**5; rumble=norm(filt(nz(L),40,220))*u**7
    return (tone*.45+hiss*.8)*amp+air*.75+rumble*.6
def dirt():
    L=2.4; return rain_of_dirt(L,0.,.35,330,1.7)*np.clip((L-t(L))/.5,0,1)
# ---------------------------------------------------------------- bullets
def crack(k):
    """supersonic bullet at the ear: the N wave of the pressure jump, a tail of torn air, the ground answering"""
    L=.3; n=int(R*(.00038+.00009*k)); N=np.concatenate([np.linspace(0,1,4),np.linspace(1,-1,n),np.linspace(-1,0,6)])
    tail=norm(causal(nz(.05),2200,12000))*env(.05,.0002,130+12*k)
    y=at(L,(.002,N,1.7),(.002,tail,.75),(.004,norm(causal(real('X_39',k,1.5,.08),1500)),.5),(.011+.004*k,N,.3),
         (.02+.006*rs.rand(),tail,.22),(.012,norm(causal(nz(.22),500,3500))*env(.22,.006,22),.2))
    return y
def whizz(k):
    """near miss: air whirring past, pitch falling"""
    L=(.42,.5,.36)[k]; T=t(L); c=L*.42; f=(1500,1150,1900)[k]*(1-.38*np.tanh((T-c)/.045))
    ph=2*np.pi*np.cumsum(f)/R; a=1/(1+((T-c)/.055)**2)
    n=sosfiltfilt(butter(2,170,'low',fs=R,output='sos'),nz(L)); n2=sosfiltfilt(butter(2,170,'low',fs=R,output='sos'),nz(L))
    hiss=norm(n*np.cos(ph)-n2*np.sin(ph)); buzz=np.sin(ph+1.2*np.sin(2*np.pi*(95+20*k)*T))
    return (hiss*.9+buzz*.35+norm(causal(nz(L),2500,9000))*.25)*a*np.minimum(1,T/.02)*np.clip((L-T)/.08,0,1)
def ric(k):
    L=(.75,.95,.62)[k]; T=t(L); f0,f1=((4200,1700),(3100,1200),(5200,2300))[k]
    f=(f1+(f0-f1)*np.exp(-T*(4+k)))*(1+.04*np.sin(2*np.pi*(27+9*k)*T)*np.exp(-T*2))
    ph=2*np.pi*np.cumsum(f)/R; tone=(np.sin(ph)+.25*np.sin(2.02*ph))*(.75+.25*np.sin(2*np.pi*(41+7*k)*T))
    n=sosfiltfilt(butter(2,120,'low',fs=R,output='sos'),nz(L)); tone=tone+norm(n*np.cos(ph))*.5
    y=tone*np.minimum(1,T/.008)*np.exp(-T*(3.6+k*.3))*.6
    hit=norm(causal(nz(.05),900,9000))*env(.05,.0002,110)+click(1100+400*k,.05)*.6
    return verb(y+at(L,(0,hit,1.)),.4,.14,300,6000)[:int(L*R)]*np.clip((L-T)/.15,0,1)
# ---------------------------------------------------------------- designator, radio, whistle, flag
def des_on():
    T=t(.8); chirp=np.sin(2*np.pi*np.cumsum(600+1500*np.clip(T/.35,0,1))/R)*np.clip(T/.03,0,1)*np.clip((.42-T)/.12,0,1)
    return at(.8,(0,click(1800,.04),.9),(.06,chirp,.3),(.08,norm(causal(nz(.5),3000,9000))*env(.5,.15,6),.05),(.5,pip(1760,.07),.55),(.6,pip(2350,.1),.55))
def des_lock(): return at(.55,(0,click(2600,.02),.35),(.02,pip(1980,.07),1.),(.12,pip(1980,.07),1.),(.22,pip(2640,.22,.01),1.))
def des_tone():
    L=1.0; T=t(L); a=.55+.45*np.clip(np.sin(2*np.pi*4*T)*3,-1,1)   # whole cycles in one second: loops without a seam
    return (np.sin(2*np.pi*1180*T)+.12*np.sin(2*np.pi*2360*T)+.05*np.sin(2*np.pi*590*T))*a
def radio_click():
    sq=norm(causal(nz(.09),900,3400,3))*env(.09,.002,14)*np.clip((.09-t(.09))/.02,0,1)
    return at(.18,(0,click(1500,.012),.8),(.008,sq,.75),(.105,click(900,.014),.5))
def whistle_attack():
    """pea whistle of the officer: two blasts, the second one long"""
    def blast(d,f):
        T=t(d); pea=np.sin(2*np.pi*np.cumsum(38+9*np.clip(T*3,0,1)+2*np.interp(T,np.linspace(0,d,12),rs.randn(12)))/R)
        fr=f*(1+.022*pea)*(1-.05*np.exp(-T*30)); ph=2*np.pi*np.cumsum(fr)/R
        x=np.sin(ph)+.8*np.sin(ph*1.107)+.22*np.sin(2*ph)+.12*np.sin(3*ph)
        x*=1+.35*pea; x+=norm(causal(nz(d),2000,6000))*.5
        return x*np.clip(T/.025,0,1)*np.clip((d-T)/.06,0,1)
    y=at(1.75,(0,blast(.42,2750),.9),(.55,blast(1.0,2800),1.))
    return verb(y,.9,.18,500,5000)[:int(2.0*R)]
def flag():
    """rope running through a pulley on a mast, the cloth taking the wind, the snap hook on the pole"""
    L=2.2; y=np.zeros(int(L*R))
    for i,s in enumerate((.08,.52,.98,1.43)):   # four pulls
        d=.33; T=t(d); h=np.hanning(len(T))
        rope=norm(causal(nz(d),600,3800))*h*(1+.6*np.sign(np.sin(2*np.pi*55*T)))
        f=950+90*i+260*h+40*np.sin(2*np.pi*13*T); ph=2*np.pi*np.cumsum(f)/R
        sq=(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*h**2*(.55+.45*np.sin(2*np.pi*31*T))
        y+=at(L,(s,rope,.42),(s+.03,sq,.24),(s+d-.04,click(520,.05),.35))
        for j in range(4): y+=at(L,(s+rs.uniform(0,.3),click(rs.uniform(1700,2600),.015),rs.uniform(.03,.1)))
    cloth=norm(causal(nz(L),120,1700))*np.interp(t(L),[0,.9,1.5,L],[0,.12,.7,.5])*np.clip(np.sin(2*np.pi*(5.5*t(L)+1.2*np.sin(2*np.pi*.8*t(L)))),0,1)**2
    y+=cloth*.8+at(L,(1.86,click(2900,.12,4),.3),(1.97,click(2400,.09,4),.2))
    return y*np.clip((L-t(L))/.2,0,1)
# ---------------------------------------------------------------- footsteps
def bubble(f,d): T=t(d); return np.sin(2*np.pi*np.cumsum(f*(1+2.2*T/d))/R)*np.hanning(len(T))
def step_mud(k):
    L=.45; wet=norm(causal(nz(.16),250,2600))*env(.16,.018,26); suck=norm(causal(nz(.17),500,1500+200*k))*np.hanning(int(.17*R))**2
    th=sweep(105+8*k,48,25,.18)*env(.18,.006,30)
    y=at(L,(0,th,.9),(.004,norm(causal(nz(.12),60,500))*env(.12,.004,34),.8),(.015,wet,.6),(.2+.02*rs.rand(),suck,.3))
    for i in range(14): y+=at(L,(rs.uniform(.02,.33),bubble(rs.uniform(220,950),rs.uniform(.008,.028)),rs.uniform(.04,.2)))
    return y
def step_leaf(k):
    L=.36; y=at(L,(0,sweep(85,50,25,.14)*env(.14,.005,36),.6),(0,norm(causal(nz(.14),100,900))*env(.14,.006,30),.5),
                (.005,norm(causal(nz(.22),1400,8000))*env(.22,.02,20),.3))
    for i in range(60):
        d=rs.uniform(.002,.009); y+=at(L,(rs.beta(1.4,3.5)*.24,norm(causal(nz(d),rs.uniform(1200,3000),9500))*env(d,.0002,3/d),rs.lognormal(-2.,.6)))
    if k%2==0: y+=at(L,(.03+.02*k,norm(causal(nz(.02),700,5000))*env(.02,.0003,190)+click(1500,.02)*.3,.45))   # a twig
    return y
# ---------------------------------------------------------------- loops (made circular from the start)
def cverb(x,d,mix,lo,hi):
    h=ir(d,5/d,lo,hi); n=len(x); h=np.pad(h,(0,n-len(h))); w=np.fft.irfft(np.fft.rfft(x)*np.fft.rfft(h),n); return x+norm(w)*mix*np.abs(x).max()
def slow(L,cycles=(1,2,3,5,7)):
    """slow random swell with whole cycles over the loop, 0..1"""
    T=t(L); y=sum(np.sin(2*np.pi*(c*T/L+rs.rand()))/(1+.3*i) for i,c in enumerate(cycles)); return (y-y.min())/(y.max()-y.min())
def game(n):
    w=wave.open(f'{REAL}/{n}.wav'); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float).reshape(-1,w.getnchannels()).mean(1); w.close(); return norm(x)
def war_far():
    L=26.; bed=norm(filt(nz(L),24,120))*(.55+.45*slow(L))+norm(filt(nz(L),120,420))*.14*slow(L,(2,3,4)); y=bed*.075
    for i,s in enumerate(np.linspace(.6,L-1.,17)):   # guns and impacts beyond the hills
        s+=rs.uniform(-.9,.9); x=norm(causal(real('N_23' if i%3 else 'N_28',i,rs.uniform(.26,.42),2.6),22,rs.uniform(150,330)))
        p=sweep(rs.uniform(50,75),28,5,1.4)*env(1.4,.03,3.)
        g=rs.uniform(.25,1.); circ(y,s,x,g*.6); circ(y,s,p,g*.25); circ(y,s,norm(causal(real('N_23' if i%3 else 'N_28',i,.6,1.6),180,700)),g*.5)
    mg=causal(game('mg_f'),150,1300); rf=causal(game('rifle_f'),150,1500); ak=causal(game('ak_f'),150,1200)
    for s,n,dt,g in ((2.3,7,.092,.17),(7.9,4,.1,.1),(11.4,11,.092,.13),(17.8,5,.105,.18),(22.6,9,.092,.09)):
        for j in range(n): circ(y,s+j*dt+rs.uniform(-.006,.006),mg,g*rs.uniform(.8,1.15))
    for s in (1.1,4.8,5.3,9.6,13.9,14.25,16.1,19.7,21.2,24.4,25.1): circ(y,s,rf if rs.rand()<.5 else ak,rs.uniform(.05,.16))
    return filt(cverb(y,2.4,.45,40,700),22,1900)
def chirp(f0,f1,d,trill=0): T=t(d); f=np.linspace(f0,f1,len(T))+trill*np.sin(2*np.pi*34*T); return np.sin(2*np.pi*np.cumsum(f)/R)*np.hanning(len(T))**1.3
def forest():
    L=28.; a=slow(L,(1,2,3,5)); b=slow(L,(2,3,5,8)); c=slow(L,(3,4,7,11))
    y=norm(filt(nz(L),60,420))*(.25+.75*a)*.55+norm(filt(nz(L),350,1500))*(.15+.85*a*b)*.38+norm(filt(nz(L),1800,6500))*(.08+.92*(a*.6+b*.4)**2)*(.7+.3*c)*.2
    birds=np.zeros(int(L*R))
    for s,kind,g in ((3.1,0,1.),(7.4,1,.55),(12.2,0,.6),(16.9,2,.8),(21.5,1,.4),(24.8,0,.45)):
        if kind==0:
            for j in range(3): circ(birds,s+j*.19,chirp(4300-200*j,3500-200*j,.11),g)
        elif kind==1:
            circ(birds,s,chirp(3100,3150,.22,350),g); circ(birds,s+.34,chirp(2600,2500,.28,250),g*.8)
        else:
            for j in range(6): circ(birds,s+j*.13,chirp(5200,4600,.06),g*(.9-.08*j))
    for s in (9.3,19.1):   # a wood creaking
        T=t(.5); cr=norm(causal(np.sign(np.sin(2*np.pi*np.cumsum(38+25*T)/R)),300,1400))*np.hanning(len(T)); circ(y,s,cr,.06)
    birds=cverb(birds,1.6,1.4,900,6000)
    return y+norm(birds)*.16
def town_fire():
    L=22.; a=slow(L,(2,3,5,9)); y=norm(filt(nz(L),40,260))*(.55+.45*a)*.34+norm(filt(nz(L),300,1400))*(.3+.7*slow(L,(7,11,17,23)))*.12+norm(filt(nz(L),2500,9000))*.02*(.5+a)
    for i in range(int(L*26)):   # crackle
        d=rs.uniform(.0015,.012); x=norm(causal(nz(d),rs.uniform(600,2500),rs.uniform(5000,11000)))*env(d,.0002,3.5/d)
        circ(y,rs.uniform(0,L),x,min(rs.lognormal(-2.7,.9),.6))
    for i in range(34):   # pops of burning beams
        circ(y,rs.uniform(0,L),norm(causal(nz(.03),250,3000))*env(.03,.0003,150)+click(rs.uniform(500,1300),.03)*.4,rs.uniform(.18,.6))
    for i in range(3): circ(y,rs.uniform(0,L),norm(causal(nz(1.2),200,3000))*env(1.2,.3,4),.1)   # embers slipping
    return y

for k,n in enumerate(('','1','2')):
    write('art_hit'+n,art_hit(k),.99,1.25,fin=.0005,fout=.2)
    write('art_fire_f'+n,battery(k),.78,1.4,fout=.25)
    write('art_whistle'+n,whistle(k),.82,1.2,fin=.02,fout=.003)
    write(f'whizz{k}',whizz(k),.6,1.2,fout=.01); write(f'ric{k}',ric(k),.62,1.3,fin=.0003,fout=.05)
for k,n in enumerate(('','1')):
    write('art_hit_f'+n,art_far(k),.6,1.5,fin=.005,fout=.3); write('frag'+n,frag(k),.98,1.6,fin=.0005,fout=.15)
write('dirt',dirt(),.6,1.2,fin=.003,fout=.15)
for k in range(4):
    write(f'crack{k}',crack(k),.95,1.8,fin=.0002,fout=.03)
    write(f'step_mud{k}',step_mud(k),.42,1.4,fout=.03); write(f'step_leaf{k}',step_leaf(k),.4,1.3,fout=.03)
write('des_on',des_on(),.4,1.1); write('des_lock',des_lock(),.42,1.1,fout=.01); write('des_tone',des_tone(),.12,.6,fin=0,fout=0)
write('radio_click',radio_click(),.45,1.3,fout=.005)
write('whistle_attack',whistle_attack(),.8,1.4,fout=.08)
write('flag',flag(),.5,1.3,fin=.005,fout=.05)
write('war_far',war_far(),.62,1.5,fin=0,fout=0)
write('forest',forest(),.42,1.2,fin=0,fout=0)
write('town_fire',town_fire(),.55,1.3,fin=0,fout=0)
