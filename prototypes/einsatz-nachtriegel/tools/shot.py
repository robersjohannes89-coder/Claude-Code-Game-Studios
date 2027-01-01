# PROTOTYPE - NOT FOR PRODUCTION
"""What bullets and eyes meet. Solids are upright boxes; round, leaning or turned things do not fill them, so shots died in clear air.
For every box: send lines through it and see how many would pass the visible model. Where that is more than a few, the box
counts only for legs, and the triangles of the model take its place for bullets and sight.
usage: shot.py level...   ->  assets/level/<level>_shot.json {"loose": [box numbers], "wall"/"soft": {"n": triangles per tile of 12 m, "d": base64 gzip float32, 9 per triangle}}"""
import sys,os,json,struct,base64,gzip
import numpy as np
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','level','')
SOFT=('leaf','needle','grass','field','glass','flora','curtain','vorhang','shade','scheibe','glow','hedge','laub','gras','wasser')  # no bullet stops here
GROUND=('boden','ground','gravel','gehweg','floor_paint')
def glb(f):
    b=open(R+f,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+l]); B=b[28+l:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; t={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]
        o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); w=n*np.dtype(t).itemsize
        if st and st!=w: return np.ndarray((a['count'],n),t,B,o,(st,np.dtype(t).itemsize)).copy()
        return np.frombuffer(B,t,a['count']*n,o).reshape(-1,n)
    for m in J['meshes']:
        for p in m['primitives']:
            yield (J['materials'][p['material']].get('name','') if 'material' in p else '').lower(), acc(p['attributes']['POSITION'])[acc(p['indices']).ravel().astype(int)].reshape(-1,3,3).astype(np.float64)
def scene(n):
    T=[];G=[]
    for m,t in glb(n+'.glb'): (G if any(k in m for k in GROUND) else T).append(t) if not any(k in m for k in SOFT) else None
    f=R+n+'_inst.json'
    if os.path.exists(f):
        J=json.load(open(f))
        for k,d in J['kinds'].items():
            if d.get('thin') or k in('draht','fern','gitter') or k not in J['items']: continue
            t=[t for m,t in glb(d['low'] if k in('sack','brocken') else d['glb']) if not any(s in m for s in SOFT)]
            if not t: continue
            t=np.concatenate(t); a=np.frombuffer(base64.b64decode(J['items'][k]),np.float32).reshape(-1,9)
            for x,y,z,r,s in a[:,:5]:
                c,q=np.cos(r)*s,np.sin(r)*s; T.append(t@np.array([[c,0,-q],[0,s,0],[q,0,c]])+[x,y,z])
    return np.concatenate(T),np.concatenate(G) if G else np.zeros((0,3,3))
rnd=np.random.default_rng(5)
def lines(lo,hi,n=90):
    """level-ish lines through the box, as shots go, entering anywhere on its outline"""
    a=rnd.uniform(0,2*np.pi,n); e=rnd.uniform(-.18,.18,n); d=np.stack([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)],1); p=rnd.uniform(lo,hi,(n,3))
    with np.errstate(divide='ignore',invalid='ignore'): u=(lo-p)/d; v=(hi-p)/d
    return p,d,np.minimum(u,v).max(1),np.maximum(u,v).min(1)
def passes(p,d,t0,t1,T):
    if len(T)==0: return np.ones(len(p),bool)
    a=T[:,0]; e1=T[:,1]-a; e2=T[:,2]-a; out=np.ones(len(p),bool)
    for i in range(len(p)):
        h=np.cross(d[i],e2); det=(e1*h).sum(1); ok=np.abs(det)>1e-12; f=np.where(ok,1/np.where(ok,det,1),0); s=p[i]-a; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@d[i]); t=f*(e2*q).sum(1)
        if (ok&(u>=0)&(v>=0)&(u+v<=1)&(t>t0[i]-.03)&(t<t1[i]+.03)).any(): out[i]=False
    return out
def main(n):
    J=json.load(open(R+n+'.json')); S=J['solids']; T,G=scene(n); lo=T.min(1); hi=T.max(1); loose=[]; take={'wall':set(),'soft':set()}; rep=[]; gone=[]
    order=np.argsort(lo[:,0]); slo=lo[order]; wide=(hi[:,0]-lo[:,0]).max()
    for i,s in enumerate(S):
        if s[6]=='glass': continue
        a=np.array(s[:3]); b=np.array(s[3:6]); m=.04
        k=order[np.searchsorted(slo[:,0],a[0]-m-wide):np.searchsorted(slo[:,0],b[0]+m)]; k=k[((hi[k]>=a-m)&(lo[k]<=b+m)).all(1)]
        if len(k)==0: gone.append((i,s)); continue
        r=passes(*lines(a,b),T[k]).mean(); rep.append(r)
        if r>.06:
            if r>.97: gone.append((i,s)); continue
            loose.append(i); take[s[6]].update(k.tolist())
    take['soft']-=take['wall']; out={'loose':loose}
    for c,k in take.items():
        g=.03 if c=='wall' else .04; t=T[sorted(k)]; q=np.round(t/g).astype(np.int32); flat=(q[:,0]==q[:,1]).all(1)|(q[:,1]==q[:,2]).all(1)|(q[:,0]==q[:,2]).all(1); q=q[~flat] # points fall on a grid, what vanishes there is not missed
        o=np.sort(q.view([('',np.int32)]*3).reshape(-1,3),axis=1); q=q[np.unique(o,axis=0,return_index=True)[1]] if len(q) else q
        tile=(q[:,0,0]*g//12).astype(int)*1000+(q[:,0,2]*g//12).astype(int); w=np.argsort(tile,kind='stable'); q=q[w]; n_=np.unique(tile,return_counts=True)[1]
        out[c]={'n':n_.tolist(),'size':int(len(q)*36),'d':base64.b64encode(gzip.compress((q*g).astype(np.float32).tobytes(),9,mtime=0)).decode()}; print(n,c,'triangles',len(q),'of',len(t))
    json.dump(out,open(R+n+'_shot.json','w'),separators=(',',':'))
    print(n,'boxes',len(S),'loose',len(loose),'mean share of clear air',round(float(np.mean(rep)),3),'nothing visible in',len(gone),[ [round(v,1) for v in g[1][:6]] for g in gone[:6]], os.path.getsize(R+n+'_shot.json')//1024,'KB')
for n in sys.argv[1:]: main(n)
