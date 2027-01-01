# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/front.py: a wood in the south (z 320..205), open ground (205..160), a trench (about 150), an invented town in the north (140..0).
def weg(pts,x,z):
    """distance to a line through points, and how far along"""
    x=np.asarray(x,float);z=np.asarray(z,float); best=np.full(np.shape(x),1e9)
    for (a,b),(c,d) in zip(pts,pts[1:]): t=np.clip(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1); best=np.minimum(best,np.hypot(x-a-(c-a)*t,z-b-(d-b)*t))
    return best
BACH=[(-12,262),(12,266),(30,259),(47,263),(66,256),(82,262),(101,256),(122,263),(141,258),(163,264),(180,257),(210,262)]
WEG=[(97,330),(93,303),(82,288),(66,279),(63,268),(74,253),(90,245),(102,233),(110,219),(106,205),(99,190),(97,172),(97,162)]
PFAD=[(158,330),(163,300),(152,284),(158,262),(150,240),(160,222),(176,210)]
GRABEN_W=[(24,214),(19,202),(13,192),(17,181),(11,171),(15,161)]; HOHLWEG=[(171,214),(178,204),(184,193),(180,182),(185,172),(181,161)]
KRATER=[(38,196,3.4,1.0),(47,184,2.6,.8),(33,177,3.0,.95),(56,171,3.6,1.05),(66,190,3.0,.9),(71,178,2.4,.7),(80,199,3.2,1.0),(84,184,3.4,1.0),(79,168,2.6,.8),(92,193,2.2,.6),(104,186,3.0,.95),(108,174,3.4,1.05),(113,197,2.6,.8),(121,183,3.2,.95),(129,172,2.8,.85),(133,193,3.4,1.0),(143,181,3.0,.95),(148,169,2.6,.8),(153,195,3.0,.95),(162,184,3.2,1.0),(166,172,2.8,.85),(26,166,2.6,.8),(44,204,2.6,.75),(126,205,3.0,.9),(96,204,2.0,.55),(58,201,2.4,.7),(141,204,2.2,.6),(90,175,2.0,.55),
 (70,226,2.8,.8),(128,228,3.0,.9),(48,222,2.6,.8),(88,217,2.4,.6),(145,218,2.6,.8)]
HUEGEL=[(30,236,17,3.2),(58,296,15,2.6),(140,238,15,2.8),(178,284,18,3.4),(118,292,13,2.2),(14,290,14,2.6),(76,232,8,1.6),(160,310,12,1.8),(186,236,14,3.0)]
_r=np.random.RandomState(31); KRATER+=[(a,b,c,c*.3) for a,b,c in zip(_r.uniform(8,190,60),_r.uniform(163,203,60),_r.uniform(1.5,2.2,60)) if all(np.hypot(a-k[0],b-k[1])>k[2]+c+.6 for k in KRATER) and abs(a-16)>8 and abs(a-179)>10 and abs(a-98)>4][:34]
def hoehe(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); wd=ss(203,224,z); fe=ss(158,172,z)*(1-wd)
    h=fe*(noise2(x,z,23,4)*.9-.45+noise2(x,z,8,6)*.16-.08)+ss(166,206,z)*.9+wd*(noise2(x,z,31,5)*4.6-1.6+noise2(x,z,12,7)*1.3-.65+noise2(x,z,5,9)*.34)
    for a,b,r,q in HUEGEL: h=h+dome(x,z,a,b,r,q,.12)
    h=h+wd*(ss(8,-3,x)+ss(186,197,x)+ss(312,320,z)*.6)*2.2 # the rim of the wood rises
    d=weg(BACH,x,z)+noise2(x,z,6,12)*.9; h=h-ss(9,2.5,d)*wd*.9-ss(2.7,1.1,d)*.75
    d=weg(WEG,x,z); k=ss(5,2.0,d)*ss(160,172,z); sm=ss(166,206,z)*.9+wd*(noise2(x,z,31,5)*4.6-1.6); h=h*(1-k*.8)+(sm-.12)*k*.8
    for p,w,dep,z0 in((GRABEN_W,3.4,1.55,158),(HOHLWEG,4.4,1.65,158)): d=weg(p,x,z); h=h-dep*ss(w,.9 if w<4 else 1.6,d)*ss(212,202,z)*ss(z0-1,z0+3.4,z)+.22*ss(w+2.2,w,d)*ss(w-1,w,d)*ss(z0,z0+4,z)
    for a,b,r,q in KRATER: d=np.hypot(x-a,z-b)/r; h=h-q*(1-ss(.15,1.,d))+.24*q*np.exp(-((d-1.12)/.22)**2)
    return h*ss(141,146,z) if False else np.where(z<=157,0.,h)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- the trench: nodes of the height grid ----------
HG=hoehe(gxx:=np.meshgrid(np.arange(X0,X1+1),np.arange(Z0,Z1+1))[0],np.meshgrid(np.arange(X0,X1+1),np.arange(Z0,Z1+1))[1]).astype(float); TIEF=1.25; TR=np.zeros(HG.shape,bool); LINIE=[]
def senke(x0,z0,x1,z1,d=TIEF): HG[z0-Z0:z1-Z0+1,x0-X0:x1-X0+1]=-d; TR[z0-Z0-1:z1-Z0+2,x0-X0-1:x1-X0+2]=True
BAYS=[]; xk=[7,21,33,47,60,74,87,101,114,128,141,155,168,182,190]
for i,(a,b) in enumerate(zip(xk,xk[1:])):
    zc=154 if i%2==0 else 149; BAYS.append((a,b,zc)); senke(a-1,zc-1,b+1,zc+1)
    if i: senke(a-1,148,a+1,155)
NEST=[(40,154,180,110),(67,154,180,110),(118,154,180,110),(148,154,180,110)]
for x,zc,_,_ in NEST: senke(x-1,zc+2,x+1,zc+3,.9)
for x,s in((12,-1),(27,-1),(44,-1),(54,-1),(71,-1),(81,-1),(98,-1),(125,-1),(134,-1),(152,-1),(161,-1),(179,-1),(16,1),(27,1),(55,1),(81,1),(94,1),(108,1),(134,1),(161,1),(175,1)): # ramps out of the trench
    zc=next(c for a,b,c in BAYS if a<=x<=b)
    for k,d in((2,.83),(3,.42)): HG[zc+s*k-Z0,x-1-X0:x+2-X0]=-d
    TR[min(zc,zc+5*s)-Z0:max(zc,zc+5*s)-Z0+1,x-2-X0:x+3-X0]=True
senke(107,143,109,148); senke(107,143,121,145); senke(119,143,121,145) # the way back to the town
for k,d in((142,.83),(141,.42)): HG[k-Z0,119-X0:122-X0]=-d
TR[139-Z0:146-Z0,117-X0:124-X0]=True
HG[:141-Z0,:]=0.
def hat(x,z):
    x=np.clip(np.asarray(x,float)-X0,0,NX-1.001); z=np.clip(np.asarray(z,float)-Z0,0,NZ-1.001); i=x.astype(int); j=z.astype(int); f=x-i; g=z-j; return (HG[j,i]*(1-f)+HG[j,i+1]*f)*(1-g)+(HG[j+1,i]*(1-f)+HG[j+1,i+1]*f)*g
def steil(x,z): a=hat(x+.4,z)-hat(x-.4,z); b=hat(x,z+.4)-hat(x,z-.4); return np.hypot(a,b)
CELLS=TR[:-1,:-1]&TR[1:,1:]&TR[:-1,1:]&TR[1:,:-1]
def sicht(x,z):
    """the height as it is drawn: walls of the trench stand steeper than the grid can hold them"""
    h=hat(x,z); X=np.clip(np.asarray(x,float)-X0,0,NX-1.001); Z=np.clip(np.asarray(z,float)-Z0,0,NZ-1.001); i=X.astype(int); j=Z.astype(int); q=np.stack([HG[j,i],HG[j,i+1],HG[j+1,i],HG[j+1,i+1]]); lo,hi=q.min(0),q.max(0); t=np.clip((h-lo)/np.maximum(hi-lo,1e-6),0,1); return np.where((hi-lo>.85)&(TR[j,i]|TR[j+1,i+1]),lo+(hi-lo)*np.clip((t-.5)/.25,0,1),h)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- streets ----------
STR=((92,58,102,141),(-3,102,197,109),(-3,60,197,66),(44,0,48,141),(147,0,151,141)); GEH=((89,58,105,139),(-3,100,197,111),(-3,58,197,68),(42,0,50,139),(145,0,153,139)); PLATZ=(70,24,124,58)
I_=lambda R,x,z:np.any([(x>a)&(x<c)&(z>b)&(z<d) for a,b,c,d in R],0)
def belag(x,z): # hard surfaces with a kerb; '' = open ground
    return np.where(I_(STR,x,z),'strasse',np.where(I_((PLATZ,),x,z),'pflaster',np.where(I_(GEH,x,z),'gehweg','')))
SCHUTT=[] # x z r: rubble ground
def anteil(x,z):
    """forest floor, grass, earth, rubble at a place"""
    n=noise2(x,z,6,51)*.6+noise2(x,z,1.7,52)*.4; m=noise2(x,z,13,53); wd=ss(198,212,z+(n-.5)*14); gr=(1-wd)*ss(141,150,z+(n-.5)*8); town=1-ss(141,150,z+(n-.5)*8)
    e=ss(3.4,1.4,weg(WEG,x,z)+(n-.5)*2.2)*ss(158,164,z)+.8*ss(2.6,1.0,weg(PFAD,x,z)+(n-.5)*2)+ss(3.2,1.6,weg(BACH,x,z)+(n-.5)*1.6)
    for a,b,r,q in KRATER: e=e+ss(1.9,.9,np.hypot(x-a,z-b)/r+(n-.5)*.9)
    e=e+ss(7,2.5,np.abs(z-152)+(n-.5)*6)*gr*1.2+ss(3,1,weg(GRABEN_W,x,z)+(n-.5)*2)*.5*gr+ss(3,1,weg(HOHLWEG,x,z)+(n-.5)*2)*gr
    e=e+ss(.50,.66,n*.55+m*.45)*.9*ss(157,164,z)*ss(206,198,z); e=np.where((z>140)&(z<160)&(hat(x,z)<-.08),3.,e)
    s=np.zeros(np.shape(x))
    for a,b,r in SCHUTT: s=s+ss(1.25,.5,np.hypot(x-a,z-b)/r+(n-.5)*.7)
    s=np.clip(s,0,1)*(z<160); e=np.clip(e+town*ss(.42,.62,n*.6+m*.4),0,1)*(1-s); w=np.stack([wd*(1-e)*(1-.55*ss(.55,.75,m)),(gr+town)*(1-e)*(1-s)+wd*(1-e)*.55*ss(.55,.75,m),e,s],-1); return w/np.maximum(w.sum(-1,keepdims=True),1e-6)
def kerb(ax,c,a,b): 
    with fein(): bx('stone',P(ax,c,a,-.1,-.09),P(ax,c,b,.05,.09),.01,2.5)
for x in(92,102):
    for a,b in((68,99.9),(111,139)): kerb('z',x,a,b)
for z in(102,109): 
    for a,b in((-2,42),(50,89),(105,145),(153,196)): kerb('x',z,a,b)
for z in(60,66):
    for a,b in((-2,42),(50,70 if z==60 else 89),(124 if z==60 else 105,145),(153,196)): kerb('x',z,a,b)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- houses one can enter ----------
HA=[]
def H__(*a,**k): HA.append((haus(*a,**k),a[7] if False else a[8]))
H__('ga',62,114,76,126,'x',5.9,'putz_ocker',101,(67,71.5),(69,),(118.4,120.2),perch=(('s',72.3,0),),breach=((1,65.6,1.9),),dmg=.35)
H__('gb',114,114,128,126,'x',6.2,'putz_weiss',102,(119,123.6),(121,),(118.6,120.4),perch=(('s',117.6,0),),breach=((0,121.4,1.8),),dmg=.4)
H__('gc',22,113,36,124,'x',5.6,'putz_rot',103,(29,),(27,31.6),(117.4,119.2),perch=(('s',29.2,0),),dmg=.3)
H__('gd',160,114,174,125,'x',5.8,'putz_gruen',104,(165,169.6),(167,),(118.2,120),perch=(('s',163.4,0),),breach=((1,170.6,1.8),),dmg=.35)
H__('sa',75,86,89,100,'x',9.2,'putz_grau',105,(80,84.6),(81.5,),(92,93.9),perch=(('s',86.2,0),),breach=((0,86.9,2.0),),dmg=.6)
H__('sb',105,86,119,100,'x',9.4,'putz_rot',106,(110,114.5),(112,),(92.2,94.1),perch=(('s',107.4,1),),breach=(('lo0',0,2.2),),dmg=.55)
H__('sc',76,68,89,80,'x',6.4,'ziegelwand',107,(82,),(80,84.6),(73,74.8),breach=((0,85.5,2.0),),dmg=.5,roofing='weg',burnt=.6)
H__('sd',105,68,118,81,'x',9.2,'putz_ocker',108,(109.6,113.8),(111.4,),(74,75.8),dmg=.55)
H__('rh',84,6,112,24,'x',10.2,'putz_weiss',109,(91,98.4,105),(92,104),(13.4,15.8),names=['Schreibstube','Lage','Funkraum','Büro','Stube','Halle','Büro'],mehr=((1,1,98.),),perch=(('s',89.,1),),rise=3.6,dmg=.5,breach=((1,87.6,2.2),))
H__('ma',56,32,70,46,'x',9.1,'putz_blau',110,(61,65.6),(63,),(38,39.8),breach=(('hi0',0,2.2),),dmg=.55)
H__('mb',124,43,138,57,'x',6.3,'putz_gruen',111,(129.4,133.6),(131,),(49,50.8),breach=(('lo1',0,2.2),),dmg=.5,roofing='flach')
for (rm,dr),sd in HA: moebel(rm,dr,sd)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- houses without a way in, ruins ----------
K=[klotz(*a[:7],dmg=a[7],roofing=a[8],**(a[9] if len(a)>9 else {})) for a in((2,113,14,124,5.8,'putz_grau',201,.3,'sattel'),(180,112.5,192,124,6.0,'putz_ocker',202,.35,'sattel'),(133.5,127,141,135,3.4,'ziegelwand',203,.1,'sattel',{'rise':1.8}),(53,128,60,136,3.4,'ziegelwand',204,.1,'sattel',{'rise':1.8}),
 (62,84,75,100,9.2,'putz_weiss',205,.5,'sattel'),(50,68,62,80,8.9,'putz_rot',206,.4,'flach'),(63,68,76,78,6.2,'putz_gruen',207,.5,'weg',{'burnt':.7}),(28,84,41,100,9.0,'putz_ocker',208,.45,'sattel',{'perch':(('s',38.2,1),)}),(5,84,22,99,6.4,'ziegelwand',209,.4,'sattel'),(4,68,20,80,9.0,'putz_grau',210,.35,'sattel'),
 (120,84,133,100,9.0,'putz_blau',211,.45,'flach'),(119,68,132,79,6.2,'putz_grau',212,.5,'sattel'),(154,84,167,100,9.1,'putz_weiss',213,.45,'sattel',{'perch':(('s',156.6,1),)}),(154,68,166,80,9.0,'ziegelwand',214,.4,'flach'),(170,68,186,80,6.3,'putz_ocker',215,.4,'sattel'),(187,84,197,100,8.8,'putz_rot',216,.3,'sattel'),
 (54,8,70,24,9.0,'putz_ocker',217,.4,'sattel'),(56,46.4,70,57,6.2,'ziegelwand',218,.55,'weg',{'burnt':.6}),(26,38,41,56,9.0,'putz_grau',219,.35,'flach'),(4,40,20,56,6.2,'putz_weiss',220,.35,'sattel'),(4,4,20,22,8.9,'putz_rot',221,.3,'sattel'),(26,3,41,14,6.3,'putz_gruen',222,.3,'sattel'),
 (114.4,4,124,20,9.2,'putz_grau',223,.4,'flach',{'perch':(('s',119.,2),)}),(130,3,144,17,9.0,'putz_rot',224,.35,'sattel'),(154,40,168,56,9.0,'putz_ocker',225,.4,'flach'),(172,42,188,57,6.2,'putz_grau',226,.3,'sattel'),(154,6,170,24,8.8,'putz_weiss',227,.3,'sattel'),(176,8,194,26,6.4,'ziegelwand',228,.3,'sattel'),
 (54,0,112,3,9.2,'putz_grau',229,.2,'flach'),(-3,24,3,38,8.,'putz_ocker',230,.2,'flach'))]
for a in((79,113,88.4,123,6.2,'putz_weiss',301),(106,113,112.4,122,5.8,'putz_ocker',302),(133,113,143,123.6,6.0,'ziegelwand',303),(52,86,61,99,8.4,'putz_grau',304),(26,68,40,80,6.6,'putz_ocker',305),(135,85,144,99,8.2,'putz_rot',306),(171,85,183,98,6.4,'putz_grau',307),(134,69,144,79,6.0,'putz_weiss',308),(26,18,41,34,8.0,'putz_weiss',309),(132.2,26,144.4,40,9.5,'stone',310),(154,27,168,37,6.2,'putz_rot',311),(56,26,69,31.2,5.0,'ziegelwand',312)): ruine(*a); SCHUTT.append(((a[0]+a[2])/2,(a[1]+a[3])/2,max(a[2]-a[0],a[3]-a[1])*.62))
# church tower
def turm(x0,z0,x1,z1,h,yb):
    HOUSES.append((x0,z0,x1,z1))
    for ax,c,a,b,sg in(('x',z0,x0,x1,-1),('x',z1,x0,x1,1),('z',x0,z0,z1,-1),('z',x1,z0,z1,1)):
        m=(a+b)/2; ops=[(m-.8,m+.8,yb+.75,yb+3.0)]+[(m-.22,m+.22,y,y+1.2) for y in(4.5,8.)]; bl=[(a+(b-a)*u,y,R,R*1.5) for u,y,R in((.25,6.3,.7),(.85,yb+4.2,1.1),(.1,h,1.2))][:3 if sg>0 else 1]+[(m+rnd.uniform(-2.5,2.5),rnd.uniform(1,h),0,rnd.uniform(.5,1.6)) for _ in range(6)]; wand(ax,c,a,b,0,h,sg,'stone','innen','ziegelwand',ops,bl,.5,seed=int(c*7),step=1.8); einschuesse(ax,c+sg*.25,a,b,1,h,sg,16,ops)
        pb('sims',P(ax,c,a-.3,yb-.1,sg*.25),P(ax,c,b+.3,yb+.15,sg*.5)); pb('sockel',P(ax,c,a-.25,0,sg*.25),P(ax,c,b+.25,1.1,sg*.40)); solid(P(ax,c,a-.25,yb,-.25),P(ax,c,m-.8,h,.25)); solid(P(ax,c,m+.8,yb,-.25),P(ax,c,b+.25,h,.25)); solid(P(ax,c,m-.8,yb,-.25),P(ax,c,m+.8,yb+.75,.25)); solid(P(ax,c,m-.8,yb+3,-.25),P(ax,c,m+.8,h,.25)); SOOT.append((*P(ax,c,m,yb+3.4,sg*.3),2.4,.5))
    quad('dachstuhl',(x0,yb,z1),(x1-x0,0,0),(0,0,z0-z1),1.5); solid((x0-.25,0,z0-.25),(x1+.25,yb,z1+.25)); cx,cz=(x0+x1)/2,(z0+z1)/2; ap=np.array([cx,h+5.5,cz])
    for i,(p,q_) in enumerate((((x0-.3,z1+.3),(x1+.3,z1+.3)),((x1+.3,z1+.3),(x1+.3,z0-.3)),((x1+.3,z0-.3),(x0-.3,z0-.3)),((x0-.3,z0-.3),(x0-.3,z1+.3)))):
        a,b=np.array([p[0],h,p[1]]),np.array([q_[0],h,q_[1]]); top=1. if i in(1,2) else .62
        for j in range(5):
            t0,t1=j/5*top,(j+1)/5*top; pts=np.array([a+(ap-a)*t0,b+(ap-b)*t0,b+(ap-b)*t1,a+(ap-a)*t1]); V.add('dachziegel',pts,[0,1,2,0,2,3]); V.add('dachstuhl',pts-[0,.08,0],[0,2,1,0,3,2])
    PERCH.append([x0+.6,yb+.02,cz,90])
turm(125,30,131.6,36.6,19.5,13.5)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- the trench: boards, duckboards, sandbags, shelters ----------
def bohlen(ax,c,a,b,sg,top=0.,low=-TIEF,kind=None):
    """a wall of boards along the trench; the earth stands behind it on side sg"""
    n=max(1,round((b-a)/2.4)); q=(b-a)/n
    with fein():
        for i in range(n):
            u,v=a+q*i,a+q*(i+1); k=rnd.rand() if kind is None else kind
            if k<.9:
                for j in range(6):
                    y=low+(top-low+.06)*j/6
                    if rnd.rand()<.05: continue
                    e=rnd.uniform(-.02,.02,4); pb('bretter',P(ax,c,u-.02+e[0],y+e[1]*.5,sg*(.05+e[2]*.5)),P(ax,c,v+.02+e[3],y+(top-low)/6-.008,sg*(.085)),2.6,((0,1),(0,-1),(1,1),(2,1),(2,-1)))
            else: # wattle: sheets of rusty iron
                m=9
                for j in range(m): w=(v-u)/m; s0=u+w*j; d=.03*(j%2); pb('blech',P(ax,c,s0,low,sg*(.05+d)),P(ax,c,s0+w,top+.03+rnd.uniform(-.03,.03),sg*(.075+d)),2,((0,1),(0,-1),(1,1),(2,1),(2,-1)))
        for i in range(int((b-a)/1.2)+1): s=min(a+1.2*i+rnd.uniform(-.1,.1),b); pb('dachstuhl',P(ax,c,s-.045,low-.05,-sg*.05),P(ax,c,s+.045,top+rnd.uniform(.04,.22),sg*.04),3,((0,1),(0,-1),(1,1),(2,1),(2,-1)))
FL=HG<-.5
def lauf(line,vert):
    """the runs of trench wall next to the floor nodes"""
    out=[]
    for c in line:
        for sg in(-1,1):
            run=None
            rng=range(X0+1,X1) if not vert else range(Z0+139,Z0+162)
            for s in rng:
                f=lambda s_,c_:HG[c_-Z0,s_-X0] if not vert else HG[s_-Z0,c_-X0]
                ok=f(s,c)<-.8 and f(s+1,c)<-.8 and f(s,c+sg)>-.05 and f(s+1,c+sg)>-.05
                if ok: run=run or [s,s,f(s,c)]; run[1]=s+1
                if run and (not ok or s==rng[-1]): out.append((c+sg*.44,run[0],run[1],sg,run[2])); run=None
    return out
for c,a,b,sg,l in lauf(range(141,160),False): bohlen('x',c,a-.42,b+.42,sg,low=l)
for c,a,b,sg,l in lauf(range(X0+2,X1-1),True): bohlen('z',c,a-.42,b+.42,sg,low=l)
for a,b,zc in BAYS:
    for x in np.arange(a+.6,b-.4,2.05): 
        if rnd.rand()<.88: item('latten',x+.4,zc+rnd.uniform(-.12,.12),1.571+rnd.uniform(-.03,.03),1.,-TIEF)
for i,(a,b,zc) in enumerate(BAYS[1:]): item('latten',a,151.6,rnd.uniform(-.03,.03),1.,-TIEF)
for z in(147,): item('latten',108,146.4,0.,1.,-TIEF)
for x in(110,112.1,114.2,116.3,118.4): item('latten',x,144,1.571,1.,-TIEF)
UNTER=[(24.5,149,4.),(91.5,154,4.4),(131,149,4.),(164.5,149,4.),(114,144,4.4)]
for x,zc,L in UNTER: # shelters: logs and earth on two low walls of sandbags
    for s in(-1,1): bags(x-L/2,zc+s*2.05,x+L/2,zc+s*2.05,.62,0.,thick=2,jag=False)
    for i in range(int(L/.24)): V.cyl('rinde',(x-L/2+.12+i*.24,.75,zc+rnd.uniform(-.05,.05)),.115,4.9,2,7,.01)
    y=.86; n=9; P_=[];I=[]
    for j in range(n+1):
        for i in range(n+1): u,v=i/n*2-1,j/n*2-1; P_.append([x+u*(L/2+.1),y+.42*(1-u*u*u*u)*(1-v*v*v*v)+rnd.uniform(-.03,.03)*(abs(u)<1 and abs(v)<1),zc+v*2.55])
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; I+=[k,k+n+1,k+n+2,k,k+n+2,k+1]
    V.add('erdwand',P_,I); solid((x-L/2,.62,zc-2.4),(x+L/2,1.2,zc+2.4)); [item('kurz',x+rnd.uniform(-L/2,L/2)*.8,zc+rnd.uniform(-1.8,1.8),None,.9,1.15) for _ in range(9)]
    with fein(): [V.box('munkiste',(x+rnd.uniform(-1.2,1.2),-TIEF+.17,zc-.95),(.8,.34,.36),.01) for _ in range(1)]
    if x!=114: V.box('glow_funzel',(x-.6,.40,zc-1.0),(.09,.16,.09),.02); lamp(x-.6,.25,zc-.8,WARM,1.1,.05)
for x,zc,_,_ in NEST: # sandbags round the gun: low in front, high at the sides
    z=zc+3+1.15; bags(x-1.9,z,x-.55,z,.46,0.); bags(x+.55,z,x+1.9,z,.46,0.); bags(x-.6,z+.05,x+.6,z+.05,.155,0.,False)
    for s in(-1,1): bags(x+s*2.15,z-.1,x+s*2.15,z-2.6,.62,0.)
    with fein(): [V.box('munkiste',(x+s*.62,-.9+.12,zc+1.9+.3*s),(.32,.22,.18),.01) for s in(-1,1)]
for x,zc in((10,154),(36,154),(63,154),(71.6,154),(88.6,154),(98.5,154),(115.2,154),(125,154),(143,154),(152.6,154),(171,154),(180,154),(30,149),(50,149),(57.6,149),(77,149),(84.6,149),(104.4,149),(111.6,149),(138,149),(158,149),(166,149)): # low bags in front of the riflemen: a standing man sees over them
    z=zc+2.05; 
    if zc==154 or True: bags(x-.75,z,x+.75,z,.155,0.,False,1)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- open ground ----------
for a in((20,166.5,33,167.5),(37,166,49,165),(53.5,165,62,166.5),(66,167,77,166),(81.5,166,92,165),(103,166,113,167),(117,167,128,166),(132.5,166,144,166.5),(148.5,167,159,166),(163,166,172,167.4),(29,173.5,42,172.5),(60,175,69.5,176),(99.5,178,103.8,177.6),(113,178.5,125,177),(152,176,160,177.5)): wire(*a)
for x,z in((90,168.5),(92.6,169.6),(95.2,168.4),(99.4,168.7),(101.8,169.8),(88,180),(105.5,180.6),(99.8,183.4),(51,188),(75,186),(137,187),(158,190),(30,189),(114,190.4)): item('igel',x,z,None,rnd.uniform(.95,1.1)); y=float(hat(x,z)); solid((x-.55,y,z-.55),(x+.55,y+1.0,z+.55),'glass')
def lkw(m='ausgebrannt'):
    """a burnt-out lorry: cab without glass, bare hoops"""
    b=B(); Q(b,m,(-1.05,.72,-3.3),(1.05,.90,2.0),.02); [Q(b,m,(s*.98-.05,.9,-3.3),(s*.98+.05,1.45 if s<0 else 1.2,1.2),.01) for s in(-1,1)]; Q(b,m,(-1.05,.9,1.15),(1.05,2.25,1.22),.01); b.prism(m,[(1.35,.7),(3.3,.7),(3.35,1.35),(2.65,1.45),(2.55,1.55),(1.35,1.55)],-1.0,1.0,.04,T((0,0,0),(0,-90,0)))
    for s in(-1,1): Q(b,m,(s*.96-.04,1.5,1.35),(s*.96+.04,2.35,1.45),.01); Q(b,m,(s*.96-.04,1.5,2.35),(s*.96+.04,2.3,2.45),.01); Q(b,m,(s*.9-.1,.45,-2.7),(s*.9+.1,.72,2.9),.01)
    Q(b,m,(-1.,2.3,1.3),(1.,2.38,2.45),.02); Q(b,'russ',(-.8,.95,1.5),(.8,1.15,1.9),.02)
    for z in(-3.1,-1.9,-.7,.5): b.tube(m,[(-1.0,.9,z),(-1.02,2.2,z),(-.7,2.75,z),(.7,2.75,z),(1.02,2.2,z),(1.0,.9,z)],.022,6)
    for x in(-.85,.85):
        for z in(-2.3,-1.35,2.35): b.cyl('russ',(x,.40,z),.40,.24,0,14,.03); b.cyl(m,(x,.40,z),.24,.27,0,10,.01)
    return b,[(-1.05,0,-3.3,1.05,1.3,1.2),(-1.0,0,1.2,1.0,2.35,3.3)]
def wrack(m='panzer'):
    """a wrecked tracked carrier with a small turret: burnt, one track off"""
    b=B(); b.prism(m,[(-2.9,.55),(2.3,.55),(3.1,1.05),(2.9,1.35),(1.5,1.85),(-2.95,1.85)],-1.15,1.15,.04,T((0,0,0),(0,-90,0)))
    for s in(-1,1):
        Q(b,m,(s*1.38-.24,1.05,-2.9),(s*1.38+.24,1.62,2.55),.03)
        for i in range(6): b.cyl('russ',(s*1.38,.38,-2.2+i*.86),.34,.34,0,14,.03)
        L=[(-2.75,.45),(-2.95,.75),(-2.7,1.02),(2.75,1.02),(2.95,.75),(2.4,.12),(-2.3,.08)]; 
        if s<0:
            for (z0,y0),(z1,y1) in zip(L,L[1:]+L[:1]): l=np.hypot(z1-z0,y1-y0); b.box('ausgebrannt',(0,0,0),(.46,.05,l),.01,M=T((s*1.38,(y0+y1)/2,(z0+z1)/2),(-np.degrees(np.arctan2(y1-y0,z1-z0)),0,0)))
        else: b.box('ausgebrannt',(s*1.38,.03,-.4),(.46,.05,4.6),.01); b.box('ausgebrannt',(s*1.6,.04,-3.8),(.46,.05,2.4),.01,M=T((0,0,0),(0,8,0)))
    b.prism(m,[(-1.1,0),(.95,0),(1.2,.25),(.7,.62),(-.9,.62)],-.8,.8,.05,T((0,1.86,-.5),(0,-68,0))); b.tube(m,[(.35,2.12,.35),(1.0,1.98,2.1)],.045,8); Q(b,'russ',(-.35,1.86,1.2),(.35,1.9,1.8),.01); b.cyl('russ',(-.3,2.5,-.7),.28,.03,1,12); return b,[(-1.62,0,-2.95,1.62,1.85,2.9),(-.8,1.8,-1.5,.8,2.5,.6)]
pt_y=lambda f,x,z,rot,dy=0:(lambda b,s:(V.merge(b,T((x,float(hat(x,z))+dy,z),(0,rot,0))),[solid(*(lambda c:(c.min(0),c.max(0)))(np.array([(T((x,float(hat(x,z))+dy,z),(0,rot,0))@np.array([X,Y,Z_,1]))[:3] for X in(q[0],q[3]) for Y in(q[1]-.3,q[4]) for Z_ in(q[2],q[5])])),'wall') for q in s]))(*f)
pt_y(lkw(),93.2,186.5,82,-.1); pt_y(wrack(),58.5,180.4,205,-.12); pt_y(wrack(),139,175.6,168,-.15); SOOT+=[(93,.5,186,4.5,.6),(58.5,.5,180,4.8,.55),(139,.5,175.6,4.5,.55)]
for i,(x,z) in enumerate(((44,192),(64,197),(76,183),(100,196),(117,186),(127,199),(145,188),(157,180),(36,186),(86,176),(110,168.6),(151,200),(52,176),(132,180))): k='splitter1' if i%2 else 'splitter2'; s=rnd.uniform(.85,1.2); item(k,x,z,None,s); y=float(hat(x,z)); solid((x-.2*s,y,z-.2*s),(x+.2*s,y+(2.4 if i%2 else 4.2)*s,z+.2*s))
def stamm(x,z,L,r0,rot,mat='rinde',sol=True,k=.0):
    """a fallen trunk that follows the ground, with stubs of branches"""
    d=np.array([np.cos(rot),np.sin(rot)]); n=max(3,int(L/1.8)); c=[np.array([x,z])+d*(i/n-.5)*L for i in range(n+1)]; g=np.array([float(hat(*p)) for p in c]); fit=np.polyval(np.polyfit(np.arange(n+1),g,1),np.arange(n+1)); fit+=max(0,(g-fit).max()*.5); rr=r0*(1-.45*np.arange(n+1)/n); pts=[(p[0],y+q*.8,p[1]) for p,y,q in zip(c,fit,rr)]; m=FK.M(); FK.rohr(m,pts,rr,8,mat)
    for v in m.m.values(): V.add(mat,np.concatenate(v[0]),np.concatenate(v[4]),FK.nz(np.concatenate(v[1])),np.concatenate(v[2]))
    for e,s,q in((pts[0],-1,rr[0]),(pts[-1],1,rr[-1])): t=np.linspace(0,6.283,9); N_=np.array([d[0]*s,0,d[1]*s]); U_=np.array([-d[1],0,d[0]]); C=np.array([e]+[np.array(e)+U_*np.cos(a)*q+np.array([0,np.sin(a)*q,0]) for a in t]); I=[w for i in range(8) for w in(0,i+1,i+2)]; I=I if np.cross(C[1]-C[0],C[2]-C[0])@N_>0 else I[::-1]; V.add('schnitt',C,I,np.tile(N_,(len(C),1)))
    with fein():
        for i in range(int(L*.9)): t=rnd.uniform(.2,.98); a=rnd.uniform(0,6.28); p=np.array(pts[0])*(1-t)+np.array(pts[-1])*t; q=np.array([-d[1]*np.cos(a),abs(np.sin(a))*.9+.1,d[0]*np.cos(a)])*rnd.uniform(.3,.9)+np.array([d[0],0,d[1]])*rnd.uniform(0,.4); V.tube(mat,[p,p+q*.6,p+q*1.05+[0,.05,0]],.022,4)
    if sol:
        for i in range(n): a,b=c[i],c[i+1]; w=(rr[i]+rr[i+1])/2; lo=np.minimum(a,b)-w*.8;hi=np.maximum(a,b)+w*.8; y=min(fit[i],fit[i+1]); solid((lo[0],y-.1,lo[1]),(hi[0],max(fit[i],fit[i+1])+w*1.75,hi[1]),'soft')
def wurzel(x,z,L,rot,r0=.24):
    """a tree the storm has thrown: root plate standing up, trunk lying"""
    d=np.array([np.cos(rot),np.sin(rot)]); stamm(x+d[0]*L/2,z+d[1]*L/2,L,r0,rot,'moosrinde'); y=float(hat(x,z)); N_=np.array([-d[0],0,-d[1]]); U_=np.array([-d[1],0,d[0]]); n=14; R=1.25; F_=[]
    for s in(1,-1): # disc of earth and roots
        P_=[np.array([x,y+.75,z])+N_*(.22*s)]+[np.array([x,y+.75,z])+U_*np.cos(a)*R*q+np.array([0,np.sin(a)*R*q,0])+N_*.05*s for a,q in zip(np.arange(n)*6.283/n,np.random.RandomState(int(x*7)).uniform(.72,1.12,n))]; I=[w for i in range(n) for w in(0,1+i,1+(i+1)%n)]; P_=np.array(P_); I=I if np.cross(P_[1]-P_[0],P_[2]-P_[0])@(N_*s)>0 else I[::-1]; V.add('erdwand',P_,I)
    with fein():
        for i in range(16): a=rnd.uniform(-.4,3.5); q=rnd.uniform(.9,1.7); p=np.array([x,y+.75,z])+N_*.12; e=U_*np.cos(a)*q+np.array([0,np.sin(a)*q,0]); V.tube('moosrinde',[p+e*.15,p+e*.6+N_*.12,p+e+N_*rnd.uniform(0,.4)],.03,4)
    e=np.abs(U_)*1.0+np.abs(N_)*.3; solid((x-e[0],y,z-e[2]),(x+e[0],y+1.7,z+e[2]),'soft')
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- the wood ----------
LAGER=(103,233); HOF=(60,279); START=[(38,311.5),(97,312.5),(161,311)]
FREI=[(LAGER[0],LAGER[1],12.5),(HOF[0],HOF[1],11.5),(38,311.5,3.2),(97,312.5,3.2),(161,311,3.2)]
def frei_(x,z,m=0.): return all(np.hypot(x-a,z-b)>r+m for a,b,r in FREI)
SPERR=[(x,z,5.2) for x,z in START] # x z r where nothing may grow
def bau(x,z,r): SPERR.append((x,z,r))
def lehne(x,z,rot,h=3.7):
    """a raised hide of the hunters: four legs, a floor, boards to breast height, a roof"""
    y=float(hat(x,z)); b=B()
    for sx in(-1,1):
        for sz in(-1,1): b.tube('rinde',[(sx*1.05,-.2,sz*1.05),(sx*.8,h,sz*.8),(sx*.78,h+2.0+(.25 if sz<0 else 0),sz*.78)],.07,6)
        b.tube('rinde',[(sx*1.0,.5,-1.0),(sx*.84,h-.4,.84)],.045,5)
    b.tube('rinde',[(-1.,.5,1.0),(.84,h-.4,.84)],.045,5); Q(b,'bretter',(-.95,h-.08,-.95),(.95,h,.95),.01)
    for j in range(5):
        for sx in(-1,1): Q(b,'bretter',(sx*.86-.015,h+.05+j*.165,-.86),(sx*.86+.015,h+.2+j*.165,.86),.004)
        Q(b,'bretter',(-.86,h+.05+j*.165,.845),(.86,h+.2+j*.165,.875),.004)
    b.box('dachstuhl',(0,0,0),(2.3,.05,2.3),.01,M=T((0,h+2.12,0),(8,0,0)))
    for i in range(12): b.cyl('rinde',(0,.25+i*.29,-1.05+.012*i),.025,.55,0,6)
    for sx in(-.28,.28): b.tube('rinde',[(sx,-.1,-1.1),(sx,h,-.95)],.03,5)
    V.merge(b,T((x,y,z),(0,rot,0))); solid((x-.95,y+h-.1,z-.95),(x+.95,y+h,z+.95)); a=np.radians(rot)
    for u,v in((-1,0),(1,0),(0,1)):
        c=np.array([u*.86*np.cos(a)+v*.86*np.sin(a),-u*.86*np.sin(a)+v*.86*np.cos(a)]); e=np.array([abs(v*np.cos(a))+abs(u*np.sin(a)),abs(v*np.sin(a))+abs(u*np.cos(a))])*.86+.03; solid((x+c[0]-e[0],y+h,z+c[1]-e[1]),(x+c[0]+e[0],y+h+.85,z+c[1]+e[1]),'soft')
    for sx in(-1,1):
        for sz in(-1,1): solid((x+sx-.08,y,z+sz-.08),(x+sx+.08,y+h,z+sz+.08),'soft')
    bau(x,z,2.4); PERCH.append([x,round(y+h+.02,2),z,180])
PW=len(PERCH); lehne(76,262.5,0); lehne(128,247,0); lehne(33,247,0)
def zelt(x,z,rot,L=4.6,W_=3.6,h=2.35):
    y=float(hat(x,z)); b=B(); n=8; k=6
    for s in(-1,1): # sagging cloth
        P_=[];I=[]
        for j in range(k+1):
            for i in range(n+1): u,v=i/n*2-1,j/k; P_.append([u*L/2,h*(1-v)**1.0+.0-(.16*np.sin(np.pi*v)+.05*(1-u*u)*(1-v)),s*W_/2*v*(1+.02*np.sin(i*2.1))])
        for j in range(k):
            for i in range(n): a=j*(n+1)+i; I+=[a,a+n+1,a+n+2,a,a+n+2,a+1] if s>0 else [a,a+n+2,a+n+1,a,a+1,a+n+2]
        b.add('zelt',P_,I); b.add('zelt',np.array(P_)-[0,.02,0],np.array(I).reshape(-1,3)[:,::-1])
    for s in(-1,1):
        P_=np.array([[s*L/2*.99,h-.05,0],[s*L/2*.99,0,W_/2*.98],[s*L/2*.99,0,.32 if s>0 else 0],[s*L/2*.99,0,-W_/2*.98],[s*L/2*.99,0,-.32 if s>0 else 0]]); I=[0,1,2,0,4,3]; b.add('zelt',P_,I,np.tile([s,0,0.],(5,1))); b.add('zelt',P_-[s*.01,0,0],np.array(I).reshape(-1,3)[:,::-1],np.tile([-s,0,0.],(5,1)))
        b.cyl('latte_' if False else 'dachstuhl',(s*(L/2-.05),h/2,0),.035,h+.1,1,6)
        for z_ in(-1,1): b.tube('fabric_cream',[(s*L/2*.9,h*.35,z_*W_/2*.7),(s*L/2*1.15,.02,z_*W_/2*1.5)],.008,4)
    V.merge(b,T((x,y,z),(0,rot,0))); R=T((0,0,0),(0,rot,0)); e=np.abs(R[:3,:3]@[L/2,0,0])+np.abs(R[:3,:3]@[0,0,W_*.36]); solid((x-e[0],y,z-e[2]),(x+e[0],y+1.5,z+e[2]),'soft'); bau(x,z,3.4)
zelt(96.6,228.4,12); zelt(108.6,227.2,-14); zelt(99.6,240.2,96,3.6,3.0,2.0)
def funkmast(x,z,h=11):
    y=float(hat(x,z)); b=B(); A=[(np.cos(a)*.28,np.sin(a)*.28) for a in(.5,2.6,4.7)]
    for a,c in A: b.cyl('steel',(a,h/2,c),.022,h,1,6)
    for i in range(int(h/.6)):
        for k in range(3): p,q=A[k],A[(k+1)%3]; b.tube('steel',[(p[0],.2+i*.6,p[1]),(q[0],.8+i*.6,q[1])],.010,4)
    for i in range(4): b.tube('steel',[(-1.3+.2*i,h-.4-i*.55,0),(1.3-.2*i,h-.4-i*.55,0)],.012,4)
    for a in(0,2.1,4.2): b.tube('black',[(0,h*.8,0),(np.cos(a)*5,.05,np.sin(a)*5)],.006,4)
    V.merge(b,T((x,y,z))); solid((x-.32,y,z-.32),(x+.32,y+h,z+.32),'soft'); bau(x,z,1.6)
funkmast(105.2,236.6)
def kistenstapel(x,z,rot,n=5,m='munkiste',seed=1):
    r=np.random.RandomState(seed); b=B(); 
    for i in range(n): q=B(); q.box(m,(0,.17,0),(.86,.33,.36),.012); [q.box('black',(s*.28,.17,.185),(.03,.35,.012),.003) for s in(-1,1)]; b.merge(q,T(((i%2)*.05,(i//3)*.34,-.42+(i%3)*.42),(0,r.uniform(-5,5),0)))
    y=float(hat(x,z)); V.merge(b,T((x,y,z),(0,rot,0))); w=.75; solid((x-w,y,z-w),(x+w,y+.34*((n-1)//3+1),z+w),'soft'); bau(x,z,1.2)
kistenstapel(101.4,230.6,20,8); kistenstapel(111.6,233.4,75,6,seed=2); kistenstapel(94.2,235.2,140,5,seed=3)
bags(92.6,244.4,98.4,246.2,.95); bags(98.4,246.2,102.4,245.8,.95); bags(106.4,245.2,111.8,242.6,.95); bags(114.6,239.2,116.2,233.6,.9); bags(91.2,240.4,90.4,234.4,.9); bags(104.4,240.4,107.4,240.0,.8); bags(97.6,234.2,100.2,234.8,.8); bau(97,245.4,3); bau(109,244,3)
pt_y(van('panzer'),112.6,226.6,-60) if False else pt_y(lkw('panzer'),115.6,227.4,38); bau(115.6,227.4,4)
def ring(x,z): # a place where a fire was
    for i in range(9): a=i*.7; item('fels2',x+np.cos(a)*.55,z+np.sin(a)*.55,None,.32)
    item('balken',x,z,.4,.4); item('balken',x,z,1.7,.36); SOOT.append((x,float(hat(x,z)),z,1.2,.8))
ring(104,231.2)
# the woodcutters' yard
def stapel(x,z,rot,L,n,m):
    """logs stacked by the track"""
    y=float(hat(x,z)); b=B(); k=0
    for j in range(m):
        for i in range(n-j): r_=rnd.uniform(.15,.2); off=rnd.uniform(-.25,.25); q=((i-(n-j-1)/2)*.40,.19+j*.33); b.cyl('rinde',(q[0],q[1],off),r_,L,2,9,.0015); [b.cyl('schnitt',(q[0],q[1],off+s*L/2),r_*.97,.012,2,9,.001) for s in(-1,1)]
    V.merge(b,T((x,y-.05,z),(0,rot,0))); R=T((0,0,0),(0,rot,0))[:3,:3]; q=max(1,int(L/1.6)) if rot%90 else 1; w=n*.2
    for i in range(q): c=R@np.array([0,0,(i+.5)/q*L-L/2]); e=np.abs(R@[w,0,0])+np.abs(R@[0,0,L/q/2]); solid((x+c[0]-e[0],y-.1,z+c[2]-e[2]),(x+c[0]+e[0],y+m*.33+.1,z+c[2]+e[2]),'soft')
    bau(x,z,L/2+.4)
stapel(53,284,90,6,7,5); stapel(54.5,277.6,90,5,6,4); stapel(64.4,286,0,5.,6,4); stapel(68.4,276.4,20,4,5,3); stapel(56.4,271.4,90,4.4,5,3)
def huette(x,z,rot):
    b=B(); W_,D,h=2.2,1.6,2.2
    for j in range(13):
        for s in(-1,1): Q(b,'bretter',(-W_,j*.17,s*D-.02),(W_,j*.17+.16,s*D+.02),.004); Q(b,'bretter',(s*W_-.02,j*.17,-D),(s*W_+.02,j*.17+.16,D),.004)
    b.box('dachstuhl',(0,0,0),(W_*2+.8,.07,D*2+1.0),.01,M=T((0,h+.22,0),(9,0,0))); Q(b,'bretter',(-.5,0,D+.02),(.45,1.95,D+.07),.006); Q(b,'dunkel',(1.0,1.0,D+.02),(1.7,1.6,D+.05),.004); y=float(hat(x,z)); V.merge(b,T((x,y-.05,z),(0,rot,0))); w=(W_,D) if rot%180==0 else (D,W_); solid((x-w[0],y-.2,z-w[1]),(x+w[0],y+2.3,z+w[1])); bau(x,z,3.2)
huette(48.6,275.4,90)
for x,z in((61,282),(58.6,280.6),(63.5,272.6),(50.6,279.8),(66.6,281)): item('stumpf',x,z,None,rnd.uniform(.8,1.2)); bau(x,z,.8)
for x,z,r_ in((62,277,0),(57.4,275,60)): item('streu',x,z)
# fallen trees, planned so that there is cover on every way
for x,z,L,q,a in((40,300,7,.24,.4),(90,297,6.5,.22,-.5),(104,300,8,.26,.3),(150,300,7,.22,-.3),(170,295,8,.25,.9),(26,290,7,.22,-.8),(78,276,7,.24,.2),(112,283,8.5,.27,-.25),(134,280,7,.22,.6),(24,272,6,.2,.1),(94,268,6.5,.22,.7),(116,269,7.5,.24,-.6),(148,270,8,.25,.15),(174,268,7,.22,-.4),(42,254,7,.22,.3),(62,247,7.5,.25,-.35),(120,252,7,.22,.2),(140,250,6.5,.2,-.7),(166,246,8,.26,.25),(20,250,7,.24,.6),(54,232,7.5,.24,-.2),(80,240,6.5,.22,.8),(126,236,7,.24,-.3),(150,230,7.5,.25,.5),(172,228,7,.22,-.2),(36,222,7,.22,.15),(66,216,7,.24,-.4),(92,212,6.5,.22,.35),(120,216,7.5,.25,-.15),(138,210,7,.22,.6),(156,210,6.5,.22,-.5),(24,224,6,.22,1.2)): stamm(x,z,L,q,a,'moosrinde' if rnd.rand()<.55 else 'rinde'); [bau(x+np.cos(a)*t*L,z+np.sin(a)*t*L,1.0) for t in(-.45,-.2,0,.2,.45)]
for x,z,L,a in((50,294,8,-.6),(126,302,9,2.4),(146,288,8,.3),(86,284,7.5,3.4),(188,278,8,2.6),(108,258,8,.5),(32,262,7,-.4),(158,254,8,2.9),(136,226,8,.6),(46,214,7,2.8),(180,250,8,3.6),(70,301,8,.2)): wurzel(x,z,L,a); [bau(x+np.cos(a)*t*L,z+np.sin(a)*t*L,1.1) for t in(0,.25,.5,.75,1)]
bau(114,240.5,1.5); BR=[(82,262),(161.5,263.8)]
for (x,z),a in zip(BR,(0.35,.1)): # a few logs across the brook
    for i in range(6): stamm(x+(i-2.5)*.3*np.cos(a),z+(i-2.5)*.3*np.sin(a),5.6,.13,a+1.571,'rinde',False)
def brook():
    xs=np.arange(X0-14,X1+15,1.5); L=np.array(BACH); d=np.gradient(L[:,1]); zz=np.interp(xs,L[:,0],L[:,1]); 
    y=np.array([float(min(hat(np.clip(x,X0,X1),z+k) for k in(-1,0,1))) for x,z in zip(xs,zz)]); y=np.array([np.median(y[max(0,i-3):i+4]) for i in range(len(y))])+.20; w=2.3; P_=np.concatenate([[(x,h,z-w),(x,h,z+w)] for x,h,z in zip(xs,y,zz)]); I=[]
    for i in range(len(xs)-1): k=2*i; I+=[k,k+1,k+3,k,k+3,k+2]
    V.add('wasser',P_,I,np.tile([0,1.,0],(len(P_),1)),P_[:,[0,2]])
brook()
WACHS=[]; _bx={}
def platz(x,z,g): # nothing nearer than g
    c=(int(x//4),int(z//4))
    for i in(-1,0,1):
        for j in(-1,0,1):
            for a,b in _bx.get((c[0]+i,c[1]+j),()): 
                if (a-x)**2+(b-z)**2<g*g: return False
    _bx.setdefault(c,[]).append((x,z)); return True
BAUM={'fichte1':(.20,18),'fichte2':(.16,14),'fichte3':(.24,20),'buche1':(.21,17),'buche2':(.17,14),'birke':(.12,13)}
def sperre(x,z,m=0.): return all((x-a)**2+(z-b)**2>(r+m)**2 for a,b,r in SPERR)
def wald():
    gz=rnd.uniform(X0+.4,X1-.4,26000),rnd.uniform(203,Z1-.4,26000); dw=weg(WEG,*gz); dp=weg(PFAD,*gz); db=weg(BACH,*gz); st=noise2(*gz,26,61)*.7+noise2(*gz,8,62)*.3; de=noise2(*gz,17,63); hh=steil(*gz); n=0
    for x,z,a,p,b,s,d,st_ in zip(*gz,dw,dp,db,st,de,hh):
        if a<2.7 or p<1.7 or b<1.9 or not frei_(x,z) or not sperre(x,z,.3): continue
        if weg(GRABEN_W,x,z)<2.6 or weg(HOHLWEG,x,z)<3.4: continue
        edge=(z-203)/9
        if edge<1 and rnd.rand()>.35+.65*edge: continue
        if not platz(x,z,2.75+.9*d+(.5 if edge<1 else 0)): continue
        k=('fichte1','fichte2','fichte3')[rnd.choice(3,p=[.45,.35,.2])] if s>.47 else ('buche1','buche2','birke')[rnd.choice(3,p=[.5,.28,.22])] if s<.40 else ('fichte1','buche1','birke','fichte2')[rnd.randint(4)]
        r_,h=BAUM[k]; q=rnd.uniform(.78,1.18); y=float(hat(x,z))-.06; item(k,x,z,None,q,y); e=max(.12,r_*q*.95); solid((x-e,y,z-e),(x+e,y+h*.55*q,z+e)); WACHS.append((x,z)); n+=1
    print('trees',n)
wald()
def unterholz():
    N=38000; x=rnd.uniform(X0,X1,N); z=rnd.uniform(201,Z1,N); dw=weg(WEG,x,z); dp=weg(PFAD,x,z); db=weg(BACH,x,z); f=noise2(x,z,9,71)*.65+noise2(x,z,3.1,72)*.35; g=noise2(x,z,11,73)*.65+noise2(x,z,3.7,74)*.35; j=noise2(x,z,14,75); u=rnd.rand(N); c={}
    for i in range(N):
        X,Z=x[i],z[i]
        if dw[i]<2.0 or dp[i]<1.2 or db[i]<1.3 or not frei_(X,Z,-1.5) or not sperre(X,Z,-.2) or weg(GRABEN_W,X,Z)<1.8 or weg(HOHLWEG,X,Z)<2.2: continue
        k=None
        if j[i]>.57 and u[i]<.13: k='jungf'
        elif f[i]>.56 and u[i]<.42: k='farn'
        elif g[i]>.60 and u[i]<.24: k='brombeere'
        elif f[i]<.42 and u[i]>.94: k='hasel'
        elif g[i]<.44 and u[i]>.92: k='busch'
        elif db[i]<4.5 and u[i]<.3: k='kraut'
        elif u[i]>.76 and u[i]<.90: k='streu'
        elif u[i]>.62 and u[i]<.70 and f[i]>.42: k='kurz'
        if not k: continue
        s=rnd.uniform(.75,1.25)
        if k=='streu' and steil(X,Z)>.22: continue
        if k in('jungf','hasel','busch','brombeere') and not platz(X,Z,1.35 if k!='brombeere' else 1.0): continue
        item(k,X,Z,None,s); c[k]=c.get(k,0)+1
        if k in('jungf','hasel'): BUSH.append([round(float(X),2),round(float(Z),2),round(.95*s,2)]) 
        elif k in('busch','brombeere'): BUSH.append([round(float(X),2),round(float(Z),2),round(.8*s,2)])
    print('undergrowth',c)
unterholz()
def steine():
    n=0
    for _ in range(5000):
        x,z=rnd.uniform(X0+2,X1-2),rnd.uniform(204,Z1-2); b=float(weg(BACH,x,z)); s=float(steil(x,z))
        if n>150: break
        if b<1.0 or weg(WEG,x,z)<2.4 or weg(PFAD,x,z)<1.6 or not frei_(x,z) or not sperre(x,z,.8): continue
        if rnd.rand()>(.55 if b<6 else .14)+.8*(s>.35)+.25*(noise2(x,z,15,81)>.66): continue
        k=('fels1','fels2','fels3')[rnd.choice(3,p=[.42,.40,.18])]; q=rnd.uniform(.75,1.25); w={'fels1':.85,'fels2':.5,'fels3':1.35}[k]*q
        if not platz(x,z,w+1.1): continue
        y=float(hat(x,z)); item(k,x,z,None,q,y-.05); n+=1; t={'fels1':1.05,'fels2':.5,'fels3':1.85}[k]*q*.92; solid((x-w*.78,y-.2,z-w*.72),(x+w*.78,y+t*.8,z+w*.72),'wall' if k=='fels3' else 'soft'); SPERR.append((x,z,w))
    print('stones',n)
steine()
for _ in range(70):
    x,z=rnd.uniform(4,192),rnd.uniform(206,316)
    if weg(WEG,x,z)>2.6 and weg(BACH,x,z)>2 and frei_(x,z) and sperre(x,z,.5) and platz(x,z,1.2): item('stumpf',x,z,None,rnd.uniform(.8,1.3)); y=float(hat(x,z)); solid((x-.25,y,z-.25),(x+.25,y+.42,z+.25),'soft')
for _ in range(1100): # branches on the ground
    x,z=rnd.uniform(X0+1,X1-1),rnd.uniform(200,Z1-1)
    if weg(WEG,x,z)>1.9 and weg(BACH,x,z)>1.3 and frei_(x,z,-2) and steil(x,z)<.3: item('ast',x,z,None,rnd.uniform(.6,1.35))
# grass of the open ground
GRASS+=[[8,168,56,204],[60,192,90,204],[62,179,78,191],[104,190,131,204],[110,180,136,190],[142,184,172,204],[27,161.5,60,167.5],[118,161.5,166,166]]
def wiese():
    N=26000; x=rnd.uniform(X0,X1,N); z=rnd.uniform(157.5,209,N); m=noise2(x,z,10,91)*.6+noise2(x,z,3,92)*.4; e=anteil(x,z)[:,2]; k=0
    for i in range(N):
        X,Z=x[i],z[i]
        hi=any(g[0]<X<g[2] and g[1]<Z<g[3] for g in GRASS)
        if e[i]>(.7 if hi else .40) and rnd.rand()<.94 or Z<162 and rnd.rand()<.75 or not hi and (m[i]<.52 and rnd.rand()<.92) or Z>203 and rnd.rand()<.5: 
            if rnd.rand()<.22: item('kurz',X,Z,None,rnd.uniform(.7,1.1))
            continue
        if weg(GRABEN_W,X,Z)<1.5 or weg(HOHLWEG,X,Z)<2.2 or not sperre(X,Z): continue
        item('gras' if rnd.rand()<.86 else 'kraut',X,Z,None,rnd.uniform(.72,1.12)*(.8 if m[i]<.45 else 1)); k+=1
    print('grass',k)
wiese()
for (a,b),(c,d) in zip(HOHLWEG[1:],HOHLWEG[2:]): # hedges on both sides of the sunken lane
    L=np.hypot(c-a,d-b); n_=np.array([-(d-b),c-a])/L
    for s in(-1,1):
        for t in np.arange(0,L,1.15): p=np.array([a,b])+np.array([c-a,d-b])*t/L+n_*s*(4.7+rnd.uniform(-.4,.4)); item('busch' if rnd.rand()<.7 else 'hasel',*p,None,rnd.uniform(.8,1.15)); BUSH.append([round(float(p[0]),2),round(float(p[1]),2),.8])
for i,(x,z) in enumerate(((22.6,196),(9.4,186),(20.4,176),(19.0,165),(7.6,166))): item('buche2',x,z,None,.75); y=float(hat(x,z)); solid((x-.14,y,z-.14),(x+.14,y+6,z+.14))
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- streets of the town ----------
def brandauto(m='ausgebrannt'):
    """a car after the fire: no glass, no tyres, doors open"""
    b=B(); M_=T((0,0,0),(0,-90,0)); b.prism(m,[(-2.2,.30),(2.15,.30),(2.27,.47),(2.2,.70),(1.15,.84),(-1.55,.88),(-2.2,.82),(-2.28,.5)],-.86,.86,.04,M_); b.prism(m,[(.42,1.28),(-.75,1.32),(-1.1,1.25),(-1.0,1.20),(.38,1.22)],-.68,.68,.02,M_)
    for s in(-1,1):
        for z0,y0,z1,y1 in((1.12,.84,.40,1.24),(-.24,.86,-.24,1.26),(-1.6,.88,-1.02,1.24)): b.tube(m,[(s*.78,y0,z0),(s*.68,y1,z1)],.03,5)
        for z in(1.35,-1.38): b.cyl('russ',(s*.78,.2,z),.21,.18,0,12,.02)
    Q(b,'russ',(-.7,.84,-1.4),(.7,.87,1.0),.01); return b,[(-.88,0,-2.25,.88,.86,2.25),(-.7,.8,-1.2,.7,1.3,.5)]
def bahn():
    """a tram that stopped for good"""
    b=B(); L=6.4; m='tram'; Q(b,'russ',(-L,.28,-1.15),(L,.5,1.15),.02)
    for s in(-1,1):
        Q(b,m,(-L,.5,s*1.2-.04),(L,1.25,s*1.2+.04),.02); Q(b,m,(-L,2.45,s*1.2-.04),(L,2.95,s*1.2+.04),.02); [Q(b,m,(x-.07,1.25,s*1.2-.04),(x+.07,2.45,s*1.2+.04),.01) for x in np.linspace(-L+.1,L-.1,10)]
        Q(b,m,(s*L-.05,.5,-1.2),(s*L+.05,1.25,1.2),.03); Q(b,m,(s*L-.05,2.35,-1.2),(s*L+.05,2.95,1.2),.03); [Q(b,m,(s*L-.05,1.25,z-.06),(s*L+.05,2.35,z+.06),.01) for z in(-1.12,1.12)]; Q(b,'trim',(-L,1.18,s*1.245-.012),(L,1.27,s*1.245+.012),.004)
        for x in(-3.8,-2.4,2.4,3.8): b.cyl('russ',(x,.36,s*.75),.36,.12,2,14,.02)
    b.prism(m,[(-1.2,2.95),(1.2,2.95),(.9,3.18),(-.9,3.18)],-L,L,.03,T((0,0,0),(0,90,0))); [Q(b,'wood',(x-.25,.5,z-.45),(x+.25,.95,z+.45),.01) for x in np.linspace(-4.5,4.5,6) for z in(-.65,.65)]; b.tube('steel',[(-.6,3.2,0),(.2,3.9,0),(-.5,4.3,0)],.02,5)
    return b,[(-L,0,-1.2,L,1.25,1.2),(-L,2.45,-1.2,L,3.2,1.2)]
MATS.update({'tram':('sheet',.4,(.50,.44,.30),1,.1),'lack_oliv':('paint',.5,(.12,.13,.09),.8,.1)})
def st(f,x,z,rot=0):
    """things in the street; what stands askew gets smaller boxes"""
    b,s=f; V.merge(b,T((x,0,z),(0,rot,0))); R=T((x,0,z),(0,rot,0))
    for q in s:
        if abs(((rot+45)%90)-45)<12: cs=[(q[0],q[2],q[3],q[5])]
        else: n=max(1,int(round((q[5]-q[2])/1.1))); m=max(1,int(round((q[3]-q[0])/1.1))); cs=[(q[0]+(q[3]-q[0])*i/m,q[2]+(q[5]-q[2])*j/n,q[0]+(q[3]-q[0])*(i+1)/m,q[2]+(q[5]-q[2])*(j+1)/n) for i in range(m) for j in range(n)]
        for c in cs: p=np.array([(R@np.array([X,0,Z_,1]))[:3] for X in(c[0],c[2]) for Z_ in(c[1],c[3])]); solid((p[:,0].min(),q[1],p[:,2].min()),(p[:,0].max(),q[4],p[:,2].max()),'soft')
st(bahn(),98.6,91.2,72); SOOT.append((98.6,.4,91.2,5,.4))
for x,z,r_ in((90.8+3,133.5,14),(100.4,117.6,190),(93.6,82,-6),(100.6,72.6,170),(74,104.4,80),(121,107.6,-96),(140.5,63.8,95),(60,62.4,84),(33,106.4,100),(168,104,-80),(77.4,30.6,30),(118.6,52.4,-50),(147.8,92,5),(46.6,78,182),(149.6,122,170),(45.2,124,8)): st(brandauto(),x,z,r_); SOOT.append((x,.05,z,3.0,.62))
for m,x,z,r_ in(('lack_grau',90.4+3,112.8,2),('lack_blau',57,107.6,-92),('lack_weiss',132,103.4,88),('lack_schwarz',158,64.6,93),('lack_rot',22,61.4,-88),('lack_grau',183,107.4,90)): st(sedan(m),x,z,r_)
st(lkw('lack_oliv'),76.4,52.6,115); st(lkw(),109.6,63.2,78); st(wrack(),104.6,34.2,-28); SOOT+=[(104.6,.3,34.2,4.5,.6),(109.6,.3,63.2,4,.55)]
# heaps of rubble: what fell from the houses lies before them
HAUFEN=((90.6,121.6,2.0,2.6,1.0),(104.6,115.4,2.2,2.6,1.15),(91.0,98.4,1.8,2.6,1.2),(103.8,96.2,1.9,3.0,1.3),(90.4,83.4,2.2,2.6,1.4),(105.6,83.4,2.4,2.2,1.5),(103.6,70.2,1.7,2.4,1.0),(91.2,70,1.9,2.2,1.05),(72,99.6,2.4,1.6,1.1),(127,101,2.8,1.7,1.2),(147.4,87.6,2.6,2.0,1.1),(142.8,82.4,2.4,2.2,1.3),(49.8,92.6,2.2,2.6,1.25),(43.2,72,2.0,2.4,1.1),(71.4,38.6,1.9,2.8,1.25),(72,52,1.8,2.3,1.0),(122.6,48.6,2.0,2.6,1.2),(122.8,37,2.2,2.6,1.35),(130,24.4,2.6,1.7,1.2),(86,25.4,2.5,1.3,.95),(112.6,25.8,2.6,1.6,1.2),(58,113.0,1.7,1.4,.8),(130.6,119,1.8,2.2,1.0),(150.4,111,2.2,1.6,1.0),(164,82.4,2.4,1.8,1.1),(32,82.2,2.6,1.7,1.1),(147,44,2.0,2.4,1.1),(44.8,40,2.2,2.4,1.2),(24,62.4,2.0,1.5,.9),(176,62.6,2.2,1.6,.95),(115.6,60.6,2.0,1.5,1.0),(82.6,60.4,2.4,1.5,1.05),(98.4,56.4,2.0,1.3,.8),(113.4,41,1.7,1.7,.85),(81,42.4,1.8,1.5,.8))
for i,(x,z,a,b,h) in enumerate(HAUFEN): huegel(x,z,a,b,h,400+i); SCHUTT.append((x,z,max(a,b)*1.6))
for i,a in enumerate(((79,113,88.4,123),(106,113,112.4,122),(133,113,143,123.6),(52,86,61,99),(26,68,40,80),(135,85,144,99),(171,85,183,98),(134,69,144,79),(26,18,41,34),(132.2,26,144.4,40),(154,27,168,37))): # inside the ruins
    r=np.random.RandomState(500+i); w,d=a[2]-a[0],a[3]-a[1]
    for k in range(3 if w*d<110 else 4): u=[.27,.72,.30,.74][k]; v=[.30,.42,.74,.76][k]; huegel(a[0]+w*u,a[1]+d*v,r.uniform(1.0,1.5),r.uniform(1.0,1.6),r.uniform(.7,1.15),520+i*7+k)
    for k in range(5): item('balken',a[0]+r.uniform(1,w-1),a[1]+r.uniform(1,d-1),None,r.uniform(.8,1.3),.05)
# barricades and sandbag positions; the gap is always wide enough
def sperrung(x0,z0,x1,z1,h=1.1): bags(x0,z0,x1,z1,h)
for a in((92.4,127.4,95.6,127.4),(97.8,127.4,101.8,127.0),(92.2,105.6,94.8,105.0),(98.4,105.2,102.6,105.8),(92.6,75.6,96.2,75.4),(98.6,75.6,101.6,75.2),(93,58.6,96.8,58.2),(99.4,58.4,103.2,58.8),(88.2,34.6,92.4,34.6),(101.6,29.6,106.0,29.6),(94.4,27.8,95.8,27.8),(99.8,27.8,101.4,27.8),(108.6,38.8,112.0,38.4),(76,46.2,79.2,46.6),(117,31.6,120.6,31.2),(60.6,105,60.8,108.2),(133.2,101.4,133.2,104.4),(46.4,100.6,49.0,100.6),(145.6,99.2,148.4,99.2),(145.4,69.4,148.6,69.4),(43.8,58.4,46.4,58.4),(71.4,137.2,75.6,137.0),(112,136.6,116.4,136.8),(25,132.6,29.4,132.8),(164.6,132.8,169,132.6)): sperrung(*a)
MGT=[(93.95,126.2,180,100),(165.8,131.5,180,110),(27.2,131.4,180,110),(100.5,104.2,180,80),(94.4,74.2,180,70),(147,98,180,80),(97.6,26.4,180,110),(90.3,33.4,180,100),(118.8,30.2,180,100)]
for x,z,_,_ in MGT[:1]+MGT[4:5]+MGT[6:]: 
    for s in(-1,1): bags(x+s*1.75,z+.9,x+s*1.75,z-.5,.78)
for x,z in((96.7,130.6),(99.6,131.4),(93.8,131),(96.4,108.4),(97,78.6),(94.6,62),(101,62.6),(86,58.6),(108.6,56.6),(46,103),(149.4,104),(47.4,61),(150,60.8)): item('igel',x,z,None,1.,0.); solid((x-.55,0,z-.55),(x+.55,1.,z+.55),'glass')
wire(84,140.5,91,140.5); wire(103,140.4,112,140.5); wire(56,139.6,64,140); wire(131,139.8,141,140.2)
for x,z,r_,n in((95,116.2,12,5),(80.6,103.4,5,4),(118.6,104.8,15,6),(107.6,66.4,20,5),(106.9,48.4,30,6),(84.6,50.4,10,4),(116,44.4,3,5),(41,103,0,4),(149,72,15,5),(148.6,34,30,4)): kistenstapel(x,z,r_,n,seed=int(x))
for x,z in((88.4,97),(88.2,96.3),(105.6,110),(74.2,47.6),(74.9,47.2),(120.8,56.4),(44.2,86),(151.4,81.6),(103.6,107),(110.8,42.6),(56.4,122.4),(112.6,125)): st(barrel(),x,z)
for m,x,z,r_ in(('gruen',76.6,102.2,0),('gruen',117.8,101.2,4),('gruen',71.6,26,90),('gruen',138.6,68.6,0),('gruen',42.8,96,90),('gruen',152.2,96,90)): st(dumpster(m),x,z,r_)
kistenstapel(107,27.4,10,8,seed=11); kistenstapel(82.4,28.4,80,6,seed=12); kistenstapel(70.6,134.6,20,5,seed=13); kistenstapel(119.8,135.2,-15,6,seed=14)
# the well in the middle of the square
V.lathe('stone',[(2.5,0),(2.5,.62),(2.35,.70),(2.1,.70),(2.05,.35),(0,.35)],(97,0,43),1,14); V.lathe('stone',[(.55,.3),(.5,1.5),(.7,1.7),(.35,1.9),(.28,2.6),(0,2.6)],(97,0,43),1,12); solid((95.2,0,41.2),(98.8,.7,44.8)); solid((96.4,0,42.4),(97.6,2.4,43.6)); solid((94.6,0,42.1),(99.4,.7,43.9)); solid((96.1,0,40.6),(97.9,.7,45.4)); huegel(99.4,44.6,1.4,1.2,.6,450)
FLAG=[93.2,0.,29.6]; V.cyl('steel',(FLAG[0],4.2,FLAG[2]),.05,8.4,1,10); V.cyl('stone',(FLAG[0],.2,FLAG[2]),.35,.4,1,12); solid((FLAG[0]-.3,0,FLAG[2]-.3),(FLAG[0]+.3,.45,FLAG[2]+.3),'soft')
# lamp posts, some knocked over, wires hanging down
for i,(x,z,dx,dz) in enumerate(((90.6,136,1,0),(103.6,124,-1,0),(90.6,112.6,1,0),(103.6,99,-1,0),(90.6,88,1,0),(103.6,76,-1,0),(74,58.8,0,1),(120,58.8,0,1),(73,26.4,1,0),(121.6,27,-1,0),(66,110,0,-1),(126,110,0,-1),(30,110,0,-1),(172,110,0,-1),(36,67,0,-1),(160,67,0,-1))):
    if i%4==1: V.merge((lambda b:(b.cyl('black',(0,.08,0),.055,5.6,0,8),b.box('black',(2.9,.12,0),(.4,.1,.2),.02),b)[2])(B()),T((x,0,z),(0,37*i,2))); V.cyl('black',(x,.35,z),.1,.7,1,8); solid((x-.1,0,z-.1),(x+.1,.7,z+.1))
    else: slamp(x,z,dx,dz,0,False)
def draehte(a,b,c=.5):
    a,b=np.array(a,float),np.array(b,float); 
    with fein(): V.tube('black',[a+(b-a)*t-[0,c*4*t*(1-t),0] for t in np.linspace(0,1,6)],.012,4)
for z in(113,96.4,79.6,70.4): draehte((89.3,6.6,z),(104.8,6.8,z+rnd.uniform(-2,2)),.7)
V.tube('black',[(89.2,6.8,86),(92,5.2,86.4),(94.6,2.2,87),(95.2,.05,87.6),(96.6,.03,88.6)],.012,4)
# gardens in the outskirts
def zaun(x0,z0,x1,z1,k='gitter'):
    L=np.hypot(x1-x0,z1-z0); st_=2. if k=='gitter' else 1.9; n=max(1,int(L/st_)); d=np.array([x1-x0,z1-z0])/L; a=np.arctan2(-d[1],d[0])
    for i in range(n):
        if rnd.rand()<.16: continue
        c=np.array([x0,z0])+d*L*(i+.5)/n; 
        if k=='gitter': item('gitter',*c,a+rnd.uniform(-.03,.03),1.,0.); e=np.abs(d)*L/n/2+.05; solid((c[0]-e[0],0,c[1]-e[1]),(c[0]+e[0],1.3,c[1]+e[1]),'glass')
        else: item('pfosten',*c,None,rnd.uniform(.9,1.1),0.)
for a in((78.2,126.6,78.2,138),(78.2,138,88.6,138),(105.6,137.6,111.2,137.6),(105.6,126,105.6,137.6),(59.4,111.8,59.4,121),(130.2,112.6,130.2,124.6),(18.4,112.6,18.4,130),(38.6,113,38.6,126),(157,112.4,157,127),(177,113,177,130),(84,130.4,88.8,130.4)): wallrow(*a,1.25,['brick','stone'][rnd.randint(2)],.3)
for a in((61,128.8,75,128.8),(114,129.6,126,129.6),(52,112.2,52,126),(22,127.6,35,127.6),(160,128.6,173,128.6),(143.6,113,143.6,130)): zaun(*a)
for a in((40,137,60,137),(122,137.8,132,137.8),(4,136,18,136),(176,136,194,136),(62,136.8,70,137.2),(152.6,137,163,137)): zaun(*a,'pfosten')
for x,z,k,s in((66,132.6,'buche2',.5),(72,131.4,'buche2',.42),(118,133,'buche2',.5),(123.6,134,'buche2',.44),(28,130.4,'buche2',.52),(33.6,134.4,'birke',.7),(166,130.8,'buche2',.5),(170.8,134.8,'buche2',.46),(82,134,'buche2',.52),(110,131.4,'birke',.66),(148.8,134.6,'fichte2',.62),(10,130,'fichte2',.6),(186,131,'buche2',.6),(56,115.4,'buche2',.5),(74.6,34,'buche2',.5),(119.4,40.4,'buche2',.5),(76.6,56.2,'splitter1',.9),(116.6,28.6,'splitter1',1.),(51.4,30,'buche2',.6),(150,20,'buche2',.55),(48.6,16,'birke',.8),(170,74+8,'buche2',.5)): item(k,x,z,None,s,-.05); solid((x-.14,0,z-.14),(x+.14,5*s if 'spl' not in k else 2.2,z+.14)); 
def garten():
    N=9000; x=rnd.uniform(X0+.3,X1-.3,N); z=rnd.uniform(.5,157,N); b=belag(x,z); w=anteil(x,z); g=noise2(x,z,5,95)*.6+noise2(x,z,1.9,96)*.4
    for i in range(N):
        X,Z=x[i],z[i]
        if b[i]!='' or any(h[0]-.3<X<h[2]+.3 and h[1]-.3<Z<h[3]+.3 for h in HOUSES) or TR[int(round(Z))-Z0,int(round(X))-X0] and Z>138: continue
        u=rnd.rand(); near=Z>111
        if w[i,1]>.35 and g[i]>.40: item('gras' if u<.22 and near else 'kraut' if u<.42 else 'kurz',X,Z,None,rnd.uniform(.6,1.),0.)
        elif u<.10: item(['kraut','kurz','ziegel','scherben'][rnd.randint(4)],X,Z,None,rnd.uniform(.5,1.),0.)
garten()
for x0,z0,x1,z1 in((61,111.4,76,111.4),(114,111.6,128,111.6),(20,111.4,36,111.4),(160,111.6,175,111.6),(62,133.8,70,133.8),(116,131.6,126,131.6),(24,129.2,34,129.2),(162,130,172,130)): # hedges gone wild
    for t in np.arange(0,1,.055):
        if rnd.rand()<.82: X=x0+(x1-x0)*t; Z=z0+(z1-z0)*t+rnd.uniform(-.2,.2); item('busch',X,Z,None,rnd.uniform(.7,1.),0.); BUSH.append([round(X,2),round(Z,2),.7])
# loose stuff on roads and pavements: denser near the houses
def truemmer():
    n=0
    for _ in range(8500):
        x,z=rnd.uniform(0,194),rnd.uniform(2,138)
        if any(h[0]<x<h[2] and h[1]<z<h[3] for h in HOUSES): continue
        d=min(np.hypot(max(h[0]-x,0,x-h[2]),max(h[1]-z,0,z-h[3])) for h in HOUSES)
        if rnd.rand()>(.17 if PLATZ[0]<x<PLATZ[2] and PLATZ[1]<z<PLATZ[3] else .10)+.92*np.exp(-d/2.3): continue
        if 60<z<137 and not(30<x<165) and rnd.rand()<.5: continue
        u=rnd.rand(); k='scherben' if u<.42 else 'ziegel' if u<.72 else 'ziegel2' if u<.86 else 'streu' if u<.94 else 'balken' if u<.985 else 'brocken'; item(k,x,z,None,rnd.uniform(.5,1.05),0. if k!='brocken' else -.08); n+=1
        if k=='brocken': solid((x-.32,0,z-.3),(x+.32,.4,z+.3),'soft')
    print('debris',n)
truemmer()
for x,z,r_,s in((97.6,120,1.7,.7),(95,100.4,1.5,.6),(99.8,84.4,1.8,.7),(95.4,67.6,1.6,.6),(104,51,1.9,.7),(86,42,1.7,.6),(64,105.6,1.6,.6),(141,106,1.6,.6),(90,62,1.5,.5),(118,63.6,1.6,.6),(83.6,33.4,2.0,.7),(100.6,50.6,2.1,.75),(112.4,55,1.7,.6),(88.4,53.6,1.8,.6),(106.4,36.4,1.5,.6),(78.6,41.6,1.4,.5)): # shell marks in the road
    n=14; P_=[[x,.012,z]]+[[x+np.cos(a)*r_*q,.014,z+np.sin(a)*r_*q] for a,q in zip(np.arange(n)*6.283/n,rnd.uniform(.75,1.2,n))]; V.add('schutt',P_,[w for i in range(n) for w in(0,1+(i+1)%n,1+i)],np.tile([0,1.,0],(n+1,1))); SOOT.append((x,0,z,r_*1.7,.6)); [item(['ziegel','brocken','scherben'][rnd.randint(3)],x+rnd.normal(0,r_*.7),z+rnd.normal(0,r_*.7),None,rnd.uniform(.4,.7),0.) for _ in range(7)]
# the front of the town hall: steps, pillars, balcony, a gable with a clock, a small bell tower
bx('stone',(93.6,0,24.1),(102.4,.14,27.0),.01,1.5); solid((93.6,0,24.1),(102.4,.14,27.0))
for x,h in((94.5,3.3),(96.7,3.3),(99.3,3.3),(101.5,1.5)): V.lathe('stone',[(.34,.14),(.34,.34),(.25,.42),(.23,h*.5),(.21,h-.16),(.31,h-.05),(.31,h)] if h>3 else [(.34,.14),(.34,.34),(.25,.42),(.24,h-.2),(.17,h),(0,h-.1)],(x,0,26.55),1,12); solid((x-.27,.0,26.28),(x+.27,h,26.82))
bx('stone',(93.9,3.3,24.1),(100.6,3.62,26.95),.01,1.2); bx('ziegelwand',(100.6,3.34,24.1),(101.3,3.58,25.6),.01,1); solid((93.9,3.3,24.1),(100.9,3.62,26.95)); huegel(102.0,26.0,1.1,1.2,.7,471)
for x in np.arange(94.15,100.4,.42): 
    if rnd.rand()<.82: V.lathe('stone',[(.07,3.62),(.045,3.8),(.085,4.0),(.045,4.25),(.07,4.38)],(x,0,26.75),1,6)
bx('stone',(93.95,4.38,26.6),(99.6,4.52,26.9),.01,1.5); solid((93.95,3.6,26.6),(99.6,4.52,26.9))
wand('x',23.98,93.5,102.5,10.15,13.4,1,'putz_weiss',me='ziegelwand',ops=[],blobs=[(101.6,13.0,1.2,1.9),(95,10.8,0,1.1)],t=.5,seed=61); bx('stone',(93.3,10.1,23.7),(102.7,10.4,24.5),.01,2); SOOT.append((101,12.4,24.3,2.4,.5))
V.cyl('weiss_' if 'weiss_' in MATS else 'porcelain',(98,12.1,24.27),1.0,.08,2,22); V.cyl('black',(98,12.1,24.25),1.1,.06,2,22)
for a,l in((40,.62),(200,.85)): V.box('black',(98+np.sin(np.radians(a))*l/2,12.1+np.cos(np.radians(a))*l/2,24.33),(.06,l,.02),.004,M=None) if a%180==0 else V.tube('black',[(98,12.1,24.33),(98+np.sin(np.radians(a))*l,12.1+np.cos(np.radians(a))*l,24.33)],.03,4)
for i in range(12): a=i*.5236; V.box('black',(98+np.sin(a)*.84,12.1+np.cos(a)*.84,24.32),(.07,.07,.02),.004)
P_=np.array([(93.2,13.35,24.35),(102.8,13.35,24.35),(98,15.6,24.35)]); V.add('putz_weiss',P_[:2].tolist()+[P_[2].tolist()],[0,1,2]); V.add('innen',P_-[0,0,.5],[0,2,1])
for a,b in((P_[0],P_[2]),(P_[2],P_[1])): n=np.array([-(b-a)[1],(b-a)[0],0]); n=n/np.linalg.norm(n); n=n if n[1]>0 else -n; q=np.array([a+[0,0,.25],b+[0,0,.25],b-[0,0,9.],a-[0,0,9.]]); V.add('dachziegel',q+n*.1,[0,1,2,0,2,3],np.tile(n,(4,1))); V.add('dachstuhl',q,[0,2,1,0,3,2],np.tile(-n,(4,1))); e=np.array([a+[0,0,.25],b+[0,0,.25],b+[0,0,.25]+n*.16,a+[0,0,.25]+n*.16]); V.add('stone',e,[0,1,2,0,2,3],np.tile([0,0,1.],(4,1)))
bx('putz_weiss',(96.8,12.6,13.6),(99.2,16.2,16.0),.02,1.6)
for s in(-1,1): face('x',14.8+s*1.21,97.45,98.55,14.2,15.7,s,'dunkel',2); face('z',98+s*1.21,14.25,15.35,14.2,15.7,s,'dunkel',2)
for i,(a,b) in enumerate((((96.6,16.2),(99.4,16.2)),((99.4,16.2),(99.4,13.4)),((99.4,13.4),(96.6,13.4)),((96.6,13.4),(96.6,16.2)))): V.add('dachziegel',np.array([(a[0],16.15,a[1]),(b[0],16.15,b[1]),(98,18.9,14.8)]),[0,1,2])
solid((93.5,10.1,15.),(102.5,13.4,24.3))
# what is left of the market: stalls, torn cloth
for x,z,r_,k in((84,39.5,8,0),(88.6,44.6,-20,1),(107.6,52.6,30,1),(80.4,47.6,70,0),(111,46.6,-50,0),(104.4,45.6,5,1)):
    b=B()
    for i,(sx,sz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): h=2.1 if not(k and i>1) else .7; b.tube('dachstuhl',[(sx*1.15,0,sz*.8),(sx*1.15+(.0 if h>2 else .2),h,sz*.8)],.035,4)
    Q(b,'bretter',(-1.25,.78,-.75),(1.25,.84,.75 if not k else .1),.01); n=6; P_=[(sx*1.25*(1-.06*j),2.12-(.42*(j/2)**2 if not k else .75*(j/2)**1.5)-.07*np.sin(3.14*(i/n)),-.9+j*.9) for j in range(3) for i in range(n+1) for sx in(2*i/n-1,)]; I=[w for j in range(2) for i in range(n) for a in(j*(n+1)+i,) for w in(a,a+n+1,a+n+2,a,a+n+2,a+1)]; b.add('tarnnetz' if k else 'plane',P_,I); b.add('tarnnetz' if k else 'plane',np.array(P_)-[0,.015,0],np.array(I).reshape(-1,3)[:,::-1]); st((b,[(-1.25,0,-.75,1.25,.84,.75)]),x,z,r_)
for i,(x,z,a,b,h) in enumerate(((90.5,49.5,2.2,1.6,.75),(104.8,40.2,1.9,1.9,.7),(76.5,33.5,2.0,2.6,1.1),(116.4,35.4,1.8,2.2,.95),(93.8,55.6,1.6,1.3,.6),(109.4,29.4,1.7,1.5,.8))): huegel(x,z,a,b,h,480+i); SCHUTT.append((x,z,max(a,b)*1.9))
# lanterns: some rooms, no other light in this town
for x,z in((94.6,9.4),(101.8,10.),(88,9.6),(98,19.6),(87,20.4),(67.6,43),(131.4,46),(69,122.6),(120.8,122.8),(112,97),(78,96.6),(113.6,78),(167.4,121.8),(29,121.6)):
    V.cyl('black',(x,2.75,z),.006,.5,1,6); V.box('glow_funzel',(x,2.42,z),(.10,.15,.10),.02); V.box('black',(x,2.52,z),(.14,.03,.14),.01); lamp(x,2.36,z,WARM,1.7,.06)
print(_n:=globals().get('_n',0)+1,'solids',len(SOLID),'verts',sum(v[4] for v in V.m.values())) if os.environ.get('COUNT') else None
# ---------- things that can be blown up stand here; the game puts the models there ----------
ZIELE=[('radio',(101.8,0,236.4,200),'wald'),('depot',(94.6,0,231.6,150),'wald'),('gun',(76,0,140.4,180),'graben'),('depot',(64,0,143.6,180),'graben'),('gun',(136.6,0,110.6,180),'rand'),('depot',(82.6,0,128.6,180),'rand'),('gun',(94.6,0,64,180),'strasse'),('radio',(115.4,0,95.4,200),'strasse'),('gun',(103.6,0,38.6,180),'markt'),('radio',(103.6,0,9.0,180),'markt'),('depot',(116.6,0,24.2,180),'markt')]
SECT=[('wald','Wald',300.,[LAGER[0],LAGER[1],13.]),('graben','Schützengraben',205.,[97,151.5,16.]),('rand','Stadtrand',140.,[97,121,13.]),('strasse','Hauptstraße',111.,[97,84,13.]),('markt','Marktplatz',58.,[97,30,14.])]
COMMAND=[94.6,11.2]
