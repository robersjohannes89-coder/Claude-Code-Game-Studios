# PROTOTYPE - NOT FOR PRODUCTION
"""Builds the people from MakeHuman's CC0 assets. usage: humans.py <makehuman data> <asset base> <tex dir> <out assets dir>"""
import sys, json, numpy as np, os
from PIL import Image, ImageEnhance
from glb import *
MH,AS,TX,OUT=sys.argv[1:5]
def load_obj(p):
    V=[];U=[];F={};g='body'
    for l in open(p,errors='ignore'):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '): U.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f '):
            c=[(int(a.split('/')[0])-1,int(a.split('/')[1])-1 if '/' in a and a.split('/')[1] else 0) for a in l.split()[1:]]
            for k in range(1,len(c)-1): F.setdefault(g,[]).append((c[0],c[k],c[k+1]))
    return np.array(V),np.array(U if U else [[0,0]]),{k:np.array(v) for k,v in F.items()}
BV,BU,BF=load_obj(f'{MH}/3dobjs/base.obj')
def target(v,name,w=1.0):
    for l in open(f'{MH}/targets/macrodetails/{name}.target'):
        if l[0]=='#': continue
        a=l.split()
        if len(a)==4: v[int(a[0])]+=np.array([float(x) for x in a[1:]])*w
sk=json.load(open(f'{MH}/rigs/default.mhskel')); WJ=json.load(open(f'{MH}/rigs/default_weights.mhw'))['weights']
BN=list(sk['bones']); 
order=[];
def visit(b):
    if b in order: return
    p=sk['bones'][b]['parent']
    if p: visit(p)
    order.append(b)
for b in BN: visit(b)
NV=len(BV); W=np.zeros((NV,len(order)),np.float32)
for b,l in WJ.items():
    a=np.array(l); W[a[:,0].astype(int),order.index(b)]=a[:,1]
W/=np.maximum(W.sum(1,keepdims=True),1e-6)
KEEP=['root','spine04','spine02','neck01','head']+[x+s for s in('.L','.R') for x in('clavicle','upperarm01','lowerarm01','wrist','upperleg01','lowerleg01','foot')]
NAMES={'root':'hips','spine04':'spine','spine02':'chest','neck01':'neck','head':'head','clavicle':'clav','upperarm01':'uparm','lowerarm01':'loarm','wrist':'hand','upperleg01':'upleg','lowerleg01':'loleg','foot':'foot'}
nm=lambda b:NAMES[b.split('.')[0]]+b[len(b.split('.')[0]):].replace('.','_')
def kept(b):
    while b not in KEEP: b=sk['bones'][b]['parent']
    return b
RW=np.zeros((NV,len(KEEP)),np.float32)
for i,b in enumerate(order): RW[:,KEEP.index(kept(b))]+=W[:,i]
def kpar(b):
    p=sk['bones'][b]['parent']; return KEEP.index(kept(p)) if p else -1
def heads(v): return {b:v[sk['joints'][sk['bones'][b]['head']]].mean(0) for b in order}
def rot(ax,a):
    ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def curl(v,deg,sides='LR',thumb=None):
    """pose fingers with the full rig and bake; deg = (j1,j2,j3) for fingers 2-5"""
    H=heads(v); G={b:(np.eye(3),H[b].copy()) for b in order}
    for s in sides:
        w=H['wrist.'+s]; m2=H['finger2-1.'+s]; m5=H['finger5-1.'+s]; m3=H['finger3-1.'+s]
        n=np.cross(m2-w,m5-w); n/=np.linalg.norm(n)
        tip=H['finger1-3.'+s]
        # palm side is where the relaxed fingertips lean
        lean=(v[sk['joints'][sk['bones']['finger3-3.'+s]['tail']]].mean(0)-m3); 
        if np.dot(lean-(m3-w)*np.dot(lean,m3-w)/np.dot(m3-w,m3-w),n)<0: n=-n
        for f in range(1,6):
            R=np.eye(3)
            for j in range(1,4):
                b=f'finger{f}-{j}.{s}'; p=sk['bones'][b]['parent']
                if f==1:
                    a=(thumb or (10,15,20))[j-1]; t=H['finger1-3.'+s]-H['finger1-1.'+s]; ax=np.cross(t,(m3-w)*.4+n*1.0)
                else: a=deg[j-1]; t=H[f'finger{f}-2.{s}']-H[f'finger{f}-1.{s}']; ax=np.cross(t,n)
                Rp,tp=(np.eye(3),H[b]) if j==1 else (G[p][0],G[p][1]+G[p][0]@(H[b]-H[p]))
                G[b]=(Rp@rot(ax,np.radians(a)) if True else R,tp)
    o=np.zeros_like(v)
    for i,b in enumerate(order):
        w=W[:,i:i+1]
        if w.max()==0: continue
        o+=w*((v-H[b])@G[b][0].T+G[b][1])
    z=W.sum(1)<1e-4; o[z]=v[z]; return o
def body(sex,muscle='average',weight='average',race='caucasian',curl_=(20,25,20)):
    v=BV.copy(); target(v,f'{race}-{sex}-young'); target(v,f'universal-{sex}-young-{muscle}muscle-{weight}weight'); return curl(v,curl_)
def fit(v,mhclo):
    sc=np.ones(3);refs=[];mode=0;dele=set()
    for l in open(mhclo,errors='ignore'):
        a=l.split()
        if not a or a[0][0]=='#': continue
        if a[0] in('x_scale','y_scale','z_scale'): k='xyz'.index(a[0][0]); sc[k]=abs(v[int(a[1])][k]-v[int(a[2])][k])/float(a[3])
        elif a[0]=='verts': mode=1
        elif a[0]=='delete_verts': mode=2
        elif mode==1 and a[0].isdigit():
            refs.append(([int(a[0])]*3,[1,0,0],[0,0,0]) if len(a)==1 else ([int(x) for x in a[:3]],[float(x) for x in a[3:6]],[float(x) for x in a[6:9]] if len(a)>8 else [0,0,0]))
        elif mode==2:
            i=0
            while i<len(a):
                if not a[i].isdigit(): break
                if i+2<len(a) and a[i+1]=='-': dele.update(range(int(a[i]),int(a[i+2])+1)); i+=3
                else: dele.add(int(a[i])); i+=1
    R=np.array([r[0] for r in refs]);w=np.array([r[1] for r in refs]);d=np.array([r[2] for r in refs])
    p=(v[R]*w[:,:,None]).sum(1)+d*sc; rw=(RW[R]*np.clip(w,0,None)[:,:,None]).sum(1)
    return p,rw,dele
def finer(v,uv,f,rw):
    """one step of Phong tessellation: every triangle becomes four, the new points bulge out to the curve the normals describe"""
    n=smooth_normals(v.astype(np.float32),f[:,:,0].reshape(-1)); pj=lambda p,q:p-((p-v[q])*n[q]).sum(-1,keepdims=True)*n[q]
    def mids(k):
        e=np.sort(np.concatenate([f[:,(0,1),k],f[:,(1,2),k],f[:,(2,0),k]]),1); return np.unique(e,axis=0,return_inverse=True)
    ev,iv=mids(0); eu,iu=mids(1); iv=iv.reshape(3,-1); iu=iu.reshape(3,-1); m=(v[ev[:,0]]+v[ev[:,1]])/2; m=m*.25+.75*(pj(m,ev[:,0])+pj(m,ev[:,1]))/2
    V=np.concatenate([v,m]); U=np.concatenate([uv,(uv[eu[:,0]]+uv[eu[:,1]])/2]); R=np.concatenate([rw,(rw[ev[:,0]]+rw[ev[:,1]])/2]); ab,bc,ca=[np.stack([iv[k]+len(v),iu[k]+len(uv)],1) for k in range(3)]; A,B_,C=f[:,0],f[:,1],f[:,2]
    return V,U,np.concatenate([np.stack(t,1) for t in((A,ab,ca),(ab,B_,bc),(ca,bc,C),(ab,bc,ca))]),R
def mk(mat,v,uv,f,rw,fine_=False):
    """f: tri array (n,3,2)"""
    if fine_: v,uv,f,rw=finer(v,uv,f,rw)
    key,inv=np.unique(f.reshape(-1,2),axis=0,return_inverse=True); inv=inv.reshape(-1)
    n=smooth_normals(v.astype(np.float32),f[:,:,0].reshape(-1))
    P=v[key[:,0]]*0.1; N=n[key[:,0]]; U=uv[key[:,1]].copy(); U[:,1]=1-U[:,1]
    w=rw[key[:,0]]; j=np.argsort(-w,1)[:,:4]; ww=np.take_along_axis(w,j,1); ww/=np.maximum(ww.sum(1,keepdims=True),1e-6)
    return Prim(mat,P,inv,N,U,joints=j,weights=ww)
def cloth(v,kind,name,mat):
    d=f'{AS}/{kind}/{name}'; o=[x for x in os.listdir(d) if x.endswith('.obj')][0]
    V,U,F=load_obj(f'{d}/{o}'); p,rw,dele=fit(v,f'{d}/{name}.mhclo'); return mk(mat,p,U,np.concatenate(list(F.values())),rw),dele
def rigid(b,bone):
    out=[]
    for p in b.prims():
        j=np.zeros((len(p.pos),4),int); j[:,0]=KEEP.index(bone); w=np.zeros((len(p.pos),4)); w[:,0]=1; p.joints=j;p.weights=w; out.append(p)
    return out
def person(out,sex,suit,shoes,hair,skin,muscle='average',weight='average',vest=False,helmet=False,mask=False,curl_=(20,25,20),police=False):
    if os.environ.get('ONLY') and out not in os.environ['ONLY'].split(): return json.load(open(f'{OUT}/people/meta.json'))[out]
    v=body(sex,muscle,weight,curl_=curl_); P=[];dele=set()
    for k,n,m in(('clothes',suit,'suit'),('clothes',shoes,'shoes'))[:2 if shoes else 1]+((('hair',hair,'hair'),) if hair and not helmet and not mask else ()):
        p,d=cloth(v,k,n,m); P.append(p); dele|=d if k=='clothes' else set()
    if not mask: P.append(cloth(v,'eyebrows','eyebrow001','brows')[0])
    f=BF['body']; keep=~np.array([[x in dele for x in t] for t in f[:,:,0]]).all(1)
    n=smooth_normals(v.astype(np.float32),f[:,:,0].reshape(-1)); H=heads(v)
    if police: # gloves and a neck cover: only the eyes stay bare
        fw=RW[:,[i for i,k in enumerate(KEEP) if 'finger' in k or 'wrist' in k or 'metacarpal' in k]].sum(1); hd_=(fw[f[:,:,0]]>.4).any(1); bare=(RW[:,KEEP.index('head')][f[:,:,0]]>.5).all(1)
        P.append(mk('glove',v+n*.03,BU*4,f[keep&hd_],RW)); P.append(mk('mask',v+n*.05,BU*np.array([4,4]),f[keep&~hd_&~bare],RW)); keep&=bare
    P.append(mk('skin',v,BU,f[keep],RW))
    eV,eU,eF=load_obj(f'{MH}/eyes/low-poly/low-poly.obj'); ep,erw,_=fit(v,f'{MH}/eyes/low-poly/low-poly.mhclo'); P.append(mk('eyes',ep,eU,np.concatenate(list(eF.values())),erw))
    hw=RW[:,KEEP.index('head')]+RW[:,KEEP.index('neck01')]
    eye=(v[BF['helper-l-eye'][:,:,0]].mean((0,1)),v[BF['helper-r-eye'][:,:,0]].mean((0,1)))
    if mask:
        m=v+n*0.055; fc=f[(hw[f[:,:,0]]>.85).all(1)]; c=v[fc[:,:,0]].mean(1); ey=eye[0][1]
        slit=(np.abs(c[:,1]-ey)<.17)&(np.abs(c[:,0])<.62)&(c[:,2]>eye[0][2]-.35)
        P.append(mk('mask',m,BU*np.array([4,4]),fc[~slit],RW))
    if vest:
        t=BF['helper-tights']; nt=smooth_normals(v.astype(np.float32),t[:,:,0].reshape(-1)); tw=RW[:,[KEEP.index(k) for k in('spine04','spine02','root','clavicle.L','clavicle.R')]].sum(1)
        c=v[t[:,:,0]].mean(1); lo=H['spine04'][1]+.25; hi=H['clavicle.L'][1]+.25; sx=abs(H['upperarm01.L'][0])
        ok=(tw[t[:,:,0]]>.8).all(1)&(c[:,1]>lo)&(c[:,1]<hi)&(np.abs(c[:,0])<sx*.93)
        ok&=~((c[:,1]>hi-1.15)&((np.abs(c[:,0])<.55)|(np.abs(c[:,0])>sx*.78)))
        P.append(mk('vest',v+nt*.34,BU*6,t[ok],RW))
        front=v[t[ok][:,:,0]].reshape(-1,3); zf=front[:,2].max()*.1+.03; y0=lo*.1; b=B()
        for i,x in enumerate((-.09,0,.09)):
            b.box('pouch',(x,y0+.12,zf+.012),(.078,.15,.045),.01,2); b.box('pouch',(x,y0+.19,zf+.016),(.08,.05,.05),.01,2)
        b.box('pouch',(0,y0+.29,zf-.01),(.24,.11,.035),.012,2)
        if police: # lettering on back and chest
            back=v[t[ok][:,:,0]].reshape(-1,3); mid=back[np.abs(back[:,0])<.7]; zb=mid[:,2].min()*.1-.034-.008; b.box('pouch',(0,y0+.27,zb+.004),(.30,.105,.02),.006,2)
            for w_,z_,s_,yy in((.28,zb-.0075,-1,y0+.27),(.19,zf+.0095,1,y0+.29)):
                hh=w_*.25; q=np.array([[-w_/2,-hh/2,0],[w_/2,-hh/2,0],[w_/2,hh/2,0],[-w_/2,hh/2,0]]); 
                if s_<0: q[:,0]*=-1
                pr=Prim('patch',(q+np.array([0,yy,z_])).astype(np.float32),np.array([0,1,2,0,2,3]),np.tile([0,0,float(s_)],(4,1)).astype(np.float32),np.array([[0,1],[1,1],[1,0],[0,0]],np.float32)); j=np.zeros((4,4),int); j[:,0]=KEEP.index('spine02'); ww=np.zeros((4,4)); ww[:,0]=1; pr.joints=j; pr.weights=ww; P.append(pr)
        P+=rigid(b,'spine02')
    if police: # knee pads
        for s in'LR':
            kn=[k for k in KEEP if k.startswith('lowerleg') and k.endswith('.'+s)][0]; q=H[kn]*.1; b=B(); b.box('pouch',(q[0],q[1]-.01,q[2]+.068),(.105,.15,.035),.014,3); b.box('pouch',(q[0],q[1]-.01,q[2]+.088),(.07,.09,.014),.006,2); P+=rigid(b,kn)
    if helmet:
        fc=f[(hw[f[:,:,0]]>.85).all(1)]; hv=v[np.unique(fc[:,:,0])]; top=hv[:,1].max(); cy=eye[0][1]+.35; up=hv[hv[:,1]>cy]
        cx=0;cz=(up[:,2].max()+up[:,2].min())/2; rx=np.abs(up[:,0]).max()+.24; rz=(up[:,2].max()-up[:,2].min())/2+.24; hy=top-cy+.24
        nn=48;mm=18;pp=[];ii=[]
        for a in range(mm+1):
            ph=np.pi/2*a/mm*1.0
            for q in range(nn+1):
                th=2*np.pi*q/nn; back=max(0,-np.sin(th)); side=abs(np.cos(th)); low=(-.55*back-.45*side**2) if a==0 else 0; fl=1+.05*(a==0)
                pp.append([cx+rx*np.cos(ph)**.8*np.cos(th)*fl,cy+hy*np.sin(ph)+low,cz+rz*np.cos(ph)**.8*np.sin(th)*fl])
        for a in range(mm):
            for q in range(nn): k=a*(nn+1)+q; ii+=[k,k+nn+2,k+1,k,k+nn+1,k+nn+2]
        b=B(); pp=np.array(pp)*.1; b.add('helmet',pp,ii); b.add('helmet',pp*np.array([.97,1,.97])+np.array([0,-.004,cz*.003]),np.array(ii).reshape(-1,3)[:,::-1].reshape(-1))
        b.box('pouch',(0,(cy+.55)*.1,(cz+rz)*.1+.004),(.045,.04,.02),.004,2)
        P+=rigid(b,'head')
    HK=heads(v); oy=min(p.pos[:,1].min() for p in P); hd=np.array([HK[b]*.1 for b in KEEP]); hd[:,1]-=oy
    for p in P: p.pos[:,1]-=oy
    hands={s:(HK['finger3-1.'+s]*.1-[0,oy,0]).tolist() for s in'LR'}
    hf={}
    for s in'LR':
        w=HK['wrist.'+s]; q=HK['finger3-1.'+s]-w; q/=np.linalg.norm(q); nn_=np.cross(HK['finger2-1.'+s]-w,HK['finger5-1.'+s]-w); nn_-=q*(nn_@q); nn_/=np.linalg.norm(nn_)
        t3=v[sk['joints'][sk['bones']['finger3-3.'+s]['tail']]].mean(0)-HK['finger3-1.'+s]
        if t3@nn_<0: nn_=-nn_
        hf[s]=[q.tolist(),nn_.tolist()]
    if police:
        for p in P:
            if p.mat in('vest','pouch','helmet','mask'): p.mat='p_'+p.mat
    write_glb(f'{OUT}/people/{out}.glb',{k:v for k,v in {'body':[p for p in P if p.mat not in('hair','brows')],'fine':[p for p in P if p.mat in('hair','brows')]}.items() if v},{"names":[nm(b) for b in KEEP],"parents":[kpar(b) for b in KEEP],"heads":hd})
    print(out,sum(len(p.idx)//3 for p in P),'tris h=',max(p.pos[:,1].max() for p in P)); return {'knuckle':hands,'hand':hf,'eye':float(eye[0][1]*.1-oy)}
def arms():
    v0=body('male','max','average',curl_=(0,0,0)); res={}
    for name,s,c,th in(('hand_grip','R',(62,72,48),(18,34,30)),('hand_fore','L',(38,50,34),(4,12,10))):
        v=curl(v0,c,s,th); H=heads(v0); w=H['wrist.'+s]; f=H['finger3-1.'+s]-w; f/=np.linalg.norm(f)
        n=np.cross(H['finger2-1.'+s]-w,H['finger5-1.'+s]-w); n/=np.linalg.norm(n); lean=v0[sk['joints'][sk['bones']['finger3-3.'+s]['tail']]].mean(0)-H['finger3-1.'+s]
        if np.dot(lean-f*np.dot(lean,f),n)<0: n=-n
        n-=f*np.dot(n,f); n/=np.linalg.norm(n)
        # canonical: -Z fingers, -Y palm
        R=np.stack([np.cross(-n,-f),-n,-f]); 
        p=((v-w)@R.T); hb=[i for i,b in enumerate(order) if b.endswith('.'+s) and(b.startswith('finger') or b.startswith('wrist') or b.startswith('metac'))]; fb=[i for i,b in enumerate(order) if b in('lowerarm01.'+s,'lowerarm02.'+s)]
        # straighten the forearm to run along +Z
        e=(H['lowerarm01.'+s]-w)@R.T; e/=np.linalg.norm(e); z=np.array([0,0,1.]); ax=np.cross(e,z); Rf=rot(ax,np.arccos(np.clip(e@z,-1,1))) if np.linalg.norm(ax)>1e-6 else np.eye(3)
        k=W[:,fb].sum(1,keepdims=True); p=p*(1-k)+(p@Rf.T)*k
        fc=BF['body']; wh=W[:,hb].sum(1); wa=wh+W[:,fb].sum(1)
        a=fc[(wa[fc[:,:,0]]>.6).all(1)]; nr=smooth_normals(p.astype(np.float32),fc[:,:,0].reshape(-1))
        zc=p[a[:,:,0]][:,:,2].mean(1)
        def pr(mat,vv,ff):
            q=mk(mat,vv,BU*np.array([5,5]),ff,RW,True); q.joints=q.weights=None; return q
        g=pr('glove',p+nr*.022,a[zc<.55]); sl=pr('sleeve',p+nr*(.10+.03*np.sin(p[:,2:3]*7+p[:,0:1]*3)),a[zc>.25])
        # cuff strap
        res[name]=[g,sl]
    write_glb(f'{OUT}/models/hands.glb',res); print('hands',{k:sum(len(p.idx)//3 for p in v) for k,v in res.items()})
def tex(src,dst,size=1024,ao=None,tint=(1,1,1),sat=1,br=1,alpha=False):
    im=Image.open(f'{TX}/{src}').convert('RGBA' if alpha else 'RGB').resize((size,size),Image.LANCZOS); a=np.asarray(im).astype(float)
    if ao: a[...,:3]*=(np.asarray(Image.open(f'{TX}/{ao}').convert('L').resize((size,size)))[...,None]/255.)**.8
    g=a[...,:3].mean(-1,keepdims=True); a[...,:3]=(g+(a[...,:3]-g)*sat)*np.array(tint)*br
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); im.save(f'{OUT}/people/{dst}',**({} if alpha else {'quality':90}))
if __name__=='__main__':
    M={}
    M['guard']=person('guard','male','male_casualsuit04','shoes01','short02','x',curl_=(45,50,35))
    M['shooter']=person('shooter','male','male_casualsuit06','shoes02','short04','x',curl_=(45,50,35),mask=True)
    M['heavy']=person('heavy','male','male_worksuit01','shoes02',None,'x',muscle='max',vest=True,helmet=True,mask=True,curl_=(45,50,35))
    M['hostage_f']=person('hostage_f','female','female_elegantsuit01','shoes04','ponytail01','x')
    M['hostage_m']=person('hostage_m','male','male_elegantsuit01','shoes02','short01','x')
    F=(45,50,35)
    M['sweater']=person('sweater','male','male_casualsuit01','shoes01','short04','x',curl_=F)
    M['striped']=person('striped','male','male_casualsuit03','shoes01','short01','x',muscle='max',curl_=F)
    M['jacket']=person('jacket','male','male_casualsuit05','shoes02','short02','x',curl_=F)
    M['woman']=person('woman','female','female_casualsuit01','shoes01','ponytail01','x',curl_=F)
    M['officer']=person('officer','male','male_casualsuit01','shoes02',None,'x',muscle='max',vest=True,helmet=True,mask=True,curl_=F,police=True)
    json.dump(M,open(f'{OUT}/people/meta.json','w')); arms()
    tex('male_casualsuit04_diffuse.png','guard_suit.jpg',ao='male_casualsuit04_ao.png',sat=.6,br=.75); tex('male_casualsuit04_normal.png','guard_suit_n.jpg')
    tex('male_casualsuit06_diffuse.png','shooter_suit.jpg',ao='male_casualsuit06_ao.png',sat=.4,br=.6); tex('male_casualsuit06_normal.png','shooter_suit_n.jpg')
    tex('male_worksuit01_diffuse.png','heavy_suit.jpg',ao='male_worksuit01_ao.png',sat=.25,br=.5); tex('male_worksuit01_normal.png','heavy_suit_n.jpg')
    tex('female_elegantsuit01_diffuse.png','hostage_f_suit.jpg',ao='female_elegantsuit01_ao.png',sat=.8,br=.95); tex('female_elegantsuit01_normal.png','hostage_f_suit_n.jpg')
    tex('male_elegantsuit01_diffuse.png','hostage_m_suit.jpg',sat=.9,br=.9)
    for a,b in(('young_lightskinned_male_diffuse','skin_a'),('middleage_lightskinned_male_diffuse','skin_b'),('young_lightskinned_female_diffuse','skin_f')): tex(a+'.png',b+'.jpg',sat=.85,br=.92)
    tex('male_casualsuit01_diffuse.png','sweater_suit.jpg',ao='male_casualsuit01_ao.png',sat=.35,br=.8); tex('male_casualsuit01_normal.png','sweater_suit_n.jpg')
    tex('male_casualsuit03_diffuse.png','striped_suit.jpg',ao='male_casualsuit03_ao.png',sat=.35,br=.65); tex('male_casualsuit03_normal.png','striped_suit_n.jpg')
    tex('male_casualsuit05_diffuse.png','jacket_suit.jpg',ao='male_casualsuit05_ao.png',sat=.45,br=.75); tex('male_casualsuit05_normal.png','jacket_suit_n.jpg')
    a=np.asarray(Image.open(f'{TX}/female_casualsuit01_diffuse.png').convert('RGB').resize((1024,1024))).astype(float).copy(); s=1024/416 # plain dark top: no print, no orange trim
    a[int(60*s):int(130*s),int(292*s):int(362*s)]=a[int(60*s):int(130*s),int(80*s):int(150*s)]; h=int(170*s); g=a.mean(-1,keepdims=True); top=np.zeros((1024,1024,1),bool); top[:h]=True; top[:,int(300*s):]=True; a=np.where(top,(70+(g-90)*.35)*np.array([.55,.42,.45]),(g+(a-g)*.35)*.55)
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{OUT}/people/woman_suit.jpg',quality=90); tex('female_casualsuit01_normal.png','woman_suit_n.jpg')
    from PIL import ImageDraw,ImageFont
    q=Image.new('RGB',(512,128),(14,16,20)); d=ImageDraw.Draw(q); ft=ImageFont.truetype(os.path.dirname(os.path.abspath(__file__))+'/../assets/fonts/'+[x for x in sorted(os.listdir(os.path.dirname(os.path.abspath(__file__))+'/../assets/fonts')) if x.endswith('.ttf')][0],112); bb=d.textbbox((0,0),'POLIZEI',font=ft); d.text((256-(bb[0]+bb[2])/2,64-(bb[1]+bb[3])/2),'POLIZEI',font=ft,fill=(205,208,205)); q.save(f'{OUT}/people/patch.jpg',quality=92)
    for a in('shoes01','shoes02','shoes04'): tex(a+'_diffuse.png',a+'.jpg',512,br=.8)
    for a,b in(('short02_diffuse','hair_guard'),('short01_diffuse','hair_m0'),('ponytail01_diffuse','hair_f'),('eyebrow001','brows')): tex(a+'.png',b+'.png',1024 if a!='eyebrow001' else 256,alpha=True,br=.8)
    Image.open(f'{MH}/eyes/materials/brown_eye.png').convert('RGB').resize((256,256)).save(f'{OUT}/people/eyes.jpg',quality=92)
    # plain, dark shirts: cover the printed logos with cloth from just below them
    def shirt(f,patches,tint,k):
        a=np.asarray(Image.open(f'{OUT}/people/{f}')).astype(float).copy(); q=1024/750
        for x0,y0,x1,y1,dy in patches: x0,y0,x1,y1,dy=[int(v*q) for v in(x0,y0,x1,y1,dy)]; a[y0:y1,x0:x1]=a[y0+dy:y1+dy,x0:x1]
        t=int(300*q); g=a[:t].mean(-1,keepdims=True); a[:t]=np.clip((g-g.mean())*.8+g.mean(),0,None)*np.array(tint)*k; a[int(715*q):,int(620*q):]=30
        Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{OUT}/people/{f}',quality=90)
    shirt('guard_suit.jpg',[(368,74,472,176,98)],(.95,1.0,.92),.95); shirt('shooter_suit.jpg',[(148,84,222,122,40),(332,86,472,152,68)],(.92,.95,1.05),.55)
    h=Image.open(f'{TX}/short01_diffuse.png').convert('RGBA').resize((1024,1024),Image.LANCZOS); a=np.asarray(h).astype(float).copy(); g=a[...,:3].mean(-1,keepdims=True); a[...,:3]=g*np.array([.62,.52,.42]); Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{OUT}/people/hair_m.png')
    if os.path.exists(f'{OUT}/people/hair_m0.png'): os.remove(f'{OUT}/people/hair_m0.png')
