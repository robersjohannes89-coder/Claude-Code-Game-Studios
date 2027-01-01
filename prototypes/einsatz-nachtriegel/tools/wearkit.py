# PROTOTYPE - NOT FOR PRODUCTION
"""Things worn on a body: bands, pads and shells that follow a mesh, unwrapped into one painted picture. Used by soldiers.py.
Metres, the figure looks along +z, y up. A chart is a flat piece in metres; pack() places all charts in one square picture."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d, distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree, ConvexHull
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from glb import *

def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Mesh:
    """triangles that can be hit by rays"""
    def __init__(s,v,f): s.v=np.asarray(v,np.float32); s.f=np.asarray(f).reshape(-1,3); s.s=rtcore_scene.EmbreeScene(); s.k=TriangleMesh(s.s,s.v[s.f])
    def hit(s,o,d,far=9.):
        r=s.s.run(np.asarray(o,np.float32),np.asarray(d,np.float32),dists=np.full(len(o),far,np.float32),output=True); t=r['tfar'].astype(float); t[r['primID']<0]=np.nan; return t
def scan(m,c,e1,e2,ph,reach=.7,hull=True,sm=0.):
    """distance of the surface from c in the directions cos(ph)e1+sin(ph)e2, seen from outside; hull: cloth spans hollows"""
    c=np.asarray(c,float); d=np.outer(np.cos(ph),e1)+np.outer(np.sin(ph),e2); t=reach-m.hit(c+d*reach,-d,reach)
    ok=~np.isnan(t)
    if not ok.any(): raise ValueError('nothing there')
    t=np.interp(np.arange(len(t)),np.flatnonzero(ok),t[ok])
    if hull:
        p=np.stack([np.cos(ph)*t,np.sin(ph)*t],1); h=ConvexHull(p); n,o=h.equations[:,:2],h.equations[:,2]; q=n@np.stack([np.cos(ph),np.sin(ph)]); q=np.where(q>1e-6,-o[:,None]/np.maximum(q,1e-6),1e9); full=np.ptp(ph)>np.pi*1.5; r=q.min(0); t=np.maximum(t,r) if full else np.where((q.min(0)<t*1.25),np.maximum(t,r),t)
    if sm: t=gaussian_filter1d(t,sm,mode='wrap' if np.ptp(ph)>6.2 else 'nearest')
    return t,d

class Chart:
    def __init__(s,paint,w,h,dens=1.): s.paint=paint; s.w=w; s.h=h; s.dens=dens; s.rect=None
class Kit:
    """collects geometry with chart coordinates and weights"""
    def __init__(s): s.P=[];s.I=[];s.C=[];s.K=[];s.W=[];s.charts=[];s.n=0;s.N=[]
    def add(s,p,i,c,chart,w,flip=False):
        i=np.asarray(i).reshape(-1,3); i=i[:,::-1] if flip else i
        s.P.append(np.asarray(p,float)); s.I.append(i+s.n); s.C.append(np.asarray(c,float)); s.W.append(np.asarray(w,float)); s.n+=len(p)
        if chart not in s.charts: s.charts.append(chart)
        s.K.append(np.full(len(p),s.charts.index(chart)))
    def grid(s,rows,U,V,paint,w,dens=1.,chart=None,close=False):
        """rows: (m,n,3) points, U (n) and V (m) in metres; outside is cross(du,dv)"""
        rows=np.asarray(rows,float); m,n=rows.shape[:2]; a=(np.arange(m-1)[:,None]*n+np.arange(n-1)).reshape(-1); i=np.concatenate([np.stack([a,a+1,a+n+1],1),np.stack([a,a+n+1,a+n],1)])
        U=np.asarray(U,float); V=np.asarray(V,float); U0,V0=U.min(),V.min(); c=np.stack(np.broadcast_arrays((U-U0)[None,:] if U.ndim==1 else U-U0,(V-V0)[:,None] if V.ndim==1 else V-V0),-1).reshape(-1,2)
        ch=chart or Chart(paint,np.ptp(U),np.ptp(V),dens); s.add(rows.reshape(-1,3),i,c,ch,w(rows.reshape(-1,3)) if callable(w) else np.tile(w,(m*n,1))); return ch
    def band(s,m,c,e1,e2,ph,wid,th,paint,w,hull=True,sm=1.,lift=0.,dens=1.,prof=None,rows=None,chart=None,sink=.004):
        """a strap around c in the plane e1,e2 (outside to the viewer: along grows with ph); prof: [(across, height)]"""
        e1=unit(np.asarray(e1,float)); e2=unit(np.asarray(e2,float)); ax=np.cross(e1,e2); c=np.asarray(c,float)
        prof=prof or [(-wid/2,-sink),(-wid/2+.0008,th*.75),(-wid/2+.003,th),(wid/2-.003,th),(wid/2-.0008,th*.75),(wid/2,-sink)]
        ts=np.linspace(-wid/2,wid/2,5); T_=[scan(m,c+ax*t,e1,e2,ph,hull=hull,sm=sm)[0] for t in ts]; d=np.outer(np.cos(ph),e1)+np.outer(np.sin(ph),e2); T_=np.array(T_)
        R=[];V=[];acc=0;last=None
        for t,h in prof:
            r=np.array([np.interp(t,ts,T_[:,k]) for k in range(len(ph))]); p=c+ax*t+d*(r+h+(lift if np.isscalar(lift) else lift))[:,None]; R.append(p)
        R=np.array(R); mid=R[len(R)//2]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(mid,axis=0),axis=1))]); V=[t+(-1 if h<0 and t<0 else 1 if h<0 else 0)*.004 for t,h in prof]
        return s.grid(R[::1],L,np.array(V),paint,w,dens,chart)
    def pad(s,out,rings,place,paint,w,inner=(.62,.28),dome=0.,dens=1.,chart=None,both=False):
        """a padded piece: out = outline (n,2) counter-clockwise seen from outside; rings = [(inset, height)] from the base to the front face"""
        o=np.asarray(out,float); n=len(o); e=np.roll(o,-1,0)-o; en=unit(np.stack([e[:,1],-e[:,0]],1)); nn=unit(en+np.roll(en,1,0)); D=max(h for _,h in rings); c0=(o.max(0)+o.min(0))/2
        P=[];H=[];C=[]
        for ins,h in rings: P.append(o-nn*ins); H.append(np.full(n,h)); C.append(o-nn*ins+nn*(D-h))
        top=P[-1]
        for k in inner: q=c0+(top-c0)*k; P.append(q); H.append(np.full(n,D+dome*(1-k*k))); C.append(q)
        P.append(c0[None]); H.append(np.array([D+dome])); C.append(c0[None]); m=len(rings)+len(inner); I=[]; a=np.arange(n); b=(a+1)%n
        for r in range(m-1): I+=[np.stack([r*n+a,r*n+b,(r+1)*n+b],1),np.stack([r*n+a,(r+1)*n+b,(r+1)*n+a],1)]
        I.append(np.stack([(m-1)*n+a,(m-1)*n+b,np.full(n,m*n)],1)); P=np.concatenate(P);H=np.concatenate(H);C=np.concatenate(C)
        q,nr=place(P[:,0],P[:,1]); pt=q+nr*H[:,None]; lo=C.min(0); ch=chart or Chart(paint,*(C.max(0)-lo),dens); ch.org=lo if chart is None else ch.org; ch.box=(o.min(0),o.max(0))
        s.add(pt,np.concatenate(I),C-ch.org,ch,w(pt) if callable(w) else np.tile(w,(len(pt),1))); return ch
    def rod(s,pts,r,paint,w,n=8,dens=1.,chart=None,caps=True):
        pts=np.asarray(pts,float); r=np.broadcast_to(r,len(pts)); T_=unit(np.gradient(pts,axis=0)); up=np.eye(3)[np.argmin(np.abs(T_).max(0))]; th=np.linspace(0,2*np.pi,n+1); R=[]
        for p,t,q in zip(pts,T_,r): a=unit(np.cross(t,up)); b=np.cross(t,a); R.append(p+(np.outer(np.cos(th),a)+np.outer(np.sin(th),b))*q)
        if caps: R=[np.tile(pts[0],(n+1,1))]+R+[np.tile(pts[-1],(n+1,1))]; pts=np.concatenate([pts[:1],pts,pts[-1:]]); r=np.concatenate([[0],r,[0]])
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1)+np.abs(np.diff(r)))]); return s.grid(R,th*np.max(r),L,paint,w,dens,chart)
    def pack(s,size,pad=5):
        """biggest common scale that fits; shelves by height"""
        def place(k):
            x=y=sh=0; R={}
            for c in sorted(s.charts,key=lambda c:-c.h*c.dens):
                w,h=int(np.ceil(c.w*k*c.dens))+2*pad,int(np.ceil(c.h*k*c.dens))+2*pad
                if w>size: return None
                if x+w>size: x=0; y+=sh; sh=0
                if y+h>size: return None
                R[id(c)]=(x+pad,y+pad,k*c.dens,w,h); x+=w; sh=max(sh,h)
            return R
        lo,hi=50.,4000.
        for _ in range(24): m=(lo+hi)/2; lo,hi=(m,hi) if place(m) else (lo,m)
        for c in s.charts: c.rect=place(lo)[id(c)]
        K=np.concatenate(s.K); C=np.concatenate(s.C); o=np.array([[c.rect[0],c.rect[1]] for c in s.charts],float)[K]; k=np.array([c.rect[2] for c in s.charts])[K]; h=np.array([c.h for c in s.charts])[K]
        s.uv=np.stack([o[:,0]+C[:,0]*k,o[:,1]+(h-C[:,1])*k],1)/size; s.size=size; s.scale=lo; return lo
    def arrays(s): return np.concatenate(s.P),np.concatenate(s.I),s.uv,np.concatenate(s.W)

def raster(p,uvw,f,size,extra=None,fuv=None):
    """uv triangles -> per texel 3d place and normal; f: (n,3) corners in p, fuv: corners in uvw"""
    fuv=f if fuv is None else fuv; n=np.asarray(smooth_normals(p.astype(np.float32),f.reshape(-1)),float); A=np.full((size,size,6),np.nan,np.float32); q=uvw*size-.5
    for t,u in zip(f,fuv):
        a,b,c=q[u]; x0,y0=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)-.6).astype(int),0); x1,y1=np.minimum(np.ceil(np.maximum(np.maximum(a,b),c)+.6).astype(int),size-1)
        if x1<x0 or y1<y0: continue
        d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; w0=1-w1-w2; tol=-.6*(1/np.sqrt(abs(d))); m=(w0>=tol)&(w1>=tol)&(w2>=tol)
        if not m.any(): continue
        w=np.stack([w0,w1,w2],-1)[m]; A[Y[m],X[m]]=np.concatenate([w@p[t],w@n[t]],1)
    return A
def spread(img,ok):
    """colours run out over the edges so that small pictures do not show a rim"""
    i=distance_transform_edt(~ok,return_distances=False,return_indices=True); return img[i[0],i[1]]
def occl(A,scene,rad=.12,ns=40,seed=0):
    ok=~np.isnan(A[...,0]); O=A[ok][:,:3].astype(float); N=unit(A[ok][:,3:].astype(float)); r=np.random.RandomState(seed); a=np.zeros(len(O)); O=(O+N*.0025).astype(np.float32)
    for k in range(ns): d=unit(unit(r.randn(len(O),3))+N*1.02).astype(np.float32); a+=scene.s.run(O,d,dists=np.full(len(O),rad,np.float32),query='OCCLUDED')<0
    out=np.ones(A.shape[:2]); out[ok]=a/ns; w=gaussian_filter(ok*1.,1.2); return np.where(ok,gaussian_filter(np.where(ok,out,0),1.2)/np.maximum(w,1e-6),1)
def nrm(h,px,k=1.):
    """height in metres, px = texels per metre -> tangent space normal, green up"""
    gy,gx=np.gradient(h*px); n=np.stack([-gx*k,gy*k,np.ones_like(h)],-1); return unit(n)

class Noise:
    """smooth random fields in space, each value about -1..1"""
    def __init__(s,seed=0,n=64):
        r=np.random.RandomState(seed); s.v=[gaussian_filter(r.randn(n,n,n),1.0,mode='wrap') for _ in range(4)]; s.v=[a/a.std() for a in s.v]; s.n=n
    def __call__(s,p,size,k=0,octaves=1,squash=(1,1,1)):
        out=0; amp=1; tot=0
        for o in range(octaves): q=(p/np.asarray(squash))/size*2.2*2**o+7.3*k+3.1*o; out=out+amp*map_coordinates(s.v[(k+o)%4],np.moveaxis(q,-1,0),order=1,mode='grid-wrap'); tot+=amp*amp; amp*=.55
        return out/np.sqrt(tot)
def camo(p,pal,N,size=.16,soft=.10):
    """blotches with ragged rims in four tones, never the same in two places; pal: base, large, middle, small"""
    warp=np.stack([N(p,.045,k,2) for k in range(3)],-1)*.011; q=p+warp; j=N(p,.012,3)*.10; col=np.broadcast_to(np.array(pal[0]),p.shape[:-1]+(3,)).copy()
    for c,k,sz,th,sq in((pal[1],0,size,.30,(1.25,.85,1.25)),(pal[2],1,size*.72,.75,(1.3,.8,1.3)),(pal[3],2,size*.42,1.22,(1.4,.75,1.4))):
        m=sst(th-soft,th+soft,N(q,sz,k,2,sq)+j); col=col*(1-m[...,None])+np.array(c)*m[...,None]
    return col
