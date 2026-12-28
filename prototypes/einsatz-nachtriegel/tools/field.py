# PROTOTYPE - NOT FOR PRODUCTION
"""An open-air level: terrain, plants, buildings and light baked into the vertices. usage: LEVEL=gehoeft|steinbruch field.py <assets dir>"""
import sys, os, json, time, re, numpy as np
from concurrent.futures import ProcessPoolExecutor
from glb import *
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; LEVEL=os.environ['LEVEL']
src=open(HERE+'/villa.py').read(); exec(src[src.index('MATS={'):src.index('RECT=[]')])
MATS.update({'crate':('ply',1.2,(.62,.58,.50),1.1,0),'grass':('tuft',1,(.74,.74,.68),1,0),'needle':('fir',1,(1.0,1.05,1.0),1,0),'hedge':('twig',1,(1.1,1.1,.95),1,0),'core':('ground',1,(.35,.40,.35),1,0),'bark':('bark',.9,(.75,.75,.75),1,0),
 'field':('ground',.35,(1.25,1.15,1.0),1,0),'gravel':('gravel',.4,(.72,.66,.58),1,0),'rock':('rock',.22,(.72,.72,.74),1,0),'roof':('roof',.45,(.75,.75,.75),1,0),'planks':('planks',.6,(.90,.86,.80),1,0),'hay':('hay',1.2,(1.25,1.12,.80),1,0),
 'car':('sheet',.4,(.32,.36,.41),.5,.2),'yellow':('paint',.5,(1.0,.66,.10),.8,0),'blue':('sheet',.45,(.34,.52,.72),.9,0),'rust':('rust',.4,(1,1,1),1,.2),'glass':('polymer',1,(.02,.03,.04),.2,.6),'stone':('stone',.45,(.80,.80,.80),1,0),'rubber':('polymer',2,(.10,.10,.10),1.2,0)})
X0,X1,Z0,Z1=-3,81,0,110; NX,NZ=X1-X0+1,Z1-Z0+1
rnd=np.random.RandomState({'gehoeft':3,'steinbruch':8}.get(LEVEL,5)); V=B(); SOLID=[]; LAMPS=[]; GRASS=[]
def solid(a,b,k='wall'): a,b=np.minimum(a,b),np.maximum(a,b); SOLID.append([round(float(x),2) for x in(*a,*b)]+[k])
def noise2(x,z,s,seed=0):
    r=np.random.RandomState(seed).rand(64,64); x=np.asarray(x)/s+100;z=np.asarray(z)/s+100; i=np.floor(x).astype(int);j=np.floor(z).astype(int);f=x-i;g=z-j;f=f*f*(3-2*f);g=g*g*(3-2*g); q=lambda a,b:r[a%64,b%64]
    return (q(i,j)*(1-f)+q(i+1,j)*f)*(1-g)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*g
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def dome(x,z,cx,cz,r,h,flat=.25): d=np.hypot(x-cx,z-cz)/r; return h*(1-ss(flat,1,d))
gx,gz=np.meshgrid(np.arange(X0,X1+1),np.arange(Z0,Z1+1))
def T3(x,y,z,rot=0,s=1.): return T((x,y,z),(0,rot,0),s)
def bx(m,a,b,bev=.02,div=1.,b_=None): a,b=np.minimum(a,b),np.maximum(a,b); (b_ or V).box(m,(np.array(a,float)+b)/2,np.array(b,float)-a,bev,1,div=div)
def quad(m,o,u,v,step=1.):
    o,u,v=(np.array(q,float) for q in(o,u,v)); a=max(1,int(np.linalg.norm(u)/step)); b=max(1,int(np.linalg.norm(v)/step)); n=np.cross(u,v);n/=np.linalg.norm(n)
    p=[o+u*i/a+v*j/b for j in range(b+1) for i in range(a+1)]; I=[]
    for j in range(b):
        for i in range(a): k=j*(a+1)+i; I+=[k,k+1,k+a+2,k,k+a+2,k+a+1]
    V.add(m,p,I,np.tile(n,(len(p),1)))
def lamp(x,y,z,c,I,r=.12): LAMPS.append((x,y,z,*[q*I for q in c],r))
WARM=(1,.62,.30); FLOOD=(1,.86,.62); COOL=(.72,.86,1.)
def put(b,sol,x,z,rot=0,k='soft'):
    y=hat(x,z); M=T3(x,y,z,rot); V.merge(b,M)
    for s in sol:
        c=np.array([(M@np.array([X,Y,Z,1]))[:3] for X in(s[0],s[3]) for Y in(s[1],s[4]) for Z in(s[2],s[5])]); solid(c.min(0),c.max(0),s[6] if len(s)>6 else k)
def tree(x,z,h):
    b=B(); y=hat(x,z)-.1; b.cyl('bark',(0,h*.47,0),.018*h+.04,h*.94,1,7); P=[];N=[];U=[];I=[]; n=int(16+h*2.3); a0=rnd.rand()*6.28
    for i in range(n):
        t=i/n; yb=h*(.13+.83*t**.92); L=(h*.27*(1-t)**.8+.30)*rnd.uniform(.82,1.12); up=.10+.55*t
        for q in range(4 if t<.8 else 3):
            a=a0+i*2.399+q*(6.283/(4 if t<.8 else 3))+rnd.uniform(-.25,.25); d=np.array([np.cos(a),0,np.sin(a)]); v=np.array([-d[2],0,d[0]]); w=L*.42; k=len(P); roll=rnd.uniform(-.35,.35); v=v+[0,roll,0]
            for j,(f,dy) in enumerate(((.02,0),(.52,up*.42),(1.,up*.35-.26))):
                c=d*L*f+[0,yb+dy*L,0]
                for sg in(-1,1): P.append(c+v*w*sg-[0,.10*L*f,0]); U.append([.5+.5*sg,1-f*.98]); m=d*.55+[0,.8,0]; N.append(m/np.linalg.norm(m))
            for j in(0,2): I+=[k+j,k+j+1,k+j+3,k+j,k+j+3,k+j+2]
    b.add('needle',np.array(P),I,np.array(N),np.array(U)); V.merge(b,T3(x,y,z)); solid((x-.17,y,z-.17),(x+.17,y+h*.6,z+.17))
CLEAR=[] # firing positions stay open enough to lie down and look out
def tufts(pts,h0,h1,w):
    P=[];N=[];U=[];I=[]
    for x,y,z in pts:
        if any((x-a)**2+(z-b)**2<c*c for a,b,c in CLEAR): continue
        a=rnd.rand()*3.14; h=rnd.uniform(h0,h1); d=np.array([np.cos(a),0,np.sin(a)])*w*rnd.uniform(.8,1.2)/2; lean=np.array([rnd.randn(),0,rnd.randn()])*h*.16; o=np.array([x,y-.04,z]); k=len(P); P+=[o-d,o+d,o+d+lean+[0,h,0],o-d+lean+[0,h,0]]; f=rnd.rand()<.5; U+=[[f,1],[1-f,1],[1-f,0],[f,0]]; N+=[[0,1,0]]*4; I+=[k,k+1,k+2,k,k+2,k+3]
    V.add('grass',P,I,np.array(N,float),np.array(U,float))
def grass(x0,z0,x1,z1,dens=3.6,tall=True):
    n=int((x1-x0)*(z1-z0)*dens); x=rnd.uniform(x0,x1,n);z=rnd.uniform(z0,z1,n); tufts(np.stack([x,hat(x,z),z],1),.62 if tall else .16,1.05 if tall else .36,1.25 if tall else .6)
    if tall: GRASS.append([x0,z0,x1,z1])
def o_side(x,z,x0,z0,d): return -(x-x0)*d[1]+(z-z0)*d[0]+1e-6
def hedge(x0,z0,x1,z1,h=1.7,w=.9):
    L=np.hypot(x1-x0,z1-z0); n=int(L*34); t=rnd.rand(n); d=np.array([x1-x0,z1-z0])/L; o=rnd.uniform(-.5,.5,n)*w; X=x0+d[0]*t*L-d[1]*o; Z=z0+d[1]*t*L+d[0]*o; yy=rnd.rand(n)**.7*h; P=[];N=[]
    U=[];I=[]
    for x,y,z in zip(X,hat(X,Z)+yy,Z):
        g=rnd.randn(3); g/=np.linalg.norm(g); f=np.cross(g,rnd.randn(3)); f/=np.linalg.norm(f); q=rnd.uniform(.34,.52); c=np.array([x,y,z]); k=len(P); P+=[c-g*q-f*q,c+g*q-f*q,c+g*q+f*q,c-g*q+f*q]; U+=[[0,1],[1,1],[1,0],[0,0]]; I+=[k,k+1,k+2,k,k+2,k+3]; nn=np.array([-(d[1])*np.sign(o_side(x,z,x0,z0,d)),.7,d[0]*np.sign(o_side(x,z,x0,z0,d))]); N+=[nn/np.linalg.norm(nn)]*4
    V.add('hedge',P,I,np.array(N),np.array(U,float)); m=max(1,int(L/2))
    for i in range(m):
        a=np.array([x0,z0])+d*L*i/m;b=np.array([x0,z0])+d*L*(i+1)/m; y=float(hat(*(a+b)/2)); lo=np.minimum(a,b)-w*.32*np.abs([d[1],d[0]]);hi=np.maximum(a,b)+w*.32*np.abs([d[1],d[0]]); bx('core',(lo[0],y-.1,lo[1]),(hi[0],y+h*.86,hi[1]),.1,1); solid((lo[0],y,lo[1]),(hi[0],y+h*.92,hi[1]),'soft')
# ---------- things ----------
def bale():
    b=B(); b.cyl('hay',(0,.68,0),.68,1.2,0,18,.06); return b,[(-.6,0,-.6,.6,1.3,.6)]
def pile(n=5,L=2.4):
    b=B()
    for j in range(3):
        for i in range(n-j): b.cyl('bark',((i-(n-j-1)/2)*.32,.17+j*.27,rnd.uniform(-.06,.06)),.16,L,2,9,.01)
    return b,[(-n*.16,0,-L/2,n*.16,.95,L/2)]
def crate(s=.9):
    b=B(); h=s/2; b.box('crate',(0,h,0),(s-.06,s-.04,s-.06),.01)
    for x in(-1,1):
        for z in(-1,1): b.box('crate',(x*(h-.04),h,z*h),(.09,s,.04),.006); b.box('crate',(x*h,h,z*(h-.04)),(.04,s,.09),.006)
        for y in(.05,s-.05): b.box('crate',(0,y,x*h),(s,.09,.035),.006); b.box('crate',(x*h,y,0),(.035,.09,s),.006)
    return b,[(-h,0,-h,h,s,h)]
def barrel(m='rust'):
    b=B(); b.lathe(m,[(0,0),(.28,0),(.285,.28),(.297,.30),(.285,.32),(.285,.57),(.297,.59),(.285,.61),(.29,.87),(.27,.86),(0,.86)],n=18); return b,[(-.27,0,-.27,.27,.88,.27)]
def wheel(b,x,z,r,w=.24): b.cyl('rubber',(x,r,z),r,w,0,20,.03); b.cyl('steel',(x,r,z),r*.55,w+.02,0,14,.01)
def van(m='car'):
    b=B(); side=[(-2.55,.42),(2.2,.42),(2.45,.55),(2.45,.95),(2.2,1.08),(1.55,1.22),(.95,1.98),(.75,2.05),(-2.45,2.05),(-2.55,1.9)]; b.prism(m,[(z,y) for z,y in side],-.95,.95,.05,T((0,0,0),(0,-90,0)))
    q=lambda *a:b.box('glass',*a)
    for s in(-1,1): b.prism('glass',[(1.45,1.2),(.92,1.86),(.35,1.86),(.35,1.2)],s*.955-.006,s*.955+.006,.002,T((0,0,0),(0,-90,0))); b.box('black',(s*.955,.75,-.6),(.02,.06,3.0),.004)
    p=np.array([[-.82,1.27,1.52],[.82,1.27,1.52],[.76,1.93,1.0],[-.76,1.93,1.0]])+[0,.02,.03]; b.add('glass',p,[0,1,2,0,2,3])
    for s in(-1,1): b.box('white',(s*.72,.82,2.46),(.3,.16,.03),.01); b.box('fabric_red',(s*.82,1.0,-2.56),(.12,.34,.03),.01); [wheel(b,s*.86,z,.36) for z in(1.55,-1.6)]
    b.box('black',(0,.48,2.47),(1.8,.2,.08),.02); return b,[(-.95,0,-2.55,.95,2.05,1.0),(-.95,0,1.0,.95,1.2,2.45)]
def tractor():
    b=B(); b.box('blue',(0,1.05,.85),(.72,.62,1.6),.08,2); b.box('black',(0,.75,0),(.5,.4,3.0),.05); b.box('blue',(0,1.1,-.75),(1.0,.35,1.2),.06); b.box('black',(0,1.45,-.7),(.5,.5,.12),.04)
    for x in(-.55,.55):
        for z in(-1.2,.0): b.box('black',(x,1.85,z),(.06,1.3,.06),.01)
    b.box('blue',(0,2.52,-.6),(1.35,.08,1.5),.03); b.cyl('black',(.3,1.75,1.1),.035,.9,1,8)
    for s in(-1,1): wheel(b,s*.82,-.75,.78,.4); wheel(b,s*.68,1.25,.42,.26)
    return b,[(-1,0,-1.55,1,1.5,1.7)]
def container(m,L=6.0):
    b=B(); b.box(m,(0,1.3,0),(L-.1,2.5,2.34),.02,div=1.)
    for x in np.arange(-L/2+.16,L/2-.1,.28):
        for s in(-1,1): b.box(m,(x,1.3,s*1.19),(.14,2.36,.05),.012,div=.9)
    for x in(-L/2,L/2):
        for z in(-1.2,1.2): b.box(m,(x,1.3,z),(.12,2.6,.12),.01,div=.9)
    for k in(-.55,-.2,.2,.55): b.cyl('steel',(L/2+.03,1.3,k),.018,2.4,1,6)
    return b,[(-L/2,0,-1.22,L/2,2.6,1.22,'wall')]
def excavator():
    b=B()
    for s in(-1,1): b.box('black',(s*1.0,.42,0),(.5,.8,3.4),.2,3)
    b.box('yellow',(0,1.45,-.3),(2.3,1.0,2.7),.12,2,div=.3); b.box('yellow',(-.65,2.3,.55),(.95,1.5,1.3),.06,2,div=.3); b.box('glass',(-.65,2.4,.58),(.97,1.0,1.2),.04); b.tube('yellow',[(.45,1.8,.8),(.45,3.6,2.4),(.45,4.1,3.6),(.45,3.4,4.7)],.17,8); b.tube('yellow',[(.45,3.5,4.6),(.45,1.6,5.2)],.13,8); b.box('steel',(.45,1.0,5.1),(1.0,.8,.7),.1,2)
    return b,[(-1.25,0,-1.75,1.25,2.6,1.7),(0,0,4.6,1,1.5,5.5)]
def mast(x,z,h,c,I,tx,tz):
    y=hat(x,z); V.cyl('steel',(x,y+h/2,z),.06,h,1,8); d=np.array([tx-x,0.,tz-z]);d/=np.linalg.norm(d); p=np.array([x,y+h,z])+d*.2; bx('black',p-[.25,.16,.16],p+[.25,.16,.16],.03); bx('glow_cool',p+d*.12-[.18,.2,.1],p+d*.12+[.18,-.1,.1],.01); lamp(p[0]+d[0]*.5,p[1]-.35,p[2]+d[2]*.5,c,I); solid((x-.1,y,z-.1),(x+.1,y+h,z+.1),'soft')
def wallrow(x0,z0,x1,z1,h=1.1,m='stone',w=.4):
    L=np.hypot(x1-x0,z1-z0); n=max(1,int(L/3)); d=np.array([x1-x0,z1-z0])/L
    for i in range(n):
        a=np.array([x0,z0])+d*L*i/n;b=np.array([x0,z0])+d*L*(i+1)/n; hh=h*rnd.uniform(.9,1.06); lo=np.minimum(a,b)-w/2*np.abs([d[1],d[0]]);hi=np.maximum(a,b)+w/2*np.abs([d[1],d[0]]); y=float(hat(*(a+b)/2)); bx(m,(lo[0],y-.3,lo[1]),(hi[0],y+hh,hi[1]),.04,.8); solid((lo[0],y,lo[1]),(hi[0],y+hh,hi[1]),'soft')
def forest(n,ok,hmin=6,hmax=11,gap=2.4):
    P=[]; k=0
    while len(P)<n and k<n*40:
        k+=1; x,z=rnd.uniform(X0+1,X1-1),rnd.uniform(1,Z1-1)
        if ok(x,z) and all((x-a)**2+(z-b)**2>gap*gap for a,b in P): P.append((x,z)); tree(x,z,rnd.uniform(hmin,hmax))
def window(x,z,face,y=1.0,w=1.1,h=1.25,on=True):
    b=B(); b.box('trim',(0,h/2,0),(w+.16,h+.16,.08),.01); b.box('glow_warm' if on else 'glass',(0,h/2,.03),(w,h,.05),.004); b.box('trim',(0,h/2,.06),(.05,h,.03),.004); b.box('trim',(0,h*.62,.06),(w,.04,.03),.004); V.merge(b,T3(x,y,z,face))
exec(open(HERE+f'/levels/{LEVEL}.py').read())
# ---------- the valley: everything south of ZC moves GAP metres away and RISE metres up ----------
def shift(p,z): s=np.asarray(z)>ZC; p=np.array(p,float); p[...,1]+=s*RISE; p[...,2]+=s*GAP; return p
for k,L in V.m.items():
    for i,p in enumerate(L[0]):
        c=np.repeat(p[:,2].reshape(-1,4).mean(1),4) if k=='grass' else np.full(len(p),p[:,2].mean()); L[0][i]=shift(p,c)
for s in SOLID:
    if (s[2]+s[5])/2>ZC: s[1]=round(s[1]+RISE,2); s[4]=round(s[4]+RISE,2); s[2]=round(s[2]+GAP,2); s[5]=round(s[5]+GAP,2)
LAMPS=[(l[0],l[1]+RISE,l[2]+GAP,*l[3:]) if l[2]>ZC else l for l in LAMPS]
GRASS=[[g[0],g[1]+GAP,g[2],g[3]+GAP] if (g[1]+g[3])/2>ZC else g for g in GRASS]
def slope_(t): return RISE*t**2.2-DEEP*np.sin(np.pi*t)
def land(x,z):
    """height anywhere in the world"""
    x=np.asarray(x,float); z=np.asarray(z,float); xf=np.clip(x,X0,X1); t=np.clip((z-ZC)/GAP,0,1); zf=np.where(z<ZC,np.clip(z,Z0,ZC),np.clip(z-GAP,ZC,Z1)); mid=np.sin(np.pi*t)
    E=hat(xf,zf)*(1-mid*.8)+slope_(t)+mid*(noise2(x,z,34,21)*5+noise2(x,z,11,22)*1.2-2.5)
    W=slope_(t)+noise2(x,z,62,23)*15+noise2(x,z,24,24)*4-3+ss(50,190,np.abs(x-39))*20+ss(0,120,-z)*24
    d=np.hypot(np.maximum(np.maximum(X0-x,x-X1),0),np.maximum(np.maximum(-z,z-Z1-GAP),0)); k=ss(0,50,d); return E*(1-k)+W*k
def inside(x,z,m=0.): return (x>X0+m)&(x<X1-m)&(((z>Z0+m)&(z<ZC-m))|((z>ZC+GAP+m)&(z<Z1+GAP-m)))
FS=4; FX=np.arange(-183,262,FS); FZ=np.arange(-160,Z1+GAP+90,FS); FGX,FGZ=np.meshgrid(FX,FZ); FAR=land(FGX,FGZ)
def fartree(x,z,h):
    b=B(); y=float(land(x,z))-.2; r=.02*h+.05; q=np.arange(5)*1.2566; c=np.stack([np.cos(q),0*q,np.sin(q)],1); j=np.arange(5); b.add('bark',np.concatenate([c*r,c*r*.3+[0,h*.9,0]]),np.stack([j,j+5,(j+1)%5,(j+1)%5,j+5,(j+1)%5+5],1),np.concatenate([c,c]),np.concatenate([np.stack([j/2,0*j],1),np.stack([j/2,0*j+h*.4],1)])); P=[];N=[];U=[];I=[]; a0=rnd.rand()*6.28; n=int(6+h*.35)
    for i in range(n):
        t=i/n; yb=h*(.10+.84*t); L=h*.30*(1-t)**.8+.45
        for q in range(4):
            a=a0+i*2.399+q*1.571; d=np.array([np.cos(a),0,np.sin(a)]); v=np.array([-d[2],rnd.uniform(-.3,.3),d[0]]); w=L*.62; k=len(P)
            for f,dy in((.0,.10),(1.,-.22)):
                for sg in(-1,1): P.append(d*L*f+[0,yb+dy*L,0]+v*w*sg); U.append([.5+.5*sg,1-f]); m=d*.6+[0,.8,0]; N.append(m/np.linalg.norm(m))
            I+=[k,k+1,k+3,k,k+3,k+2]
    b.add('needle',np.array(P),I,np.array(N),np.array(U)); V.merge(b,T3(x,y,z))
def farwood(n):
    P=np.zeros((0,2)); k=0
    while len(P)<n and k<n*60:
        k+=1; x=rnd.uniform(-130,208); z=rnd.uniform(-110,Z1+GAP+50)
        if inside(x,z,-1.5) or (0<=x<=81 and Z0<=z<=ZC+4): continue
        near=max(X0-x,x-X1,0,-z,z-Z1-GAP); mid=X0-2<x<X1+2 and ZC<z<ZC+GAP
        if noise2(x,z,30,31)*.7+noise2(x,z,9,32)*.3<(.60 if mid else .36+.0012*near): continue
        h=rnd.uniform(7,14)
        if mid: t=(z-ZC)/GAP; h=min(h,RISE*t-1.0-float(land(x,z))) # never into the line of sight
        if h<3 or len(P) and ((P-[x,z])**2).sum(1).min()<9: continue
        P=np.vstack([P,[x,z]]); fartree(x,z,h)
farwood(1100)
# ---------- ground ----------
TINT=[]
def put_ground(P,q,mat,tint):
    n=smooth_normals(P.astype(np.float32),q.reshape(-1))
    for m in sorted(set(mat)): f=q[mat==m]; u,inv=np.unique(f,return_inverse=True); at=sum(len(a) for a in V.m[m][0]) if m in V.m else 0; TINT.append((m,at,tint[u])); V.add(m,P[u],inv.reshape(-1),n[u],P[u][:,[0,2]])
def block(a,b,dz,dy):
    st=.5; xs=np.arange(X0,X1+.01,st); zs=np.arange(a,b+.01,st); GX,GZ=np.meshgrid(xs,zs); P=np.stack([GX,hat(GX,GZ),GZ],-1).reshape(-1,3); w=len(xs)
    i=(np.arange(len(zs)-1)[:,None]*w+np.arange(w-1)).reshape(-1); q=np.stack([i,i+w,i+w+1,i,i+w+1,i+1],1); cm=P[q[:,0]]+[st/2,0,st/2]; y=P[q].reshape(-1,6,3)[:,:,1]; mat,_=paint(cm[:,0],cm[:,2],y.max(1)-y.min(1)); tint=paint(P[:,0],P[:,2],np.zeros(len(P)))[1]
    put_ground(P+[0,dy,dz],q,mat,tint); R=np.arange(len(P)).reshape(len(zs),w) # a skirt hides the seam to the coarse land
    for e in(R[0],R[-1][::-1],R[:,0][::-1],R[:,-1]): S=P[e]+[0,dy,dz]; k=len(S); j=np.arange(k-1); V.add(mat[0],np.concatenate([S,S-[0,3,0]]),np.stack([j,j+1,j+k+1,j,j+k+1,j+k],1),np.tile([0,1.,0],(2*k,1)),np.concatenate([S,S])[:,[0,2]])
block(Z0,ZC,0,0); block(ZC,Z1,GAP,RISE)
def vista():
    w=len(FX); P=np.stack([FGX,FAR-1.2*inside(FGX,FGZ,.1),FGZ],-1).reshape(-1,3); i=(np.arange(len(FZ)-1)[:,None]*w+np.arange(w-1)).reshape(-1); c=P[i]+[FS/2,0,FS/2]; i=i[~(inside(c[:,0]-FS/2+.01,c[:,2]-FS/2+.01,-.02)&inside(c[:,0]+FS/2,c[:,2]+FS/2,-.02))]
    q=np.stack([i,i+w,i+w+1,i,i+w+1,i+1],1); y=P[q].reshape(-1,6,3)[:,:,1]; steep=y.max(1)-y.min(1)>FS*.75; n=noise2(P[:,0],P[:,2],38,41)*.6+noise2(P[:,0],P[:,2],9,42)*.4
    put_ground(P,q,np.where(steep&(LEVEL=='steinbruch'),'rock','field'),np.stack([.62+.55*n,.74+.45*n,.50+.35*n],-1))
vista()
# ---------- light ----------
VP=V.prims(); vtx=np.concatenate([p.pos for p in VP]); vn=np.concatenate([p.nrm for p in VP]); vm=np.concatenate([[k]*len(p.pos) for k,p in enumerate(VP)]); off=np.cumsum([0]+[len(p.pos) for p in VP]); tri=np.concatenate([p.idx.reshape(-1,3)+o for p,o in zip(VP,off)]); solidtri=np.array([VP[m].mat not in GLOW and VP[m].mat not in('grass','hedge') for m in vm[tri[:,0]]])
MOON=np.array([.45,.62,.52]); MOON/=np.linalg.norm(MOON); MCOL=np.array([.46,.58,.86])*.62; SKY=np.array([.12,.16,.24])*.62; GOLD=False; DIM=1.
SUN=np.array([.86,.27,-.35]); SUN/=np.linalg.norm(SUN); SCOL=np.array([1.,.50,.19])*3.5
def evening(): global MOON,MCOL,GOLD,DIM; MOON=SUN; MCOL=SCOL; GOLD=True; DIM=.5
def sky(w):
    if not GOLD: return np.tile(SKY,(len(w),1))
    y=np.clip(w[:,1:2],0,1); t=np.clip(w@SUN,0,1)[:,None]; return (np.array([.62,.44,.32])*(1-y)**2.5+np.array([.20,.27,.40])*(1-(1-y)**2.5)+np.array([1.,.52,.20])*t**6*.9)*.62
_s=[]
def sc():
    if not _s:
        from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
        s=rtcore_scene.EmbreeScene(); m=TriangleMesh(s,vtx[tri[solidtri]].astype(np.float32)); _s.extend([s,m])
    return _s[0]
def occ(O,D,far): return sc().run(O.astype(np.float32),D.astype(np.float32),dists=np.broadcast_to(np.float32(far),len(O)).astype(np.float32),query='OCCLUDED')>=0
def light(a):
    P,N,seed,ns,full=a; r=np.random.RandomState(seed); E=np.zeros((len(P),3)); O=P+N*.03
    nd=np.clip(N@MOON,0,None) if not full else np.full(len(P),0. if GOLD else .45) # what moves gets the evening sun in the shader
    for k in range(4): d=MOON+r.randn(len(P),3)*.02; d/=np.linalg.norm(d,axis=1,keepdims=True); E+=(~occ(O,d,150))[:,None]*nd[:,None]*MCOL/4
    A=np.zeros((len(P),3))
    for k in range(ns):
        d=r.randn(len(P),3); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d+N if not full else d*[1,0,1]+[0,1,0]*np.abs(d); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; A+=((d[:,1]>0)*(~occ(O,d,30)))[:,None]*sky(d)/ns
    E+=A+(np.array([.20,.15,.12])*.5 if GOLD else SKY*.12)
    for L in LAMPS:
        c=np.array(L[:3]); I=np.array(L[3:6])*DIM; v=c-P; l2=(v*v).sum(1); g=np.where(l2<34**2)[0]
        if not len(g): continue
        for k in range(3):
            q=c+r.randn(len(g),3)*L[6]-O[g]; l=np.linalg.norm(q,axis=1); q/=l[:,None]; cs=np.clip((q*N[g]).sum(1),0,None) if not full else np.full(len(g),.5); cs=cs*.93+.07; fade=np.clip(1-l/34,0,1); E[g]+=((~occ(O[g],q,l-.05))*cs*fade/(l*l+.3))[:,None]*I/3
        E[g]+=(.010*np.clip(1-np.sqrt(l2[g])/20,0,1))[:,None]*I
    return E
def sunny(P):
    r=np.random.RandomState(1); v=np.zeros(len(P))
    for k in range(8): d=SUN+r.randn(len(P),3)*.02; d/=np.linalg.norm(d,axis=1,keepdims=True); v+=(~occ(P+r.uniform(-.2,.2,P.shape),d,150))/8
    return v
def main():
    t=time.time(); print(LEVEL,'verts',len(vtx),'tris',len(tri),'solids',len(SOLID),'lamps',len(LAMPS),flush=True)
    def run(ex,P,N,ns,full): c=np.array_split(np.arange(len(P)),32); return np.concatenate(list(ex.map(light,[(P[i].astype(float),N[i].astype(float),k,ns,full) for k,i in enumerate(c)])))
    px,pz=np.meshgrid(np.arange(X0,X1+1),np.arange(Z0,Z1+1)); g=hat(px,pz); g=g+(pz>ZC)*RISE; pp=np.concatenate([np.stack([px,g+y,pz+(pz>ZC)*GAP],-1).reshape(-1,3) for y in(.4,1.4)])
    from PIL import Image; VH=int(np.ceil(len(vtx)/1024)); vuv=np.stack([(np.arange(len(vtx))%1024+.5)/1024,(np.arange(len(vtx))//1024+.5)/VH],1)
    def bake(tag):
        with ProcessPoolExecutor(4) as ex: E=run(ex,vtx,vn,40,False); PR=run(ex,pp,np.tile([0,1.,0],(len(pp),1)),40,True); vis=np.concatenate(list(ex.map(sunny,np.array_split(pp,16)))) if GOLD else None
        for k,p in enumerate(VP):
            for m,at,tn in TINT:
                if m==p.mat: E[off[k]+at:off[k]+at+len(tn)]*=tn
        q=np.zeros((VH*1024,4)); q[:,3]=1; q[:len(E),:3]=np.clip(np.sqrt(np.clip(E,0,4)/4),0,1); Image.fromarray((q.reshape(VH,1024,4)*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/level/{LEVEL}{tag}_v.png')
        J={'probes':{'x0':X0,'z0':Z0,'step':1,'nx':NX,'nz':NZ,'rgb':[round(float(c),3) for c in PR.reshape(-1)]}}
        if GOLD: J['sun']={'dir':[round(float(v),4) for v in SUN],'col':[float(v) for v in SCOL],'vis':[round(float(v),2) for v in vis]}
        print(tag or 'night',round(time.time()-t,1),flush=True); return J
    night=bake(''); evening(); json.dump(bake('_gold'),open(f'{OUT}/level/{LEVEL}_gold.json','w'),separators=(',',':'))
    cen=vtx[tri].mean(1); S=21; cz=np.where(cen[:,2]>ZC+GAP,cen[:,2]-GAP,cen[:,2]); key=np.where(inside(cen[:,0],cen[:,2]),((cen[:,0]-X0)//S).astype(int).clip(0,3)*10+((cz-Z0)//S).astype(int).clip(0,5),1000+((cen[:,0]+183)//112).astype(int)*10+((cen[:,2]+160)//112).astype(int)); tm=vm[tri[:,0]]; ms={}
    for k in sorted(set(key)):
        L=[]
        for m in sorted(set(tm[key==k])): f=tri[(key==k)&(tm==m)]; u,inv=np.unique(f,return_inverse=True); L.append(Prim('V_'+VP[m].mat,vtx[u],inv.reshape(-1),vn[u],VP[m].uv[u-off[m]],uv2=vuv[u]))
        ms[f'feld_{k}']=L
    write_glb(f'{OUT}/level/{LEVEL}.glb',ms); used={p.mat for p in VP}
    json.dump({'rooms':{},'doors':[],'glass':[],'solids':SOLID,'grass':GRASS,'grid':[(X1-X0)*4+1,(Z1-Z0)*4+1],'height':{'x0':X0,'z0':Z0,'nx':NX,'nz':NZ,'h':[round(float(v),3) for v in g.reshape(-1)]},
      'gap':{'z':ZC,'len':GAP},'far':{'x0':int(FX[0]),'z0':int(FZ[0]),'step':FS,'nx':len(FX),'nz':len(FZ),'h':[round(float(v),2) for v in FAR.reshape(-1)]},
      'mats':{k:{'tex':v[0],'scale':v[1],'tint':v[2],'rough':v[3],'metal':v[4],'glow':GLOW.get(k,0),'two':int(k in('grass','needle','hedge'))} for k,v in MATS.items() if k in used},**night},open(f'{OUT}/level/{LEVEL}.json','w'),separators=(',',':')); print('done',round(time.time()-t,1))
def look():
    J=json.load(open(HERE+'/../data/sniper.json'))['maps'][LEVEL]
    from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
    s=rtcore_scene.EmbreeScene(); ok=np.array([VP[m].mat!='grass' for m in vm[tri[:,0]]]); keep=TriangleMesh(s,vtx[tri[ok]].astype(np.float32))
    for sp in J['spots']:
        for eye in(.42,1.0):
            out=[]
            for m in J['mark']:
                k=0;n=0
                for dx,dz in((0,0),(1.2,-1),(-1.2,-1),(0,-2.2),(0,1.2)):
                    x,z=sp[0]+dx,sp[1]+dz; o=np.array([x,float(hat(x,z-GAP))+RISE+eye,z])
                    for h in(.9,1.2,1.6): e=np.array([m[0],float(hat(m[0],m[1]))+h,m[1]]); d=e-o; l=np.linalg.norm(d); n+=1; k+=int(s.run(o[None].astype(np.float32),(d/l)[None].astype(np.float32),dists=np.array([l-.3],np.float32),query='OCCLUDED')[0]<0)
                out.append(f'{k}/{n}')
            print('look',sp[3],'eye',eye,'dist',round(l),out)
if __name__=='__main__': look() if os.environ.get('LOOK') else main()
