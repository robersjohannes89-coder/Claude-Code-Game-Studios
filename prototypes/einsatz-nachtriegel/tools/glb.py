# PROTOTYPE - NOT FOR PRODUCTION
"""Minimal GLB writer + mesh helpers (numpy only)."""
import json, struct, numpy as np

class Prim:
    def __init__(s, mat, pos, idx, nrm=None, uv=None, uv2=None, col=None, joints=None, weights=None):
        s.mat=mat; s.pos=np.asarray(pos,np.float32).reshape(-1,3); s.idx=np.asarray(idx,np.uint32).reshape(-1)
        s.nrm=np.asarray(nrm,np.float32) if nrm is not None else smooth_normals(s.pos,s.idx)
        s.uv=np.asarray(uv,np.float32) if uv is not None else np.zeros((len(s.pos),2),np.float32)
        s.uv2=uv2; s.col=col; s.joints=joints; s.weights=weights

def smooth_normals(p,i):
    n=np.zeros_like(p,dtype=np.float64); t=i.reshape(-1,3)
    f=np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    for k in range(3): np.add.at(n,t[:,k],f)
    l=np.linalg.norm(n,axis=1,keepdims=True); l[l<1e-12]=1
    return (n/l).astype(np.float32)

def tangents(p,n,uv,i):
    t=i.reshape(-1,3); e1=p[t[:,1]]-p[t[:,0]]; e2=p[t[:,2]]-p[t[:,0]]
    d1=uv[t[:,1]]-uv[t[:,0]]; d2=uv[t[:,2]]-uv[t[:,0]]
    r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r=np.where(np.abs(r)<1e-10,1e-10,r)[:,None]
    T=(e1*d2[:,1:2]-e2*d1[:,1:2])/r; B=(e2*d1[:,0:1]-e1*d2[:,0:1])/r
    T/= (np.linalg.norm(T,axis=1,keepdims=True)+1e-9); B/=(np.linalg.norm(B,axis=1,keepdims=True)+1e-9)
    ta=np.zeros((len(p),3)); ba=np.zeros((len(p),3))
    for k in range(3): np.add.at(ta,t[:,k],T); np.add.at(ba,t[:,k],B)
    ta-=n*(ta*n).sum(1,keepdims=True); l=np.linalg.norm(ta,axis=1,keepdims=True)
    bad=l[:,0]<1e-6; ta[bad]=np.cross(n[bad],[0.3,0.9,0.31]); l=np.linalg.norm(ta,axis=1,keepdims=True); ta/=l
    w=np.where((np.cross(n,ta)*ba).sum(1)<0,-1.0,1.0)
    # glTF uses V down: bitangent sign flips against our V-down uv maths
    return np.concatenate([ta,-w[:,None]],1).astype(np.float32)

def quat(R):
    """rotation matrix -> [x,y,z,w]"""
    K=np.array([[R[0,0]-R[1,1]-R[2,2],0,0,0],[R[0,1]+R[1,0],R[1,1]-R[0,0]-R[2,2],0,0],[R[0,2]+R[2,0],R[1,2]+R[2,1],R[2,2]-R[0,0]-R[1,1],0],[R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],R[0,0]+R[1,1]+R[2,2]]])/3
    q=np.linalg.eigh(K)[1][:,-1]; q=-q if q[3]<0 else q; return [float(x) for x in q]

def write_glb(path, meshes, skeleton=None, tan=True):
    """meshes: {name:[Prim]}, skeleton: {names,parents,heads(world)}"""
    buf=bytearray(); views=[]; accs=[]; mats=[]; matid={}
    def acc(a,ct,ty,target=None,mm=False,norm=False):
        while len(buf)%4: buf.append(0)
        b=a.tobytes(); v={"buffer":0,"byteOffset":len(buf),"byteLength":len(b)}
        if target: v["target"]=target
        buf.extend(b); views.append(v)
        d={"bufferView":len(views)-1,"componentType":ct,"count":len(a),"type":ty}
        if norm: d["normalized"]=True
        if mm: d["min"]=a.min(0).tolist(); d["max"]=a.max(0).tolist()
        accs.append(d); return len(accs)-1
    nodes=[]; gm=[]; roots=[]
    skin=None
    if skeleton:
        base=len(nodes); H=np.asarray(skeleton["heads"],np.float32); P=skeleton["parents"]
        G=np.asarray(skeleton.get("rots",np.tile(np.eye(3),(len(P),1,1))),float) # global rest rotations, columns = bone axes
        for i,n in enumerate(skeleton["names"]):
            Gp=G[P[i]] if P[i]>=0 else np.eye(3); t=Gp.T@(H[i]-(H[P[i]] if P[i]>=0 else 0))
            nodes.append({"name":n,"translation":[float(x) for x in t]})
            if "rots" in skeleton: nodes[-1]["rotation"]=quat(Gp.T@G[i])
        for i,p in enumerate(P):
            if p>=0: nodes[base+p].setdefault("children",[]).append(base+i)
            else: roots.append(base+i)
        ibm=np.tile(np.eye(4,dtype=np.float32),(len(P),1,1))
        for i in range(len(P)): M=np.eye(4); M[:3,:3]=G[i].T; M[:3,3]=-G[i].T@H[i]; ibm[i]=M.T # column major
        skin=[{"joints":[base+i for i in range(len(P))],"inverseBindMatrices":acc(ibm.reshape(-1,16),5126,"MAT4")}]
    for name,prims in meshes.items():
        pj=[]
        for p in prims:
            if p.mat not in matid: matid[p.mat]=len(mats); mats.append({"name":p.mat,"pbrMetallicRoughness":{}})
            at={"POSITION":acc(p.pos,5126,"VEC3",34962,True),"NORMAL":acc(p.nrm.astype(np.float32),5126,"VEC3",34962),
                "TEXCOORD_0":acc(p.uv.astype(np.float32),5126,"VEC2",34962)}
            if tan: at["TANGENT"]=acc(tangents(p.pos,p.nrm,p.uv,p.idx),5126,"VEC4",34962) # big levels leave this to the import
            if p.uv2 is not None: at["TEXCOORD_1"]=acc(np.asarray(p.uv2,np.float32),5126,"VEC2",34962)
            if p.col is not None:
                c=np.clip(np.asarray(p.col),0,1); c=np.concatenate([c,np.ones((len(c),4-c.shape[1]))],1) if c.shape[1]<4 else c
                at["COLOR_0"]=acc((c*65535+.5).astype(np.uint16),5123,"VEC4",34962,norm=True)
            if p.joints is not None:
                at["JOINTS_0"]=acc(p.joints.astype(np.uint16),5123,"VEC4",34962); at["WEIGHTS_0"]=acc(p.weights.astype(np.float32),5126,"VEC4",34962)
            pj.append({"attributes":at,"indices":acc(p.idx,5125,"SCALAR",34963),"material":matid[p.mat]})
        gm.append({"name":name,"primitives":pj}); nd={"name":name,"mesh":len(gm)-1}
        if skin: nd["skin"]=0
        nodes.append(nd); roots.append(len(nodes)-1)
    j={"asset":{"version":"2.0"},"scene":0,"scenes":[{"nodes":roots}],"nodes":nodes,"meshes":gm,"materials":mats,"accessors":accs,"bufferViews":views,"buffers":[{"byteLength":len(buf)}]}
    if skin: j["skins"]=skin
    js=json.dumps(j,separators=(",",":")).encode(); js+=b" "*(-len(js)%4); buf+=b"\0"*(-len(buf)%4)
    with open(path,"wb") as f:
        f.write(struct.pack("<III",0x46546C67,2,12+8+len(js)+8+len(buf))); f.write(struct.pack("<II",len(js),0x4E4F534A)+js); f.write(struct.pack("<II",len(buf),0x004E4942)+bytes(buf))

# ---------- how fine ----------
# FINE: things held in the hand or seen up close; otherwise furniture. chord = longest straight piece on a round shape.
class Q_: chord=.012; lo=12; hi=36; fine=False
def fine(): Q_.chord=.0011; Q_.lo=16; Q_.hi=64; Q_.fine=True
def nseg(r,n): return int(max(n,min(Q_.hi,max(Q_.lo,np.ceil(2*np.pi*r/Q_.chord)))))
def bseg(bev,seg): return max(seg,(3 if bev>=.004 else 2 if bev>=.002 else 1) if Q_.fine else (2 if bev>=.02 else 1))
def smooth_line(p,k):
    """Catmull-Rom through the points"""
    if len(p)<3: return p
    q=np.concatenate([[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]]); out=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.arange(k)/k: out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[p[-1]])
def round_poly(p,r):
    """sharp corners of an outline become small arcs; returns ring(d) = the same outline moved inwards by d, point for point, and the most it can be moved"""
    n=len(p); e=np.roll(p,-1,0)-p; le=np.linalg.norm(e,axis=1); e=e/le[:,None]; h=np.roll(e,1,0) # sides before and after each corner
    turn=np.arctan2(h[:,0]*e[:,1]-h[:,1]*e[:,0],(h*e).sum(1)); tn=np.tan(np.clip(turn/2,-1.3,1.3)); en=np.stack([e[:,1],-e[:,0]],1); mit=en+np.roll(en,1,0); mit/=np.maximum((mit*en).sum(1,keepdims=True),.15)
    eat=tn+np.roll(tn,-1); most=min([.8*l/t for l,t in zip(le,eat) if t>.02],default=1e9) # a side gets shorter by eat*d
    sharp=np.abs(turn)>=np.radians(24); d0=np.minimum(r*np.abs(tn),.42*np.minimum(le,np.roll(le,1))); k=[max(1,int(np.ceil(abs(np.degrees(t))/(20 if Q_.fine else 34)))) for t in turn]
    def ring(d):
        out=[]; q=p-mit*d; l2=np.maximum(le-eat*d,0)
        for i in range(n):
            if not sharp[i]: out.append(q[i]); continue
            c=max(d0[i]-d*tn[i],.12*d0[i]) if tn[i]>0 else d0[i]-d*tn[i]; c=min(c,.45*min(l2[i],l2[i-1])); A=q[i]-h[i]*c; C=q[i]+e[i]*c
            for t in np.arange(k[i]+1)/k[i]: out.append((1-t)**2*A+2*t*(1-t)*q[i]+t*t*C)
        return np.array(out)
    return ring,most

# ---------- shape builder ----------
class B:
    """Accumulates triangles per material. Faces are CCW outward."""
    def __init__(s): s.m={}
    def add(s,mat,p,i,n=None,uv=None):
        p=np.asarray(p,float).reshape(-1,3); i=np.asarray(i).reshape(-1)
        n=smooth_normals(p.astype(np.float32),i) if n is None else np.asarray(n,float)
        if uv is None: uv=boxuv(p,n)
        L=s.m.setdefault(mat,[[],[],[],[],0]); L[0].append(p);L[1].append(n);L[2].append(uv);L[3].append(i+L[4]);L[4]+=len(p)
    def prims(s): return [Prim(k,np.concatenate(v[0]),np.concatenate(v[3]),np.concatenate(v[1]),np.concatenate(v[2])) for k,v in s.m.items()]
    def merge(s,o,M=None):
        for k,v in o.m.items():
            p=np.concatenate(v[0]);n=np.concatenate(v[1])
            if M is not None: p=p@M[:3,:3].T+M[:3,3]; n=n@np.linalg.inv(M[:3,:3]); n/=np.linalg.norm(n,axis=1,keepdims=True)
            s.add(k,p,np.concatenate(v[3]),n,np.concatenate(v[2]))
    def box(s,mat,c,size,bev=0.006,seg=1,M=None,div=None):
        """bevelled box; round normals on the bevel; div = max quad size on faces"""
        c=np.asarray(c,float); h=np.asarray(size,float)/2; b=min(bev,h.min()*0.99); seg=bseg(b,seg)
        P=[];N=[];I=[]; k=0
        def coords(hh):
            inner=hh-b
            n=max(1,int(np.ceil(2*inner/div))) if div else 1
            mid=np.linspace(-inner,inner,n+1)
            an=np.linspace(0,1,seg+1)[:-1]
            return mid,an
        for ax in range(3):
            u,v=(ax+1)%3,(ax+2)%3
            for sg in (-1,1):
                mu,_=coords(h[u]); mv,_=coords(h[v])
                # parametrise with bevel angle to 45deg on each side
                ang=np.linspace(np.pi/4,0,seg+1)[:-1]
                def axis(m):
                    lo=[(m[0],-a) for a in ang]; hi=[(m[-1],a) for a in ang[::-1]]
                    return lo+[(x,0.0) for x in m]+hi
                A=axis(mu);Bv=axis(mv)
                for (cu,au) in A:
                    for (cv,av) in Bv:
                        d=np.zeros(3); d[ax]=sg; d[u]=np.tan(au); d[v]=np.tan(av); d/=np.linalg.norm(d)
                        q=np.zeros(3); q[ax]=sg*(h[ax]-b); q[u]=cu; q[v]=cv
                        P.append(q+d*b); N.append(d)
                na,nb=len(A),len(Bv)
                for x in range(na-1):
                    for y in range(nb-1):
                        a=k+x*nb+y; e=a+nb
                        I+= [a,e,e+1,a,e+1,a+1] if sg>0 else [a,e+1,e,a,a+1,e+1]
                k+=na*nb
        P=np.array(P)+c;N=np.array(N)
        uv=boxuv(P,N,True,[na for na in ()])
        if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
        s.add(mat,P,np.array(I),N,uv); return s
    def lathe(s,mat,prof,c=(0,0,0),axis=1,n=20,M=None,smooth=35):
        """prof: [(r,h)] bottom->top, outward surface"""
        prof=np.asarray(prof,float); n=nseg(prof[:,0].max(),n); P=[];N=[];I=[];U=[];k=0
        d=np.diff(prof,axis=0); fn=np.stack([d[:,1],-d[:,0]],1); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(d,axis=1))])
        th=np.linspace(0,2*np.pi,n+1); cs,sn=np.cos(th),np.sin(th)
        for j in range(len(d)):
            na=nb=fn[j]
            if j>0 and np.dot(fn[j-1],fn[j])>np.cos(np.radians(smooth)): na=fn[j-1]+fn[j]
            if j<len(d)-1 and np.dot(fn[j+1],fn[j])>np.cos(np.radians(smooth)): nb=fn[j+1]+fn[j]
            for q,(r,h) in enumerate(prof[j:j+2]):
                m=[na,nb][q]; m=m/np.linalg.norm(m)
                P.append(np.stack([r*cs,np.full(n+1,h),-r*sn],1)); N.append(np.stack([m[0]*cs,np.full(n+1,m[1]),-m[0]*sn],1))
                U.append(np.stack([th/(2*np.pi)*max(0.05,prof[:,0].max())*6.28,np.full(n+1,L[j+q])],1))
            a=np.arange(n)+k; b=a+n+1
            I.append(np.stack([a,a+1,b+1,a,b+1,b],1).reshape(-1)); k+=2*(n+1)
        P=np.concatenate(P);N=np.concatenate(N)
        R={1:np.eye(3),0:np.array([[0,1,0],[-1,0,0],[0,0,1.]]),2:np.array([[1,0,0],[0,0,-1],[0,1,0.]])}[axis]
        P=P@R.T+np.asarray(c);N=N@R.T
        if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
        s.add(mat,P,np.concatenate(I),N,np.concatenate(U)); return s
    def cyl(s,mat,c,r,h,axis=1,n=16,bev=0.002,M=None):
        b=min(bev,r*.5,h*.4); k=(4 if b>=.0015 else 2) if Q_.fine else (3 if b>=.01 else 1); a=np.linspace(0,np.pi/2,k+1)
        lo=[(r-b+b*np.sin(t),-h/2+b-b*np.cos(t)) for t in a]; return s.lathe(mat,[(0,-h/2)]+lo+[(x,-y) for x,y in lo[::-1]]+[(0,h/2)],c,axis,n,M)
    def tube(s,mat,pts,r,n=8):
        pts=smooth_line(np.asarray(pts,float),5 if Q_.fine else 3); n=nseg(r,n); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
        up=np.eye(3)[np.argmin(np.abs(T).max(0))]; P=[];N=[];k=0
        th=np.linspace(0,2*np.pi,n+1)
        for p,t in zip(pts,T):
            a=np.cross(t,up);a/=np.linalg.norm(a);b=np.cross(a,t);d=np.outer(np.cos(th),a)+np.outer(np.sin(th),b)
            P.append(p+d*r);N.append(d)
        I=[]
        for j in range(len(pts)-1):
            a=np.arange(n)+j*(n+1);b=a+n+1; I.append(np.stack([a,b,b+1,a,b+1,a+1],1).reshape(-1))
        s.add(mat,np.concatenate(P),np.concatenate(I),np.concatenate(N)); return s
    def prism(s,mat,poly,z0,z1,bev=0.0015,M=None):
        """extrude a CCW polygon (x,y) along z; corners and edges are rounded with smooth normals; works for concave via earclip"""
        poly=np.asarray(poly,float); per=np.linalg.norm(np.roll(poly,-1,0)-poly,axis=1); poly=poly[per>1e-7]; ring,most=round_poly(poly,bev*1.3); bev=min(bev,max(most,bev*.2),(z1-z0)*.49); poly=ring(0); n=len(poly)
        e=np.roll(poly,-1,0)-poly; en=np.stack([e[:,1],-e[:,0]],1); en/=np.linalg.norm(en,axis=1,keepdims=True)+1e-12; pn=np.roll(en,1,0)
        soft=(en*pn).sum(1)>np.cos(np.radians(42)); av=en+pn; av/=np.linalg.norm(av,axis=1,keepdims=True)+1e-12
        k=(4 if bev>=.0025 else 3 if bev>=.0012 else 2 if bev>=.0008 else 1) if Q_.fine else 2; an=np.linspace(0,np.pi/2,k+1)
        rings=[(bev*(1-np.sin(t)),z0+bev*(1-np.cos(t)),np.sin(t),-np.cos(t)) for t in an]+[(bev*(1-np.sin(t)),z1-bev*(1-np.cos(t)),np.sin(t),np.cos(t)) for t in an[::-1]]
        A=np.where(soft[:,None],av,en); nx=np.roll(np.arange(n),-1); Bn=np.where(soft[nx][:,None],av[nx],en) # normals at the start and the end of every side
        def X(p,i,nn):
            p=np.asarray(p,float); u=boxuv(p,nn)
            if M is not None: p=p@M[:3,:3].T+M[:3,3]; nn=nn@M[:3,:3].T
            s.add(mat,p,np.asarray(i),nn,u)
        P=[];N=[]
        for ins,z,c,w in rings:
            q=ring(ins); P+=[np.column_stack([q,np.full(n,z)]),np.column_stack([q[nx],np.full(n,z)])]; N+=[np.column_stack([A*c,np.full(n,w)]),np.column_stack([Bn*c,np.full(n,w)])]
        a=np.arange(n); I=[]
        for r_ in range(len(rings)-1): o=2*n*r_; I.append(np.stack([o+a,o+n+a,o+3*n+a,o+a,o+3*n+a,o+2*n+a],1).reshape(-1))
        X(np.concatenate(P),np.concatenate(I),np.concatenate(N))
        ins=ring(bev); tri=earclip(ins); t=ins[tri]; ar=lambda q:((q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()/2)
        got=abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0])).sum()/2
        if abs(got-ar(ins))>.03*ar(ins)+1e-9: print('cap does not fit',mat,round(got/ar(ins),3),n)
        X(np.column_stack([ins,np.full(n,z1)]),tri.reshape(-1),np.tile([0,0,1.],(n,1)))
        X(np.column_stack([ins,np.full(n,z0)]),tri[:,::-1].reshape(-1),np.tile([0,0,-1.],(n,1))); return s

def boxuv(P,N,*_):
    P=np.asarray(P,float);N=np.asarray(N,float);a=np.argmax(np.abs(N)-np.array([0,1e-6,2e-6]),1); uv=np.empty((len(P),2))
    for ax,(u,v,su) in {0:(2,1,-1),1:(0,2,1),2:(0,1,1)}.items():
        m=a==ax; uv[m,0]=P[m,u]*su*np.where(N[m,ax]<0,-1,1) if ax!=1 else P[m,u]; uv[m,1]=-P[m,v] if ax!=1 else P[m,v]
    return uv

def earclip(p):
    """ears first where they are plain; tiny folds from the rounding are cut off instead of stopping the whole face"""
    p=np.asarray(p,float); idx=list(range(len(p))); out=[]
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(idx)>3:
        best=None; low=(1e9,0)
        for k in range(len(idx)):
            a,b,c=idx[k-1],idx[k],idx[(k+1)%len(idx)]; t=cr(p[a],p[b],p[c])
            if abs(t)<low[0]: low=(abs(t),k)
            if t<=1e-13: continue
            q=p[[x for x in idx if x not in(a,b,c)]]; e=1e-11
            f=lambda u,v:(v[0]-u[0])*(q[:,1]-u[1])-(v[1]-u[1])*(q[:,0]-u[0])
            if len(q) and ((f(p[a],p[b])>e)&(f(p[b],p[c])>e)&(f(p[c],p[a])>e)).any(): continue
            w=t/max(((p[a]-p[c])**2).sum(),1e-12) # the fattest ear
            if best is None or w>best[0]: best=(w,k)
        k=best[1] if best else low[1]; a,b,c=idx[k-1],idx[k],idx[(k+1)%len(idx)]
        if best: out.append((a,b,c))
        idx.pop(k)
    out.append(tuple(idx)); return np.array(out)

def T(t=(0,0,0),r=(0,0,0),s=1.0):
    rx,ry,rz=np.radians(r); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    M=np.eye(4);M[:3,:3]=R*s;M[:3,3]=t;return M
