# PROTOTYPE - NOT FOR PRODUCTION
"""Everything that stands a hundred times on the map `front`: trees, bushes, grass, rocks, bricks, sandbags, wire. Each kind is a small mesh with a cheap
version for the distance. Vertex colours: R = how open a place on the plant is to the sky, G = how much of it stands in the sun above the others, B = sway in the wind."""
import numpy as np
from glb import *
from flora import REG
class M:
    """triangles per material, with vertex colours"""
    def __init__(s): s.m={}
    def add(s,mat,p,i,n,uv,c):
        L=s.m.setdefault(mat,[[],[],[],[],[],0]); p=np.asarray(p,float).reshape(-1,3); n=np.asarray(n,float); n=np.tile(n,(len(p),1)) if n.ndim==1 else n; c=np.asarray(c,float); c=np.tile(c,(len(p),1)) if c.ndim==1 else c; i=np.asarray(i).reshape(-1)
        for a,b in zip(L,(p,n,np.asarray(uv,float),c,i+L[5])): a.append(b)
        L[5]+=len(p)
    def prims(s): return [Prim(k,np.concatenate(v[0]),np.concatenate(v[4]),nz(np.concatenate(v[1])),np.concatenate(v[2]),col=np.concatenate(v[3])) for k,v in s.m.items()]
    def tris(s): return sum(len(i) for v in s.m.values() for i in v[4])//3
    def world(s,mats=None):
        P=[];I=[];k=0
        for m,v in s.m.items():
            if mats and m not in mats: continue
            p=np.concatenate(v[0]); P.append(p); I.append(np.concatenate(v[4])+k); k+=len(p)
        return np.concatenate(P),np.concatenate(I).reshape(-1,3)
def nz(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def uvr(n,u,v): x,y,w,h=REG[n]; return np.stack([(x+3+(w-6)*np.asarray(u,float))/2048,(y+3+(h-6)*np.asarray(v,float))/2048],-1)
def rohr(m,pts,rad,n,mat,atlas=None,cols=None,scale=1.1):
    """a trunk or limb through points; atlas = picture strip for the cheap version"""
    pts=np.asarray(pts,float); T_=nz(np.gradient(pts,axis=0)); th=np.linspace(0,2*np.pi,n+1); P=[];N=[];U=[];C=[]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))])
    for k,(p,t,r) in enumerate(zip(pts,T_,rad)):
        a=nz(np.cross(t,[.13,.11,.98] if abs(t[2])<.9 else [1,0,0])); b=np.cross(t,a); d=np.outer(np.cos(th),a)+np.outer(np.sin(th),b); P.append(p+d*r); N.append(d); turns=max(1,round(6.283*rad[0]*.9))
        U.append(np.stack([th/6.283*turns,np.full(n+1,-L[k]*.9)],1) if not atlas else uvr(atlas,th/6.283,np.full(n+1,(L[k]*.22)%1.0 if L[-1]*.22<1 else L[k]/L[-1]))); C.append(np.tile((cols[k] if cols is not None else [.6,.2,0]),(n+1,1)))
    I=[]
    for j in range(len(pts)-1): a=np.arange(n)+j*(n+1); b=a+n+1; I.append(np.stack([a,b+1,b,a,a+1,b+1],1).reshape(-1))
    P=np.concatenate(P);I=np.concatenate(I);N=np.concatenate(N); f=np.cross(P[I[1]]-P[I[0]],P[I[2]]-P[I[0]])
    if f@N[I[0]]<0: I=I.reshape(-1,3)[:,::-1].reshape(-1)
    m.add(mat,P,I,N,np.concatenate(U),np.concatenate(C))
def karte(m,reg,base,d,side,L,w,sag,nrm,c0,c1,seg=2,flip=False):
    """a card with a branch on it: from base along d, bent down by sag at the tip"""
    P=[];U=[];N=[];C=[];I=[]
    for j in range(seg+1):
        f=j/seg; c=base+d*L*f+np.array([0,-sag*f*f,0])
        for sg in(-1,1): P.append(c+side*w*sg-np.array([0,.06*L*f,0])*(sg==sg)); U.append([.5+.5*sg*(-1 if flip else 1),1-f]); N.append(nrm); C.append(np.asarray(c0)*(1-f)+np.asarray(c1)*f)
        if j: k=2*j-2; I+=[k,k+1,k+3,k,k+3,k+2]
    U=np.array(U); m.add('flora',P,I,nz(np.array(N)),uvr(reg,U[:,0],U[:,1]),C)
def bogen(h,r0,r,k,bend=.012):
    t=np.linspace(0,1,k); a=r.rand()*6.28; b=h*bend*r.uniform(.5,2); return np.stack([np.cos(a)*b*np.sin(t*4.1)*t,h*t,np.sin(a)*b*np.sin(t*3.3)*t],1),np.maximum(r0*(1-t)**.75,.012)
def fichte(h=17,crown=.36,r0=.20,seed=1,low=False,dens=1.,dead=16):
    m=M(); r=np.random.RandomState(seed); pts,rad=bogen(h,r0,r,4 if low else 8)
    if not low: pts=np.insert(pts,1,pts[0]+[0,.35,0],0); rad=np.insert(rad,1,r0*1.02); rad[0]=r0*1.55
    col=[[.38+.4*min(1,p[1]/h/crown*.5),max(0,p[1]/h-crown)*.7,(p[1]/h)**2*.25] for p in pts]; rohr(m,pts,rad,4 if low else 9,'flora' if low else 'rinde_fichte','rf' if low else None,col)
    at=lambda y:np.array([np.interp(y,pts[:,1],pts[:,0]),y,np.interp(y,pts[:,1],pts[:,2])])
    n=int((h*(1-crown))*(1.0 if low else 2.15)*dens); a0=r.rand()*6.28; R=h*.155+.55
    for i in range(n):
        t=(i+.3)/n; y=h*(crown+(1-crown)*.985*t**.93); q=4 if low else (6 if t<.6 else 5)
        L0=(R*(1-t)**.72+.28)*(.72+.28*min(1,t*6))
        for k in range(q):
            a=a0+i*2.399+k*6.283/q+r.uniform(-.3,.3); L=L0*r.uniform(.78,1.16); up=-.18+.62*t+r.uniform(-.1,.08); d=nz(np.array([np.cos(a),up,np.sin(a)])); s=nz(np.array([-np.sin(a),r.uniform(-.3,.3),np.cos(a)])); w=L*(.44 if low else .34); o=.55+.45*t; nr=np.array([np.cos(a)*.55,.8,np.sin(a)*.55])
            karte(m,'fichte' if r.rand()<.6 else 'fichte2',at(y),d,s,L,w,L*(.30-.12*t),nr,[.22+.25*t,.15+.7*t,.02],[o,.45+.55*t,.22+.2*t],1 if low else 2)
            if not low and t<.85 and k%2==0: karte(m,'fichte2',at(y-.1),d,np.array([0,1.,0])*.8+s*.35,L*.86,w*.62,L*.34,nr*[1,.4,1],[.18,.1,.02],[o*.8,.35+.5*t,.2],1)
    if not low:
        for i in range(dead): y=h*crown*r.uniform(.12,1.02); a=r.rand()*6.28; L=r.uniform(.5,1.7)*(.4+.6*y/(h*crown)); d=nz(np.array([np.cos(a),r.uniform(-.25,.12),np.sin(a)])); karte(m,'duerr',at(y),d,nz(np.cross(d,[.2,1,.1])),L,L*.26,L*.12,[0,1,0],[.5,.05,0],[.6,.05,.05],1)
    return m
def laubbaum(h=16,seed=2,bark='rinde_buche',atl='rb',r0=.21,crown=.34,leaves=150,size=1.25,low=False,regs=('buche','buche2'),slim=1.):
    m=M(); r=np.random.RandomState(seed); pts,rad=bogen(h*.86,r0,r,4 if low else 8,.022)
    if not low: pts=np.insert(pts,1,pts[0]+[0,.4,0],0); rad=np.insert(rad,1,r0*1.04); rad[0]=r0*1.7
    cf=lambda p:[.45+.35*p[1]/h,max(0,p[1]/h-crown)*.8,(p[1]/h)**2*.3]; rohr(m,pts,rad,4 if low else 9,'flora' if low else bark,atl if low else None,[cf(p) for p in pts]); tips=[]
    at=lambda y:np.array([np.interp(y,pts[:,1],pts[:,0]),y,np.interp(y,pts[:,1],pts[:,2])]); nb=9
    for i in range(nb):
        t=i/(nb-1); y=h*(crown*.85+(.84-crown*.85)*t); a=i*2.399+r.uniform(-.4,.4); L=h*(.30-.17*t)*r.uniform(.85,1.15)*slim; e=.55+.5*t; d=np.array([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)]); p=at(y); q=[p,p+d*L*.5+[0,-.02*L,0],p+d*L+[0,L*.12,0]]; tips+=[(q[1]+(q[2]-q[1])*k,d) for k in(-.2,.4,1.)]
        if not low: rohr(m,q,[r0*.42*(1-.5*t),r0*.26*(1-.5*t),.02],5,bark,None,[cf(z) for z in q])
    tips.append((at(h*.86),np.array([0,1.,0]))); n=leaves if not low else 30; c0=np.array([0,h*(crown+1)*.5,0])
    for i in range(n):
        b,d=tips[r.randint(len(tips))]; b=b+r.randn(3)*np.array([.42,.36,.42])*h*.055; a=r.rand()*6.28; out=nz((b-c0)*[1,.75,1]); d=nz(out*.8+np.array([np.cos(a),r.uniform(-.35,.4),np.sin(a)])*.8); L=size*r.uniform(.8,1.3)*(2.1 if low else 1.); s=nz(np.cross(d,r.randn(3))); f=np.clip((b[1]/h-crown*.7)/(1-crown*.7),0,1); far=np.clip(np.linalg.norm((b-c0)/[h*.3,h*.36,h*.3]),0,1)
        karte(m,regs[r.randint(len(regs))],b-d*L*.4,d,s,L,L*.5,L*.16,out+[0,.45,0],[.30+.2*f+.15*far,.25+.6*f,.15+.2*f],[.42+.25*f+.3*far,.35+.65*f,.4+.3*f],1)
    return m
def jung(h=3.4,seed=4,low=False):
    m=fichte(h,.05,.045,seed,low,1.25 if not low else 2.2,0); return m
def busch(seed,reg,h,w,n,low=False,lean=.55):
    m=M(); r=np.random.RandomState(seed); n=n if not low else max(3,n//4)
    for i in range(n):
        a=i*2.399+r.uniform(-.3,.3); e=lean*r.uniform(.1,1.); q=w*r.uniform(.05,.55); b=np.array([np.cos(a)*q*.7,-.05,np.sin(a)*q*.7]); d=nz(np.array([np.cos(a)*e,1.,np.sin(a)*e])); L=h*r.uniform(.72,1.12); f=r.uniform(-.6,.6); s=nz(np.array([-np.sin(a+f),0,np.cos(a+f)])); karte(m,reg,b,d,s,L,(L*.5)*(1.25 if low else 1.),L*.10,[np.cos(a)*.5,.9,np.sin(a)*.5],[.22,.25,0],[.85,.9,.35],1 if low else 2,i%2==0)
    return m
def brombeere(seed=3,low=False):
    m=M(); r=np.random.RandomState(seed)
    for i in range(4 if low else 15):
        a=i*2.399; q=r.uniform(.0,.75); d=nz(np.array([np.cos(a+1),r.uniform(.1,.9),np.sin(a+1)])); L=r.uniform(.8,1.25)*(1.35 if low else 1); s=nz(np.cross(d,r.randn(3))); karte(m,'brom',np.array([np.cos(a)*q,r.uniform(-.1,.2),np.sin(a)*q])-d*L*.25,d,s,L,L*.52,.35*L,[np.cos(a)*.4,.9,np.sin(a)*.4],[.3,.3,0],[.8,.8,.2],1)
    return m
def farn(seed=5,low=False):
    m=M(); r=np.random.RandomState(seed); n=5 if low else 10
    for i in range(n):
        a=i*6.283/n+r.uniform(-.2,.2); e=r.uniform(.55,.95); d=nz(np.array([np.cos(a),e,np.sin(a)])); L=r.uniform(.75,1.1); s=np.array([-np.sin(a),0,np.cos(a)]); karte(m,'farn',np.zeros(3),d,s,L,L*.15*(1.5 if low else 1),L*.5,[np.cos(a)*.3,.9,np.sin(a)*.3],[.3,.35,0],[.9,.85,.3],1 if low else 3)
    return m
def grasfleck(seed,reg,h,w,n,area,low=False):
    """a patch of grass: upright cards in all directions"""
    m=M(); r=np.random.RandomState(seed); P=[];U=[];N=[];C=[];I=[]
    for i in range(n):
        a=r.rand()*3.1416; x,z=(r.rand(2)-.5)*area; d=np.array([np.cos(a),0,np.sin(a)])*w*.5*r.uniform(.85,1.15); hh=h*r.uniform(.75,1.15); l=np.array([r.randn(),0,r.randn()])*hh*.09; o=np.array([x,-.05,z]); k=len(P); f=r.rand()<.5
        P+=[o-d,o+d,o+d+l+[0,hh,0],o-d+l+[0,hh,0]]; u=np.array([[f,1],[1-f,1],[1-f,0],[f,0]],float); U.append(uvr(reg,u[:,0],u[:,1])); N+=[[0,1,0]]*4; C+=[[.45,.45,0]]*2+[[1,1,.55]]*2; I+=[k,k+1,k+2,k,k+2,k+3]
    m.add('flora',P,I,N,np.concatenate(U),C); return m
def streu(seed=1):
    m=M(); r=np.random.RandomState(seed); P=[];U=[];I=[]
    for i in range(2): a=r.rand()*6.28; c=np.array([r.uniform(-.4,.4),.02+.015*i,r.uniform(-.4,.4)]); u=np.array([np.cos(a),0,np.sin(a)])*.85; v=np.array([np.sin(a),0,-np.cos(a)])*.42; k=len(P); P+=[c-u-v,c+u-v,c+u+v,c-u+v]; U+=[[0,1],[1,1],[1,0],[0,0]]; I+=[k,k+1,k+2,k,k+2,k+3]
    U=np.array(U); m.add('flora',P,I,[0,1,0],uvr('laub',U[:,0],U[:,1]),[.9,1,0]); return m
def ferne(seed=1):
    """a tree of the far wood: two crossed pictures"""
    m=M()
    for a in(.4,1.97):
        d=np.array([np.cos(a),0,np.sin(a)])*3.1; m.add('flora',[-d,d,d+[0,13,0],-d+[0,13,0]],[0,1,2,0,2,3],[[-.5,.8,0],[.5,.8,0],[.5,.9,0],[-.5,.9,0]],uvr('fichte',[0,1,1,0],[1,1,0,0]),[[.35,.3,0],[.35,.3,0],[.9,1,.1],[.9,1,.1]])
    return m
# ---------- hard things ----------
def hart(m,mat,b,M_=None,ao=lambda p:np.ones(len(p))):
    """a builder of the levels becomes a part with vertex colours"""
    for k,v in b.m.items():
        p=np.concatenate(v[0]); n=np.concatenate(v[1])
        if M_ is not None: p=p@M_[:3,:3].T+M_[:3,3]; n=n@M_[:3,:3].T
        o=ao(p); m.add(mat or k,p,np.concatenate(v[3]),n,np.concatenate(v[2]),np.stack([o,np.ones(len(p)),np.zeros(len(p))],1))
def kloben(mat,s,seed,sub=2,flat=.7,rough=.22,m=None,at=(0,0,0),sq=0.):
    """a stone: a ball pushed out of shape, sq = how boxy"""
    r=np.random.RandomState(seed); f=(1+5**.5)/2; P=nz(np.array([(-1,f,0),(1,f,0),(-1,-f,0),(1,-f,0),(0,-1,f),(0,1,f),(0,-1,-f),(0,1,-f),(f,0,-1),(f,0,1),(-f,0,-1),(-f,0,1)],float)); F=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    for _ in range(sub):
        E={};P=list(P);Q=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in E: E[k]=len(P); P.append(nz(P[a]+P[b]))
            return E[k]
        for a,b,c in F: x,y,z=mid(a,b),mid(b,c),mid(c,a); Q+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        F=np.array(Q); P=np.array(P)
    D=nz(r.randn(9,3)); o=r.uniform(.55,.95,9); k=np.min(o[None]/np.maximum(P@D.T,.05),1); P=P*np.minimum(k,1.25)[:,None]; w=np.sin(P@(r.randn(3,3)*2.6)+r.rand(3)*6).sum(1)/3; P=P*(1+rough*w)[:,None]
    if sq: q=np.abs(P).max(1,keepdims=True); P=P*(1-sq)+P/q*.8*sq
    P=P*np.array([1,flat,r.uniform(.75,1.)])*s; P=P-[0,P[:,1].min()+s*.12,0]+np.array(at); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); n=smooth_normals(P.astype(np.float32),F.reshape(-1)); X=P[F.reshape(-1)]; fn=np.repeat(nz(f),3,0); nn=nz(n[F.reshape(-1)]*.55+fn*.6); m=m or M(); m.add(mat,X,np.arange(len(X)),nn,boxuv(X,fn),np.stack([.45+.55*np.clip(X[:,1]/(s*flat*.8),0,1),np.ones(len(X)),np.zeros(len(X))],1)); return m
def ziegel(seed=1,n=16,low=False,sp=.55):
    m=M(); r=np.random.RandomState(seed)
    for i in range(n if not low else 4):
        b=B(); h=.24*(r.uniform(.4,1.) if r.rand()<.6 else 1.); k=1.8 if low else 1.; q=r.randn(2)*sp*.5; f=[(h*k,.07*k,.115*k),(h*k,.115*k,.07*k)][r.randint(2)]; kasten(b,'ziegel' if r.rand()<.85 else 'putzstueck',f); y=f[1]*.45+max(0,.16-np.hypot(*q)*.3)*r.rand(); hart(m,None,b,T((q[0],y,q[1]),(r.uniform(-22,22),r.uniform(0,360),r.uniform(-22,22))),lambda p:np.clip(.5+p[:,1]*3,.5,1))
    return m
def kasten(b,mat,s):
    """twelve triangles"""
    h=np.array(s,float)/2; P=[];N=[];I=[]
    for k in range(3):
        for sg in(-1,1):
            i,j=(k+1)%3,(k+2)%3; o=len(P)
            for u,v in((-1,-1),(1,-1),(1,1),(-1,1)): q=np.zeros(3); q[k]=sg*h[k]; q[i]=u*h[i]; q[j]=v*h[j]; P.append(q); n=np.zeros(3); n[k]=sg; N.append(n)
            I+=[o,o+1,o+2,o,o+2,o+3] if sg>0 else [o,o+2,o+1,o,o+3,o+2]
    b.add(mat,P,I,np.array(N))
def brocken(seed=1,low=False):
    m=kloben('beton',.42,seed,0 if low else 1,.55,.10,sq=.7)
    if not low:
        r=np.random.RandomState(seed); b=B()
        for i in range(4): a=r.rand()*6.28; b.tube('stahl',[(np.cos(a)*.25,.22,np.sin(a)*.25),(np.cos(a)*.5,.3+r.uniform(-.1,.15),np.sin(a)*.5),(np.cos(a+.3)*.72,.3+r.uniform(-.2,.3),np.sin(a+.3)*.72)],.008,4)
        hart(m,None,b)
    return m
def balken(seed=1,L=2.4,low=False):
    m=M(); r=np.random.RandomState(seed); P=[];n=2 if low else 7
    b=B(); xs=np.linspace(-L/2,L/2,n); 
    for i,x in enumerate(xs): e=(1. if 0<i<n-1 else .55); w=.09*e*(1+r.uniform(-.15,.05)); P+= [(x,-w+r.uniform(-.01,.01),-w),(x,-w,w),(x,w,w),(x,w+r.uniform(-.01,.01),-w)]
    I=[]
    for i in range(n-1):
        for k in range(4): a=4*i+k; c=4*i+(k+1)%4; I+=[a,c,c+4,a,c+4,a+4]
    I+=[0,2,1,0,3,2]; o=4*(n-1); I+=[o,o+1,o+2,o,o+2,o+3]; P=np.array(P); Q=P[np.array(I)]; f=np.cross(Q[1::3]-Q[::3],Q[2::3]-Q[::3]); fn=np.repeat(nz(f),3,0); c=np.repeat(Q.reshape(-1,3,3).mean(1),3,0); s=np.sign(((c)*[0,1,1]*fn).sum(1)); fn=fn*np.where(s==0,1,s)[:,None]
    idx=np.arange(len(Q)).reshape(-1,3); bad=s[::3]<0; idx[bad]=idx[bad][:,::-1]; m.add('kohle',Q+[0,.09,0],idx,fn,boxuv(Q,fn),[.8,1,0]); return m
def sack(low=False,seed=0):
    m=M(); a,b=(8,3) if low else (12,6); P=[];N=[];U=[];r=np.random.RandomState(seed); L,Hh,Wd=.31,.088,.18
    for j in range(b+1):
        v=np.pi*j/b-np.pi/2
        for i in range(a+1):
            u=6.2832*i/a; e=lambda t,q:np.sign(t)*abs(t)**q; x=e(np.cos(v),.42)*e(np.cos(u),.38); z=e(np.cos(v),.42)*e(np.sin(u),.5); y=e(np.sin(v),.62); wob=1+.05*np.sin(3*u+seed)*np.cos(v); sag=-.018*(1-x*x); P.append([x*L*wob,y*Hh*(1-.22*abs(x)**4)+Hh+sag,z*Wd*(1-.18*abs(x)**3)*wob]); N.append([x/L*.7,y/Hh,z/Wd]); U.append([u/6.28*1.1,v*.12])
    I=[]
    for j in range(b):
        for i in range(a): k=j*(a+1)+i; I+=[k,k+a+1,k+a+2,k,k+a+2,k+1]
    P=np.array(P); dent=np.sin(P[:,0]*21+seed)*np.cos(P[:,2]*17+1)*.010+np.sin(P[:,0]*47+P[:,2]*31)*.004; P[:,1]+=dent*(P[:,1]>.06); P[:,2]*=1+.05*np.sin(P[:,0]*19+2); N=smooth_normals(P.astype(np.float32),np.array(I)).astype(float); c=np.array(N).reshape(b+1,a+1,3); c[:,0]=c[:,-1]=nz(c[:,0]+c[:,-1]); N=c.reshape(-1,3); m.add('sack',P,I,nz(N),np.array(U)*2.,np.stack([np.clip(.45+P[:,1]/.19*.6,0,1),np.ones(len(P)),np.zeros(len(P))],1)); return m
def igel(low=False):
    m=M(); b=B(); k=1.45
    for R in((0,45,35),(0,165,35),(0,285,35)):
        t=T((0,.62,0),(0,0,0))@T((0,0,0),(0,R[1],0))@T((0,0,0),(0,0,R[2]+18)); q=B(); kasten(q,'igel',(k,.012,.12)); q2=B(); kasten(q2,'igel',(k,.12,.012)); b.merge(q,t@T((0,-.054,0))); b.merge(q2,t@T((0,0,-.054)))
        if not low: q3=B(); kasten(q3,'igel',(k,.012,.12)); b.merge(q3,t@T((0,.054,0)))
    hart(m,None,b); return m
def latten(low=False):
    m=M(); b=B(); r=np.random.RandomState(3)
    if low: q=B(); kasten(q,'latte',(.72,.05,1.96)); b.merge(q,T((0,.05,0)))
    else:
        for x in(-.24,.24): q=B(); kasten(q,'latte',(.06,.06,2.)); b.merge(q,T((x,.03,0)))
        for i in range(13):
            if r.rand()<.08: continue
            q=B(); kasten(q,'latte',(.72*r.uniform(.94,1.04),.022,.10)); b.merge(q,T((r.uniform(-.02,.02),.072,-.93+i*.155),(0,r.uniform(-2.5,2.5),r.uniform(-1,1))))
    hart(m,None,b,None,lambda p:np.clip(.4+p[:,1]*8,.4,1)); return m
def draht(low=False):
    m=M(); W=2.6; h=.95
    for z,l in((-.33,.12),(.33,-.12)) if not low else ((0,0),): P=[(-W/2,0,z),(W/2,0,z),(W/2,h,z+l),(-W/2,h,z+l)]; m.add('flora',P,[0,1,2,0,2,3],[0,.6,.8],uvr('draht',[0,1,1,0],[1,1,0,0]),[.8,1,0])
    if not low:
        P=[(-W/2,.62,-.42),(W/2,.62,-.42),(W/2,.62,.42),(-W/2,.62,.42)]; m.add('flora',P,[0,1,2,0,2,3],[0,1,0],uvr('draht',[0,1,1,0],[1,1,0,0]),[.8,1,0]); b=B()
        for x in(-1.25,1.25): q=B(); kasten(q,'stahl',(.03,1.25,.03)); b.merge(q,T((x,.6,0),(3,0,2)))
        hart(m,None,b)
    return m
def pfosten(low=False): m=M(); b=B(); kasten(b,'latte',(.10,1.3,.10)); hart(m,None,b,T((0,.6,0),(2,0,1))); return m
def stumpf(seed=1,h=.45,r0=.26,split=False,low=False):
    """a stump; split = a trunk broken off high up by a shell"""
    m=M(); r=np.random.RandomState(seed); n=6 if low else 11; k=3 if low else 6; P=[];U=[];N=[];C=[]
    for j in range(k+1):
        t=j/k
        for i in range(n+1):
            a=6.283*(i%n)/n; q=r0*(1+.6*(1-t)**6*(1+.4*np.sin(a*5+seed)))*(1-.22*t); y=h*t
            if j==k: rr=np.random.RandomState(seed*100+i%n); y+=(rr.uniform(-.05,.05) if not split else rr.uniform(-.25,.75)*min(1.2,h*.35))
            P.append([np.cos(a)*q,y-.08,np.sin(a)*q]); N.append([np.cos(a),0,np.sin(a)]); U.append([i/n*2,-y*.9]); C.append([.5+.4*t,1,0])
    I=[]
    for j in range(k):
        for i in range(n): a=j*(n+1)+i; b=a+n+1; I+=[a,b+1,a+1,a,b,b+1]
    m.add('rinde_fichte',P,I,N,np.array(U),C); top=np.array(P[-(n+1):]); c=top.mean(0)-[0,.1 if split else 0,0]; Q=np.concatenate([top,[c]]); m.add('splitter',Q,[q for i in range(n) for q in(i,n+1,i+1)],[0,1,0],Q[:,[0,2]]*3,[1,1,0]); return m
def ast(seed=1):
    """a fallen branch with twigs"""
    m=M(); r=np.random.RandomState(seed); b=B(); p=np.array([-.9,.04,0.]); q=[p]
    for i in range(3): q.append(q[-1]+[.6,r.uniform(-.01,.05),r.uniform(-.16,.16)])
    b.tube('rinde_fichte',q,.024,4)
    for i in range(6): t=r.uniform(.2,.95)*3; k=min(int(t),2); o=q[k]+(q[k+1]-q[k])*(t-k); s=r.choice([-1,1]); l=r.uniform(.3,.75); b.tube('rinde_fichte',[o,o+[l*.55,r.uniform(-.02,.10),s*l*.5],o+[l,r.uniform(-.02,.16),s*l*.75]],.011,3)
    hart(m,None,b); return m
def gitter(low=False): # piece of an iron fence
    m=M(); b=B()
    for y in(.25,1.15): q=B(); kasten(q,'stahl',(2.,.035,.03)); b.merge(q,T((0,y,0)))
    for i in range(0,15 if not low else 15,1 if not low else 2): q=B(); kasten(q,'stahl',(.018,1.3,.018)); b.merge(q,T((-.98+i*.14,.68,0)))
    hart(m,None,b); return m
def scherben(seed=1):
    m=M(); r=np.random.RandomState(seed); b=B(); [kasten_at(b,['putzstueck','putzstueck','ziegel','putzstueck','latte'][r.randint(5)],r) for i in range(17)]; hart(m,None,b); return m
def kasten_at(b,mat,r): q=B(); kasten(q,mat,(r.uniform(.05,.2),r.uniform(.02,.07),r.uniform(.04,.14))); b.merge(q,T((r.randn()*.45,.02,r.randn()*.45),(r.uniform(-15,15),r.uniform(0,360),r.uniform(-15,15))))
# name: (mesh, cheap mesh or None, near, far, tile)
def kinds():
    return {'fichte1':(fichte(18,.40,.20,1),fichte(18,.40,.20,1,True),46,150,25),'fichte2':(fichte(14.5,.30,.16,7),fichte(14.5,.30,.16,7,True),46,150,25),'fichte3':(fichte(20.5,.50,.24,12,dead=22),fichte(20.5,.50,.24,12,True),46,150,25),'jungf':(jung(3.6,4),jung(3.6,4,True),36,110,25),
     'buche1':(laubbaum(17,2),laubbaum(17,2,low=True),46,150,25),'buche2':(laubbaum(14,9,r0=.17,crown=.26,leaves=130),laubbaum(14,9,r0=.17,crown=.26,low=True),46,150,25),'birke':(laubbaum(13,5,'rinde_birke','rw',.12,.36,95,1.05,slim=.7),laubbaum(13,5,'rinde_birke','rw',.12,.36,size=1.05,low=True,slim=.7),46,150,25),
     'hasel':(busch(3,'hasel',2.5,1.1,17),busch(3,'hasel',2.5,1.1,17,True),30,85,25),'busch':(busch(8,'buche',1.5,.9,15,lean=.8),busch(8,'buche',1.5,.9,15,True,.8),28,75,25),'brombeere':(brombeere(),brombeere(low=True),26,60,25),'farn':(farn(),farn(low=True),24,55,25),
     'gras':(grasfleck(1,'gras',1.0,1.5,9,1.5),grasfleck(1,'gras',.98,1.9,3,1.0,True),30,90,20),'kurz':(grasfleck(2,'kurz',.38,.9,7,1.5),None,30,30,20),'kraut':(grasfleck(3,'kraut',.85,.95,6,1.0),grasfleck(3,'kraut',.85,1.1,2,.6,True),26,60,25),'streu':(streu(),None,24,24,25),'fern':(ferne(),None,420,420,100),
     'fels1':(kloben('fels',.85,3,2),kloben('fels',.85,3,1),34,110,25),'fels2':(kloben('fels',.5,5,2,.6),kloben('fels',.5,5,0,.6),28,80,25),'fels3':(kloben('fels',1.35,9,2,.8),kloben('fels',1.35,9,1,.8),40,150,25),
     'ast':(ast(),None,26,26,25),'stumpf':(stumpf(1),stumpf(1,low=True),30,70,25),'splitter1':(stumpf(3,2.4,.2,True),stumpf(3,2.4,.2,True,True),45,150,50),'splitter2':(stumpf(4,4.2,.24,True),stumpf(4,4.2,.24,True,True),45,150,50),
     'sack':(sack(),sack(True),24,120,25),'igel':(igel(),igel(True),40,150,50),'latten':(latten(),latten(True),22,60,25),'draht':(draht(),draht(True),40,110,50),'pfosten':(pfosten(),None,80,80,50),'gitter':(gitter(),gitter(True),30,80,50),
     'ziegel':(ziegel(1),ziegel(1,low=True),24,55,25),'ziegel2':(ziegel(6,22,sp=.8),ziegel(6,22,True,.8),24,55,25),'brocken':(brocken(2),brocken(2,True),28,75,25),'balken':(balken(1),balken(1,low=True),35,90,25),'scherben':(scherben(2),None,20,20,25)}
# picture, repeats per metre, tint, roughness, metal, moss on top
MATS_K={'rinde_fichte':('bark',1,(.74,.76,.80),1,0,.35),'rinde_buche':('bare',1,(.60,.60,.53),1,0,.25),'rinde_birke':('birke',1,(.80,.80,.78),1,0,.1),'fels':('rock',.45,(.78,.79,.80),1,0,.75),'ziegel':('brick',1.3,(.80,.74,.70),1,0,0),'putzstueck':('plaster',.6,(.66,.64,.60),1,0,0),'beton':('bare',.7,(.62,.61,.58),1,0,0),'stahl':('rust',1,(.55,.50,.48),1,.3,0),'igel':('rust',.8,(.34,.31,.30),1,.3,0),
 'kohle':('planks',1.1,(.30,.28,.27),1,0,0),'sack':('fabric',2.6,(.44,.40,.32),1,0,0),'latte':('planks',1.2,(.95,.90,.84),1,0,0),'splitter':('ply',1.2,(.95,.90,.80),1,0,0)}
if __name__=='__main__':
    for k,(a,b,*r) in kinds().items(): print(k,a.tris(),b.tris() if b else '-',len(a.m),r)
