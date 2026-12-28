# PROTOTYPE - NOT FOR PRODUCTION
"""Finds finger angles so that the gloves lie on what they hold. usage: hand_poses.py <out dir> [pose ...]
reads <out>/hands.npz, writes <out>/hand_poses.json and <out>/hand_props.json (where each held thing sits in hand coordinates)"""
import sys, os, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
OUT=sys.argv[1]; Z=np.load(f'{OUT}/hands.npz'); V,N,W,H,R=Z['body'],Z['bodyN'],Z['bodyW'],Z['H'],Z['R']
BONES=['wrist','forearm']+[f'f{i}{c}' for i in range(1,6) for c in 'abc']; PAR=[-1,0]+[x for i in range(5) for x in (0,2+3*i,3+3*i)]
FB=BONES[2:]
L=[np.eye(3)]+[R[PAR[i]].T@R[i] for i in range(1,17)]; TL=[H[0]]+[R[PAR[i]].T@(H[i]-H[PAR[i]]) for i in range(1,17)]
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def eul(e): x,y,z=np.radians(e); return ry(y)@rx(x)@rz(z) # Godot's Quaternion.from_euler order
def fk(pose):
    Q=[None]*17; P=[None]*17
    for i in range(17):
        p=PAR[i]; loc=L[i]@eul(pose.get(BONES[i],(0,0,0)))
        if p<0: Q[i]=loc; P[i]=H[i]
        else: Q[i]=Q[p]@loc; P[i]=P[p]+Q[p]@TL[i]
    return Q,P
class Skin:
    def __init__(s,idx):
        s.idx=idx; s.w=W[idx]; s.v=V[idx]; s.n=N[idx]
        s.local=[(b,np.nonzero(s.w[:,b])[0]) for b in range(17)]; s.local=[(b,i,(s.v[i]-H[b])@R[b],s.n[i]@R[b]) for b,i in s.local if len(i)]
    def __call__(s,Q,P,normals=False):
        o=np.zeros_like(s.v); n=np.zeros_like(s.v)
        for b,i,lv,ln in s.local:
            o[i]+=s.w[i,b:b+1]*(lv@Q[b].T+P[b])
            if normals: n[i]+=s.w[i,b:b+1]*(ln@Q[b].T)
        return (o,n) if normals else o
dom=W.argmax(1); zz=V[:,2]
def local(b,i): return (V[i]-H[b])@R[b]
# pads: the palmar skin of each finger bone
PAD={}
for b in range(2,17):
    i=np.nonzero((dom==b)&(W[:,b]>.55))[0]; q=local(b,i); nl=N[i]@R[b]; ln=np.linalg.norm(H[b+1]-H[b]) if (b-2)%3<2 else np.linalg.norm(Z['TIP'][(b-2)//3]-H[b])
    ok=(nl[:,1]<-.7)&(q[:,2]>ln*(.3 if (b-2)%3==2 else .2))&(q[:,2]<ln*(.95 if (b-2)%3==2 else .85))
    PAD[BONES[b]]=i[ok]
PAD['palm']=np.nonzero((dom<=1)&(N[:,1]<-.8)&(zz<-.04)&(zz>-.095)&(np.abs(V[:,0]-.005)<.035))[0]
# collision points: everything on fingers and the inner side of the hand
coll=np.nonzero((zz<-.02))[0]; rng=np.random.RandomState(1); coll=np.sort(rng.choice(coll,min(2600,len(coll)),False))
RAD={}
for b in range(2,17):
    i=np.nonzero((dom==b)&(W[:,b]>.7))[0]; q=local(b,i); RAD[b]=np.percentile(np.hypot(q[:,0],q[:,1]),40)
def segments(Q,P):
    out={}
    for f in range(5):
        for j in range(3):
            b=2+3*f+j; a=P[b]; e=P[b+1] if j<2 else P[b]+Q[b][:,2]*(np.linalg.norm(Z['TIP'][f]-H[b])-.006)
            out[b]=a+(e-a)*np.linspace(.15 if j==0 else 0,1,6)[:,None]
    return out
PAIRS=[(a,b) for a in range(2,17) for b in range(a+1,17) if (a-2)//3!=(b-2)//3 and not((a-2)%3==0 and (b-2)%3==0)]
def selfpen(Q,P):
    s=segments(Q,P); r=[]
    for a,b in PAIRS:
        d=np.sqrt(((s[a][:,None]-s[b][None])**2).sum(2)).min(); r.append(max(0,RAD[a]+RAD[b]-.001-d))
    return np.array(r)
# ---------- held things: prop axes x = right, y = up, z = back, like the gun ----------
def basis(up,back):
    y=np.asarray(up,float)/np.linalg.norm(up); z=np.asarray(back,float); z=z-y*(z@y); z/=np.linalg.norm(z); return np.stack([np.cross(y,z),y,z],1)
class Box:
    def __init__(s,name,c,size,r,B=np.eye(3),cyl=None): s.name=name; s.c=np.asarray(c,float); s.h=np.asarray(size,float)/2; s.r=r; s.B=B
    def sdf(s,p,off=0):
        q=np.abs((p-s.c-off)@s.B)-(s.h-s.r); return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-s.r
    def json(s,off,mirror):
        c=s.c+off; B=s.B.copy()
        if mirror: c=c*[-1,1,1]; B=np.diag([-1,1,1])@B@np.diag([-1,1,1])
        return {"name":s.name,"size":(s.h*2).round(5).tolist(),"r":s.r,"xf":np.concatenate([B.T.reshape(-1),c]).round(5).tolist()}
class Cloud:
    """signed distance to another skin, by nearest point and its normal"""
    def __init__(s,p,n): s.t=cKDTree(p); s.p=p; s.n=n
    def sdf(s,p,off=0):
        d,i=s.t.query(p-off,4); v=((p-off)[:,None]-s.p[i]); sg=(v*s.n[i]).sum(2).mean(1); return np.where(sg<0,-np.minimum(d[:,0],.012),d[:,0])
# ---------- solver ----------
def limits(b,axis):
    f,j=int(b[1]),b[2]
    if f==1: return {'a':((-45,65),(-55,55),(-60,60)),'b':((-10,65),(-8,8),(-15,15)),'c':((-25,80),(0,0),(0,0))}[j][axis]
    return {'a':((-12,92),(-14,14),(0,0)),'b':((0,108),(0,0),(0,0)),'c':((0,75),(0,0),(0,0))}[j][axis]
def solve(prior,objs,free=(),contacts=(),points=(),couple=True,move=0.0,wprior=1.0,extra=None,seeds=3,pen_w=900):
    """prior {bone:(x,y,z)} ; free: bones to solve ; contacts (pad,obj,weight) ; points (pad,target,normal,weight) ; move: how far the things may shift"""
    params=[(b,a) for b in free for a in range(3) if limits(b,a)[0]<limits(b,a)[1]]
    lo=np.array([limits(b,a)[0] for b,a in params]+[-move-1e-6]*3); hi=np.array([limits(b,a)[1] for b,a in params]+[move+1e-6]*3)
    x0=np.clip(np.array([prior.get(b,(0,0,0))[a] for b,a in params]+[0,0,0],float),lo,hi)
    sc=Skin(coll); pads={c[0]:Skin(PAD[c[0]]) for c in list(contacts)+list(points)}
    def unpack(x):
        pose={b:np.array(prior.get(b,(0,0,0)),float) for b in FB}
        for (b,a),v in zip(params,x): pose[b][a]=v
        return pose,x[len(params):]
    def res(x):
        pose,off=unpack(x); Q,P=fk(pose); v=sc(Q,P); r=[]
        for o in objs: r.append(np.maximum(0,-.0008-o.sdf(v,off))*pen_w/3)
        for name,o,w in contacts:
            d=np.sort(objs[o].sdf(pads[name](Q,P),off))[:6]; r.append(d*90*w)
        for name,t,nt,w in points:
            p,n=pads[name](Q,P,True); c=p.mean(0); nm=n.mean(0); nm/=np.linalg.norm(nm); r.append((c-t-off)*w*260)
            if nt is not None: r.append((nm-nt)*w*1.2)
        r.append(selfpen(Q,P)*300)
        r.append(np.array([(x[k]-prior.get(b,(0,0,0))[a])/90*wprior*(.22 if a==0 else .9)*(.5 if b[1]=='1' else 1) for k,(b,a) in enumerate(params)]))
        if couple: r.append(np.array([(pose[f'f{i}c'][0]-.65*pose[f'f{i}b'][0])/90*.9 for i in range(2,6) if f'f{i}c' in free]))
        r.append(off*25)
        if extra: r.append(extra(Q,P,off))
        return np.concatenate([np.atleast_1d(a) for a in r])
    best=None; r2=np.random.RandomState(7)
    for s in range(seeds):
        xs=x0 if s==0 else np.clip(x0+r2.randn(len(x0))*np.where(np.arange(len(x0))<len(params),18,move/3),lo,hi)
        sol=least_squares(res,xs,bounds=(lo,hi),x_scale=np.where(np.arange(len(x0))<len(params),30,max(move,1e-3)),loss='soft_l1',f_scale=.6,max_nfev=60)
        if best is None or sol.cost<best.cost: best=sol
    pose,off=unpack(best.x); Q,P=fk(pose); v=sc(Q,P)
    worst=max([0]+[-o.sdf(v,off).min() for o in objs]); print('   cost %.2f  deepest %.1f mm  self %.1f mm'%(best.cost,worst*1000,selfpen(Q,P).max()*1000),' contacts',{n:round(float(np.sort(objs[o].sdf(pads[n](Q,P),off))[:6].mean())*1000,1) for n,o,w in contacts},flush=True)
    return pose,off
def F(i,a,b,c,y=0): return {f'f{i}a':(a,y,0),f'f{i}b':(b,0,0),f'f{i}c':(c,0,0)}
def join(*d): o={}; [o.update(x) for x in d]; return o
def T(a,b,c): return {'f1a':a,'f1b':(b,0,0),'f1c':(c,0,0)}
def chain(i): return [f'f{i}a',f'f{i}b',f'f{i}c']
ALL=[x for i in range(1,6) for x in chain(i)]
def mirror(p): return {b:(v[0],-v[1],-v[2]) for b,v in p.items()}
palm_y=float(np.percentile(V[PAD['palm'],1],30)); POSES={}; PROPS={}
def keep(name,pose,off=None,objs=(),side='R'):
    """pose was found on the right hand's geometry; for the left hand it is the mirror image"""
    p=mirror(pose) if side=='L' else pose
    POSES[name]={b:[round(float(v),1) for v in p[b]] for b in FB}
    PROPS[name]={"side":side,"props":[o.json(off if off is not None else np.zeros(3),side=='L') for o in objs]}
want=set(sys.argv[2:]); do=lambda *n: not want or want&set(n)
# ----- pistol grip, right hand -----
rake=np.radians(15); a=np.array([np.cos(rake),0,np.sin(rake)]); d=np.array([-np.sin(rake),0,np.cos(rake)])
GB=basis(-a,d); gc=np.array([.012,palm_y-.0140,-.0815])
grip=Box('grip',gc,(.029,.110,.050),.012,GB)
frame=Box('frame',[-.0585,gc[1],-.130],(.029,.030,.120),.005,basis((-1,0,0),(0,0,1)))
def trig(dz): return Box('trigger',[-.028,gc[1]+.001,-.1315+dz],(.008,.022,.007),.003,basis((-1,0,0),(0,0,1)))
if do('grip','trigger_out','trigger_in','fore_pistol'):
    print('grip')
    base=join(F(2,8,8,5,4),F(3,55,70,45),F(4,58,72,45,-2),F(5,60,72,45,-4),T((10,-5,-10),20,20))
    rest_f=[b for i in (3,4,5) for b in chain(i)]
    pose,off=solve(base,[grip,frame],free=rest_f+chain(1),move=.004,wprior=.7,
        contacts=[(f'f{i}{c}',0,w) for i in (3,4,5) for c,w in (('a',.6),('b',1),('c',.8))]+[('palm',0,.7),('f1c',0,.8),('f1b',0,.4)])
    grip.c=grip.c+off; frame.c=frame.c+off
    print('index out')
    pout,_=solve(join(pose,F(2,4,6,4,5)),[grip,frame],free=chain(2),wprior=1.6,contacts=[('f2b',1,.5),('f2c',1,.5)])
    POUT=pout; keep('grip',pout,objs=[grip,frame]); keep('trigger_out',pout,objs=[grip,frame])
    print('index on trigger')
    tg=np.array([-.028,gc[1]+.003,-.1350])+off
    for dz,name in ((0,'trigger_in'),):
        pin,_=solve(join(pose,F(2,22,62,30,0)),[grip,frame],free=chain(2),wprior=.45,points=[('f2c',tg+np.array([0,0,-.0030]),np.array([0,0,1.]),1.0)],couple=False,seeds=4)
        t=trig(0); t.c=t.c+off; keep(name,pin,objs=[grip,frame,t])
# ----- handguard, left hand -----
if do('fore'):
    print('fore')
    g=np.array([np.cos(np.radians(38)),0,-np.sin(np.radians(38))]) # gun forward in LEFT hand coordinates
    m=lambda v:np.asarray(v,float)*[-1,1,1] # into the right hand's geometry
    hg=Box('handguard',m([.004,palm_y-.0245,-.084]),(.045,.050,.19),.018,np.diag([-1,1,1])@basis((0,-1,0),-g)@np.diag([-1,1,1]))
    base=join(F(2,45,45,28),F(3,48,48,30),F(4,50,50,30,-2),F(5,48,48,30,-4),T((0,0,0),10,15))
    pose,off=solve(base,[hg],free=ALL,move=.006,wprior=.8,contacts=[(f'f{i}{c}',0,w) for i in (2,3,4,5) for c,w in (('a',.7),('b',1),('c',.8))]+[('palm',0,.8),('f1c',0,1),('f1b',0,.6)])
    keep('fore',pose,off,[hg],'L')
# ----- left hand round the right one -----
if do('fore_pistol'):
    print('fore_pistol')
    g17=np.radians(17); GG=basis((0,np.cos(g17),-np.sin(g17)),(0,np.sin(g17),np.cos(g17))) # the grip as it stands in the gun
    Rr=GG@grip.B.T; tr=-Rr@grip.c; sk=Skin(np.arange(len(V))); Q,P=fk(POUT); rv,rn=sk(Q,P,True); rv=rv@Rr.T+tr; rn=rn@Rr.T # right hand, gun coords, grip centre at 0
    # solved on the right hand's geometry, so the gun is mirrored: the left hand holds the same grip, raked further
    r2=np.radians(34); a2=np.array([np.cos(r2),0,np.sin(r2)]); d2=np.array([-np.sin(r2),0,np.cos(r2)]); B2=basis(-a2,d2); c2=np.array([-.010,palm_y-.022,-.082])
    R2=GG@B2.T; t2=-R2@c2; M=np.diag([-1.,1,1]); into=lambda p:(p-t2)@R2
    cl=Cloud(into(rv@M),(rn@M)@R2)
    g2=Box('grip',c2,(.029,.110,.050),.012,B2)
    fr=Box('frame',into(M@np.array([0,.050,-.035])),(.029,.030,.170),.005,R2.T@basis((0,1,0),(0,0,1)))
    thumb=into(M@np.array([-.022,.030,-.050]))
    base=join(F(2,55,80,50),F(3,38,72,45),F(4,42,74,46,-2),F(5,45,70,44,-4),T((-10,-5,0),5,8))
    pose,off=solve(base,[cl,g2,fr],free=ALL,move=.016,wprior=.8,contacts=[(f'f{i}{c}',0,w) for i in (2,3,4,5) for c,w in (('a',.4),('b',.8),('c',.6))]+[('f2b',0,.8),('f2c',0,.6),('palm',1,.5),('f1b',2,.3),('f1c',2,.4)],points=[('f1c',thumb,None,.3)],seeds=4)
    keep('fore_pistol',pose,off,[g2],'L')
# ----- rifle magazine, left hand -----
if do('mag'):
    print('mag')
    mg=Box('mag',[.030,palm_y-.0135,-.0875],(.026,.180,.064),.006,basis((-1,0,0),(0,0,1))) # x = thickness, y = up the magazine
    base=join(F(2,25,55,35),F(3,28,60,38),F(4,30,62,40,-2),F(5,32,60,40,-4),T((0,0,0),25,30))
    pose,off=solve(base,[mg],free=ALL,move=.008,wprior=.7,contacts=[(f'f{i}{c}',0,w) for i in (2,3,4,5) for c,w in (('b',.8),('c',1))]+[('palm',0,1),('f1c',0,1),('f1b',0,.4)])
    keep('mag',pose,off,[mg],'L')
# ----- small things between the fingers -----
def pinch_pose(name,side,obj,base,contacts,move,free,**k):
    print(name); pose,off=solve(base,[obj],free=free,move=move,contacts=contacts,**k); keep(name,pose,off,[obj],side)
curled=join(F(3,50,65,40),F(4,58,72,45,-2),F(5,62,75,48,-4))
if do('pinch'):
    h=Box('handle',[-.045,-.040,-.115],(.022,.008,.020),.003,basis((.45,.89,0),(0,0,1)))
    pinch_pose('pinch','L',h,join(curled,F(2,35,45,25,0),T((15,0,0),15,20)),[('f2c',0,1.5),('f1c',0,1.5)],.022,chain(1)+chain(2),wprior=.5,seeds=5)
if do('shell'):
    ax=np.array([.25,-.30,-.92]); ax/=np.linalg.norm(ax)
    s=Box('shell',[-.030,-.045,-.125],(.0205,.070,.0205),.0100,basis(ax,(0,1,.0)))
    pinch_pose('shell','L',s,join(F(2,30,40,25),F(3,40,45,28),F(4,55,70,45,-2),F(5,60,72,45,-4),T((15,0,0),10,15)),[('f2b',0,.8),('f2c',0,1.2),('f3c',0,.8),('f1c',0,1.5),('f1b',0,.3)],.025,chain(1)+chain(2)+chain(3),wprior=.6,seeds=5)
if do('bolt'):
    k=Box('knob',[-.042,-.048,-.110],(.020,.020,.020),.010)
    pinch_pose('bolt','R',k,join(F(2,35,45,28),F(3,45,55,35),F(4,60,75,45,-2),F(5,65,78,48,-4),T((15,0,0),15,20)),[('f2c',0,1.4),('f3c',0,.7),('f1c',0,1.5)],.022,chain(1)+chain(2)+chain(3),wprior=.6,seeds=5)
# ----- shapes of the hand by itself -----
if do('press'):
    print('press'); base=join(F(2,42,70,45),F(3,52,78,50),F(4,58,82,52,-2),F(5,62,80,52,-4),T((-5,10,0),0,-8))
    pose,_=solve(base,[],free=['f1a'],wprior=.35,points=[('f1c',np.array([-.075,-.040,-.105]),None,1.0)])
    keep('press',pose)
if do('slap'):
    print('slap'); base=join(F(2,-4,2,2,-4),F(3,-4,2,2,0),F(4,-4,2,2,4),F(5,-3,3,2,9),T((-5,-22,0),0,0))
    pose,_=solve(base,[],free=['f1a'],wprior=1.2,points=[('f1c',np.array([-.052,-.016,-.100]),None,.35)]); keep('slap',pose,side='L')
if do('open'):
    keep('open',join(F(2,10,16,10,1),F(3,14,20,12),F(4,18,24,14,-1),F(5,20,26,15,-2),T((4,2,0),8,10)))
for fn,data in (('hand_poses',POSES),('hand_props',PROPS)):
    p=f'{OUT}/{fn}.json'; old=json.load(open(p)) if want and os.path.exists(p) else {}; old.update(data)
    open(p,'w').write('{\n'+',\n'.join(f' "{k}": {json.dumps(v,separators=(",",":"))}' for k,v in old.items())+'\n}\n')
