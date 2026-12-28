# PROTOTYPE - NOT FOR PRODUCTION
"""Skinned first-person gloved hands from MakeHuman's CC0 body. usage: hands.py <makehuman data> <out dir>
writes <out>/models/hand_R.glb, hand_L.glb and <out>/hands.npz (for hand_poses.py)"""
import sys, os, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); MHD,OUTDIR=sys.argv[1:3]
sys.path.insert(0,HERE); _a=sys.argv; sys.argv=['humans',MHD,'-','-','-']
exec(open(f'{HERE}/humans.py').read().split('def person(')[0]) # loaders, rig, weights; no people are built
sys.argv=_a
from scipy.spatial import cKDTree
# ---------- canonical frame: wrist at 0, fingers -Z, palm -Y (right hand) ----------
v0=BV.copy(); target(v0,'caucasian-male-young'); target(v0,'universal-male-young-maxmuscle-averageweight')
H=heads(v0); wr=H['wrist.R']; f=H['finger3-1.R']-wr; f/=np.linalg.norm(f)
n=np.cross(H['finger2-1.R']-wr,H['finger5-1.R']-wr); n/=np.linalg.norm(n); lean=v0[sk['joints'][sk['bones']['finger3-3.R']['tail']]].mean(0)-H['finger3-1.R']
if np.dot(lean-f*np.dot(lean,f),n)<0: n=-n
n-=f*np.dot(n,f); n/=np.linalg.norm(n); CR=np.stack([np.cross(-n,-f),-n,-f])
C=lambda p:(p-wr)@CR.T*0.1
P0=C(v0)
BONES=['wrist','forearm']+[f'f{i}{c}' for i in range(1,6) for c in 'abc']
PAR=[-1,0]+[x for i in range(5) for x in (0,2+3*i,3+3*i)]
def bone_of(b):
    if b.startswith('finger') and b.endswith('.R'): i,j=b[6:-2].split('-'); return 2+3*(int(i)-1)+int(j)-1
    if b.startswith('lowerarm') and b.endswith('.R'): return 1
    return 0
W17=np.zeros((NV,17))
for i,b in enumerate(order): W17[:,bone_of(b)]+=W[:,i]
# joints of the source pose and the tips
J=np.zeros((17,3))
for i in range(1,6):
    for j in range(1,4): J[2+3*(i-1)+j-1]=C(H[f'finger{i}-{j}.R'])
TIP=np.array([C(v0[sk['joints'][sk['bones'][f'finger{i}-3.R']['tail']]].mean(0)) for i in range(1,6)])
def unit(a): a=np.asarray(a,float); return a/np.linalg.norm(a)
def align(a,b):
    a=unit(a); b=unit(b); ax=np.cross(a,b); s=np.linalg.norm(ax)
    return rot(ax,np.arctan2(s,a@b)) if s>1e-9 else np.eye(3)
def aim(az,el): a,e=np.radians([az,el]); return np.array([np.sin(a)*np.cos(e),-np.sin(e),-np.cos(a)*np.cos(e)])
# rest pose: relaxed, nearly flat, fingers a little apart so that nothing touches
REST={1:[unit((-.60,-.33,-.73)),unit((-.50,-.27,-.82)),unit((-.40,-.27,-.87))],
      2:[aim(-5,2),aim(-4.5,7),aim(-4,11)],3:[aim(0,2),aim(0,7),aim(0,11)],4:[aim(5.5,3),aim(5,8),aim(4.5,12)],5:[aim(12,4),aim(11,9),aim(10,13)]}
D=np.tile(np.eye(3),(17,1,1)); NJ=J.copy(); NT=TIP.copy()
for i in range(1,6):
    k=2+3*(i-1); src=[J[k+1]-J[k],J[k+2]-J[k+1],TIP[i-1]-J[k+2]]; prev=np.eye(3)
    for j in range(3):
        D[k+j]=align(prev@src[j],REST[i][j])@prev; prev=D[k+j]
        nxt=NJ[k+j]+D[k+j]@src[j]
        if j<2: NJ[k+j+1]=nxt
        else: NT[i-1]=nxt
def lbs(p,w,G,old,new): return sum(w[:,b:b+1]*((p-old[b])@G[b].T+new[b]) for b in range(17) if w[:,b].any())
P1=lbs(P0,W17,D,J,NJ)
# ---------- bone frames: +X curls towards the palm, Y is the back of the finger, Z runs to the tip ----------
def frame(d,back):
    z=unit(d); y=unit(back-z*(back@z)); return np.stack([np.cross(y,z),y,z],1)
RR=np.tile(np.eye(3),(17,1,1))
for i in range(1,6):
    k=2+3*(i-1)
    if i==1:
        bend=unit(np.array([.012,-.040,-.080])-NJ[k+1]); back=-(bend-REST[1][1]*(bend@REST[1][1]))
    else: back=np.array([0,1.,0])
    for j in range(3): RR[k+j]=frame(REST[i][j],back)
# ---------- mesh ----------
quads=[];quv=[];g=''
for l in open(f'{MHD}/3dobjs/base.obj'):
    if l.startswith('g '): g=l.split()[1]
    elif l.startswith('f ') and g=='body':
        c=[a.split('/') for a in l.split()[1:]]
        if len(c)==4: quads.append([int(a[0])-1 for a in c]); quv.append([int(a[1])-1 for a in c])
quads=np.array(quads); quv=np.array(quv)
hb=[i for i,b in enumerate(order) if b.endswith('.R') and b.startswith(('finger','wrist','metac','lowerarm'))]
wa=W[:,hb].sum(1); keep=(wa[quads]>.6).all(1)&(P0[quads][:,:,2].mean(1)<.015)
quads=quads[keep]; quv=quv[keep]
def compact(q):
    u,inv=np.unique(q,return_inverse=True); return u,inv.reshape(q.shape)
ui,Q=compact(quads); uu,QU=compact(quv)
V=P1[ui]; Wv=W17[ui]; U=BU[uu]*5
def catmull(V,Wv,Q,U,QU):
    nv,nf=len(V),len(Q); A=np.concatenate([V,Wv],1); F=A[Q].mean(1)
    E=np.sort(np.stack([Q,np.roll(Q,-1,1)],2),2).reshape(-1,2); ev,ei=np.unique(E,axis=0,return_inverse=True); ei=ei.reshape(nf,4)
    cnt=np.bincount(ei.reshape(-1),minlength=len(ev)); fs=np.zeros((len(ev),A.shape[1])); np.add.at(fs,ei.reshape(-1),np.repeat(F,4,0))
    mid=(A[ev[:,0]]+A[ev[:,1]])/2; bnd=cnt<2; EP=np.where(bnd[:,None],mid,(mid*2+fs)/4)
    val=np.bincount(ev.reshape(-1),minlength=nv); Fs=np.zeros((nv,A.shape[1])); nfv=np.zeros(nv); np.add.at(Fs,Q.reshape(-1),np.repeat(F,4,0)); np.add.at(nfv,Q.reshape(-1),1)
    Rs=np.zeros((nv,A.shape[1])); np.add.at(Rs,ev[:,0],mid); np.add.at(Rs,ev[:,1],mid)
    n=np.maximum(val,1)[:,None]; VP=(Fs/np.maximum(nfv,1)[:,None]+2*Rs/n+(n-3)*A)/n
    bs=np.zeros((nv,A.shape[1])); bc=np.zeros(nv)
    for a,b in ((0,1),(1,0)): np.add.at(bs,ev[bnd][:,a],A[ev[bnd][:,b]]); np.add.at(bc,ev[bnd][:,a],1)
    ob=bc>0; VP[ob]=(6*A[ob]+bs[ob]*2/bc[ob][:,None])/8
    NA=np.concatenate([VP,EP,F]); e0=nv; f0=nv+len(ev)
    nQ=np.concatenate([np.stack([Q[:,i],e0+ei[:,i],f0+np.arange(nf),e0+ei[:,i-1]],1) for i in range(4)])
    # uv: plain midpoints (keeps the seams of the unwrap)
    Eu=np.sort(np.stack([QU,np.roll(QU,-1,1)],2),2).reshape(-1,2); eu,ui_=np.unique(Eu,axis=0,return_inverse=True); ui_=ui_.reshape(nf,4)
    NU=np.concatenate([U,(U[eu[:,0]]+U[eu[:,1]])/2,U[QU].mean(1)]); u0=len(U); uf=len(U)+len(eu)
    nQU=np.concatenate([np.stack([QU[:,i],u0+ui_[:,i],uf+np.arange(nf),u0+ui_[:,i-1]],1) for i in range(4)])
    return NA[:,:3],NA[:,3:],nQ,NU,nQU
V,Wv,Q,U,QU=catmull(V,Wv,Q,U,QU)
E=np.unique(np.sort(np.stack([Q,np.roll(Q,-1,1)],2),2).reshape(-1,2),axis=0); deg_=np.bincount(E.reshape(-1),minlength=len(V))[:,None]
for _ in range(3): # softer weights: joints bend round instead of pinching
    a=np.zeros_like(Wv); np.add.at(a,E[:,0],Wv[E[:,1]]); np.add.at(a,E[:,1],Wv[E[:,0]]); Wv=.45*Wv+.55*a/np.maximum(deg_,1)
def tris(q): return np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
TR=tris(Q); TU=tris(QU)
def nrm(V,T): return smooth_normals(V.astype(np.float32),T.reshape(-1)).astype(float)
N=nrm(V,TR)
if (N*(V-V.mean(0))).sum()<0: TR=TR[:,::-1]; TU=TU[:,::-1]; N=-N
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# which finger a vertex belongs to, and where along it
fw=np.stack([Wv[:,2+3*i:5+3*i].sum(1) for i in range(5)],1)
off=np.full(len(V),.0012)
for i in range(5):
    k=2+3*i; m=fw[:,i]>.5
    a=unit(NT[i]-NJ[k+2]); t=(V-NJ[k+2])@a/np.linalg.norm(NT[i]-NJ[k+2])
    off[m]+=(.0009*sm(.25,.8,t))[m]                      # thicker fingertips
    for j,(amp,rl,rw) in enumerate(((.0019,.0105,.0110),(.0007,.0095,.0085))): # padding over the joints
        if i==0 and j==0: continue
        R=RR[k+j]; q=(V-NJ[k+j])@R; up=sm(.25,.75,N@R[:,1])
        d=np.sqrt((q[:,0]/rw)**2+((q[:,2]-(.002 if j==0 else 0))/rl)**2); off+=amp*(1-sm(.75,1.2,d))*up*(q[:,1]>0)
    for j in (1,2): # creases on the palm side of the joints
        R=RR[k+j]; q=(V-NJ[k+j])@R; off-=.0003*np.exp(-(q[:,2]/.0022)**2)*sm(.3,.8,-(N@R[:,1]))*m
# palm: reinforcement patch, slightly raised with a sharp border
pm=sm(.3,.7,-N[:,1])*(1-fw.sum(1).clip(0,1))
off+=.0009*pm*(1-sm(.85,1.05,np.sqrt(((V[:,0]-.004)/.036)**2+((V[:,2]+.062)/.040)**2)))
V=V+N*off[:,None]; N=nrm(V,TR)
# ---------- extra parts: seams, cuff, strap, sleeve ----------
def norm_w(w): return w/w.sum(1,keepdims=True)
tree=cKDTree(V)
def surf(o,d,far=.05):
    """outermost hit of the glove along a ray from inside"""
    d=unit(d); A=V[TR[:,0]]; e1=V[TR[:,1]]-A; e2=V[TR[:,2]]-A; p=np.cross(d,e2); det=(e1*p).sum(1); det=np.where(np.abs(det)<1e-12,1e-12,det)
    t=o-A; u=(t*p).sum(1)/det; q=np.cross(t,e1); vv=(q@d)/det; dist=(e2*q).sum(1)/det
    ok=(u>=0)&(vv>=0)&(u+vv<=1)&(dist>0)&(dist<far)
    if not ok.any(): return None
    i=np.where(ok)[0][np.argmin(dist[ok])]; fn=unit(np.cross(e1[i],e2[i])); return o+d*dist[i],fn,i
extra=[] # (material, V, N, T, W, uv)
def add(mat,p,t,w,uv=None,n=None):
    p=np.asarray(p,float); t=np.asarray(t).reshape(-1,3); n=nrm(p,t) if n is None else n
    extra.append((mat,p,n,t,w,boxuv(p,n)*40 if uv is None else uv))
def seam(pts,rad=.00075,rise=.00045):
    """a welt lying on the glove: triangular-round profile along surface points [(p,n)]"""
    pts=[x for x in pts if x is not None]
    if len(pts)<3: return
    P=np.array([x[0] for x in pts]); Nn=np.array([x[1] for x in pts])
    for _ in range(2): Nn[1:-1]=(Nn[:-2]+2*Nn[1:-1]+Nn[2:])/4; P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
    T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); Nn/=np.linalg.norm(Nn,axis=1,keepdims=True); S=np.cross(T_,Nn); S/=np.linalg.norm(S,axis=1,keepdims=True)
    prof=[(-1.0,-.3),(-.5,.85),(.5,.85),(1.0,-.3)]; m=len(prof); ends=np.ones(len(P)); ends[0]=ends[-1]=.3
    ring=np.stack([P+S*(a*rad*ends[:,None])+Nn*(b*rise*ends[:,None]+(.0002 if b>0 else -.0002)) for a,b in prof],1).reshape(-1,3)
    t=[]
    for j in range(len(P)-1):
        for k in range(m-1): a=j*m+k; t+=[a,a+m,a+m+1,a,a+m+1,a+1]
    t=np.array(t).reshape(-1,3); nn_=nrm(ring,t)
    if (nn_*np.repeat(Nn,m,0)).sum()<0: t=t[:,::-1]; nn_=-nn_
    d,i=tree.query(ring); add('glove',ring,t,Wv[i],n=nn_)
for i in range(5):
    k=2+3*i; pts=[NJ[k],NJ[k+1],NJ[k+2],NT[i]]
    for side in (-1,1): # fourchette seams along both flanks, a little towards the back
        path=[]
        for s,(a,b) in enumerate(zip(pts[:-1],pts[1:])):
            R=RR[k+s]
            for t in np.linspace(0,1,5)[:-1]:
                if s==0 and t<(.45 if i else .3): continue
                if s==2 and t>.72: continue
                h=surf(a+(b-a)*t,R@unit((side*.85,.55,0)),.02); path.append(h[:2] if h else None)
        tipd=RR[k+2]; e=surf(pts[2]+(pts[3]-pts[2])*.72,tipd@unit((side*.5,.45,.7)),.025); path.append(e[:2] if e else None)
        seam(path,.0007,.0005)
for i in range(1,5): # three points of stitching on the back of the hand
    if i==4: continue
    a=(NJ[2+3*i]+NJ[5+3*i])/2
    path=[surf(np.array([a[0]*t,0,a[2]*t]),(0,1,0)) for t in np.linspace(.30,.82,12)]
    seam([h[:2] if h else None for h in path],.0009,.0006)
for z in (-.045,): # across the palm patch
    seam([(lambda h:h[:2] if h else None)(surf(np.array([x,0,z+.3*x]),(0,-1,0))) for x in np.linspace(-.022,.038,11)])
# cross-sections of the forearm, for cuff and sleeve
fc=BF['body']; arm=fc[(wa[fc[:,:,0]]>.6).all(1)][:,:,0]; A0=P1[arm]
def section(z,n=28):
    """outline of the forearm at height z: centre and radius per angle"""
    pts=[]
    for a,b in ((0,1),(1,2),(2,0)):
        p,q=A0[:,a],A0[:,b]; m=(p[:,2]-z)*(q[:,2]-z)<0; t=((z-p[m,2])/(q[m,2]-p[m,2]))[:,None]; pts.append(p[m]+(q[m]-p[m])*t)
    pts=np.concatenate(pts)[:,:2]; c=(pts.max(0)+pts.min(0))/2; d=pts-c; an=np.arctan2(d[:,1],d[:,0]); r=np.linalg.norm(d,axis=1); o=np.argsort(an)
    th=np.linspace(-np.pi,np.pi,n+1)[:-1]; return c,th,np.interp(th,an[o],r[o],period=2*np.pi)
def arm_w(P):
    """wrist below, forearm above, a long soft change over the joint"""
    w=np.zeros((len(P),17)); a=sm(-.028,.040,P[:,2]); w[:,1]=a; w[:,0]=1-a; return w
def loft(mat,rings,close0=False,close1=False,uvs=40.,flip=False):
    n=len(rings[0]); P=np.concatenate([np.concatenate([r,r[:1]]) for r in rings]); m=n+1; t=[]
    for j in range(len(rings)-1):
        for k in range(n): a=j*m+k; t+=[a,a+1,a+m+1,a,a+m+1,a+m]
    t=list(t); P=list(P)
    for end,c in ((0,close0),(len(rings)-1,close1)):
        if not c: continue
        ci=len(P); P.append(rings[end].mean(0))
        for k in range(n): a=end*m+k; t+=[ci,a+1,a] if end==0 else [ci,a,a+1]
    P=np.array(P); t=np.array(t).reshape(-1,3); nn_=nrm(P,t)
    mid=np.array([0,0,0.]); mid[:2]=P[:,:2].mean(0)
    if ((nn_[:,:2]*(P[:,:2]-mid[:2])).sum()<0)!=flip: t=t[:,::-1]; nn_=-nn_
    # weld normals across the seam of the ring
    for j in range(len(rings)): s=nn_[j*m]+nn_[j*m+n]; s/=np.linalg.norm(s)+1e-9; nn_[j*m]=nn_[j*m+n]=s
    u=np.zeros((len(P),2)); u[:len(rings)*m,0]=np.tile(np.linspace(0,.26,m),len(rings))*uvs; u[:len(rings)*m,1]=np.repeat(np.cumsum([0]+[np.linalg.norm(b.mean(0)-a.mean(0))+1e-4 for a,b in zip(rings[:-1],rings[1:])]),m)*uvs
    add(mat,P,t,arm_w(P),u,nn_)
def ring(z,off,n=28,fold=None):
    c,th,r=section(z,n); r=r+off+(fold(th,z) if fold else 0); return np.stack([c[0]+r*np.cos(th),c[1]+r*np.sin(th),np.full(n,z)],1)
# gauntlet of the glove, closes the cut at the wrist
loft('glove',[ring(z,o) for z,o in ((.000,.0002),(.012,.0017),(.024,.0019),(.040,.0019),(.056,.0019),(.060,.0012))])
# cuff strap with a tab
loft('glove',[ring(z,o) for z,o in ((.0090,.0014),(.0100,.0036),(.0125,.0042),(.0265,.0042),(.0290,.0036),(.0300,.0014))])
for z in (.0128,.0262): loft('glove',[ring(z+dz,o) for dz,o in ((-.0007,.0040),(0,.0047),(.0007,.0040))])
def patch(c_th,half,z0,z1,off,th_=.0016,n=10):
    """rounded tab lying on the cuff"""
    rows=[]
    for z,e,o in ((z0,.7,0),(z0+.0015,.95,1),((z0+z1)/2,1,1),(z1-.0015,.95,1),(z1,.7,0)):
        c,th,r=section(z,96); a=c_th+np.linspace(-half*e,half*e,n); rr=np.interp(a,th,r,period=2*np.pi)+off+th_*np.r_[0,np.ones(n-2),0]*o
        rows.append(np.stack([c[0]+rr*np.cos(a),c[1]+rr*np.sin(a),np.full(n,z)],1))
    P=np.concatenate(rows); t=[]
    for j in range(len(rows)-1):
        for k in range(n-1): a=j*n+k; t+=[a,a+1,a+n+1,a,a+n+1,a+n]
    t=np.array(t).reshape(-1,3); nn_=nrm(P,t)
    if (nn_[:,:2]*P[:,:2]).sum()<0: t=t[:,::-1]; nn_=-nn_
    add('glove',P,t,arm_w(P),n=nn_)
patch(np.radians(62),.50,.0105,.0285,.0042,.0020)
# sleeve with a hem and folds
fold=lambda th,z: .0012*np.sin(z*190+2.0*np.sin(th*2))*sm(.06,.09,z)+.0008*np.sin(th*3+z*60)*sm(.05,.12,z)+.0007*np.sin(z*330+th*2)*np.exp(-((z-.08)/.025)**2)
zs=np.concatenate([[.040,.0405,.043,.052,.054],np.linspace(.062,.150,14),np.linspace(.162,.255,6)])
os_=np.concatenate([[.0022,.0050,.0062,.0062,.0050],np.linspace(.0055,.0085,14),np.linspace(.0087,.0095,6)])
loft('sleeve',[ring(z,o,24,fold) for z,o in zip(zs,os_)],close1=True)
# ---------- collect, skin, write ----------
B_heads=NJ.copy(); B_heads[0]=B_heads[1]=0
def prim(mat,P,Nn,T_,w,uv):
    j=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,j,1); ww/=ww.sum(1,keepdims=True)
    return Prim(mat,P,T_,Nn,uv,joints=j,weights=ww)
# glove body: split vertices at uv seams, forearm weights made long and soft
za=sm(-.028,.040,V[:,2])*(1-fw.sum(1).clip(0,1)); Wv=Wv*1.0; fore=Wv[:,0]+Wv[:,1]; Wv[:,1]=fore*za; Wv[:,0]=fore*(1-za); Wv=norm_w(Wv)
key,inv=np.unique(np.stack([TR.reshape(-1),TU.reshape(-1)],1),axis=0,return_inverse=True)
UV=U[key[:,1]].copy(); UV[:,1]=-UV[:,1]
parts=[('glove',V[key[:,0]],N[key[:,0]],inv.reshape(-1,3),Wv[key[:,0]],UV)]+[(m,p,n_,t,w,u) for m,p,n_,t,w,u in extra]
def merge(mat):
    ps=[p for p in parts if p[0]==mat]; o=0; T_=[]
    for p in ps: T_.append(p[3]+o); o+=len(p[1])
    return (mat,np.concatenate([p[1] for p in ps]),np.concatenate([p[2] for p in ps]),np.concatenate(T_),np.concatenate([p[4] for p in ps]),np.concatenate([p[5] for p in ps]))
M=[merge('glove'),merge('sleeve')]
os.makedirs(f'{OUTDIR}/models',exist_ok=True)
S=np.diag([-1.,1,1])
for side,mir in (('R',False),('L',True)):
    prims=[]
    for mat,P,Nn,T_,w,uv in M:
        if mir: P=P*[-1,1,1]; Nn=Nn*[-1,1,1]; T_=T_[:,::-1]
        prims.append(prim(mat,P,Nn,T_,w,uv))
    heads_=B_heads*([-1,1,1] if mir else [1,1,1]); rots=RR.copy()
    if mir:
        for i in range(17): rots[i]=S@RR[i]@S # mirrored axes, X = Y x Z again
    write_glb(f'{OUTDIR}/models/hand_{side}.glb',{f'hand_{side}':prims},{"names":BONES,"parents":PAR,"heads":heads_,"rots":rots})
    print(side,'body',len(inv)//3,'tris',sum(len(p.idx)//3 for p in prims),[len(p.idx)//3 for p in prims])
np.savez(f'{OUTDIR}/hands.npz',V=np.concatenate([M[0][1],M[1][1]]),N=np.concatenate([M[0][2],M[1][2]]),W=np.concatenate([M[0][4],M[1][4]]),H=B_heads,R=RR,TIP=NT,nbody=len(key),body=V,bodyN=N,bodyW=Wv,bodyT=TR)
