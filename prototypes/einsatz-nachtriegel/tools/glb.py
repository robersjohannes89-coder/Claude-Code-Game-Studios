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

def write_glb(path, meshes, skeleton=None):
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
        for i,n in enumerate(skeleton["names"]):
            t=H[i]-(H[P[i]] if P[i]>=0 else 0)
            nodes.append({"name":n,"translation":[float(x) for x in t]})
        for i,p in enumerate(P):
            if p>=0: nodes[base+p].setdefault("children",[]).append(base+i)
            else: roots.append(base+i)
        ibm=np.tile(np.eye(4,dtype=np.float32),(len(P),1,1)); ibm[:,3,:3]=-H
        skin=[{"joints":[base+i for i in range(len(P))],"inverseBindMatrices":acc(ibm.reshape(-1,16),5126,"MAT4")}]
    for name,prims in meshes.items():
        pj=[]
        for p in prims:
            if p.mat not in matid: matid[p.mat]=len(mats); mats.append({"name":p.mat,"pbrMetallicRoughness":{}})
            at={"POSITION":acc(p.pos,5126,"VEC3",34962,True),"NORMAL":acc(p.nrm.astype(np.float32),5126,"VEC3",34962),
                "TEXCOORD_0":acc(p.uv.astype(np.float32),5126,"VEC2",34962),
                "TANGENT":acc(tangents(p.pos,p.nrm,p.uv,p.idx),5126,"VEC4",34962)}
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
        c=np.asarray(c,float); h=np.asarray(size,float)/2; b=min(bev,h.min()*0.99)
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
        prof=np.asarray(prof,float); P=[];N=[];I=[];U=[];k=0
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
        b=min(bev,r*.5,h*.4); return s.lathe(mat,[(0,-h/2),(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2),(0,h/2)],c,axis,n,M)
    def tube(s,mat,pts,r,n=8):
        pts=np.asarray(pts,float); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)
        up=np.array([0,1,0.]) if abs(T[0][1])<.9 else np.array([1,0,0.]); P=[];N=[];k=0
        th=np.linspace(0,2*np.pi,n+1)
        for p,t in zip(pts,T):
            a=np.cross(t,up);a/=np.linalg.norm(a);b=np.cross(a,t);d=np.outer(np.cos(th),a)+np.outer(np.sin(th),b)
            P.append(p+d*r);N.append(d)
        I=[]
        for j in range(len(pts)-1):
            a=np.arange(n)+j*(n+1);b=a+n+1; I.append(np.stack([a,b+1,b,a,a+1,b+1],1).reshape(-1))
        s.add(mat,np.concatenate(P),np.concatenate(I),np.concatenate(N)); return s
    def prism(s,mat,poly,z0,z1,bev=0.0015,M=None):
        """extrude a CCW polygon (x,y) along z with a small chamfer; works for concave via earclip"""
        poly=np.asarray(poly,float); n=len(poly)
        e=np.roll(poly,-1,0)-poly; en=np.stack([e[:,1],-e[:,0]],1); en/=np.linalg.norm(en,axis=1,keepdims=True)
        vn=en+np.roll(en,1,0); vn/=np.maximum((vn*np.roll(en,1,0)).sum(1,keepdims=True),0.3)
        ins=poly-vn*bev; tri=earclip(ins)
        def ring(a,za,b,zb,sgn):
            for j in range(n):
                k=(j+1)%n; q=np.array([[*a[j],za],[*a[k],za],[*b[k],zb],[*b[j],zb]])
                fn=np.cross(q[1]-q[0],q[2]-q[0]);fn/=np.linalg.norm(fn)+1e-12
                X(q,[0,1,2,0,2,3],np.tile(fn,(4,1)))
        def X(p,i,nn):
            p=np.asarray(p,float); u=boxuv(p,nn)
            if M is not None: p=p@M[:3,:3].T+M[:3,3]; nn=nn@M[:3,:3].T
            s.add(mat,p,np.array(i),nn,u)
        ring(poly,z0+bev,poly,z1-bev,1); ring(ins,z0,poly,z0+bev,1); ring(poly,z1-bev,ins,z1,1)
        X(np.column_stack([ins,np.full(n,z1)]),tri.reshape(-1),np.tile([0,0,1.],(n,1)))
        X(np.column_stack([ins,np.full(n,z0)]),tri[:,::-1].reshape(-1),np.tile([0,0,-1.],(n,1))); return s

def boxuv(P,N,*_):
    P=np.asarray(P,float);N=np.asarray(N,float);a=np.argmax(np.abs(N)-np.array([0,1e-6,2e-6]),1); uv=np.empty((len(P),2))
    for ax,(u,v,su) in {0:(2,1,-1),1:(0,2,1),2:(0,1,1)}.items():
        m=a==ax; uv[m,0]=P[m,u]*su*np.where(N[m,ax]<0,-1,1) if ax!=1 else P[m,u]; uv[m,1]=-P[m,v] if ax!=1 else P[m,v]
    return uv

def earclip(p):
    idx=list(range(len(p)));out=[]
    cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    g=0
    while len(idx)>3 and g<9999:
        for k in range(len(idx)):
            a,b,c=idx[k-1],idx[k],idx[(k+1)%len(idx)]
            if cr(p[a],p[b],p[c])<=1e-12: continue
            if any(cr(p[a],p[b],p[q])>=0 and cr(p[b],p[c],p[q])>=0 and cr(p[c],p[a],p[q])>=0 for q in idx if q not in(a,b,c)): continue
            out.append((a,b,c)); idx.pop(k); break
        else: break
        g+=1
    out.append(tuple(idx[:3])); return np.array(out)

def T(t=(0,0,0),r=(0,0,0),s=1.0):
    rx,ry,rz=np.radians(r); cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz)
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    M=np.eye(4);M[:3,:3]=R*s;M[:3,3]=t;return M
