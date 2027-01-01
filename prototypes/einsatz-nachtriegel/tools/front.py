# PROTOTYPE - NOT FOR PRODUCTION
"""A battlefield: wood, open ground with a trench, a ruined town. Terrain like tools/field.py, houses with rooms like tools/stadt.py, both read as source.
usage: LEVEL=front front.py <assets dir> [fast]     COUNT=1 stops before the light and prints numbers; textures come from tools/flora.py"""
import sys, os, json, time, base64, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); LEVEL=os.environ.setdefault('LEVEL','front'); FAST='fast' in sys.argv
F=open(HERE+'/field.py').read(); exec(F[F.index('import sys'):F.index("exec(open(HERE+f'/levels/")]); FS_=open(HERE+'/stadt.py').read()
X0,X1,Z0,Z1=-3,197,0,320; NX,NZ=X1-X0+1,Z1-Z0+1
import front_kinds as FK
_box=B.box
def _flach(s,mat,c,size,bev=0.006,seg=1,M=None,div=None):
    """boxes without rounded edges: a battlefield has too many of them"""
    size=np.asarray(size,float)
    if bev>.035 and size.min()>.25: return _box(s,mat,c,size,bev,1,M,max(div or 2,2))
    P_=[];N_=[];I_s=[]; h=size/2; dv=max(div or 2.,1.6)
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        if min(size[u],size[v])<.011: continue
        nu,nv=max(1,int(round(size[u]/dv))),max(1,int(round(size[v]/dv))); A,C=np.meshgrid(np.linspace(-h[u],h[u],nu+1),np.linspace(-h[v],h[v],nv+1)); i=(np.arange(nv)[:,None]*(nu+1)+np.arange(nu)).reshape(-1); q=np.stack([i,i+1,i+nu+2,i,i+nu+2,i+nu+1],1)
        for sg in(-1,1): p=np.zeros((A.size,3)); p[:,u]=A.reshape(-1); p[:,v]=C.reshape(-1); p[:,ax]=sg*h[ax]; n=np.zeros((A.size,3)); n[:,ax]=sg; k=sum(map(len,P_)); P_.append(p); N_.append(n); I_s.append((q if sg>0 else q[:,::-1]).reshape(-1)+k)
    P_=np.concatenate(P_)+np.asarray(c,float); N_=np.concatenate(N_); uv=boxuv(P_,N_)
    if M is not None: P_=P_@M[:3,:3].T+M[:3,3]; N_=N_@M[:3,:3].T
    s.add(mat,P_,np.concatenate(I_s),N_,uv); return s
B.box=_flach
def _zyl(s,mat,c,r,h,axis=1,n=16,bev=0.002,M=None): return s.lathe(mat,[(0,-h/2),(r,-h/2),(r,h/2),(0,h/2)],c,axis,n,M)
B.cyl=_zyl
if os.environ.get('COUNT'):
    from collections import Counter; WER=Counter(); WEV=Counter(); _solid=solid; _add=B.add
    def solid(*a,**k): f=sys._getframe(1); f=f.f_back if f.f_code.co_name in('<genexpr>','<listcomp>','<lambda>') else f; WER[f.f_code.co_name+(':%d'%f.f_lineno if f.f_code.co_name=='<module>' else '')]+=1; _solid(*a,**k)
    def _addc(s,mat,p,i,n=None,uv=None):
        if s is globals().get('V'):
            f=sys._getframe(1)
            while f.f_code.co_name in('add','box','_flach','merge','lathe','cyl','_zyl','quad','pb','bx','put','greedy','<lambda>','<listcomp>','face','tube') and f.f_back: f=f.f_back
            WEV[f.f_code.co_name+(':%d'%f.f_lineno if f.f_code.co_name=='<module>' else '')]+=np.asarray(p).size//3
        _add(s,mat,p,i,n,uv)
    B.add=_addc
# ---------- what is fine and only seen from near goes into nodes of its own ----------
class BV(B):
    fine=False
    def add(s,mat,p,i,n=None,uv=None): B.add(s,mat+('#' if s.fine and '#' not in mat else ''),p,i,n,uv)
V=BV()
class fein:
    def __enter__(s): s.o=V.fine; V.fine=True
    def __exit__(s,*a): V.fine=s.o
exec(FS_[FS_.index('TI=.16;'):FS_.rindex("exec(open(HERE+f'/levels/")]) # houses: rooms, faces, panes, cars
V_=open(HERE+'/levels/viertel.py').read(); MATS.update(eval('{'+V_[V_.index("'strasse':"):V_.index('})')]+'}')); exec(V_[V_.index('def tisch('):V_.index('# Aurora Bar')])
Q=lambda b,m,a,c,bev=.006,seg=1,div=.3: b.box(m,(np.array(a,float)+c)/2,np.array(c,float)-a,min(bev,.012),1,div=max(div,1.2)) # furniture with few triangles
def nseg(r,n,_o=nseg): return max(5,min(int(n),12))
import glb as _glb; _glb.nseg=nseg
def bx(m,a,b,bev=.02,div=1.,b_=None): a,b=np.minimum(a,b),np.maximum(a,b); (b_ or V).box(m,(np.array(a,float)+b)/2,np.array(b,float)-a,bev,1,div=max(div,1.2))
MATS.update({'boden':('mud',1,(1,1,1),1,0),'pflaster':('stone',.62,(.56,.56,.57),.95,0),'strasse':('asphalt',.3,(.44,.44,.45),1,0),'gehweg':('stone',.5,(.52,.51,.50),1,0),'schutt':('schutt',.5,(.80,.78,.76),1,0),'ziegelwand':('brick',.9,(.80,.74,.70),1,0),'verkohlt':('planks',.8,(.26,.25,.24),1,0),'dachziegel':('roof',.45,(.52,.50,.50),1,0),'dachstuhl':('planks',.6,(.55,.52,.48),1,0),
 'erdwand':('mud',.4,(.62,.55,.48),1,0),'bretter':('planks',.6,(.95,.90,.84),1,0),'wasser':('polymer',.3,(.020,.024,.020),.10,0),'moosrinde':('bark',.9,(.52,.60,.42),1,0),'rinde':('bark',.9,(.62,.62,.62),1,0),'schnitt':('ply',1.4,(.85,.72,.52),1,0),'zelt':('fabric',1.4,(.17,.185,.12),1,0),'plane':('fabric',1.2,(.20,.21,.15),1,0),'panzer':('sheet',.5,(.20,.215,.155),1.1,.1),'ausgebrannt':('rust',.45,(.29,.25,.235),1.1,.1),'blech':('rust',.45,(.26,.235,.22),1.1,.1),'tapete':('plaster',.5,(.40,.33,.27),1,0),'plaster_warm':('plaster',.4,(.46,.37,.29),1,0),'russ':('paint',.5,(.045,.042,.04),1.2,0),
 'putz_ocker':('plaster',.4,(.56,.47,.34),1,0),'putz_grau':('plaster',.4,(.45,.45,.44),1,0),'putz_rot':('plaster',.4,(.42,.27,.22),1,0),'putz_gruen':('plaster',.4,(.36,.40,.33),1,0),'putz_weiss':('plaster',.4,(.62,.60,.55),1,0),'putz_blau':('plaster',.4,(.36,.41,.45),1,0),'glow_funzel':('paint',1,(1,.66,.34),1,0),'fels':('rock',.3,(.62,.62,.62),1,0),'innen':('plaster',.4,(.40,.37,.32),1,0),'munkiste':('ply',1.,(.30,.31,.20),1,0),'tarnnetz':('fabric',1.,(.13,.145,.085),1,0),'rampe':('concrete',.5,(.55,.54,.52),1,0)})
GLOW.update({'glow_funzel':2.6}); hat=lambda x,z:0.
# ---------- things that stand a hundred times ----------
ITEMS={}; BUSH=[]; BLOCK=[] # BLOCK: only for the feet: x0 z0 x1 z1
def item(k,x,z,rot=None,s=1.,y=None,sol=None,rnd_=True): ITEMS.setdefault(k,[]).append((x,float(hat(x,z)) if y is None else y,z,rnd.rand()*6.283 if rot is None else rot,s))
def wire(x0,z0,x1,z1):
    """rolls of barbed wire: nobody gets through, but one sees and shoots through"""
    L=np.hypot(x1-x0,z1-z0); n=max(1,round(L/2.6)); d=np.array([x1-x0,z1-z0])/L; a=np.arctan2(-d[1],d[0])
    for i in range(n):
        c=np.array([x0,z0])+d*L*(i+.5)/n; item('draht',*c,a+rnd.uniform(-.05,.05),L/n/2.6*1.03); e=np.abs(d)*L/n/2+np.array([abs(d[1]),abs(d[0])])*.28; y=float(hat(*c)); solid((c[0]-e[0],y,c[1]-e[1]),(c[0]+e[0],y+.85,c[1]+e[1]),'glass')
def bags(x0,z0,x1,z1,h,y=None,solid_=True,thick=2,batter=.0,jag=True):
    """a wall of sandbags along a line, bag by bag"""
    L=np.hypot(x1-x0,z1-z0); d=np.array([x1-x0,z1-z0])/L; nn=np.array([-d[1],d[0]]); a=np.arctan2(-d[1],d[0]); rows=max(1,round(h/.155)); m=max(1,round(L/.56))
    for j in range(rows):
        for t in range(thick if j<rows-1 or rows<3 else 1):
            for i in range(m+(j+t)%2):
                u=(i+.5-.5*((j+t)%2))/m*L; u=min(max(u,.2),L-.2)
                if j==rows-1 and rows>2 and jag and rnd.rand()<.16: continue
                p=np.array([x0,z0])+d*u+nn*((t-(thick-1)/2)*.30*(1 if j<rows-1 or rows<3 else 0)+rnd.normal(0,.012)); yy=float(hat(*p)) if y is None else y; head=(j%3==2 and thick>1); item('sack',p[0],p[1],a+(1.571 if head and t==0 and i%2==0 else 0)+rnd.normal(0,.07),rnd.uniform(.94,1.05),yy+j*.155-.02)
    if solid_:
        k=1 if min(abs(d))<.05 else max(1,int(np.ceil(L/.8)))
        for i in range(k):
            p=np.array([x0,z0])+d*L*i/k; q=np.array([x0,z0])+d*L*(i+1)/k; e=np.array([abs(d[1]),abs(d[0])])*.30*thick/2; c=(p+q)/2; yy=float(hat(*c)) if y is None else y; lo=np.minimum(p,q)-e; hi=np.maximum(p,q)+e; solid((lo[0],yy,lo[1]),(hi[0],yy+rows*.155,hi[1]),'soft')
def tuff(kind,x,z,s=1.): item(kind,x,z,None,s)
# ---------- panels: walls and roofs that a shell has gone through ----------
SOOT=[] # x y z reach strength: what is burnt darkens what is near
def tafel(o,U,Vv,w,h,t,mo,mi,me,ops=(),blobs=(),step=1.5,seed=0,inner=True,mop=None,fineu=.4,finev=.2):
    """a slab from corner o along unit vectors U,Vv (outside = U x Vv), w wide, h high, t thick. ops = openings (u0,u1,v0,v1).
    blobs = (u,v,r_hole,r_bare): the hole follows the bricks, the plaster falls off in a ragged line round it"""
    o,U,Vv=(np.array(q,float) for q in(o,U,Vv)); N=np.cross(U,Vv); r=np.random.RandomState(seed*7+int(abs(o).sum()*13)%9973); us={0.,w};vs={0.,h}
    for a in ops: us|={float(np.clip(a[0],0,w)),float(np.clip(a[1],0,w))}; vs|={float(np.clip(a[2],0,h)),float(np.clip(a[3],0,h))}
    for b in blobs:
        R=max(b[2],b[3])*1.45+.2; fu,fv=(fineu,finev) if b[2]>0 else (fineu,finev*2); us|={float(x) for x in np.arange(np.floor((b[0]-R)/fu)*fu,b[0]+R,fu) if 0<x<w}; vs|={float(x) for x in np.arange(np.floor((b[1]-R)/fv)*fv,b[1]+R,fv) if 0<x<h}
    clean=lambda s:np.array([x for i,x in enumerate(sorted(s)) if i==0 or x-sorted(s)[i-1]>.012]); us=clean(us);vs=clean(vs); nu,nv=len(us)-1,len(vs)-1
    if nu<1 or nv<1: return
    ph=r.rand(12)*6.28
    def fld(x,y,k):
        f=np.full(np.shape(x),9.)
        for q,b in enumerate(blobs):
            if b[k]<=0: continue
            d=np.hypot(x-b[0],(y-b[1])*(1.15 if k==2 else 1.))/b[k]; a=np.arctan2(y-b[1],x-b[0]); f=np.minimum(f,d*(1+.17*np.sin(a*3+ph[q%12])+.12*np.sin(a*5+ph[(q+3)%12])+.08*np.sin(a*11+ph[(q+5)%12])+.10*np.sin(x*5.1+y*3.7+ph[(q+7)%12])))
        return f
    cu,cv=(us[1:]+us[:-1])/2,(vs[1:]+vs[:-1])/2; CU,CV=np.meshgrid(cu,cv,indexing='ij'); op=np.zeros((nu,nv),bool)
    for a in ops: op|=(CU>a[0])&(CU<a[1])&(CV>a[2])&(CV<a[3])
    gone=fld(CU,CV,2)<1; full=~op&~gone; GU,GV=np.meshgrid(us,vs,indexing='ij'); fb=fld(GU,GV,3)-1; c4=np.stack([fb[:-1,:-1],fb[1:,:-1],fb[1:,1:],fb[:-1,1:]],-1); cls=np.where((c4<0).all(-1),2,np.where((c4>=0).all(-1),1,3))*full
    PT=lambda u,v,s:o+U*u+Vv*v+N*s
    def put(mat,u0,u1,v0,v1,s):
        a=max(1,int(np.ceil((u1-u0)/step-.3)));b=max(1,int(np.ceil((v1-v0)/step-.3))); uu=np.linspace(u0,u1,a+1);vv=np.linspace(v0,v1,b+1); A,BB=np.meshgrid(uu,vv); p=o+A.reshape(-1,1)*U+BB.reshape(-1,1)*Vv+N*s*t/2; k=(np.arange(b)[:,None]*(a+1)+np.arange(a)).reshape(-1); I=np.stack([k,k+1,k+a+2,k,k+a+2,k+a+1],1); V.add(mat,p,I if s>0 else I[:,::-1],np.tile(N*s,(len(p),1)),np.stack([A.reshape(-1)*s,-BB.reshape(-1)],1))
    def greedy(M,f):
        M=M.copy()
        for i in range(nu):
            for j in range(nv):
                if not M[i,j]: continue
                j1=j
                while j1+1<nv and M[i,j1+1]: j1+=1
                i1=i
                while i1+1<nu and M[i1+1,j:j1+1].all(): i1+=1
                M[i:i1+1,j:j1+1]=False; f(us[i],us[i1+1],vs[j],vs[j1+1])
    greedy(cls==1,lambda *a:put(mo,*a,1)); greedy(cls==2,lambda *a:put(me,*a,1))
    if inner: greedy(full,lambda *a:put(mi,*a,-1))
    for i,j in zip(*np.where(cls==3)): # the edge of the plaster
        P4=[(us[i],vs[j]),(us[i+1],vs[j]),(us[i+1],vs[j+1]),(us[i],vs[j+1])]; f4=c4[i,j]
        for sg,m in((1,mo),(-1,me)):
            poly=[]
            for k in range(4):
                a,b=f4[k]*sg,f4[(k+1)%4]*sg; p,q=P4[k],P4[(k+1)%4]
                if a>=0: poly.append(p)
                if (a>=0)!=(b>=0): x=a/(a-b); poly.append((p[0]+(q[0]-p[0])*x,p[1]+(q[1]-p[1])*x))
            if len(poly)>2: P_=np.array([PT(u,v,t/2) for u,v in poly]); V.add(m,P_,[x for k in range(1,len(poly)-1) for x in(0,k,k+1)],np.tile(N,(len(poly),1)),np.array([[u,-v] for u,v in poly]))
    pad=np.pad(full,1); popn=np.pad(op,1) # thickness, where something is missing
    for du,dv in((1,0),(-1,0),(0,1),(0,-1)):
        K=np.where(full&~pad[1+du:nu+1+du,1+dv:nv+1+dv],np.where(popn[1+du:nu+1+du,1+dv:nv+1+dv],1,2),0); rim=(du and ((lambda a:(a.__setitem__(nu-1 if du>0 else 0,True),a)[1])(np.zeros((nu,nv),bool)))) if du else (lambda a:(a.__setitem__((slice(None),nv-1 if dv>0 else 0),True),a)[1])(np.zeros((nu,nv),bool)); 
        if not blobs and not mop: K=np.where(rim&(K>0),2,K)
        for a_ in range(nu if du else nv):
            b_=0; top=nv if du else nu
            while b_<top:
                q=K[a_,b_] if du else K[b_,a_]
                if not q: b_+=1; continue
                e=b_
                while e+1<top and (K[a_,e+1] if du else K[e+1,a_])==q: e+=1
                m=(mop or mo) if q==1 else me
                if du: u=us[a_+1] if du>0 else us[a_]; a,b=PT(u,vs[b_],-t/2),PT(u,vs[b_],t/2); L=vs[e+1]-vs[b_]; c=Vv*L; n=U*du
                else: v=vs[a_+1] if dv>0 else vs[a_]; a,b=PT(us[b_],v,-t/2),PT(us[b_],v,t/2); L=us[e+1]-us[b_]; c=U*L; n=Vv*dv
                P_=np.array([a,b,b+c,a+c]); I=[0,1,2,0,2,3] if np.cross(b-a,c)@n>0 else [0,2,1,0,3,2]; V.add(m,P_,I,np.tile(n,(4,1)),np.array([[0,0],[t,0],[t,-L],[0,-L]])); b_=e+1
    return us,vs,full
def wand(ax,c,a,b,y0,y1,sg,mo,mi='innen',me='ziegelwand',ops=(),blobs=(),t=.3,**k):
    """a wall panel by its line: outside on side sg; openings and blobs in world coordinates along the wall"""
    U=np.array(P(ax,0,1,0,0),float); Y=np.array([0,1.,0]); fl=np.cross(U,Y)@np.array(P(ax,0,0,0,sg))<0; f=(lambda s:b-s) if fl else (lambda s:s-a); o=P(ax,c,b if fl else a,y0,0); U=-U if fl else U
    return tafel(o,U,Y,b-a,y1-y0,t,mo,mi,me,[(min(f(q[0]),f(q[1])),max(f(q[0]),f(q[1])),q[2]-y0,q[3]-y0) for q in ops],[(f(q[0]),q[1]-y0,q[2],q[3]) for q in blobs],**k)
def nagel(ax,c,s,y,sg,m,L,w=.16,rot=0.): # a board nailed over an opening
    R=T((0,0,0),(0,0,rot)) if ax=='x' else T((0,0,0),(rot,0,0)); V.box(m,P(ax,c,s,y,sg*.05),P(ax,0,L,w,.03) if ax=='x' else (.03,w,L),.004,1,M=None) if rot==0 else V.merge((lambda b:(b.box(m,(0,0,0),(L,w,.03) if ax=='x' else (.03,w,L),.004),b)[1])(B()),T(P(ax,c,s,y,sg*.05))@R)
def fuell(ax,c,s,y,w,h,sg,k):
    """what is left of a window: whole, broken, boarded up, burnt out"""
    with fein():
        ci=c-sg*.10
        if k in('heil','vorhang'): pane(ax,ci,s,y,w,h,sg,'vorhang' if k=='vorhang' else None)
        elif k=='bruch':
            f=lambda a,b,u,v:pb('sims',P(ax,ci,a,u,-.03),P(ax,ci,b,v,.03),3); f(s-w/2,s-w/2+.06,y,y+h); f(s+w/2-.06,s+w/2,y,y+h); f(s-w/2,s+w/2,y,y+.06); f(s-w/2,s+w/2,y+h-.06,y+h)
            if rnd.rand()<.7: f(s-.025,s+.025,y,y+h*rnd.choice([.35,1.]))
            for q in range(rnd.randint(2,6)): # splinters of glass
                a=s+rnd.uniform(-.5,.5)*w*.9; lo=rnd.rand()<.6; yy=y+.06 if lo else y+h-.06; z=rnd.uniform(.08,.35)*(1 if lo else -1); p=np.array([P(ax,ci,a-rnd.uniform(.05,.18),yy,0),P(ax,ci,a+rnd.uniform(.05,.18),yy,0),P(ax,ci,a+rnd.uniform(-.1,.1),yy+z,0)]); V.add('scheibe',np.concatenate([p,p]),[0,1,2,3,5,4],np.concatenate([np.tile(P(ax,0,0,0,sg),(3,1)),np.tile(P(ax,0,0,0,-sg),(3,1))]))
        elif k=='brett':
            for q in range(4):
                if rnd.rand()<.85: nagel(ax,c,s+rnd.uniform(-.05,.05),y+h*(q+.5)/4,sg,'bretter',w+rnd.uniform(.15,.4),.19,rnd.uniform(-5,5))
        elif k=='brand':
            for a in(-1,1): pb('verkohlt',P(ax,ci,s+a*w/2-.03,y,-.03),P(ax,ci,s+a*w/2+.03,y+h*rnd.uniform(.4,1),.03),3)
        if k!='brand' or rnd.rand()<.6: pb('sims',P(ax,c,s-w/2-.1,y-.09,-sg*.12),P(ax,c,s+w/2+.1,y,sg*.12),3)
    if k=='brand': p=P(ax,c,s,y+h+.35,sg*.1); SOOT.append((*p,1.7,.78)); p=P(ax,c,s,y+h+1.4,sg*.1); SOOT.append((*p,1.5,.5))
def einschuesse(ax,c,a,b,y0,y1,sg,n,ops=()):
    """where bursts have hit the wall"""
    with fein():
        for _ in range(n):
            s,y=rnd.uniform(a,b),rnd.uniform(y0,y1); q=rnd.uniform(-.35,.35)
            for k in range(rnd.randint(4,10)):
                u=s+k*rnd.uniform(.12,.34); v=y+k*q*.22+rnd.normal(0,.10); R=rnd.uniform(.025,.075)
                if not a+.1<u<b-.1 or not y0+.05<v<y1 or any(o[0]-.1<u<o[1]+.1 and o[2]-.1<v<o[3]+.1 for o in ops): continue
                m=6; th=np.arange(m)*6.283/m; r1=R*rnd.uniform(.8,1.3,m); C=[P(ax,c,u,v,sg*.004)]+[P(ax,c,u+np.cos(t)*z,v+np.sin(t)*z,sg*.007) for t,z in zip(th,r1)]; I=[x for i in range(m) for x in(0,1+i,1+(i+1)%m)]
                C=np.array(C); 
                if np.cross(C[1]-C[0],C[2]-C[0])@np.array(P(ax,0,0,0,sg))<0: I=I[::-1]
                V.add('russ' if rnd.rand()<.25 else 'ziegelwand',C,I,np.tile(np.array(P(ax,0,0,0,sg),float),(m+1,1)))
def dach(x0,z0,x1,z1,Hb,ax,rise,mat='dachziegel',blobs=(),wmat='putz_grau',seed=0):
    """a pitched roof, ridge along ax; holes show the rafters. blobs = (side -1|1, along, up 0..1, r)"""
    ov=.35; a,b,c0,c1=(x0,x1,z0,z1) if ax=='x' else (z0,z1,x0,x1); W2=(c1-c0)/2; sl=np.hypot(W2,rise); L=b-a+2*ov; sL=sl*(1+ov/W2)
    for sg in(-1,1):
        foot=P(ax,(c0 if sg<0 else c1)+sg*ov,0,Hb-rise*ov/W2,0); up=np.array(P(ax,0,0,rise,-sg*W2),float)/sl; U=np.array(P(ax,0,1,0,0),float); o=np.array(foot)+U*(a-ov); 
        if np.cross(U,up)[1]<0: o=o+U*L; U=-U; g=lambda s:b+ov-s
        else: g=lambda s:s-a+ov
        bl=[(g(q[1]),q[2]*sL,q[3],q[3]*1.02) for q in blobs if q[0]==sg]; tafel(o,U,up,L,sL,.09,mat,'dachstuhl',mat,(),bl,2.2,seed+sg,fineu=.3,finev=.3)
        for q in blobs: # rafters across the hole
            if q[0]!=sg: continue
            for s in np.arange(np.floor((q[1]-q[3]*1.3)/.8)*.8,q[1]+q[3]*1.3,.8):
                if not a<s<b: continue
                e=rnd.uniform(.45,1.) if rnd.rand()<.5 else 1.; p0=np.array(P(ax,(c0 if sg<0 else c1),s,Hb-.09,0)); p1=p0+up*sl*e; n=np.cross(U,up); w=np.array(P(ax,0,.05,0,0)); Pq=np.array([p0-w-n*.14,p0+w-n*.14,p0+w,p0-w,p1-w-n*.14,p1+w-n*.14,p1+w,p1-w]); I=[0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7]; fc=np.array(I).reshape(-1,3); X_=Pq[fc.reshape(-1)]; ff=np.cross(X_[1::3]-X_[::3],X_[2::3]-X_[::3]); mid=Pq.mean(0); bad=((X_.reshape(-1,3,3).mean(1)-mid)*ff).sum(1)<0; fc[bad]=fc[bad][:,::-1]; X_=Pq[fc.reshape(-1)]; ff=np.cross(X_[1::3]-X_[::3],X_[2::3]-X_[::3]); V.add('verkohlt',X_,np.arange(len(X_)),np.repeat(ff/np.linalg.norm(ff,axis=1,keepdims=True),3,0))
    for s,sg in((a,-1),(b,1)): # gables
        n=max(3,int(rise/1.1)); 
        for off,m,g in((.13,wmat,sg),(-.13,'innen',-sg)):
            for j in range(n):
                y=[rise*j/n,rise*(j+1)/n]; w=[W2*(1-q/rise) for q in y]; mid=(c0+c1)/2; k=4; pts=[P('z' if ax=='x' else 'x',s+sg*off,mid-w[i]+2*w[i]*q/k,Hb+y[i],0) for i in(0,1) for q in range(k+1)]; I=[]
                for q in range(k): I+=[q,q+1,q+k+2,q,q+k+2,q+k+1]
                pts=np.array(pts); 
                if np.cross(pts[1]-pts[0],pts[k+1]-pts[0])@np.array(P('z' if ax=='x' else 'x',0,0,0,g))<0: I=I[::-1]
                V.add(m,pts,I,np.tile(np.array(P('z' if ax=='x' else 'x',0,0,0,g),float),(len(pts),1)))
def huelle(x0,z0,x1,z1,y0,Hb,mat,seed,dmg=.4,step=2.5,roofing='sattel',rise=2.8,ax=None,skip='',perch=(),low=False,burnt=0.,fl=2.95,known=()):
    """the outside of a house from y0 up: hollow, windows whole or broken, shell holes, floors inside, a roof with gaps. perch = (side, along): an open window with a place to shoot from"""
    r=np.random.RandomState(seed); global rnd; keep,rnd=rnd,r; n=max(1,int(round((Hb-y0)/fl))); fl=(Hb-y0)/n; skip+='w'*(x0<=X0)+'o'*(x1>=X1)+'n'*(z0<=Z0)+'s'*(z1>=Z1)
    for ax_,c,a,b,sg,k in(('x',z0,x0,x1,-1,'n'),('x',z1,x0,x1,1,'s'),('z',x0,z0,z1,-1,'w'),('z',x1,z0,z1,1,'o')):
        if k in skip: continue
        m=max(1,int((b-a-.8)/step)); q=(b-a)/m; ops=[]; bl=[]
        for j in range(n):
            for i in range(m):
                y=y0+j*fl+(.85 if not(low and j==0) else 1.0); s=a+q*(i+.5); P_=next((p for p in perch if p[0]==k and abs(p[1]-s)<q*.5 and j==(p[2] if len(p)>2 else 0)),None)
                if P_ is not None: s=P_[1]
                if low and j==0 and (i==m//2 and r.rand()<.7): ops.append((s-.55,s+.55,.05,2.2,'tuer')); continue
                h=1.45; ops.append((s-.55,s+.55,y,y+h,'perch' if P_ is not None else 'brand' if r.rand()<burnt else r.choice(['heil','bruch','brett','vorhang'],p=[.30,.42,.14,.14] if not(low and j==0) else [.0,.0,.85,.15])))
        for _ in range(r.poisson(dmg*(b-a)*(Hb-y0)/42)): # shells
            s,y=r.uniform(a+.6,b-.6),r.uniform(y0+(.8 if not low else 3.6),Hb+.3); R=r.uniform(.45,1.35); bl.append((s,y,R,R*r.uniform(1.35,1.9))); SOOT.append((*P(ax_,c,s,y,sg*.2),R*2.0,.28))
        for _ in range(r.poisson((.5+dmg)*(b-a)*(Hb-y0)/30)): bl.append((r.uniform(a,b),r.uniform(y0,Hb) if r.rand()<.6 else y0+r.uniform(0,.8),0,r.uniform(.35,1.5))) # plaster gone
        bl=[q_ for q_ in bl if not any(o[4]=='perch' and abs(o[0]+.55-q_[0])<q_[2]+1.2 and abs(o[2]+.7-q_[1])<q_[2]+1.6 for o in ops) or q_[2]==0]
        wand(ax_,c,a,b,y0,Hb,sg,mat,ops=[o[:4] for o in ops],blobs=bl,seed=seed,step=1.6)
        for o in ops:
            gone_=any(np.hypot((o[0]+.55)-q_[0],(o[2]+.7)-q_[1])<q_[2]*.9+.2 for q_ in bl)
            if o[4]=='tuer': # a heavy door, shut
                with fein(): bx('wood',P(ax_,c,o[0],.05,-.04),P(ax_,c,o[1],2.2,.04),.01,1.2); bx('stone',P(ax_,c,o[0]-.15,0,0),P(ax_,c,o[1]+.15,.12,sg*.5),.01,2)
            elif not gone_ and o[4]!='perch': fuell(ax_,c+sg*.15,o[0]+.55,o[2],1.1,o[3]-o[2],sg,o[4])
            if low and o[2]<2.5 and o[4]!='tuer': face(ax_,c-sg*.12,o[0],o[1],o[2],o[3],sg,'dunkel',3)
        einschuesse(ax_,c+sg*.15,a,b,y0,min(Hb,y0+5),sg,int((b-a)*(.2+dmg*.5)),[o[:4] for o in ops])
        if y0<.1: pb('sockel',P(ax_,c,a,0,sg*.15),P(ax_,c,b,.45,sg*.20),2.5)
        with fein(): pb('sims',P(ax_,c,a,Hb-.22,sg*.15),P(ax_,c,b,Hb-.02,sg*.27),2.5); pb('sims',P(ax_,c,a,y0+(fl if low else 0)+.0,sg*.15),P(ax_,c,b,y0+(fl if low else 0)+.14,sg*.22),2.5)
    for j in range(1 if low else 0,n):
        y=y0+j*fl; quad('dachstuhl',(x0+.15,y+.02,z1-.15),(x1-x0-.3,0,0),(0,0,z0-z1+.3),2.5)
        if j: quad('innen',(x0+.15,y-.12,z0+.15),(x1-x0-.3,0,0),(0,0,z1-z0-.3),3)
    ax=ax or('x' if x1-x0>=z1-z0 else 'z')
    if roofing=='sattel':
        a,b=(x0,x1) if ax=='x' else (z0,z1); bl=[(int(r.choice([-1,1])),r.uniform(a+1,b-1),r.uniform(.15,.9),r.uniform(.6,1.9)) for _ in range(r.poisson(1.0+dmg*3.5))]; quad('dachstuhl',(x0+.1,Hb-.02,z1-.1),(x1-x0-.2,0,0),(0,0,z0-z1+.2),2.5); dach(x0-.15,z0-.15,x1+.15,z1+.15,Hb,ax,rise,'dachziegel',bl,mat,seed)
    elif roofing=='flach': roof(x0-.15,z0-.15,x1+.15,z1+.15,Hb,mat)
    else: # burnt off: a few black beams
        for i in range(int((x1-x0+z1-z0)/3)):
            p=np.array([r.uniform(x0+.5,x1-.5),Hb+r.uniform(-.5,.2),r.uniform(z0+.5,z1-.5)]); V.merge((lambda q_:(FK.kasten(q_,'verkohlt',(r.uniform(2,min(5,x1-x0-1)),.14,.12)),q_)[1])(B()),T(p,(r.uniform(-20,20),r.uniform(0,180),r.uniform(-28,28))))
    rnd=keep
PERCH=[]
def hochstand(x0,z0,x1,z1,y0,Hb,side,s,yaw=180,j=0,fl=2.95):
    """solids of an upper storey with one open window, and the place behind it"""
    n=max(1,int(round((Hb-y0)/fl))); f=(Hb-y0)/n; y=y0+j*f; ax,c,a,b,sg={'n':('x',z0,x0,x1,-1),'s':('x',z1,x0,x1,1),'w':('z',x0,z0,z1,-1),'o':('z',x1,z0,z1,1)}[side]
    if y>.1: solid((x0-.15,0 if y0<.1 else y0,z0-.15),(x1+.15,y,z1+.15))
    if y+f<Hb-.1: solid((x0-.15,y+f,z0-.15),(x1+.15,Hb,z1+.15))
    for A,C,p,q,g in(('x',z0,x0,x1,'n'),('x',z1,x0,x1,'s'),('z',x0,z0,z1,'w'),('z',x1,z0,z1,'o')):
        if g!=side: solid(P(A,C,p,y,-.15),P(A,C,q,y+f,.15)); continue
        solid(P(A,C,p,y,-.15),P(A,C,s-.55,y+f,.15)); solid(P(A,C,s+.55,y,-.15),P(A,C,q,y+f,.15)); solid(P(A,C,s-.55,y,-.15),P(A,C,s+.55,y+.85,.15)); solid(P(A,C,s-.55,y+2.3,-.15),P(A,C,s+.55,y+f,.15))
    p=P(ax,c,s,y+.02,-sg*.85); PERCH.append([round(float(p[0]),2),round(float(p[1]),2),round(float(p[2]),2),yaw]); return PERCH[-1]
def klotz(x0,z0,x1,z1,Hb,mat,seed,dmg=.45,roofing='sattel',perch=(),solid_=True,**k):
    """a house nobody can enter"""
    HOUSES.append((x0,z0,x1,z1)); huelle(x0,z0,x1,z1,0,Hb,mat,seed,dmg,2.5,roofing,low=True,perch=[(p[0],p[1],p[2]) for p in perch],**k)
    if not perch: solid((x0-.15,0,z0-.15),(x1+.15,Hb,z1+.15)); return
    return hochstand(x0,z0,x1,z1,0,Hb,*perch[0][:2],j=perch[0][2])
def ruine(x0,z0,x1,z1,Hb,mat,seed,floor=True,cols=2.5):
    """four walls without a roof, broken off ragged; one can walk through and take cover"""
    global rnd; r=np.random.RandomState(seed); keep,rnd=rnd,r
    for ax,c,a,b,sg in(('x',z0,x0,x1,-1),('x',z1,x0,x1,1),('z',x0,z0,z1,-1),('z',x1,z0,z1,1)):
        m=max(1,int((b-a)/2.7)); q=(b-a)/m; ops=[]; n=int(np.ceil(Hb/3))
        for j in range(n):
            for i in range(m): s=a+q*(i+.5); ops.append((s-.55,s+.55,.0,2.2) if j==0 and r.rand()<.42 else (s-.55,s+.55,.9+j*3,2.4+j*3))
        if not any(o[2]==0 for o in ops): o=ops[r.randint(m)]; ops.remove(o); ops.append((o[0],o[1],0.,2.2))
        k=int((b-a)/1.1)+1; prof=Hb*(.22+.78*np.clip(np.interp(np.linspace(0,1,k),np.linspace(0,1,5),r.uniform(.0,1.,5))+r.uniform(-.1,.1,k),0,1)); prof[0]=max(prof[0],Hb*r.uniform(.4,1)); prof[-1]=max(prof[-1],Hb*r.uniform(.4,1)); us=np.linspace(a,b,k)
        bl=[(r.uniform(a,b),r.uniform(1,Hb),r.uniform(.3,1.0),0) for _ in range(int((b-a)/4))]; bl=[(s,y,R,R*1.7) for s,y,R,_ in bl]+[(r.uniform(a,b),r.uniform(0,Hb),0,r.uniform(.6,1.9)) for _ in range(int((b-a)/2.2))]
        # the broken edge: a row of brick-wide openings above the profile
        st=.29; e=[]; hh=np.interp(np.arange(a,b,st),us,prof); hh=np.round((hh+r.normal(0,.16,len(hh)))/.145)*.145
        for i,h in enumerate(hh): 
            if h<Hb-.05: e.append((a+i*st,min(a+(i+1)*st,b),max(h,.25),Hb+1))
        wand(ax,c,a,b,0,Hb,sg,mat,'innen','ziegelwand',ops+e,bl,.36,seed=seed,mop='ziegelwand',step=1.5,fineu=.29,finev=.145)
        for u0 in np.arange(a,b-.05,cols): # solids by the column
            u1=min(u0+cols,b); mid=(u0+u1)/2; top=min(float(np.mean(hh[int((u0-a)/st):max(int((u0-a)/st)+1,int((u1-a)/st))])),Hb); cut=[o for o in ops if o[0]<u1-.02 and o[1]>u0+.02 and o[2]<3]; ed=sorted({u0,u1,*[float(np.clip(x,u0,u1)) for o in cut for x in o[:2]]})
            for v0,v1 in zip(ed,ed[1:]):
                if v1-v0<.06: continue
                o=[o for o in cut if o[0]<(v0+v1)/2<o[1]]
                if not o: solid(P(ax,c,v0,0,-.18),P(ax,c,v1,max(top,.25),.18)); continue
                if o[0][2]>0: solid(P(ax,c,v0,0,-.18),P(ax,c,v1,min(o[0][2],top),.18))
                if top>o[0][3]+1.: solid(P(ax,c,v0,o[0][3],-.18),P(ax,c,v1,top,.18))
        SOOT.append((*P(ax,c,r.uniform(a,b),Hb*.6,0),3.5,.5)); einschuesse(ax,c+sg*.18,a,b,0,3.5,sg,int((b-a)*.6),ops)
        for i in range(int((b-a)*.9)): s=r.uniform(a,b); p=P(ax,c,s,0,r.choice([-1,1])*r.uniform(.3,1.3)); item(r.choice(['ziegel','ziegel2','scherben']),p[0],p[2],None,r.uniform(.8,1.2),0.)
    rnd=keep
def huegel(x,z,rx,rz,h,seed,mat='schutt',rot=0.,sol=True,extra=True):
    """a heap of rubble that gives cover"""
    r=np.random.RandomState(seed); n,m=16,6; P_=[[0,h*r.uniform(.85,1.05),0]]; ph=r.rand(6)*6.28; R=T((0,0,0),(0,rot,0))[:3,:3]
    for j in range(1,m+1):
        t=j/m
        for i in range(n): a=6.283*i/n; q=1+.16*np.sin(2*a+ph[0])+.11*np.sin(5*a+ph[1])+.06*np.sin(9*a+ph[2]); P_.append([np.cos(a)*rx*t*q,h*(1-t**1.35)*(1+.22*np.sin(3*a+ph[3]+t*4)+r.normal(0,.07))-(.06 if j==m else 0),np.sin(a)*rz*t*q])
    I=[]
    for i in range(n): k=(i+1)%n; I+=[0,1+k,1+i]; [I.extend([1+n*l+i,1+n*l+k,1+n*(l+1)+k,1+n*l+i,1+n*(l+1)+k,1+n*(l+1)+i]) for l in range(m-1)]
    P_=np.array(P_)@R.T+[x,float(hat(x,z)),z]; nr=smooth_normals(P_.astype(np.float32),np.array(I)); V.add(mat,P_,I,nr,(P_[:,[0,2]]-[x,z])*np.sqrt(1+(h*1.5/min(rx,rz))**2)+[x,z])
    if sol:
        y=float(hat(x,z)); w=np.abs(R@np.array([rx,0,0]))+np.abs(R@np.array([0,0,rz]))
        for f,g in(((.70,.64),.60),((.42,.42),.92)) if h>.85 else (((.62,.62),.62),): solid((x-w[0]*f[0],y,z-w[2]*f[1]),(x+w[0]*f[0],y+h*g,z+w[2]*f[1]),'soft')
    if extra:
        for i in range(int(6+rx*rz*3)):
            a=r.rand()*6.28; q=r.uniform(.1,1.15); p=R@np.array([np.cos(a)*rx*q,0,np.sin(a)*rz*q]); yy=max(0,h*(1-min(q,1)**1.35)*.92); k=r.choice(['ziegel','ziegel2','brocken','balken','scherben'],p=[.38,.24,.17,.09,.12]); item(k,x+p[0],z+p[2],r.rand()*6.28,r.uniform(.7,1.15),float(hat(x+p[0],z+p[2]))+yy-(.05 if k=='brocken' else 0))
def cut(b,k): # part of a builder
    return b
# ---------- houses with rooms ----------
hs=FS_[FS_.index('def house('):FS_.index('def slamp(')]
hs=hs.replace("else: face(ax,c+sg*t/2,u-(.13 if u==a else 0),v+(.13 if v==b else 0),y0,y1 if y1<H else H+.05,sg,mat,.9)","else: pass").replace("for u,v,y0,y1,k in ops: frame(ax,c,u,v,y0,y1,k,t)","for u,v,y0,y1,k in ops: rahmen(ax,c,u,v,y0,y1,k,t,1 if q[0] is None else -1)").replace("sg=1 if q[0] is None else -1; face(ax,c+sg*.13,a-.13,b+.13,H+.05,Hb,sg,mat,1.8); pb('sims',P(ax,c,a-.13,H+.05,sg*.12),P(ax,c,b+.13,H+.2,sg*.21))","sg=1 if q[0] is None else -1; aussen(ax,c,a-.13,b+.13,sg,mat,ops,seed)")
_a=hs.index("                        solid(P(ax,c,u-(.13"); _b=hs.index("\n",_a); hs=hs[:_a]+'''                        for q0,q1 in((y0,min(y1,2.35)),(max(y0,2.35),y1)):
                            if q1-q0>.26 and (ext or q0<2.3): solid(P(ax,c,u-(.13 if ext and u==a else 0),q0,-t/2),P(ax,c,v+(.13 if ext and v==b else 0),min(q1,H),t/2))'''+hs[_b:]
hs=hs[:hs.index("    storeys(X0_-.13")]+"    return X0_-.13,Z0_-.13,X1_+.13,Z1_+.13\n"; hs=hs.replace(",ROOMS[k][4],.45)",",ROOMS[k][4],.9)").replace("(0,0,r[1]-r[3]),.3)","(0,0,r[1]-r[3]),.6)").replace("(0,0,r[3]-r[1]),.6)","(0,0,r[3]-r[1]),1.)"); exec(hs)
_frame=frame
def rahmen(ax,c,a,b,y0,y1,k,t,sg=1):
    if k=='w': # no pane left: frames, splinters, some boards
        with fein(): 
            for q in((a,y0,b,y0+.05),(a,y1-.05,b,y1)): pb('trim',P(ax,c,q[0],q[1],-t/2-.01),P(ax,c,q[2],q[3],t/2+.01),2)
            for s in(a,b-.05): pb('trim',P(ax,c,s,y0,-t/2-.01),P(ax,c,s+.05,y1,t/2+.01),2)
        fuell(ax,c,(a+b)/2,y0+.05,b-a-.1,y1-y0-.1,sg,'bruch')
        if rnd.rand()<.38:
            for i in range(2): y=y0+(y1-y0)*(.2+.28*i+rnd.uniform(-.04,.04)); nagel(ax,c+sg*(t/2+.02),(a+b)/2,y,sg,'bretter',b-a+.4,.2,rnd.uniform(-4,4)); solid(P(ax,c,a,y-.1,-.05),P(ax,c,b,y+.1,.05),'soft') if i else None
        return
    if b-a>DW+.05: # a breach
        for s,q in((a,1),(b,-1)):
            y=0
            while y<y1: h=rnd.choice([.13,.26]); w=rnd.uniform(0,.24); pb('ziegelwand',P(ax,c,s-q*.02,y,-t/2+.012),P(ax,c,s+q*w,min(y+h,y1),t/2-.012),3); y+=h
        s=a
        while s<b: w=rnd.uniform(.2,.4); h=rnd.uniform(0,.26); pb('ziegelwand',P(ax,c,s,y1-h,-t/2+.012),P(ax,c,min(s+w,b),y1+.02,t/2-.012),3); s+=w
        for i in range(int((b-a)*3)): p=P(ax,c,rnd.uniform(a-.4,b+.4),0,rnd.uniform(-1.3,1.3)); item(['ziegel','ziegel2','scherben'][rnd.randint(3)],p[0],p[2],None,rnd.uniform(.7,1.1),0.)
        return
    _frame(ax,c,a,b,y0,y1,k,t)
def aussen(ax,c,a,b,sg,mat,ops,seed):
    bl=[(rnd.uniform(a,b),rnd.uniform(0,3),0,rnd.uniform(.3,1.2)) for _ in range(int((b-a)/2.4))]+[((o[0]+o[1])/2+rnd.uniform(-.3,.3),(o[2]+o[3])/2,0,1.6+(o[1]-o[0])*.4) for o in ops if o[1]-o[0]>DW+.05]
    wand(ax,c,a,b,0,H+.05,sg,mat,ops=[o[:4] for o in ops],blobs=bl,t=TE,seed=seed,inner=False,step=1.1); einschuesse(ax,c+sg*TE/2,a,b,.1,H,sg,int((b-a)*.8),[o[:4] for o in ops]); pb('sockel',P(ax,c,a,0,sg*.13),P(ax,c,a,.001,sg*.13)) if False else None
    p=sorted([o for o in ops if o[2]==0]); s=a
    for o in p+[(b,b)]: 
        if o[0]-s>.1: pb('sockel',P(ax,c,s,0,sg*.13),P(ax,c,o[0]-(.08 if o[0]<b else 0),.4,sg*.17),2.5)
        s=o[1]+.08
WANDM=['plaster_grey','plaster_cream','plaster_warm','plaster_blue','plaster_green','tapete','walltile','brick_in']; BODM={'parquet':('parquet','wood'),'lino':('lino','tile'),'tile_floor':('tile_floor','tile'),'concrete':('concrete','tile')}
NAMEN=['Stube','Küche','Schlafzimmer','Kammer','Werkstatt','Büro','Lagerraum','Waschküche']
def haus(id,x0,z0,x1,z1,ax,Hb,mat,seed,north,south,cor,ext=('lo','hi'),win=True,breach=(),dmg=.4,roofing='sattel',perch=(),rise=2.8,burnt=.08,names=None,links=(),mehr=()):
    """a house of rooms on both sides of a corridor. ax = way the corridor runs; north/south = inner cuts of the two rows; cor=(from,to) across; ext = ends with a door; breach = (row, along, width)"""
    a0,a1,c0,c1=(x0,x1,z0,z1) if ax=='x' else (z0,z1,x0,x1); r=np.random.RandomState(seed); R=lambda a,b,c,d:(a,c,b,d) if ax=='x' else (c,a,d,b); rooms={}; doors=[]; wins=[]; opens=[]; n=0; cid=f'{id}_flur'; oa='z' if ax=='x' else 'x'
    rooms[cid]=(*R(a0,a1,*cor),r.choice(['plaster_cream','plaster_green','plaster_grey']),*BODM[r.choice(['lino','tile_floor'])],'Flur'); rows=[]
    for w,(cuts,lo,hi) in enumerate(((north,c0,cor[0]),(south,cor[1],c1))):
        e=[a0,*cuts,a1]; ids=[]
        if hi-lo<.1: rows.append([]); continue
        for i,(p,q) in enumerate(zip(e,e[1:])):
            nm=(names or NAMEN)[(n+(0 if names else seed))%len(names or NAMEN)]; k=f'{id}_{n}'; fl=BODM['tile_floor' if nm in('Küche','Waschküche') else 'concrete' if nm in('Werkstatt','Lagerraum') else r.choice(['parquet','parquet','lino'])]; rooms[k]=(*R(p,q,lo,hi),'walltile' if nm in('Küche','Waschküche') else 'brick_in' if nm in('Werkstatt','Lagerraum') else r.choice(WANDM[:6]),*fl,nm); n+=1; ids.append(k)
            s=np.clip((p+q)/2+r.uniform(-.25,.25)*(q-p),p+.85,q-.85); doors.append((f'{id}d{len(doors)}',ax,cor[w],round(float(s),2),cid,k,1 if w else -1,int(r.choice([-1,1]))))
            br=[b for b in breach if b[0]==w and p<b[1]<q]; ow=(w,p,q)
            if br: opens.append((ax,lo if w==0 else hi,br[0][1],br[0][2],2.35))
            elif win:
                for s in ([(p+q)/2] if q-p<4.6 else [p+(q-p)*.27,p+(q-p)*.73]): wins.append((ax,lo if w==0 else hi,round(float(s),2),1.2,.9,2.35))
            for end,s in((0,a0),(len(e)-2,a1)):
                if i==end and win and hi-lo>2.4 and not any(b[0]==('lo' if s==a0 else 'hi')+str(w) for b in breach): wins.append((oa,s,round((lo+hi)/2,2),1.2,.9,2.35))
                bb=[b for b in breach if b[0]==('lo' if s==a0 else 'hi')+str(w)]
                if i==end and bb: opens.append((oa,s,round((lo+hi)/2,2),bb[0][2],2.35))
        for i in range(len(ids)-1):
            if (w,i) in links or r.rand()<.35: s=np.clip((lo+hi)/2+r.uniform(-.6,.6),lo+.9,hi-.9); doors.append((f'{id}d{len(doors)}',oa,e[i+1],round(float(s),2),ids[i],ids[i+1],1,1))
        rows.append(ids)
    for k,s in(('lo',a0),('hi',a1)):
        if k in ext: doors.append((f'{id}d{len(doors)}',oa,s,round((cor[0]+cor[1])/2,2),'aussen',cid,1 if k=='lo' else -1,1))
    for w,i,s in mehr: # more doors to the outside
        wins=[q_ for q_ in wins if not(q_[0]==ax and q_[1]==(c0 if w==0 else c1) and abs(q_[2]-s)<1.4)]; doors.append((f'{id}d{len(doors)}',ax,c0 if w==0 else c1,s,'aussen',rows[w][i],1 if w==0 else -1,1))
    B_=house(rooms,doors,wins,opens,Hb,mat,seed); huelle(*B_,H+.05,Hb,mat,seed,dmg,2.5,roofing,rise,perch=[(p[0],p[1],p[2]) for p in perch],burnt=burnt)
    if perch: solid((B_[0],H-.05,B_[1]),(B_[2],H+.05,B_[3])); hochstand(*B_,H+.05,Hb,*perch[0][:2],yaw=perch[0][3] if len(perch[0])>3 else 180,j=perch[0][2])
    else: solid((B_[0],H+.05,B_[1]),(B_[2],Hb,B_[3])) if False else None
    if not perch: # one body above the rooms
        SOLID[:]=[s for s in SOLID if not(s[0]>=B_[0]-.01 and s[3]<=B_[2]+.01 and s[2]>=B_[1]-.01 and s[5]<=B_[3]+.01 and s[1]>=H)]; solid((B_[0],H,B_[1]),(B_[2],Hb,B_[3]))
    return rooms,doors
def frei(rm,doors,x,z,rad=.55):
    """is this place clear of the doors and walls of the room?"""
    a,b,c,d=rm[:4]
    if not(a+rad<x<c-rad and b+rad<z<d-rad): return False
    return all(np.hypot(x-(q[3] if q[1]=='x' else q[2]),z-(q[2] if q[1]=='x' else q[3]))>1.25+rad*.4 for q in doors)
def moebel(rooms,doors,seed):
    """what people left behind: furniture along the walls, some of it thrown over, plaster and bricks on the floor"""
    global rnd; keep=rnd; r=rnd=np.random.RandomState(seed)
    for k,rm in rooms.items():
        a,b,c,d,nm=*rm[:4],rm[7]; mid=((a+c)/2,(b+d)/2); used=[]
        for i in range(int((c-a)*(d-b)/2.6)): x,z=r.uniform(a+.3,c-.3),r.uniform(b+.3,d-.3); item(r.choice(['scherben','ziegel','scherben','scherben']),x,z,None,r.uniform(.6,1.05),0.002)
        if nm=='Flur': 
            continue
        wall=[(x,b,0) for x in np.arange(a+.95,c-.9,.45)]+[(x,d,180) for x in np.arange(a+.95,c-.9,.45)]+[(a,z,90) for z in np.arange(b+.95,d-.9,.45)]+[(c,z,-90) for z in np.arange(b+.95,d-.9,.45)]; r.shuffle(wall)
        def an(f,w,dp,n=1):
            for x,z,rot in wall:
                q=T((0,0,0),(0,rot,0))[:3,2]; px,pz=x+q[0]*(dp/2+.12),z+q[2]*(dp/2+.12); hw=(w/2,dp/2) if rot in(0,180) else (dp/2,w/2)
                if not(a+.1<=px-hw[0] and px+hw[0]<=c-.1 and b+.1<=pz-hw[1] and pz+hw[1]<=d-.1): continue
                if any(abs(px-u[0])<hw[0]+u[2]+.15 and abs(pz-u[1])<hw[1]+u[3]+.15 for u in used): continue
                bad=False
                for q_ in doors+[(0,o[0],o[1],o[2]) for o in OPEN+[w_ for w_ in WIN if w_[4]<.95 and f is not None and dp<.7 and False]]:
                    dx,dz=(q_[3],q_[2]) if q_[1]=='x' else (q_[2],q_[3])
                    if abs(dx-px)<hw[0]+.95 and abs(dz-pz)<hw[1]+.95: bad=True
                if bad: continue
                pt(f() if callable(f) else f,px,pz,int(rot)); used.append((px,pz,*hw)); n-=1
                if n<=0: return
        with fein():
            if nm=='Küche': an(cabinet(2.0,.9,.6,'white',3,1),2.0,.6); an(herd(),.6,.6); an(table(1.2,.75,.75),1.2,.75); an(chair(),.45,.45,2); an(shelf(1.,1.9,.3,seed),1.,.3)
            elif nm in('Schlafzimmer','Kammer'): an(bett('fabric_grey' if r.rand()<.5 else 'fabric_green',.95),.95,2.1); an(cabinet(1.1,1.95,.55),1.1,.55); an(chair(),.45,.45); an(cabinet(.9,.85,.4),.9,.4)
            elif nm in('Werkstatt','Lagerraum'): an(werkbank(2.2,seed),2.2,.75); an(regal(1.8,seed),1.8,.5,2); an(crate(.8),.85,.85,2); an(barrel(),.6,.6,2)
            elif nm=='Waschküche': an(waschb(),.6,.45,2); an(regal(1.2,seed+3),1.2,.5); an(crate(.6),.65,.65)
            elif nm in('Büro','Funkraum','Lage','Schreibstube'): an(table(1.5,.75,.75),1.5,.75); an(swivel(),.5,.55); an(shelf(1.2,2.1,.32,seed),1.2,.32); an(cabinet(1.2,1.3,.45,'metal',2,4),1.2,.45); an(crate(.6),.65,.65)
            else: an(sofa(1.9,'fabric_green' if r.rand()<.5 else 'leather'),1.95,.95); an(shelf(1.2,2.1,.32,seed),1.2,.32); an(cabinet(1.6,.9,.45),1.6,.45); an(table(.9,.9,.75),.9,.9); an(chair(),.45,.45,2)
        with fein(): # more along the walls, and something in the middle of large rooms
            an(crate(.55),.6,.6); an(cabinet(.8,1.1,.42),.8,.42); an(chair(),.45,.45)
            if (c-a)*(d-b)>17:
                x,z=mid[0]+r.uniform(-.5,.5),mid[1]+r.uniform(-.5,.5)
                if frei(rm,doors,x,z,.95) and not any(abs(x-u[0])<u[2]+1.3 and abs(z-u[1])<u[3]+1.3 for u in used): pt(table(1.4,.8,.75),x,z,int(r.choice([0,90]))); used.append((x,z,.7,.7)); pt(chair(),x+1.0,z+.1,int(r.choice([0,90,180])))
        if r.rand()<.55: # something lies on its side in the middle
            x,z=mid[0]+r.uniform(-.6,.6),mid[1]+r.uniform(-.6,.6)
            if frei(rm,doors,x,z,.7) and not any(abs(x-u[0])<u[2]+1 and abs(z-u[1])<u[3]+1 for u in used):
                with fein(): V.merge(chair()[0],T((x,.22,z),(90,r.uniform(0,360),r.uniform(-8,8)))); solid((x-.3,0,z-.3),(x+.3,.45,z+.3),'soft')
    rnd=keep
exec(open(HERE+f'/levels/{LEVEL}.py').read())
exec(open(HERE+'/front_bake.py').read())
