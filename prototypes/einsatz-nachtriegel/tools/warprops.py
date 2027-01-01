# PROTOTYPE - NOT FOR PRODUCTION
"""War zone props -> glb, materials by their names in scripts/assets.gd (new ones: gun_olive, gun_crate, gun_tarp, flag).
usage: warprops.py <out assets dir> [names]; needs models.py, arms.py, glb.py, fuse.py beside it. Guns and the designator look to -Z, other props have their front at +Z."""
import sys, os, json, struct, subprocess, tempfile, numpy as np
from glb import *
from fuse import read
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=sys.argv[1]; ONLY=sys.argv[2:]
src=open(f'{HERE}/models.py').read()
exec(src[src.index('def side('):src.index('def supp(')]); exec(src[src.index('def inward('):src.index('def door():')]); exec(src[src.index('class Gun(B):'):src.index('def ext(')])
_add=B.add
def lean(s,mat,p,i,n=None,uv=None):
    """without the empty triangles in the middle of round caps"""
    p=np.asarray(p,float).reshape(-1,3); t=np.asarray(i).reshape(-1,3); a=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1); return _add(s,mat,p,t[a>1e-12].reshape(-1),n,uv)
B.add=lean
def cyl_(s,mat,c,r,h,axis=1,n=16,bev=0.002,M=None):
    b=min(bev,r*.5,h*.4); k=2 if bev>=.004 else 1; a=np.linspace(0,np.pi/2,k+1); lo=[(r-b+b*np.sin(t),-h/2+b-b*np.cos(t)) for t in a] if r>.0032 else [(r,-h/2)]; return s.lathe(mat,[(0,-h/2)]+lo+[(x,-y) for x,y in lo[::-1]]+[(0,h/2)],c,axis,n,M)
Gun.cyl=cyl_
O,D,K,S,M_,RB,CR,TP,BR='gun_olive','gun_poly','gun_dark','gun_steel','gun_metal','rubber','gun_crate','gun_tarp','gun_brass'
def big(c=.02,lo=8,hi=28): Q_.chord=c; Q_.lo=lo; Q_.hi=hi; Q_.fine=False
def Q(b,m,a,c,bev=.004,M=None): a,c=np.array(a,float),np.array(c,float); b.box(m,(a+c)/2,np.abs(c-a),bev,M=M)
def put(path,nodes,rad,inset=0,ns=48,at={},soft={}):
    """nodes: {name: builder}; at: {name: place}: the node sits there and its mesh is given relative to that point"""
    P=ao({k:b.prims() for k,b in nodes.items()},rad,ns,inset)
    for ps in P.values():
        for p in ps:
            if p.mat in soft: p.col=soft[p.mat]+(1-soft[p.mat])*p.col
    for k,t in at.items():
        for p in P[k]: p.pos=p.pos-np.array(t,np.float32)
    write_glb(path,P); d=open(path,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; j=json.loads(d[20:20+n])
    for nd in j['nodes']:
        if nd['name'] in at: nd['translation']=[float(x) for x in at[nd['name']]]
    js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); rest=d[20+n:]; open(path,'wb').write(struct.pack('<III',0x46546C67,2,20+len(js)+len(rest))+struct.pack('<II',len(js),0x4E4F534A)+js+rest)
    v=np.concatenate([p.pos+np.array(at.get(k,(0,0,0))) for k,ps in P.items() for p in ps]); print(os.path.basename(path),{k:sum(len(p.idx)//3 for p in ps) for k,ps in P.items()},'box',v.min(0).round(3).tolist(),v.max(0).round(3).tolist(),sorted({p.mat for ps in P.values() for p in ps}),os.path.getsize(path)//1024,'KB')
def QP(b,m,a,c,bev=0): a,c=np.array(a,float),np.array(c,float); plain(b,m,(a+c)/2,np.abs(c-a))
def between(a,c,up=(0,1,0)):
    """matrix that lays local y along a->c, origin in the middle"""
    a,c=np.array(a,float),np.array(c,float); y=(c-a)/np.linalg.norm(c-a); x=np.cross(y,up); x=np.cross(y,(1,0,0)) if np.linalg.norm(x)<1e-3 else x; x/=np.linalg.norm(x); M=np.eye(4); M[:3,0]=x;M[:3,1]=y;M[:3,2]=np.cross(x,y); M[:3,3]=(a+c)/2; return M,np.linalg.norm(c-a)
def bar(b,m,a,c,r,n=10): M,l=between(a,c); e=min(.05,l*.2); b.lathe(m,[(0,-l/2),(r*.9,-l/2),(r,-l/2+r*.1)]+([(r,-l/2+e),(r,l/2-e)] if l>.16 else [])+[(r,l/2-r*.1),(r*.9,l/2),(0,l/2)],(0,0,0),1,n,M)
def beam(b,m,a,c,w,h,bev=.004):
    M,l=between(a,c); k=max(1,int(l/.45))
    for j in range(k): b.box(m,(0,-l/2+l*(j+.5)/k,0),(w,l/k+.0005,h),bev,M=M)
def bolts(b,m,pts,r,h,ax=1,n=6):
    for p in pts: q=Q_.lo; Q_.lo=6; b.lathe(m,[(0,-h/2),(r,-h/2),(r,h/2),(0,h/2)],p,ax,n); Q_.lo=q

def rib(b,m,c,a,r,s):
    """one tooth of a knurled ring around z: top and two flanks only"""
    x=np.array([np.cos(a),np.sin(a),0]); y=np.array([-np.sin(a),np.cos(a),0]); z=np.array([0,0,1.]); w,h,l=np.array(s)/2; P=[];N=[]
    for p,q,n in((( -w,-h*.3),(-w*.55,h),-y),((-w*.55,h),(w*.55,h),x),((w*.55,h),(w,-h*.3),y)):
        for (u,v),e in((p,-l),(q,-l),(q,l),(p,l)): P.append(np.array(c)+x*(r+v)+y*u+z*e); N.append(n*.8+x*.2)
    I=[]; 
    for k in range(3): I+=[4*k,4*k+1,4*k+2,4*k,4*k+2,4*k+3]
    P=np.array(P); I=np.array(I).reshape(-1,3); f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); I=np.where(((f*np.array(N)[I[:,0]]).sum(1)>0)[:,None],I,I[:,::-1]); b.add(m,P,I.reshape(-1),np.array(N))
def designator():
    """two-handed laser target designator. Origin: middle of the housing; objectives to -Z, eyepieces to +Z"""
    Q_.chord=.0080; Q_.lo=8; Q_.hi=22; Q_.fine=False; b=Gun(); R=RB
    def Lathe(m,pr,M): pr_=Q_.hi; Q_.hi=26; b.lathe(m,pr,(0,0,0),1,26,M=M); Q_.hi=pr_
    def sd(m,poly,w,x=0,bev=.003): side(b,m,poly,w,x,bev)
    sd(O,[(-.070,-.034),(.062,-.034),(.074,-.024),(.074,.026),(.060,.036),(-.052,.036),(-.070,.022)],.112,0,.009) # housing (z forward, y)
    sd(O,[(-.040,.034),(.046,.034),(.040,.044),(-.032,.044)],.060,-.010,.004); sd(D,[(-.064,-.036),(.060,-.036),(.052,-.046),(-.052,-.046)],.074,0,.004)
    Q(b,K,(-.0575,-.006,-.062),(.0575,-.0035,.060),.0005) # seam of the two halves
    # objectives: receiver (big), laser exit (small), sight above
    for x,y,r,l in((-.029,-.001,.0265,.034),(.031,.004,.0200,.028)):
        b.lathe(D,[(0,0),(r+.002,0),(r+.003,.002),(r+.003,.010),(r+.001,.012),(r+.001,l-.006),(r+.003,l-.004),(r+.003,l-.001),(r+.002,l),(r-.002,l),(r-.0032,l-.012),(0,l-.012)],(x,y,-.071),1,24,M=None) if 0 else b.lathe(D,[(r+.002,0),(r+.003,.002),(r+.003,.010),(r+.001,.012),(r+.001,l-.006),(r+.003,l-.004),(r+.003,l-.001),(r+.002,l),(r-.0015,l),(r-.003,l-.013)],(0,0,0),1,24,M=T((x,y,-.071),(-90,0,0)))
        b.lathe('gun_glass',[(r-.003,l-.013),(r*.6,l-.0108),(r*.3,l-.0098),(0,l-.0095)],(0,0,0),1,24,M=T((x,y,-.071),(-90,0,0)))
        for k in range(16): a=2*np.pi*k/16; rib(b,K,(x,y,-.0775),a,r+.0030,(.0034,.0036,.0085))
    b.lathe(D,[(.0115,0),(.0115,.012),(.0095,.0125),(.0088,.006)],(0,0,0),1,20,M=T((-.010,.0395,-.039),(-90,0,0))); b.lathe('gun_red',[(.0088,.006),(.004,.0068),(0,.007)],(0,0,0),1,20,M=T((-.010,.0395,-.039),(-90,0,0)))
    # eyepieces: tubes, setting rings, rubber cups
    for x in(-.0315,.0315):
        M=T((x,.004,.066),(90,0,0)); b.lathe(D,[(.021,0),(.021,.012),(.0195,.014),(.0195,.018)],(0,0,0),1,20,M=M); b.lathe(M_,[(.0195,.0145),(.0212,.0155),(.0212,.0225),(.0195,.0235)],(0,0,0),1,20,M=M)
        for k in range(16): a=2*np.pi*k/16; rib(b,K,(x,.004,.085),a,.0210,(.0030,.0026,.0060))
        b.lathe(R,[(.0190,.0235),(.0195,.027),(.0180,.030),(.0192,.033),(.0182,.036),(.0205,.044),(.0212,.047),(.0200,.0485),(.0182,.047),(.0165,.036),(.0140,.034)],(0,0,0),1,20,M=M); b.lathe('gun_glass',[(.0142,.0335),(.008,.0352),(0,.0358)],(0,0,0),1,24,M=M)
    b.box(D,(0,.004,.073),(.030,.018,.012),.003); b.cyl(M_,(0,.0155,.071),.0085,.008,1,16); [b.box(K,(np.cos(a)*.0086,.0155,.071+np.sin(a)*.0086),(.0012,.007,.0012),.0003) for a in np.linspace(0,2*np.pi,9,endpoint=False)]
    # battery box on the left: lid, latch, contact cap
    side(b,O,[(-.056,-.029),(.050,-.029),(.056,-.023),(.056,.019),(.050,.025),(-.056,.025)],.022,-.0650,.004); Q(b,K,(-.0768,-.027,.0355),(-.0535,.023,.0370),.0004); Q(b,S,(-.0790,-.008,.030),(-.0755,.006,.044),.001); b.cyl(D,(-.065,-.002,-.0585),.0095,.006,2,14); Q(b,K,(-.0735,-.0032,-.0622),(-.0565,-.0008,-.0610),.0004)
    for y in(-.022,.018):
        for z in(-.048,.028): b.cyl(S,(-.0764,y,z),.0024,.0012,0,10,.0003)
    QP(b,'gas_can',(-.0764,-.012,-.030),(-.0762,.010,.012),.0001); [QP(b,K,(-.0766,.0055-.0042*k,-.026),(-.07625,.0066-.0042*k,.008-.006*(k%3)),.00005) for k in range(4)]
    # grips: ribbed rubber on both sides, hand straps
    for s,x0 in((1,.0565),(-1,-.0770)):
        if s>0: side(b,R,[(-.046,-.028),(.040,-.028),(.048,-.018),(.048,.012),(.040,.022),(-.046,.022)],.0045,x0+.0005,.0015)
        for k in range(9): QP(b,R,(x0+(.0018 if s>0 else -.0012),-.024,-.036+.0085*k),(x0+(.0045 if s>0 else .0006),.018,-.0325+.0085*k),.0006) if s>0 else QP(b,R,(-.0782,-.0265,-.040+.0085*k),(-.0758,-.0155,-.0365+.0085*k),.0005)
        xs=.0575*s if s>0 else -.0775
        P=np.array([(xs,0,-.050),(xs+.016*s,0,-.047),(xs+.027*s,0,-.030),(xs+.030*s,0,.0),(xs+.027*s,0,.030),(xs+.016*s,0,.046),(xs,0,.049)]); P=smooth_line(P,2); n=len(P); N=np.gradient(P,axis=0); N=np.stack([N[:,2],0*N[:,0],-N[:,0]],1); N*=-np.sign((N*[s,0,0]).sum(1).mean()+1e-9)*-1; N/=np.linalg.norm(N,axis=1,keepdims=True); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        rows=[(-.014,.0),(-.014,.0016),(-.0125,.0022),(.0125,.0022),(.014,.0016),(.014,0),(.0125,-.0004),(-.0125,-.0004),(-.014,0)]; V=np.concatenate([P+N*h+[0,y,0] for y,h in rows]); I=[]
        for r in range(len(rows)-1):
            for k in range(n-1): a=r*n+k; I+=[a,a+1,a+n+1,a,a+n+1,a+n]
        I=np.array(I).reshape(-1,3); fn=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); c=V[I].mean(1); mid=np.tile(P,(len(rows),1))[I[:,0]]+N[I[:,0]%n]*.0009; I=I if ((c-mid)*fn).sum()>0 else I[:,::-1]; b.add(TP,V,I.reshape(-1))
        for z in(-.050,.049): b.box(S,(xs+.003*s,0,z),(.006,.034,.006),.0012)
    # top right: fire button under a guard, mode wheel, two range buttons
    b.cyl(K,(.034,.0375,-.020),.0115,.004,1,24); b.cyl('gun_red',(.034,.0405,-.020),.0080,.005,1,24,.0015)
    for s in(-1,1): side(b,M_,[(.006,.034),(.034,.034),(.031,.0465),(.009,.0465)],.0026,.034+s*.0130,.001)
    b.cyl(D,(.037,.0395,.018),.0110,.008,1,24); [b.box(K,(.037+np.cos(a)*.0112,.0395,.018+np.sin(a)*.0112),(.0016,.007,.0016),.0003) for a in np.linspace(0,2*np.pi,9,endpoint=False)]; Q(b,'paper',(.0364,.0434,.0085),(.0376,.0438,.0150),.0001)
    for k,m in((0,'gun_yellow'),(1,D),(2,D)): b.cyl(K,(-.044,.0366,-.022+.017*k),.0062,.0022,1,12); b.cyl(m,(-.044,.0382,-.022+.017*k),.0046,.003,1,12,.001)
    Q(b,K,(.0145,.0435,-.030),(.0155,.0442,.030),.0001) if 0 else None
    # sight rail, lanyard eyes, screws, plug below
    Q(b,M_,(-.022,.0435,-.026),(.002,.0465,.036),.0008); [Q(b,M_,(-.0235,.0462,-.024+.0098*k),(.0035,.0492,-.0188+.0098*k),.0008) for k in range(6)]
    for s in(-1,1): b.tube(S,[(s*.050+.0*s,.036,.058),(s*.050,.044,.056),(s*.050,.044,.048),(s*.050,.036,.046)],.0016,5)
    for x in(-.050,.050):
        for z in(-.046,.036): b.cyl(S,(x if x>0 else -.052,.0362,z),.0027,.0014,1,12,.0004); QP(b,K,((x if x>0 else -.052)-.0021,.0367,z-.0004),((x if x>0 else -.052)+.0021,.0371,z+.0004),.0001)
    b.cyl(S,(0,-.0475,.005),.0085,.004,1,16); b.cyl(K,(0,-.0497,.005),.0042,.001,1,14); b.cyl(D,(.0605,-.022,-.048),.0070,.010,0,18) if 0 else None
    b.cyl(M_,(.030,-.022,.0765),.0078,.008,2,14); b.cyl(K,(.030,-.022,.0815),.0066,.003,2,14); b.tube(RB,[(.036,-.028,.079),(.045,-.034,.082),(.050,-.030,.078),(.048,-.022,.073)],.0011,6)
    l=Gun(); b.box(K,(0,.0385,.0605),(.020,.008,.010),.002); l.cyl('gun_dot',(0,.0388,.0657),.0024,.0016,2,12,.0005); l.cyl('gun_dot',(0,.0427,.0605),.0024,.0014,1,12,.0005)
    put(f'{OUT}/models/designator.glb',dict(designator=b,led=l),.012,ns=72)

def simplify(pos,idx,cell):
    """corner clustering: everything within a cell becomes one point"""
    k=np.round(pos/cell).astype(int); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.reshape(-1); t=inv[idx.reshape(-1,3)]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); return ok
def mg_nest():
    """belt-fed machine gun on a low tripod. Gun turns in the node `gun` (its origin is the pivot); ground is y=0"""
    tmp=tempfile.mkdtemp(); s=open(f'{HERE}/arms.py').read().replace('Q_.chord=.0017; Q_.fine=False','Q_.chord=.011; Q_.lo=6; Q_.fine=False'); s=s.replace("fine()\n","fine(); Q_.fine=False\n",1).replace('k=lambda v:4 if v>=.0025 else 3 if v>=.0012 else 2 if v>=.0006 else 1','k=lambda v:1')
    for f in('glb.py','models.py'): open(f'{tmp}/{f}','w').write(open(f'{HERE}/{f}').read().replace('k=(4 if bev>=.0025 else 3 if bev>=.0012 else 2 if bev>=.0008 else 1) if Q_.fine else 2','k=1').replace("(20 if Q_.fine else 34)","48"))
    open(f'{tmp}/arms.py','w').write(s); subprocess.run([sys.executable,'arms.py','.','mg'],cwd=tmp,check=True,capture_output=True); G=read(f'{tmp}/mg.glb'); piv=np.array([0,.44,0]); off=piv-np.array([0,-.045,-.16]); g=Gun(); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for name,ps in G.items():
        if name in('magbig','mag'): continue
        for m,a,i in ps:
            p=a['POSITION'].astype(float); t=i.reshape(-1,3); _,q=np.unique(np.round(p/3e-5).astype(int),axis=0,return_inverse=True); q=q.reshape(-1); e=q[t]; n=q.max()+1; _,lab=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(n,n)),directed=False); l=lab[e[:,0]]; keep=np.zeros(len(t),bool)
            for c in np.unique(l):
                r=l==c; x=p[t[r]].reshape(-1,3); sz=np.sort(np.ptp(x,axis=0))
                if sz[2]>.026 and sz[1]>.010: keep|=r
            t=t[keep]; kk=np.round(p/.0040).astype(int); _,c_=np.unique(kk,axis=0,return_inverse=True); c_=c_.reshape(-1); cen=np.zeros((c_.max()+1,3)); np.add.at(cen,c_,p); cen/=np.bincount(c_)[:,None]; e=c_[t]; t=t[(e[:,0]!=e[:,1])&(e[:,1]!=e[:,2])&(e[:,0]!=e[:,2])]; p=cen[c_]
            # nobody sees the legs of the folded bipod under the tripod head
            if len(t): u,ix=np.unique(t,return_inverse=True); g.add(m,p[u]+off,ix.reshape(-1),a['NORMAL'][u],a['TEXCOORD_0'][u])
    big(.012,8,20)
    # belt box hung on the left, cartridges up to the feed
    x0=-.105; c=off+np.array([0,0,-.128]); Q(g,O,(x0-.055,c[1]-.155,c[2]-.095),(x0+.045,c[1]+.005,c[2]+.095),.005); Q(g,O,(x0-.058,c[1]+.002,c[2]-.098),(x0+.048,c[1]+.012,c[2]+.098),.004); Q(g,S,(x0-.012,c[1]-.03,c[2]+.094),(x0+.012,c[1]+.008,c[2]+.101),.002); beam(g,M_,(x0+.045,c[1]-.02,c[2]),(off[0]-.015,c[1]-.02,c[2]),.05,.008)
    pts=smooth_line(np.array([(x0,c[1]+.012,c[2]),(x0+.004,c[1]+.045,c[2]),(x0+.03,c[1]+.062,c[2]),(x0+.065,c[1]+.045,c[2]),(-.022,c[1]+.033,c[2])]),4); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for d in np.arange(0,L[-1],.0140): p=[np.interp(d,L,pts[:,k]) for k in range(3)]; g.lathe(BR,[(0,0),(.0048,0),(.0048,.036),(.0032,.041),(0,.060)],(0,0,0),1,6,M=T((p[0],p[1],p[2]+.026),(-90,0,0))); g.box(K,(p[0],p[1]-.001,p[2]+.004),(.0135,.0105,.010),.001)
    # spade handles behind the receiver, cradle below it
    zr=off[2]+.085; 
    Q(g,M_,(-.019,.395,-.235),(.019,.413,.13),.004); bar(g,M_,(0,.395,0),(0,.455,0),.030,16); 
    for z in(-.20,.095): Q(g,M_,(-.027,.40,z-.018),(-.019,.475,z+.018),.002); Q(g,M_,(.019,.40,z-.018),(.027,.475,z+.018),.002); g.cyl(S,(0,.452,z),.006,.066,0,10)
    b=Gun(); Q(b,M_,(-.030,.345,-.030),(.030,.392,.030),.006); b.cyl(M_,(0,.37,0),.036,.030,1,18); b.cyl(S,(0,.392,0),.032,.008,1,18); bolts(b,S,[(np.cos(a)*.026,.397,np.sin(a)*.026) for a in np.arange(6)*np.pi/3+.3],.0045,.005)
    feet=[(0,0,-.62),(-.44,0,.50),(.44,0,.50)]
    for f in feet:
        f=np.array(f); d=f/np.linalg.norm(f); a=np.array([0,.365,0])+d*.035; m=a+(f+[0,.03,0]-a)*.52; bar(b,O,a,m+(f-a)*.03,.0175,12); bar(b,O,m,f+[0,.030,0],.0135,10); bar(b,M_,m-(f-a)*.03,m+(f-a)*.03,.0215,12); bar(b,S,m+np.array([d[2],0,-d[0]])*.018,m+np.array([d[2],0,-d[0]])*.045,.006,8); b.box(M_,tuple(f+[0,.010,0]),(.085,.014,.085),.004); beam(b,M_,f+[0,.01,0],f+d*.02-[0,.09,0],.03,.012,.002); b.cyl(M_,tuple(f+[0,.030,0]),.016,.03,1,10)
        b.cyl(S,tuple(a-[0,0,0]),.010,.060,0 if abs(d[2])>.9 else 2,10)
    bar(b,S,(-.255,.165,.290),(.255,.165,.290),.010,10) # cross bar with the elevation screw
    bar(b,S,(0,.165,.290),(0,.33,.150),.007,8); b.cyl(M_,(0,.235,.235),.030,.014,1,16); bar(b,M_,(0,.28,.195),(0,.395,.105),.011,10); b.box(M_,(0,.168,.290),(.045,.035,.045),.005)
    # spare boxes beside it
    for x,z,r in((-.62,.10,12),(-.60,.32,-8)):
        M=T((x,0,z),(0,r,0)); b.box(O,(0,.095,0),(.14,.19,.28),.006,M=M); b.box(O,(0,.190,0),(.148,.016,.288),.004,M=M); b.box(K,(0,.100,.1415),(.05,.10,.004),.001,M=M); b.box(S,(0,.17,.146),(.04,.045,.010),.002,M=M); b.cyl(S,(0,.212,0),.005,.11,2,8,M=M); [b.box(S,(0,.204,z_),(.012,.020,.008),.001,M=M) for z_ in(-.055,.055)]; b.box('gun_yellow',(.0705,.10,0),(.0012,.022,.12),.0002,M=M)
    put(f'{OUT}/models/prop_mg_nest.glb',dict(tripod=b,gun=g),.05,inset=.004,at=dict(gun=piv)); mz=off+np.array([0,.006,-.66]); print('  gun pivot',piv,'muzzle in gun node',(mz-piv).round(3),'grip in gun node',(off-piv).round(3))

def field_gun():
    """towed gun, trails spread, ready to fire to -Z. Origin: ground below the axle"""
    big(.036,8,20); b=Gun(); H=.98
    for s in(-1,1): # wheels
        M=T((s*.78,.44,0),(0,0,-90*s)); b.lathe(RB,[(.27,-.085),(.33,-.098),(.39,-.095),(.425,-.080),(.437,-.060),(.437,.060),(.425,.080),(.39,.095),(.33,.098),(.27,.085)],(0,0,0),1,22,M=M); b.lathe(O,[(.0,-.06),(.235,-.062),(.262,-.088),(.278,-.086),(.278,.086),(.262,.088),(.235,.052),(.15,.030),(.11,.052),(.0,.055)],(0,0,0),1,22,M=M)
        b.lathe(O,[(0,.05),(.085,.05),(.082,.085),(.06,.105),(0,.108)],(0,0,0),1,18,M=M)
        for k in range(8): a=k*np.pi/4; plain(b,S,(np.cos(a)*.105,.055,np.sin(a)*.105),(.020,.022,.020),M=M)
        for k in range(28):
            a=2*np.pi*k/28
            for q in((-1,1)[k%2],): N=M@T((np.cos(a+q*.055)*.440,q*.045,np.sin(a+q*.055)*.440),(0,-np.degrees(a+q*.055),0))@T((0,0,0),(q*24,0,0)); plain(b,RB,(0,0,0),(.022,.105,.050),M=N)
    b.cyl(O,(0,.44,0),.048,1.42,0,16); Q(b,O,(-.34,.36,-.14),(.34,.52,.16),.015); Q(b,O,(-.24,.50,-.13),(.24,.62,.15),.012) # axle, lower carriage
    for s in(-1,1): side(b,O,[(-.22,.60),(.20,.60),(.16,.78),(.08,1.02),(-.06,1.02),(-.18,.80)],.028,s*.165,.004); b.cyl(S,(s*.187,.965,-.005),.045,.022,0,16); bolts(b,S,[(s*.186,.64,z) for z in(-.14,-.05,.04,.13)],.011,.012,0)
    # cradle, recoil cylinders, tube, muzzle brake, breech
    Q(b,O,(-.115,.855,-1.02),(.115,.905,.42),.010); [b.box(O,(0,.88,z),(.262,.085,.045),.006) for z in(-.95,-.55,-.15,.33)]
    b.cyl(O,(0,1.115,-.33),.048,1.18,2,16); b.cyl(S,(0,1.115,-.945),.030,.06,2,14); b.cyl(O,(0,.830,-.38),.042,1.05,2,14); [b.box(O,(0,1.045,z),(.13,.19,.045),.006) for z in(-.86,-.30,.20)]
    b.lathe(O,[(.0,-.40),(.100,-.40),(.100,.10),(.086,.14),(.078,.75),(.070,.80),(.055,1.78),(.064,1.80),(.064,1.84),(.052,1.85)],(0,0,0),1,24,M=T((0,H,0),(-90,0,0)))
    b.lathe(M_,[(.052,1.85),(.082,1.87),(.082,1.93),(.058,1.95),(.058,1.985),(.082,2.00),(.082,2.07),(.072,2.085),(.046,2.085),(.040,2.02),(0,2.015)],(0,0,0),1,24,M=T((0,H,0),(-90,0,0)))
    for s in(-1,1): [b.box(K,(s*.0775,H,z),(.012,.075,.040),.003) for z in(-1.90,-2.035)]
    Q(b,O,(-.118,.865,.32),(.118,1.105,.60),.014); Q(b,S,(-.060,.90,.585),(.060,1.09,.615),.006); b.cyl(K,(0,H,.612),.042,.012,2,20); bar(b,S,(.118,1.07,.52),(.20,1.07,.52),.012); bar(b,S,(.20,1.07,.52),(.235,1.20,.56),.011); b.cyl(K,(.238,1.215,.565),.020,.045,1,12)
    for s in(-1,1): bar(b,M_,(s*.135,.90,.42),(s*.135,.90,.98),.011); 
    bar(b,M_,(-.135,.90,.98),(.135,.90,.98),.011) # recoil guard
    # elevating arc, hand wheels, sight on the left
    side(b,M_,[(.05,.64),(.0,.62),(-.14,.74),(-.20,.90),(-.12,.90),(-.07,.78)],.024,-.09,.003)
    for x,y,z,r in((-.36,.80,.18,.095),(-.34,.985,.28,.080)):
        b.lathe(M_,[(r-.010,0),(r-.003,-.008),(r+.006,0),(r-.003,.008),(r-.010,0)],(x,y,z),0,14); [beam(b,M_,(x,y,z),(x,y+np.cos(a)*r,z+np.sin(a)*r),.010,.016,.002) for a in(0,2.09,4.19)]; bar(b,S,(x+.20,y,z),(x-.02,y,z),.012); bar(b,K,(x,y+r,z),(x-.07,y+r,z),.012)
    Q(b,M_,(-.27,1.10,.10),(-.19,1.20,.18),.006); b.cyl(K,(-.23,1.30,.14),.026,.20,1,14); b.cyl(K,(-.23,1.385,.155),.024,.10,2,14); b.cyl(RB,(-.23,1.385,.215),.021,.035,2,14); bar(b,M_,(-.23,1.12,.14),(-.10,1.05,.14),.016)
    # shield: middle with the slot for the tube, wings bent back, flap below, sight hole
    def plate(pts,M,t=.007,m=O): b.prism(m,pts,-t/2,t/2,.002,M)
    up=T((0,0,-.25),(-14,0,0))
    for s in(-1,1):
        p=[(.135,.60),(.50,.60),(.50,1.42),(.46,1.50),(.06,1.50),(.06,1.28),(.135,1.24)]; p=[(s*x,y-.60) for x,y in p]; p=p if s>0 else p[::-1]; plate(p,T((0,.60,-.27),(10,0,0)))
        w=[(0,0),(.40,.05),(.40,.68),(.30,.80),(0,.82)]; w=[(s*x,y) for x,y in w]; w=w if s>0 else w[::-1]; plate(w,T((s*.50,.60,-.27),(10,s*-24,0)))
        for y in(.08,.45,.74): b.cyl(S,(s*.50,.60+y*.985,-.27+y*.174+.004),.012,.07,1,8)
        bolts(b,S,[(s*x,.60+y*.985,-.277+y*.174) for x,y in((.17,.05),(.45,.05),(.17,.40),(.47,.40),(.10,.84),(.43,.84))],.010,.012,2)
        bar(b,O,(s*.30,1.25,-.14),(s*.22,.66,.12),.014); f=[(.12,0),(.60,0),(.56,-.24),(.16,-.24)]; f=[(s*x,y) for x,y in f]; f=f[::-1] if s>0 else f; plate(f,T((0,.585,-.262),(-6,0,0)))
    Q(b,K,(-.285,1.335,-.158),(-.175,1.425,-.136),.003,M=None); Q(b,O,(-.06,1.455,-.135),(.06,1.48,-.100),.003)
    # trails
    for s in(-1,1):
        a=np.array([s*.27,.44,.12]); c=np.array([s*1.08,.14,2.05]); d=(c-a)/np.linalg.norm(c-a); beam(b,O,a,c,.13,.10,.008); b.cyl(O,tuple(a),.070,.24,1,16); b.cyl(S,tuple(a+[0,.125,0]),.030,.02,1,6)
        for t in(.2,.45,.7,.93): p=a+(c-a)*t; M,_=between(p-d*.02,p+d*.02); plain(b,M_,(0,0,0),(.142,.04,.112),M=M)
        M,_=between(c-d*.01,c+d*.01); b.box(O,(0,-.03,.02),(.34,.014,.36),.004,M=M); b.box(M_,(0,.00,.10),(.30,.10,.016),.003,M=M) # spade in the ground
        p=a+(c-a)*.62; q=np.array([0,.075,0]); bar(b,S,p+q-d*.16,p+q+d*.16,.013); [bar(b,S,p+q*.4+d*k,p+q+d*k,.010,8) for k in(-.16,.16)]
        bar(b,M_,c+d*.02,c+d*.16,.030,12) if s>0 else None
        if s>0: b.lathe(M_,[(.030,0),(.048,-.018),(.066,0),(.048,.018),(.030,0)],tuple(c+d*.20),1,18)
        else: p=a+(c-a)*.40+np.array([0,.085,0]); beam(b,CR,p-d*.55,p+d*.55,.035,.035); b.cyl(K,tuple(p+d*.60),.055,.16,0,14,M=None)
    put(f'{OUT}/models/prop_gun.glb',dict(prop_gun=b),.18,inset=.01); print('  muzzle (0,.98,-2.085), breech (0,.98,.60)')

def plain(b,mat,c,size,bev=0,M=None):
    v=B(); Gun.box(v,mat,c,size,.002,M=M) if 0 else None; c=np.array(c,float); h=np.array(size,float)/2; P=[];N=[];I=[]
    for ax in range(3):
        for sg in(-1,1):
            u,w=np.eye(3)[(ax+1)%3],np.eye(3)[(ax+2)%3]; n=np.eye(3)[ax]*sg; k=len(P); P+=[c+h*(n+u*a+w*e) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))]; N+=[n]*4; I+=[k,k+1,k+2,k,k+2,k+3] if sg>0 else [k,k+2,k+1,k,k+3,k+2]
    P=np.array(P);N=np.array(N); uv=boxuv(P,N); uv=uv+[c[0]*3.1,c[1]*2.3]
    if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
    b.add(mat,P,I,N,uv)
def crate(b,c,s,rot=0,open_=False,rope=True,m=CR,fine_=False):
    """ammunition box: boards, battens, rope handles; c = middle of the bottom"""
    bx=b.box if fine_ else lambda *a,**k:plain(b,*a,**k)
    M=T(c,(0,rot,0)); w,h,d=s; t=.016; pl=3
    for k in range(pl):
        y=h*(k+.5)/pl; hh=h/pl-.003
        for z in(-1,1): bx(m,(0,y,z*(d/2-t/2)),(w-.004*(k%2),hh,t),.002,M=M)
        for x in(-1,1): bx(m,(x*(w/2-t/2),y,0),(t,hh,d-2*t),.002,M=M)
    bx(m,(0,.010,0),(w-2*t,.016,d-2*t),.001,M=M)
    if not open_: n=max(2,int(d/.11)); [bx(m,(0,h+t/2,-d/2+d*(k+.5)/n),(w+.006,t,d/n-.003),.002,M=M) for k in range(n)]; [bx(m,(x*(w/2-.10),h+t+.008,0),(.055,.016,d),.002,M=M) for x in(-1,1)]
    for x in(-1,1):
        bx(m,(x*(w/2-.10),h/2,d/2+.008),(.055,h,.016),.002,M=M); fine_ and bx(m,(x*(w/2-.10),h/2,-d/2-.008),(.055,h,.016),.002,M=M); bx(m,(x*(w/2+.010),h*.62,0),(.020,.050,d*.8),.002,M=M)
        if rope: R=M[:3,:3]; b.tube(TP,[R@np.array([x*(w/2+.018),h*.62,z*d*.24])*1+M[:3,3]-[0,dy,0] for z,dy in((-1,0),(-.8,.05),(0,.075),(.8,.05),(1,0))],.008,6)
    for x in(-.22,.22): b.box(M_,(x*w,h*.93,d/2+.006),(.030,.060,.010),.001,M=M)
    b.box('gun_yellow',(0,h*.55,d/2+.0006),(w*.30,.030,.0012),.0002,M=M); b.box(K,(0,h*.34,d/2+.0006),(w*.36,.018,.0012),.0002,M=M)
def shell(b,M,l=.62,r=.050,buried=False):
    """case with a shell in it, standing along y"""
    b.lathe('gun_case',([(r,l*.34)] if buried else [(0,0),(r+.006,0),(r+.006,.010),(r,.013)])+[(r,l*.52),(r*.92,l*.56),(r*.92,l*.60)],(0,0,0),1,9,M=M)
    b.lathe(O,[(r*.90,l*.60),(r*.90,l*.72),(r*.78,l*.83),(r*.42,l*.945)],(0,0,0),1,9,M=M); b.lathe('gun_yellow',[(r*.905,l*.655),(r*.915,l*.655),(r*.915,l*.675),(r*.905,l*.675)],(0,0,0),1,9,M=M); b.lathe(S,[(r*.42,l*.945),(r*.34,l*.975),(r*.16,l),(0,l)],(0,0,0),1,10,M=M)
def rayset(P,I):
    from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
    s=rtcore_scene.EmbreeScene(); k=TriangleMesh(s,P[np.asarray(I).reshape(-1,3)].astype(np.float32)); rayset.keep=(s,k)
    def f(o,d): r=s.run(o[None].astype(np.float32),d[None].astype(np.float32),output=True); return float(r['tfar'][0]) if r['primID'][0]>=0 else np.inf
    return f
def depot():
    """ammunition under a half drawn back tarpaulin, origin bottom centre, front +Z"""
    big(.045,7,12); b=Gun(); r=np.random.RandomState(2)
    for z in(-.50,0,.50): QP(b,CR,(-1.08,0,z-.05),(1.08,.075,z+.05),.005)
    for k in range(9): x=-.98+.245*k; QP(b,CR,(x-.055,.075,-.64),(x+.055,.097,.64),.004)
    y0=.098; s=(.66,.30,.36)
    for j in range(3): # covered stack; only the front rows are seen
        for k in range(2): crate(b,(-.66+r.uniform(-.015,.015),y0+.347*j,.34-.52*k+r.uniform(-.02,.02)),s,r.uniform(-3,3),rope=j==2) if k==0 else Q(b,CR,(-.99,y0+.347*j,-.36),(-.33,y0+.347*j+.32,.0),.01)
    for j in range(2): crate(b,(.04,y0+.347*j,.33),s,r.uniform(-3,4),rope=j==1); Q(b,CR,(-.29,y0+.347*j,-.36),(.37,y0+.347*j+.32,.02),.01)
    crate(b,(.05,y0+.694,.30),s,-9)
    # open box with standing shells, a row lying in front
    crate(b,(.74,y0,-.26),(.58,.30,.42),4,open_=True); 
    for i in range(4):
        for k in range(3): shell(b,T((.555+.123*i,y0+.03,-.385+.125*k),(r.uniform(-3,3),r.uniform(0,90),r.uniform(-3,3))),buried=True)
    M=T((.99,.02,.02),(0,8,0)); b.box(CR,(.01,.22,-.17),(.022,.44,.60),.003,M=M@T((.05,0,0),(0,0,-16))) # its lid leans on the side
    for i in range(4): shell(b,T((.46,.155+.0,.16+.115*i),(0,0,-90))@T((0,0,0),(0,r.uniform(0,360),0)),.60)
    for i in range(3): shell(b,T((.47,.256,.218+.115*i),(0,0,-90))@T((0,0,0),(0,r.uniform(0,360),0)),.60)
    Q(b,CR,(.52,.098,.085),(.56,.125,.62),.003); Q(b,CR,(.92,.098,.085),(.96,.125,.62),.003)
    # tarpaulin: a rounded box of cloth; its rim is lifted towards the front right
    nt,nq=56,16; th=np.linspace(0,2*np.pi,nt,endpoint=False); c0=np.array([-.36,0,-.02]); a,d,h=.70,.66,1.225; f=lambda w,sd:gaussian_filter1d(np.random.RandomState(sd).randn(nt),w,mode='wrap')*np.sqrt(w)*1.9
    ce=(np.abs(np.cos(th)/a)**5+np.abs(np.sin(th)/d)**5)**(-1/5)*1.045; fold=np.sin(th*11+2*f(3,1))*.6+np.sin(th*17+1.5*f(3,2))*.4; lift=np.clip((np.cos(th+.62)-.28)/.45,0,1); lift=lift*lift*(3-2*lift) # th: 0=+x, 90=+z
    rim=.03+.02*f(2,3)+lift*(.99+.05*np.sin(th*6)+.0*th); V=[]
    for q in np.linspace(0,1,nq):
        t=min(q/.62,1); y=rim+(h-.05-rim)*t; down=np.clip((h-y)/h,0,1); R=ce+(.010+.110*down**1.1)+(fold*(.55+.45*np.sin(th*2+down*5))+.5*np.sin(th*6+down*7+f(4,7)))*(.008+.046*down)-.035*np.sin(down*np.pi)*(1+.6*np.sin(th*3+2))
        if q>.62: u=(q-.62)/.38; e=np.minimum(u*3.5,1); y=h-.05+.05*np.sin(e*np.pi/2)+0*th-.030*np.sin(u*np.pi)*(1+.8*np.sin(th*2+1))*(u>.28)+.010*np.sin(th*5+u*6)*(u>.28)*(u<1); R=(ce+.010+fold*.006)*(1-.10*(1-np.cos(e*np.pi/2)))*(1-np.clip((u-.28)/.72,0,1)) if u>.28 else (ce+.010+fold*.006)*(1-.10*(1-np.cos(e*np.pi/2)))
        V.append(np.stack([c0[0]+np.cos(th)*R,y+0*th,c0[2]+np.sin(th)*R],1))
    V=np.array(V); I=[]
    for q in range(nq-1):
        for k in range(nt): a0=q*nt+k; a1=q*nt+(k+1)%nt; I+=[a0,a1+nt,a1,a0,a0+nt,a1+nt]
    P=V.reshape(-1,3); I=np.array(I); n=smooth_normals(P.astype(np.float32),I); uv=np.stack([np.tile(np.r_[th]*.75,nq),np.repeat(np.linspace(0,1.9,nq),nt)],1); b.add(TP,P,I,n,uv); i2=I.reshape(-1,3); i2=i2[(lift[i2%nt]>.01).any(1)]; b.add(TP,P-n*.006,i2[:,::-1].reshape(-1),-n,uv)
    k=np.r_[np.arange(nt-12,nt),np.arange(0,34)]; on=lift[k]>.02; e=V[0][k][on]; c=np.r_[e]; o=c-c0; o[:,1]=0; o/=np.linalg.norm(o,axis=1,keepdims=True); w=gaussian_filter1d(np.random.RandomState(5).randn(len(c)),1.0)*.02 # the gathered edge
    for dr,dy,rr_ in((.022,.0,.036),(.050,-.035,.026)): p=c+o*(dr+w[:,None])+np.stack([0*w,dy+w[::-1]*1.2,0*w],1); tubev(b,TP,p,rr_*(1+.35*np.sin(np.arange(len(p))*1.9)),9)
    rp=[(-1.10,.97,.30),(-1.12,.5,.62),(-1.16,.02,.78)]
    tr=rayset(P,I)
    for x in(-.92,-.42): # ropes lie on the cloth
        q=[]
        for a in np.linspace(-12,192,24): dr=np.array([0,np.sin(np.radians(a)),np.cos(np.radians(a))]); o=np.array([x+.02*np.sin(a*.03),.55,-.02]); t_=tr(o+dr*2.2,-dr); q+= [o+dr*(2.2-t_+.005)] if np.isfinite(t_) else []
        tubev(b,TP,np.array(q),.008,4)
    put(f'{OUT}/models/prop_depot.glb',dict(prop_depot=b),.16,inset=.01,soft={TP:.5})
def tubev(b,m,pts,r,n=8):
    """tube with changing thickness, closed ends"""
    pts=np.asarray(pts,float); T_=np.gradient(pts,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); up=np.eye(3)[np.argmin(np.abs(T_).max(0))]; r=np.broadcast_to(r,len(pts)).copy(); pts=np.r_[pts[:1],pts,pts[-1:]]; T_=np.r_[T_[:1],T_,T_[-1:]]; r=np.r_[0.0005,r,.0005]; th=np.linspace(0,2*np.pi,n+1); P=[]
    for p,t,q in zip(pts,T_,r): a=np.cross(t,up); a/=np.linalg.norm(a); c=np.cross(a,t); P.append(p+(np.outer(np.cos(th),a)+np.outer(np.sin(th),c))*q)
    I=[]; 
    for j in range(len(pts)-1): a=np.arange(n)+j*(n+1); c=a+n+1; I.append(np.stack([a,c,c+1,a,c+1,a+1],1).reshape(-1))
    b.add(m,np.concatenate(P),np.concatenate(I))

def radio():
    """field radio on a box, whip antenna; origin bottom centre, front +Z"""
    big(.010,6,18); b=Gun(); crate(b,(0,0,0),(.72,.36,.42),0,fine_=True); y=.384; Q(b,TP,(-.27,y,-.17),(.20,y+.008,.18),.003)
    y+=.008; M=T((-.06,y,-.02),(0,-7,0)); q=lambda m,a,c,bev=.003:b.box(m,(np.array(a,float)+c)/2,np.abs(np.array(c,float)-a),bev,M=M)
    q(O,(-.19,.008,-.14),(.19,.245,.12),.010); q(O,(-.195,.10,-.145),(.195,.108,.125),.002); q(M_,(-.178,.022,.118),(.178,.232,.128),.003); [q(RB,(x-.03,0,z-.02),(x+.03,.012,z+.02),.003) for x in(-.14,.14) for z in(-.10,.09)]
    for x in(-.182,.182): q(M_,(x-.008,.03,.125),(x+.008,.225,.150),.003) # guard bars
    q(K,(-.16,.165,.126),(-.045,.215,.131),.002); q('screen',(-.155,.170,.130),(-.050,.210,.1322),.0005); [q(K,(-.150+.0165*k,.174,.1315),(-.143+.0165*k,.206,.1326),.0002) for k in range(6)]
    for x,yy,r in((.0,.188,.021),(.065,.188,.021),(.130,.188,.024),(-.13,.060,.020),(.130,.110,.018)):
        b.cyl(K,(x,yy,.136),r+.004,.006,2,20,M=M); b.cyl(D,(x,yy,.147),r,.022,2,20,.002,M=M); [b.box(D,(x+np.cos(a)*r,yy+np.sin(a)*r,.147),(.003,.003,.018),.0008,M=M) for a in np.arange(8)*np.pi/4]; q('paper',(x-.0012,yy+r*.3,.1578),(x+.0012,yy+r*.9,.1584),.0001)
    for j in range(4):
        for i in range(3): q(D,(-.085+.026*i,.040+.026*j,.127),(-.065+.026*i,.058+.026*j,.136),.002) # keys
    b.cyl(K,(.050,.085,.1285),.046,.004,2,24,M=M)
    for i in range(-3,4):
        for j in range(-3,4):
            if i*i+j*j<10: b.cyl(S,(.050+.0115*i,.085+.0115*j,.1308),.0034,.0012,2,6,.0002,M=M)
    for k,m in enumerate(('gun_dot','gun_red','gun_yellow')): b.cyl(m,(.108+.022*k,.065,.131),.005,.008,2,10,M=M)
    for x in(.125,.160): b.cyl(S,(x,.038,.134),.010,.016,2,14,M=M); b.cyl(K,(x,.038,.144),.007,.004,2,12,M=M)
    b.tube(TP,[(-.20,y+.24,.0),(-.18,y+.285,.005),(.06,y+.290,-.02),(.10,y+.24,-.03)],.010,8) # carrying strap
    a=(M@np.array([-.15,.245,-.10,1]))[:3]; b.cyl(K,tuple(a+[0,.02,0]),.018,.04,1,14); b.lathe(RB,[(.0,0),(.014,0),(.016,.02),(.010,.06),(.009,.085),(0,.09)],tuple(a+[0,.04,0]),1,12); p=np.array([a+[0,.12,0],a+[.0,.7,-.01],a+[.02,1.3,-.03],a+[.07,1.95,-.08]]); tubev(b,S,smooth_line(p,5),np.linspace(.0045,.0018,16),6); [b.cyl(K,tuple(np.array([np.interp(h_,[.12,.7,1.3,1.95],[0,0,.02,.07]),h_,np.interp(h_,[.12,.7,1.3,1.95],[0,-.01,-.03,-.08])])+a),.0068,.03,1,8) for h_ in(.42,.80,1.22)]
    # handset on the box, spiral cord
    N=T((.245,y+.012,.06),(0,28,0)); b.box(D,(0,.030,0),(.034,.022,.15),.006,M=N)
    for z in(-.085,.085): b.cyl(D,(0,.018,z),.029,.032,1,18,.006,M=N); b.cyl(K,(0,.001,z),.022,.003,1,16,M=N)
    c=smooth_line(np.array([(.245+.045,y+.03,.14),(.30,y+.012,.185),(.20,y+.012,.20),(.12,y+.02,.19),(.115,y+.04,.13)]),14); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; t=np.linspace(0,L[-1],130); c=np.stack([np.interp(t,L,c[:,k]) for k in range(3)],1); tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); s_=np.cross(tg,(0,1.,0)); s_/=np.linalg.norm(s_,axis=1,keepdims=True); w=t*2*np.pi/.0095; c=c+(s_*np.cos(w)[:,None]+np.cross(s_,tg)*np.sin(w)[:,None])*.006; tubev(b,RB,c,.0021,4)
    # battery box on the ground with a cable, map sheet under the handset
    Q(b,O,(.42,0,-.14),(.60,.20,.13),.008); Q(b,O,(.415,.195,-.145),(.605,.215,.135),.005); Q(b,S,(.49,.10,.128),(.53,.205,.140),.003); bar(b,RB,(.45,.228,0),(.57,.228,0),.010,10); [bar(b,S,(x,.21,0),(x,.232,0),.006,8) for x in(.45,.57)]; b.tube(RB,[(.47,.215,-.10),(.44,.30,-.10),(.36,.46,-.11),(.24,.50,-.10),(.13,.48,-.08)],.007,8); Q(b,'paper',(.12,y-.001,-.19),(.345,y+.0015,-.03),.0005)
    put(f'{OUT}/models/prop_radio_mil.glb',dict(prop_radio_mil=b),.07,inset=.004)

def granate():
    """egg hand grenade, grooved steel body; origin middle of the body, upright"""
    Q_.chord=.0016; Q_.lo=12; Q_.hi=44; Q_.fine=True; b=Gun(); R,H=.0290,.0360; nv=44; rows=np.linspace(-1,1,41); th=np.linspace(0,2*np.pi,nv*1+1); P=[]
    for t in rows:
        y=H*np.sin(t*np.pi/2); r0=R*np.cos(t*np.pi/2)**.72 if abs(t)<1 else 0; g=0
        if abs(t)<.80: q=(t*3.0)%1; g=-.0024*np.exp(-((min(q,1-q))/.085)**2)
        col=(np.arange(nv+1)%4==0)*(abs(t)<.80); rr=np.maximum(r0+np.where(col,-.0024,g),0); P.append(np.stack([np.cos(th)*rr,np.full(nv+1,y),-np.sin(th)*rr],1))
    P=np.concatenate(P); I=[]
    for j in range(len(rows)-1): a=np.arange(nv)+j*(nv+1); c=a+nv+1; I.append(np.stack([a,a+1,c+1,a,c+1,c],1).reshape(-1))
    I=np.concatenate(I); key=np.unique(np.round(P/1e-6).astype(int),axis=0,return_inverse=True)[1].reshape(-1); Z_=np.zeros((key.max()+1,3)); Z_[key]=P; n=smooth_normals(Z_.astype(np.float32),key[I])[key]; b.add(O,P,I,n,np.stack([np.tile(th*R,len(rows)),np.repeat(rows*H*1.4,nv+1)],1))
    b.lathe('gun_yellow',[(.0168,.0300),(.0178,.0296),(.0192,.0285),(.0186,.0283)][::-1],(0,0,0),1,32) if 0 else None
    b.lathe(M_,[(.0140,.0310),(.0140,.0350),(.0115,.0365),(.0115,.0400),(.0125,.0410),(.0125,.0460),(.0105,.0475),(0,.0475)],(0,0,0),1,28); Q(b,M_,(-.0070,.0440,-.0125),(.0070,.0560,.0060),.0015); [b.cyl(S,(s*.0074,.0515,-.0085),.0026,.0016,0,12,.0004) for s in(-1,1)]; b.cyl(K,(0,-.0362,0),.006,.0016,1,16)
    l=Gun(); pts=[(.0125,.0585),(.0135,.0578),(-.016,.0580),(-.0245,.0535),(-.0295,.0400),(-.0335,.0180),(-.0345,-.0040),(-.0325,-.0200),(-.0311,-.0200),(-.0328,-.0040),(-.0318,.0175),(-.0278,.0392),(-.0232,.0518),(-.0155,.0560),(.0125,.0560)]
    side(l,M_,[(-z,y) for z,y in pts][::1],.0115,0,.0004) # spoon runs down the +z side
    p=Gun(); bar(p,S,(-.0115,.0515,.0015),(.0115,.0515,.0015),.0013,8); a=np.linspace(0,2*np.pi,25); tubev(p,S,np.stack([.0125+.0125+np.cos(a)*-.0125,.0440+.0*a+np.cos(a)*.0075*1,.0015+np.sin(a)*.0135],1),.0011,7)
    put(f'{OUT}/models/granate.glb',dict(granate=b,lever=l,pin=p),.010,ns=64)

def flag():
    """mast 8 m, cloth in the node `cloth` with its origin at the upper hoist corner, flying to +X"""
    big(.030,10,24); b=Gun(); Q(b,'gas_can',(-.35,0,-.35),(.35,.10,.35),.02); Q(b,M_,(-.17,.10,-.17),(.17,.118,.17),.003); bolts(b,S,[(x,.128,z) for x in(-.13,.13) for z in(-.13,.13)],.018,.022)
    for a in range(4): M=T((0,.118,0),(0,90*a,0)); b.prism(M_,[(.055,0),(.15,0),(.055,.16)],-.005,.005,.001,M)
    b.lathe('gas_can',[(.0,.118),(.064,.118),(.060,2.7),(.066,2.71),(.066,2.79),(.050,2.80),(.047,5.3),(.053,5.31),(.053,5.38),(.038,5.39),(.032,7.90),(.045,7.91),(.045,7.94),(0,7.94)],(0,0,0),1,20); b.lathe(BR,[(.0,7.93),(.02,7.935),(.034,7.945),(.058,7.985),(.062,8.005),(.058,8.025),(.034,8.06),(0,8.068)],(0,0,0),1,20)
    b.box(M_,(.055,7.80,0),(.06,.05,.018),.003); b.cyl(S,(.085,7.80,0),.028,.014,2,14); b.cyl(M_,(.075,1.25,0),.010,.03,0,8); beam(b,M_,(.095,1.14,0),(.095,1.36,0),.016,.022)
    for z,x1 in((.022,.085),(-.022,.100)): tubev(b,TP,smooth_line(np.array([(.093,7.79,z),(.098,6.0,z*1.1),(x1+.006,3.8,z*1.5),(.100,2.0,z*1.2),(.097,1.27,z*.6)]),4),.0055,5)
    for k in range(5): a=np.linspace(0,2*np.pi,9); tubev(b,TP,np.stack([.097+np.cos(a)*.020,1.20+.022*k+.008*np.sin(a),np.sin(a)*.030],1),.0055,5)
    for y in(7.66,6.58): bar(b,S,(.096,y,0),(.135,y,0),.005,8)
    c=Gun(); nx,ny=30,18; w,h=1.75,1.12; u,v=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1)); k=u**.8; ph=u*7.5+v*1.1; z=.085*k*np.sin(ph)+.030*k*np.sin(u*13-v*3.1+1)+.012*np.sin(v*9)*np.exp(-u*6); x=w*u*.955+.01*np.sin(v*7)*u; y=-h*v-.10*u**1.4*(1-.35*v)+.02*k*np.sin(ph+1); P=np.stack([x,y,z],-1).reshape(-1,3)+np.array([.135,7.68,0]); I=[]
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; I+=[a,a+nx+2,a+1,a,a+nx+1,a+nx+2]
    I=np.array(I); n=smooth_normals(P.astype(np.float32),I); uv=np.stack([u,v],-1).reshape(-1,2)
    c.add('flag',P,I,n,uv); c.add('flag',P,I.reshape(-1,3)[:,::-1].reshape(-1),-n,uv); put(f'{OUT}/models/prop_flag.glb',dict(prop_flag=b,cloth=c),.10,at=dict(cloth=(.135,7.68,0)))

def cases():
    """a dozen empty big cases thrown on a heap; origin bottom centre"""
    big(.020,10,18); b=Gun(); r=np.random.RandomState(7); R=.052; L=.46
    def one(M,dent=0):
        b.lathe('gun_case',[(0,.004),(.018,.004),(.018,0),(R+.005,0),(R+.005,.008),(R-.002,.011),(R,.016),(R,L*.80),(R*.90,L*.86),(R*.90,L),(R*.86,L),(R*.86,L*.86),(R*.95,L*.80),(R*.95,.02)],(0,0,0),1,16,M=M); b.cyl(K,(0,.022,0),R*.95,.002,1,16,M=M); b.cyl(S,(0,.0035,0),.012,.004,1,10,M=M)
    flat_=[(-.30,-.13,12),(-.18,.10,-20),(-.02,-.10,4),(.13,.08,31),(.27,-.12,-8),(.42,.14,68),(-.47,.16,-52)]
    for x,z,a in flat_: one(T((x,R+.004,z),(90,a,0))@T((0,-L/2,0),(0,r.uniform(0,360),0)))
    for x,z,a,t,y in((-.10,-.02,74,3,.150),(.14,-.03,-80,-4,.152),(-.24,.0,-15,6,.158),(.03,.05,20,5,.245)): one(T((x,y,z),(90+t,a,0))@T((0,-L/2,0),(0,r.uniform(0,360),0)))
    one(T((.52,0,-.16),(0,0,0))); put(f'{OUT}/models/shell_case_big.glb',dict(shell_case_big=b),.08)

def crater():
    n=512; r=np.random.RandomState(9); noise=lambda s,k=0:(lambda a:a/a.std())(gaussian_filter(np.random.RandomState(50+k).randn(n,n),s,mode='wrap')); y,x=(np.mgrid[:n,:n]+.5)/n*2-1; th=np.arctan2(y,x); R=np.hypot(x,y)
    ray=lambda m,sd:sum(np.random.RandomState(sd+k).uniform(.4,1)*np.sin(k*th+np.random.RandomState(sd+k+99).uniform(0,6.28)) for k in range(2,m))/np.sqrt(m/2.); ed=R*(1+.05*ray(9,1))+.018*noise(7)+.010*noise(2.5,1)
    st=lambda a,b_,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b_-a),0,1)); h=-.9*(1-st(.05,.40,ed))+.75*np.exp(-((ed-.47)/.075)**2)*(1+.25*ray(22,30))+.10*noise(3,2)*st(.9,.45,ed)+.16*np.clip(noise(1.6,3)-1.1,0,2)*st(.95,.4,ed)*st(.18,.4,ed)
    gy,gx=np.gradient(gaussian_filter(h,1.0)*n/2*.13); N=np.stack([-gx,-gy,np.ones_like(h)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); l=np.array([-.45,-.45,.77]); sh=.35+.85*np.clip(N@l,0,1)
    soot=st(.52,.12,ed+.03*noise(12,4)); earth=np.array([.235,.180,.125])*(1+.13*noise(1.2,5)+.12*noise(5,6))[...,None]; pale=np.exp(-((ed-.50)/.10)**2)[...,None]; c=earth*(1+.45*pale); c=c*(1-soot[...,None]*.80)+np.array([.030,.027,.025])*soot[...,None]*.80; streak=np.clip(ray(34,60)*.5+.5+.15*noise(3,7),0,1)**2*st(.95,.50,ed)*st(.42,.60,ed); c=c*(1-.62*streak[...,None]); c=c*sh[...,None]
    clod=np.clip(noise(1.8,8)-1.5,0,1)*st(1.0,.55,ed)*st(.50,.60,ed); al=np.clip(st(.66,.50,ed)+streak*.75*st(1.0,.62,ed)+np.clip(clod*3,0,1)*.9*st(.98,.75,ed)+.35*st(.95,.55,ed+.05*noise(9,9)),0,1)*st(.995,.88,R); im=Image.fromarray((np.clip(np.dstack([c**(1/1.15),al]),0,1)*255).astype(np.uint8)); im.save(f'{OUT}/textures/crater_a.png',optimize=True); print('crater_a.png',os.path.getsize(f'{OUT}/textures/crater_a.png')//1024,'KB')
J=dict(designator=designator,prop_mg_nest=mg_nest,prop_gun=field_gun,prop_depot=depot,prop_radio_mil=radio,granate=granate,prop_flag=flag,shell_case_big=cases,crater=crater)
for k,f in J.items():
    if not ONLY or k in ONLY: f()
