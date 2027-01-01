# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/front.py: ground, far land, places for people, light, files.
SPAN=(-150,350,-190,430)
for a,b in(((X0-.5,-6,Z0),(X0+.4,12,Z1)),((X1-.4,-6,Z0),(X1+.5,12,Z1)),((X0,-6,Z0-.5),(X1,12,Z0+.5)),((X0,-6,Z1-.5),(X1,12,Z1+.5))): solid(a,b)
_w=open(HERE+'/glb.py').read(); _w=_w[_w.index('def write_glb('):_w.index('# ---------- how fine')] # smaller files: normals in bytes, light places in shorts
_w=_w.replace('acc(p.nrm.astype(np.float32),5126,"VEC3",34962)','acc(np.c_[np.round(np.nan_to_num(p.nrm)*32767),np.zeros(len(p.nrm))].astype(np.int16),5122,"VEC3",34962,norm=True)').replace('acc(np.asarray(p.uv2,np.float32),5126,"VEC2",34962)','acc(np.round(np.asarray(p.uv2)*65535).astype(np.uint16),5123,"VEC2",34962,norm=True)').replace('acc(p.idx,5125,"SCALAR",34963)','acc(p.idx.astype(np.uint16) if len(p.pos)<65536 else p.idx,5123 if len(p.pos)<65536 else 5125,"SCALAR",34963)').replace('                "TEXCOORD_0":acc(p.uv.astype(np.float32),5126,"VEC2",34962)}','                **({} if p.mat=="V_weit" else {"TEXCOORD_0":acc(p.uv.astype(np.float32),5126,"VEC2",34962)})}').replace('        if target: v["target"]=target','        if target: v["target"]=target\n        if ct==5122: v["byteStride"]=8'); exec(_w)
def schmelzen():
    """boxes that form one box become one"""
    S=[list(s) for s in SOLID]
    for _ in range(3):
        n=len(S)
        for ax in(1,0,2):
            o=[k for k in range(6) if k%3!=ax]; D={}
            for s in S: D.setdefault((s[6],*[s[k] for k in o]),[]).append(s)
            S=[]
            for L in D.values():
                L.sort(key=lambda s:s[ax]); c=L[0]
                for s in L[1:]:
                    if s[ax]<=c[ax+3]+.011: c[ax+3]=max(c[ax+3],s[ax+3])
                    else: S.append(c); c=s
                S.append(c)
        if len(S)==n: break
    print('solids',len(SOLID),'->',len(S)); SOLID[:]=S
schmelzen()
GC={} # weights of the ground, per piece of V: material -> list of (first vertex, weights)
def boden(P_,q,w,n=None):
    q=np.asarray(q).reshape(-1); u,inv=np.unique(q,return_inverse=True); at=V.m['boden'][4] if 'boden' in V.m else 0; nn=smooth_normals(P_.astype(np.float32),q) if n is None else n; V.add('boden',P_[u],inv.reshape(-1),nn[u],P_[u][:,[0,2]]); GC[at]=w[u]
def flaeche(x0,z0,x1,z1,st,keep):
    xs=np.arange(x0,x1+st/2,st); zs=np.arange(z0,z1+st/2,st); GX,GZ=np.meshgrid(xs,zs); X,Z=GX.reshape(-1),GZ.reshape(-1); P_=np.stack([X,sicht(X,Z),Z],1); w=len(xs); i=(np.arange(len(zs)-1)[:,None]*w+np.arange(w-1)).reshape(-1); cx,cz=X[i]+st/2,Z[i]+st/2
    ok=keep(cx,cz); i=i[ok]; h=P_[:,1]; a=np.abs(h[i]-h[i+w+1])<np.abs(h[i+1]-h[i+w]); q=np.where(a[:,None],np.stack([i,i+w,i+w+1,i,i+w+1,i+1],1),np.stack([i,i+w,i+1,i+1,i+w,i+w+1],1)); return P_,q,cx[ok],cz[ok]
inh=lambda x,z:np.any([(x-h[0]>.49)&(h[2]-x>.49)&(z-h[1]>.49)&(h[3]-z>.49) for h in HOUSES],0)
trc=lambda x,z:CELLS[np.clip(np.floor(z).astype(int)-Z0,0,NZ-2),np.clip(np.floor(x).astype(int)-X0,0,NX-2)]
P_,q,cx,cz=flaeche(X0,Z0,X1,Z1,1.,lambda x,z:~inh(x,z)&~trc(x,z)); bl=belag(cx,cz); bl=np.where(cz>139,'',bl)
boden(P_,q[bl==''],anteil(P_[:,0],P_[:,2]))
for m in('strasse','gehweg','pflaster'): f=q[bl==m]; u,inv=np.unique(f,return_inverse=True); V.add(m,P_[u]+[0,.03 if m!='strasse' else 0,0],inv.reshape(-1),np.tile([0,1.,0],(len(u),1)),P_[u][:,[0,2]])
P_,q,cx,cz=flaeche(X0,139,X1,163,.25,trc); boden(P_,q,anteil(P_[:,0],P_[:,2]))
# ---------- the land around ----------
def fern_h(x,z):
    x,z=np.asarray(x,float),np.asarray(z,float); xf,zf=np.clip(x,X0,X1),np.clip(z,Z0,Z1); d=np.hypot(x-xf,z-zf); k=ss(0,35,d); wd=ss(195,225,z)
    return hat(xf,zf)*(1-k)+k*(wd*(noise2(x,z,48,111)*11+1)+(1-wd)*(noise2(x,z,60,112)*3-1.2))+ss(40,170,d)*(10+noise2(x,z,70,113)*16)*(.35+.65*wd+.4*ss(20,-120,z))
S_=6; fx=np.concatenate([np.arange(X0-S_*24,X0,S_),np.arange(X0,X1,5.),np.arange(X1,X1+S_*25,S_)]); fz=np.concatenate([np.arange(Z0-S_*30,Z0,S_),np.arange(Z0,Z1,5.),np.arange(Z1,Z1+S_*18,S_)]); GX,GZ=np.meshgrid(fx,fz); X,Z=GX.reshape(-1),GZ.reshape(-1); P_=np.stack([X,fern_h(X,Z),Z],1); w=len(fx); i=(np.arange(len(fz)-1)[:,None]*w+np.arange(w-1)).reshape(-1); c=(P_[i]+P_[i+w+1])/2; i=i[~((c[:,0]>X0)&(c[:,0]<X1)&(c[:,2]>Z0)&(c[:,2]<Z1))]; q=np.stack([i,i+w,i+w+1,i,i+w+1,i+1],1); wd=ss(195,212,Z); n_=noise2(X,Z,20,114); boden(P_,q,np.stack([wd,(1-wd)*n_**.5,(1-wd)*(1-n_**.5),0*X],1))
for a,b,n_ in(((X0,Z0),(X0,Z1),(-1,0)),((X1,Z0),(X1,Z1),(1,0)),((X0,Z0),(X1,Z0),(0,-1)),((X0,Z1),(X1,Z1),(0,1))): # closes the seam between fine and coarse
    L=int(np.hypot(b[0]-a[0],b[1]-a[1])); t=np.linspace(0,1,L*2+1); s=np.stack([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t],1); h=hat(s[:,0],s[:,1]); A_=np.stack([s[:,0],h+.01,s[:,1]],1); C=A_+[n_[0]*.8,-.9,n_[1]*.8]; k=np.arange(len(t)-1); m=len(t); I=np.stack([k,k+1,k+m+1,k,k+m+1,k+m],1); PP=np.concatenate([A_,C]); I=I if np.cross(PP[1]-PP[0],PP[m]-PP[0])[1]>0 else I[:,::-1]; boden(PP,I,anteil(PP[:,0],np.clip(PP[:,2],Z0,Z1)),np.tile([0,1.,0],(2*m,1)))
def randbaum():
    n=[0,0]; pts=[]
    for _ in range(26000):
        x,z=rnd.uniform(X0-95,X1+95),rnd.uniform(-150,Z1+80); d=np.hypot(max(X0-x,0,x-X1),max(Z0-z,0,z-Z1))
        if d<1.2: continue
        wood=z>206+noise2(x,z,20,121)*12-6 or (noise2(x,z,38,122)>.56 and d>9) or d>62
        if not wood: continue
        if not platz(x,z,3.0+min(d,60)*.045): continue
        y=float(fern_h(x,z))-.1
        if d<13 and z>200: k=['fichte1','fichte2','fichte1','buche1','birke','fichte3'][rnd.randint(6)]; item(k,x,z,None,rnd.uniform(.8,1.15),y); n[0]+=1
        else: item('fern',x,z,None,rnd.uniform(.75,1.35),y); n[1]+=1
        if d<7 and rnd.rand()<.8 and z>200: item('hasel' if rnd.rand()<.5 else 'jungf',x+rnd.uniform(-1.5,1.5),z+rnd.uniform(-1.5,1.5),None,rnd.uniform(.9,1.3),y+.05)
    print('trees around',n)
randbaum()
def randhaus(): # roofs of the rest of the town
    n=0; r=np.random.RandomState(77); L=[]
    for _ in range(4000):
        x,z=r.uniform(-75,270),r.uniform(-90,136); d=max(X0-x,x-X1,-z)
        if d<7 or d>75 or any(abs(x-a)<15 and abs(z-b)<14 for a,b in L): continue
        L.append((x,z)); w,l,h=r.uniform(8,12),r.uniform(9,14),r.choice([5.8,6.4,8.8,9.2]); a=0 if r.rand()<.5 else 90; y=float(fern_h(x,z))-.4; b=B(); m=['putz_ocker','putz_grau','putz_rot','putz_weiss','ziegelwand'][r.randint(5)]; q_=B(); FK.kasten(q_,m,(w,h+.4,l)); b.merge(q_,T((0,h/2,0))); e=.4; t=r.uniform(2.6,3.6)
        for s in(-1,1): P_=np.array([(s*(w/2+e),h-.3,-l/2-e),(s*(w/2+e),h-.3,l/2+e),(0,h+t,l/2+e),(0,h+t,-l/2-e)]); f=[0,1,2,0,2,3] if s>0 else [0,2,1,0,3,2]; b.add('dachziegel',P_,f)
        for s in(-1,1): P_=np.array([(-w/2,h,s*l/2),(w/2,h,s*l/2),(0,h+t,s*l/2)]); b.add(m,P_,[0,1,2] if s>0 else [0,2,1])
        for s in(-1,1):
            for u in np.arange(-l/2+1.6,l/2-1,2.4):
                for v in np.arange(1.2,h-1.6,2.9): b.add('dunkel',np.array([(s*(w/2+.03),v,u),(s*(w/2+.03),v,u+1.0),(s*(w/2+.03),v+1.4,u+1.0),(s*(w/2+.03),v+1.4,u)]),[0,2,1,0,3,2] if s>0 else [0,1,2,0,2,3])
            for u in np.arange(-w/2+1.5,w/2-1,2.4):
                for v in np.arange(1.2,h-1.6,2.9): b.add('dunkel',np.array([(u,v,s*(l/2+.03)),(u+1.,v,s*(l/2+.03)),(u+1.,v+1.4,s*(l/2+.03)),(u,v+1.4,s*(l/2+.03))]),[0,1,2,0,2,3] if s>0 else [0,2,1,0,3,2])
        V.merge(b,T((x,y,z),(0,a,0))); n+=1
    print('houses around',n)
randhaus()
# ---------- walking grid ----------
GW,GH=(X1-X0)*4+1,(Z1-Z0)*4+1
def sperrgitter():
    G=np.zeros((GW,GH),bool); r=.24
    for s in SOLID:
        x0,x1=int(np.ceil((s[0]-r+3)/.25)),int(np.floor((s[3]+r+3)/.25)); z0,z1=int(np.ceil((s[2]-r)/.25)),int(np.floor((s[5]+r)/.25)); x0,z0=max(x0,0),max(z0,0); x1,z1=min(x1,GW-1),min(z1,GH-1)
        if x1<x0 or z1<z0: continue
        X,Z=np.meshgrid(np.arange(x0,x1+1)*.25-3,np.arange(z0,z1+1)*.25,indexing='ij'); g=hat(X,Z); G[x0:x1+1,z0:z1+1]|=(s[1]-g<1.2)&(s[4]-g>.15)
    X,Z=np.meshgrid(np.arange(GW)*.25-3,np.arange(GH)*.25,indexing='ij'); G|=steil(X,Z)>.76; G[:4]=G[-4:]=True; G[:,:4]=G[:,-4:]=True; return G
G=sperrgitter()
def rechtecke(G):
    M=G.copy(); R=[]
    for x in range(GW):
        z=0; row=M[x]
        while True:
            w=np.flatnonzero(row[z:]); 
            if not len(w): break
            z+=int(w[0]); f=np.flatnonzero(~row[z:]); z1=z+int(f[0]) if len(f) else GH; x1=x+1
            while x1<GW and M[x1,z:z1].all(): x1+=1
            M[x:x1,z:z1]=False; R.append([x,z,x1-x,z1-z]); z=z1
    return R
BL=rechtecke(G)
def flut(x,z):
    from scipy import ndimage
    L,_=ndimage.label(~G); return L==L[round((x+3)*4),round(z*4)]
REACH=flut(*START[1])
# ---------- light ----------
S_ST=FS_[FS_.index('FIX=[]'):FS_.index("VP=V.prims()")]; exec(S_ST)
def naht():
    """points that are the same become one"""
    n0=n1=0
    for p in VP:
        n0+=len(p.pos)
        for q in(p.pos,p.nrm,p.uv):
            if not np.isfinite(q).all(): b=~np.isfinite(q).all(1); print('NaN',p.mat,'pos' if q is p.pos else 'nrm' if q is p.nrm else 'uv',b.sum(),p.pos[b][:2]); q[b]=[0,1,0][:q.shape[1]] if q is not p.pos else 0
        if p.mat!='boden':
            K=np.concatenate([np.round(p.pos*500),np.round(p.nrm*20),np.round(p.uv*200)],1).astype(np.int32); _,i,inv=np.unique(K,axis=0,return_index=True,return_inverse=True); p.pos=p.pos[i];p.nrm=p.nrm[i];p.uv=p.uv[i]; t=inv.reshape(-1)[p.idx].reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]; p.idx=t.reshape(-1).astype(np.uint32)
        n1+=len(p.pos)
    print('verts',n0,'->',n1)
VP=V.prims(); naht()
vtx=np.concatenate([p.pos for p in VP]); vn=np.concatenate([p.nrm for p in VP]); vm=np.concatenate([[k]*len(p.pos) for k,p in enumerate(VP)]); off=np.cumsum([0]+[len(p.pos) for p in VP]); tri=np.concatenate([p.idx.reshape(-1,3)+o for p,o in zip(VP,off)])
FINE=np.array(['#' in p.mat for p in VP]); GC=[(off[k]+a,w) for k,p in enumerate(VP) if p.mat=='boden' for a,w in GC.items()]
for p in VP: p.mat=p.mat.replace('#','')
GL=np.array([p.mat in GLOW for p in VP]); solidtri=~np.array([p.mat in GLOW or p.mat=='wasser' for p in VP])[vm[tri[:,0]]]; RN=list(ROOMS); RR=np.array([ROOMS[k][:4] for k in RN],float)
KIND=FK.kinds(); SCHATTEN=[] # what stands a hundred times throws shade too: the cheap mesh, of leaves only a part
def schatten():
    r=np.random.RandomState(3)
    for k,L in ITEMS.items():
        if k in('ast','gras','kurz','kraut','streu','scherben','ziegel','ziegel2','draht','farn','gitter','latten'): continue
        m=KIND[k][1] or KIND[k][0]; p,t=m.world(); L=np.array([[*o[:5]] for o in L]); L=L[(L[:,0]>X0-45)&(L[:,0]<X1+45)&(L[:,2]>-20)&(L[:,2]<Z1+20)]
        leafy=k in('fichte1','fichte2','fichte3','jungf','buche1','buche2','birke','hasel','busch','brombeere')
        for x,y,z,a,s in L:
            q=t if not leafy else t.reshape(-1,2,3)[r.rand(len(t)//2)<(.25 if k not in('busch','brombeere') else .34)].reshape(-1,3) if len(t)%2==0 else t; c,n=np.cos(a),np.sin(a); w=np.stack([p[:,0]*c+p[:,2]*n,p[:,1],-p[:,0]*n+p[:,2]*c],1)*s+[x,y,z]; SCHATTEN.append(w[q].astype(np.float32))
schatten(); SCHATTEN=np.concatenate(SCHATTEN) if SCHATTEN else np.zeros((0,3,3),np.float32)
exec(FS_[FS_.index('def rid(p)'):FS_.index('exec(F[F.index(',FS_.index('def rid(p)'))]); exec(F[F.index('_s=[]'):F.index('def light(a)')]); exec(F[F.index('def sunny('):F.index('def main()')])
def sc():
    if not _s:
        from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
        s=rtcore_scene.EmbreeScene(); _s.extend([s,TriangleMesh(s,np.concatenate([vtx[tri[solidtri]].astype(np.float32),SCHATTEN]))])
    return _s[0]
SUN=np.array([.90,.31,.13]); SUN/=np.linalg.norm(SUN); SCOL=np.array([2.2,1.75,1.35]); MOON=SUN; MCOL=SCOL; GOLD=True; DIM=.8
def sky(w): # a grey lid, brighter low down and towards the sun
    y=np.clip(w[:,1:2],0,1); t=np.clip(w@SUN,0,1)[:,None]; return (np.array([.60,.61,.62])*(1-y)**1.6+np.array([.40,.45,.52])*(1-(1-y)**1.6)+np.array([.62,.50,.36])*t**5*.6)*.80
exec(FS_[FS_.index('def base(a)'):FS_.rindex('def main()')].replace('np.array([.20,.15,.12])*.55','np.array([.19,.19,.18])*.60').replace('*.02; d/=','*.035; d/=').replace('np.where(inside,.35,1.)','np.where(inside,.62,1.)')) # haze: soft edges
def dunkel_(P_,f=1.):
    """soot and scorched earth"""
    k=np.ones(len(P_))
    for x,y,z,r,s in SOOT: d=((P_-[x,y,z])**2).sum(1); g=np.where(d<r*r*2.2)[0]; k[g]*=1-s*np.exp(-d[g]/(r*r)*1.9)*f
    return k
b64=lambda a:base64.b64encode(np.asarray(a,'<f4').tobytes()).decode()
def main():
    if os.environ.get('PROF'):
        import cProfile; i=np.arange(0,len(vtx),80); t=time.time(); sc(); occ(vtx[i[:5]].astype(float),vtx[i[:5]]*0+[0,1.,0],9); print('scene',time.time()-t); a=SCHATTEN.reshape(-1,3); e=np.linalg.norm(SCHATTEN.max(1)-SCHATTEN.min(1),axis=1); print('shade',a.min(0),a.max(0),e.mean(),e.max()); O_=vtx[i].astype(float)+vn[i]*.03; D_=O_*0+SUN; t=time.time(); sc().run(O_.astype(np.float32),D_.astype(np.float32),dists=np.full(len(i),45,np.float32),query='OCCLUDED'); print('occ',time.time()-t); t=time.time(); sc().run(O_.astype(np.float32),D_.astype(np.float32),dists=np.full(len(i),45,np.float32)); print('int',time.time()-t); return; cProfile.runctx('base((vtx[i].astype(float),vn[i].astype(float),1,8,False))',globals(),{'i':i},sort='tottime'); return
    t=time.time(); ns=(8 if FAST else 90); st=1.; print(LEVEL,'verts',len(vtx),'tris',len(tri),'shade tris',len(SCHATTEN),'solids',len(SOLID),'blocked',len(BL),'lamps',len(LAMPS),'fittings',len(FIX),'rooms',len(ROOMS),'items',sum(map(len,ITEMS.values())),{k:len(v) for k,v in ITEMS.items()},flush=True)
    if os.environ.get('COUNT'): print(WER.most_common(40)); print(WEV.most_common(40)); c=sorted(((int((vm[tri[:,0]]==k).sum()),p.mat,bool(FINE[k])) for k,p in enumerate(VP)),reverse=True); print(c[:44]); return
    assert len(FIX)<126 and len(SOLID)<4300,len(SOLID)
    vfix=np.zeros(len(vtx),int); gv=np.where(GL[vm])[0]; dd=np.stack([np.min([np.linalg.norm((vtx[gv]-np.array(o[:3]))*[1,.8,1],axis=1) for o in g],0) for g in FIX]); ok=(dd.min(0)<.75)&(rid(vtx[gv])>=0); vfix[gv[ok]]=dd.argmin(0)[ok]+1; BOX=[]
    for k,g in enumerate(FIX): w=vtx[vfix==k+1]; BOX.append((w.min(0),w.max(0)) if len(w) else (np.array(g[0][:3])-.06,np.array(g[0][:3])+.06))
    px=np.arange(X0,X1+.1,st); pz=np.arange(Z0,Z1+.1,st); nx,nz=len(px),len(pz); MX,MZ=np.meshgrid(px,pz); g0=hat(MX,MZ).reshape(-1); half=nx*nz; pp=np.concatenate([np.stack([MX.reshape(-1),g0+y,MZ.reshape(-1)],1) for y in(.4,1.4)]); up=np.tile([0,1.,0],(len(pp),1)); buried=np.zeros(half,bool)
    for s in SOLID:
        if s[6]=='wall': buried|=(pp[half:,0]>s[0])&(pp[half:,0]<s[3])&(pp[half:,2]>s[2])&(pp[half:,2]<s[5])&(s[1]<g0+1.4)&(s[4]>g0+1.4)
    from PIL import Image; WV=2048; VH=int(np.ceil(len(vtx)/WV)); vuv=np.stack([(np.arange(len(vtx))%WV+.5)/WV,(np.arange(len(vtx))//WV+.5)/VH],1); lum=lambda E:E@[.3,.6,.1]; enc=lambda E:np.clip(np.sqrt(np.clip(E,0,4)/4),0,1)
    IK=list(ITEMS); IP=np.concatenate([np.array([[o[0],o[2] if False else o[1],o[2]] for o in ITEMS[k]]) for k in IK]); TALL={'fichte1':1.6,'fichte2':1.6,'fichte3':1.6,'buche1':1.6,'buche2':1.6,'birke':1.6,'jungf':1.4,'hasel':1.2,'busch':.9,'brombeere':.7,'fels1':1.2,'fels2':.7,'fels3':1.9,'splitter1':1.6,'splitter2':1.8,'sack':.30,'gras':.6,'kraut':.5,'farn':.6,'fern':9.,'igel':.9,'draht':.6,'brocken':.6,'pfosten':.8,'gitter':.8}
    IP=IP+np.concatenate([np.tile([0,TALL.get(k,.3),0],(len(ITEMS[k]),1)) for k in IK]); iu=np.tile([0,1.,0],(len(IP),1))
    def run(ex,f,P_,N,ns,full,*r): c=np.array_split(np.arange(len(P_)),max(4,len(P_)//12000)); return np.concatenate(list(ex.map(f,[(P_[i].astype(float),N[i].astype(float),k,ns,full,*r) for k,i in enumerate(c)])))
    with ProcessPoolExecutor(2 if FAST else int(os.environ.get('PROC',4))) as ex:
        ST_=np.concatenate([np.full(len(ITEMS[k]),k in('fichte1','fichte2','fichte3','buche1','buche2','birke','splitter1','splitter2')) for k in IK]); IR=[IP+np.stack([np.cos(w)*.55*ST_,0*IP[:,0],np.sin(w)*.55*ST_],1) for w in(.3,2.4,4.5)] # round the trunk, not inside it
        E0=run(ex,base,vtx,vn,ns,False); P0=run(ex,base,pp,up,ns,True); I0=np.mean([run(ex,base,q,iu,max(6,ns//3),True) for q in IR],0); print('base',round(time.time()-t),flush=True); E1=E0.copy(); P1=P0.copy(); own=np.zeros((len(FIX),half)); jobs=[]
        for k,g in enumerate(FIX):
            c=np.array(g[0][:3]); i=np.where(np.hypot(vtx[:,0]-c[0],vtx[:,2]-c[2])<14)[0]; j=np.where(np.hypot(pp[:,0]-c[0],pp[:,2]-c[2])<14)[0]; jobs.append((k,i,j,ex.submit(inner,(vtx[i].astype(float),vn[i].astype(float),k,6,False,g)),ex.submit(inner,(pp[j],up[j],k,4,True,g))))
        for k,i,j,a,b in jobs: E1[i]+=a.result(); q=b.result(); P1[j]+=q; m=j>=half; own[k,j[m]-half]+=lum(q[m])
        vis=np.concatenate(list(ex.map(sunny,np.array_split(pp,16)))); ivis=np.mean([np.concatenate(list(ex.map(sunny,np.array_split(q,16)))) for q in IR],0)
    hebe=lambda E,f=1.5:E*(1+f*np.exp(-lum(E)/.15))[:,None] # light thrown back in shade, which the rays do not follow
    E0,E1,P0,P1,I0=hebe(E0),hebe(E1),hebe(P0),hebe(P1),hebe(I0)
    for a in(P0,P1): a[:half][buried]=0; a[half:][buried]=0
    a=0
    for k in IK: # sandbags of one wall share their light, otherwise every one has its own shade
        n=len(ITEMS[k])
        if k=='sack': from scipy.spatial import cKDTree; _,q=cKDTree(IP[a:a+n]).query(IP[a:a+n],14); I0[a:a+n]=I0[a:a+n][q].mean(1); ivis[a:a+n]=np.clip(ivis[a:a+n][q].mean(1)*1.25,0,1)
        a+=n
    so=dunkel_(vtx)[:,None]; E1=E1*so; E0=E0*so; I0=I0*dunkel_(IP,.5)[:,None]; gt=np.zeros((len(vtx),4)); 
    for a,w in GC: gt[a:a+len(w)]=w
    q=np.zeros((VH*WV,4)); q[:len(E1),:3]=enc(E1); q[:len(E1),3]=enc(lum(E0)); Image.fromarray((q.reshape(VH,WV,4)*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/level/{LEVEL}_gold_v.png')
    fr=own/np.maximum(own.sum(0),1e-5); fr[:,own.sum(0)<.0004]=0; R=rid(np.c_[pp[half:,0],pp[half:,1]*0+1,pp[half:,2]]); lj=[]
    for k in range(len(FIX)):
        f=fr[k].reshape(nz,nx); b=buried.reshape(nz,nx); s=lambda y,x:np.pad(f,1)[1+y:1+y+nz,1+x:1+x+nx]; f=np.where(b,np.max([s(y,x) for y in(-1,0,1) for x in(-1,0,1)],0),f); u=np.round(f*255).astype(np.uint8); u[u<4]=0; yy,xx=np.where(u>0); z0,z1,x0,x1=(yy.min(),yy.max()+1,xx.min(),xx.max()+1) if len(yy) else (0,1,0,1)
        lj.append({'a':[round(float(v)-.04,3) for v in BOX[k][0]],'b':[round(float(v)+.04,3) for v in BOX[k][1]],'r':[int(x0),int(z0),int(x1-x0),int(z1-z0)],'f':base64.b64encode(u[z0:z1,x0:x1].tobytes()).decode()})
    ins=R>=0; o=P0[half:][ins&~buried].mean(0); J={'lamps':lj,'off_tint':[round(float(v),3) for v in o/lum(o)],'probes':{'x0':X0,'z0':Z0,'step':st if st!=1 else 1,'nx':nx,'nz':nz,'rgb64':b64(P1.reshape(-1)),'off64':b64(lum(P0))},'sun':{'dir':[round(float(v),4) for v in SUN],'col':[float(v) for v in SCOL],'vis64':b64(vis)},'env':{'sky':'sky_front','fog':[.50,.505,.50],'fog_density':.0060,'exposure':1.25}}
    for n,m in(('rooms',ins&~buried),('wood',(pp[half:,2]>215)&~ins),('field',(pp[half:,2]>165)&(pp[half:,2]<200)),('town',(pp[half:,2]<140)&~ins&~buried)): print(n,'mean light',P1[half:][m].mean(0).round(3),'sun',vis[half:][m].mean().round(2),flush=True)
    json.dump(J,open(f'{OUT}/level/{LEVEL}_gold.json','w'),separators=(',',':')); print('light',round(time.time()-t,1),flush=True)
    cen=vtx[tri].mean(1); fn=np.cross(vtx[tri[:,1]]-vtx[tri[:,0]],vtx[tri[:,2]]-vtx[tri[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9; R=rid(cen+fn*.1); tm=vm[tri[:,0]]; mt=np.array([p.mat=='trim' for p in VP])[tm]; frame_=np.zeros(len(tri),bool)
    for ax,c_,s0,hw in [(d[1],d[2],d[3],DW/2) for d in DOORS]+[(w[0],w[1],w[2],w[3]/2) for w in WIN+OPEN]: al,ac=(cen[:,0],cen[:,2]) if ax=='x' else(cen[:,2],cen[:,0]); frame_|=mt&(np.abs(ac-c_)<.24)&(np.abs(al-s0)<hw+.11)&(cen[:,1]<H_)
    out=(cen[:,0]<X0)|(cen[:,0]>X1)|(cen[:,2]<Z0)|(cen[:,2]>Z1); K1=lambda g:((cen[:,0]-X0)//g).astype(int)*100+((cen[:,2]-Z0)//g).astype(int); big=K1(28.6); far=((cen[:,0]+160)//125).astype(int)*10+((cen[:,2]+190)//125).astype(int); fine=FINE[tm]; bo=np.array([p.mat=='boden' for p in VP])[tm]; K2=((cen[:,0]-X0)//57.2).astype(int)*100+((cen[:,2]-Z0)//57.2).astype(int); key=np.where((R>=0)&~frame_,R,np.where(out,3000+far,np.where(bo,30000+K2,np.where(fine|frame_,20000+K1(20),10000+big)))); ms={}
    for k in sorted(set(key)):
        L=[]; s=key==k
        for m in sorted(set(VP[x].mat for x in set(tm[s]))):
            ids=[x for x in range(len(VP)) if VP[x].mat==m]; f=tri[s&np.isin(tm,ids)]; u,inv=np.unique(f,return_inverse=True); uvs=np.concatenate([VP[vm[a]].uv[[a-off[vm[a]]]] for a in ()]) if False else ALLUV[u]; L.append(Prim('V_'+m,vtx[u],inv.reshape(-1),vn[u],uvs,col=np.repeat(((vfix[u]+.5)/128)[:,None],3,1) if m in GLOW else gt[u] if m=='boden' else None,uv2=vuv[u]))
        ms[RN[k] if k<1000 else f'feld_g{k-10000}' if 10000<=k<20000 else f'feld_b{k-30000}' if k>=30000 else f'feld_f{k-20000}' if k>=20000 else f'fern_{k-3000}']=L
    write_glb(f'{OUT}/level/{LEVEL}.glb',ms,tan=False)
    # the same from far away: one surface for a tile, colours instead of pictures
    from functools import lru_cache
    @lru_cache(None)
    def mittel(t):
        for e in('_a.jpg','_a.png','.jpg','.png'):
            f=f'{OUT}/textures/{t}{e}'
            if os.path.exists(f): a=np.asarray(Image.open(f).convert('RGB').resize((64,64)),float)/255; return (a**2.2).reshape(-1,3).mean(0)
        print('no picture',t); return np.array([.2,.2,.2])
    fc=np.array([np.clip(mittel(MATS[p.mat][0])*np.array(MATS[p.mat][2]),0,1) for p in VP]); rb=np.zeros(len(RN),int)
    for q,(a_,b_,c_,d_) in enumerate(RR): rb[q]=int(((a_+c_)/2-X0)//28.6)*100+int(((b_+d_)/2-Z0)//28.6)
    wk=np.where((R>=0)&~frame_,rb[np.maximum(R,0)],np.where(~out&~bo&~fine&~frame_,big,-1)); wk[np.array([p.mat in('trim','brass','pot','wasser','scheibe','sockel','ceiling') for p in VP])[tm]&(wk>=0)]=-1; wk[fine]=-1; fern={}
    for k in sorted(set(wk)-{-1}):
        f=tri[wk==k]; u,inv=np.unique(f,return_inverse=True); c=fc[vm[u]]; Kk=np.concatenate([np.round(vtx[u]*100),np.round(vn[u]*10),np.round(c*400)],1).astype(np.int32); _,i,v=np.unique(Kk,axis=0,return_index=True,return_inverse=True); tt=v.reshape(-1)[inv.reshape(-1)].reshape(-1,3); tt=tt[(tt[:,0]!=tt[:,1])&(tt[:,1]!=tt[:,2])&(tt[:,0]!=tt[:,2])]; fern[f'weit_{k}']=[Prim('V_weit',vtx[u][i],tt.reshape(-1),vn[u][i],np.zeros((len(i),2)),col=c[i],uv2=vuv[u][i])]
    write_glb(f'{OUT}/level/{LEVEL}_weit.glb',fern,tan=False); print('far tiles',len(fern),'tris',sum(len(v[0].idx)//3 for v in fern.values()),'verts',sum(len(v[0].pos) for v in fern.values())); used={p.mat for p in VP}; links=set(); front=set()
    for ax,c_,s0,*_ in WIN+OPEN:
        a,b=[room_at(*(P(ax,c_,s0,0,o)[k] for k in(0,2))) or 'aussen' for o in(.4,-.4)]; links.add(tuple(sorted((a,b)))); front|={k for k in(a,b) if 'aussen' in(a,b) and k!='aussen'}
    print('nodes',len(ms),'surfaces',sum(map(len,ms.values())))
    M_={k:{'tex':v[0],'scale':v[1],'tint':v[2],'rough':v[3],'metal':v[4],'glow':GLOW.get(k,0),'lum':0,'two':0} for k,v in MATS.items() if k in used}
    M_['weit']={'tex':'plaster','scale':1,'tint':[1,1,1],'rough':1,'metal':0,'glow':0,'lum':0,'two':0,'shader':'weit'}
    M_['boden'].update({'shader':'boden','pics':['waldboden','ground','mud','schutt'],'rep':[.42,.36,.36,.5],'tints':[[1.0,.98,.95],[1.15,1.05,.92],[.78,.70,.62],[.78,.75,.72]]})
    json.dump({'rooms':{k:{'rect':r[:4],'floor':r[6],'name':r[7]} for k,r in ROOMS.items()},'doors':[dict(zip(('id','axis','c','s','a','b','swing','hinge'),d)) for d in DOORS],'solids':SOLID,'glass':[],'h':H_,'yard':True,'open':True,'links':[list(l) for l in sorted(links)],'front':sorted(front),'houses':[[round(float(v),2) for v in h] for h in HOUSES],'grass':GRASS,'bush':BUSH,'blocked':BL,'height':{'x0':X0,'z0':Z0,'nx':NX,'nz':NZ,'h64':b64(HG.reshape(-1))},'grid':[GW,GH],'mats':M_},open(f'{OUT}/level/{LEVEL}.json','w'),separators=(',',':'))
    a=0; items={}
    for k in IK: n=len(ITEMS[k]); L=np.array(ITEMS[k],float); items[k]=b64(np.concatenate([L[:,:5],I0[a:a+n],ivis[a:a+n,None]],1).reshape(-1)); a+=n
    kj={}
    for k in IK:
        full,low,near,far_,tile=KIND[k]; write_glb(f'{OUT}/level/{LEVEL}_{k}.glb',{k:full.prims()}); 
        if low: write_glb(f'{OUT}/level/{LEVEL}_{k}_low.glb',{k:low.prims()})
        kj[k]={'glb':f'{LEVEL}_{k}.glb','low':f'{LEVEL}_{k}_low.glb' if low else '','near':near,'far':far_,'tile':tile,'thin':int(k in('gras','kurz','kraut','streu','scherben','ziegel','ziegel2'))}
    json.dump({'kinds':kj,'mats':{k:{'tex':v[0],'scale':v[1],'tint':v[2],'rough':v[3],'metal':v[4],'moss':v[5]} for k,v in FK.MATS_K.items()},'items':items},open(f'{OUT}/level/{LEVEL}_inst.json','w'),separators=(',',':')); json.dump({'sect':SECT,'nest':[[x,zc+2.55,y,a] for x,zc,y,a in NEST],'mgt':MGT,'perch':PERCH,'ziele':ZIELE,'command':COMMAND,'flag':FLAG,'start':START,'weg':WEG,'pfad':PFAD,'graben_w':GRABEN_W,'hohlweg':HOHLWEG,'bays':BAYS},open(f'{OUT}/front_plan.json','w')); print('done',round(time.time()-t))
H_=3.0; ALLUV=np.concatenate([p.uv for p in VP])
if __name__=='__main__': main()
