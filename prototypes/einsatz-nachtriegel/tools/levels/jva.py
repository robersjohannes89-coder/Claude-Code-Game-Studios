# PROTOTYPE - NOT FOR PRODUCTION
# A prison wing at night ("JVA Nord, Haus C"): service corridor, cell hall with single cells, high-security wing, workshop, laundry, boiler room,
# sick bay, long middle corridor, delivery yard gate, kitchen, dining room, control room, changing room, entrance lock and visiting room.
H=3.1; X1=36; Z1=26; YARD=False; TD=26; BARE=()
Q_.chord=.03; Q_.lo=8; Q_.hi=22 # a big building: fewer faces on round things
_round_box=B.box
def _box(s,mat,c,size,bev=0.006,seg=1,M=None,div=None):
    """sharp edges are plain faces (a quarter of the corners); only soft things keep the rounded box"""
    if min(bev,min(size)*.49)>=.025: return _round_box(s,mat,c,size,bev,1,M,max(div,.45) if div else None)
    c=np.asarray(c,float); h=np.asarray(size,float)/2; P=[];N=[];I=[]; k=0; d=max(div,.55) if div else None
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        nu=max(1,int(np.ceil(2*h[u]/d-.01))) if d else 1; nv=max(1,int(np.ceil(2*h[v]/d-.01))) if d else 1
        for sg in(-1,1):
            p=np.zeros(((nv+1),(nu+1),3)); p[...,ax]=sg*h[ax]; p[...,u]=np.linspace(-h[u],h[u],nu+1)[None,:]; p[...,v]=np.linspace(-h[v],h[v],nv+1)[:,None]
            n=np.zeros(3); n[ax]=sg; P.append(p.reshape(-1,3)+c); N.append(np.tile(n,((nu+1)*(nv+1),1)))
            for j in range(nv):
                for i in range(nu):
                    a=k+j*(nu+1)+i; q=[a,a+1,a+nu+2,a,a+nu+2,a+nu+1]; I+=q if sg>0 else q[::-1]
            k+=(nu+1)*(nv+1)
    P=np.concatenate(P); N=np.concatenate(N); uv=boxuv(P,N)
    if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
    s.add(mat,P,np.array(I),N,uv); return s
B.box=_box
XMATS={'lino_h':('lino',.5,(.40,.46,.45),.75,0),'lino_c':('lino',.5,(.52,.50,.44),.8,0),'dado':('paint',.8,(.30,.40,.37),.7,0),'dado_red':('paint',.8,(.40,.22,.18),.7,0),
 'wall_c':('plaster',.4,(.84,.80,.66),1,0),'wall_h':('plaster',.4,(.70,.72,.68),1,0),'bars':('metal',1,(.62,.68,.72),.8,.7),'steelgreen':('paint',.8,(.34,.42,.38),.6,.1),
 'linen':('fabric',2.2,(1.2,1.2,1.18),1,0),'blanket':('fabric',2.2,(.30,.34,.42),1,0),'mat_green':('fabric',2.2,(.22,.34,.28),1,0),'seat':('leather',2,(.14,.24,.34),1,0),'vanwhite':('paint',.5,(.46,.50,.54),.6,.1),'vanblue':('paint',.5,(.08,.14,.34),.5,.1),'tank':('metal',1,(.30,.30,.28),1.3,.4),'glow_tv':('paint',1,(.20,.34,.66),1,0),'wallyard':('concrete',.5,(.55,.56,.58),1,0)}
ROOMS={}
def R(k,x0,z0,x1,z1,w,f,name): ROOMS[k]=(x0,z0,x1,z1,w,f,'tile',name)
R('vgang',0,0,36,2.2,'plaster_grey','floor_paint','Versorgungsgang'); R('werkstatt',0,2.2,6.6,9.4,'brick_in','floor_paint','Werkstatt'); R('waesche',0,9.4,6.6,14.2,'walltile','tile_floor','Wäscherei')
for i in range(5): R('n%d'%(i+1),round(6.6+2.6*i,1),2.2,round(9.2+2.6*i,1),5.9,'wall_c','lino_c','Zelle C%02d'%(i+1))
R('halle',6.6,5.9,27,10.5,'wall_h','lino_h','Zellenflur')
for i in range(4): R('s%d'%(i+1),round(6.6+2.6*i,1),10.5,round(9.2+2.6*i,1),14.2,'wall_c','lino_c','Zelle C%02d'%(i+6))
R('zugang',17,10.5,19.6,14.2,'wall_h','lino_h','Durchgang'); R('kranken',19.6,10.5,27,14.2,'plaster_cream','lino_c','Krankenstation'); R('heizung',19.6,2.2,27,5.9,'brick_in','concrete','Heizraum')
R('h1',27,2.2,30.4,5.9,'wall_h','floor_paint','Sicherheitszelle H1'); R('h2',30.4,2.2,33.8,5.9,'wall_h','floor_paint','Sicherheitszelle H2'); R('nordgang',33.8,2.2,36,5.9,'plaster_grey','floor_paint','Nordschleuse')
R('htrakt',27,5.9,36,10.5,'plaster_grey','floor_paint','Sicherheitstrakt'); R('h3',27,10.5,31.5,14.2,'wall_h','floor_paint','Sicherheitszelle H3'); R('wacht',31.5,10.5,36,14.2,'plaster_cream','lino_c','Wachraum')
R('gang',0,14.2,36,16.6,'wall_h','floor_paint','Mittelgang'); R('liefer',0,16.6,7,26,'brick_in','concrete','Anlieferung'); R('kueche',7,16.6,12.6,26,'walltile','tile_floor','Küche'); R('speise',12.6,16.6,20.4,26,'plaster_cream','lino_c','Speiseraum')
R('zentrale',20.4,16.6,26.2,21.8,'plaster_grey','lino_h','Zentrale'); R('umkleide',20.4,21.8,26.2,26,'plaster_cream','tile_floor','Umkleide'); R('schleuse',26.2,16.6,29.4,21.8,'wall_h','tile_floor','Schleuse'); R('pforte',26.2,21.8,29.4,26,'plaster_grey','tile_floor','Pforte'); R('besuch',29.4,16.6,36,26,'plaster_warm','lino_c','Besuchsraum')
# id, axis, c, s, a, b, swing, hinge
DOORS=[('d0','x',16.6,5.2,'gang','liefer',1,1),('d_vw','x',2.2,3.0,'vgang','werkstatt',1,-1),('d_vh','x',2.2,21.2,'vgang','heizung',1,-1),('d_vn','x',2.2,34.9,'vgang','nordgang',1,1)]
for i in range(5): DOORS.append(('c%d'%(i+1),'x',5.9,round(8.35+2.6*i,2),'halle','n%d'%(i+1),1,-1))
for i in range(4): DOORS.append(('c%d'%(i+6),'x',10.5,round(8.35+2.6*i,2),'halle','s%d'%(i+1),-1,1))
DOORS+=[('d_wk','z',6.6,7.6,'werkstatt','halle',-1,-1),('d_ww','x',9.4,1.6,'werkstatt','waesche',1,-1),('d_wg','x',14.2,4.0,'waesche','gang',-1,1),('d_hz','x',5.9,23.4,'halle','heizung',-1,1),('d_kr','x',14.2,24.2,'kranken','gang',-1,1),('d_zk','z',19.6,12.6,'zugang','kranken',1,-1),
 ('d_ht','z',27,8.2,'halle','htrakt',1,1),('d_hw','x',10.5,33.6,'htrakt','wacht',1,1),('d_wa','x',14.2,33.6,'wacht','gang',-1,-1),('d_kg','x',16.6,10.2,'gang','kueche',1,-1),('d_sg','x',16.6,17.8,'gang','speise',1,1),('d_zg','x',16.6,21.6,'gang','zentrale',1,-1),('d_sc','x',16.6,27.8,'gang','schleuse',1,1),('d_bg','x',16.6,32.4,'gang','besuch',1,-1),
 ('d_lk','z',7,23.0,'liefer','kueche',1,1),('d_ks','z',12.6,24.4,'kueche','speise',1,1),('d_zs','z',20.4,20.4,'speise','zentrale',1,-1),('d_su','z',20.4,24.2,'speise','umkleide',1,1),('d_up','z',26.2,24.4,'umkleide','pforte',1,-1),('d_ps','x',21.8,27.8,'pforte','schleuse',-1,1),('d_pb','z',29.4,23.4,'pforte','besuch',1,1)]
# openings without a door: ax, c, s, width, height
OPEN=[('x',10.5,18.3,1.8,2.5),('x',14.2,18.3,1.8,2.5),('x',5.9,34.9,1.4,2.3),('x',5.9,28.7,2.6,2.5),('x',5.9,32.1,2.6,2.5),('x',10.5,29.25,3.0,2.5)]
# windows: ax, c, s, width, y0, y1
EXTW=[('x',0,s,1.0,2.05,2.65) for s in(5.5,10.0,15.0,26.0,31.0)]+[('z',0,s,1.2,1.7,2.6) for s in(4.0,7.0,12.0)]+[('z',0,19.0,1.0,2.0,2.6)]+[('x',26,s,1.8,1.3,2.5) for s in(9.8,14.6,18.4,31.0,34.4)]+[('x',26,23.2,1.4,1.8,2.5),('x',26,27.8,1.2,1.7,2.5),('z',36,19.4,1.8,1.3,2.5),('z',36,23.2,1.8,1.3,2.5),('z',36,8.2,.9,2.05,2.6),('z',36,4.0,.8,2.1,2.6),('z',36,12.3,1.0,1.4,2.4)]
WIN=EXTW+[('x',16.6,24.4,2.6,1.0,2.45),('z',26.2,19.2,2.6,1.0,2.45),('z',20.4,18.2,2.0,1.0,2.45),('z',12.6,19.6,2.2,1.05,1.95)]
#==
wall('x',2.2,0,36); wall('x',5.9,6.6,36); wall('x',9.4,0,6.6); wall('x',10.5,6.6,36); wall('x',14.2,0,36); wall('x',16.6,0,36); wall('x',21.8,20.4,29.4)
wall('z',6.6,2.2,14.2)
for c in(9.2,11.8,14.4,17.0,19.6): wall('z',c,2.2,5.9); wall('z',c,10.5,14.2)
wall('z',27,2.2,14.2); wall('z',30.4,2.2,5.9); wall('z',33.8,2.2,5.9); wall('z',31.5,10.5,14.2)
for c in(7,12.6,20.4,26.2,29.4): wall('z',c,16.6,26)
#==
# the food hatch is open: take its pane away
GLASS[:]=[g for g in GLASS if not(abs(g[0]-12.6)<.05 and abs(g[3]-12.6)<.05)]
# the outer faces of the outer walls are never seen: keep them out of the light atlas
RECT[:]=[r for r in RECT if not(r[3]=='brick')]
def panel(x,z,I=1.,on=True,rot=0,col=COOL,m='glow_cool'):
    s=(1.2,.03,.3) if not rot else (.3,.03,1.2); V.box(m if on else 'porcelain',(x,H-.016,z),s,.004,div=.4); V.box('white',(x,H-.006,z),(s[0]+.05,.02,s[2]+.05),.004,div=.6)
    if on:
        for k in(-.35,.35): lamp(x+(k if not rot else 0),H-.13,z+(k if rot else 0),col,I*.5,.1)
def cage(x,z,I=.8,on=True,col=TUNG): # round wire-guarded ceiling lamp
    V.lathe('metal',[(0,H-.03),(.16,H-.03),(.16,H-.001)],(x,0,z),1,16); V.lathe('glow_warm' if on else 'porcelain',[(0,H-.11),(.07,H-.1),(.11,H-.03)],(x,0,z),1,16)
    for a in range(4): t=a*np.pi/4; V.tube('black',[(x+np.cos(t)*.14,H-.03,z+np.sin(t)*.14),(x,H-.14,z),(x-np.cos(t)*.14,H-.03,z-np.sin(t)*.14)],.004,4)
    if on: lamp(x,H-.2,z,col,I,.08)
def night(x,y,z,face,I=.22,col=WARM): # night light over a cell door
    b=B(); Q(b,'metal',(-.11,-.05,0),(.11,.05,.035),.008); Q(b,'glow_warm',(-.07,-.025,.035),(.07,.025,.045),.004); V.merge(b,T((x,y,z),(0,face,0)))
    r=np.radians(face); lamp(x+np.sin(r)*.16,y-.04,z+np.cos(r)*.16,col,I,.06)
# ---------- painted dado, floor lines ----------
def dado(k,m='dado',top=1.35):
    x0,z0,x1,z1=ROOMS[k][:4]
    for ax,c,s0,s1,sg in(('x',z0,x0,x1,1),('x',z1,x0,x1,-1),('z',x0,z0,z1,1),('z',x1,z0,z1,-1)):
        t=(TE if (ax,c) in(('x',0),('x',Z1),('z',0),('z',X1)) else TI)/2
        cut=sorted([(d[3]-DW/2-.07,d[3]+DW/2+.07) for d in DOORS if d[1]==ax and d[2]==c and s0<d[3]<s1]+[(o[2]-o[3]/2-.07,o[2]+o[3]/2+.07) for o in OPEN if o[0]==ax and o[1]==c and s0<o[2]<s1]+[(w[2]-w[3]/2-.1,w[2]+w[3]/2+.1) for w in WIN if w[0]==ax and w[1]==c and s0<w[2]<s1 and w[4]<top+.05])
        p=s0+t if s0 in(0,) else s0+.08
        for a,b in cut+[(s1-.08,0)]:
            if a-p>.03:
                o=np.array(P(ax,c,p,.11,sg*(t+.004))); d=np.array(P(ax,0,a-p,0,0),float); u=np.array((0,top-.11,0.)); want=np.array(P(ax,0,0,0,sg),float)
                if np.dot(np.cross(d,u),want)>0: rect(o,d,u,m)
                else: rect(o+d,-d,u,m)
                bx('black',P(ax,c,p,top,sg*t),P(ax,c,a,top+.025,sg*(t+.007)),.001,1.0)
            p=max(p,b)
for k in('halle','gang','zugang','n1','n2','n3','n4','n5','s1','s2','s3','s4','schleuse'): dado(k)
for k in('htrakt','h1','h2','h3','nordgang','vgang'): dado(k,'dado_red' if k!='vgang' else 'dado',1.2)
def line(x0,z0,x1,z1,m='yellow'): rect((x0,.003,z1),(x1-x0,0,0),(0,0,z0-z1),m)
line(6.75,7.05,26.85,7.12); line(6.75,9.3,26.85,9.37); line(27.15,7.0,35.85,7.07); line(.2,15.37,35.8,15.43); line(1.0,18.0,1.08,24.8); line(5.9,18.0,5.98,24.8); line(1.0,24.8,5.98,24.88)
# ---------- signs ----------
from PIL import Image, ImageDraw, ImageFont
_FONT=ImageFont.truetype(f'{OUT}/fonts/BarlowCondensed-SemiBold.ttf',17); _TXT={}
def text(s,x,y,z,face,h=.11,plate='white',ink='black'):
    if s not in _TXT:
        w=int(_FONT.getlength(s))+2; im=Image.new('L',(w,24),0); ImageDraw.Draw(im).text((1,1),s,255,_FONT); a=np.asarray(im)>110; ys=np.where(a.any(1))[0]; a=a[ys.min():ys.max()+1]; runs=[]
        for j,row in enumerate(a):
            i=0
            while i<len(row):
                if row[i]:
                    k=i
                    while k<len(row) and row[k]: k+=1
                    runs.append((i,j,k)); i=k
                else: i+=1
        _TXT[s]=(a.shape,runs)
    (rows,w),runs=_TXT[s]; px=h/13.; W=w*px; hh=rows*px; b=B(); Q(b,plate,(-W/2-.05,-hh/2-.035,0),(W/2+.05,hh/2+.035,.012),.002,1,.5)
    P_=[]; I=[]
    for i,j,k in runs:
        x0,x1,y1=-W/2+i*px,-W/2+k*px,hh/2-j*px; n=len(P_); P_+=[(x0,y1-px,.0145),(x1,y1-px,.0145),(x1,y1,.0145),(x0,y1,.0145)]; I+=[n,n+1,n+2,n,n+2,n+3]
    b.add(ink,P_,I,np.tile([0,0,1.],(len(P_),1))); V.merge(b,T((x,y,z),(0,face,0)))
for i in range(5): text('C0%d'%(i+1),8.35+2.6*i,2.42,5.995,0,.13)
for i in range(4): text('C0%d'%(i+6),8.35+2.6*i,2.42,10.405,180,.13)
text('HAUS C',6.695,2.55,9.0,90,.26); text('WERKSTATT',6.695,2.4,7.6,90); text('HEIZRAUM',23.4,2.42,5.995,0); text('SICHERHEITSTRAKT',26.905,2.45,8.2,-90,.13,'yellow'); text('H1',27.35,2.3,5.995,0,.16,'yellow'); text('H2',30.7,2.3,5.995,0,.16,'yellow'); text('H3',27.4,2.3,10.405,180,.16,'yellow')
for t,x in(('ANLIEFERUNG',5.2),('KÜCHE',10.2),('SPEISERAUM',17.8),('ZENTRALE',21.6),('SCHLEUSE',27.8),('BESUCH',32.4)): text(t,x,2.42,16.505,180)
for t,x in(('WÄSCHEREI',4.0),('HAFTHAUS',18.3),('SANITÄTSRAUM',24.2),('WACHE',33.6)): text(t,x,2.72 if x==18.3 else 2.42,14.295,0)
text('NOTAUSGANG',.14,2.4,1.15,90,.13,'mat_green','white'); text('NOTAUSGANG',35.86,2.4,15.4,-90,.13,'mat_green','white'); text('AUSGANG',27.8,2.82,25.855,180,.15,'mat_green','white'); text('PFORTE',27.8,2.42,21.895,0); text('UMKLEIDE',20.305,2.42,24.2,-90); text('ZUTRITT NUR FÜR PERSONAL',20.305,2.62,20.4,-90,.08)
text('RUHE',12.0,2.55,21.3,0) if False else 0
# ---------- bars ----------
def rod(m,x,z,y0,y1,r=.016): V.lathe(m,[(r,y) for y in np.linspace(y0,y1,5)],(x,0,z),1,6)
def grille(ax,c,a,b,top=2.5,gate=None,swing=1):
    """steel bars from a to b on the line c; gate=(g0,g1) stays open, its leaf swung aside"""
    def seg(s0,s1):
        if s1-s0<.05: return
        n=max(1,int(round((s1-s0)/.13)))
        for i in range(n+1): p=P(ax,c,s0+(s1-s0)*i/n,0,0); rod('bars',p[0],p[2],0,top)
        for y in(.12,1.05,2.12): bx('bars',P(ax,c,s0,y,-.022),P(ax,c,s1,y+.05,.022),.004,.45)
        bx('bars',P(ax,c,s0,top-.05,-.03),P(ax,c,s1,top,.03),.004,.45)
        solid(P(ax,c,s0-.02,0,-.03),P(ax,c,s1+.02,top,.03),'glass')
    if gate:
        g0,g1=gate; seg(a,g0); seg(g1,b)
        for s in(g0,g1): bx('steelgreen',P(ax,c,s-.035,0,-.035),P(ax,c,s+.035,top,.035),.006,.45)
        w=g1-g0-.08; hinge=g0
        for i in range(int(w/.13)+1): p=P(ax,c,hinge,0,swing*(.07+i*.13)); rod('bars',p[0],p[2],.04,2.12)
        for y in(.1,1.02,2.1): bx('bars',P(ax,c,hinge-.02,y,swing*.04),P(ax,c,hinge+.02,y+.05,swing*(w+.05)),.004,.45)
        bx('black',P(ax,c,hinge-.04,.95,swing*(w-.1)),P(ax,c,hinge+.04,1.2,swing*(w+.04)),.006)
        solid(P(ax,c,hinge-.03,0,swing*.03),P(ax,c,hinge+.03,2.1,swing*w),'glass')
    else: seg(a,b)
    bx('bars',P(ax,c,a,top,-.03),P(ax,c,b,top+.04,.03),.004,.6)
grille('x',10.5,17.4,19.2,2.5,(17.8,18.95),1); grille('x',14.2,17.4,19.2,2.5,(17.65,18.8),-1)
grille('x',5.9,27.4,30.0,2.5,(28.6,29.7),-1); grille('x',5.9,30.8,33.4,2.5,(32.0,33.1),-1); grille('x',10.5,27.75,30.75,2.5,(28.0,29.1),1)
grille('z',20.9,5.98,10.42,H-.05,(7.5,8.9),1); grille('z',14.5,14.28,16.52,H-.05,(14.75,16.05),1)
for ax,c,s,w,y0,y1 in EXTW: # bars outside every window
    inward=.0; off=(-.11 if c==0 else .11)
    for k in np.arange(-w/2+.1,w/2,.16): p=P(ax,c,s+k,0,off); V.cyl('black',(p[0],(y0+y1)/2,p[2]),.014,y1-y0+.08,1,6)
    bx('black',P(ax,c,s-w/2,(y0+y1)/2,off-.012),P(ax,c,s+w/2,(y0+y1)/2+.03,off+.012),.002,1.0)
# ---------- furniture ----------
def stool():
    b=B(); b.lathe('wood',[(0,.44),(.17,.44),(.17,.48),(0,.48)],n=14); b.cyl('steel',(0,.22,0),.03,.44,1,8); b.lathe('steel',[(0,0),(.15,0),(.15,.02),(0,.03)],n=14); return b,[(-.17,0,-.17,.17,.48,.17)]
def toilet():
    b=B(); b.lathe('steel',[(0,0),(.12,0),(.1,.12),(.14,.3),(.19,.4),(.2,.43),(.15,.43),(.12,.34),(0,.3)],(0,0,.04),1,16); Q(b,'steel',(-.16,0,-.28),(.16,.55,-.14),.02,2); b.cyl('metal',(0,.58,-.21),.025,.05,1,8); return b,[(-.2,0,-.28,.2,.56,.24)]
def sink():
    b=B(); Q(b,'steel',(-.24,.76,-.18),(.24,.88,.18),.04,2); Q(b,'black',(-.17,.875,-.1),(.17,.883,.12),.004); b.tube('metal',[(0,.88,-.14),(0,1.02,-.14),(0,1.04,-.04)],.012,6); b.cyl('metal',(0,.6,-.12),.025,.34,1,8); Q(b,'mirror',(-.2,1.25,-.18),(.2,1.75,-.17),.003); return b,[(-.24,0,-.18,.24,.9,.18)]
def books(x,y,z,n=5,seed=0,rot=0):
    b=B(); r=np.random.RandomState(seed); k=-n*.022
    for i in range(n): w=r.uniform(.03,.055); h=r.uniform(.17,.25); Q(b,['fabric_red','blanket','mat_green','box','black','linen'][r.randint(6)],(k,0,-.08),(k+w-.004,h,.08),.004,1,.6); k+=w
    V.merge(b,T((x,y,z),(0,rot,0)))
def cell(x0,zf,d,seed):
    """single cell: x0 = west wall line, zf = face of the far wall, d = +1 if the cell lies south of it"""
    r=np.random.RandomState(seed); Z=lambda o: zf+d*o; face=0 if d>0 else 180
    Bx=lambda m,a,c,bev=.006,seg=1,div=.35: bx(m,(x0+a[0],a[1],Z(a[2])),(x0+c[0],c[1],Z(c[2])),bev,div,seg)
    # bed along the west wall
    for o in(.1,1.98): Bx('steelgreen',(.1,0,o-.02),(.95,.72 if o<1 else .55,o+.02),.008)
    Bx('steelgreen',(.1,.28,.1),(.95,.36,1.98)); Bx('linen',(.13,.36,.13),(.92,.5,1.95),.05,3); Bx('linen',(.2,.5,.18),(.85,.6,.52),.05,3,.2)
    Bx('blanket',(.11,.42,.75+.3*r.rand()),(.94,.535,1.96),.04,2,.25)
    solid((x0+.08,0,Z(.06)),(x0+.97,.62,Z(2.02)),'soft')
    b,s=toilet(); place(b,x0+2.2,Z(.3),face,sol=s); b,s=sink(); place(b,x0+1.45,Z(.2),face,sol=s)
    # table on the east wall, stool, shelf above
    Bx('wood_light',(2.02,.72,1.25),(2.52,.76,2.05),.006); Bx('steelgreen',(2.46,.3,1.3),(2.52,.72,1.34)); Bx('steelgreen',(2.46,.3,1.96),(2.52,.72,2.0)); solid((x0+2.02,0,Z(1.25)),(x0+2.52,.76,Z(2.05)),'soft')
    b,s=stool(); place(b,x0+1.82,Z(1.6+.25*r.uniform(-1,1)),0,sol=s)
    V.lathe('porcelain',[(0,0),(.035,0),(.04,.09),(.033,.09),(0,.01)],(x0+2.2+.1*r.rand(),.76,Z(1.45)),1,10)
    if seed%2: V.box('linen',(x0+2.3,.766,Z(1.82)),(.21,.008,.3),.002)
    Bx('wood_light',(2.3,1.5,1.15),(2.52,1.53,2.15)); books(x0+2.42,1.53,Z(1.4+.4*r.rand()),3+r.randint(4),seed,90)
    V.lathe('pot',[(0,0),(.04,0),(.045,.11),(0,.11)],(x0+2.4,1.53,Z(2.0)),1,10)
    # towel rail, picture, slippers, radiator
    V.tube('metal',[(x0+1.02,1.2,Z(.03)),(x0+1.02,1.2,Z(.08)),(x0+1.22,1.2,Z(.08)),(x0+1.22,1.2,Z(.03))],.008,5); Bx('mat_green' if seed%3 else 'linen',(1.04,.75,.06),(1.2,1.2,.085),.004)
    if seed%3!=2: V.merge(painting(.45,.34,seed%4),T((x0+.095,1.45,Z(1.0+.5*r.rand())),(0,90,0)))
    for k in(0,1): V.box('black',(x0+1.12+.13*k,.02,Z(.9+.05*k)),(.1,.04,.26),.02,2)
    Bx('linen' if seed%4==1 else 'blanket',(.12,0,2.06),(.5,.02,2.4),.004)
def mess(x0,zf,d,seed):
    r=np.random.RandomState(seed); Z=lambda o: zf+d*o
    for k in range(5): b=B(); Q(b,['linen','white','box','linen'][r.randint(4)],(-.1,0,-.14),(.1,.004+.001*k,.14),.001); V.merge(b,T((x0+r.uniform(1.1,1.9),.002,Z(r.uniform(.8,2.9))),(0,r.uniform(0,360),0)))
def pinup(x,y,z,face,seed):
    r=np.random.RandomState(seed); b=B(); [Q(b,['linen','blanket','white','yellow','mat_green'][r.randint(5)],(a,c,0),(a+.13,c+.17,.003+.0004*k),.0005) for k,(a,c) in enumerate(((-.3,0),(-.13,.05),(.05,-.04),(.2,.02)))]; V.merge(b,T((x,y,z),(0,face,0)))
for x,z,f_,sd in((9.12,3.6,-90,1),(14.32,3.2,-90,2),(11.88,12.6,90,3),(16.92,13.0,-90,4),(19.52,3.3,-90,5)): pinup(x,1.55,z,f_,sd)
mess(9.2,2.28,1,8); mess(14.4,2.28,1,9); mess(9.2,14.12,-1,10)
b,s=stool(); V.merge(b,T((15.9,.17,4.4),(0,30,90))); V.box('blanket',(8.0,.05,3.9),(.55,.09,.8),.04,2)
for i in range(5): x=6.6+2.6*i; cell(x,2.28,1,i+1); night(x+1.75,2.65,5.805,180,.32,TUNG)
for i in range(4): x=6.6+2.6*i; cell(x,14.12,-1,i+6); night(x+1.75,2.65,10.595,0,.32,TUNG)
place(lamp_table('steel'),9.2+2.3,2.28+1.95,0,.76); lamp(11.5,1.09,4.23,WARM,.8,.07); place(lamp_table('steel'),11.8+2.3,14.12-1.95,0,.76); lamp(14.1,1.09,12.17,WARM,.8,.07)
# high security: a plinth bed, steel fittings
def hcell(x0,x1,zf,d):
    Z=lambda o: zf+d*o
    bx('concrete',(x0+.12,0,Z(.06)),(x0+1.02,.34,Z(2.1)),.02,.4); bx('mat_green',(x0+.15,.34,Z(.1)),(x0+.99,.46,Z(2.05)),.04,.3,2); bx('blanket',(x0+.2,.46,Z(1.1)),(x0+.95,.52,Z(1.9)),.03,.25,2); solid((x0+.08,0,Z(.06)),(x0+1.04,.52,Z(2.12)),'soft')
    b,s=toilet(); place(b,x1-.5,Z(.3),0 if d>0 else 180,sol=s)
    bx('steel',(x1-.6,.66,Z(1.4)),(x1-.08,.72,Z(2.1)),.02,.4); V.cyl('steel',(x1-.3,.33,Z(1.75)),.06,.66,1,10); solid((x1-.6,0,Z(1.4)),(x1-.08,.72,Z(2.1)),'soft')
    b,s=stool(); place(b,x1-.95,Z(1.75),0,sol=s)
    V.box('black',((x0+x1)/2,2.85,Z(.06)),(.18,.14,.1),.04,2)
hcell(27,30.4,2.28,1); hcell(30.4,33.8,2.28,1); hcell(27,31.5,14.12,-1)
night(28.7,2.75,2.285,0,.35,COOL); night(32.1,2.75,2.285,0,.15,COOL); night(29.25,2.75,14.115,180,.3,COOL)
# cell hall: fixed tables, table tennis, carts, pipes, ceiling ribs
def bench(L,m='wood_light'):
    b=B(); Q(b,m,(-L/2,.43,-.16),(L/2,.47,.16),.008,2); [Q(b,'steelgreen',(x-.03,0,-.12),(x+.03,.43,.12),.006) for x in(-L/2+.15,L/2-.15)]; return b,[(-L/2,0,-.16,L/2,.47,.16)]
def longtable(L,w=.8,m='wood_light'):
    b=B(); Q(b,m,(-L/2,.72,-w/2),(L/2,.76,w/2),.008,2); [Q(b,'steelgreen',(x-.035,0,-.04),(x+.035,.72,.04),.008) for x in(-L/2+.2,L/2-.2)]; [Q(b,'steelgreen',(x-.04,0,-w/2+.1),(x+.04,.04,w/2-.1),.006) for x in(-L/2+.2,L/2-.2)]; return b,[(-L/2,0,-w/2,L/2,.76,w/2)]
def tableset(x,z,L=1.6,rot=0):
    b,s=longtable(L); place(b,x,z,rot,sol=s); c,n=np.cos(np.radians(rot)),np.sin(np.radians(rot))
    for k in(-.6,.6): b,s=bench(L-.2); place(b,x+n*k,z+c*k,rot,sol=s)
def mug(x,y,z): V.lathe('porcelain',[(0,0),(.035,0),(.04,.095),(.033,.095),(0,.01)],(x,y,z),1,10)
def tray(x,y,z,r=0): b=B(); Q(b,'seat',(-.2,0,-.15),(.2,.02,.15),.006); Q(b,'porcelain',(-.12,.02,-.08),(.04,.035,.08),.01); Q(b,'porcelain',(.08,.02,-.05),(.16,.09,.03),.02); V.merge(b,T((x,y,z),(0,r,0)))
def cart(x,z,rot,fill='linen'):
    b=B(); Q(b,'steel',(-.5,.2,-.32),(.5,.26,.32),.008); [b.cyl('black',(sx*.4,.09,sz*.25),.08,.06,0,12) for sx in(-1,1) for sz in(-1,1)]; [b.cyl('steel',(sx*.48,.56,sz*.3),.015,.68,1,6) for sx in(-1,1) for sz in(-1,1)]
    for y in(.55,.9): [Q(b,'steel',(-.5,y-.015,sz*.3-.012),(.5,y+.015,sz*.3+.012),.003) for sz in(-1,1)]; [Q(b,'steel',(sx*.48-.012,y-.015,-.3),(sx*.48+.012,y+.015,.3),.003) for sx in(-1,1)]
    Q(b,fill,(-.45,.26,-.28),(.45,.82,.28),.12,3,.25); Q(b,fill,(-.3,.8,-.2),(.25,.98,.15),.08,3,.25); place(b,x,z,rot,sol=[(-.52,0,-.34,.52,.98,.34)])
tableset(10.6,8.2); tableset(15.6,8.2)
tray(10.2,.76,8.15,10); mug(11.0,.76,8.35); mug(15.2,.76,8.0); V.box('linen',(16.0,.765,8.3),(.3,.008,.2),.002); books(15.7,.76,8.05,3,44,20)
b=B(); Q(b,'mat_green',(-1.35,.72,-.75),(1.35,.76,.75),.006,1,.3); Q(b,'white',(-1.35,.761,-.012),(1.35,.763,.012),.0005); Q(b,'black',(-.01,.76,-.8),(.01,.91,.8),.002); [Q(b,'steelgreen',(x-.03,0,z-.03),(x+.03,.72,z+.03),.005) for x in(-1.1,1.1) for z in(-.6,.6)]; place(b,24.3,8.25,0,sol=[(-1.35,0,-.75,1.35,.76,.75)])
cart(12.2,9.95,0); cart(20.2,6.4,0,'blanket'); cart(22.3,9.9,90)
for x in(7.2,12.25,14.85,25.4):
    z=6.18 if x!=14.85 else 10.22
    b=B(); [Q(b,'steelgreen',(-.5+.085*k,.14,-.05),(-.44+.085*k,.66,.05),.015,2,.6) for k in range(12)]; Q(b,'steelgreen',(-.52,.18,-.015),(.52,.22,.015),.004); place(b,x,z,0,sol=[(-.52,0,-.08,.52,.66,.08)])
b,s=cabinet(.9,1.9,.4,'steelgreen',2,1,.06,'steel'); place(b,26.7,6.7,-90,sol=s)
b,s=table(.7,.6,.76,'wood'); place(b,7.15,10.05,0,sol=s); mug(7.0,.76,10.0); b,s=chair('steel','seat'); place(b,7.15,9.45,0,sol=s); V.box('black',(7.3,.82,10.1),(.3,.12,.22),.02,2)
for x in(8.4,12.3,16.2,19.9,23.6): bx('steelgreen',(x-.08,H-.24,5.98),(x+.08,H,10.42),.012,.7)
for z,r in((6.12,.05),(6.28,.035)): V.tube('rust' if r<.04 else 'tank',[(6.7,2.92,z),(26.9,2.92,z)],r,8)
for x,z in((6.75,6.3),(26.8,10.2),(17.3,6.2)): V.cyl('dado_red',(x,.42,z),.08,.55,1,12); V.cyl('black',(x,.74,z),.025,.1,1,8)
for x,on in((8.6,1),(12.4,0),(16.2,1),(19.2,0),(23.0,0),(25.6,1)): panel(x,8.2,1.45,bool(on),1)
# middle corridor
for x in(1.8,12.6,30.0): b,s=bench(1.6); place(b,x,14.46,0,sol=s)
b,s=cabinet(1.0,1.9,.4,'steelgreen',2,1,.06,'steel'); place(b,15.6,14.5,0,sol=s); b,s=cabinet(1.2,1.1,.45,'steelgreen',2,2,.06,'steel'); place(b,8.0,16.28,180,sol=s); V.box('box',(7.8,1.24,16.3),(.4,.26,.3),.01)
cart(24.0,16.18,0,'mat_green') if False else cart(29.9,16.15,0,'mat_green'); cart(13.0,16.15,0)
b,s=crates(1.2,31); place(b,35.55,15.0,-90,sol=s) if False else 0
for x in(2.6,19.6,34.6): V.cyl('dado_red',(x,.62,16.42),.08,.55,1,12); V.cyl('black',(x,.95,16.42),.025,.1,1,8)
for z,r,m in((14.4,.06,'tank'),(14.58,.04,'rust')): V.tube(m,[(.1,2.9,z),(35.9,2.9,z)],r,8)
for x in(3,9,15,21,27,33): bx('metal',(x-.03,2.82,14.28),(x+.03,2.86,14.7),.004,.6)
for x,on in((2.8,0),(8.4,1),(13.2,0),(18.6,1),(24.6,0),(30.4,1),(34.8,0)): panel(x,15.4,1.0,bool(on))
text('C',.14,1.9,15.4,90,.5,'dado','white')
night(.135,2.35,14.75,90,.5,COOL); night(35.865,2.35,16.0,-90,.45,COOL); night(11.6,2.35,14.285,0,.35,WARM); night(22.9,2.35,16.515,180,.35,WARM)
def board(x,y,z,face,seed,w=1.1,h=.7):
    r=np.random.RandomState(seed); b=B(); Q(b,'black',(-w/2-.025,-h/2-.025,0),(w/2+.025,h/2+.025,.02),.003); Q(b,'box',(-w/2,-h/2,.02),(w/2,h/2,.024),.001)
    for k in range(7): x0=-w/2+.05+(k%4)*(w-.1)/4+r.uniform(0,.03); y0=(-h/2+.06 if k>3 else .04)+r.uniform(-.02,.03); ww,hh=r.uniform(.14,.2),r.uniform(.18,.27); Q(b,['linen','white','linen','linen'][r.randint(4)],(x0,y0,.024),(x0+ww,y0+hh,.027+.0003*k),.0005); [Q(b,'black',(x0+.02,y0+hh-.045-.028*j,.029+.0003*k),(x0+.02+(ww-.04)*r.uniform(.5,1),y0+hh-.037-.028*j,.0295+.0003*k),.0001) for j in range(5)]
    V.merge(b,T((x,y,z),(0,face,0)))
board(13.9,1.5,14.285,0,5); board(30.6,1.5,16.515,180,6); board(2.0,1.55,16.515,180,7,.9,.6)
def fusebox(x,y,z,face,w=.5,h=.7,m='steelgreen'):
    b=B(); Q(b,m,(-w/2,-h/2,0),(w/2,h/2,.14),.008); Q(b,m,(-w/2+.03,-h/2+.03,.14),(w/2-.03,h/2-.03,.15),.004); Q(b,'yellow',(-.07,.08,.15),(.07,.2,.153),.001); Q(b,'black',(w/2-.1,-.06,.15),(w/2-.07,.06,.17),.004); b.cyl('black',(-.1,h/2+.2,.05),.018,.4,1,8); b.cyl('black',(.08,h/2+.2,.05),.014,.4,1,8); V.merge(b,T((x,y,z),(0,face,0)))
fusebox(5.3,1.5,.135,0); fusebox(10.6,1.45,.135,0,.8,.9); fusebox(19.2,1.5,2.115,180); fusebox(29.8,1.5,.135,0,.4,.5,'white'); fusebox(14.2,1.55,2.115,180,.6,.6)
def valve(x,y,z):
    V.cyl('rust',(x,(y+2.65)/2,z),.04,2.65-y,1,8); V.lathe('dado_red',[(.11,-.012),(.13,0),(.11,.012),(.11,-.012)],(x,y+.25,z+.07),2,16); V.cyl('metal',(x,y+.25,z+.035),.012,.07,2,6); [bx('dado_red',(x-.115,y+.243,z+.064),(x+.115,y+.257,z+.076),.001),bx('dado_red',(x-.007,y+.135,z+.064),(x+.007,y+.365,z+.076),.001)]
for x in(9.3,23.0,33.0): valve(x,.7,.22)
def hose(x,y,z,face):
    b=B(); Q(b,'dado_red',(-.33,-.4,0),(.33,.4,.13),.008); Q(b,'white',(-.29,-.36,.13),(.29,.36,.14),.004); b.lathe('dado_red',[(.08,0),(.2,.0),(.2,.012),(.08,.012),(.08,0)],(0,-.04,.14),2,18); V.merge(b,T((x,y,z),(0,face,0)))
hose(15.0,1.35,.135,0); hose(32.8,1.35,2.115,180)
text('NOTRUF',24.6,1.7,2.115,180,.09,'dado_red','white'); text('HAUS C  VERSORGUNG',5.2,2.1,2.115,180,.1); text('ZUGANG ZELLENTRAKT',23.0,2.3,2.115,180,.09) if False else 0
# the riot: a barricade in the hall, things knocked over
def upturned(x,z,rot,L=1.5):
    b=B(); Q(b,'wood_light',(-L/2,0,-.05),(L/2,.8,0),.008); [Q(b,'steelgreen',(xx-.035,.36,0),(xx+.035,.44,.72),.008) for xx in(-L/2+.2,L/2-.2)]; [Q(b,'steelgreen',(xx-.04,.12,.7),(xx+.04,.7,.75),.006) for xx in(-L/2+.2,L/2-.2)]; place(b,x,z,rot,sol=[(-L/2,0,-.06,L/2,.8,.72)])
upturned(18.3,8.55,-90)
b=B(); Q(b,'mat_green',(-.45,0,-.06),(.45,1.0,.06),.04,2,.3); V.merge(b,T((17.85,.0,8.1),(0,-90,-14))); b=B(); Q(b,'linen',(-.4,0,-.05),(.4,.9,.05),.035,2,.3); V.merge(b,T((17.75,0,8.9),(0,-86,-22)))
for k,(x,z) in enumerate(((17.3,8.0),(16.9,9.2),(19.4,8.3),(9.0,8.9),(22.0,7.7),(17.2,19.9),(16.4,23.4))): b=B(); Q(b,['linen','white','linen','box'][k%4],(-.1,0,-.14),(.1,.004,.14),.001); V.merge(b,T((x,.003,z),(0,k*67,0)))
b,s=stool(); V.merge(b,T((19.6,.17,9.0),(0,70,90)))
upturned(17.9,24.4,160,1.4)
# service corridor: pipes, stores against the north wall
for y,z,r,m in((2.85,.3,.08,'tank'),(2.65,.24,.045,'rust'),(2.88,.55,.035,'steelgreen'),(2.45,.2,.02,'black')): V.tube(m,[(.15,y,z),(35.85,y,z)],r,8)
for x in np.arange(2,36,3.5): bx('metal',(x-.03,2.38,.13),(x+.03,2.98,.17),.004,.6)
b,s=crates(1.6,11); place(b,7.6,.38,0,sol=s); b,s=shelf(1.4,2.0,.4,3,'metal',False); place(b,17.2,.36,0,sol=s); b,s=crates(1.4,12); place(b,28.4,.38,0,sol=s)
def drum(x,z,m='barrel'): V.lathe(m,[(0,0),(.27,0),(.29,.02),(.29,.28),(.3,.3),(.29,.32),(.29,.6),(.3,.62),(.29,.64),(.29,.86),(.27,.88),(0,.87)],(x,0,z),1,18); solid((x-.29,0,z-.29),(x+.29,.88,z+.29),'soft')
def boxes(x,z,seed,n=3,w=.6):
    r=np.random.RandomState(seed); y=0
    for i in range(n): h=r.uniform(.3,.45); ww=w-.07*i; b=B(); Q(b,'box',(-ww/2,0,-ww/2),(ww/2,h,ww/2),.012,1,.25); Q(b,'black',(-.02,h,-ww/2),(.02,h+.002,ww/2),.0005); V.merge(b,T((x,y,z),(0,r.uniform(-14,14),0))); y+=h
    solid((x-w/2,0,z-w/2),(x+w/2,y,z+w/2),'soft')
drum(12.2,.55); drum(12.85,.5,'rust'); boxes(13.6,.5,5,3,.55); boxes(23.4,.48,6,2,.6); cart(31.8,.5,0,'blanket'); drum(.55,.5,'rust'); boxes(34.0,.48,7,3,.55)
for x,on in((3.5,1),(10.5,0),(17.0,1),(24.0,0),(30.5,1),(34.8,0)): cage(x,1.15,.75,bool(on))
# workshop
def workbench(x,z,rot,w=1.8):
    b=B(); Q(b,'wood',(-w/2,.84,-.35),(w/2,.9,.35),.008,2); [Q(b,'steelgreen',(xx-.03,0,zz-.03),(xx+.03,.84,zz+.03),.005) for xx in(-w/2+.06,w/2-.06) for zz in(-.28,.28)]; Q(b,'steelgreen',(-w/2+.06,.24,-.28),(w/2-.06,.28,.28),.005)
    Q(b,'steel',(w/2-.3,.9,.1),(w/2-.1,1.05,.3),.02,2); b.cyl('metal',(w/2-.2,1.0,.34),.012,.18,0,8); Q(b,'dado_red',(-w/2+.15,.9,-.2),(-w/2+.55,1.06,.05),.02,2); Q(b,'box',(-.2,.28,-.2),(.3,.5,.2),.01); [b.box('metal',(-.05+.09*k,.912,.05*(k%3)),(.03,.02,.24),.006) for k in range(4)]
    place(b,x,z,rot,sol=[(-w/2,0,-.35,w/2,.9,.35)])
def toolboard(x,y,z,rot,seed):
    b=B(); r=np.random.RandomState(seed); Q(b,'wood_light',(-.9,-.45,0),(.9,.45,.02),.003,1,.3)
    for k in range(11): xx=-.78+.155*k; L=r.uniform(.2,.5); Q(b,'metal',(xx-.012,.3-L,.02),(xx+.012,.3,.035),.004); Q(b,['black','dado_red','yellow'][r.randint(3)],(xx-.022,.3-L-.1,.02),(xx+.022,.3-L,.045),.008); Q(b,'metal',(xx-.035,.3,.02),(xx+.035,.34,.04),.004)
    V.merge(b,T((x,y,z),(0,rot,0)))
workbench(.46,3.9,90); workbench(.46,6.0,90); toolboard(.135,1.45,3.6,90,1) if False else toolboard(.135,1.35,5.5,90,1); workbench(3.0,5.6,0,2.2); b,s=stool(); place(b,2.4,6.35,0,sol=s); b,s=stool(); place(b,3.9,4.9,0,sol=s)
b,s=crates(1.6,13); place(b,5.3,2.52,0,sol=s); toolboard(1.4,1.55,2.29,0,2)
b=B(); Q(b,'steelgreen',(-.3,0,-.3),(.3,.12,.3),.02,2); b.cyl('steel',(0,.95,-.12),.05,1.7,1,12); Q(b,'metal',(-.25,.9,-.1),(.25,.95,.3),.01); Q(b,'steelgreen',(-.14,1.4,-.25),(.14,1.75,.3),.05,3); b.cyl('metal',(0,1.3,.18),.03,.2,1,8); place(b,5.9,4.4,-90,sol=[(-.3,0,-.3,.3,1.75,.32)])
b=B(); Q(b,'steelgreen',(-.7,0,-.3),(.7,.85,.3),.03,2); Q(b,'black',(-.5,.85,-.12),(.55,.92,.12),.01); b.cyl('metal',(-.45,1.02,0),.13,.2,0,16); b.cyl('metal',(.2,1.02,0),.07,.8,0,12); Q(b,'yellow',(.45,.55,.3),(.6,.7,.31),.004); place(b,5.7,6.1,-90,sol=[(-.7,0,-.3,.7,1.15,.3)])
boxes(5.9,8.9,8,3,.6); boxes(5.2,8.95,9,2,.55); drum(.45,8.7); b,s=shelf(1.2,2.0,.36,4,'metal',False); place(b,3.6,9.12,180,sol=s)
for k in range(5): Q(V,'ply' if False else 'wood',(.14+.03*k,0,7.3+.12*k),(.18+.03*k,2.2-.1*k,7.4+.12*k),.004)
cage(2.0,4.0,1.3); cage(4.6,7.6,.9,False); cage(4.9,3.6,.8,False); panel(3.0,5.6,1.0,True,0)
# laundry
def washer(x,z,rot,on=False):
    b=B(); Q(b,'white',(-.36,0,-.34),(.36,1.0,.34),.02,2); Q(b,'metal',(-.34,1.0,-.32),(.34,1.12,.0),.01); b.lathe('steel',[(.17,0),(.22,.01),(.22,.05),(.16,.05),(.16,.0)],(0,.52,.34),2,22); b.cyl('black',(0,.52,.352),.16,.012,2,22); Q(b,'glow_tv' if on else 'black',(-.28,1.03,.001),(-.14,1.08,.004),.001); [b.cyl('black',(.1+.09*k,1.06,.01),.02,.02,2,8) for k in range(3)]; place(b,x,z,rot,sol=[(-.36,0,-.34,.36,1.12,.36)])
for k,z in enumerate((10.05,10.85,11.65)): washer(6.14,z,-90,k==1)
washer(6.14,12.55,-90); b,s=longtable(2.0,.9,'white'); place(b,3.2,11.8,0,sol=s)
def pile(x,y,z,n,seed,w=.42,d=.32):
    r=np.random.RandomState(seed)
    for k in range(n):
        b=B(); Q(b,['linen','blanket','fabric_grey','mat_green','blanket'][r.randint(5)],(-w/2,0,-d/2),(w/2,.042,d/2),.02,2,.4); V.merge(b,T((x+r.uniform(-.015,.015),y+.048*k,z),(0,r.uniform(-7,7),0)))
pile(2.45,.76,11.65,5,1); pile(3.0,.76,11.95,3,2); pile(3.55,.76,11.6,7,3); pile(3.95,.76,12.0,2,4,.35,.3); Q(V,'linen',(2.3,.76,11.95),(2.85,.82,12.2),.03,2,.2)
b,s=crates(1.6,14); place(b,.4,11.0,90,sol=s); b,s=crates(1.2,15); place(b,1.4,13.82,180,sol=s); cart(5.6,13.6,0); cart(1.0,13.0,80,'blanket')
for x,rt in((4.4,0),(5.2,0)): b=B(); b.cyl('steel',(0,1.9,0),.012,1.1,0,8); [b.cyl('steel',(k*.55,.95,0),.012,1.9,1,6) for k in(-1,1)]; b.merge(curtain(.95,1.3,'linen',int(x*7)),T((0,.6,0))); place(b,x,9.85,rt,sol=[(-.55,0,-.08,.55,1.9,.08)]) if x<5 else 0
panel(3.2,11.8,1.0); cage(5.2,10.4,.6,False)
# boiler room
for x in(24.6,26.1):
    V.lathe('tank',[(0,.15),(.55,.2),(.62,.35),(.62,2.0),(.55,2.2),(.2,2.35),(0,2.38)],(x,0,3.0),1,26); [V.lathe('rust',[(.62,y),(.64,y+.02),(.62,y+.05)],(x,0,3.0),1,26) for y in(.6,1.7)]; [V.cyl('black',(x+dx,.1,3.0+dz),.05,.2,1,8) for dx in(-.35,.35) for dz in(-.35,.35)]; solid((x-.62,0,2.38),(x+.62,2.38,3.62),'soft')
    V.tube('tank',[(x,2.36,3.0),(x,2.75,3.0),(x,2.75,2.45),(19.9,2.75,2.45)] if x<25 else [(x,2.36,3.0),(x,2.95,3.0),(x,2.95,5.6),(19.9,2.95,5.6)],.07,10)
    V.cyl('white',(x,1.5,3.63),.09,.03,2,18); V.cyl('black',(x,1.5,3.648),.012,.01,2,8)
b=B(); Q(b,'steelgreen',(-.7,.1,-.4),(.7,1.25,.4),.06,3); Q(b,'black',(-.5,.4,.4),(.0,.9,.43),.01); Q(b,'fire',(-.34,.55,.431),(-.16,.62,.434),.001); b.cyl('tank',(.4,1.6,0),.16,.8,1,16); Q(b,'black',(-.7,0,-.4),(.7,.1,.4),.005); place(b,26.45,4.9,-90,sol=[(-.7,0,-.4,.7,1.3,.43)]); lamp(25.9,.6,4.9,(1,.35,.08),.5,.05)
for x in(24.6,26.1):
    for y in(.95,1.3): V.lathe('black',[(.622,y),(.628,y+.015),(.622,y+.03)],(x,0,3.0),1,26)
    V.box('yellow',(x,1.15,3.635),(.22,.12,.008),.001)
def switchbox(x,z,rot,w=1.2):
    b=B(); Q(b,'white',(-w/2,.1,-.22),(w/2,1.95,.18),.012,2); Q(b,'black',(-w/2,0,-.2),(w/2,.1,.15),.004); [Q(b,'white',(-w/2+.02+k*w/2,.14,.18),(-.02+k*w/2,1.9,.195),.004) for k in(0,1)]; [b.cyl(['glow_warm','metal','metal'][k%3],(-w/2+.18+.13*k,1.65,.205),.018,.02,2,8) for k in range(int(w/.16))]; Q(b,'black',(-.08,1.0,.195),(-.04,1.2,.22),.004); Q(b,'yellow',(.1,1.2,.195),(.3,1.4,.2),.002); place(b,x,z,rot,sol=[(-w/2,0,-.22,w/2,1.95,.2)])
switchbox(19.95,4.7,90,1.3); drum(20.2,2.65,'rust'); boxes(22.6,2.65,21,2,.6); b,s=shelf(1.0,1.8,.36,5,'metal',False); place(b,25.6,5.62,180,sol=s); workbench(20.6,5.45,180,1.3)
V.tube('rust',[(22.2,0,5.7),(22.2,2.4,5.7),(22.2,2.6,5.4),(22.2,2.6,2.45)],.05,10); V.tube('black',[(21.9,3.08,2.4),(21.9,3.0,3.8),(20.0,2.4,4.0)],.02,6)
cage(22.0,4.0,1.0); cage(25.4,4.9,.6,False)
# sick bay
def hbed(n=0):
    b=B(); Q(b,'steel',(-.44,.36,-1.0),(.44,.44,1.0),.01); Q(b,'white',(-.47,.3,-1.06),(.47,1.05,-1.0),.02,2); Q(b,'white',(-.47,.3,1.0),(.47,.85,1.06),.02,2); Q(b,'linen',(-.42,.44,-.98),(.42,.62,.98),.05,3); b.box('linen',(0,.68,-.72),(.62,.13,.38),.06,3,div=.2); Q(b,'mat_green' if n else 'blanket',(-.45,.5,-.3),(.45,.66,1.0),.06,3,.2)
    for x in(-.4,.4):
        for z in(-.85,.85): b.cyl('black',(x,.07,z),.07,.04,0,12); b.cyl('steel',(x,.24,z),.018,.26,1,8)
    return b,[(-.47,0,-1.06,.47,.75,1.06)]
for x,n in((22.3,0),(25.9,1)):
    b,s=hbed(n); place(b,x,11.7,0,sol=s); b,s=cabinet(.45,.8,.45,'white',1,3,.08,'steel'); place(b,x+.8,10.85,0,sol=s); mug(x+.8,.8,10.85)
    V.cyl('steel',(x-.72,.95,10.9),.012,1.8,1,8); V.box('linen',(x-.6,1.66,10.9),(.1,.2,.03),.012,2); V.tube('steel',[(x-.72,1.82,10.9),(x-.6,1.86,10.9)],.006,5); [V.tube('black',[(x-.72,.05,10.9),(x-.72+np.cos(a)*.22,.03,10.9+np.sin(a)*.22)],.01,5) for a in np.arange(5)*1.2566]
V.tube('steel',[(23.95,2.25,10.6),(23.95,2.25,12.9)],.012,8); V.merge(curtain(1.9,1.85,'mat_green',7),T((23.9,.4,11.6),(0,90,0))); solid((23.9,.4,10.65),(24.0,2.25,12.55),'soft')
b,s=table(1.4,.7,.76,'white'); place(b,20.8,10.95,0,sol=s); pc(V,0,0,0,False) if False else 0; b=B(); pc(b,0,0,0,True,.76); V.merge(b,T((20.5,0,10.95))); c,s=swivel('black'); place(c,20.75,11.75,180,sol=s)
b,s=cabinet(1.6,1.9,.4,'white',3,1,.08,'steel'); place(b,21.0,13.92,180,sol=s); b,s=cabinet(1.3,.9,.5,'white',2,1,.08,'steel'); place(b,26.55,13.35,-90,sol=s); [V.lathe('porcelain',[(0,0),(.04,0),(.04,.13),(.015,.17),(0,.17)],(26.5,.9,13.0+.15*k),1,10) for k in range(4)]
place(lamp_table('steel'),21.3,10.85,0,.76); lamp(21.3,1.1,10.85,WARM,.7,.07); panel(23.2,12.6,1.0); panel(25.9,11.4,.7,False)
# passage between the hall and the corridor
b,s=bench(1.4); place(b,17.28,12.3,90,sol=s); b=B(); Q(b,'wood_light',(-.7,-.4,0),(.7,.4,.025),.004); [Q(b,['linen','white','yellow'][k%3],(-.62+.22*k,-.28+.1*(k%2),.025),(-.45+.22*k,.02+.1*(k%2),.028),.001) for k in range(6)]; V.merge(b,T((19.51,1.55,11.3),(0,-90,0)))
cage(18.3,12.3,.6)
# high security wing
b,s=table(1.4,.75,.76,'steelgreen'); place(b,31.0,8.6,0,sol=s); mug(30.6,.76,8.5); V.box('black',(31.35,.82,8.65),(.24,.12,.18),.02,2); c,s=chair('steel','black'); place(c,31.0,9.4,180,sol=s)
b,s=cabinet(.9,1.9,.45,'steelgreen',2,1,.06,'steel'); place(b,35.6,7.2,-90,sol=s); b,s=cabinet(1.3,1.1,.5,'steelgreen',2,2,.06,'steel'); place(b,35.55,9.4,-90,sol=s)
b=B(); Q(b,'black',(-.3,.38,-.3),(.3,.5,.3),.03,2); Q(b,'black',(-.3,.5,-.36),(.3,1.2,-.26),.04,2); [b.cyl('steel',(x,.19,z),.025,.38,1,8) for x in(-.25,.25) for z in(-.25,.25)]; [Q(b,'leather',(-.31,y,-.25),(.31,y+.05,.31),.01) for y in(.5,)]; [Q(b,'metal',(x-.04,.66,-.25),(x+.04,.7,.25),.01) for x in(-.33,.33)]; place(b,34.3,6.6,-25,sol=[(-.36,0,-.36,.36,1.2,.32)])
bx('steelgreen',(29.55,0,7.95),(29.75,1.15,8.85),.02,.4); solid((29.55,0,7.95),(29.75,1.15,8.85),'soft')
for x,on in((29.0,1),(32.6,0),(35.0,0)): cage(x,8.2,1.2,bool(on),COOL)
b,s=cabinet(.45,1.9,1.0,'steelgreen',1,1,.06,'steel'); place(b,35.65,3.8,-90,sol=[]); solid((35.42,0,3.3),(35.9,1.9,4.3),'soft') if False else 0
boxes(35.55,2.7,23,2,.5); cage(34.9,4.0,.5)
# guard room
b,s=table(1.6,.75,.76,'wood'); place(b,35.5,12.3,-90,sol=s); b=B(); pc(b,-.35,0,0,True,.76); pc(b,.4,0,0,True,.76); V.merge(b,T((35.55,0,12.3),(0,-90,0))); c,s=swivel('leather_black'); place(c,34.65,12.2,100,sol=s)
b,s=cabinet(1.2,1.9,.45,'steelgreen',3,1,.06,'steel'); place(b,31.82,11.4,90,sol=s); b,s=table(.8,.8,.74,'wood_light'); place(b,32.3,13.5,0,sol=s); mug(32.15,.74,13.35); b,s=chair('wood','blanket'); place(b,32.3,12.75,0,sol=s); mug(35.35,.76,12.9)
place(lamp_table('steel'),35.6,11.7,0,.76); lamp(35.55,1.1,11.7,WARM,1.0,.07); panel(33.6,12.3,.6,False)
# delivery gate
def van(x,z,rot):
    b=B(); _round_box(b,'vanwhite',(0,1.4,-.6),(2.0,1.7,3.6),.12,1,None,.18); # finely cut: a lamp hangs close behind it
    Q(b,'vanwhite',(-.98,.55,1.2),(.98,1.45,2.35),.14,3,.4); Q(b,'vanwhite',(-.95,1.4,1.2),(.95,2.15,1.6),.18,3,.3); Q(b,'black',(-.85,1.45,1.58),(.85,2.0,1.64),.02)
    for s in(-1,1): Q(b,'vanblue',(s*1.0-.012,1.0,-2.3),(s*1.0+.012,1.3,1.1),.004,1,.4); Q(b,'black',(s*.99-.015,1.7,-1.0),(s*.99+.015,2.0,-.4),.004); Q(b,'black',(s*.96-.012,1.45,1.22),(s*.96+.012,1.95,1.55),.004)
    for sx in(-1,1):
        for sz in(-1.6,1.55): b.cyl('black',(sx*.9,.36,sz),.36,.28,0,22); b.cyl('metal',(sx*1.045,.36,sz),.17,.02,0,16)
    Q(b,'black',(-1.0,.4,2.3),(1.0,.62,2.42),.03,2); Q(b,'black',(-1.0,.4,-2.48),(1.0,.62,-2.36),.03,2); [Q(b,'glow_warm' if False else 'porcelain',(s*.75-.12,.85,2.34),(s*.75+.12,1.02,2.37),.01) for s in(-1,1)]; [Q(b,'dado_red',(s*.85-.07,.8,-2.43),(s*.85+.07,1.15,-2.4),.01) for s in(-1,1)]; Q(b,'black',(-.55,2.26,.3),(.55,2.34,.7),.02); Q(b,'glow_tv',(-.45,2.34,.4),(.45,2.4,.6),.02)
    place(b,x,z,rot,sol=[(-1.05,0,-2.48,1.05,2.3,2.42)])
    V.merge(B())
van(3.4,21.7,180); text('JUSTIZ',4.415,1.55,21.9,90,.3,'vanwhite','vanblue'); text('JUSTIZ',2.385,1.55,21.9,-90,.3,'vanwhite','vanblue')
for x0 in(1.0,): # roller gate in the south wall
    for k in range(13): bx('metal',(1.2,.02+.2*k,25.83),(5.6,.2+.2*k,25.87),.012,.5)
    for x in(1.12,5.68): bx('yellow',(x-.07,0,25.78),(x+.07,2.75,25.87),.01,.5)
    bx('steelgreen',(1.0,2.65,25.7),(5.8,2.95,25.87),.02,.5)
def pallet(x,z,seed,n=2,rot=0):
    r=np.random.RandomState(seed); b=B(); [Q(b,'wood',(-.6,.1,-.4+.19*k),(.6,.13,-.4+.19*k+.14),.004,1,.4) for k in range(5)]; [Q(b,'wood',(xx-.05,0,-.4),(xx+.05,.1,.4),.004) for xx in(-.55,0,.55)]
    for j in range(n):
        for i in range(3):
            if j==n-1 and r.rand()<.35: continue
            Q(b,'box' if r.rand()<.8 else 'blanket',(-.58+.39*i,.13+.4*j,-.36),(-.22+.39*i,.52+.4*j,.3+.06*r.rand()),.012,1,.25)
    place(b,x,z,rot,sol=[(-.6,0,-.42,.6,.13+.4*n,.42)])
pallet(.75,18.0,41,3,90); pallet(.75,19.6,42,2,90); pallet(6.2,20.0,43,3,90); pallet(6.2,25.1,44,2,90); pallet(1.9,17.35,45,2); boxes(6.45,17.2,46,3,.6)
drum(.5,25.3); drum(.5,24.6,'rust'); drum(1.15,25.4)
cage(2.0,18.6,1.2); cage(5.4,23.0,1.0); cage(1.4,23.6,.7,False); cage(3.6,24.8,.5,True,COOL)
# kitchen
def counter(x,z,rot,w,kind=0):
    b=B(); Q(b,'steel',(-w/2,.86,-.33),(w/2,.9,.33),.008,2); Q(b,'steel',(-w/2+.02,.1,-.3),(w/2-.02,.86,.28),.006,1,.35)
    for k in range(max(1,int(w/.6))): xx=-w/2+.3+.6*k; Q(b,'metal',(xx-.27,.16,.28),(xx+.27,.82,.292),.004); Q(b,'black',(xx-.15,.72,.292),(xx+.15,.74,.305),.003)
    for xx in(-w/2+.06,w/2-.06): b.cyl('black',(xx,.05,.2),.025,.1,1,8); b.cyl('black',(xx,.05,-.2),.025,.1,1,8)
    if kind==1: [b.lathe('black',[(.1,0),(.11,.006),(0,.008)],(-.3+.6*(k%2),.9,-.14+.28*(k//2)),1,14) for k in range(4)]; b.lathe('steel',[(0,0),(.15,0),(.16,.22),(.145,.22),(.14,.02),(0,.02)],(-.3,.908,-.14),1,18)
    if kind==2: Q(b,'black',(-.3,.895,-.2),(.3,.903,.2),.004); b.tube('metal',[(0,.9,-.28),(0,1.18,-.28),(0,1.2,-.1)],.015,8)
    place(b,x,z,rot,sol=[(-w/2,0,-.33,w/2,.9,.33)])
counter(7.43,17.6,90,1.8,2); counter(7.43,19.5,90,1.8,1); counter(7.43,21.4,90,1.8); counter(7.43,24.85,90,1.8,2)
counter(9.8,19.7,90,2.2); counter(9.8,22.0,90,1.2,2); counter(12.2,19.6,-90,2.2)
bx('steel',(7.1,2.0,18.6),(8.0,2.3,20.4),.04,.5); bx('steel',(7.1,2.3,19.2),(7.6,H,19.8),.01,.5)
for x in(8.2,9.1,10.0): b,s=cabinet(.85,1.95,.65,'steel',1,2,.08,'black'); place(b,x,25.5,180,sol=s)
b,s=crates(1.4,47); place(b,11.6,17.0,0,sol=s) if False else place(b,12.28,17.6,-90,sol=s)
for k,z in enumerate((19.2,19.7,20.3)): V.lathe('steel',[(0,0),(.14,0),(.15,.2),(.135,.2),(.13,.02),(0,.02)],(9.8,.9,z),1,16) if k!=1 else 0
V.box('wood',(9.8,.915,21.9),(.3,.03,.4),.008); [mug(12.2,.9,18.8+.13*k) for k in range(5)]; tray(12.2,.9,19.9,90); tray(12.2,.92,19.9,95); [V.cyl('steel',(7.2,1.5,17.2+.16*k),.07,.02,0,12) for k in range(5)]
V.tube('metal',[(8.6,2.35,19.9),(11.0,2.35,19.9)],.012,6); [V.cyl('black',(8.7+.28*k,2.2,19.9),.008,.28,1,6) for k in range(9)]; [V.cyl('steel',(8.7+.28*k,2.03,19.9),.07,.05,2,12) for k in range(0,9,2)]
panel(8.8,20.4,1.1,True,1); panel(10.9,23.6,.8,False,1); cage(9.0,24.4,.5)
# dining room
for x,z in((14.9,19.1),(14.9,21.9),(18.2,22.3)): tableset(x,z,2.2)
tableset(17.6,19.0,1.6)
for x,z,r_ in((14.4,19.0,5),(15.6,19.15,-12),(18.6,22.3,8),(14.2,21.95,80)): tray(x,.76,z,r_)
mug(14.9,.76,22.0); mug(17.9,.76,19.1); mug(17.5,.76,22.4); V.box('linen',(15.6,.765,21.8),(.3,.008,.42),.002,M=None)
b=B(); [Q(b,'steel',(xx-.015,0,zz-.015),(xx+.015,1.5,zz+.015),.003) for xx in(-.3,.3) for zz in(-.25,.25)]
for y in(.3,.65,1.0,1.35): Q(b,'steel',(-.3,y,-.25),(.3,y+.02,.25),.003); Q(b,'seat',(-.22,y+.02,-.18),(.2,y+.05,.17),.006)
place(b,13.05,17.2,0,sol=[(-.32,0,-.27,.32,1.52,.27)])
b,s=cabinet(1.8,.9,.55,'steelgreen',3,1,.08,'steel'); place(b,15.6,17.0,0,sol=s); b=B(); b.lathe('steel',[(0,0),(.17,0),(.18,.36),(.1,.42),(0,.43)],n=18); V.merge(b,T((15.1,.9,17.0))); [mug(15.7+.11*k,.9,16.95) for k in range(6)]
b,s=plant(1.4,55); place(b,19.95,17.1,0,sol=s); b=B(); Q(b,'black',(-.45,0,-.35),(.45,1.85,.33),.02,2); Q(b,'glow_warm',(-.36,.75,.33),(.2,1.7,.335),.002); place(b,19.9,25.55,180,sol=[(-.45,0,-.35,.45,1.85,.35)]); lamp(19.9,1.25,24.95,WARM,.7,.15)
wallp(13.2,25.855,180,1.2,.8,1) if False else wallp(16.5,25.855,180,1.1,.75,2)
for x,z,on in((14.9,19.1,0),(14.9,23.2,1),(18.2,20.6,0),(18.2,24.6,0),(17.0,18.0,1)): panel(x,z,.95,bool(on))
# control room: desks behind the panes, a wall of screens
def console(x,z,rot):
    b=B(); Q(b,'steelgreen',(-.7,0,-.3),(.7,.7,-.05),.02,2); Q(b,'black',(-.7,.7,-.37),(.7,.76,.37),.012,2); [Q(b,'steelgreen',(s*.7-.03,0,-.35),(s*.7+.03,.7,.35),.008) for s in(-1,1)]; Q(b,'metal',(-.6,.76,-.05),(.6,.79,.3),.006)
    for k in range(18): b.cyl(['dado_red','yellow','metal','glow_warm','black','black'][k%6],(-.52+.06*k,.796,.06+.06*(k%2)),.014,.014,1,8)
    Q(b,'black',(-.2,.79,.17),(.2,.81,.27),.004)
    for s in(-1,1):
        o=B(); Q(o,'black',(-.28,.12,-.025),(.28,.46,.005),.008); Q(o,'glow_tv',(-.255,.14,.005),(.255,.44,.008),.0005); [Q(o,'black',(-.2,.17+.06*k,.009),(-.2+.08*((k*3+s)%5),.19+.06*k,.0095),.0002) for k in range(4)]; o.cyl('black',(0,.07,-.02),.02,.12,1,8); Q(o,'black',(-.1,0,-.08),(.1,.015,.05),.003); b.merge(o,T((s*.34,.76,-.2),(0,-s*12,0)))
    place(b,x,z,rot,sol=[(-.73,0,-.37,.73,1.22,.37)])
console(23.3,17.3,0); console(24.9,17.3,0); console(25.7,19.2,-90)
for x in(23.3,24.9): c,s=swivel('leather_black'); place(c,x,18.15,180,sol=s)
c,s=swivel('leather_black'); place(c,24.9,19.3,75,sol=s); lamp(24.1,1.35,17.75,TVC,.5,.3); lamp(25.25,1.35,19.2,TVC,.3,.3)
def screen(x,y,z,face,w=.7,h=.42,on=True):
    b=B(); Q(b,'black',(-w/2,-h/2,0),(w/2,h/2,.04),.006); Q(b,'glow_tv' if on else 'black',(-w/2+.025,-h/2+.025,.04),(w/2-.025,h/2-.025,.044),.001); [Q(b,'black',(-w/2+.03,-h/2+.03+.13*k,.045),(w/2-.03,-h/2+.035+.13*k,.046),.0002) for k in(1,2)]; Q(b,'black',(-.006,-h/2+.03,.045),(.006,h/2-.03,.046),.0002); V.merge(b,T((x,y,z),(0,face,0)))
for i in range(4):
    for j in range(2): screen(22.3+.76*i,1.55+.48*j,21.715,180,on=not(i==2 and j==1))
lamp(23.4,1.9,21.3,TVC,.5,.3)
# the free wall below the screens is the place of the console that unlocks the doors (maps.json racks)
b=B(); Q(b,'steel',(-.33,-.4,0),(.33,.4,.08),.008); [Q(b,['dado_red','yellow','vanblue','metal'][(i+j)%4],(-.27+.1*i,-.3+.14*j,.08),(-.24+.1*i,-.22+.14*j,.095),.003) for i in range(6) for j in range(5)]; V.merge(b,T((20.485,1.55,18.0+4.1-.7),(0,90,0))) if False else V.merge(b,T((20.485,1.6,21.34),(0,90,0)))
b,s=cabinet(.9,1.9,.45,'steelgreen',2,1,.06,'steel'); place(b,25.9,21.25,-90,sol=s); b,s=table(.9,.9,.76,'wood_light'); place(b,23.0,19.6,0,sol=s); mug(22.8,.76,19.45); V.box('linen',(23.15,.766,19.7),(.21,.008,.3),.002); V.box('black',(23.25,.8,19.4),(.07,.08,.16),.02,2)
place(lamp_table('steel'),22.75,19.8,0,.76); lamp(22.75,1.1,19.8,WARM,.8,.07); panel(22.4,18.8,.55); panel(24.4,20.3,.6,False)
# changing room
def lockers(x,z,rot,n):
    b,s=cabinet(.4*n,1.85,.5,'steelgreen',n,1,.08,'steel'); [Q(b,'black',(-.2*n+.1+.4*i,1.55,.251),(-.2*n+.3+.4*i,1.57,.258),.001) for i in range(n)]; place(b,x,z,rot,sol=s)
lockers(23.4,22.14,0,10); lockers(23.6,25.66,180,7); lockers(23.5,23.92,0,5) if False else 0
b,s=bench(2.0); place(b,22.6,23.1,0,sol=s); b,s=bench(2.0); place(b,23.8,24.7,0,sol=s); Q(V,'blanket',(22.0,.47,23.0),(22.45,.56,23.22),.03,2,.2); V.box('black',(23.1,.06,23.45),(.3,.12,.34),.04,2); V.box('yellow',(24.3,.53,24.7),(.35,.12,.24),.04,2)
panel(23.4,23.6,.9); 
# entrance lock and gatehouse
for xx in(27.25,28.35): bx('steelgreen',(xx-.06,0,19.15),(xx+.06,2.15,19.55),.015,.4); solid((xx-.06,0,19.15),(xx+.06,2.15,19.55))
bx('steelgreen',(27.19,2.15,19.15),(28.41,2.35,19.55),.02,.4); V.box('glow_warm',(27.8,2.25,19.14),(.1,.05,.01),.001)
b=B(); Q(b,'white',(-.34,0,-.9),(.34,.6,.9),.02,2); Q(b,'black',(-.3,.6,-.9),(.3,.63,.9),.006); Q(b,'white',(-.33,.63,-.4),(.33,.95,.4),.05,3); Q(b,'black',(-.28,.64,-.41),(.28,.85,.41),.004); [Q(b,'seat',(-.2,.63,z-.15),(.2,.69,z+.15),.01) for z in(-.66,.66)]; place(b,26.65,19.6,0,sol=[(-.34,0,-.9,.34,.95,.9)])
b,s=cabinet(1.6,1.6,.4,'steelgreen',4,4,.06,'steel'); place(b,29.1,20.2,-90,sol=s); b,s=table(.8,.6,.76,'white'); place(b,28.9,17.5,-90,sol=s); b=B(); pc(b,0,0,0,True,.76); V.merge(b,T((28.95,0,17.5),(0,-90,0)))
panel(27.8,18.2,1.0); panel(27.8,21.0,.6,False)
for x in(27.28,28.32): bx('steelgreen',(x-.5,0,25.8),(x+.5,2.4,25.87),.01,.4); bx('black',(x-.35,1.2,25.775),(x+.35,2.0,25.8),.004,.4); bx('metal',(x+(.36 if x<27.8 else -.44),1.0,25.74),(x+(.44 if x<27.8 else -.36),1.2,25.8),.008)
b,s=bench(1.6); place(b,26.5,22.85,90,sol=s); b,s=table(1.0,.55,.76,'wood'); place(b,28.75,25.3,180,sol=s); mug(29.0,.76,25.25); V.box('linen',(28.6,.766,25.3),(.3,.008,.21),.002); b,s=chair('steel','seat'); place(b,28.9,24.55,0,sol=s)
cage(27.8,23.4,1.1); cage(27.8,25.4,.4,True,COOL)
# visiting room
def visit(x,z,rot=0):
    b,s=table(.8,.8,.74,'wood_light'); place(b,x,z,rot,sol=s); bx('white',(x-.4,.74,z-.008),(x+.4,.86,z+.008),.004,.4)
    for d,f in((-.72,0),(.72,180)): c,s=chair('steel','seat'); place(c,x+.03*d,z+d,f,sol=s)
for x,z in((31.2,19.0),(34.0,19.0),(31.2,22.0),(34.0,22.0),(33.0,24.6)): visit(x,z)
mug(31.0,.74,18.8); mug(34.2,.74,22.2); V.box('linen',(34.0,.746,18.8),(.21,.008,.3),.002)
b=B(); Q(b,'vanblue',(-.45,0,-.35),(.45,1.85,.33),.02,2); Q(b,'glow_tv',(-.36,.75,.33),(.18,1.7,.335),.002); [Q(b,m,(-.3+.12*k,.9+.28*j,.336),(-.22+.12*k,1.05+.28*j,.337),.0005) for k,m in enumerate(('dado_red','yellow','mat_green','black')) for j in range(3)]; place(b,35.55,17.4,-90,sol=[(-.45,0,-.35,.45,1.85,.35)]); lamp(34.95,1.3,17.4,COOL,.7,.15)
b,s=plant(1.6,56); place(b,35.5,25.4,0,sol=s); b,s=plant(1.2,57); place(b,29.85,17.1,0,sol=s); b,s=table(1.2,.7,.76,'wood'); place(b,30.3,25.3,0,sol=s); c,s=chair('wood','black'); place(c,30.3,24.55,0,sol=s); place(lamp_table(),30.75,25.35,0,.76); lamp(30.75,1.1,25.3,WARM,1.0,.07)
b,s=bench(1.8); place(b,29.66,20.3,90,sol=s); wallp(29.49,19.0,90,.9,.65,3); b=B(); Q(b,'seat',(-.3,.02,-.3),(.3,.26,.3),.08,3); place(b,35.2,24.2,20,sol=[(-.3,0,-.3,.3,.26,.3)])
for x,z,on in((31.2,20.4,0),(34.0,20.4,1),(32.6,24.0,0)): panel(x,z,.95,bool(on))
# cameras and junction boxes high on walls
def cam(x,y,z,face):
    b=B(); Q(b,'white',(-.05,-.04,.06),(.05,.05,.24),.015,2); b.cyl('black',(0,0,.25),.025,.02,2,10); Q(b,'black',(-.015,-.02,0),(.015,0,.1),.003); V.merge(b,T((x,y,z),(0,face,0)))
cam(6.69,2.8,6.4,60); cam(26.9,2.8,9.9,-110); cam(.14,2.6,14.6,70); cam(35.86,2.6,16.2,-110); cam(20.49,2.75,16.9,40); cam(26.12,2.75,21.6,-140)
# outside: the yard, the outer wall with wire and floodlights
for c_,a,b_ in((( 18,-.25,39),(80,.1,26),0),((18,-.25,-13),(80,.1,26),0),((-13,-.25,13),(26,.1,26),0),((49,-.25,13),(26,.1,26),0)): V.box('ground',c_,a,.01,div=7)
for a,b_ in(((-9,0,-9.3),(45,4.5,-9)),((-9,0,35),(45,4.5,35.3)),((-9.3,0,-9),(-9,4.5,35)),((45,0,-9),(45.3,4.5,35))):
    bx('wallyard',a,b_,.02,3.0); V.tube('metal',[(a[0],4.7,a[2]),(b_[0] if b_[0]-a[0]>1 else a[0],4.7,b_[2] if b_[2]-a[2]>1 else a[2])],.04,6)
for x,z in((-6,32),(18,33),(42,32),(42,-6),(-6,-6),(42,13)): V.cyl('black',(x,3.0,z),.08,6,1,8); V.box('glow_cool',(x,6.0,z),(.5,.18,.3),.03)
