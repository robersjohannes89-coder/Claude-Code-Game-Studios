# PROTOTYPE - NOT FOR PRODUCTION
"""More long guns -> kompakt, bullpup, kampf, mg, pdw .glb. Forward is -Z, metres; the grip sits where the other guns have it.
usage: arms.py <out dir> [gun ...]"""
import sys, io, json, contextlib, numpy as np
from glb import *
fine()
src=open(__file__.replace('arms.py','models.py')).read(); exec(src[:src.index("W=lambda n")].replace('OUT=sys.argv[1]','')); OUT=sys.argv[1]
G,D,K,S,N='gun_metal','gun_poly','gun_dark','gun_steel','gun_tan'
PARTS={}
def ccw(p): p=[tuple(q) for q in p]; return p if area(p)>0 else p[::-1]
def bridge(outer,hole):
    """join a clockwise hole into a counterclockwise outline by a zero width cut"""
    m=int(np.argmax(hole[:,0])); M=hole[m]; n=len(outer); best=(1e9,None)
    for i in range(n):
        a,b=outer[i],outer[(i+1)%n]
        if (a[1]>M[1])==(b[1]>M[1]): continue
        x=a[0]+(M[1]-a[1])/(b[1]-a[1])*(b[0]-a[0])
        if M[0]-1e-9<=x<best[0]: best=(x,i if a[0]>b[0] else (i+1)%n)
    I=np.array((best[0],M[1])); j=best[1]; P=outer[j]; tri=[M,I,P] if (I[0]-M[0])*(P[1]-M[1])-(I[1]-M[1])*(P[0]-M[0])>0 else [M,P,I]
    cr=lambda u,v,q:(v[0]-u[0])*(q[1]-u[1])-(v[1]-u[1])*(q[0]-u[0]); low=1e9
    for k in range(n):
        q=outer[k]
        if k!=best[1] and all(cr(tri[t],tri[(t+1)%3],q)>1e-12 for t in range(3)):
            an=abs(np.arctan2(q[1]-M[1],q[0]-M[0]))
            if an<low: low,j=an,k
    for k in range(n): # a point already used by a cut is there twice: take the copy that opens towards the hole
        if np.abs(outer[k]-outer[j]).max()<1e-12:
            u,v,w=outer[k-1],outer[k],outer[(k+1)%n]; a,b=cr(u,v,M)>0,cr(v,w,M)>0
            if (a and b) if cr(u,v,w)>0 else (a or b): j=k; break
    h=np.roll(hole,-m,0); return np.concatenate([outer[:j+1],h,h[:1],outer[j:]])
def slab(b,mat,poly,x0,x1,b0=.0015,b1=None,holes=(),hm=None):
    """a side view outline (z forward, y) extruded from x0 to x1, separate bevels on both faces, with holes that have their own walls"""
    b1=b0 if b1 is None else b1; M=np.eye(4); M[:3,:3]=np.array([[0,0,1.],[0,1,0],[-1,0,0]]); poly=np.array(ccw(poly),float)
    ring,most=round_poly(poly,max(b0,b1,.0003)*1.3); lim=max(most,.0001); b0=min(max(b0,1e-5),lim,(x1-x0)*.45); b1=min(max(b1,1e-5),lim,(x1-x0)*.45); poly=ring(0); n=len(poly)
    e=np.roll(poly,-1,0)-poly; en=np.stack([e[:,1],-e[:,0]],1); en/=np.linalg.norm(en,axis=1,keepdims=True)+1e-12; pn=np.roll(en,1,0); soft=(en*pn).sum(1)>np.cos(np.radians(42)); av=en+pn; av/=np.linalg.norm(av,axis=1,keepdims=True)+1e-12
    def put(m,p,i,nn): p=np.asarray(p,float); u=boxuv(p,nn); b.add(m,p@M[:3,:3].T,np.asarray(i),nn@M[:3,:3].T,u)
    k=lambda v:4 if v>=.0025 else 3 if v>=.0012 else 2 if v>=.0006 else 1
    rings=[(b0*(1-np.sin(t)),x0+b0*(1-np.cos(t)),np.sin(t),-np.cos(t)) for t in np.linspace(0,np.pi/2,k(b0)+1)]+[(b1*(1-np.sin(t)),x1-b1*(1-np.cos(t)),np.sin(t),np.cos(t)) for t in np.linspace(0,np.pi/2,k(b1)+1)[::-1]]
    A=np.where(soft[:,None],av,en); nx=np.roll(np.arange(n),-1); Bn=np.where(soft[nx][:,None],av[nx],en); P=[];N=[]
    for ins,z,c,w in rings:
        q=ring(ins); P+=[np.column_stack([q,np.full(n,z)]),np.column_stack([q[nx],np.full(n,z)])]; N+=[np.column_stack([A*c,np.full(n,w)]),np.column_stack([Bn*c,np.full(n,w)])]
    a=np.arange(n); I=[np.stack([o+a,o+n+a,o+3*n+a,o+a,o+3*n+a,o+2*n+a],1).reshape(-1) for o in range(0,2*n*(len(rings)-1),2*n)]
    put(mat,np.concatenate(P),np.concatenate(I),np.concatenate(N))
    H=[np.array(ccw(h),float) for h in holes]
    for z,ins,sg in((x0,b0,-1),(x1,b1,1)):
        q=ring(ins); ar=area(q)
        for h in sorted(H,key=lambda h:-h[:,0].max()): q=bridge(q,h[::-1]); ar-=area(h)
        tri=earclip(q); t=q[tri]; got=abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0])).sum()/2
        if abs(got-ar)>.03*ar+1e-9: print('cap does not fit',mat,round(got/ar,3))
        put(mat,np.column_stack([q,np.full(len(q),z)]),(tri if sg>0 else tri[:,::-1]).reshape(-1),np.tile([0,0,sg*1.],(len(q),1)))
    for h in H:
        for i in range(len(h)):
            p,q=h[i],h[(i+1)%len(h)]; d=q-p; d/=np.linalg.norm(d); nn=np.array([-d[1],d[0],0])
            put(hm or mat,[(p[0],p[1],x1),(p[0],p[1],x0),(q[0],q[1],x0),(q[0],q[1],x1)],[0,2,1,0,3,2],np.tile(nn,(4,1)))
def rect(z0,z1,y0,y1): return [(z0,y0),(z1,y0),(z1,y1),(z0,y1)]
def recv(b,mat,poly,w,holes,xin=-.002,bev=.003,cx=0,lholes=(),xl=None):
    """receiver with real recesses: core in the middle, outer layers with the openings, dark back walls"""
    x0=cx-w/2
    if lholes:
        slab(b,mat,poly,x0,cx+xl,bev,0,lholes,K); x0=cx+xl
    slab(b,mat,poly,x0,cx+xin,0 if lholes else bev,0); slab(b,mat,poly,cx+xin,cx+w/2,0,bev,holes,K)
    for hs,x in((holes,cx+xin+.0002),)+(((lholes,cx+xl-.0002),) if lholes else ()):
        for h in hs:
            c=np.mean(h,0); side(b,K,[(c[0]+(z-c[0])*1.02,c[1]+(y-c[1])*1.02) for z,y in h],.0008,x,bev=.0002)
RCART=dict(c556=(.0447,.0048,.0032,.0285,.057,.00285),c762=(.0511,.0060,.0043,.0395,.0710,.0039),c9=(.0192,.0049,.0047,.0145,.0297,.0045),c57=(.0288,.0040,.0031,.0200,.0405,.00285),c300=(.0665,.0067,.0044,.052,.0840,.0039))
def cart(b,x,y,zr,kind='c556',bullet=True):
    """cartridge pointing forward, its base at world z = zr"""
    lc,r,rn,ls,lt,rb=RCART[kind]; b.lathe('gun_brass',[(0,-lc),(rn,-lc),(rn,-ls-.0045),(r*.93,-ls),(r*.99,-.0045),(r*.84,-.0036),(r*.84,-.0022),(r,-.0016),(r,0),(.0019,0),(.0019,-.0006),(0,-.0006)],(x,y,zr),2,14)
    if bullet: b.lathe('gun_brass',[(0,-lt),(rb*.22,-lt+.0008),(rb*.68,-lt+(lt-lc)*.42),(rb*.98,-lc-.001),(rb,-lc+.001)],(x,y,zr),2,12)
def screw(b,x,y,zf,r=.0032,w=.0016,m=S):
    b.cyl(m,(x,y,-zf),r,w,0,14,.0004); b.box(K,(x,y,-zf),(w+.0006,r*.32,r*1.5),.0001)
def hexs(b,x,y,zf,r=.0032,w=.0016,m=S): b.cyl(m,(x,y,-zf),r,w,0,14,.0004); b.cyl(K,(x,y,-zf),r*.5,w+.0006,0,6,.0001,T())
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg','-':'g'}
def marks(b,x,zf,y,text,h=.0036,m=K):
    """engraved digits on a side face at x; reads from outside; flat strips"""
    s=1 if x>0 else -1; w=h*.55
    for k,c in enumerate(text):
        z0=zf+s*k*w*1.55
        for q in SEG.get(c,''):
            u,v,du,dv={'a':(.5,1,1,0),'g':(.5,.5,1,0),'d':(.5,0,1,0),'f':(0,.75,0,.5),'b':(1,.75,0,.5),'e':(0,.25,0,.5),'c':(1,.25,0,.5)}[q]
            strip(b,m,x+s*.0002,y+v*h,z0+s*u*w,max(dv*h,.00045),max(du*w,.00045),s)
def strip(b,m,x,y,zf,h,l,s):
    """one flat quad facing +x or -x"""
    P=[(x,y-h/2,-(zf-l/2)),(x,y-h/2,-(zf+l/2)),(x,y+h/2,-(zf+l/2)),(x,y+h/2,-(zf-l/2))]; b.add(m,P if s>0 else P[::-1],[0,1,2,0,2,3],np.tile([s,0,0.],(4,1)))
def plain(b,m,c,size,M=None):
    h=np.array(size)/2; P=[];N=[];I=[]
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        for sg in(-1,1):
            q=[]
            for du,dv in((-1,-1),(1,-1),(1,1),(-1,1)): p=np.zeros(3); p[ax]=sg*h[ax]; p[u]=du*h[u]; p[v]=dv*h[v]; q.append(p+c)
            if sg<0: q=q[::-1]
            n=np.zeros(3); n[ax]=sg; o=len(P); P+=q; N+=[n]*4; I+=[o,o+1,o+2,o,o+2,o+3]
    P=np.array(P); N=np.array(N)
    if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
    b.add(m,P,np.array(I),N)
_box=B.box
def box_(s,mat,c,size,bev=.006,seg=1,M=None,div=None):
    if bev<=.00065 and min(size)<=.005: plain(s,mat,np.array(c,float),size,M); return s
    return _box(s,mat,c,size,bev,seg,M,div)
B.box=box_; Q_.lo=12
_tube=B.tube
def tube_(s,mat,pts,r,n=8):
    """tube with closed ends"""
    _tube(s,mat,pts,r,n); p=np.asarray(pts,float); n=nseg(r,n)
    for e,o in((p[0],p[1]),(p[-1],p[-2])):
        t=e-o; t/=np.linalg.norm(t); a=np.cross(t,(0,1,0) if abs(t[1])<.9 else (1,0,0)); a/=np.linalg.norm(a); c=np.cross(t,a); th=np.linspace(0,2*np.pi,n+1)[:-1]
        P=np.array([e]+[e+r*(np.cos(q)*a+np.sin(q)*c) for q in th]); I=[x for i in range(n) for x in(0,1+i,1+(i+1)%n)]; s.add(mat,P,np.array(I),np.tile(t,(n+1,1)))
    return s
B.tube=tube_
def dot_(b,x,y,zf,r=.0017,m='gun_red'): b.cyl(m,(x,y,-zf),r,.0008,0,10,.0002)
def guard(b,m=G,dz=0,y=0): b.tube(m,[(0,-.032+y,.030-dz),(0,-.056+y,.026-dz),(0,-.0665+y,.008-dz),(0,-.0675+y,-.030-dz),(0,-.060+y,-.046-dz),(0,-.032+y,-.052-dz)],.0033,8)
def blade(dz=0,y=0,m=S):
    t=B(); side(t,m,[(.012+dz,-.024+y),(.012+dz,-.031+y),(.0075+dz,-.044+y),(.0095+dz,-.0535+y),(.0055+dz,-.0555+y),(.0005+dz,-.046+y),(.003+dz,-.030+y),(.002+dz,-.024+y)],.0062,bev=.0012); return t
def emit(name,body,move,mags,iron=None,bn=None):
    bn=bn or name; base=ao({k:v.prims() for k,v in [(bn,body)]+list(move.items())})[bn]; out={bn:base}
    for k,v in list(mags.items())+list(move.items())+([('iron',iron)] if iron else []): out.update(ao({k:v.prims()}))
    for k in mags: # the follower sits in a narrow shaft: keep it readable
        for p in out[k]:
            if p.mat=='gun_tan': p.col=np.maximum(p.col,.7).astype(np.float32)
    write_glb(f'{OUT}/{name}.glb',out); print(name,{k:sum(len(p.idx)//3 for p in v) for k,v in out.items()},sum(len(p.idx)//3 for k,v in out.items() if k!='magbig' for p in v),flush=True)
def grip(b,m=D,dz=0):
    side(b,m,[(-.018+dz,-.030),(-.027+dz,-.052),(-.030+dz,-.075),(-.044+dz,-.134),(-.048+dz,-.139),(-.080+dz,-.131),(-.082+dz,-.125),(-.066+dz,-.078),(-.066+dz,-.048),(-.076+dz,-.030)],.0285,bev=.007)
    for k in range(9):
        t=k/8
        for s in(-1,1): b.box(K,(s*.0141,-.066-.055*t,.041+.025*t-dz),(.0012,.0026,.022),.0004)
def trigger(b,m=G,dz=0,y=0):
    b.tube(m,[(0,-.032+y,.030-dz),(0,-.056+y,.026-dz),(0,-.0665+y,.008-dz),(0,-.0675+y,-.030-dz),(0,-.060+y,-.046-dz),(0,-.032+y,-.052-dz)],.0033,8); side(b,S,[(.012+dz,-.030+y),(.0075+dz,-.044+y),(.0095+dz,-.0535+y),(.0055+dz,-.0555+y),(.0005+dz,-.046+y),(.003+dz,-.030+y)],.0065,bev=.0012)
def lamp(b,x,y,z):
    b.box(G,(x*.62,y,z+.003),(abs(x)*.5,.012,.03),.002); b.lathe(G,[(0,-.045),(.0112,-.045),(.0122,-.043),(.0122,-.028),(.0092,-.02),(.0092,.030),(.0088,.043),(0,.043)],(x,y,z),2,22); b.cyl('lens',(x,y,z-.0457),.0104,.0012,2,20)
def pins(b,l,w):
    for z,y in l: b.cyl(S,(0,y,-z),.0032,w,0,12,.0006)
def octo(b,m,rx,ry,y,z0,z1,bev=.003): b.prism(m,[(np.cos(a)*rx,np.sin(a)*ry+y) for a in np.radians(np.arange(22.5,360,45))],z0,z1,bev)
def hider(b,y,z,r=.0105):
    b.lathe(S,[(.0055,-.026),(r,-.026),(r,.012),(r-.002,.016),(0,.016)],(0,y,z),2,20)
    for a in range(5): c=a*2*np.pi/5+.3; b.box(K,(np.cos(c)*(r-.0008),y+np.sin(c)*(r-.0008),z-.006),(.0036,.0036,.022),.0006)
def kompakt():
    """short polymer carbine with a folding skeleton stock"""
    b=B(); m={}
    recv(b,D,[(-.078,-.002),(-.070,-.026),(-.040,-.031),(-.010,-.034),(.132,-.033),(.196,-.018),(.196,.044),(.180,.052),(-.060,.052),(-.078,.040)],.036,[rect(.054,.120,.0180,.0350),rect(-.044,.074,.0408,.0478)],bev=.0025)
    magwell(b,D,.0628,.1232,-.062,-.0575,-.033,.0253)
    b.lathe(S,[(.0096,-.014),(.0114,-.014),(.0114,.014),(.0096,.014),(.0096,-.014)],(0,.027,-.124),2,22); side(b,S,[(.106,.0145),(.121,.0145),(.121,.0176),(.114,.0176)],.012,.004,.0004)
    side(b,D,rect(-.05,.18,.0090,.0150),.0385,0,.0012); side(b,D,rect(.128,.176,.0340,.0385),.0385,0,.001); side(b,D,rect(-.052,.046,.0340,.0385),.0385,0,.001); rail(b,.0646,.055,-.185)
    for y in(.0360,.0170): side(b,G,rect(.052,.122,y-.0009,y+.0009),.0012,.0183,.0003) # port frame
    side(b,G,[(.122,.019),(.140,.024),(.140,.033),(.122,.036)],.005,.0185,.0014) # case deflector
    side(b,D,[(.198,-.020),(.350,-.010),(.356,.0),(.356,.040),(.346,.049),(.198,.052)],.041,bev=.009)
    for k in range(4):
        for s in(-1,1): b.box(K,(s*.0205,.022,-.222-.034*k),(.0022,.013,.023),.003)
        b.box(K,(0,-.0148+.0022*k,-.222-.034*k),(.018,.002,.018),.0006)
    for z,y in((-.050,.0),(.040,-.022),(.150,-.012),(.192,-.004),(.205,.030)):
        for s in(-1,1): hexs(b,s*(.0182 if z<.2 else .0207),y,z,.0036,.0014)
    marks(b,.0181,-.028,.004,'556-20817',.0042); marks(b,-.0181,.118,.000,'556',.005); marks(b,-.0181,.130,-.009,'00412',.0038)
    side(b,K,rect(-.060,.176,.0275,.0279),.0003,-.0181,.0001)
    grip(b); guard(b,D); marks(b,-.0181,-.004,-.022,'0',.0036,'gun_dot'); dot_(b,-.0181,-.026,.035); dot_(b,.0181,-.026,.035)
    b.cyl(S,(0,.027,-.385),.0074,.075,2,18); hider(b,.027,-.428); b.box(G,(0,.046,-.362),(.012,.012,.014),.002)
    b.box(G,(0,.018,.082),(.034,.056,.012),.003); b.cyl(S,(0,.018,.082),.0032,.0360,0,12,.0006)
    for y in(.040,-.004): b.cyl(G,(0,y,.0885),.0052,.022,1,16,.001)
    side(b,D,[(-.086,.044),(-.250,.046),(-.262,.040),(-.262,.026),(-.120,.026),(-.086,.030)],.020,bev=.005); side(b,D,[(-.086,.004),(-.120,.002),(-.240,-.056),(-.262,-.062),(-.262,-.080),(-.236,-.076),(-.112,-.014),(-.086,-.012)],.020,bev=.005)
    side(b,D,[(-.250,.048),(-.270,.046),(-.270,-.084),(-.256,-.088),(-.250,-.07)],.031,bev=.005); b.box('rubber',(0,-.019,.274),(.031,.128,.009),.004,3); lamp(b,-.034,.018,-.312)
    for k in range(8): b.box(K,(0,-.068+.014*k,.2788),(.027,.0022,.0012),.0004)
    # ---- moving
    m['bolt']=carrier(.030,.135)
    h=B(); side(h,S,rect(.040,.068,.0413,.0473),.010,.0130,.0004); h.cyl(G,(.0225,.0443,-.054),.0029,.012,0,16,.0006); h.cyl(G,(.0345,.0443,-.054),.0055,.014,0,22,.0016)
    for k in range(8): q=k*np.pi/4; h.box(K,(.0345,.0443+np.sin(q)*.0054,-.054+np.cos(q)*.0054),(.011,.0012,.0012),.0002)
    h.cyl(S,(.0418,.0443,-.054),.0026,.0006,0,12,.0001); m['handle']=h
    m['trigger']=blade()
    m['selector']=selector(-.015,-.036,.0184,.017)
    r=B(); side(r,G,[(.030,-.030),(.040,-.030),(.040,-.041),(.036,-.047),(.032,-.046),(.033,-.038)],.011,0,.0012); m['release']=r
    p=B(); side(p,G,[(.045,-.031),(.055,-.031),(.056,-.052),(.054,-.063),(.047,-.064),(.045,-.050)],.012,0,.0015); p.cyl(S,(0,-.034,-.050),.0025,.016,0,10,.0005)
    for k in range(4): side(p,K,rect(.0552,.0562,-.060+.0035*k,-.0585+.0035*k),.010,0,.0002)
    m['magrel']=p
    mag,am=boxmag(AR_C,.058,.0225,D,'c556',floor=K); m['ammo']=am
    PARTS['kompakt']=dict(action='gas',parts=dict(bolt=dict(move=[0,0,.085]),handle=dict(move=[0,0,.085],recip=True,grab=[.040,.044,-.054]),trigger=dict(pivot=[0,-.030,-.0075],rot=[-14,0,0]),
        selector=dict(pivot=[0,-.015,.036],rot=[-55,0,0]),release=dict(move=[0,.004,0],grab=[0,-.045,-.035]),magrel=dict(pivot=[0,-.034,-.050],rot=[16,0,0])),
        port=[.018,.027,-.087],eject=[2.2,1.4,.6],case='556',lock=True,openbolt=False,mag=dict(out=[0,-.17,-.012],rot=[8,0,0],pivot=[0,-.045,-.093],grab=[0,-.130,-.108],well=[0,-.060,-.093]))
    return b,m,mag
AR_C=[(.064,-.045),(.067,-.09),(.077,-.13),(.093,-.17),(.113,-.200)]
AR_B=AR_C+[(.137,-.232),(.164,-.260)]
def curved(big=False,m=K,c0=.064,w=.058,xw=.0225,c=None):
    b=B(); c=c or [(c0,-.045),(c0+.003,-.09),(c0+.013,-.13),(c0+.029,-.17),(c0+.049,-.200)]+([(c0+.073,-.232),(c0+.100,-.260)] if big else []); f=[(z+w,y+.007*i) for i,(z,y) in enumerate(c)]; side(b,m,c+f[::-1],xw,bev=.003)
    for i in range(1,len(c)-1):
        for u in(.0,.5):
            z=c[i][0]+(c[i+1][0]-c[i][0])*u; y=c[i][1]+(c[i+1][1]-c[i][1])*u; side(b,m,[(z+.006,y+.001*i),(z+.007,y-.004+.001*i),(z+w-.007,y+.005*i),(z+w-.008,y+.004+.005*i)],xw+.0022,bev=.0009)
    z,y=c[-1]; f=f[-1]; side(b,D,[(z-.003,y+.004),(z,y-.007),(f[0]+.005,f[1]-.007),(f[0]+.003,f[1]+.004)],xw+.005,bev=.002); return b
def bullpup():
    """action and magazine behind the grip: full barrel in a short gun"""
    b=B(); m={}
    recv(b,D,[(-.300,.050),(-.306,.040),(-.306,-.070),(-.296,-.080),(-.262,-.080),(-.212,-.052),(-.128,-.052),(-.100,-.034),(-.050,-.026),(.044,-.026),(.110,-.022),(.150,-.006),(.158,.010),(.150,.040),(.120,.0555),(-.200,.0555)],.042,
        [rect(-.197,-.139,.0170,.0368)],bev=.005,lholes=[rect(.000,.122,.0325,.0408)],xl=-.0125)
    b.lathe(S,[(.0096,-.015),(.0114,-.015),(.0114,.015),(.0096,.015),(.0096,-.015)],(0,.027,.128),2,22); side(b,S,[(-.155,.0145),(-.138,.0145),(-.138,.0177),(-.145,.0177)],.012,.004,.0004)
    magwell(b,D,-.1975,-.1345,-.074,-.067,-.0525,.0253)
    for y in(.0377,.0161): side(b,G,rect(-.199,-.137,y-.0009,y+.0009),.0012,.0212,.0003)
    side(b,D,[(-.139,.019),(-.118,.024),(-.118,.032),(-.139,.036)],.006,.0212,.0018) # case deflector
    side(b,K,[(-.292,.036),(-.292,-.062),(-.258,-.062),(-.214,-.036),(-.214,.036)],.0432,bev=.002); side(b,D,[(-.284,.028),(-.284,-.050),(-.262,-.050),(-.224,-.026),(-.224,.028)],.0446,bev=.002)
    for s in(-1,1): side(b,G,rect(-.10,.105,.0200,.0255),.0014,s*.0214,.0005)
    side(b,D,rect(.047,.056,-.034,-.022),.010,0,.0015); rail(b,.0646,.075,-.125); grip(b,D); side(b,D,[(-.012,-.040),(.040,-.030),(.044,-.024),(-.030,-.020)],.022,bev=.004); guard(b,D)
    octo(b,D,.0250,.0275,.014,-.262,-.150,.004)
    for k in range(5):
        for s in(-1,1): b.box(K,(s*.0232,.014,-.170-.019*k),(.0016,.020,.007),.0006)
    side(b,D,[(.148,.044),(.250,.040),(.256,.030),(.250,.020),(.148,.020)],.026,bev=.004)
    b.cyl(S,(0,.027,-.320),.0076,.13,2,18); hider(b,.027,-.392); b.cyl(G,(0,.046,-.262),.0068,.05,2,14)
    for z,y in((-.075,-.012),(.030,-.012),(.128,.008),(-.24,.045),(-.105,.046),(.130,.036),(-.285,.044)):
        for s in(-1,1): hexs(b,s*.0210,y,z,.0038,.0016)
    marks(b,.0211,-.066,.004,'556-30771',.0046); marks(b,-.0211,-.040,.008,'556',.0055)
    marks(b,-.0211,.000,-.0195,'0',.0036,'gun_dot'); dot_(b,-.0211,-.020,-.022); dot_(b,.0211,-.020,-.022)
    for s in(-1,1): b.box(K,(s*.0209,-.004,.060),(.0005,.0008,.150),.0001) # parting line
    b.box('rubber',(0,-.013,.3105),(.040,.122,.012),.005,3); lamp(b,-.034,.012,-.225)
    for k in range(8): b.box(K,(0,-.062+.014*k,.3164),(.034,.0022,.0012),.0004)
    # ---- moving
    m['bolt']=carrier(-.224,-.137)
    h=B(); side(h,S,rect(.084,.116,.0333,.0400),.0085,-.0165,.0005); h.cyl(G,(-.0268,.0366,-.100),.0030,.013,0,16,.0006); h.cyl(G,(-.0375,.0366,-.100),.0056,.012,0,22,.0018)
    for k in range(8): q=k*np.pi/4; h.box(K,(-.0375,.0366+np.sin(q)*.0055,-.100+np.cos(q)*.0055),(.009,.0012,.0012),.0002)
    h.cyl(S,(-.0436,.0366,-.100),.0027,.0006,0,12,.0001); m['handle']=h
    m['trigger']=blade()
    sel=B(); sel.cyl(S,(0,-.010,.012),.0042,.047,0,16,.0009); sel.cyl(G,(.0232,-.010,.012),.0058,.0032,0,18,.0009); sel.cyl(G,(-.0232,-.010,.012),.0058,.0032,0,18,.0009); sel.cyl('gun_red',(-.0214,-.010,.012),.0048,.0012,0,18,.0002); m['selector']=sel
    r=B(); side(r,G,rect(-.122,-.102,-.012,.002),.0036,-.0222,.0014)
    for k in range(4): side(r,K,rect(-.119+.0042*k,-.1175+.0042*k,-.010,.000),.0006,-.0242,.0001)
    m['release']=r
    p=B(); side(p,G,[(-.214,-.056),(-.203,-.056),(-.2015,-.082),(-.204,-.086),(-.212,-.085),(-.214,-.070)],.016,0,.0016); p.cyl(S,(0,-.060,.208),.0025,.020,0,10,.0005)
    for k in range(4): side(p,K,rect(-.2145,-.2135,-.080+.0045*k,-.078+.0045*k),.014,0,.0002)
    m['magrel']=p
    mag,am=boxmag(BP_C,.060,.0225,D,'c556',floor=K); m['ammo']=am
    PARTS['bullpup']=dict(action='gas',parts=dict(bolt=dict(move=[0,0,.085]),handle=dict(move=[0,0,.084],recip=False,grab=[-.040,.0366,-.100]),trigger=dict(pivot=[0,-.030,-.0075],rot=[-14,0,0]),
        selector=dict(move=[-.0045,0,0]),release=dict(move=[.0025,0,0],grab=[-.025,-.005,.112]),magrel=dict(pivot=[0,-.060,.208],rot=[14,0,0])),
        port=[.021,.027,.168],eject=[2.2,1.4,.6],case='556',lock=True,openbolt=False,mag=dict(out=[0,-.17,.012],rot=[6,0,0],pivot=[0,-.050,.166],grab=[0,-.130,.150],well=[0,-.072,.166]))
    return b,m,mag
BP_C=[(-.196,-.045),(-.193,-.09),(-.183,-.13),(-.167,-.17),(-.147,-.200)]
BP_B=BP_C+[(-.123,-.232),(-.096,-.260)]
def kampf():
    """heavy rifle for the big cartridge: tan one-piece upper, straight magazine"""
    b=B(); m={}
    recv(b,N,[(-.070,.002),(.360,.002),(.372,.010),(.372,.050),(.364,.0575),(-.062,.0575),(-.070,.050)],.0375,[rect(.047,.122,.0165,.0372)],bev=.0026,
        lholes=[rect(.024,.146,.0385,.0448)],xl=-.0125)
    b.lathe(S,[(.0110,-.015),(.0128,-.015),(.0128,.015),(.0110,.015),(.0110,-.015)],(0,.027,-.126),2,22); side(b,S,[(.104,.0135),(.121,.0135),(.121,.0168),(.114,.0168)],.012,.004,.0004)
    side(b,N,rect(-.060,.355,.0080,.0140),.0405,0,.0015); side(b,N,rect(.152,.355,.0300,.0350),.0405,0,.0015); rail(b,.0646,.060,-.368)
    for y in(.0381,.0156): side(b,G,rect(.045,.124,y-.0009,y+.0009),.0012,.0190,.0003)
    side(b,N,[(.022,.021),(.043,.017),(.043,.037),(.030,.035)],.006,.0188,.0016) # case deflector
    for k in range(5):
        for s in(-1,1): b.box(K,(s*.0192,.0465,-.205-.036*k),(.0018,.0065,.025),.0025); b.box(K,(s*.0192,.0225,-.205-.036*k),(.0018,.0070,.025),.0025)
    side(b,G,[(.195,-.004),(.365,-.004),(.365,.004),(.195,.004)],.0225,bev=.002)
    for k in range(16): b.box(G,(0,-.0055,-.200-.0102*k),(.0212,.0046,.0053),.0010)
    side(b,D,[(-.074,.006),(-.066,-.026),(-.020,-.034),(.050,-.036),(.146,-.033),(.176,-.004),(.176,.006)],.031,bev=.004); magwell(b,D,.0588,.1392,-.062,-.058,-.035,.0275)
    grip(b); guard(b,D)
    for z,y in((-.050,-.008),(.036,-.022),(.160,-.002),(-.036,.046),(.150,.046),(.330,.046),(.190,.046)):
        for s in(-1,1): hexs(b,s*(.0158 if y<.01 else .0190),y,z,.0036,.0016)
    marks(b,.0157,.078,-.022,'762-40136',.0042); marks(b,-.0157,.130,-.012,'762',.005); marks(b,-.0189,.020,.020,'51',.0045)
    marks(b,-.0157,-.004,-.0245,'0',.0036,'gun_dot'); dot_(b,-.0157,-.029,.036); dot_(b,.0157,-.029,.036)
    b.cyl(S,(0,.027,-.450),.0092,.17,2,20); b.box(G,(0,.036,-.398),(.020,.034,.030),.003); b.cyl(S,(0,.048,-.425),.0062,.03,2,12); hider(b,.027,-.548,.0125)
    for s in(-1,1): screw(b,s*.0102,.036,.398,.0034)
    b.box(G,(0,.026,.079),(.034,.056,.016),.003); b.cyl(S,(0,.026,.079),.0034,.0362,0,12,.0006)
    side(b,N,[(-.086,.056),(-.230,.0575),(-.236,.050),(-.236,-.004),(-.140,-.004),(-.086,.010)],.036,bev=.007); side(b,N,[(-.180,.040),(-.262,.044),(-.274,.038),(-.276,-.084),(-.264,-.092),(-.240,-.086),(-.196,-.020),(-.180,-.012)],.030,bev=.006); side(b,D,[(-.092,.055),(-.226,.0565),(-.226,.066),(-.100,.064)],.030,bev=.005)
    side(b,K,[(-.200,.006),(-.246,.008),(-.252,-.050)],.0312,bev=.001); b.box('rubber',(0,-.023,.280),(.034,.138,.012),.005,3); lamp(b,-.036,.024,-.330)
    for s in(-1,1): hexs(b,s*.0182,.022,-.120,.0040); hexs(b,s*.0182,.022,-.200,.0040)
    for k in range(9): b.box(K,(0,-.078+.014*k,.2862),(.030,.0022,.0012),.0004)
    # ---- moving
    m['bolt']=carrier(.030,.142,.0105)
    h=B(); side(h,S,rect(.112,.140,.0390,.0443),.0085,-.0150,.0005); h.cyl(G,(-.0250,.0416,-.126),.0028,.014,0,16,.0006); h.cyl(G,(-.0372,.0416,-.126),.0056,.015,0,22,.0018)
    for k in range(8): q=k*np.pi/4; h.box(K,(-.0372,.0416+np.sin(q)*.0055,-.126+np.cos(q)*.0055),(.012,.0012,.0012),.0002)
    h.cyl(S,(-.0448,.0416,-.126),.0027,.0006,0,12,.0001); m['handle']=h
    m['trigger']=blade()
    m['selector']=selector(-.0165,-.036,.0160,.017)
    r=B(); side(r,G,[(.038,.000),(.052,.001),(.054,-.012),(.050,-.028),(.040,-.028),(.042,-.012)],.0036,-.0176,.0012)
    for k in range(4): side(r,K,rect(.042,.050,-.026+.0036*k,-.0246+.0036*k),.0006,-.0196,.0001)
    screw(r,-.0196,-.004,.045,.0024,.0012); m['release']=r
    p=B(); p.cyl(G,(.0176,-.016,-.050),.0058,.0048,0,20,.0010); p.cyl(K,(.0199,-.016,-.050),.0038,.0006,0,14,.0001); m['magrel']=p
    for s in(-1,1): b.lathe(G,[(.0068,-.0016),(.0086,-.0016),(.0086,.0010),(.0068,.0016),(.0068,-.0016)],(.0163,-.016,-.050),0,18); break
    mag,am=boxmag(BR_C,.078,.0245,G,'c762'); m['ammo']=am
    PARTS['kampf']=dict(action='gas',parts=dict(bolt=dict(move=[0,0,.098]),handle=dict(move=[0,0,.098],recip=True,grab=[-.040,.0416,-.126]),trigger=dict(pivot=[0,-.030,-.0075],rot=[-14,0,0]),
        selector=dict(pivot=[0,-.0165,.036],rot=[-55,0,0]),release=dict(move=[.0022,0,0],grab=[-.020,-.020,-.046]),magrel=dict(move=[-.0032,0,0])),
        port=[.019,.027,-.085],eject=[2.4,1.5,.6],case='762',lock=True,openbolt=False,mag=dict(out=[0,-.17,-.008],rot=[6,0,0],pivot=[0,-.045,-.099],grab=[0,-.120,-.103],well=[0,-.060,-.099]))
    return b,m,mag
BR_C=[(.060,-.045),(.062,-.095),(.066,-.140),(.072,-.176)]
BR_B=BR_C+[(.081,-.215),(.092,-.250)]
def carrier(zf0,zf1,r=.0092,y=.027):
    """bolt carrier with rotating bolt head, closed position zf0..zf1"""
    c=B(); zm=zf1-.022; c.cyl(S,(0,y,-(zf0+zm)/2),r,zm-zf0,2,24,.0012)
    c.cyl(S,(0,y,-(zm+.006)),r*.72,.012,2,20,.0004); c.cyl(S,(0,y,-(zf1-.006)),r*.97,.012,2,24,.0008); c.cyl(K,(0,y,-zf1),r*.55,.0006,2,16,.0001)
    for a in range(6): q=a*np.pi/3+.25; c.box(K,(np.cos(q)*r*.93,y+np.sin(q)*r*.93,-(zf1-.0045)),(.0026,.0026,.0092),.0005)
    side(c,S,rect(zf1-.030,zf1-.001,y-.0035,y+.0022),.0030,r*.86,.0006); side(c,K,rect(zf1-.026,zf1-.010,y-.0010,y-.0002),.0004,r*.86+.0017,.0001)
    side(c,K,[(zm-.048,y+.001),(zm-.028,y+.001),(zm-.016,y+.0062),(zm-.024,y+.0062),(zm-.032,y+.0035),(zm-.048,y+.0035)],.0008,r*.965,.0001)
    c.cyl(S,(r*.80,y+.0042,-(zm-.030)),.0026,.0046,0,12,.0006)
    for z in(zm-.058,zm-.066): c.cyl(K,(r*.985,y-.001,-z),.0020,.0006,0,10,.0001)
    side(c,K,rect(zf0+.004,zm-.008,y-.0062,y-.0050),.0008,r*.80,.0001)
    for k in range(4): side(c,K,rect(zf0+.010+.005*k,zf0+.012+.005*k,y-.0035,y+.005),.0008,r*.975,.0001)
    return c
def magwell(b,m,zf0,zf1,yb0,yb1,yt,xw,wall=.0032):
    """hollow magazine well below the receiver floor at yt"""
    for s in(-1,1): side(b,m,[(zf0-wall,yt+.004),(zf0-wall,yb0),(zf1+wall,yb1),(zf1+wall,yt+.004)],wall,s*(xw+wall)/2,.0012)
    side(b,m,rect(zf1,zf1+wall,yb1+.0002,yt+.0035),xw+.001,0,.0009); side(b,m,rect(zf0-wall,zf0,yb0+.0002,yt+.0035),xw+.001,0,.0009)
    side(b,K,rect(zf0,zf1,yt-.0016,yt-.0007),xw,0,.0001)
def boxmag(c,w,xw,m,kind,top=.014,rib=True,floor=D):
    """curved detachable magazine from its curve c [(z of the back,y)]: walls up to the feed lips, follower; returns magazine and the two top cartridges"""
    b=B(); a=B(); r=RCART[kind][1]; lt=RCART[kind][4]; z0,y0=c[0]; yf=top-2*r-.0078; slope=(c[-1][1]-y0)
    f=[(z+w,y+.007*i) for i,(z,y) in enumerate(c)]; side(b,m,[(z0,yf)]+c+f[::-1]+[(z0+w,yf)],xw,bev=.0028)
    if rib:
        for i in range(1,len(c)-1):
            for u in(.0,.5):
                z=c[i][0]+(c[i+1][0]-c[i][0])*u; y=c[i][1]+(c[i+1][1]-c[i][1])*u; side(b,m,[(z+.006,y+.001*i),(z+.007,y-.004+.001*i),(z+w-.007,y+.005*i),(z+w-.008,y+.004+.005*i)],xw+.0022,bev=.0009)
    z,y=c[-1]; e=f[-1]; side(b,floor,[(z-.003,y+.004),(z,y-.007),(e[0]+.005,e[1]-.007),(e[0]+.003,e[1]+.004)],xw+.005,bev=.002)
    for s in(-1,1):
        side(b,m,rect(z0,z0+w,yf-.002,top-.0016),.0012,s*(xw/2-.0006),.0004)
        side(b,m,[(z0+.003,top-.003),(z0+.026,top-.003),(z0+.022,top),(z0+.003,top)],.0022,s*(xw/2-.0014),.0005)
    side(b,m,rect(z0,z0+.0016,yf-.002,top-.006),xw-.001,0,.0004); side(b,m,rect(z0+w-.0035,z0+w,yf-.002,top-.005),xw-.001,0,.0006)
    side(b,N,[(z0+.0022,yf),(z0+w-.0045,yf),(z0+w-.0045,yf+.0024),(z0+w-.020,yf+.0032),(z0+.0022,yf+.0024)],xw-.0042,0,.0006)
    side(b,K,rect(z0+.010,z0+w-.016,yf+.0032,yf+.0038),.0022,-.002,.0001)
    ch=Q_.chord; Q_.chord=.0018
    for x,y_ in((.0030,top-r+.0004),(-.0030,top-r-.0058)): cart(a,x,y_,-(z0+.0022),kind)
    Q_.chord=ch
    return b,a
def selector(y,zf,x,l=.016,both=True):
    """safety lever on a pivot, pointing forward"""
    t=B()
    for s in((-1,1) if both else(-1,)):
        t.cyl(G,(s*x,y,-zf),.0060,.0046,0,18,.0008); side(t,G,[(zf,y+.0034),(zf+l,y+.0016),(zf+l,y-.0022),(zf,y-.0034)],.0030,s*(x+.0022),.0010); screw(t,s*(x+.0026),y,zf,.0022,.0012)
    return t
def mg():
    """belt-fed light machine gun: steel receiver with a hinged feed cover, belt box on the left, folded bipod"""
    Q_.chord=.0017; Q_.fine=False; b=B(); m={}
    port=rect(.078,.150,.009,.0245); slot=rect(.086,.252,-.0105,-.0035)
    recv(b,G,[(-.082,.0285),(-.082,-.020),(-.070,-.030),(.262,-.030),(.300,-.022),(.300,.0285)],.038,[port,slot])
    # inside the port: barrel extension and feed ramp
    b.lathe(S,[(.0090,-.015),(.0112,-.015),(.0112,.015),(.0090,.015),(.0090,-.015)],(0,.027,-.163),2,22); b.cyl(K,(0,.027,-.176),.0090,.002,2,18)
    side(b,S,[(.138,.0085),(.158,.0085),(.158,.0175),(.150,.0175)],.012,.004,.0006)
    for y,h in((.0270,.0024),(.0076,.0024)): side(b,G,rect(.076,.152,y-h/2,y+h/2),.0014,.0195,.0005) # port frame
    # barrel trunnion in front of the cover, hinge lugs and pin
    side(b,G,[(.228,.027),(.300,.027),(.300,.040),(.292,.044),(.232,.044),(.228,.040)],.040,bev=.004)
    for s in(-1,1): side(b,G,[(.214,.026),(.232,.026),(.232,.043),(.222,.045),(.214,.040)],.0044,s*.0252,.001); screw(b,s*.0279,.038,.224,.0036)
    b.cyl(S,(0,.038,-.224),.0026,.052,0,12,.0006)
    for s in(-1,1):
        side(b,G,[(-.060,-.019),(.250,-.019),(.250,-.0125),(-.060,-.0125)],.0030,s*.0200,.0008)
        for z in(-.045,.02,.085,.15,.215,.275): b.cyl(S,(s*.0196,-.0158,-z),.0030,.0034,0,12,.0006)
        for z,y in((-.070,.012),(-.070,-.010),(.272,.012),(.060,.014)): screw(b,s*.0192,y,z,.0030)
        for k in range(5): side(b,K,[(.312+.030*k,.006),(.330+.030*k,.006),(.330+.030*k,.024),(.312+.030*k,.024)],.0016,s*.0236,.0004)
        b.box(D,(s*.0185,-.052,.052),(.0022,.030,.022),.0008); screw(b,s*.0198,-.052,-.052,.003)
    marks(b,.0192,-.052,.010,'556-10482'); marks(b,-.0192,.050,.004,'00731',.0042)
    for z,y in((.0,-.022),(.215,-.022)): b.box(K,(0,-.0302,-z),(.030,.0006,.0012),.0001)
    # feed tray: plate, guides, bolt channel
    side(b,G,rect(.084,.178,.0280,.0312),.059,-.0105,.0009); side(b,G,rect(.084,.094,.0312,.0368),.050,-.012,.0008); side(b,G,rect(.167,.178,.0312,.0368),.050,-.012,.0008)
    b.box(K,(-.001,.0313,-.130),(.0075,.0005,.072),.0002)
    for x in(-.0125,-.0245): side(b,G,rect(.100,.162,.0310,.0318),.0022,x,.0003)
    # raised side walls that close the gap below the cover
    for x in(-.0176,.0176): side(b,G,rect(-.076,.082,.0270,.0312),.0038,x,.0006); side(b,G,rect(.180,.226,.0270,.0312),.0038,x,.0006)
    side(b,G,rect(.082,.180,.0270,.0300),.0036,.0176,.0006)
    # rear latch bar for the cover
    b.box(G,(0,.030,.069),(.030,.006,.010),.0015)
    # handguard with vents, barrel, gas tube, handle
    side(b,D,[(.296,-.030),(.476,-.022),(.482,-.014),(.482,.034),(.474,.042),(.296,.044)],.046,bev=.008)
    for k in range(9): b.box(D,(0,-.0290+.0009*k,-.318-.0175*k),(.034,.004,.008),.0014)
    b.lathe(S,[(0,-.170),(.0088,-.170),(.0092,-.060),(.0108,-.055),(.0108,.155),(0,.155)],(0,.027,-.455),2,30); hider(b,.027,-.634,.0125); b.cyl(G,(0,.0015,-.500),.0072,.110,2,20,.001)
    for k in range(8): b.lathe(S,[(.0108,-.0016),(.0122,-.0012),(.0122,.0012),(.0108,.0016)],(0,.027,-.236-.0078*k),2,24)
    side(b,G,[(.522,-.008),(.560,-.008),(.566,.000),(.566,.034),(.556,.042),(.528,.042),(.522,.034)],.026,bev=.003); side(b,G,[(.530,.040),(.556,.040),(.549,.0700),(.538,.0700)],.0100,bev=.0015); b.box('gun_dot',(0,.0720,-.543),(.0020,.0050,.0024),.0004)
    for s in(-1,1): screw(b,s*.0133,.002,.544,.0034); screw(b,s*.0133,.022,.535,.0026)
    b.lathe(G,[(.0100,-.012),(.0140,-.012),(.0140,.012),(.0100,.012),(.0100,-.012)],(0,.027,-.498),2,24); b.tube(G,[(.012,.034,-.498),(.030,.050,-.492),(.036,.062,-.470),(.036,.064,-.400)],.0046,12); b.cyl(D,(.036,.064,-.425),.0092,.090,2,20,.003)
    for k in range(7): b.lathe('rubber',[(.0090,-.0022),(.0102,-.0015),(.0102,.0015),(.0090,.0022)],(.036,.064,-.393-.0105*k),2,18)
    # bipod folded back below the handguard
    b.box(G,(0,-.014,-.512),(.040,.012,.018),.002)
    for s in(-1,1):
        b.tube(G,[(s*.017,-.016,-.512),(s*.024,-.034,-.490),(s*.022,-.040,-.330)],.0052,12); b.tube(S,[(s*.022,-.040,-.332),(s*.021,-.0415,-.262)],.0038,12); side(b,'rubber',[(.246,-.050),(.266,-.050),(.266,-.034),(.246,-.034)],.0130,s*.021,.0025); screw(b,s*.0212,-.014,.512,.004)
        for k in range(5): b.box(K,(s*.022,-.040,-.38-.012*k),(.0112,.0030,.0030),.0006)
    # box mount under the receiver
    for x in(-.0245,.0188): side(b,G,[(.060,-.022),(.196,-.022),(.196,-.0345),(.188,-.0345),(.180,-.0285),(.068,-.0285)],.0034,x,.0007)
    grip(b); guard(b,G); marks(b,-.0192,.000,-.0285,'0-1',.0028,'gun_dot'); dot_(b,-.0192,-.0195,.006)
    pins(b,[(-.048,-.024),(.030,-.020)],.0392)
    # stock: tubular spine, polymer shell, steel butt
    b.box(G,(0,.006,.086),(.036,.058,.012),.003); side(b,D,[(-.090,.034),(-.236,.040),(-.262,.038),(-.262,-.086),(-.246,-.092),(-.214,-.076),(-.128,-.022),(-.090,-.018)],.034,bev=.008)
    side(b,K,[(-.150,.006),(-.232,.010),(-.234,-.052),(-.214,-.050)],.0350,bev=.001); side(b,D,[(-.158,.002),(-.226,.006),(-.228,-.042),(-.212,-.040)],.0300,bev=.001); b.box('rubber',(0,-.024,.268),(.036,.130,.012),.005,3); lamp(b,-.036,.024,-.360)
    for s in(-1,1): hexs(b,s*.0172,.020,-.105,.0042); hexs(b,s*.0172,-.070,-.250,.0036)
    for k in range(9): b.box(K,(0,-.080+.013*k,.2742),(.030,.0022,.0012),.0004)
    # ---- moving parts
    m['trigger']=blade()
    s_=B(); s_.cyl(S,(0,-.019,-.010),.0036,.047,0,14,.0009); s_.cyl(G,(.0232,-.019,-.010),.0050,.0030,0,16,.0008); s_.cyl(G,(-.0232,-.019,-.010),.0050,.0030,0,16,.0008); s_.cyl('gun_red',(-.0207,-.019,-.010),.0042,.0016,0,16,.0002); m['selector']=s_
    l=B(); side(l,G,[(.052,-.031),(.062,-.031),(.062,-.052),(.058,-.060),(.050,-.058),(.053,-.048)],.008,-.030,.0012); l.cyl(S,(-.030,-.033,-.057),.0028,.012,0,12,.0006); m['magrel']=l
    # bolt carrier: long sled with the rotating bolt head in front
    c=B(); side(c,S,[(.045,.0105),(.128,.0105),(.132,.016),(.132,.0325),(.045,.0325)],.0250,0,.0035)
    c.cyl(S,(0,.027,-.142),.0082,.022,2,24,.0008); c.cyl(S,(0,.027,-.1585),.0095,.013,2,24,.0008); c.cyl(K,(0,.027,-.1653),.0050,.0006,2,18,.0001)
    for a in range(4): q=a*np.pi/2+.5; c.box(K,(np.cos(q)*.0092,.027+np.sin(q)*.0092,-.158),(.0030,.0030,.009),.0006)
    side(c,S,rect(.140,.166,.0235,.0290),.0030,.0096,.0006); side(c,K,rect(.142,.158,.0258,.0267),.0004,.0113,.0001)
    side(c,K,[(.080,.0245),(.104,.0245),(.116,.0320),(.108,.0320),(.100,.0275),(.080,.0275)],.0008,.0126,.0001); c.cyl(S,(.0110,.0295,-.112),.0030,.0040,0,12,.0006)
    side(c,K,rect(.050,.126,.0150,.0170),.0008,.0126,.0001)
    for k in range(5): side(c,K,rect(.052+.006*k,.0545+.006*k,.022,.033),.0008,.0126,.0001)
    side(c,S,rect(.092,.128,.0320,.0338),.008,0,.0007) # feed stud
    m['bolt']=c
    # charging handle: slider in its slot with a knob
    h=B(); side(h,G,rect(.196,.228,-.0125,-.0015),.0022,.0203,.0006); side(h,S,rect(.200,.224,-.0100,-.0040),.012,.0140,.0004)
    h.cyl(G,(.0285,-.007,-.212),.0045,.015,0,18,.001); h.cyl(D,(.0405,-.007,-.212),.0068,.011,0,24,.002)
    for k in range(10): q=k*np.pi/5; h.box(K,(.0405,-.007+np.sin(q)*.0067,-.212+np.cos(q)*.0067),(.009,.0012,.0012),.0002)
    h.cyl(K,(.0462,-.007,-.212),.0028,.0006,0,6,.0001); m['handle']=h
    # feed cover
    v=B()
    side(v,G,[(-.074,.0315),(.212,.0315),(.226,.040),(.222,.050),(.212,.0540),(-.066,.0540),(-.076,.048)],.0034,.0213,.0012)
    side(v,G,[(-.074,.0315),(.094,.0315),(.094,.046),(.174,.046),(.174,.0315),(.212,.0315),(.226,.040),(.222,.050),(.212,.0540),(-.066,.0540),(-.076,.048)],.0034,-.0213,.001)
    side(v,G,[(-.068,.0515),(.214,.0515),(.200,.0575),(-.062,.0575)],.046,0,.0022)
    side(v,G,rect(-.074,-.066,.0315,.052),.040,0,.0012); side(v,G,rect(.206,.214,.046,.052),.040,0,.001)
    v.cyl(S,(0,.038,-.224),.0046,.040,0,16,.0008); side(v,G,[(.204,.040),(.224,.033),(.230,.038),(.224,.045),(.204,.052)],.030,0,.0012)
    rail(v,.0646,.060,-.196)
    for s in(-1,1):
        side(v,K,rect(-.060,.206,.0392,.0410),.0006,s*.0231,.0001)
        for z in(-.066,.196): screw(v,s*.0232,.047,z,.0030)
        side(v,G,rect(-.068,-.046,.035,.047),.0036,s*.0242,.0012)
        for k in range(5): side(v,K,rect(-.065+.0036*k,-.0635+.0036*k,.037,.045),.0006,s*.0262,.0001)
    marks(v,.0232,.010,.043,'556X45',.0042)
    # underside: feed lever, pawls, cartridge guides
    v.tube(S,[(-.012,.0490,-.048),(-.006,.0488,-.085),(.010,.0488,-.125),(.008,.0488,-.165)],.0024,8); v.cyl(S,(-.006,.0495,-.085),.0036,.005,1,12,.0005)
    for x in(-.013,-.027): side(v,S,[(.108,.0515),(.124,.0515),(.122,.0455),(.116,.0455)],.0032,x,.0004); side(v,S,[(.140,.0515),(.156,.0515),(.154,.0455),(.148,.0455)],.0032,x,.0004)
    for z in(.096,.170): side(v,S,rect(z,z+.004,.046,.052),.034,-.002,.0006)
    for x in(-.017,.017): side(v,S,rect(-.040,.080,.048,.052),.0026,x,.0006)
    for z in(-.04,.03,.19): v.cyl(S,(.008,.0512,-z),.0022,.001,1,10,.0002)
    m['cover']=v
    # belt: single cartridges with their links, down into the box
    pos=[(-.0060,.0372),(-.0188,.0376),(-.0312,.0360),(-.0420,.0294),(-.0490,.0186),(-.0515,.0061),(-.0518,-.0067),(-.0515,-.0195),(-.0510,-.0323)]
    for i,(x,y) in enumerate(pos):
        Q_.chord=.0024; l=B(); cart(l,x,y,-.104)
        for z in(-.1135,-.1330):
            l.lathe(K,[(.0049,-.0032),(.0056,-.0026),(.0056,.0026),(.0049,.0032),(.0049,-.0032)],(x,y,z),2,14)
            if i<8:
                X,Y=pos[i+1]; d=np.array((X-x,Y-y,0)); d/=np.linalg.norm(d); u=np.array((-d[1],d[0],0))
                if u[0]-u[1]>0: u=-u
                l.tube(K,[np.array((x,y,z+.0022))+u*.0049+d*.0010,np.array(((x+X)/2,(y+Y)/2,z+.0022))+u*.0044,np.array((X,Y,z+.0022))+u*.0049-d*.0010],.0011,6)
        m[f'belt{i}']=l; Q_.chord=.0017
    PARTS['mg']=dict(action='belt',parts=dict(bolt=dict(move=[0,0,.095]),handle=dict(move=[0,0,.104],recip=False,grab=[.0405,-.007,-.212]),trigger=dict(pivot=[0,-.030,-.0075],rot=[-14,0,0]),
        selector=dict(move=[-.0045,0,0]),magrel=dict(pivot=[-.030,-.033,-.057],rot=[18,0,0]),cover=dict(pivot=[0,.038,-.224],rot=[-72,0,0],grab=[0,.050,.066])),
        port=[.019,.017,-.114],eject=[1.6,-.6,.1],case='556',lock=False,openbolt=True,mag=dict(out=[-.01,-.15,0],rot=[0,0,0],pivot=[-.022,-.034,-.13],grab=[-.064,-.095,-.130],well=[-.022,-.030,-.130]),
        belt=[[x,y,-.128] for x,y in pos])
    Q_.chord=.0011; Q_.fine=True; return b,m
def mg_mag(big=False):
    """belt box: polymer shell with ribs, steel lid with the feed mouth, latch and carrying strap"""
    b=B(); h=.030 if big else 0; w=.092 if big else .080; x=-.022; side(b,D,[(.066,-.039),(.066,-.128-h),(.074,-.138-h),(.186,-.138-h),(.194,-.128-h),(.194,-.039)],w,x,.006)
    for k in range(5): side(b,D,[(.080+.022*k,-.048),(.080+.022*k,-.126-h),(.090+.022*k,-.126-h),(.090+.022*k,-.048)],w+.0040,x,.0014)
    # lid: around the slot the belt comes out of
    x0,x1=x-w/2-.0015,x+w/2+.0015
    for a,c,z0,z1 in((x0,-.0585,.062,.198),(-.0440,x1,.062,.198),(-.0590,-.0435,.062,.098),(-.0590,-.0435,.168,.198)): side(b,G,rect(z0,z1,-.0395,-.0345),c-a,(a+c)/2,.0012)
    b.box(K,(-.0513,-.0396,-.133),(.015,.0006,.070),.0001)
    for z in(.099,.167): side(b,S,[(z-.002,-.035),(z+.002,-.035),(z+.0014,-.0275),(z-.0014,-.0275)],.0150,-.0512,.0006)
    b.box(S,(x0-.0012,-.046,-.130),(.0028,.022,.018),.001); screw(b,x0-.0022,-.040,.124,.0022); screw(b,x0-.0022,-.040,.136,.0022)
    side(b,D,rect(.100,.160,-.050,-.042),.004,x0-.0018,.001)
    b.box(N,(x-w/2-.0024,-.100,-.130),(.0010,.022,.046),.0003); marks(b,x-w/2-.0032,.147,-.102,'556',.008); marks(b,x-w/2-.0032,.147,-.109,'200' if big else '100',.005)
    return b
def pdw():
    """the 5.7 mm bullpup: one smooth body with two thumb holes, the magazine lies flat on top"""
    b=B(); m={}; W=.050
    # body: two walls with the cocking slots, a core with the ejection chute open to below
    a=[(-.232,.0395),(-.244,.028),(-.246,-.098),(-.236,-.110),(-.196,-.110),(-.178,-.100),(-.160,-.062),(-.150,-.020)]; z=[(.170,-.012),(.196,.0),(.202,.014),(.196,.034),(.180,.0395)]
    full=a+[(-.120,-.012)]+z; slot=rect(.036,.136,.0240,.0345)
    slab(b,D,full,-W/2,-.0100,.0032,0,[slot],K); slab(b,D,full,.0100,W/2,0,.0032,[slot],K)
    slab(b,D,a+[(-.1465,-.019),(-.1465,.023),(-.0955,.023),(-.0955,-.012)]+z,-.0100,.0100,0,0)
    for x in(-1,1): side(b,K,slot,.0006,x*.0102,.0001)
    side(b,K,rect(-.1455,-.0965,.0218,.0227),.0198,0,.0002); side(b,K,[(-.155,-.021),(-.147,-.020),(-.147,-.016),(-.155,-.017)],.0300,bev=.0008)
    side(b,D,[(-.012,-.006),(-.030,-.050),(-.046,-.100),(-.052,-.116),(-.100,-.118),(-.108,-.104),(-.092,-.060),(-.084,-.006)],.036,bev=.010) # grip
    side(b,D,[(-.170,-.080),(-.100,-.106),(-.052,-.116),(-.056,-.128),(-.110,-.130),(-.190,-.110)],.036,bev=.007) # bridge below the thumb hole
    side(b,D,[(-.056,-.114),(.002,-.108),(.030,-.092),(.050,-.060),(.060,-.010),(.100,-.010),(.094,-.050),(.074,-.094),(.040,-.122),(.004,-.130),(-.054,-.130)],.032,bev=.008) # guard, foregrip
    side(b,D,[(.090,-.010),(.100,-.034),(.128,-.052),(.146,-.048),(.150,-.030),(.166,-.010)],.034,bev=.007) # hand stop
    for k in range(7):
        for s in(-1,1): b.box(K,(s*.0181,-.046-.0085*k,.041+.0027*k),(.0006,.0022,.030),.0001)
    side(b,K,[(-.150,-.050),(-.158,-.072),(-.186,-.096),(-.226,-.096),(-.230,-.060),(-.226,-.050)],W+.0008,bev=.001); side(b,D,[(-.160,-.058),(-.168,-.074),(-.190,-.088),(-.220,-.088),(-.222,-.058)],W+.0024,bev=.0015)
    for s in(-1,1):
        b.box(K,(s*(W/2+.0002),.0155,0),(.0006,.0012,.290),.0001)
        for zf,y in((-.205,.018),(.165,.004),(-.180,-.012),(.020,.000),(.150,.028),(-.225,-.080)): hexs(b,s*(W/2+.0004),y,zf,.0036,.0016)
    marks(b,W/2,-.066,.002,'57-10926',.0050); marks(b,-W/2,-.030,.004,'57-28',.0050)
    # magazine seat: dark floor, side ledges, feed opening at the rear
    b.box(K,(0,.0393,.027),(.034,.0008,.254),.0002)
    for s in(-1,1): side(b,D,rect(-.150,.088,.0385,.0425),.0030,s*.0250,.001)
    b.box(K,(0,.0399,.197),(.020,.0008,.034),.0002)
    # sight bridge with rail
    side(b,D,[(.093,.0365),(.176,.036),(.158,.066),(.150,.078),(.030,.078),(.022,.070),(.036,.0625),(.0925,.0610)],.040,bev=.005); side(b,G,[(.036,.072),(.146,.072),(.142,.0815),(.040,.0815)],.026,bev=.002); rail(b,.0890,-.035,-.145)
    for s in(-1,1): screw(b,s*.0201,.068,.050,.0034); screw(b,s*.0201,.050,.150,.0034)
    b.cyl(G,(0,.013,-.210),.0135,.030,2,24,.003); b.cyl(S,(0,.013,-.235),.0078,.05,2,18); hider(b,.013,-.262,.0115)
    b.box('rubber',(0,-.036,.2485),(.046,.128,.009),.004,3); lamp(b,-.036,.006,-.150)
    for k in range(8): b.box(K,(0,-.085+.014*k,.2532),(.040,.0022,.0012),.0004)
    # ---- moving
    c=B(); side(c,S,rect(-.142,-.060,.0030,.0215),.0170,0,.0022); c.cyl(S,(0,.013,.055),.0072,.012,2,20,.0006); c.cyl(K,(0,.013,.0488),.0040,.0006,2,16,.0001)
    side(c,S,rect(-.075,-.060,.001,.006),.006,0,.0008)
    for x in(-1,1):
        side(c,K,rect(-.130,-.078,.010,.012),.0006,x*.0086,.0001)
        for k in range(4): side(c,K,rect(-.100+.006*k,-.0975+.006*k,.004,.019),.0006,x*.0086,.0001)
    side(c,K,rect(-.128,-.118,.0028,.0032),.008,0,.0001); c.cyl(K,(0,.0032,.104),.003,.0008,1,12,.0001); m['bolt']=c
    h=B()
    for s in(-1,1):
        side(h,S,rect(.104,.136,.0260,.0336),.0120,s*.0180,.0006); side(h,G,[(.108,.0230),(.128,.0230),(.133,.0300),(.130,.0368),(.112,.0368),(.108,.0310)],.0090,s*.0288,.0024)
        for k in range(4): side(h,K,rect(.113+.0042*k,.1148+.0042*k,.0245,.0355),.0008,s*.0334,.0001)
    m['handle']=h
    t=B(); side(t,S,[(.018,-.008),(.018,-.012),(.010,-.034),(.013,-.046),(.008,-.048),(.002,-.036),(.006,-.012),(.006,-.008)],.008,bev=.0015); m['trigger']=t
    se=B(); se.cyl(G,(0,-.036,.012),.0088,.012,0,18,.002); side(se,N,rect(-.022,-.008,-.040,-.035),.0150,0,.0012); se.cyl('gun_red',(.0062,-.033,.012),.0015,.0008,0,10,.0002); m['selector']=se
    mr=B()
    for s in(-1,1):
        side(mr,G,[(-.214,.026),(-.192,.026),(-.190,.0345),(-.196,.0385),(-.212,.0385)],.0050,s*.0262,.0012)
        for k in range(3): side(mr,K,rect(-.209+.005*k,-.207+.005*k,.028,.037),.0006,s*.0288,.0001)
    m['magrel']=mr
    for k in range(5): m[f'ammo{k}']=pdw_ammo(k)
    PARTS['pdw']=dict(action='blowback',parts=dict(bolt=dict(move=[0,0,.072]),handle=dict(move=[0,0,.068],recip=False,grab=[-.030,.030,-.120]),trigger=dict(pivot=[0,-.008,-.012],rot=[-11,0,0]),
        selector=dict(pivot=[0,-.036,.012],rot=[35,0,0]),magrel=dict(move=[0,-.003,0])),
        port=[0,-.014,.120],eject=[0,-2.0,.15],case='57',lock=False,openbolt=False,mag=dict(out=[0,.085,.025],rot=[-12,0,0],pivot=[0,.050,-.090],grab=[0,.058,.020],well=[0,.040,.070]))
    return b,m
def pdw_ammo(k):
    """ten rounds lying crosswise in two rows; 0 sits next to the feed and is used up last"""
    a=B(); ch=Q_.chord; Q_.chord=.0022
    for j in range(5):
        zf=-.168+.0095*(5*k+j)
        for y,dz in((.0456,0),(.0545,.0030)):
            c=B(); cart(c,0,0,0,'c57'); a.merge(c,T((.0200,y,-zf-dz),(0,90,0)))
    Q_.chord=ch; return a
def pdw_mag(big=False):
    b=B(); side(b,'gun_smoke',[(-.226,.0400),(.085,.0400),(.092,.0440),(.092,.0560),(.084,.0605),(-.200,.0605),(-.226,.0560)],.046,bev=.0022)
    side(b,N,rect(.0685,.0750,.0418,.0588),.042,0,.001); b.tube(S,[(0,.050,-.076),(0,.050,-.089)],.004,8) # follower and spring seat
    b.cyl(K,(0,.0502,.200),.0215,.0196,1,26,.003); side(b,K,[(-.232,.042),(-.220,.042),(-.220,.0590),(-.232,.0560)],.040,bev=.002)
    for z in(-.196,-.214): b.cyl(S,(0,.0601,-z),.0030,.0008,1,12,.0002)
    for s in(-1,1): side(b,K,rect(-.170,.066,.0400,.0414),.0008,s*.0234,.0001)
    if big: side(b,K,[(-.200,.0600),(.060,.0600),(.054,.0665),(-.194,.0665)],.028,bev=.002)
    return b
def sights(b,zr,zf,y=.0415):
    G='gun_metal'; b.box(G,(0,y+.003,-zf),(.0036,.0062,.0065),.0008); [b.box(G,(s*.0068,y+.003,-zr),(.0062,.0064,.0085),.0009) for s in(-1,1)]; b.box('gun_dot',(0,y+.0037,-zf+.0034),(.0018,.0026,.0006),.0002); [b.box('gun_dot',(s*.0068,y+.0037,-zr+.0044),(.0018,.0022,.0006),.0002) for s in(-1,1)]
def light(b,z=0):
    b.box(D,(0,-.0185,-.085-z),(.0265,.019,.048),.004,2); b.lathe(G,[(0,-.0085),(.0108,-.0085),(.0118,-.007),(.0118,.0085),(0,.0085)],(0,-.0185,-.115-z),2,20); b.cyl('lens',(0,-.0185,-.1237-z),.0094,.001,2,18)
def stud(b,m,s,v,z,x,r=.0008,h=.0008):
    """one point of a chequered grip: a flat pyramid"""
    c=[(-r,-r),(-r,r),(r,r),(r,-r)]; P=[];I=[]
    for k in range(4):
        (y0,z0),(y1,z1)=c[k],c[(k+1)%4]; t=[(s*x,v+y0,z+z0),(s*x,v+y1,z+z1),(s*(x+h),v,z)]; P+=t if s<0 else [t[1],t[0],t[2]]; I+=[3*k,3*k+1,3*k+2]
    b.add(m,np.array(P),np.array(I))
def inpoly(p,x,y):
    c=False
    for i in range(len(p)):
        (a,b),(d,e)=p[i-1],p[i]
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def p57():
    """long light pistol for the 5.7 mm round, outline measured from photographs: squared slide cover, curved back, two chequered panels"""
    b=B(); s=B(); br=B(); t=B(); sl=B(); rl=B(); mr=B(); mg_=B(); am=B()
    def q(*l):
        o=[]
        for x,y in l: t_=.0415-(y-80)*.000198; o.append((-.066+(x-243)*.0002, t_ if t_>.0247 else .0247+(t_-.0247)*1.08))
        return o
    def both(g,m,pts,w,h,bev=.0002): [side(g,m,q(*pts),h,s_*w/2,bev) for s_ in(-1,1)]
    def pin(g,x,y,r,w,m=S): (z,v),=q((x,y)); g.cyl(m,(0,v,-z),r,w,0,18,.0004); g.cyl(K,(0,v,-z),r*.45,w+.0006,0,6)
    # ---- slide cover
    top=[(266,166),(272,104),(298,80),(560,80)]; end=[(955,80),(978,92),(1284,92),(1294,104),(1294,190),(962,190),(962,166)]
    slab(s,D,q(*top,(692,82),(905,80),*end),-.0134,-.0090,.0026,0)
    slab(s,D,q(*top,(690,82),(692,150),(890,150),(892,86),(905,80),*end),-.0090,.0134,0,.0010)
    side(s,K,q((695,95),(885,95),(885,148),(695,148)),.0006,-.0087,.0001)
    side(s,D,q((985,104),(1288,104),(1288,120),(985,120)),.0276,bev=.0007)
    both(s,D,[(322,84),(302,150),(312,152),(334,86)],.0270,.0016,.0004)
    for k in range(9): both(s,K,[(338+21*k,94),(344+21*k,94),(338+21*k+8,150),(332+21*k+8,150)],.0268,.0010)
    both(s,K,[(530,84),(572,120),(570,164),(574,164),(577,120),(536,84)],.0268,.0006)
    side(s,G,q((336,66),(462,66),(462,80),(336,80)),.0125,bev=.0008); sights(s,-.047,.131)
    side(s,S,q((660,104),(691,104),(691,122),(668,122)),.0016,.0134,.0003) # extractor
    side(s,K,q((268,108),(270,108),(268,160),(266,160)),.011,0,.0001)
    marks(s,-.0134,.074,.030,'57-28',.0040); marks(s,.0134,.090,.030,'00936',.0040); s.cyl(K,(0,.0292,-.1441),.0066,.0006,2,24,.0001)
    # ---- barrel
    br.cyl(S,(0,.0292,-.1045),.0052,.085,2,24,.0006); br.lathe(S,[(.0032,-.001),(.0056,-.001),(.0056,.0006),(.0032,.0006),(.0032,-.001)],(0,.0292,-.1464),2,24); br.cyl(K,(0,.0292,-.1470),.0033,.0006,2,20,.0001)
    side(br,S,q((694,90),(886,90),(886,150),(694,150)),.0216,.0022,.0012); br.cyl(K,(0,.0292,-.0234),.0042,.0006,2,18,.0001); marks(br,.0131,.030,.032,'57',.0040)
    side(br,S,q((694,148),(760,148),(790,185),(730,185)),.0070,0,.001)
    # ---- frame with the magazine channel
    f=[(248,170),(243,228),(243,264),(258,288),(318,314),(344,336),(350,364),(336,408),(302,440),(272,560),(250,662),(240,718),(254,741)]
    f2=[(533,680),(546,600),(578,540),(584,462),(600,436),(618,404),(616,356),(636,312),(658,292),(860,290),(905,298),(985,296),(985,252),(1292,250),(1292,194),(962,194),(962,170)]
    full=q(*f,(310,748),(374,745),(400,718),(526,706),*f2)
    slab(b,D,full,-.0131,-.0088,.0030,0); slab(b,D,full,.0088,.0131,0,.0030)
    slab(b,D,q(*f,(262,743),(428,206),(650,206),(514,707),(526,706),*f2),-.0088,.0088,0,0)
    shells(b,D,q((256,196),(256,262),(320,302),(400,268),(470,262),(468,240),(430,206),(396,200)),.0278,.0088,.0018); shells(b,D,q((300,446),(360,420),(470,400),(560,420),(578,470),(574,540),(540,600),(522,696),(400,706),(300,726),(256,700)),.0292,.0088,.0022)
    R=[(302,436),(364,436),(310,668),(256,668)]; F=[(474,430),(576,436),(574,540),(544,596),(526,668),(424,668)]
    for i in range(30):
        for j in range(24):
            x,y=258+11.5*i,440+10.4*j
            if inpoly(R,x,y) or inpoly(F,x,y): (z,v),=q((x,y)); [stud(b,D,s_,v,-z,.0145) for s_ in(-1,1)]
    side(b,D,q((584,440),(800,432),(868,416),(905,380),(914,296),(864,296),(882,322),(872,368),(850,394),(780,404),(620,410),(600,400)),.0116,bev=.0022)
    both(b,D,[(656,172),(820,172),(818,226),(808,234),(656,230)],.0264,.0012,.0004)
    both(b,S,[(1008,222),(1168,222),(1168,244),(1008,244)],.0262,.0012,.0004)
    for x,y,r in((277,195,.0019),(378,195,.0019),(685,247,.0027),(901,236,.0027)): pin(b,x,y,r,.0276)
    side(b,D,q((985,244),(1290,244),(1290,272),(985,272)),.0180,bev=.0010); side(b,K,q((975,196),(1292,196),(1292,202),(975,202)),.0272,bev=.0003)
    for k in range(6): side(b,D,q((990+50*k,246),(1020+50*k,246),(1020+50*k,292),(990+50*k,292)),.0222,bev=.0009)
    for x in(-.0088,.0088): side(b,S,q((300,162),(420,162),(420,172),(300,172)),.0022,x,.0003); side(b,S,q((1180,186),(1260,186),(1260,196),(1180,196)),.0022,x,.0003)
    b.cyl(S,(0,.0195,-.092),.0022,.104,2,14,.0005); b.cyl(K,(0,.0195,-.1440),.0030,.0016,2,16,.0002)
    for k in range(18): b.lathe(S,[(.0026,-.0009),(.0038,-.0003),(.0038,.0003),(.0026,.0009),(.0026,-.0009)],(0,.0195,-.068-.0041*k),2,14)
    light(b,.014); b.box(D,(0,-.0064,-.097),(.0170,.0080,.0340),.0012)
    # ---- controls
    side(t,D,q((660,290),(716,286),(719,340),(727,370),(749,395),(745,408),(716,405),(697,382),(690,320),(656,308)),.0070,bev=.0016); side(t,G,q((712,330),(717,330),(724,366),(740,390),(734,394),(714,368)),.0026,0,.0005)
    for s_ in(-1,1): (z,v),=q((718,202)); sl.cyl(S,(s_*.0142,v,-z),.0058,.0030,0,28,.0008); side(sl,S,q((715,188),(772,172),(786,186),(728,216)),.0022,s_*.0152,.0006)
    side(mr,S,q((558,372),(612,384),(624,400),(616,420),(560,410)),.0290,bev=.0012)
    for k in range(3): both(mr,K,[(572+14*k,384+3*k),(578+14*k,385+3*k),(574+14*k,408+3*k),(568+14*k,407+3*k)],.0292,.0006,.0001)
    side(rl,G,q((462,196),(540,194),(596,200),(602,212),(560,214),(466,214)),.0028,-.0145,.0008)
    for k in range(4): side(rl,K,q((470+13*k,198),(476+13*k,198),(476+13*k,211),(470+13*k,211)),.0006,-.0160,.0001)
    # ---- magazine
    side(mg_,D,q((266,741),(417,252),(634,252),(511,706)),.0166,0,.0020)
    for x in(-1,1):
        side(mg_,D,q((415,256),(430,210),(645,210),(634,256)),.0012,x*.0077,.0003); side(mg_,D,q((430,212),(430,184),(446,184),(462,200),(610,200),(630,184),(645,184),(645,212)),.0012,x*.0077,.0003)
        for k in range(6): (z,v),=q((360+22*(5-k)*1.0,640-60*(5-k))); mg_.cyl(K,(x*.0084,v,-z),.0022,.0004,0,10,.0001)
    side(mg_,D,q((415,256),(430,210),(438,210),(424,256)),.0162,0,.0004); side(mg_,D,q((624,256),(637,210),(645,210),(634,256)),.0162,0,.0004); side(mg_,N,q((423,235),(633,235),(629,253),(417,253)),.0140,0,.0006)
    side(mg_,K,q((246,730),(400,716),(530,704),(536,720),(400,740),(320,762),(246,754)),.0286,bev=.0024)
    for x,y_ in((.0018,.0192),(-.0020,.0129)): cart(am,x,y_,.0282,'c57')
    PARTS['pistol57']=dict(action='pistol',parts=dict(slide=dict(move=[0,0,.040]),barrel=dict(move=[0,0,.003]),trigger=dict(pivot=[0,-.002,-.0236],rot=[-12,0,0]),
        selector=dict(pivot=[0,.0168,-.029],rot=[-28,0,0]),release=dict(pivot=[-.0145,.0162,-.0058],rot=[7,0,0],grab=[-.0168,.017,.018]),magrel=dict(move=[-.0022,0,0])),
        port=[.012,.033,-.043],eject=[2.2,1.4,.6],case='57',lock=True,openbolt=False,mag=dict(out=[0,-.135,.039],rot=[0,0,0],pivot=[0,-.03,.012],grab=[0,-.085,.032],well=[0,-.085,.030]))
    emit('pistol57',b,dict(slide=s,barrel=br,trigger=t,selector=sl,release=rl,magrel=mr,ammo=am),dict(mag=mg_),bn='pistol')
def shells(b,m,pts,w,c,bev=.003):
    """an overlay on both sides that leaves the magazine channel open"""
    slab(b,m,pts,-w/2,-c,bev,0); slab(b,m,pts,c,w/2,0,bev)
def p99():
    """compact service pistol, outline measured from photographs: angular slide, deep curved grip with a rubber back and finger ribs"""
    b=B(); s=B(); br=B(); t=B(); rl=B(); mr=B(); mg_=B(); am=B()
    def q(*l):
        o=[]
        for x,y in l: t_=.0415-(y-93)*.000126; o.append((-.063+(x-235)*.000134,.0155+(t_-.0189)*(1.15 if t_>.0189 else 1.12)))
        return o
    def both(g,m,pts,w,h,bev=.0002): [side(g,m,q(*pts),h,s_*w/2,bev) for s_ in(-1,1)]
    def pin(g,x,y,r,w,m=S): (z,v),=q((x,y)); g.cyl(m,(0,v,-z),r,w,0,18,.0004); g.cyl(K,(0,v,-z),r*.45,w+.0006,0,6)
    # ---- slide: a left wall and the part with the ejection opening
    top=[(234,272),(236,205),(250,140),(290,93)]; end=[(1650,93),(1663,108),(1663,272)]
    slab(s,G,q(*top,*end),-.0109,-.0070,.0022,0)
    slab(s,G,q(*top,(886,93),(889,101),(889,196),(1115,196),(1115,93),*end),-.0070,.0109,0,.0030)
    side(s,K,q((892,110),(1112,110),(1112,194),(892,194)),.0006,-.0068,.0001); side(s,K,q((892,195),(1112,195),(1112,197),(892,197)),.0172,.0016,.0001)
    side(s,G,q((234,272),(236,198),(1130,198),(1330,206),(1663,206),(1663,272)),.0256,bev=.0010); side(s,G,q((1117,98),(1345,98),(1328,190),(1350,206),(1148,206),(1117,150)),.0244,bev=.0010)
    both(s,G,[(250,150),(300,104),(800,104),(884,112),(860,176),(840,190),(250,192)],.0234,.0010,.0004)
    both(s,K,[(468,166),(480,160),(882,160),(882,194),(480,194),(468,188)],.0240,.0005); both(s,G,[(476,168),(850,168),(836,188),(476,188)],.0242,.0010,.0004)
    side(s,S,q((844,166),(886,166),(886,188),(852,188)),.0016,.0122,.0003) # extractor
    for k in range(17): both(s,K,[(336+20*k,200),(343+20*k,200),(326+20*k,268),(319+20*k,268)],.0256,.0009)
    side(s,K,q((232,214),(235,214),(235,262),(232,262)),.012,0,.0001); (z,v),=q((233,238)); s.cyl(S,(0,v,-z),.0024,.001,2,14,.0002) # striker cover
    s.cyl('gun_red',(0,.0290,.0636),.0022,.0012,2,14,.0003); side(s,G,q((640,84),(740,84),(740,96),(640,96)),.0085,-.0050,.0005); sights(s,-.046,.112)
    s.cyl(K,(0,.0292,-.1281),.0076,.0006,2,24,.0001)
    marks(s,-.0128,.040,.019,'919-0372',.0038); marks(s,.0128,.090,.019,'9X19'.replace('X','-'),.0038)
    # ---- barrel: tube with the muzzle and the square chamber hood in the opening
    br.cyl(S,(0,.0292,-.0915),.0067,.076,2,24,.0006); br.cyl(K,(0,.0292,-.1297),.0046,.0006,2,24,.0001)
    br.lathe(S,[(.0047,-.0006),(.0067,-.0006),(.0067,.0004),(.0047,.0004),(.0047,-.0006)],(0,.0292,-.1294),2,24)
    side(br,S,q((892,97),(1110,97),(1112,193),(892,193)),.0172,.0019,.0012); side(br,S,q((1100,120),(1200,130),(1200,188),(1100,193)),.0100,0,.001)
    br.cyl(K,(0,.0292,-.0250),.0052,.0006,2,20,.0001); marks(br,.0106,.031,.033,'919',.0040)
    side(br,S,q((892,190),(960,190),(990,300),(930,300)),.0070,0,.001) # locking lug and feed ramp
    # ---- frame: side walls and a core with the magazine channel
    f=[(236,280),(238,358),(254,379),(300,370),(348,385),(390,420),(410,460),(412,500),(394,544),(350,640),(292,740),(262,812),(250,900),(255,960),(280,1080),(298,1094),(320,1090),(332,1058)]
    f2=[(660,1086),(664,1060),(645,1000),(650,930),(680,880),(690,830),(725,770),(745,700),(748,600),(752,540),(790,515),(826,480),(850,440),(880,410),(990,402),(1240,404),(1345,410),(1620,385),(1660,360),(1660,280)]
    slab(b,D,q(*f,*f2),-.0131,-.0093,.0028,0); slab(b,D,q(*f,*f2),.0093,.0131,0,.0028)
    slab(b,D,q(*f,(372,1061),(528,322),(760,322),(612,1082),*f2),-.0093,.0093,0,0)
    shells(b,D,q((420,560),(450,500),(560,540),(740,600),(738,700),(716,770),(682,830),(640,930),(590,930),(360,850),(350,900),(300,900),(290,800),(340,700)),.0292,.0093,.0055); shells(b,D,q((362,860),(576,934),(582,1032),(350,1020)),.0284,.0093,.0018)
    shells(b,'rubber',q((416,498),(450,496),(440,600),(400,760),(346,918),(250,922),(248,880),(264,790),(296,720),(366,610),(392,545)),.0298,.0093,.0042)
    P=[(470,560),(590,590),(500,840),(370,830),(420,700)]
    for i in range(9):
        for j in range(16):
            x,y=380+30*i+(j%2)*15,560+20*j
            if inpoly(P,x,y): (z,v),=q((x,y)); [stud(b,D,s_,v,-z,.0145,.0010) for s_ in(-1,1)]
    both(b,K,[(612,592),(660,590),(664,606),(640,650),(610,740),(570,890),(540,900),(492,870),(494,840),(596,606)],.0290,.0007,.0003); both(b,D,[(616,602),(650,600),(626,650),(596,740),(558,886),(540,890),(504,864),(506,842),(604,612)],.0292,.0009,.0004)
    for k in range(8):
        y=640+44*k; x=(745,742,735,716,692,684,668,650)[k]
        both(b,K,[(x-78,y),(x-8,y+10),(x-8,y+15),(x-78,y+5)],.0290,.0010)
    side(b,D,q((750,540),(748,628),(800,620),(850,612),(900,640),(940,649),(1226,646),(1235,600),(1246,500),(1272,460),(1340,408),(1236,404),(1225,440),(1228,560),(1200,600),(1168,612),(1100,608),(1048,594),(1000,610),(930,612),(870,590),(832,546),(824,496)),.0142,bev=.0007)
    side(b,G,q((1000,284),(1080,284),(1082,380),(1072,403),(1000,402)),.0276,bev=.0012); both(b,K,[(1300,322),(1610,322),(1610,342),(1300,342)],.0262,.0006); both(b,D,[(1300,290),(1655,290),(1655,300),(1300,300)],.0264,.0010,.0003)
    side(b,S,q((1296,284),(1316,284),(1316,312),(1342,322),(1318,350),(1312,384),(1278,376)),.0268,bev=.0006)
    both(b,K,[(490,298),(880,298),(896,320),(880,350),(490,350),(474,322)],.0262,.0005); both(b,K,[(1150,298),(1250,298),(1262,322),(1250,346),(1150,346),(1138,322)],.0262,.0005)
    for x,y,r,w in((951,332,.0024,.0274),(1120,356,.0013,.0270),(452,410,.0015,.0272),(300,970,.0022,.0268)): pin(b,x,y,r,w)
    for k in range(7): (z,v),=q((1244,500+20*k)); b.box(D,(0,v,-z),(.0130,.0012,.0014),.0004)
    # rails, recoil spring and guide rod under the barrel, lamp
    for x in(-.0088,.0088): side(b,S,q((300,262),(420,262),(420,284),(300,284)),.0022,x,.0003); side(b,S,q((1120,262),(1200,262),(1200,284),(1120,284)),.0022,x,.0003)
    b.cyl(S,(0,.0195,-.077),.0022,.101,2,14,.0005); b.cyl(K,(0,.0195,-.1286),.0030,.0016,2,16,.0002)
    for k in range(18): b.lathe(S,[(.0026,-.0009),(.0038,-.0003),(.0038,.0003),(.0026,.0009),(.0026,-.0009)],(0,.0195,-.052-.0041*k),2,14)
    light(b,.012)
    # ---- controls
    side(t,G,q((880,410),(990,403),(1006,440),(1000,480),(1016,520),(1042,550),(1076,558),(1070,569),(1030,566),(990,540),(965,500),(950,484),(895,480),(870,458)),.0074,bev=.0018); side(t,K,q((972,430),(986,430),(998,520),(986,520)),.0026,0,.0006)
    side(mr,G,q((752,536),(788,518),(822,522),(832,556),(870,596),(840,616),(752,630)),.0300,bev=.0016)
    for k in range(4): both(mr,K,[(766+14*k,560+9*k),(772+14*k,560+9*k),(764+14*k,612+2*k),(758+14*k,612+2*k)],.0302,.0006,.0001)
    side(rl,G,q((684,290),(760,288),(872,300),(892,314),(876,328),(850,318),(760,310),(690,308)),.0028,-.0143,.0008)
    for k in range(4): side(rl,K,q((694+13*k,292),(700+13*k,292),(700+13*k,306),(694+13*k,306)),.0006,-.0158,.0001)
    # ---- magazine
    side(mg_,G,q((375,1060),(513,415),(736,415),(607,1080)),.0174,0,.0022)
    for x in(-1,1):
        side(mg_,G,q((511,420),(531,330),(752,330),(736,420)),.0012,x*.0081,.0003); side(mg_,G,q((531,332),(531,298),(547,298),(575,318),(708,318),(736,298),(752,298),(752,332)),.0012,x*.0081,.0003)
        for k in range(5): (z,v),=q((470+22*(4-k),700+60*k-40)); mg_.cyl(K,(x*.0088,v,-z),.0022,.0004,0,10,.0001)
    side(mg_,G,q((511,420),(531,330),(540,330),(520,420)),.0170,0,.0004); side(mg_,G,q((727,420),(743,330),(752,330),(736,420)),.0170,0,.0004); side(mg_,N,q((522,390),(730,390),(726,416),(518,416)),.0146,0,.0006)
    side(mg_,K,q((330,1056),(660,1086),(670,1104),(640,1124),(560,1132),(330,1102)),.0290,bev=.0022)
    for x,y_ in((.0020,.0094),(-.0022,.0024)): cart(am,x,y_,.0222,'c9')
    PARTS['pistol99']=dict(action='pistol',parts=dict(slide=dict(move=[0,0,.038]),barrel=dict(pivot=[0,.0292,-.118],rot=[2.4,0,0],move=[0,-.0006,.0028]),trigger=dict(pivot=[0,-.004,-.0272],rot=[-12,0,0]),
        release=dict(pivot=[-.0143,.009,-.0245],rot=[7,0,0],grab=[-.0165,.0095,-.001]),magrel=dict(pivot=[0,-.030,-.021],rot=[9,0,0])),
        port=[.010,.034,-.040],eject=[2.2,1.4,.6],case='9',lock=True,openbolt=False,mag=dict(out=[0,-.137,.029],rot=[0,0,0],pivot=[0,-.04,.005],grab=[0,-.097,.022],well=[0,-.093,.018]))
    emit('pistol99',b,dict(slide=s,barrel=br,trigger=t,release=rl,magrel=mr,ammo=am),dict(mag=mg_),bn='pistol')
def wa():
    """semi-automatic precision rifle, outline measured from photographs: action behind the grip, free barrel between a top bar and a walnut forearm"""
    b=B(); m={}; WD='gun_wood'; q=lambda *l:[(-.340+(x-35)*.000755,.056-(y-748)*.000755) for x,y in l]
    def screw(x,y,w,r=.0034): (z,v),=q((x,y)); b.cyl(S,(0,v,-z),r,w,0,18,.0005); b.box(K,(0,v,-z),(w+.0006,.0009,r*1.3),.0002); b.box(K,(0,v,-z),(w+.0006,r*1.3,.0009),.0002)
    def both(m,pts,w,h,bev=.0002): [side(b,m,q(*pts),h,s*w/2,bev) for s in(-1,1)]
    recv(b,G,q((84,762),(100,756),(368,756),(368,856),(84,858)),.0412,[rect(-.209,-.130,.0130,.0395)],bev=.0018,lholes=[rect(-.252,-.135,.0245,.0345)],xl=-.0125) # rear plates with the port
    b.lathe(S,[(.0118,-.015),(.0136,-.015),(.0136,.015),(.0118,.015),(.0118,-.015)],(0,.025,.119),2,24); side(b,S,[(-.149,.010),(-.129,.010),(-.129,.0138),(-.139,.0138)],.014,.004,.0004)
    for y in(.0406,.0119): side(b,G,rect(-.211,-.128,y-.0010,y+.0010),.0012,.0209,.0003)
    side(b,G,[(-.130,.018),(-.112,.022),(-.112,.032),(-.130,.037)],.006,.0211,.0018)
    side(b,G,q((364,752),(374,748),(690,748),(724,764),(748,776),(748,836),(604,838),(580,872),(470,872),(364,862)),.0420,bev=.0026)
    for y,x1 in((772,684),(782,684),(806,640)): both(K,[(412,y),(x1,y),(x1,y+2.4),(412,y+2.4)],.0420,.0007)
    both(K,[(366,780),(404,780),(404,820),(366,820)],.0420,.0009,.0003); marks(b,.0207,-.285,-.006,'300-00117',.0046); marks(b,-.0207,-.200,-.008,'7-62',.0050)
    both(G,[(322,822),(364,822),(364,848),(322,848)],.0414,.0010,.0004)
    for x,y in((375,766),(503,764),(347,769),(347,852),(705,760),(165,824),(192,824),(326,769)): screw(x,y,.0434 if x>366 else .0426,.0036 if x>300 else .0026)
    screw(661,817,.0450,.0060); b.cyl(G,(.0240,q((661,817))[0][1],-q((661,817))[0][0]),.0052,.0100,0,20,.0010)
    # walnut: rear part, grip with the thumb hole between them, cheek piece
    wl=[(88,862),(372,857),(371,878),(346,881),(335,900),(344,920),(369,928),(372,1004),(350,968),(330,926),(292,914),(284,934),(256,941),(212,920),(166,935),(150,960),(150,996),(90,1001)]
    slab(b,WD,q(*wl),-.0218,-.0157,.0060,0); slab(b,WD,q(*wl),.0157,.0218,0,.0060) # hollow round the magazine
    slab(b,WD,q((88,862),(193,860),(193,930),(166,935),(150,960),(150,996),(90,1001)),-.0157,.0157,0,0)
    slab(b,WD,q((327,858),(372,857),(371,878),(346,881),(335,900),(344,920),(369,928),(372,1004),(350,968),(330,926),(327,925)),-.0157,.0157,0,0)
    side(b,K,rect(-.2225,-.1265,-.0280,-.0272),.0312,0,.0002)
    side(b,WD,q((364,857),(466,855),(469,900),(456,936),(456,1014),(366,1011),(362,928),(394,920),(405,896),(396,881),(364,878)),.0400,bev=.0072)
    side(b,WD,q((90,768),(94,752),(112,744),(290,739),(332,752),(366,755),(366,768)),.0400,bev=.0060)
    for x,y in((110,890),(440,872)): screw(x,y,.0424,.0040)
    R=[(376,940),(450,940),(450,1004),(376,1000)]
    for i in range(30):
        for j in range(18):
            x,y=378+4.6*i+(j%2)*2.3,944+4.2*j
            if x<448 and y<1000: (z,v),=q((x,y)); [stud(b,WD,s,v,-z,.0199,.0010) for s in(-1,1)] # stippling
    side(b,'rubber',q((35,776),(42,764),(86,764),(88,940),(42,938),(35,926)),.0400,bev=.0060); side(b,G,q((80,764),(90,764),(92,940),(82,940)),.0380,bev=.0010); screw(66,888,.0412,.0040)
    # trigger group
    side(b,G,q((470,868),(484,868),(480,898),(502,906),(544,902),(566,868),(582,868),(560,908),(548,914),(500,916),(468,906)),.0130,bev=.0014)
    m['trigger']=B(); side(m['trigger'],S,q((520,862),(536,862),(536,868),(532,882),(534,894),(526,897),(519,884),(520,868)),.0074,bev=.0014)
    se=B()
    for s in(-1,1): (z,v),=q((546,856)); se.cyl(G,(s*.0214,v,-z),.0056,.0048,0,20,.0008); side(se,G,[(z-.002,v+.0028),(z-.019,v+.0014),(z-.019,v-.0022),(z-.002,v-.0032)],.0030,s*.0236,.0010); se.cyl(S,(s*.0242,v,-z),.0022,.0012,0,12,.0003)
    m['selector']=se
    # forearm: walnut under the barrel, ribbed below
    side(b,WD,[(.062,-.036),(.070,-.0450),(.110,-.0440),(.300,-.0380),(.446,-.0335),(.452,-.0300),(.452,.0010),(.446,.0050),(.190,.0060),(.186,-.0120),(.080,-.0130)],.0440,bev=.0075)
    for k in range(9): [b.box(K,(s*.0219,-.020,-.225-.022*k),(.0012,.0180,.0036),.0005) for s in(-1,1)]
    # top bar, end bracket, barrel with flutes, gas block and slotted hider
    side(b,G,[(.170,.0420),(.462,.0420),(.462,.0545),(.170,.0545)],.0220,bev=.0016)
    for k in range(6): b.box(K,(0,.0482,-.205-.042*k),(.0228,.0050,.0280),.0018)
    side(b,G,[(.458,-.0210),(.484,-.0210),(.486,-.0180),(.486,.0540),(.482,.0570),(.458,.0570)],.0300,bev=.0022)
    for y in(.0480,-.0120): b.cyl(S,(0,y,-.4865),.0036,.0024,2,18,.0004); b.cyl(S,(0,y,-.472),.0034,.0312,0,18,.0005)
    b.lathe(S,[(0,-.500),(.0098,-.500),(.0104,-.498),(.0112,-.200),(.0118,.10),(.0118,.140),(0,.140)],(0,.025,0),2,36)
    for a in range(8): c=a*np.pi/4+.39; b.box(K,(np.cos(c)*.0109,.025+np.sin(c)*.0109,-.318),(.0030,.0030,.260),.0010)
    side(b,G,[(.214,.0140),(.262,.0140),(.268,.0200),(.268,.0400),(.214,.0400)],.0240,bev=.0024); b.cyl(S,(0,.0385,-.190),.0046,.050,2,18)
    b.lathe(S,[(0,-.040),(.0112,-.040),(.0124,-.0385),(.0124,.004),(.0150,.007),(.0150,.018),(.0128,.021),(.0128,.030),(0,.030)],(0,.025,-.526),2,36); b.cyl(K,(0,.025,-.5663),.0062,.001,2,24)
    for a in range(6): c=a*np.pi/3; b.box(K,(np.cos(c)*.0117,.025+np.sin(c)*.0117,-.546),(.0040,.0040,.026),.0012)
    # bipod, folded back along the forearm
    b.cyl(G,(0,.0610,-.462),.0062,.0560,0,24,.0014)
    for s in(-1,1):
        b.lathe(G,[(0,-.008),(.0085,-.008),(.0095,-.0065),(.0095,.0065),(.0085,.008),(0,.008)],(s*.0270,.0610,-.462),0,24)
        b.tube(G,[(s*.0290,.0560,-.455),(s*.0300,.0200,-.430),(s*.0290,.0060,-.400),(s*.0285,-.0040,-.225)],.0046,12); b.tube(S,[(s*.0285,-.0030,-.240),(s*.0285,-.0085,-.150)],.0034,12); b.box('rubber',(s*.0285,-.0095,-.146),(.0110,.0110,.0180),.0030)
    for z in(.045,-.120): side(b,G,[(-z-.014,.054),(-z+.014,.054),(-z+.010,.066),(-z-.010,.066)],.0230,bev=.0020); [b.cyl(S,(s*.0118,.0600,z),.0036,.0030,0,18,.0006) for s in(-1,1)]
    rail(b,.0646,.062,-.140)
    # ---- moving
    m['bolt']=carrier(-.236,-.128,.0115,.025)
    h=B(); side(h,S,rect(-.162,-.136,.0253,.0337),.0085,-.0150,.0005); h.cyl(G,(-.0262,.0295,.149),.0032,.016,0,16,.0006); h.cyl(G,(-.0395,.0295,.149),.0064,.016,0,24,.0020)
    for k in range(10): q_=k*np.pi/5; h.box(K,(-.0395,.0295+np.sin(q_)*.0063,.149+np.cos(q_)*.0063),(.013,.0012,.0012),.0002)
    h.cyl(S,(-.0478,.0295,.149),.0030,.0006,0,12,.0001); m['handle']=h
    r=B(); side(r,G,rect(-.122,-.102,-.014,.000),.0036,-.0216,.0014)
    for k in range(4): side(r,K,rect(-.119+.0042*k,-.1175+.0042*k,-.012,-.002),.0006,-.0236,.0001)
    m['release']=r
    p=B()
    for s_ in(-1,1): p.cyl(G,(s_*.0228,-.043,.119),.0062,.0034,0,20,.0009); p.cyl(K,(s_*.0246,-.043,.119),.0038,.0006,0,14,.0001)
    m['magrel']=p
    mag,am=boxmag([(-.222,-.050),(-.216,-.088)],.092,.030,G,'c300',top=.008,floor=D); m['ammo']=am
    for s in(-1,1):
        for k in range(3): side(mag,K,[(-.206,-.050-.010*k),(-.150,-.046-.010*k),(-.150,-.049-.010*k),(-.206,-.053-.010*k)],.0008,s*.0151,.0002)
    PARTS['wa']=dict(action='gas',parts=dict(bolt=dict(move=[0,0,.095]),handle=dict(move=[0,0,.090],recip=False,grab=[-.042,.0295,.149]),trigger=dict(pivot=[0,-.031,-.032],rot=[-13,0,0]),
        selector=dict(pivot=[0,-.0255,-.046],rot=[55,0,0]),release=dict(move=[.0025,0,0],grab=[-.025,-.007,.112]),magrel=dict(move=[-.0022,0,0])),
        port=[.021,.026,.170],eject=[2.2,1.3,.7],case='300',lock=True,openbolt=False,mag=dict(out=[0,-.14,0],rot=[0,0,0],pivot=[0,-.05,.176],grab=[0,-.085,.175],well=[0,-.072,.176]))
    return b,m,mag
ONLY=sys.argv[2:]; want=lambda n:not ONLY or n in ONLY
def W(n,**m):
    if want(n): write_glb(f'{OUT}/{n}.glb',ao({k:v.prims() for k,v in m.items()}))
if want('kompakt'): b,m,mag=kompakt(); emit('kompakt',b,m,dict(mag=mag,magbig=boxmag(AR_B,.058,.0225,D,'c556',floor=K)[0]),irons(.0646,.040,-.170))
if want('bullpup'): b,m,mag=bullpup(); emit('bullpup',b,m,dict(mag=mag,magbig=boxmag(BP_B,.060,.0225,D,'c556',floor=K)[0]),irons(.0646,.062,-.112))
if want('kampf'): b,m,mag=kampf(); emit('kampf',b,m,dict(mag=mag,magbig=boxmag(BR_B,.078,.0245,G,'c762')[0]),irons(.0646,.045,-.350))
if want('mg'): b,m=mg(); emit('mg',b,m,dict(mag=mg_mag(),magbig=mg_mag(True)),irons(.0646,.045,-.180))
if want('pdw'): b,m=pdw(); emit('pdw',b,m,dict(mag=pdw_mag(),magbig=pdw_mag(True)),irons(.0890,-.045,-.135))
if want('pistol57'): p57()
if want('pistol99'): p99()
if want('wa'): b,m,mag=wa(); emit('wa',b,m,dict(mag=mag))
old=f'{OUT}/parts_arms.json'; import os
if ONLY and os.path.exists(old): PARTS={**json.load(open(old)),**PARTS}
json.dump(PARTS,open(old,'w'),separators=(',',':'))
