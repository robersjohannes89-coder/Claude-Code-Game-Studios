# PROTOTYPE - NOT FOR PRODUCTION
"""Soldiers for the war zone from the same MakeHuman figure as tools/humans.py. usage: soldiers.py <makehuman data> <asset base> <tex dir> <out assets dir> [names]
Writes people/<name>.glb, <name>_suit(.jpg/_n.jpg), <name>_kit(.jpg/_n.jpg), skin_<name>.jpg, boots.jpg and people/meta_soldiers.json."""
import sys
from humans import *
from wearkit import *
NAMES_=sys.argv[5:] or ['soldat_a','soldat_b','offizier','kamerad']
hcloth=cloth # the fitted clothes of humans.py; cloth() below is a painter
KI={nm(b):i for i,b in enumerate(KEEP)}; ONE=lambda b:np.eye(len(KEEP))[KI[b]]
GY=-.818
def rad(*a): return np.radians(np.array(a,float))
def ang(a,b,n): return np.radians(np.linspace(a,b,n))

class Wrap:
    """a surface around a line from a to b, seen as height t and angle; place(ang,t) gives a flat piece of it for pads"""
    def __init__(s,m,a,b,e1,e2,n=60,lift=0.,sm=2.,smt=1.5,hull=True,phi=(-225,225),still=0.):
        a=np.asarray(a,float);b=np.asarray(b,float); s.a=a;s.L=np.linalg.norm(b-a);s.ax=(b-a)/s.L; s.ph=np.radians(np.linspace(*phi,181)); s.t=np.linspace(0,s.L,n); R=[];last=None
        for t in s.t:
            try: r,s.d=scan(m,a+s.ax*t,e1,e2,s.ph,hull=hull,sm=sm); last=r
            except ValueError: r=last
            R.append(r)
        R=np.array([next(r for r in R if r is not None) if r is None else r for r in R]); R=gaussian_filter1d(R,smt,axis=0,mode='nearest')
        if still: q=gaussian_filter1d(R,still,axis=0,mode='nearest'); R=np.maximum(R,q)*.5+q*.5
        s.R=R+lift; s.P=s.a+s.ax*s.t[:,None,None]+s.d[None]*s.R[...,None]; s.S=np.concatenate([np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(s.P,axis=1),axis=2),1)],1)
        g=np.gradient(s.P,axis=0); h=np.gradient(s.P,axis=1); s.Nn=unit(np.cross(h,g)); s.Nn*=np.sign((s.Nn*s.d[None]).sum(-1,keepdims=True))
    def at(s,p,t):
        y=np.clip(np.asarray(t,float)/s.L*(len(s.t)-1),0,len(s.t)-1); x=(np.asarray(p,float)-s.ph[0])/(s.ph[1]-s.ph[0]); q=np.array([y,x]); f=lambda A:np.stack([map_coordinates(A[...,k],q,order=1,mode='nearest') for k in range(3)],-1); return f(s.P),unit(f(s.Nn))
    def place(s,deg,t0,turn=0.):
        p0=np.radians(deg); c,k=np.cos(np.radians(turn)),np.sin(np.radians(turn))
        def f(x,y):
            x,y=np.atleast_1d(x)*c-np.atleast_1d(y)*k,np.atleast_1d(x)*k+np.atleast_1d(y)*c; t=t0+y; i=np.clip(t/s.L*(len(s.t)-1),0,len(s.t)-1.001); o=np.empty(len(t))
            for j,(q,xx) in enumerate(zip(i,x)): a=int(q); r=s.S[a]*(1-q+a)+s.S[a+1]*(q-a); o[j]=np.interp(np.interp(p0,s.ph,r)+xx,r,s.ph)
            return s.at(o,t)
        return f
def flat(o,n,up=(0,1,0)):
    o=np.asarray(o,float); n=unit(np.asarray(n,float)); r=unit(np.cross(up,n)); u=np.cross(n,r); return lambda x,y:(o+np.outer(x,r)+np.outer(y,u),np.tile(n,(len(np.atleast_1d(x)),1)))
def rr(w,h,r,n=3,taper=0.,c=(0,0),mid=0):
    """rounded rectangle, counter-clockwise"""
    o=[]; r=min(r,w*.49,h*.49)
    for sx,sy,a in((1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)):
        for k in range(n+1): t=np.radians(a+90*k/n); o.append([sx*(w/2-r)+r*np.cos(t),sy*(h/2-r)+r*np.sin(t)])
    o=np.array(o); 
    if mid:
        q=[]
        for i in range(len(o)):
            a,b=o[i],o[(i+1)%len(o)]; m=max(1,int(np.linalg.norm(b-a)/mid)); q+=[a+(b-a)*k/m for k in range(m)]
        o=np.array(q)
    o[:,0]*=1+taper*o[:,1]/h; return o+np.array(c)
def cushion(d,b=None,ins=.0): b=min(d*.45,.012) if b is None else b; return [(-.0015,-.004),(0,0),(ins,d-b),(ins+b*.30,d-b*.30),(ins+b,d)]

# ---------------------------------------------------------------- painting: every painter gives colour and height of its chart
Z=Noise(5)
def shade(c,X): return np.broadcast_to(np.array(c,float),X.shape+(3,)).copy()
def line(d,w): return np.exp(-(d/w)**2) # d: distance
def stitch(col,h,d,along,w=.0011,depth=.0010):
    """a sewn seam: a furrow with a row of dashes in it"""
    l=line(d,w); dash=.5+.5*np.sign(np.sin(along*2*np.pi/.0052)); col*= (1-.30*l*(.55+.45*dash))[...,None]; h-=depth*l; return col,h
def webbing(c,rib=.0022):
    def f(X,Y,P,ch):
        w=ch.h; y=Y; col=shade(c,X); e=np.minimum(y-.004,w-.004-y); h=.0004*np.sin(X*2*np.pi/rib)*(e>0)+.0005*sst(0,.003,e); col*=(1+.05*np.sin(X*2*np.pi/rib))[...,None]; return stitch(col,h,e-.0035,X)
    return f
def cloth(c=None,seams=(),fold=.0012,fs=.05):
    """plain or camouflaged cloth (c=None) with soft folds; seams: functions of X,Y giving the distance"""
    def f(X,Y,P,ch):
        col=CAMO(P) if c is None else shade(c,X); h=fold*Z(P,fs,1,3,(1,1.6,1))
        for s in seams: col,h=stitch(col,h,s(X,Y),X+Y)
        return col,h
    return f
def molle(c,y0,y1,x0=None,x1=None,camo_=False,extra=None):
    def f(X,Y,P,ch):
        col=CAMO(P) if camo_ else shade(c,X); lo,hi=ch.box; h=.0008*Z(P,.06,2,2); d=np.minimum(np.minimum(X-lo[0],hi[0]-X),np.minimum(Y-lo[1],hi[1]-Y)); col,h=stitch(col,h,d-.008,X+Y)
        a=x0 if x0 is not None else lo[0]+.02; b=x1 if x1 is not None else hi[0]-.02
        r=(Y-y0)%.038; on=(Y>y0)&(Y<y1)&(X>a)&(X<b); s=on*sst(0,.0015,r)*sst(.0255,.024,r); tack=line((X-a+.019)%.038-.019,.0012)*s; h+=.0016*s-.0014*tack; col*=(1+.07*s-.28*tack-.35*on*line(r-.0265,.0018))[...,None]
        if extra: col,h=extra(X,Y,P,col,h)
        return col,h
    return f
def pocket(c,flap=.42,buckle=True,camo_=False,rows=False):
    def f(X,Y,P,ch):
        lo,hi=ch.box; w,h_=hi-lo; col=CAMO(P) if camo_ else shade(c,X); col*=(1+.05*np.sin(lo[0]*40))[...,None] if not camo_ else 1; h=.0010*Z(P,.035,1,3)
        d=np.minimum(np.minimum(X-lo[0],hi[0]-X),np.minimum(Y-lo[1],hi[1]-Y)); col,h=stitch(col,h,d-.004,X+Y)
        yf=hi[1]-flap*h_; x=(X-(lo[0]+hi[0])/2)/(w/2); yf=yf-.006*(1-np.clip(np.abs(x),0,1)**4)
        if flap: on=sst(-.0006,.0006,Y-yf); h+=.0022*on; col*=(1+.05*on-.42*line(np.minimum(Y-yf,0),.0032)*(Y<yf))[...,None]; col,h=stitch(col,h,Y-yf-.0045,X)
        if rows: r=(Y-lo[1]-.012)%.038; s=sst(0,.0015,r)*sst(.0255,.024,r)*(Y<yf-.006); h+=.0014*s; col*=(1+.06*s-.3*line(r-.0265,.0016)*(Y<yf-.006))[...,None]
        if buckle:
            s=sst(.0127,.0117,np.abs(X-(lo[0]+hi[0])/2))*(Y<yf+.022)*(Y>lo[1]+.1*h_); h+=.0016*s; col*=(1-.13*s+.05*s*np.sin(Y*2*np.pi/.0025))[...,None]
            k=(np.abs(X-(lo[0]+hi[0])/2)<.0135)&(np.abs(Y-yf+.012)<.0115); h+=.0030*gaussian_filter(k*1.,1); col=np.where(k[...,None],np.array([.10,.10,.10])*(1+.6*np.abs((Y-yf+.012)/.0115))[...,None],col)
        return col,h
    return f
def hard(c,fn=None,grain=.06):
    def f(X,Y,P,ch):
        col=shade(c,X)*(1+grain*Z(P,.008,1,2))[...,None]; h=np.zeros_like(X)
        if fn: col,h=fn(X,Y,P,ch,col,h)
        return col,h
    return f

def finish(kit,size,scene,mud=1.,seed=1):
    p,i,uv,w=kit.arrays(); A=raster(p,uv,i,size); ok=~np.isnan(A[...,0]); A6=spread(np.nan_to_num(A),ok); P=A6[...,:3].astype(float); N=unit(A6[...,3:].astype(float)); col=np.full((size,size,3),.2); nm_=np.zeros((size,size,3)); nm_[...,2]=1; hh=np.zeros((size,size)); edge=np.zeros((size,size))
    for c in kit.charts:
        x,y,k,pw,ph=c.rect; x-=5;y-=5; sl=np.s_[y:y+ph,x:x+pw]; X,Y=np.meshgrid((np.arange(pw)+.5-5)/k,c.h-(np.arange(ph)+.5-5)/k)
        if hasattr(c,'org'): X=X+c.org[0]; Y=Y+c.org[1]
        a,h=c.paint(X,Y,P[sl],c); h=gaussian_filter(h,.5); col[sl]=a; nm_[sl]=nrm(h,k); edge[sl]=np.clip((h-gaussian_filter(h,3))*k*1.2,-1,1)
    ao=occl(A,scene); return grime(col,P,N,ao,edge,mud),nm_,P,N
def grime(col,P,N,ao,edge,mud=1.):
    """what weeks outdoors do: faded where the sun hits, dusty on top, rubbed edges, earth from below, grease"""
    col=col*(1+.10*Z(P,.22,0,2))[...,None]*(1+.03*Z(P,.0045,2,2))[...,None]; up=np.clip(N[...,1],0,1); g=col.mean(-1,keepdims=True)
    col=col+(g*1.12+.02-col)*(.22*up)[...,None]; col=col*(1+.30*np.clip(edge,-.8,1))[...,None]
    y=P[...,1]-GY; n=Z(P,.07,3,3); low=np.exp(-np.clip(y-.03,0,9)/.17); kn=np.exp(-((y-.50)/.085)**2)*np.clip(N[...,2]*1.3,0,1)*.7; el=np.exp(-(((np.abs(P[...,0])-.36)/.05)**2+((P[...,1]-.39)/.07)**2))*.6; st=.35*sst(1.0,1.9,n)
    m=np.clip((low*1.15+kn+el)*sst(-1.2,1.1,n)+st,0,.85)*mud; earth=np.array([.34,.29,.225])*(1+.12*Z(P,.03,1,2))[...,None]
    col=col*(1-m[...,None])+earth*m[...,None]; return np.clip(col*(.26+.74*np.clip(ao,0,1)**.9)[...,None],0,1)
def save(a,path,size=None,q=88):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); im=im.resize((size,size),Image.LANCZOS) if size else im; im.save(path,quality=q,subsampling=0 if '_n' in path else 1)

# ---------------------------------------------------------------- the figure
def figure(muscle,face,weight='average'):
    v=BV.copy()
    for k,w in face.items(): target(v,k+'-male-young' if k!='old' else 'caucasian-male-old',w)
    target(v,f'universal-male-young-{muscle}muscle-{weight}weight'); return curl(v,(45,50,35))
class Who: pass
def dress_up(name,suit,muscle='average',face={'caucasian':1.},weight='average',sleeve=None,blouse=True):
    s=Who(); s.name=name; v=figure(muscle,face,weight); s.v=v; s.m=v*.1; d=f'{AS}/clothes/{suit}'; V,U,F=load_obj(f'{d}/{suit}.obj'); p,rw,s.dele=fit(v,f'{d}/{suit}.mhclo'); s.sp=p*.1; s.su=np.stack([U[:,0],1-U[:,1]],1); s.sf=np.concatenate(list(F.values())); s.sw=rw/np.maximum(rw.sum(1,keepdims=True),1e-6)
    s.H={nm(b):q*.1 for b,q in heads(v).items() if b in KEEP}; s.f=BF['body']; s.t=BF['helper-tights'][:,:,0]; s.kit=Kit(); s.eye=s.m[BF['helper-l-eye'][:,:,0]].mean((0,1)); fv=np.unique(s.f[:,:,0]); s.fv=fv; s.earz=.045; s.nose=s.m[s.f[:,:,0][(RW[s.f[:,:,0]][:,:,KI['head']]>.9).all(1)]].reshape(-1,3)[:,2].max()
    if blouse: # trousers end in a gathered roll over the boot
        for S in'LR':
            k,f=s.H['loleg_'+S],s.H['foot_'+S]; q=s.sp; i=(q[:,1]<-.47)&((q[:,0]>0)==(S=='L')); y=q[i,1]; hem=y.min(); t=np.clip((y-hem)/(-.47-hem),0,1); u=(y-k[1])/(f[1]-k[1]); c=k+(f-k)*u[:,None]; r=q[i]-c; r[:,1]=0; l=np.linalg.norm(r,axis=1); yn=-.610+(.14)*t**1.15; un=(yn-k[1])/(f[1]-k[1]); cn=k+(f-k)*un[:,None]; leg=.052+.014*sst(-.62,-.47,yn)
            l2=np.maximum(l*.55+.45*leg,leg)*t+leg*(1-t)+.022*np.sin(np.pi*np.clip(t*1.15,0,1))**.7+.0035*np.sin(np.arctan2(r[:,0],r[:,2])*9+S.count('L')*2)*np.sin(np.pi*t); s.sp[i]=cn+r/np.maximum(l,1e-6)[:,None]*l2[:,None]
        g=s.sw[:,[KI['foot_L'],KI['foot_R']]].copy(); s.sw[:,[KI['loleg_L'],KI['loleg_R']]]+=g; s.sw[:,[KI['foot_L'],KI['foot_R']]]=0 # the hem stays with the shin when the foot bends
    if sleeve: # rolled up to here (share of the forearm)
        q=s.sp[s.sf[:,:,0]].mean(1); cut=np.zeros(len(q),bool)
        for S in'LR': a,b=s.H['loarm_'+S],s.H['hand_'+S]; t=(q-a)@(b-a)/((b-a)@(b-a)); cut|=(t>sleeve)&(np.abs(q[:,0])>.3)&((q[:,0]>0)==(S=='L'))
        s.sf=s.sf[~cut]
    arm=s.sw[:,[KI[k+'_'+S] for k in('uparm','loarm','hand') for S in'LR']].sum(1); fc=s.sf[:,:,0]; bw=RW/np.maximum(RW.sum(1,keepdims=True),1e-6); s.bw=bw
    barm=bw[:,[KI[k+'_'+S] for k in('uparm','loarm','hand') for S in'LR']+[KI['neck'],KI['head']]].sum(1); snk=s.sw[:,[KI['neck'],KI['head']]].sum(1)
    tf=s.t[(barm[s.t]<.25).all(1)]; s.torso=Mesh(np.concatenate([s.sp,s.m]),np.concatenate([fc[((arm+snk)[fc]<.3).all(1)],tf+len(s.sp)])); s.all=Mesh(np.concatenate([s.sp,s.m]),np.concatenate([fc,s.f[:,:,0]+len(s.sp)]))
    s.head=Mesh(s.m,s.f[:,:,0][((bw[:,KI['head']]+bw[:,KI['neck']])[s.f[:,:,0]]>.6).all(1)])
    s.arm={}
    for S in'LR':
        q=s.sw[:,[KI['uparm_'+S],KI['loarm_'+S]]].sum(1); s.arm[S]=Mesh(s.sp,fc[(q[fc]>.4).all(1)]); q=s.sw[:,[KI['upleg_'+S],KI['loleg_'+S],KI['foot_'+S]]].sum(1); lg=Mesh(s.sp,fc[(q[fc]>.5).all(1)]); s.arm['leg'+S]=lg; q=bw[:,[KI['loleg_'+S],KI['foot_'+S]]].sum(1); s.arm['shin'+S]=Mesh(s.m,s.f[:,:,0][(q[s.f[:,:,0]]>.7).all(1)])
    used=np.unique(fc); s.tree=cKDTree(np.concatenate([s.sp[used],s.m[fv]])); s.tw=np.concatenate([s.sw[used],bw[fv]]); s.used=used
    return s
def near(s,torso=False,rigid=False,bones=None):
    def f(p):
        q=p.mean(0,keepdims=True) if rigid else p; d,i=s.tree.query(q,8); w=1/(d+.004)**2; w=(s.tw[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
        if torso: a=[KI[k+'_'+S] for k in('uparm','loarm','hand','clav') for S in'LR']+[KI['neck'],KI['head']]; w[:,KI['chest']]+=w[:,a].sum(1); w[:,a]=0
        if bones is not None: m=np.zeros(len(KEEP),bool); m[[KI[b] for b in bones]]=True; w=np.where(m,w,0)+1e-6*m
        w=w/w.sum(1,keepdims=True); return np.tile(w,(len(p),1)) if rigid else w
    return f
F_=((0,0,1.),(1.,0,0)) # around a body: front first, then its left

def shaftw(S):
    def f(p): t=sst(-.66,-.755,p[:,1]); w=np.zeros((len(p),len(KEEP))); w[:,KI['foot_'+S]]=t; w[:,KI['loleg_'+S]]=1-t; return w
    return f
def boots(s,c):
    for S in'LR':
        k,f=s.H['loleg_'+S],s.H['foot_'+S]; ys=np.array([-.775,-.755,-.73,-.70,-.665,-.63,-.602,-.598,-.606]); R=[]; ph=ang(-180,180,25)
        for j,y in enumerate(ys): u=(y-k[1])/(f[1]-k[1]); cc=k+(f-k)*u; cc[1]=y; cc[2]+=.0; r,d=scan(s.arm['shin'+S],cc,*F_,ph,sm=1.); r=np.minimum(r,.085); R.append(cc+d*(r+[.010,.0135,.0145,.014,.013,.013,.012,.009,.001][j])[:,None])
        def lace(X,Y,P,ch,S=S):
            col=shade(c,X)*(1+.10*Z(P,.02,1,3))[...,None]; h=.0007*Z(P,.018,2,3); x=X-ch.w/2; t=sst(.021,.018,np.abs(x)); h-=.0016*t; col*=(1-.25*t)[...,None]; col,h=stitch(col,h,np.abs(x)-.027,Y)
            r=.019; a=np.minimum(np.abs((Y-x*.45)%r-r/2),np.abs((Y+x*.45)%r-r/2)); l=line(a,.0021)*(np.abs(x)<.022); h+=.0022*l; col=col*(1-l[...,None])+np.array([.11,.10,.085])*l[...,None]; e=line(np.hypot(np.abs(x)-.0225,(Y%r)-r/2),.0026); h+=.0012*e; col*=(1-.5*e)[...,None]; return col,h
        shoe(s,'shoes02',c) if S=='L' else None; s.kit.grid(R,ph*.055,ys-ys[0]+np.array([0]*7+[.010,.022]),lace,shaftw(S))
def torso(s,still=0.,lift=0.): return Wrap(s.torso,(0,.02,-.02+.045),(0,.66,.0+.045),*F_,n=70,sm=2.,smt=2.,lift=lift,still=still)
def T0(y): return y-.02
def loop(s,m,y,wid,th,paint,a=(-180,180),n=49,tilt=0.,w=None,lift=0.,z=.03,**k): return s.kit.band(m,(0,y,z),(0,np.sin(np.radians(tilt)),np.cos(np.radians(tilt))),(1.,0,0),ang(*a,n),wid,th,paint,w or near(s,torso=True),lift=lift,**k)
def carrier(s,c,tw,front=.150,back=.155,top=.565,bot=.235,plate=.026,rowsF=None):
    """plate carrier: two padded plates, a side band and shoulder straps; returns where the plate fronts are"""
    y=(top+bot)/2; h=top-bot
    for deg,w_ in((0,front),(180,back)):
        o=rr(2*w_,h,.02,3,mid=.035); u=np.clip((o[:,1]-h*.14)/(h*.36),0,1); o[:,0]*=1-.33*u**1.3
        s.kit.pad(o,[(-.006,-.010),(-.002,.004),(.0005,plate*.62),(.005,plate*.9),(.012,plate)],tw.place(deg,T0(y)),molle(c,-h*.42,h*.22 if deg==0 else h*.40,-w_*.80,w_*.80),near(s,torso=True),inner=(.8,.55,.28),dome=.002)
    loop(s,s.torso,.305,.125,.010,molle(c,.012,.125) if False else webrows(c),n=41,w=near(s,torso=True))
    for x in(-.098,.098):
        lift=lambda n:.004+.020*(np.abs(np.linspace(-1,1,n))**3); n=23; s.kit.band(s.torso,(x,.47,.03),(0,0,1.),(0,1.,0),ang(-2,188,n),.052,.010,webbing(np.array(c)*.94),near(s),lift=lift(n),sm=1.2,prof=[(-.026,-.006),(-.0245,.004),(-.019,.010),(0,.0125),(.019,.010),(.0245,.004),(.026,-.006)])
def webrows(c):
    def f(X,Y,P,ch):
        col=shade(c,X); h=.0008*Z(P,.05,2,2); r=(Y-.016)%.038; on=(Y>.012)&(Y<ch.h-.012); q=on*sst(0,.0015,r)*sst(.0255,.024,r); t=line((X+.019)%.038-.019,.0012)*q; h+=.0015*q-.0013*t; col*=(1+.07*q-.28*t-.35*on*line(r-.0265,.0018))[...,None]; return stitch(col,h,np.minimum(Y-.008,ch.h-.008-Y),X)
    return f
def pouch(s,pl,w,h,d,c,flap=.42,buckle=True,weights=None,camo_=False,rows=False,b=None,taper=0.,puff=.004,mid=0,paint=None,dens=1.):
    s.kit.pad(rr(w,h,max(.012,min(d*.45,.012)*1.3,(b or 0)*1.3),3 if (b or 0)>.018 else 2,taper,mid=mid),cushion(d,b),pl,paint or pocket(c,flap,buckle,camo_,rows),weights or near(s,torso=True,rigid=True),dome=puff,dens=dens,inner=(.55,))
def rise(pl,h): # things that sit on a plate
    return lambda x,y:(lambda q:(q[0]+q[1]*h,q[1]))(pl(x,y))
def armband(s,c,wid=.062,t=.42):
    for S in'LR':
        a,b=s.H['uparm_'+S],s.H['loarm_'+S]; ax=unit(b-a); e1=unit(np.cross(ax,(0,0,1.))); e2=np.cross(ax,e1); s.kit.band(s.arm[S],a+(b-a)*t,e1,e2,ang(-180,180,25),wid,.0035,cloth(c,[lambda X,Y:np.minimum(Y-.007,wid+.001-Y)],.0009,.03),near(s),sm=1.,prof=[(-wid/2,-.004),(-wid/2+.001,.0035),(-wid/5,.0045),(wid/5,.0035),(wid/2-.001,.0045),(wid/2,-.004)])
def cuffs(s,sleeve,c=None):
    for S in'LR':
        a,b=s.H['loarm_'+S],s.H['hand_'+S]; ax=unit(b-a); e1=unit(np.cross(ax,(0,0,1.))); e2=np.cross(ax,e1); w=.058
        s.kit.band(s.arm[S],a+(b-a)*(sleeve-.085),e1,e2,ang(-180,180,29),w,.008,cloth(c,[lambda X,Y:Y-.016,lambda X,Y:Y-.034],.0022,.03),near(s),sm=1.6,prof=[(-w/2,-.004),(-w/2+.004,.009),(-.012,.0125),(.0,.0085),(.004,.0125),(w/2-.006,.012),(w/2,.004),(w/2-.004,-.012)])
def knee(s,c):
    for S in'LR':
        k=s.H['loleg_'+S]; g=s.arm['leg'+S]; W=Wrap(g,(k[0]+.01,k[1]-.12,k[2]+.0),(k[0]-.01,k[1]+.12,k[2]-.005),*F_,n=24,sm=3)
        def shell(X,Y,P,ch,col,h): e=np.maximum(np.abs(X)/.046,np.abs(Y)/.062); q=sst(1.0,.93,e); h=h+.003*q-.0014*line(np.abs(Y)-.03,.002)*q; col=col*(.86+.16*q+0*X)[...,None]; return col,h
        s.kit.pad(rr(.128,.165,.035,3,.10,mid=.05),[(-.001,-.006),(0,.004),(.006,.013),(.016,.018)],W.place(0,.125),hard(c,shell),near(s,bones=['loleg_'+S,'upleg_'+S],rigid=True),dome=.008)
        for dy in(.055,-.050): s.kit.band(g,(k[0],k[1]+dy,k[2]),*F_,ang(55,305,15),.026,.002,webbing(np.array(c)*.9),near(s),sm=1.5)
def cargo(s,c=None):
    for S,g in(('L',1),('R',-1)):
        a,b=s.H['upleg_'+S],s.H['loleg_'+S]; W=Wrap(s.arm['leg'+S],b,a,*F_,n=30,sm=3.); pouch(s,W.place(90*g+4*g,.215),.150,.185,.018,c,.30,False,near(s,bones=['upleg_'+S]),camo_=c is None,b=.009,puff=.007,mid=.05,paint=pocket(c,.30,False,c is None))

def helm_shape(s,rim,p=2.25,grow=(.023,.025,.021),flare=.06):
    f=s.f[:,:,0]; hv=s.m[np.unique(f[(s.bw[f][:,:,KI['head']]>.85).all(1)])]; e=s.eye[1]; up=hv[(hv[:,1]>e+.05)]; cz=(up[:,2].max()+up[:,2].min())/2; rx=np.abs(up[:,0]).max()+grow[0]; rz=np.ptp(up[:,2])/2+grow[1]; cy=e+.030; top=hv[:,1].max()+grow[2]; hy=top-cy
    a=np.array([x for x,_ in rim],float); b=np.array([y for _,y in rim],float); s.rim=lambda th:e+np.interp(np.abs(np.degrees(np.arctan2(np.sin(th),np.cos(th)))),a,gaussian_filter1d(b,.01)); s.cz=cz
    def at(th,y,add=0.):
        t=(y-cy)/hy; k=np.where(t>0,np.maximum(1-np.clip(t,0,1)**p,0)**(1/p),1+np.clip(cy-y,0,1)*flare/.05*.55); r=1/np.sqrt((np.sin(th)/(rx+add))**2+(np.cos(th)/(rz+add))**2); return np.stack([np.sin(th)*r*k,y+0*th,cz+np.cos(th)*r*k],-1)
    s.hat=at; s.hattop=top; s.hatcy=cy; return at
def helmet(s,rim,paint,nn=48,liner=(.06,.06,.055),**k):
    at=helm_shape(s,rim,**k); th=ang(-180,180,nn+1); r=gaussian_filter1d(s.rim(th),1.,mode='wrap'); s.rimv=(th,r); cy,top=s.hatcy,s.hattop; R=[];V=[]
    for add,dy in((-.020,.045),(-.0105,.012),(-.0085,.001),(-.004,-.0016),(-.0005,.0005)): R.append(at(th,r+dy,add)); V.append(-.02+.004*len(V))
    for q in np.linspace(0,1,17)[1:]:
        y=np.where(True,cy+(top-cy)*np.sin(np.arcsin(np.clip((r-cy)/(top-cy),-1,1))*(1-q)+np.pi/2*q),0); y=np.where(r<cy,r+(cy-r)*np.minimum(q*4,1)+(q>.25)*(top-cy)*np.sin((q-.25)/.75*np.pi/2),y); R.append(at(th,np.minimum(y,top))); V.append(q*.20)
    R=np.array(R); s.kit.grid(R,th*.11,np.array(V),paint,ONE('head'),dens=1.); m,n=R.shape[:2]; a=(np.arange(4,m-1)[:,None]*n+np.arange(n-1)).reshape(-1); s.helm=Mesh(R.reshape(-1,3),np.concatenate([np.stack([a,a+1,a+n+1],1),np.stack([a,a+n+1,a+n],1)]))
def hidden(s,margin=.022):
    """skull below the helmet"""
    p=s.m; th=np.arctan2(p[:,0],p[:,2]-s.cz); return (p[:,1]>s.rim(th)+margin)&(s.bw[:,KI['head']]>.5)
def hatband(s,y,wid,th,paint,n=41,a=(-180,180),tilt=0.,prof=None): s.kit.band(s.helm,(0,y,s.cz),(0,np.sin(np.radians(tilt)),np.cos(np.radians(tilt))),(1.,0,0),ang(*a,n),wid,th,paint,ONE('head'),sm=.8,sink=.002,prof=prof)
def chin(s,c,back=True):
    e=s.eye; w=near(s,bones=['head'])
    s.kit.band(s.head,(0,e[1]-.02,.075),(1.,0,0),(0,-.985,.17),ang(-14,194,31),.017,.0022,webbing(c),ONE('head'),sm=1.,dens=1.2)
    s.kit.pad(rr(.05,.028,.012,3),cushion(.006),flat(*(lambda q:(q[0][0],q[1][0]))(chinpt(s)),up=(0,1,0)),cloth(np.array(c)*.9),ONE('head'),inner=(.5,),dens=1.2)
def chinpt(s):
    d=np.array([[0,-.985,.17]]); c=np.array([[0,s.eye[1]-.02,.075]]); t=.4-s.head.hit(c+d*.4,-d); return c+d*(t+.001),d
def face_cover(s,lift,sel,paint,box,dens=1.,v=None,uvs=None,f=None,w=None,n=None):
    """a skin-tight piece: part of a mesh pushed out along its normals, unwrapped with the picture coordinates it has, one chart for every island"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    v=s.m if v is None else v; f=s.f if f is None else f; uvs=BU if uvs is None else uvs; w=s.bw if w is None else w; n=smooth_normals(v.astype(np.float32),f[:,:,0].reshape(-1)) if n is None else n; fc=f[sel]; t=fc[:,:,1]; m=len(uvs); _,lab=connected_components(coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(m,m)),directed=False); L=lab[t[:,0]]
    # metres per uv unit, so that all pieces are equally sharp
    a=v[fc[:,:,0]]; b=uvs[t]; A3=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); d1=b[:,1]-b[:,0]; d2=b[:,2]-b[:,0]; A2=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])
    for l in np.unique(L):
        g=L==l
        if A3[g].sum()<1e-5: continue
        k=np.sqrt(A3[g].sum()/max(A2[g].sum(),1e-12))*box; key,inv=np.unique(fc[g].reshape(-1,2),axis=0,return_inverse=True); q=key[:,0]; u=uvs[key[:,1]]*k; u=u-u.min(0); ch=Chart(paint,np.ptp(u[:,0]),np.ptp(u[:,1]),dens); s.kit.add(v[q]+n[q]*(lift[q][:,None] if np.ndim(lift) else lift),inv.reshape(-1),u,ch,w[q])
def shoe(s,name,c,lace=True,sole=(.085,.080,.075)):
    """the fitted shoe as a boot foot, painted together with its shaft"""
    d=f'{AS}/clothes/{name}'; V,U,F=load_obj(f'{d}/{name}.obj'); p,rw,_=fit(s.v,f'{d}/{name}.mhclo'); p=p*.1; F=np.concatenate(list(F.values())); lo=p[:,1].min(); mid=p[p[:,0]>0].mean(0)
    p[:,1]=lo+(p[:,1]-lo)*1.06; s.lo=lo; toe=p[:,2].max()
    def paint(X,Y,P,ch):
        col=shade(c,X)*(1+.10*Z(P,.02,1,3))[...,None]; h=.0008*Z(P,.022,2,3); y=P[...,1]-lo; k=sst(.026,.023,y); col=col*(1-k[...,None])+np.array(sole)*k[...,None]; h+=.0016*k-.0016*k*(np.sin(P[...,2]*2*np.pi/.014)>.5); h-=.0016*line(y-.0265,.0016); col*=(1-.45*line(y-.0265,.0022))[...,None]
        zt=P[...,2]-(toe-.085); a=(1-k); col,h=stitch(col,h,np.where(a>.5,zt+.25*(y-.05),9),P[...,0]); col*=(1-.10*sst(.0,.002,zt)*a)[...,None]
        x=np.abs(np.abs(P[...,0])-abs(mid[0])-.22*(P[...,2]-.05)); on=(P[...,2]>.025)&(P[...,2]<toe-.085)&(y>.055); t=line((P[...,2]+.35*x)%.017-.0085,.0021)*(x<.020)*on; col=col*(1-t[...,None])+np.array([.10,.09,.075])*t[...,None]; h+=.0020*t; return col,h
    face_cover(s,.0,np.ones(len(F),bool),paint,1.,v=p,uvs=U,f=F,w=rw/np.maximum(rw.sum(1,keepdims=True),1e-6)); s.shoev=p
def gloves(s,c,leather,tips=True):
    f=s.f[:,:,0]
    for S in'LR':
        a,b=s.H['loarm_'+S],s.H['hand_'+S]; L=np.linalg.norm(b-a); ax=(b-a)/L; t=(s.m-a)@ax/L; sel=(s.bw[f][:,:,KI['hand_'+S]]>.02).all(1)&(t[f]>.93).all(1); sgn=1 if S=='L' else -1
        i3=s.m[f[sel]].reshape(-1,3); c0=b; q=unit(s.knuckle[S]-b); nn_=s.palm[S]
        def paint(X,Y,P,ch,b=b,q=q,nn_=nn_,kn=s.knuckle[S]):
            col=shade(c,X)*(1+.08*Z(P,.012,2,2))[...,None]; h=.0005*Z(P,.012,1,2); l=(P-b)@q; side=(P-b-l[...,None]*q)@nn_; pal=sst(.000,.008,side-.004); col=col*(1-pal[...,None])+np.array(leather)*(1+.12*Z(P,.01,3,2))[...,None]*pal[...,None]
            k=line(np.linalg.norm(P-kn+nn_*.012,axis=-1)-.0,.030)*(side<-.004); h+=.002*k; col*=(1-.35*sst(.35,.55,k))[...,None]; col*=(1-.4*line(l-.004,.0022))[...,None]; return col,h
        face_cover(s,.0022,sel,paint,1.05)
        e1=unit(np.cross(ax,(0,0,1.))); 
        s.kit.band(s.all if False else Mesh(s.m,f[(s.bw[f][:,:,[KI['loarm_'+S],KI['hand_'+S]]].sum(-1)>.8).all(1)]),a+(b-a)*.945,e1,np.cross(ax,e1),ang(-180,180,21),.030,.0062,webbing(np.array(c)*.8),near(s,bones=['loarm_'+S,'hand_'+S]),sm=1.)
def scarf(s,c,y=.665,r=.030,seed=3,z=.02):
    rs=np.random.RandomState(seed); ph=ang(-180,180,41); nr=13; q=np.linspace(0,2*np.pi,nr); R=[]
    base,d=scan(s.head,(0,y+.012,z),*F_,ph,sm=2.); w1=gaussian_filter(rs.randn(41,nr*2),(1.2,1.0),mode='wrap')*2.
    sag=.020*np.exp(-(ph/.8)**2)
    for j,a in enumerate(q):
        rad_=base+.012+r*.62*(1+np.cos(a))/1.2+(.0045*w1[:,j%(nr-1)])+.006*np.sin(ph*5+j*1.3); yy=y+.03-sag*1.6+r*1.5*np.sin(a)*(1+.25*np.cos(ph))+.006*np.sin(ph*3+1)+.003*w1[:,(j%(nr-1))+nr]; rad_=rad_+sag*.9*(1-np.sin(a)); R.append(np.stack([np.sin(ph)*rad_,yy,z+np.cos(ph)*rad_],-1))
    R=np.array(R)[::-1]; R[:,-1]=R[:,0]
    def paint(X,Y,P,ch):
        col=shade(c,X); h=.0035*np.sin((Y+.006*Z(P,.05,1))*2*np.pi/.016+1.5*Z(P,.06,2))+.0018*Z(P,.02,1,2); g=line((X+Y)%.012-.006,.0009)+line((X-Y)%.012-.006,.0009); return col*(1-.30*g*(.5+.5*np.sign(Z(P,.08,3)))-.0)[...,None],h
    s.kit.grid(R,ph*.09,q*r,paint,near(s,bones=['neck','chest','head']))

def skin_tex(s,src,dst,stubble=.5,scalp=(.20,.17,.14),dirt=.5,sat=.85,br=.86,paint=None):
    """the picture of the skin with stubble, short hair below the helmet, soot and sweat"""
    f=s.f; sel=np.ones(len(f),bool); uv=np.stack([BU[:,0],1-BU[:,1]],1); A=raster(s.m,uv,f[sel][:,:,0],1024,fuv=f[sel][:,:,1]); ok=~np.isnan(A[...,0]); P=spread(np.nan_to_num(A),ok)[...,:3].astype(float); a=np.asarray(Image.open(f'{TX}/{src}').convert('RGB').resize((1024,1024),Image.LANCZOS)).astype(float)/255; g=a.mean(-1,keepdims=True); a=(g+(a-g)*sat)*br
    e=s.eye; y=P[...,1]-e[1]; z=P[...,2]; x=np.abs(P[...,0]); fine=Z(P,.0022,1,2); beard=sst(-.035,-.052,y)*sst(-.135,-.110,y)*sst(.045,.075,z); mouth=sst(.030,.020,x)*sst(.008,.004,np.abs(y+.078)); must=sst(.034,.022,x)*sst(-.050,-.056,y)*sst(-.074,-.068,y); beard=np.clip(beard*(sst(.022,.045,x+np.clip(-y-.085,0,1)*1.2))+must*.8,0,1)*(1-mouth)
    # hair: behind a line that runs from the temple past the ear to the nape
    zf=np.interp(y,[-.085,-.055,-.040,-.030,0,.03,.06,.1],[-.03,.004,.030,.060,.066,.071,.080,.098])+.0035*Z(P,.0045,2,2); hair=sst(.005,-.006,z-zf); ear=sst(.0785,.081,x)*sst(.045,.03,np.abs(y+.02)); hair=hair*(1-ear)*sst(-.088,-.060,y+.004*fine)
    n=.55+.45*sst(-1,1,fine); a=a*(1-(stubble*beard*n)[...,None]*np.array([.42,.36,.30])); hh=np.array(scalp); a=a*(1-(hair*(.55+.35*n))[...,None])+hh*(hair*(.55+.35*n))[...,None]
    b=brow_map(s,P); a=a*(1-b[...,None]*.85)+np.array(scalp)*.55*b[...,None]; a=a*(1-.22*(np.exp(-((x-.033)/.022)**2-((y+.004)/.016)**2))[...,None]*np.array([.7,.9,.9])) # brows, tired eyes
    d=np.clip(sst(.5,1.7,Z(P,.05,2,3))*.55+.10,0,1)*dirt; a=a*(1-d[...,None]*np.array([.50,.55,.60]))
    if paint is not None: a=paint(a,P,e)
    m=ok&(y<-.06)&(y>-.27)&(x<.10); ys,xs=np.nonzero(m); q=np.random.RandomState(2).permutation(len(ys))[:24000]; tr=cKDTree(P[ys[q],xs[q]]); cs=a[ys[q],xs[q]]; w0=gaussian_filter(m*1.,12); bl=np.stack([gaussian_filter(np.where(m,a[...,k],0),12)/np.maximum(w0,1e-3) for k in range(3)],-1)
    d_,i_=tr.query(P[ys,xs],160); g=np.exp(-(d_/.013)**2); fld=(cs[i_]*g[...,None]).sum(1)/np.maximum(g.sum(1),1e-6)[:,None]; t=(sst(-.06,-.085,y)*sst(.085,.045,z))[ys,xs][:,None]; a[ys,xs]=a[ys,xs]*(1-t)+(a[ys,xs]-bl[ys,xs]+fld)*t
    save(spread(np.clip(a,0,1),ok),f'{OUT}/people/{dst}.jpg',q=90)
def brow_map(s,P):
    """how much brow hair lies over every texel: taken from the hair cards of the figure"""
    q=hcloth(s.v,'eyebrows','eyebrow001','brows')[0]; al=np.asarray(Image.open(f'{TX}/eyebrow001.png').convert('RGBA')).astype(float)[...,3]/255; r=np.random.RandomState(1); t=q.idx.reshape(-1,3); t=t[r.randint(len(t),size=90000)]; u,v=r.rand(2,len(t)); k=u+v>1; u[k],v[k]=1-u[k],1-v[k]; w=np.stack([1-u-v,u,v],1)[...,None]; p=(q.pos[t]*w).sum(1); uv=(q.uv[t]*w).sum(1); A=al[np.clip((uv[:,1]%1*al.shape[0]).astype(int),0,al.shape[0]-1),np.clip((uv[:,0]%1*al.shape[1]).astype(int),0,al.shape[1]-1)]
    tr=cKDTree(p); out=np.zeros(P.shape[:2]); m=(np.abs(P[...,1]-s.eye[1]-.022)<.03)&(np.abs(P[...,0])<.08)&(P[...,2]>s.eye[2]-.05); d,i=tr.query(P[m],10); out[m]=(A[i]*(d<.0085)).mean(1); return np.clip(out*1.5,0,1)
def suit_tex(s,suit,scene,size=2048,k=.6,col=None,mud=1.):
    A=raster(s.sp,s.su,s.sf[:,:,0],size,fuv=s.sf[:,:,1]); ok=~np.isnan(A[...,0]); A6=spread(np.nan_to_num(A),ok); P=A6[...,:3].astype(float); N=unit(A6[...,3:].astype(float)); im=np.asarray(Image.open(f'{TX}/{suit}_diffuse.png').convert('RGB').resize((size,size),Image.LANCZOS)).astype(float)/255
    L=im.mean(-1); w=gaussian_filter(ok*1.,14); bl=gaussian_filter(np.where(ok,np.log(L+.04),0),14)/np.maximum(w,1e-3); det=np.clip(np.exp((np.log(L+.04)-bl)*(k(P)[...] if callable(k) else k)),.62,1.35)
    c=col(P,im) if col else CAMO(P); c=c*det[...,None]; ao=occl(A,scene,.13); e=gaussian_filter(det,1)-gaussian_filter(det,5); return spread(grime(c,P,N,ao,e*2,mud),ok)
def write(s,shoes,brows,skinsel,mats_eye=True):
    P=[]; k=lambda q,w:mk(q,*w)
    def prim(mat,p,uv,f,w): # raw metres -> file
        key,inv=np.unique(f.reshape(-1,2),axis=0,return_inverse=True); n=smooth_normals(p.astype(np.float32),f[:,:,0].reshape(-1)); q=w[key[:,0]]; j=np.argsort(-q,1)[:,:4]; ww=np.take_along_axis(q,j,1); ww/=np.maximum(ww.sum(1,keepdims=True),1e-6); return Prim(mat,p[key[:,0]],inv.reshape(-1),n[key[:,0]],uv[key[:,1]],joints=j,weights=ww)
    P.append(prim('suit',s.sp,s.su,s.sf,s.sw)); p,i,uv,w=s.kit.arrays(); f=np.stack([i,i],-1)
    # one normal per place even where the picture has a seam
    P.append(prim('kit',p,uv,f,w)); key=np.round(p/2e-5).astype(int); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.reshape(-1); wp=np.zeros((inv.max()+1,3)); wp[inv]=p; nr=smooth_normals(wp.astype(np.float32),inv[i].reshape(-1)); ku=np.unique(f.reshape(-1,2),axis=0); P[-1].nrm=nr[inv[ku[:,0]]].astype(np.float32)
    
    fa=s.f[skinsel]; bu=np.stack([BU[:,0],1-BU[:,1]],1); P.append(prim('skin',s.m,bu,fa,s.bw)); eV,eU,eF=load_obj(f'{MH}/eyes/low-poly/low-poly.obj'); ep,erw,_=fit(s.v,f'{MH}/eyes/low-poly/low-poly.mhclo'); P.append(mk('eyes',ep,eU,np.concatenate(list(eF.values())),erw))
    fine=[hcloth(s.v,'eyebrows','eyebrow001','brows')[0]] if brows else []
    oy=min(p.pos[:,1].min() for p in P); hd=np.array([heads(s.v)[b]*.1 for b in KEEP]); hd[:,1]-=oy
    for p in P+fine: p.pos=p.pos.copy(); p.pos[:,1]-=oy
    write_glb(f'{OUT}/people/{s.name}.glb',{a:b for a,b in {'body':P,'fine':fine}.items() if b},{"names":[nm(b) for b in KEEP],"parents":[kpar(b) for b in KEEP],"heads":hd})
    print(s.name,sum(len(p.idx)//3 for p in P+fine),'tris',{p.mat:len(p.idx)//3 for p in P+fine},'h',round(float(max(p.pos[:,1].max() for p in P)),3),'kit px/m',round(s.kit.scale))
    return {'knuckle':{S:(s.knuckle[S]-[0,oy,0]).tolist() for S in'LR'},'hand':{S:[s.qdir[S].tolist(),s.palm[S].tolist()] for S in'LR'},'eye':float(s.eye[1]-oy)}
def cloth_(s,shoes): return hcloth(s.v,'clothes',shoes,'shoes')
def hands_of(s):
    HK=heads(s.v); s.knuckle={};s.palm={};s.qdir={}
    for S in'LR':
        w=HK['wrist.'+S]; q=unit(HK['finger3-1.'+S]-w); n=np.cross(HK['finger2-1.'+S]-w,HK['finger5-1.'+S]-w); n-=q*(n@q); n=unit(n); t3=s.v[sk['joints'][sk['bones']['finger3-3.'+S]['tail']]].mean(0)-HK['finger3-1.'+S]; n=-n if t3@n<0 else n; s.palm[S]=n; s.qdir[S]=q; s.knuckle[S]=HK['finger3-1.'+S]*.1
def scene_of(s,p,i): return Mesh(np.concatenate([s.sp,s.m,p]),np.concatenate([s.sf[:,:,0],s.f[:,:,0]+len(s.sp),i+len(s.sp)+len(s.m)]))
def done(s,suit,shoes,brows,skinsel,suitcol=None,kitsize=2048,mud=1.,k=.6,nsize=1024):
    s.kit.pack(kitsize); p,i,uv,w=s.kit.arrays(); sc=scene_of(s,p,i); c,n,_,_=finish(s.kit,kitsize,sc,mud); save(c,f'{OUT}/people/{s.name}_kit.jpg',q=88); save(n*.5+.5,f'{OUT}/people/{s.name}_kit_n.jpg',q=88)
    save(suit_tex(s,suit,sc,col=suitcol,mud=mud,k=k),f'{OUT}/people/{s.name}_suit.jpg',q=86)
    nf=f'{TX}/{suit}_normal.png'
    if os.path.exists(nf): Image.open(nf).convert('RGB').resize((nsize,nsize),Image.LANCZOS).save(f'{OUT}/people/{s.name}_suit_n.jpg',quality=90)
    return write(s,shoes,brows,skinsel)

# ---------------------------------------------------------------- the four men
GREY=[(.405,.375,.325),(.285,.250,.205),(.440,.420,.370),(.165,.150,.132)]
GREEN=[(.335,.365,.225),(.200,.255,.140),(.420,.405,.270),(.115,.120,.085)]
CAMO=CAMO2=None; NC=Noise(11)
def use(pal,size=.17,soft=.055):
    global CAMO,CAMO2; CAMO2=lambda P:camo(P+.37,pal,NC,size*.62,soft); CAMO=lambda P:camo(P,pal,NC,size,soft)
GEAR=(.300,.280,.228); GEAR2=(.265,.245,.200); BLACK=(.085,.085,.085); BLUE=(.10,.38,.90)
def bare(s,extra=None):
    """which faces of the body are seen: head without skull, nothing below the clothes"""
    f=s.f[:,:,0]; keep=(s.bw[f][:,:,KI['head']]>.35).any(1)|((s.m[f][:,:,1].min(1)>.47)&(np.abs(s.m[f][:,:,0]).max(1)<.13)&~np.isin(f,list(s.dele)).all(1)); return keep&~hidden(s,.012 if s.name=='offizier' else .022)[f].all(1)
def cover_paint(seams=True,band=None,strap=True):
    """helmet cover: cut from four pieces, gathered at the rim, rubber band"""
    def f(X,Y,P,ch):
        col=CAMO2(P)*1.02; h=.0011*Z(P,.035,1,3)+.0007*Z(P,.014,2,2); y=Y-.02; th=np.arctan2(P[...,0],P[...,2]-.045); col,h=stitch(col,h,np.abs(P[...,0]),Y,.0016,.0014); col,h=stitch(col,h,y-.016,X); g=sst(.030,.004,y); h+=.0007*g*np.sin(X*2*np.pi/.016+2.5*Z(P,.05,3))
        for k in range(-3,4): q=X-ch.w/2-k*.098; m=(np.abs(q)<.017)&(np.abs(y-.105)<.0045); h-=.0016*gaussian_filter(m*1.,.8); col*=(1-.45*gaussian_filter(m*1.,.8))[...,None]
        if band: b=sst(.0125,.0115,np.abs(y-band)); col=col*(1-b[...,None])+np.array([.15,.145,.125])*(1+.10*np.sin(X*2*np.pi/.0028))[...,None]*b[...,None]; h+=.0022*b
        inn=Y<.0165; return np.where(inn[...,None],np.array([.10,.095,.085]),col),h
    return f
def soldat_a():
    use(GREY); s=dress_up('soldat_a','male_casualsuit01','average',{'caucasian':.75,'old':.35}); hands_of(s); c=s.sp[s.sf[:,:,0]]; s.sf=s.sf[~((((c[:,:,1]>.625).all(1)&(np.hypot(c[:,:,0],c[:,:,2]-.02)<.098).all(1))|((c[:,:,1]>.640).all(1)&(np.hypot(c[:,:,0],c[:,:,2]-.02)<.122).all(1))))]; W=Wrap; tw=torso(s,still=5.)
    boots(s,(.17,.14,.115)); cargo(s); carrier(s,GEAR,tw)
    F=lambda x,y,h=.024:rise(tw.place(0,T0(y)),h) if x is None else (lambda pl:rise(lambda a,b:pl(np.atleast_1d(a)+x,b),h))(tw.place(0,T0(y))); Bk=lambda x,y,h=.024:(lambda pl:rise(lambda a,b:pl(np.atleast_1d(a)+x,b),h))(tw.place(180,T0(y)))
    for x in(-.088,0,.088): pouch(s,F(x,.318),.079,.150,.040,GEAR2,.36)
    pouch(s,F(.030,.472),.125,.085,.026,GEAR2,.5,False); pouch(s,F(-.072,.470),.052,.108,.034,GEAR2,.0,False,rows=True) # admin pouch, radio pouch
    q,nq=F(-.072,.532,.018)(0,0); s.kit.rod([q[0]+nq[0]*.012,q[0]+nq[0]*.012+(0,.045,0)],[.012,.011],hard(BLACK),near(s,torso=True,rigid=True),10); s.kit.rod([q[0]+nq[0]*.012+(-.008,.03,0),q[0]+(-.030,.16,-.01),q[0]+(-.045,.25,-.025)],[.0035,.003,.002],hard(BLACK),near(s,torso=True,rigid=True),6)
    pouch(s,Bk(0,.415,.022),.235,.265,.075,GEAR2,.30,True,rows=True,b=.026,puff=.012,mid=.08); pouch(s,Bk(0,.352,.095),.170,.105,.030,GEAR2,.35,False)
    loop(s,s.torso,.165,.050,.006,webbing(GEAR2),lift=.004); bw=Wrap(s.torso,(0,.06,.02),(0,.30,.02),*F_,n=30,lift=.008,still=3.)
    for d,w,h,dd,b in((68,.10,.13,.045,True),(-70,.10,.13,.045,True),(118,.115,.15,.055,False),(-120,.105,.145,.055,True),(180,.17,.10,.05,False)): pouch(s,bw.place(d,.085),w,h,dd,GEAR,.38,b,near(s,rigid=True,bones=['hips','spine']),b=.016)
    gloves(s,(.25,.235,.20),(.17,.15,.125)); helmet(s,[(0,.050),(35,.046),(62,.010),(85,-.045),(110,-.050),(140,-.058),(180,-.062)],cover_paint(band=.062)); chin(s,(.13,.125,.11)); scarf(s,(.42,.385,.31))
    # balaclava, open round the eyes
    f=s.f[:,:,0]; e=s.eye; hd=(s.bw[f][:,:,KI['head']]+s.bw[f][:,:,KI['neck']]>.8).all(1); hid=hidden(s,.03)[f].all(1); c=s.m[f].mean(1); front=c[:,2]>e[2]-.05; near_=(np.abs(c[:,1]-e[1])<.040)&(np.abs(c[:,0])<.080)&front&hd
    q=s.m-np.array([0,e[1]+.002,0]); ro=((np.abs(q[:,0])/.062)**3.2+(np.abs(q[:,1])/.0195)**2.4)**(1/2.8); ins=(ro<1)&(s.m[:,2]>e[2]-.05); allin=ins[f].all(1); v2=s.m.copy(); v2[ins,:2]=q[ins,:2]/np.maximum(ro[ins],.05)[:,None]+[0,e[1]+.002]; sk_=Mesh(s.m,f[hd]); o=np.c_[v2[ins,:2],np.full(ins.sum(),.5)]; z=.5-sk_.hit(o,np.tile([0,0,-1.],(len(o),1))); v2[ins,2]=np.where(np.isnan(z),v2[ins,2],z); nn_=smooth_normals(s.m.astype(np.float32),s.f[:,:,0].reshape(-1)); teeth=c[:,2]<0*c[:,0]-9
    face_cover(s,np.where(ins,.0030,.0045),hd&~allin&~hid,lambda X,Y,P,ch:(shade((.225,.212,.185),X)*(1+.06*np.sin(P[...,0]*2*np.pi/.0035))[...,None]*(1-.35*line(np.abs(((np.abs(P[...,0])/.062)**3.2+(np.abs(P[...,1]-e[1]-.002)/.0195)**2.4)**(1/2.8)-1.28)*(P[...,2]>e[2]-.05)+9*(P[...,2]<e[2]-.05),.05))[...,None],.0016*Z(P,.028,1,2,(1,.6,1))+.0003*np.sin(P[...,0]*2*np.pi/.0035)),1.,v=v2,n=nn_)
    skin_tex(s,'middleage_lightskinned_male_diffuse.png','skin_soldat_a',.6,dirt=.7); return done(s,'male_casualsuit01','shoes02',False,near_&~hid)
def soldat_b():
    use([tuple(np.array(c)*k) for c,k in zip(GREY,(1.04,1.,1.,1.))]); s=dress_up('soldat_b','male_casualsuit03','max',{'caucasian':.55,'asian':.12,'old':.42},sleeve=.50); hands_of(s); tw=torso(s,still=5.)
    boots(s,(.13,.115,.10)); cargo(s); cuffs(s,.50); carrier(s,(.315,.300,.235),tw,top=.545,bot=.265)
    pl=lambda deg:(lambda x,y,h=.024:(lambda p:rise(lambda a,b:p(np.atleast_1d(a)+x,b),h))(tw.place(deg,T0(y)))); F,Bk=pl(0),pl(180)
    for x in(-.105,-.036,.036,.105): pouch(s,F(x,.330),.062,.165,.036,(.29,.275,.21),.30)
    for x in(-.060,.0,.060): pouch(s,F(x,.462),.050,.066,.030,(.275,.255,.20),.45,True,b=.013)
    pouch(s,Bk(0,.470,.022),.20,.13,.030,(.29,.275,.21),.4,False); s.kit.rod([Bk(-.12,.375,.05)(0,0)[0][0],Bk(0,.375,.075)(0,0)[0][0],Bk(.12,.375,.05)(0,0)[0][0]],[.047,.050,.047],cloth((.33,.315,.27),[lambda X,Y:np.abs((Y-.12)%.1-.05)],.0030,.035),near(s,torso=True,rigid=True),14) # rolled sheet
    roll=Mesh(*rodmesh(s))
    for x in(-.075,.075): q=Bk(x,.375,.060)(0,0)[0][0]; s.kit.band(roll,q,(0,0,-1.),(0,1.,0),ang(-180,180,17),.022,.002,webbing((.2,.19,.16)),near(s,torso=True,rigid=True),sm=0)
    loop(s,s.torso,.165,.048,.006,webbing((.25,.235,.185)),lift=.004); bw=Wrap(s.torso,(0,.06,.02),(0,.30,.02),*F_,n=30,lift=.008,still=3.)
    for d,w,h,dd,b in((50,.09,.12,.04,True),(92,.13,.17,.06,True),(-60,.09,.12,.04,True),(-128,.12,.16,.06,False),(150,.10,.13,.05,True)): pouch(s,bw.place(d,.085),w,h,dd,(.30,.285,.22),.36,b,near(s,rigid=True,bones=['hips','spine']),b=.016)
    holster(s,(.20,.185,.15)); gloves(s,(.20,.19,.165),(.13,.12,.105)); helmet(s,[(0,.050),(35,.046),(62,.010),(85,-.045),(110,-.050),(140,-.058),(180,-.062)],cover_paint()); chin(s,(.14,.13,.105)); goggles(s)
    skin_tex(s,'young_lightskinned_male_diffuse.png','skin_soldat_b',.95,(.16,.13,.10),dirt=.8,br=.80); armsk=arm_skin(s,.40); return done(s,'male_casualsuit03','shoes02',False,bare(s)|armsk,k=lambda P:.6*sst(.13,.10,P[...,1]))
def rodmesh(s): p=s.kit.P[-1]; i=s.kit.I[-1]-(s.kit.n-len(p)); return p,i
def arm_skin(s,t0):
    f=s.f[:,:,0]; o=np.zeros(len(f),bool)
    for S in'LR': a,b=s.H['loarm_'+S],s.H['hand_'+S]; t=(s.m-a)@(b-a)/((b-a)@(b-a)); o|=(s.bw[f][:,:,[KI['loarm_'+S],KI['hand_'+S]]].sum(-1)>.6).all(1)&(t[f]>t0).all(1)&(t[f]<1.02).any(1)
    return o
def holster(s,c,S='R'):
    g=-1 if S=='R' else 1; a,b=s.H['upleg_'+S],s.H['loleg_'+S]; W=Wrap(s.arm['leg'+S],b,a,*F_,n=30,sm=3.,lift=.004); w=near(s,bones=['upleg_'+S],rigid=True)
    s.kit.pad(rr(.115,.19,.02,2,.15,mid=.06),cushion(.008,.004),W.place(88*g,.30),pocket(c,0,False),w,inner=(.5,)); s.kit.pad(rr(.062,.165,.014,2,.35),cushion(.036,.010),rise(W.place(88*g,.295),.007),hard(np.array(c)*.72,lambda X,Y,P,ch,col,h:(col*(1-.3*line(np.abs(X)-.022,.002))[...,None],h-.001*line(np.abs(X)-.022,.002))),w,inner=(.5,))
    s.kit.pad(rr(.030,.075,.010,2),cushion(.026,.008),rise(W.place(88*g,.395,-14*g),.012),hard(BLACK,lambda X,Y,P,ch,col,h:(col,h+.0006*np.sin(Y*2*np.pi/.005)*np.sin(X*2*np.pi/.005))),w,inner=(.5,))
    for t in(.345,.262): p=b+(a-b)*(t/np.linalg.norm(a-b)); s.kit.band(s.arm['leg'+S],p,*F_,ang(-180,180,25),.030,.003,webbing(np.array(c)*.8),near(s,bones=['upleg_'+S]),sm=1.5,lift=.002)
def goggles(s):
    y=s.eye[1]+.082; hatband(s,y+.004,.026,.003,webbing((.13,.125,.115)),a=(36,324)); W=Wrap(s.helm,(0,y-.03,s.cz),(0,y-.005,s.cz),*F_,n=6,sm=0,smt=.1,hull=False,phi=(-90,90)); q0=W.place(0,.012); pl=lambda x,yy:(lambda q:(q[0]*[1,0,1]+np.c_[0*q[0][:,0],y+np.atleast_1d(yy)*.97,np.atleast_1d(yy)*-.22-.002],unit(q[1]*[1,0,1]+[0,.22,0])))(q0(x,np.zeros(len(np.atleast_1d(x)))))
    def lens(X,Y,P,ch,col,h): x=np.abs(X); e=np.maximum((x/.072)**3,(np.abs(Y+.001)/.0195)**3); nose=line(np.hypot(X,Y+.028)-.0,.012); q=sst(1.02,.90,e+nose*1.4); g=np.array([.10,.115,.125])+(.30*sst(-.004,.020,Y+X*.22)+.10*line(Y+X*.5+.012,.006))[...,None]*np.array([.85,1.,1.15]); col=col*(1-q[...,None])+g*q[...,None]; return col,h-.0035*q
    s.kit.pad(rr(.164,.055,.024,4,mid=.03),[(0,-.012),(0,.010),(.003,.016),(.007,.018)],pl,hard((.115,.110,.10),lens),ONE('head'),inner=(.75,.4),dens=1.3)
def kamerad():
    use(GREEN); s=dress_up('kamerad','male_casualsuit01','max',{'caucasian':.90,'old':.12}); hands_of(s); tw=torso(s,still=5.); G=(.285,.305,.205); G2=(.250,.272,.180)
    boots(s,(.27,.225,.165)); cargo(s); carrier(s,G,tw); pl=lambda deg:(lambda x,y,h=.024:(lambda p:rise(lambda a,b:p(np.atleast_1d(a)+x,b),h))(tw.place(deg,T0(y)))); F,Bk=pl(0),pl(180)
    for x in(-.088,0,.088):
        pouch(s,F(x,.322),.078,.135,.036,G2,.0,False,rows=True); s.kit.pad(rr(.060,.050,.006,2),cushion(.020,.004),(lambda p:rise(lambda a,b:p(a,b+.0),.036+.0))(F(x,.392,-.030)),hard((.12,.12,.115),lambda X,Y,P,ch,col,h:(col,h+.0008*np.sign(np.sin(Y*2*np.pi/.011)))),near(s,torso=True,rigid=True),inner=(.5,)) # open pouches, magazines look out
    pouch(s,F(.050,.482),.110,.080,.024,G2,.5,False); pouch(s,F(-.078,.478),.050,.095,.034,G2,0,False,rows=True)
    q,nq=F(-.078,.53,.018)(0,0); w=near(s,torso=True,rigid=True); s.kit.rod([q[0]+nq[0]*.012,q[0]+nq[0]*.012+(0,.05,0)],[.013,.012],hard(BLACK),w,10); s.kit.rod([q[0]+nq[0]*.012+(-.006,.04,0),q[0]+(-.035,.15,-.01),q[0]+(-.055,.21,-.03)],[.004,.0035,.003],hard(BLACK),w,6)
    pouch(s,Bk(0,.400,.022),.27,.31,.115,G2,.28,True,rows=True,b=.035,puff=.015,mid=.08); pouch(s,Bk(0,.330,.135),.20,.14,.045,G,.35,True,b=.018)
    for g in(-1,1): pouch(s,Bk(g*.155,.36,.012),.085,.17,.055,G,.3,True,b=.02)
    loop(s,s.torso,.165,.050,.006,webbing(G2),lift=.004); bw=Wrap(s.torso,(0,.06,.02),(0,.30,.02),*F_,n=30,lift=.008,still=3.)
    for d,wd,h,dd,b in((62,.10,.13,.045,True),(105,.12,.15,.055,True),(-120,.115,.15,.055,False),(180,.18,.10,.05,False)): pouch(s,bw.place(d,.085),wd,h,dd,G,.38,b,near(s,rigid=True,bones=['hips','spine']),b=.016)
    for pl_,w_,h_ in((F(.050,.484,.049),.106,.066),(Bk(0,.462,.153),.190,.080)): s.kit.pad(rr(w_,h_,.008,2),[(0,-.016),(0,.0015),(.0015,.004)],pl_,cloth(BLUE,[lambda X,Y,w_=w_,h_=h_:np.minimum(w_/2-.006-np.abs(X),h_/2-.006-np.abs(Y))],.0007,.04),near(s,torso=True,rigid=True),inner=(.6,)) # recognition panels
    holster(s,(.21,.225,.15)); knee(s,(.215,.23,.155)); gloves(s,(.27,.26,.19),(.20,.17,.125)); armband(s,BLUE,.112,.44)
    def shell(X,Y,P,ch):
        col=np.array([.255,.280,.185])*(1+.05*Z(P,.005,1,2))[...,None]; h=.0002*Z(P,.004,2,2); y=Y-.02; m=np.zeros_like(X)
        for x0,y0,w_,h_ in((0,.150,.075,.040),(.125,.110,.055,.045),(-.125,.110,.055,.045),(.30,.120,.05,.06),(-.30,.120,.05,.06)): q=X-ch.w/2-x0; m=np.maximum(m,sst(.0012,-.0012,np.maximum(np.abs(q)-w_/2,np.abs(y-y0)-h_/2)))
        col=col*(1-m[...,None])+np.array([.225,.245,.165])*(1+.10*Z(P,.0025,1))[...,None]*m[...,None]; h+=.0012*m
        r=sst(.007,.005,y); col=col*(1-.55*r)[...,None]; h+=.001*r; inn=Y<.0165; return np.where(inn[...,None],np.array([.09,.09,.08]),col),h
    helmet(s,[(0,.050),(35,.048),(55,.040),(72,.022),(100,.018),(125,.005),(145,-.045),(180,-.055)],shell,flare=.02); e=s.eye; hatband(s,e[1]+.084,.052,.0028,cloth(BLUE,[lambda X,Y:np.minimum(Y-.006,.054-Y)],.0004,.03),prof=[(-.026,-.002),(-.0255,.003),(-.013,.0042),(0,.0046),(.013,.0042),(.0255,.003),(.026,-.002)])
    chin(s,(.16,.17,.12)); W=Wrap(s.helm,(0,e[1]+.0,s.cz),(0,e[1]+.12,s.cz),*F_,n=24,sm=0,hull=False)
    s.kit.pad(rr(.046,.050,.007,2),cushion(.010,.003),W.place(0,.078),hard(BLACK,lambda X,Y,P,ch,col,h:(col*(1-.5*sst(.014,.012,np.maximum(np.abs(X),np.abs(Y))))[...,None],h-.003*sst(.014,.012,np.maximum(np.abs(X),np.abs(Y))))),ONE('head'),inner=(.5,)) # mount for night goggles
    for g in(-1,1):
        s.kit.pad(rr(.115,.020,.005,2,mid=.04),cushion(.009,.003),W.place(94*g,.050,-6*g),hard((.12,.12,.11),lambda X,Y,P,ch,col,h:(col*(1-.35*line(Y,.003))[...,None],h-.002*line(Y,.003))),ONE('head'),inner=(.5,))
        q=np.array([g*.0865,e[1]-.022,s.earz]); s.kit.pad(rr(.060,.078,.027,4),[(.0,-.016),(-.002,.0),(0,.016),(.006,.025),(.012,.027)],flat(q,(g,0,0)),hard((.20,.215,.15),lambda X,Y,P,ch,col,h:(col*(1-.5*line(np.hypot(X,Y*.8)-.020,.0016))[...,None],h-.0012*line(np.hypot(X,Y*.8)-.020,.0016))),ONE('head'),inner=(.6,)) # ear cups
        s.kit.rod([q+(g*.012,.035,0),q+(g*.010,.062,0),q+(g*.006,.080,.0)],[.004,.004,.004],hard(BLACK),ONE('head'),6)
    m=np.array([.030,e[1]-.082,s.nose-.012]); s.kit.rod([np.array([.093,e[1]-.045,s.earz+.02]),np.array([.078,e[1]-.070,.115]),m+(.012,-.004,-.012),m],[.0022]*4,hard(BLACK),ONE('head'),6); s.kit.rod([m+(.006,-.001,-.003),m+(-.010,.001,.005)],[.0055,.0055],hard((.06,.06,.06)),ONE('head'),8)
    def stripes(a,P,e): # camouflage paint
        q=Z(P,.055,1,2,(1.8,.7,1)); y=P[...,1]-e[1]; on=(P[...,2]>.03); g1=sst(.35,.75,q)*on; g2=sst(.35,.75,-q)*on*.55; a=a*(1-.68*g1[...,None])+np.array([.17,.19,.105])*.68*g1[...,None]; return a*(1-.45*g2[...,None])+np.array([.24,.19,.12])*.45*g2[...,None]
    skin_tex(s,'young_lightskinned_male_diffuse.png','skin_kamerad',.55,(.17,.13,.09),dirt=.4,br=.84,paint=stripes); return done(s,'male_casualsuit01','shoes02',False,bare(s))
def offizier():
    use(GREY); WOOL=(.265,.250,.215); s=dress_up('offizier','male_elegantsuit01','average',{'caucasian':.35,'old':.75}); hands_of(s); LE=(.225,.210,.165)
    boots(s,(.15,.125,.10)); fc=s.sf[:,:,0]; n=len(s.sp); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; _,lab=connected_components(coo_matrix((np.ones(len(fc)*2),(np.r_[fc[:,0],fc[:,1]],np.r_[fc[:,1],fc[:,2]])),shape=(n,n)),directed=False); topy=np.full(lab.max()+1,-9.); np.maximum.at(topy,lab,s.sp[:,1]); s.sf=s.sf[~((topy[lab[fc[:,0]]]>.25)&(s.sp[fc][:,:,1]<.145).all(1))] # the coat replaces the lap of the jacket
    # long coat: skirt from the belt to the knee, open in front, swings with both legs
    th=ang(-178,178,45); lev=np.array([.185,.150,.10,.05,-.01,-.07,-.13,-.19,-.24,-.243,-.236]); R=[]; legs=Mesh(s.sp,s.sf[:,:,0][(s.sw[:,[KI[k+'_'+S] for k in('uparm','loarm','hand') for S in'LR']].sum(1)[s.sf[:,:,0]]<.45).all(1)]); prev=None
    for j,y in enumerate(lev):
        r,d=scan(legs,(0,y,.012),*F_,th,sm=2.5); r=r+.014+.036*sst(.14,-.24,y)
        if prev is not None and j<9: r=np.maximum(r,prev-.004*(j>2))
        prev=r; g=np.abs(th); r=r+.010*sst(.10,-.24,y)*np.sin(th*7+.6)+(-.006 if j>=9 else 0)*(j-8); p=np.stack([np.sin(th)*r,np.full(len(th),y)+.004*np.sin(th*5),.012+np.cos(th)*r],-1); R.append(p)
    R=np.array(R)[::-1]; q=R.copy(); s.wrapfront=None
    def cw(p):
        w=np.zeros((len(p),len(KEEP))); d=sst(.13,-.20,p[:,1])*.92; l=sst(-.085,.085,p[:,0]); w[:,KI['upleg_L']]=d*l; w[:,KI['upleg_R']]=d*(1-l); w[:,KI['hips']]=1-d; return w
    def wool(c,seams=(),fold=.0020,fs=.07):
        def f(X,Y,P,ch): col=shade(c,X)*(1+.05*Z(P,.003,1,2))[...,None]; h=fold*Z(P,fs,1,3,(.8,2.2,.8)); return (col,h) if not seams else [stitch(col,h,q(X,Y),Y) for q in seams][-1]
        return f
    # th starts at the back: turn so that the slit is in front
    def front_open(R):
        n=R.shape[1]; k=np.roll(np.arange(n-1),-(n//2)); k=np.r_[k,k[0]]; Q=R[:,k].copy(); a=np.linspace(0,1,9); m=Q.shape[0]
        for j in range(m): t=sst(-.02,-.24,Q[j,:,1].mean()); Q[j,:6,0]+=(.020+.020*t)*(1-np.arange(6)/6); Q[j,-6:,0]+=(.030-.055*t)*(np.arange(1,7)/6); Q[j,-6:,2]+=.012*(np.arange(1,7)/6)
        return Q
    Q=front_open(R); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[5],axis=0),axis=1))]; yy=-np.r_[-.012,-.005,0,np.cumsum(np.linalg.norm(np.diff(Q[2:,10],axis=0),axis=1))][::1]; V=np.r_[0,.006,.010,.010+np.cumsum(np.linalg.norm(np.diff(Q[2:,10],axis=0),axis=1))]
    s.kit.grid(Q,L,V,wool(WOOL,[lambda X,Y:np.minimum(np.minimum(X-.012,L[-1]-.012-X),Y-.022)]),cw)
    # breast: coat over the jacket, belt, cross strap, shoulder pieces, collar tabs stay plain
    loop(s,s.torso,.185,.052,.007,webbing(LE),lift=.010,w=near(s,torso=True)); bw=Wrap(s.torso,(0,.06,.02),(0,.32,.02),*F_,n=30,lift=.016,still=3.)
    s.kit.pad(rr(.058,.046,.006,2),cushion(.005,.002),bw.place(0,.125),hard((.16,.155,.14),lambda X,Y,P,ch,col,h:(col*(1-.6*sst(.016,.014,np.maximum(np.abs(X)*.75,np.abs(Y))))[...,None],h-.002*sst(.016,.014,np.maximum(np.abs(X)*.75,np.abs(Y))))),near(s,torso=True,rigid=True),inner=(.5,),dens=1.3)
    w=near(s,rigid=True,bones=['hips','spine']); pouch(s,bw.place(-78,.090),.105,.175,.050,LE,.45,False,w,b=.018,taper=.25,paint=lambda X,Y,P,ch:pocket(np.array(LE)*1.1,.42,True)(X,Y,P,ch)); pouch(s,bw.place(70,.098),.125,.110,.030,LE,.5,False,w,b=.012)
    s.kit.band(s.torso,(0,.40,.03),unit(np.array([.62,.785,0])),(0,0,1.),ang(-180,180,49),.024,.0028,webbing(np.array(LE)*.9),near(s),lift=.007+.022*np.clip(-np.sin(ang(-180,180,49)),0,1),sm=1.)
    c0=.440; bino(s)
    for g in(-1,1):
        t=np.linspace(0,1,7); a=np.array([.085*g,.70,.012]); R2=[]
        for zz in(-.024,-.022,-.016,.016,.022,.024): x=(.075+.095*t); o=np.stack([x*g,np.full(7,.80),np.full(7,.012+zz)],1); hit=.80-s.all.hit(o,np.tile([0,-1.,0],(7,1))); hit=np.where(np.isnan(hit),.6,hit); hit=np.minimum(hit,.70-.35*(x-.075)); R2.append(np.stack([o[:,0],hit+(.0045 if abs(zz)<.023 else -.003),o[:,2]],1))
        R2=np.array(R2); R2=R2[::-1] if g>0 else R2; s.kit.grid(R2,t*.095,np.array([-.024,-.022,-.016,.016,.022,.024]),hard((.20,.185,.15),lambda X,Y,P,ch,col,h:(np.where(((np.abs((X-.032)%.014-.007)<.0024)&(X>.032)&(X<.074)&(np.abs(Y-.024)<.015))[...,None],np.array([.40,.37,.29]),col),h+.0014*line(np.abs(Y-.024)-.020,.002))),near(s),dens=1.6)
    gloves(s,(.13,.10,.075),(.12,.09,.065)); cap(s); scalp=(.30,.28,.26)
    def old(a,P,e): y=P[...,1]-e[1]; x=np.abs(P[...,0]); m=line(y+.030+np.abs(x-.03)*.4,.006)*sst(.05,.03,x)*.10; m=m+line(np.hypot((x-.030),(y+.018)*1.6)-.010,.005)*.12; return a*(1-m[...,None]*(P[...,2]>.09)[...,None])
    skin_tex(s,'middleage_lightskinned_male_diffuse.png','skin_offizier',.35,scalp,dirt=.12,br=.86,paint=old)
    def col(P,im):
        L=im.mean(-1); sh=sst(.42,.60,gaussian_filter(L,1.2)); y=P[...,1]; c=np.where((y>.10)[...,None],np.array(WOOL),np.array((.215,.205,.180))); c=c*(1-sh[...,None])+np.array((.205,.195,.165))*sh[...,None]; leg=sst(.16,.12,y)[...,None]; tie=(im.max(-1)-im.min(-1)>.05)&(np.abs(P[...,0])<.05)&(y>.3)&(P[...,2]>.08); c=np.where(gaussian_filter(tie*1.,2.)[...,None]>.15,np.array((.205,.195,.165)),c); return (c*(1-leg)+CAMO(P)*leg)*(1+.05*Z(P,.003,1,2))[...,None]
    return done(s,'male_elegantsuit01','shoes02',False,bare(s),suitcol=col,mud=.55,k=.35)
def cap(s):
    """field cap with a cloth peak"""
    f=s.f[:,:,0]; hv=s.m[np.unique(f[(s.bw[f][:,:,KI['head']]>.85).all(1)])]; e=s.eye[1]; top=hv[:,1].max(); s.rim=lambda th:e+.044-.030*sst(.2,1.,(1-np.cos(th))/2)+0*th; up=hv[hv[:,1]>e+.05]; s.cz=cz=(up[:,2].max()+up[:,2].min())/2; rx=np.abs(up[:,0]).max(); rz=np.ptp(up[:,2])/2; th=ang(-180,180,41); base=s.rim(th); R=[];V=[]
    prof=[(-.006,.012),(.002,.001),(.009,-.001),(.0115,.004),(.0115,.030),(.0110,.034),(.0125,.037),(.0125,.055),(.0105,.070),(.0070,.080),(-.003,.087)]
    for a,y in prof:
        yy=base+y+(top+.020-(e+.05)-.082+.026*sst(.2,1.,(1-np.cos(th))/2))*sst(.036,.085,y); soft=(y>.036)*(.0016+.0016*(y>.06)); R.append(np.stack([np.sin(th)*(rx+a+soft*np.sin(th*7+y*40)),yy+.0035*np.cos(th)*(y>.041)+.0025*np.sin(th*3+1)*(y>.06),cz+np.cos(th)*(rz+a+soft*np.sin(th*9+2))],-1)); V.append(y)
    for k in(.7,.35,0): c=np.array([0,top+.021,cz]); q=R[10]; R.append(c+(q-c)*np.array([k,1,k]) if k else np.tile(c,(41,1)))
    V=np.r_[0,.011,.016,.021,.053,.057,.059,.077,.091,.1,.112,.142,.172,.205]
    def paint(X,Y,P,ch): col=np.nanmedian(CAMO(P).reshape(-1,3),0)*(1+.07*Z(P,.003,1,2)+.09*Z(P,.025,4,2))[...,None]; h=.0016*Z(P,.03,1,3)*(Y>.057); col,h=stitch(col,h,np.minimum(np.abs(Y-.025),np.abs(Y-.049)),X); col*=(1-.4*line(Y-.057,.002))[...,None]; col=np.where((Y<.010)[...,None],np.array([.10,.08,.06]),col); return col,h
    s.kit.grid(np.array(R),th*.105,V,paint,ONE('head'),dens=1.2)
    t=ang(-62,62,19); N_=6; up_=[];lo_=[]
    for j in range(N_): k=j/(N_-1); g=.062*k*np.cos(t*1.38).clip(0)**.55; r=np.stack([np.sin(t)*(rx+.0115),0*t,cz+np.cos(t)*(rz+.0115)],-1); p=r+np.stack([np.sin(t)*g*.25,e+.048-.30*g-.55*g*np.abs(np.sin(t))-.10*(g/.062)*.03,g],-1); up_.append(p)
    U=np.array(up_); Lw=U-np.array([0,.0035,0]); rows=np.concatenate([Lw,U[::-1]]); q=np.linspace(0,.062,N_); s.kit.grid(rows,t*.09,np.r_[q,.066+q],lambda X,Y,P,ch:(lambda c_:stitch(c_[0],c_[1],np.abs((Y-.066)%.012-.006),X,.0009,.0006))((CAMO(P)*.97,.0003*Z(P,.02,1,2))),ONE('head'),dens=1.2)
def bino(s):
    """field glasses on the chest"""
    W=torso(s); q,n=(x[0] for x in W.place(0,T0(.335))(0,0)); u=unit(np.array([0,1.,.12])); w=near(s,torso=True,rigid=True); n=unit(n*[0,0,1])
    for g in(-1,1): o=q+n*.036+np.array([g*.033,0,0]); s.kit.rod([o-u*.062,o-u*.060,o-u*.030,o-u*.020,o+u*.030,o+u*.036,o+u*.055],[.023,.0255,.024,.018,.0165,.018,.018],hard((.095,.10,.085),lambda X,Y,P,ch,col,h:(col*(1-.4*line(np.abs(Y-.06),.002))[...,None],h)),w,12)
    s.kit.rod([q+n*.040+u*.03,q+n*.040-u*.03],[.011,.011],hard((.07,.07,.065)),w,10)
    for g in(-1,1): s.kit.band(s.torso,(g*.055,.47,.03),(0,0,1.),(0,1.,0),ang(-22,92,13),.014,.002,webbing((.13,.125,.11)),near(s),sm=1.5,lift=.003)

if __name__=='__main__':
    p=f'{OUT}/people/meta_soldiers.json'; M=json.load(open(p)) if os.path.exists(p) else {}
    for n in NAMES_: M[n]=globals()[n](); json.dump(M,open(p,'w'))
