# PROTOTYPE - NOT FOR PRODUCTION
# Underground station "Nordring", closed for the night: two parked trains on either side of the platform, ticket hall, staff and plant rooms, service corridor and tunnel. One floor.
H=3.5; X1=36; Z1=26; YARD=False; TD=25; CEIL='decke'
BARE=('tunnel','pumpe','zug1','zug2','bahnsteig','ende1','zugang2','trafo','west','putz','halle','treppe','schalt','gang','kiosk')
XMATS={'decke':('concrete',.35,(.42,.42,.41),1,0),'utile':('walltile',.5,(.30,.50,.48),1,0),'ucream':('walltile',.5,(.82,.76,.60),1,0),'betonw':('concrete',.45,(.58,.57,.55),1,0),'tunnelw':('concrete',.3,(.30,.28,.26),1,0),'pave':('concrete',.5,(.34,.33,.31),1,0),
 'plat':('terrazzo',.4167,(.52,.52,.50),1,0),'hallfloor':('tile',.55,(.62,.62,.64),1,0),
 'zpaint':('paint',.8,(.92,.80,.34),.45,.1),'zstripe':('paint',.8,(.50,.07,.05),.45,0),'zdark':('metal',1,(.22,.22,.23),1,.5),'zinner':('paint',.8,(.66,.69,.68),.6,0),'zfloor':('lino',.5,(.20,.22,.30),.7,0),'zceil':('paint',.8,(.80,.82,.80),.7,0),'zseat':('fabric',2.2,(.12,.20,.46),1,0),'pole':('metal',1,(1.3,1.0,.25),.6,.6),
 'trim':('paint',.8,(.28,.29,.31),1,0),'machine':('paint',.8,(.62,.10,.07),.5,.1),'bluegrey':('paint',.8,(.20,.28,.36),.6,.2),'graypaint':('paint',.8,(.42,.45,.46),.6,.2),'greenpaint':('paint',.8,(.14,.30,.22),.55,.2),
 'rail':('rust',.6,(.75,.62,.52),.55,.7),'sleeper':('wood',.9,(.26,.19,.14),1,0),'wet':('polymer',1,(.04,.045,.05),.12,.3),'ubsign':('ubsign',1,(1,1,1),.8,0),'ubglow':('ubsign',1,(1,1,1),.6,0),'glow_red':('paint',1,(1,.10,.06),1,0),'glow_green':('paint',1,(.2,1,.45),1,0)}
LUM={'ubglow':.9,'glow_red':2.0,'glow_green':1.6}
ROOMS={'tunnel':(0,0,28,3.6,'tunnelw','pave','tile','Betriebstunnel'),'pumpe':(28,0,33.6,6.4,'betonw','pave','tile','Pumpenraum'),
 'trafo':(0,3.6,6,9.6,'betonw','floor_paint','tile','Trafostation'),'zug1':(6,3.6,23,6.4,'zinner','zfloor','carpet','Zug Gleis 1'),'ende1':(23,3.6,28,6.4,'tunnelw','pave','tile','Gleisende'),
 'bahnsteig':(6,6.4,28,14.2,'utile','plat','tile','Bahnsteig'),'stellwerk':(28,6.4,33.6,12.4,'plaster_grey','lino_grey','tile','Leitstelle'),'west':(0,9.6,6,17,'betonw','floor_paint','tile','Werkstatt'),
 'personal':(28,12.4,33.6,17,'plaster_cream','lino_grey','tile','Aufenthaltsraum'),'zugang2':(6,14.2,10,17,'ucream','plat','tile','Zugang Gleis 2'),'zug2':(10,14.2,28,17,'zinner','zfloor','carpet','Zug Gleis 2'),
 'putz':(0,17,6,21.5,'walltile','tile_floor','tile','Reinigungslager'),'halle':(6,17,20,26,'ucream','hallfloor','tile','Schalterhalle'),'treppe':(20,17,28,26,'utile','hallfloor','tile','Treppenaufgang'),'schalt':(28,17,33.6,21.5,'betonw','floor_paint','tile','Schaltanlage'),
 'kiosk':(0,21.5,6,26,'plaster_warm','lino_grey','tile','Kiosk'),'buero':(28,21.5,33.6,26,'plaster_green','lino_grey','tile','Aufsicht'),'gang':(33.6,0,36,26,'betonw','pave','tile','Versorgungsgang')}
XMATS['lino_grey']=('lino',.5,(.52,.54,.54),.75,0)
DOORS=[('d0','x',3.6,3.0,'tunnel','trafo',1,-1),('d1','x',9.6,4.4,'trafo','west',1,1),('d2','z',6,5.0,'trafo','zug1',-1,-1),('d3','z',6,11.6,'west','bahnsteig',-1,-1),('d4','z',6,15.7,'west','zugang2',-1,1),
 ('d5','x',17,1.6,'west','putz',1,-1),('d6','z',6,19.2,'putz','halle',-1,-1),('d7','x',21.5,1.2,'putz','kiosk',1,-1),('d8','z',6,25.0,'kiosk','halle',-1,1),
 ('d9','z',23,5.0,'zug1','ende1',1,-1),('d10','x',3.6,25.4,'tunnel','ende1',-1,1),('d11','z',28,1.8,'tunnel','pumpe',1,-1),('d12','z',33.6,2.4,'pumpe','gang',-1,-1),('d13','x',6.4,32.4,'pumpe','stellwerk',1,1),
 ('d14','z',28,11.4,'stellwerk','bahnsteig',1,1),('d15','z',33.6,9.4,'stellwerk','gang',-1,-1),('d16','x',12.4,29.6,'stellwerk','personal',1,-1),('d17','z',28,13.4,'personal','bahnsteig',1,1),('d18','z',33.6,15.0,'personal','gang',-1,1),
 ('d19','x',17,31.8,'personal','schalt',1,1),('d20','z',33.6,19.6,'schalt','gang',-1,-1),('d21','z',28,18.6,'treppe','schalt',1,-1),('d22','z',33.6,24.2,'buero','gang',-1,1),('d23','z',28,23.4,'treppe','buero',1,1),('d24','z',10,15.7,'zugang2','zug2',1,-1)]
# trains: (name, hall side line, side of the hall, x0, x1, doors, other side line, its doors)
T1D=[9.2,14.6,20.0]; T2D=[13.0,18.6,24.2]
OPEN=[('x',6.4,x,1.3,2.15) for x in T1D]+[('x',3.6,14.6,1.2,2.15)]+[('x',14.2,x,1.3,2.15) for x in T2D]+[('x',17,13.6,1.2,2.15),
 ('x',6.4,25.5,3.6,2.9),('x',14.2,8.0,3.0,2.9),('x',17,8.0,3.0,2.9),('z',20,21.5,4.4,3.0)]
def _spans(x0,x1,doors,w=1.3,m=.45):
    """window stretches between the doors of a carriage side"""
    cuts=[x0]+[v for d in doors for v in(d-w/2,d+w/2)]+[x1]; out=[]
    for a,b in zip(cuts[::2],cuts[1::2]):
        a+=m; b-=m
        if b-a>.7:
            n=2 if b-a>3.2 else 1; q=(b-a-(n-1)*.3)/n
            out+=[(a+i*(q+.3),a+i*(q+.3)+q) for i in range(n)]
    return out
SIDES=[(6.4,1,6,23,T1D,1.3),(3.6,-1,6,23,[14.6],1.2),(14.2,-1,10,28,T2D,1.3),(17,1,10,28,[13.6],1.2)]
WIN=[('x',c,(a+b)/2,b-a,.95,2.05) for c,sg,x0,x1,dd,dw in SIDES for a,b in _spans(x0,x1,dd,dw)]+[('z',28,8.6,3.2,.95,2.4),('z',6,23.0,2.4,1.0,2.25)]
# the building is large: keep the mesh small. Boxes with a hairline bevel are plain (24 corners), the others get one bevel step, faces are cut less often.
import glb as _glb
_glb.bseg=lambda b,seg:1
Q_.lo=10; Q_.hi=20
_box=B.box
def _lean(s,mat,c,size,bev=0.006,seg=1,M=None,div=None):
    div=div*2.0 if div else None
    if bev>.0065: return _box(s,mat,c,size,bev,1,M,div)
    c=np.asarray(c,float); h=np.asarray(size,float)/2; P=[];N=[];I=[]; k=0
    for ax in range(3):
        u,v=(ax+1)%3,(ax+2)%3
        nu=max(1,int(np.ceil(2*h[u]/div))) if div else 1; nv=max(1,int(np.ceil(2*h[v]/div))) if div else 1
        for sg in(-1,1):
            for a in np.linspace(-h[u],h[u],nu+1):
                for b_ in np.linspace(-h[v],h[v],nv+1):
                    q=np.zeros(3); q[ax]=sg*h[ax]; q[u]=a; q[v]=b_; P.append(q); n=np.zeros(3); n[ax]=sg; N.append(n)
            for x in range(nu):
                for y in range(nv):
                    a=k+x*(nv+1)+y; e=a+nv+1
                    I+=[a,e,e+1,a,e+1,a+1] if sg>0 else [a,e+1,e,a,a+1,e+1]
            k+=(nu+1)*(nv+1)
    P=np.array(P)+c; N=np.array(N); uv=boxuv(P,N)
    if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
    s.add(mat,P,np.array(I),N,uv); return s
B.box=_lean
#==
_bx=bx
def bx(mat,a,b,bev=.004,div=.45,seg=1):
    if mat=='trim' and abs(max(a[1],b[1])-H)<1e-6 and abs(abs(a[1]-b[1])-.07)<1e-6: return
    _bx(mat,a,b,bev,div,seg)
wall('x',3.6,0,6); wall('x',3.6,23,28); wall('x',6.4,23,28); wall('x',6.4,28,33.6); wall('x',9.6,0,6); wall('x',12.4,28,33.6); wall('x',14.2,6,10)
wall('x',17,0,6); wall('x',17,6,10); wall('x',17,28,33.6); wall('x',21.5,0,6); wall('x',21.5,28,33.6)
wall('z',6,3.6,26); wall('z',10,14.2,17); wall('z',20,17,26); wall('z',23,3.6,6.4); wall('z',28,0,26); wall('z',33.6,0,26)
#==
def face(c,sg,a,b,y0,y1,m): # an upright face in an x-line, looking towards sg*z
    if b-a<.01 or y1-y0<.01: return
    rect((a if sg>0 else b,y0,c),((b-a) if sg>0 else (a-b),0,0),(0,y1-y0,0),m)
def quad(m,p,uv=None,nx=1,ny=1): # p: bottom left, bottom right, top right, top left (seen from the front)
    p=np.array(p,float); P=[];U=[];I=[]; uv=np.array(uv if uv is not None else [[0,1],[1,1],[1,0],[0,0]],float)
    L=lambda q,s,t:(q[0]*(1-s)+q[1]*s)*(1-t)+(q[3]*(1-s)+q[2]*s)*t
    for j in range(ny+1):
        for i in range(nx+1): P.append(L(p,i/nx,j/ny)); U.append(L(uv,i/nx,j/ny))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; I+=[a,a+1,a+nx+2,a,a+nx+2,a+nx+1]
    n=np.cross(p[1]-p[0],p[3]-p[0]); n/=np.linalg.norm(n); V.add(m,P,I,np.tile(n,(len(P),1)),U)
SG={'name':(0,0,512,128),'g1':(512,0,768,128),'g2':(768,0,1024,128),'ausr':(0,128,384,224),'ausl':(384,128,768,224),'karten':(768,128,1024,224),'nur':(0,224,384,320),'hoch':(384,224,768,320),'aufsicht':(768,224,1024,320),'kiosk':(0,320,512,416),'ruhe':(512,320,1024,416),
 'p0':(4,420,252,732),'p1':(260,420,508,732),'p2':(516,420,764,732),'p3':(772,420,1020,732),'netz':(0,736,512,1024),'cam':(512,736,768,928),'gleis':(768,736,1024,928),'automat':(512,928,768,1024),'ware':(768,928,1024,1024)}
def sign(key,x,y,z,face_,w,h=None,glow=False,frame=True):
    x0,y0,x1,y1=SG[key]; h=h or w*(y1-y0)/(x1-x0); R=T((x,y,z),(0,face_,0)); at=lambda a,b,c=.012:(R@np.array([a,b,c,1]))[:3]
    u=lambda a,b:[a/1024,b/1024]
    quad('ubglow' if glow else 'ubsign',[at(-w/2,-h/2),at(w/2,-h/2),at(w/2,h/2),at(-w/2,h/2)],[u(x0,y1),u(x1,y1),u(x1,y0),u(x0,y0)],max(1,int(w/.5)),max(1,int(h/.5)))
    if frame: b=B(); Q(b,'black',(-w/2-.025,-h/2-.025,-.012),(w/2+.025,h/2+.025,.008),.004,1,.6); V.merge(b,R)
def tube(x,z,I=1.,on=True,rot=0,y=None,m='glow_cool',col=COOL,L=1.4):
    y=y or H-.28; s=(L,.06,.16) if not rot else (.16,.06,L); V.box(m if on else 'porcelain',(x,y,z),s,.012,div=.5); V.box('graypaint',(x,y+.05,z),(s[0]+.06,.05,s[2]+.05),.006,div=.5); [V.cyl('black',(x+(k*L*.35 if not rot else 0),(y+H)/2,z+(k*L*.35 if rot else 0)),.006,H-y,1,6) for k in(-1,1)]
    if on:
        for k in(-.3,.3): lamp(x+(k*L if not rot else 0),y-.09,z+(k*L if rot else 0),col,I*.75,.08)
def bulk(x,y,z,m,col,I): V.box('black',(x,y,z),(.2,.14,.12),.02); V.box(m,(x,y,z),(.14,.09,.135),.02); lamp(x,y-.02,z+(.16 if z<13 else -.16),col,I,.06)
def rails(x0,x1,zc,sleep=True):
    for s in(-.72,.72):
        Q(V,'black',(x0,.001,zc+s-.11),(x1,.004,zc+s+.11),.001,1,1.2); Q(V,'rail',(x0,.004,zc+s-.035),(x1,.022,zc+s+.035),.006,1,.9)
    if sleep:
        for x in np.arange(x0+.3,x1-.2,.65): Q(V,'sleeper',(x,.001,zc-1.05),(x+.22,.007,zc+1.05),.001,1,.8)
def boxsol(m,a,c,bev=.012,seg=1,div=.4,k='soft'): Q(V,m,a,c,bev,seg,div); solid(a,c,k)
def crate(x,z,w=.8,h=.8,m='crate',y=0,sol=True):
    b=B(); Q(b,m,(-w/2+.02,.02,-w/2+.02),(w/2-.02,h-.02,w/2-.02),.006,1,.4)
    for yy in(0,h-.07): Q(b,m,(-w/2,yy,-w/2),(w/2,yy+.07,w/2),.008,1,.5)
    [Q(b,m,(sx*(w/2-.07),0,sz*(w/2-.07)),(sx*w/2,h,sz*w/2),.006,1,.5) for sx in(-1,1) for sz in(-1,1)]
    place(b,x,z,0,y,sol=[(-w/2,0,-w/2,w/2,h,w/2)] if sol else ())
def barrel(x,z,m='barrel'):
    b=B(); b.lathe(m,[(0,0),(.28,0),(.29,.02),(.29,.28),(.31,.3),(.29,.32),(.29,.58),(.31,.6),(.29,.62),(.29,.88),(.27,.9),(0,.9)],n=18); place(b,x,z,0,sol=[(-.29,0,-.29,.29,.9,.29)])
def bin_(x,z):
    b=B(); b.lathe('graypaint',[(.2,0),(.23,.02),(.23,.8),(.2,.82),(.18,.8),(0,.78)],n=16); b.lathe('black',[(.232,.66),(.24,.68),(.232,.7)],n=16); place(b,x,z,0,sol=[(-.23,0,-.23,.23,.82,.23)])
def column(x,z,m='ucream',r=.32,name=True,band='zstripe'):
    b=B(); Q(b,m,(-r,0,-r),(r,H,r),.05,2,.45); Q(b,'black',(-r-.012,0,-r-.012),(r+.012,.14,r+.012),.008,1,.4); Q(b,band,(-r-.008,1.02,-r-.008),(r+.008,1.14,r+.008),.004,1,.4); place(b,x,z,0,sol=[(-r,0,-r,r,H,r,'wall')])
    if name: sign('name',x,2.15,z+r+.012,0,.62,.155); sign('name',x,2.15,z-r-.012,180,.62,.155)
def bench(n=4,m='bluegrey'):
    b=B(); w=.55*n
    for i in range(n): x=-w/2+.275+.55*i; Q(b,m,(x-.25,.42,-.20),(x+.25,.47,.24),.02,2,.6); Q(b,m,(x-.25,.54,-.27),(x+.25,.90,-.22),.02,2,.6)
    Q(b,'steel',(-w/2,.34,-.04),(w/2,.40,.04),.006,1,.8); [Q(b,'steel',(x-.03,0,-.24),(x+.03,.36,.22),.006) for x in(-w/2+.25,w/2-.25)]; [Q(b,'steel',(x-.02,.38,-.26),(x+.02,.9,-.23),.004) for x in(-w/2+.04,w/2-.04)]
    return b,[(-w/2,0,-.28,w/2,.9,.24)]
def vending(x,z,rot,m='machine',glow=True):
    b=B(); Q(b,m,(-.45,0,-.38),(.45,1.9,.34),.025,2,.45); Q(b,'black',(-.38,.62,.34),(.2,1.72,.348),.003,1,.3); Q(b,'black',(.25,.75,.34),(.4,1.55,.352),.004)
    if glow:
        for k in range(5):
            y=.7+.2*k; Q(b,'glow_cool',(-.35,y+.17,.349),(.17,y+.185,.352),.001)
            for i in range(5): Q(b,['fabric_red','yellow','fabric_green','white','zseat','box'][(i*3+k)%6],(-.34+.103*i,y,.349),(-.27+.103*i,y+.12,.356),.004)
    Q(b,'black',(-.3,.18,.34),(.12,.42,.35),.004); place(b,x,z,rot,sol=[(-.45,0,-.38,.45,1.9,.34)])
    if glow: a=np.radians(rot); lamp(x+np.sin(a)*.7,1.3,z+np.cos(a)*.7,COOL,.28,.2)
def switchcab(x,z,rot,n=4,w=.7,h=2.1,d=.5,seed=0):
    """a row of switch cabinets, front towards +z"""
    b=B(); r=np.random.RandomState(seed); W_=w*n
    Q(b,'graypaint',(-W_/2,.08,-d/2),(W_/2,h,d/2-.02),.006,1,.5); Q(b,'black',(-W_/2+.02,0,-d/2+.02),(W_/2-.02,.08,d/2-.05),.002)
    for i in range(n):
        a=-W_/2+i*w; Q(b,'graypaint',(a+.012,.11,d/2-.02),(a+w-.012,h-.03,d/2),.006,1,.45); Q(b,'black',(a+w-.09,1.0,d/2),(a+w-.06,1.16,d/2+.02),.004)
        Q(b,'black',(a+.12,1.55,d/2),(a+w-.16,1.82,d/2+.008),.002); [b.cyl(['glow_green','glow_red','porcelain','glow_green'][r.randint(4)],(a+.18+.09*k,1.45,d/2+.006),.014,.012,2,8) for k in range(int((w-.3)/.09))]
        [b.cyl('steel',(a+.2+.14*k,1.68,d/2+.012),.04,.01,2,12) for k in range(2)]
        if r.rand()<.6: Q(b,'yellow',(a+.14,.72,d/2),(a+.3,.86,d/2+.003),.0005)
        [Q(b,'black',(a+.1,.24+.035*k,d/2),(a+w-.1,.255+.035*k,d/2+.004),.001) for k in range(5)]
    place(b,x,z,rot,sol=[(-W_/2,0,-d/2,W_/2,h,d/2)])
def pipes(pts_list,m='steel',r=.06):
    for pts in pts_list:
        for a,b in zip(pts,pts[1:]):
            a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a); k=max(1,int(l/1.2)); V.tube(m,[a+(b-a)*i/k for i in range(k+1)],r,8)
def wheel(x,y,z,R=.14,m='zstripe',face_=0):
    b=B(); b.tube(m,[(np.cos(a)*R,np.sin(a)*R,0) for a in np.linspace(0,2*np.pi,13)],.015,6); b.box(m,(0,0,0),(R*2,.02,.02),.004); b.box(m,(0,0,0),(.02,R*2,.02),.004); b.cyl('black',(0,0,-.05),.025,.1,2,8); V.merge(b,T((x,y,z),(0,face_,0)))
def drawers(x,z,rot,w=1.0,h=.9,d=.45,m='graypaint'): b,s=cabinet(w,h,d,m,2,3,.08,'steel'); place(b,x,z,rot,sol=s)
def stuff_on_table(b,y,seed,w,d):
    r=np.random.RandomState(seed)
    for k in range(4):
        x=r.uniform(-w/2+.15,w/2-.15); z=r.uniform(-d/2+.12,d/2-.12)
        if r.rand()<.5: b.lathe('porcelain',[(0,0),(.035,0),(.04,.09),(.034,.09),(.03,.01),(0,.01)],(x,y,z),1,12)
        else: Q(b,['box','white','fabric_red'][r.randint(3)],(x-.1,y,z-.07),(x+.1,y+r.uniform(.01,.07),z+.07),.004)

# ================= the two trains =================
def carriage(c,sg,x0,x1,doors,dw,plate=None):
    """one side of a carriage on the line c; sg = the side the station is on"""
    o=c+sg*.06; i_=c-sg*.06; win=_spans(x0,x1,doors,dw)
    holes=[(d-dw/2,d+dw/2,0,2.15) for d in doors]+[(a,b,.95,2.05) for a,b in win]
    cuts=sorted({x0,x1,*[v for h in holes for v in h[:2]]})
    xa=x0+(.08 if x0==6 else .06); xb=x1-.06
    for a,b in zip(cuts,cuts[1:]):
        m=(a+b)/2; h=[q for q in holes if q[0]<m<q[1]]; A=max(a,xa); Bb=min(b,xb)
        ys=[(0,H)] if not h else [(y0,y1) for y0,y1 in((0,h[0][2]),(h[0][3],H)) if y1-y0>.01]
        for y0,y1 in ys:
            solid((a,y0,c-.06),(b,y1,c+.06))
            face(i_,-sg,A,Bb,y0,min(y1,2.5),'zinner')
            for m0,y2,y3 in(('zdark',0,.38),('zpaint',.38,.95),('zpaint',.95,2.05),('zpaint',2.05,2.2),('zstripe',2.2,2.38),('zpaint',2.38,2.75)): face(o,sg,A,Bb,max(y0,y2),min(y1,y3),m0)
    # rounded roof: a slanted strip and the dark above it
    n=max(1,int((xb-xa)/.6))
    pts=[(o,2.75),(o-sg*.07,2.93),(o-sg*.22,3.04)]
    for (za,ya),(zb,yb) in zip(pts,pts[1:]):
        if sg>0: quad('zdark',[(xa,ya,za),(xb,ya,za),(xb,yb,zb),(xa,yb,zb)],None,n,1)
        else: quad('zdark',[(xb,ya,za),(xa,ya,za),(xa,yb,zb),(xb,yb,zb)],None,n,1)
    face(o-sg*.22,sg,xa,xb,3.04,H,'tunnelw')
    Q(V,'black',(xa,.0,o-.015 if sg>0 else o-.02),(xa+.01,.38,o+.02 if sg>0 else o+.015),.001) if False else None
    for d in doors: # open sliding leaves, pushed to the sides of the doorway, and the sill
        for s in(-1,1):
            e=d+s*dw/2; a,b=sorted((e+s*.02,e+s*.42)); z0,z1=sorted((o+sg*.004,o+sg*.04))
            for y0,y1,m0 in((.04,1.05,'zstripe'),(1.95,2.14,'zstripe')): Q(V,m0,(a,y0,z0),(b,y1,z1),.006,1,.4)
            for xx in(a,b-.07): Q(V,'zstripe',(xx,1.05,z0),(xx+.07,1.95,z1),.006,1,.45)
            Q(V,'black',(a+.07,1.05,z0),(b-.07,1.95,z0+.012),.002,1,.45)
        Q(V,'steel',(d-dw/2,.001,c-.1),(d+dw/2,.012,c+.1),.003,1,.4)
        Q(V,'black',(d-dw/2-.02,2.15,o-.01),(d+dw/2+.02,2.2,o+.01),.003,1,.5)
    for a,b in win: # glass and rubber
        GLASS.append([a,.95,c,b,2.05,c,1])
        solid((a,.95,c-.03),(b,2.05,c+.03),'glass')
        for z_ in(o,i_):
            for y in(.95,2.05): Q(V,'black',(a-.04,y-.035,z_-.012),(b+.04,y+.035,z_+.012),.008,1,.5)
            for x in(a,b): Q(V,'black',(x-.035,.95,z_-.012),(x+.035,2.05,z_+.012),.008,1,.5)
    for k,(a,b) in enumerate(win):
        if plate and k==1: sign(plate,(a+b)/2,2.6,o+sg*.006,0 if sg>0 else 180,.5,.25,True,False)
for k,(c,sg,x0,x1,dd,dw) in enumerate(SIDES): carriage(c,sg,x0,x1,dd,dw,{0:'g1',2:'g2'}.get(k))
def inside(x0,x1,z0,z1,near,far,seed):
    """ceiling, seats, poles and lights of one carriage; near/far = door positions on the z0 and z1 side"""
    zm=(z0+z1)/2; r=np.random.RandomState(seed)
    rect((x0+.06,2.5,z0+.06),(x1-x0-.12,0,0),(0,0,z1-z0-.12),'zceil')
    for k,x in enumerate(np.arange(x0+1.6,x1-1,2.7)):
        on=(k+seed)%3==0 or (k+seed)%5==0
        for s in(-.55,.55): Q(V,'glow_cool' if on else 'porcelain',(x-.6,2.475,zm+s-.07),(x+.6,2.498,zm+s+.07),.006,1,.6)
        if on: lamp(x-.35,2.37,zm,COOL,.26,.1); lamp(x+.35,2.37,zm,COOL,.26,.1)
    for zw,sz,dd in((z0+.06,1,near),(z1-.06,-1,far)):
        cuts=[x0+.35]+[v for d,w in dd for v in(d-w/2-.22,d+w/2+.22)]+[x1-.35]
        for a,b in zip(cuts[::2],cuts[1::2]):
            # the end doors stay free
            a=max(a,x0+1.15); b=min(b,x1-1.15)
            if b-a<.7: continue
            n=int((b-a)/.52); w=(b-a)/n; Z=lambda u,v:(min(zw+sz*u,zw+sz*v),max(zw+sz*u,zw+sz*v))
            for i in range(n):
                za,zb=Z(.02,.46); Q(V,'zseat',(a+i*w+.015,.40,za),(a+(i+1)*w-.015,.49,zb),.025,2,.6)
                za,zb=Z(.02,.11); Q(V,'zseat',(a+i*w+.015,.53,za),(a+(i+1)*w-.015,.93,zb),.025,2,.6)
            za,zb=Z(.02,.40); Q(V,'zdark',(a,.06,za),(b,.40,zb),.01,1,.6)
            for x in(a,b): za,zb=Z(.02,.5); Q(V,'bluegrey',(x-.025,0,za),(x+.025,.95,zb),.015,2); V.tube('pole',[(x,1.0,zw+sz*.47),(x,1.75,zw+sz*.47),(x,2.5,zw+sz*.47)],.018,8)
            za,zb=Z(0,.5); solid((a-.03,0,za),(b+.03,.93,zb),'soft')
        pipes([[(x0+.4,1.98,zw+sz*.47),(x1-.4,1.98,zw+sz*.47)]],'pole',.016)
    for _ in range(9): x=r.uniform(x0+1,x1-1); z=zm+r.uniform(-.5,.5); q=r.uniform(.05,.14); Q(V,['white','box','fabric_cream'][r.randint(3)],(x-q,.002,z-q*.7),(x+q,.006,z+q*.7),.001)
inside(6,23,3.6,6.4,[(14.6,1.2)],[(d,1.3) for d in T1D],3)
inside(10,28,14.2,17,[(d,1.3) for d in T2D],[(13.6,1.2)],4)
# things in the carriages: a few things left behind and a middle pole by some doors
for x,z in((17.3,5.0),(21.4,15.6),(15.8,15.6)): V.cyl('pole',(x,1.25,z),.022,2.5,1,10); solid((x-.03,0,z-.03),(x+.03,2.5,z+.03))
# driver partitions at the far ends
for x,za,zb in((22.0,3.66,4.35),(22.0,5.65,6.34),(27.0,14.26,14.95),(27.0,16.25,16.94)): boxsol('graypaint',(x-.04,0,za),(x+.04,2.5,zb),.008,1,.4,'wall')
b,s=cabinet(.55,.5,.4,'black',1,1,.02,'steel'); place(b,27.55,15.6,-90,sol=s)

# ================= platform =================
for x0_,x1_,z_,sg in((6.06,22.94,6.4,1),(10.06,27.94,14.2,-1),(10.06,27.94,17,1),(23.1,27.9,6.4,1),(6.1,9.9,14.2,-1)):
    a,b=sorted((z_+sg*.10,z_+sg*.22)); Q(V,'white',(x0_,.001,a),(x1_,.006,b),.001,1,1.0); a,b=sorted((z_+sg*.34,z_+sg*.50)); Q(V,'yellow',(x0_,.001,a),(x1_,.005,b),.001,1,1.0)
    for x in np.arange(x0_+.1,x1_,.2): Q(V,'yellow',(x,.005,(a+b)/2-.05),(x+.08,.009,(a+b)/2+.05),.002) if int(x*5)%2==0 and x<x0_+4 else None
for x in(9.4,13.4,17.4,21.4,25.4): column(x,10.3)
for x,rt in((11.4,0),(19.4,0),(23.4,0)): b,s=bench(4); place(b,x,9.95,rt+180,sol=s); b,s=bench(4); place(b,x,10.62,rt,sol=s)
# info column, vending, a fenced repair place in the middle of the platform
b=B(); Q(b,'bluegrey',(-.4,0,-.3),(.4,1.9,.3),.03,2,.45); place(b,15.4,10.3,0,sol=[(-.4,0,-.3,.4,1.9,.3)]); sign('netz',15.4,1.4,10.612,0,.7,.4,True); sign('netz',15.4,1.4,9.988,180,.7,.4,True); lamp(15.4,1.4,11.0,COOL,.15,.2); lamp(15.4,1.4,9.6,COOL,.15,.2)
vending(6.5,9.0,90); vending(6.5,8.05,90,'bluegrey',False); bin_(8.6,10.3); bin_(16.2,10.3); bin_(24.6,10.3)
def barrier(x,z,rot,w=1.6):
    b=B(); Q(b,'yellow',(-w/2,.78,-.03),(w/2,.98,.03),.01,1,.4); [Q(b,'black',(-w/2+.1+.34*k,.785,-.033),(-w/2+.26+.34*k,.975,.033),.002) for k in range(int(w/.34))]; Q(b,'zstripe',(-w/2,.45,-.02),(w/2,.52,.02),.006,1,.4)
    for s in(-1,1): Q(b,'steel',(s*w/2-.03,0,-.03),(s*w/2+.03,1.02,.03),.006); Q(b,'black',(s*w/2-.05,0,-.25),(s*w/2+.05,.05,.25),.008)
    place(b,x,z,rot,sol=[(-w/2,0,-.1,w/2,1.0,.1)])
barrier(20.9,7.7,90,1.1); barrier(16.9,12.6,0,1.8)
def cart(x,z,rot,seed=0):
    b=B(); Q(b,'yellow',(-.7,.22,-.42),(.7,.30,.42),.012,1,.4); [b.cyl('black',(sx*.55,.11,sz*.4),.11,.07,2,14) for sx in(-1,1) for sz in(-1,1)]; b.tube('steel',[(-.68,.3,-.38),(-.74,1.05,-.38),(-.74,1.05,.38),(-.68,.3,.38)],.02,8)
    r=np.random.RandomState(seed)
    for k in range(4): h=r.uniform(.22,.45); Q(b,['box','crate','box','bluegrey'][k],(-.62+.66*(k%2),.3,-.38+.4*(k//2)),(-.04+.66*(k%2),.3+h,-.02+.4*(k//2)),.012,1,.4)
    place(b,x,z,rot,sol=[(-.75,0,-.45,.7,.8,.45)])
cart(12.2,12.4,8,1); cart(23.6,8.0,-20,2)
for x,z,h in((7.4,13.2,.8),(8.2,13.3,.55),(26.9,7.3,.8),(26.9,8.15,.8)): crate(x,z,.75,h)
crate(26.9,7.3,.6,.55,y=.8,sol=False)
# wall signs, posters, departure board hanging
for x,k in((12.0,'ruhe'),(20.0,'ruhe')):
    Q(V,'black',(x-1.15,2.58,9.0 if x<15 else 11.6),(x+1.15,3.02,9.1 if x<15 else 11.7),.01,1,.4); z_=9.05 if x<15 else 11.65
    sign(k,x,2.8,z_+.056,0,2.2,.36,True,False); sign(k,x,2.8,z_-.056,180,2.2,.36,True,False); [V.cyl('black',(x+s,3.26,z_),.012,.5,1,6) for s in(-.9,.9)]
    lamp(x,2.55,z_+.4,(1,.55,.2),.16,.2)
sign('name',27.91,2.45,10.3,-90,1.8); sign('ausl',27.91,2.95,13.4,-90,1.0); sign('nur',27.915,2.4,11.4,-90,.7); sign('name',6.09,2.45,10.3,90,1.8); sign('p0',6.09,1.55,13.2,90,.9); sign('p1',27.91,1.55,7.0,-90,.55)
sign('ausl',8.0,3.2,14.09,180,1.2); sign('g2',8.0,3.2,14.31,0,.7); sign('ausr',25.5,3.2,6.49,0,1.0)
for x,z,on in((8.0,8.4,1),(12.4,8.4,0),(16.8,8.4,1),(21.2,8.4,1),(25.6,8.4,0),(9.0,12.3,1),(13.4,12.3,1),(17.8,12.3,0),(22.2,12.3,0),(26.2,12.3,1)): tube(x,z,1.5,on and x not in(16.8,9.0),L=1.8,y=3.15)
for x,z,q in((14.0,7.6,.5),(22.8,12.9,.35),(10.5,11.9,.2)): V.lathe('wet',[(0,.003),(q*.6,.003),(q,.001)],(x,0,z),1,18)
r=np.random.RandomState(5)
for _ in range(26): x=r.uniform(7,27); z=r.uniform(7,13.6); q=r.uniform(.04,.12); Q(V,['white','box','fabric_cream','porcelain'][r.randint(4)],(x-q,.001,z-q*.6),(x+q,.004,z+q*.6),.001)

# ================= track ends =================
rails(23.1,26.9,5.0); 
boxsol('zstripe',(27.0,.45,4.0),(27.35,.75,6.0),.02,1,.4)
for z in(4.28,5.72): boxsol('zdark',(27.05,0,z-.12),(27.75,.8,z+.12),.02)
bulk(27.35,.9,5.0,'glow_red',(1,.12,.08),.45)
crate(24.0,6.0,.6,.6); barrel(27.5,3.95,'rust')
tube(25.4,5.0,.7,True,y=3.2,L=1.0)
rails(6.2,9.8,15.6,False)
vending(9.45,16.55,-90,'bluegrey',True); bin_(6.4,14.6); b=B(); Q(b,'machine',(-.14,0,-.1),(.14,1.15,.1),.02,2); Q(b,'black',(-.09,.9,.1),(.09,1.05,.105),.002); place(b,8.2,16.45,0,sol=[(-.14,0,-.1,.14,1.15,.1)])
tube(8.0,15.6,.9,True,rot=1,L=1.0)

# ================= service tunnel =================
rails(.3,27.7,1.75)
pipes([[(.2,2.85,.22),(27.8,2.85,.22)],[(.2,2.55,.2),(27.8,2.55,.2)]],'rail',.07); pipes([[(.2,3.15,.2),(27.8,3.15,.2)]],'steel',.045)
for z_,y_ in((.16,1.9),(.16,1.6),(3.47,2.7)):
    if z_<1: pipes([[(.2,y_,z_),(27.8,y_,z_)]],'black',.022)
    else: pipes([[(.2,y_,z_),(5.8,y_,z_)]],'black',.022)
for x in np.arange(1.0,28,2.2): Q(V,'zdark',(x-.02,1.5,.13),(x+.02,3.25,.19),.004,1,.5)
for x,on in((3.6,1),(10.0,0),(16.4,1),(21.8,0),(26.6,1)):
    bulk(x,2.25,.22,'glow_warm' if on else 'porcelain',WARM,1.6 if on else 0.0) if on else V.box('porcelain',(x,2.25,.22),(.14,.09,.13),.02)
bulk(8.6,2.6,3.4,'glow_red',(1,.14,.08),.5); bulk(20.0,2.6,3.4,'glow_green',(.25,1,.5),.4)
cart(8.8,1.5,0,5)
for k in range(4): boxsol('wood',(16.4,k*.2,.3+.02*k),(18.6,k*.2+.18,.95-.02*k),.012)
barrel(22.6,.55,'rust'); barrel(23.25,.55); crate(12.4,.65,.75,.8); crate(13.15,.6,.65,.6); crate(19.9,2.9,.8,.9); crate(5.2,.55,.7,.7)
b=B(); Q(b,'graypaint',(-.4,0,-.2),(.4,1.3,.2),.02,2,.45); Q(b,'yellow',(-.2,.8,.2),(.1,1.05,.205),.001); place(b,15.0,.35,0,sol=[(-.4,0,-.2,.4,1.3,.2)])
boxsol('zdark',(.14,0,2.4),(.9,1.1,3.45),.02); sign('nur',24.0,1.8,3.47,180,.8); sign('nur',.145,2.3,1.75,90,.8)
for x,z,q in((6.5,2.6,.5),(11.5,.9,.35),(25.0,2.0,.45)): V.lathe('wet',[(0,.009),(q*.6,.009),(q,.008)],(x,0,z),1,18)

# ================= pump room =================
def pump(x,z,rot=0):
    b=B(); Q(b,'betonw',(-.95,0,-.42),(.95,.18,.42),.015,1,.4); b.cyl('greenpaint',(-.38,.55,0),.3,.8,0,20,.02); [b.lathe('greenpaint',[(.32,-.012),(.33,0),(.32,.012)],(-.7+.09*k,.55,0),0,20) for k in range(7)]
    b.cyl('black',(.14,.55,0),.09,.26,0,12); b.cyl('bluegrey',(.5,.55,0),.36,.36,0,20,.03); b.cyl('steel',(.5,1.1,0),.1,.8,1,14); [b.cyl('steel',(.5,y,0),.15,.04,1,14) for y in(.93,1.45)]; b.cyl('bluegrey',(.82,.55,0),.13,.24,0,14)
    Q(b,'graypaint',(-.55,.82,-.14),(-.2,1.0,.14),.02); place(b,x,z,rot,sol=[(-.95,0,-.42,.95,1.05,.42)])
pump(30.2,.62); pump(30.3,4.0)
b=B(); b.lathe('bluegrey',[(0,.3),(.4,.34),(.55,.5),(.55,1.9),(.4,2.06),(0,2.1)],n=24); [b.cyl('steel',(np.cos(a)*.42,.2,np.sin(a)*.42),.04,.4,1,8) for a in(0,2.09,4.19)]; place(b,28.75,5.7,0,sol=[(-.55,0,-.55,.55,2.1,.55)])
pipes([[(30.7,1.45,.62),(30.7,2.9,.62),(30.7,2.9,5.9),(28.8,2.9,5.7),(28.8,2.1,5.7)],[(30.8,1.45,4.0),(30.8,2.6,4.0),(30.8,2.6,.62)],[(33.4,3.2,.3),(28.2,3.2,.3)]],'steel',.09)
for y,z in((1.5,.62),(1.6,4.0)): wheel(31.0 if z<1 else 31.1,y,z+.2,.15)
pipes([[(28.2,.5,6.2),(31.4,.5,6.2),(31.4,2.4,6.2)]],'rail',.08); solid((28.2,0,6.05),(31.5,.6,6.35),'soft')
switchcab(33.3,4.6,-90,2,.6,1.8,.4,3)
b,s=table(1.2,.6,.78,'graypaint'); stuff_on_table(b,.78,4,1.2,.6); place(b,32.6,.5,0,sol=s); barrel(28.45,3.2)
V.lathe('wet',[(0,.004),(.5,.004),(.8,.001)],(29.6,0,2.4),1,20); V.box('black',(29.6,.008,2.4),(.3,.006,.3),.002)
tube(31.0,2.4,1.4,True,rot=1,y=3.25); tube(28.9,4.4,.6,True,rot=1)

# ================= transformer room =================
def trafo(x,z):
    b=B(); Q(b,'betonw',(-.85,0,-.75),(.85,.12,.75),.015,1,.5); Q(b,'greenpaint',(-.5,.2,-.55),(.5,1.55,.55),.04,2,.4)
    for k in range(9):
        for sx in(-1,1): Q(b,'greenpaint',(sx*.5,.3,-.52+.12*k),(sx*.72,1.4,-.47+.12*k),.008,1,.6)
    for k in(-.3,0,.3): b.lathe('porcelain',[(.05,0),(.09,.04),(.05,.08),(.085,.12),(.05,.16),(.08,.2),(.04,.24),(.02,.3),(0,.3)],(k*.8,1.55,0),1,12); b.tube('rail',[(k*.8,1.85,0),(k*.8,2.35,0),(k*1.2,2.6,-.5)],.018,6)
    Q(b,'black',(-.25,1.55,.2),(.25,1.68,.45),.02); Q(b,'yellow',(-.18,.9,.55),(.18,1.2,.556),.001)
    place(b,x,z,0,sol=[(-.85,0,-.75,.85,1.6,.75)])
trafo(1.2,4.6); trafo(1.2,7.0)
for z in(5.85,): V.box('yellow',(2.35,.003,6.0),(.1,.004,4.4),.001,div=1.0)
switchcab(1.75,9.22,180,4,.7,2.1,.55,1)
b=B(); 
for k in range(5): Q(b,'steel',(-.02,0,-1.0+.5*k-.02),(.02,1.9,-1.0+.5*k+.02),.004)
for y in(.15,1.0,1.85): Q(b,'steel',(-.015,y,-1.0),(.015,y+.03,1.0),.003,1,.5)
for k in range(33): Q(b,'steel',(-.006,.15,-.98+.061*k),(.006,1.88,-.97+.061*k),.001)
place(b,2.5,4.9,0,sol=[(-.03,0,-1.02,.03,1.9,1.02,'glass')]); sign('hoch',2.53,1.45,4.9,90,.8); sign('hoch',5.91,1.9,7.6,-90,.9)
boxsol('graypaint',(3.6,0,6.5),(4.3,1.15,7.6),.02); b=B(); Q(b,'black',(-.25,0,-.2),(.25,.04,.2),.004); place(b,3.95,7.0,0,1.15)
pipes([[(.2,2.9,4.6),(5.8,2.9,4.6)],[(.2,3.1,7.0),(5.8,3.1,7.0)]],'black',.035)
tube(3.9,5.6,1.0,True,rot=1,y=3.2); tube(2.6,8.0,.6,False)

# ================= workshop =================
def rack(x,z,rot,w=1.6,seed=0,d=.5,h=1.9):
    """an open steel rack, the same from both sides"""
    b=B(); r=np.random.RandomState(seed)
    for sx in(-1,1):
        for sz in(-1,1): Q(b,'zdark',(sx*w/2-.025,0,sz*d/2-.025),(sx*w/2+.025,h,sz*d/2+.025),.004,1,.6)
    for y in(.12,.7,1.28,1.84):
        Q(b,'graypaint',(-w/2,y,-d/2),(w/2,y+.03,d/2),.004,1,.5); a=-w/2+.06
        while y<1.8 and a<w/2-.25:
            L=r.uniform(.2,.42); L=min(L,w/2-.05-a); hh=r.uniform(.14,.46)
            if r.rand()<.8:
                m=['box','crate','bluegrey','machine','black'][r.randint(5)]
                if r.rand()<.7: Q(b,m,(a,y+.03,-d/2+.05),(a+L,y+.03+hh,d/2-.05),.012,1,.45)
                else: [b.cyl(m,(a+.1+.2*k,y+.03+hh/2,0),.09,hh,1,12) for k in range(int(L/.2))]
            a+=L+.04
    place(b,x,z,rot,sol=[(-w/2,0,-d/2,w/2,h,d/2)])
def workbench(x,z,rot,w=2.4,seed=1):
    b=B(); Q(b,'wood',(-w/2,.84,-.38),(w/2,.90,.38),.008,1,.5); [Q(b,'zdark',(sx*(w/2-.08)-.03,0,sz*.32-.03),(sx*(w/2-.08)+.03,.84,sz*.32+.03),.004) for sx in(-1,1) for sz in(-1,1)]; Q(b,'zdark',(-w/2+.05,.25,-.34),(w/2-.05,.29,.34),.004,1,.6)
    r=np.random.RandomState(seed)
    for k in range(5): a=-w/2+.15+k*(w-.3)/5; Q(b,['machine','bluegrey','box','graypaint','black'][k],(a,.29,-.25),(a+.3,.29+r.uniform(.12,.3),.2),.02,1,.5)
    Q(b,'bluegrey',(w/2-.45,.90,-.05),(w/2-.2,1.08,.2),.02); Q(b,'steel',(w/2-.55,1.0,.05),(w/2-.45,1.05,.1),.006)
    for k in range(6): x_=r.uniform(-w/2+.2,w/2-.7); z_=r.uniform(-.2,.2); Q(b,'steel',(x_-.1,.9,z_-.012),(x_+.1,.918,z_+.012),.004)
    place(b,x,z,rot,sol=[(-w/2,0,-.38,w/2,.9,.38)])
workbench(.5,11.6,90,2.6,2)
Q(V,'wood_light',(.085,1.15,10.3),(.11,2.1,12.9),.004,1,.5)
r=np.random.RandomState(8)
for k in range(16): z=10.5+.15*k; h=r.uniform(.15,.45); Q(V,['steel','black','machine'][r.randint(3)],(.11,1.9-h,z-.018),(.135,1.9,z+.018),.006)
b,s=crates(2.0,31); place(b,.34,14.7,90,sol=s); rack(4.1,13.4,0,1.6,32)
def wheelset(x,z,rot):
    b=B(); b.cyl('rail',(0,.42,0),.07,1.5,0,12); [b.lathe('rail',[(0,-.07),(.36,-.07),(.42,-.04),(.42,.0),(.38,.01),(.37,.07),(.12,.07),(.1,.11),(0,.11)],(s*.7,.42,0),0,24) for s in(-1,1)]; [Q(b,'wood',(s*.45-.06,0,-.45),(s*.45+.06,.34,.45),.01) for s in(-1,1)]
    place(b,x,z,rot,sol=[(-.82,0,-.45,.82,.85,.45)])
wheelset(3.0,11.3,8); drawers(5.6,13.3,-90,.9,.95,.45,'machine'); barrel(5.55,9.95); barrel(.5,16.5,'rust'); crate(4.6,16.45,.75,.7)
b,s=chair('steel','black'); place(b,1.35,12.3,-70,sol=s); tube(3.0,11.5,1.1,True,y=3.2); tube(3.0,15.0,.7,False,y=3.2); lamp(.6,1.6,11.0,WARM,.35,.08); V.box('black',(.4,1.7,11.0),(.18,.1,.14),.03); V.tube('black',[(.1,1.6,11.0),(.25,1.8,11.0),(.4,1.73,11.0)],.012,6)

# ================= cleaning store =================
b,s=crates(1.6,41); place(b,.34,19.3,90,sol=s)
b=B(); Q(b,'yellow',(-.3,.14,-.22),(.3,.72,.22),.04,2,.4); [b.cyl('black',(sx*.26,.06,sz*.18),.06,.05,0,10) for sx in(-1,1) for sz in(-1,1)]; b.tube('steel',[(.3,.6,-.18),(.45,1.0,-.18),(.45,1.0,.18),(.3,.6,.18)],.015,8); b.tube('wood_light',[(-.1,.7,0),(-.35,1.55,.05)],.015,6); Q(b,'black',(-.24,.72,-.18),(.02,.8,.18),.02); place(b,3.2,19.0,25,sol=[(-.34,0,-.26,.46,1.0,.26)])
b=B(); Q(b,'bluegrey',(-.35,.08,-.5),(.35,.75,.4),.1,3,.4); [b.cyl('black',(s*.33,.14,-.3),.14,.08,0,14) for s in(-1,1)]; b.cyl('black',(0,.06,.45),.3,.1,1,20); b.tube('steel',[(-.28,.7,-.45),(-.28,1.05,-.65),(.28,1.05,-.65),(.28,.7,-.45)],.018,8); place(b,5.3,17.9,-90,sol=[(-.38,0,-.68,.38,1.0,.72)])
b,s=cabinet(.8,1.9,.5,'graypaint',2,1,.06,'steel'); place(b,3.3,17.34,0,sol=s); b,s=cabinet(.9,.86,.55,'white',1,1,.1,'steel'); Q(b,'steel',(-.38,.862,-.2),(.38,.87,.2),.002); b.tube('steel',[(0,.86,-.22),(0,1.1,-.22),(0,1.14,-.15),(0,1.1,-.06)],.014,8); place(b,3.4,21.12,180,sol=s)
for x,z in((4.5,17.35),(4.9,17.4)): V.lathe('zstripe',[(0,0),(.13,0),(.17,.3),(.155,.3),(.12,.02),(0,.02)],(x,0,z),1,14)
for k in range(3): V.tube('wood_light',[(5.7,.05,20.1+.2*k),(5.9,1.6,20.15+.2*k)],.015,6); V.box('fabric_grey',(5.7,.08,20.1+.2*k),(.16,.14,.14),.04,2)
for k in range(2): b,_=crates(1,1) if False else (None,None)
crate(5.55,20.95,.7,.55,'box'); crate(5.55,20.95,.55,.4,'box',.55,False); tube(3.0,19.3,.75,True,y=3.2,rot=1,L=1.1)

# ================= kiosk =================
b=B(); Q(b,'wood',(-1.3,0,-.3),(1.3,.95,.26),.012,1,.45); Q(b,'counter',(-1.35,.95,-.36),(1.35,1.0,.34),.008,1,.5); Q(b,'black',(.5,1.0,-.15),(.95,1.14,.2),.02); Q(b,'glow_tv',(.55,1.15,-.1),(.9,1.3,-.09),.002); [Q(b,['fabric_red','yellow','zseat','fabric_green'][k%4],(-1.2+.19*k,1.0,.05),(-1.05+.19*k,1.04+.02*(k%3),.25),.004) for k in range(7)]; place(b,5.42,22.95,90,sol=[(-1.35,0,-.36,1.35,1.0,.34)])
def goods(x,z,rot,w=1.8,h=2.0,seed=0):
    b=B(); r=np.random.RandomState(seed); Q(b,'wood_light',(-w/2,0,-.18),(w/2,h,-.15),.004,1,.5); [Q(b,'wood_light',(s*w/2-.02,0,-.18),(s*w/2+.02,h,.18),.004,1,.6) for s in(-1,1)]
    for j in range(5):
        y=.12+j*(h-.2)/5; Q(b,'wood_light',(-w/2,y-.02,-.16),(w/2,y,.18),.003,1,.6); a=-w/2+.05
        while a<w/2-.2:
            L=r.uniform(.08,.24); hh=r.uniform(.12,.3); Q(b,['box','white','fabric_red','yellow','zseat','fabric_green','fabric_cream','books'][r.randint(7)],(a,y,-.1),(min(a+L,w/2-.04),y+hh,.12),.008); a+=L+r.uniform(.01,.06)
    place(b,x,z,rot,sol=[(-w/2,0,-.19,w/2,h,.19)])
goods(.3,23.4,90,1.8,2.0,1); goods(.3,25.1,90,1.3,2.0,2); goods(2.7,23.6,0,1.4,1.3,3)
def fridge(x,z,rot):
    b=B(); Q(b,'white',(-.45,0,-.32),(.45,1.95,.28),.025,2,.45); Q(b,'black',(-.38,.2,.28),(.38,1.75,.29),.002,1,.4)
    for j in range(5):
        y=.28+.29*j; Q(b,'glow_cool',(-.36,y+.24,.291),(.36,y+.255,.293),.001)
        for i in range(8): b.cyl(['machine','greenpaint','yellow','bluegrey'][(i//2+j)%4],(-.32+.09*i,y+.09,.3),.03,.18,1,8)
    place(b,x,z,rot,sol=[(-.45,0,-.32,.45,1.95,.3)])
fridge(3.7,25.6,180); lamp(3.7,1.3,25.0,COOL,.3,.2); crate(4.9,25.55,.6,.5,'box'); b,s=chair('steel','fabric_red'); place(b,4.4,22.4,70,sol=s)
lamp(4.9,2.0,23.0,WARM,.9,.1); V.box('glow_warm',(4.9,2.9,23.0),(.12,.04,1.2),.01); V.box('black',(4.9,2.93,23.0),(.16,.04,1.25),.01)
sign('kiosk',6.095,2.6,23.0,90,2.4,None,True); lamp(6.5,2.55,23.0,(1,.75,.4),.25,.2)
Q(V,'graypaint',(6.085,2.25,21.75),(6.2,2.37,24.25),.02,1,.5); Q(V,'counter',(6.08,.96,21.85),(6.3,1.0,24.15),.008,1,.5)

# ================= ticket hall =================
def gate(x,z):
    b=B(); Q(b,'steel',(-.65,0,-.11),(.65,1.0,.11),.03,2,.45); Q(b,'black',(-.66,1.0,-.12),(.66,1.05,.12),.012,1,.45); Q(b,'glow_green',(-.62,.86,.112),(-.54,.93,.114),.001); Q(b,'glow_red',(.54,.86,-.114),(.62,.93,-.112),.001); Q(b,'machine',(.2,1.05,-.08),(.45,1.09,.08),.01)
    place(b,x,z,0,sol=[(-.65,0,-.11,.65,1.05,.11)])
for z in(19.35,20.55,21.75,22.95,24.15): gate(15.6,z)
b=B()
for k in range(5): Q(b,'steel',(-.025,0,-.72+.36*k),(.025,1.1,-.67+.36*k),.006)
[Q(b,'steel',(-.02,y,-.74),(.02,y+.05,.74),.006,1,.5) for y in(.55,1.05)]; place(b,15.6,25.13,0,sol=[(-.05,0,-.74,.05,1.1,.74)])
boxsol('steel',(14.95,0,24.95),(15.55,1.0,25.87),.02)
def automat(x,z,rot):
    b=B(); Q(b,'machine',(-.45,0,-.3),(.45,1.8,.28),.04,2,.45); Q(b,'black',(-.4,.75,.28),(.4,1.55,.285),.002); Q(b,'black',(-.2,.35,.28),(.2,.5,.3),.01); place(b,x,z,rot,sol=[(-.45,0,-.3,.45,1.8,.28)])
    a=np.radians(rot); sign('automat',x+np.sin(a)*.292,1.18,z+np.cos(a)*.292,rot,.72,.3,True,False); lamp(x+np.sin(a)*.6,1.2,z+np.cos(a)*.6,(1,.8,.7),.12,.2)
for x in(8.2,9.3,10.4): automat(x,25.56,180)
sign('karten',9.3,2.35,25.86,180,1.6); sign('netz',12.6,1.6,25.86,180,1.6,None,False); lamp(12.6,2.0,25.3,COOL,.25,.3); sign('p2',17.0,1.55,25.86,180,.9); sign('p3',18.4,1.55,25.86,180,.9); sign('p0',6.095,1.55,17.9,90,.0+.55)
for x,z in((10.6,20.2),(10.6,23.4),(13.4,23.4),(18.0,19.0),(18.0,24.4)): column(x,z,'utile',.28,False)
for x,z,rt in((8.6,22.0,180),(8.6,22.7,0),(12.3,21.0,90),(13.0,21.0,-90)): b,s=bench(4); place(b,x,z,rt,sol=s)
b=B(); Q(b,'bluegrey',(-.5,0,-.35),(.5,1.05,.35),.03,2,.45); Q(b,'counter',(-.55,1.05,-.4),(.55,1.09,.4),.008,1,.5); [Q(b,'white',(-.4+.28*k,1.09,-.25),(-.18+.28*k,1.1+.02*k,.05),.002) for k in range(3)]; place(b,12.2,24.6,0,sol=[(-.55,0,-.4,.55,1.09,.4)])
bin_(9.7,19.3); bin_(14.6,18.1); bin_(19.4,25.4); cart(17.6,21.9,75,7); barrier(7.6,20.4,70,1.4); crate(19.3,17.6,.8,.8); crate(18.45,17.55,.65,.6)
b,s=plant(1.5,71); place(b,19.5,24.1,0,sol=s)
sign('g2',13.6,2.85,17.09,0,.9); sign('name',17.5,2.9,17.29,0,1.6); Q(V,'black',(16.6,2.7,17.22),(18.4,3.1,17.275),.01,1,.4); sign('g1',8.0,3.2,17.09,0,.8); sign('ausr',11.0,3.15,17.29,0,1.0)
for x,z,on in((8.2,19.4,1),(8.2,24.0,0),(12.4,19.6,0),(12.4,24.2,1),(16.8,19.4,1),(16.8,23.6,1)): tube(x,z,1.6,on,L=1.6,y=3.15)
for x,z in((11.2,19.0),(14.2,22.2),(9,24.6),(17,20)): V.lathe('wet',[(0,.003),(.2,.003),(.35,.001)],(x,0,z),1,16)

# ================= stairs, closed by a shutter =================
for x in(21.3,25.5): boxsol('utile',(x-.12,0,23.0),(x+.12,H,25.87),.01,1,.45,'wall')
Q(V,'black',(21.42,0,23.28),(25.38,H,23.32),.001,1,.6)
for k in range(30): Q(V,'graypaint',(21.42,.02+.095*k,23.20),(25.38,.105+.095*k,23.25+.012*(k%2)),.018,1,.5)
Q(V,'zdark',(21.42,0,23.17),(25.38,.07,23.27),.008,1,.5); [Q(V,'steel',(x-.04,0,23.14),(x+.04,2.9,23.22),.006,1,.5) for x in(21.46,25.34)]; Q(V,'graypaint',(21.42,2.88,23.05),(25.38,3.25,23.35),.05,2,.5)
Q(V,'black',(23.2,.75,23.16),(23.6,.95,23.2),.01); solid((21.42,0,23.14),(25.38,H,23.35),'wall')
sign('ausr',23.4,3.25,22.98,180,1.4,.35,True); lamp(23.4,3.0,22.4,(.3,1,.55),.3,.2)
sign('nur',23.4,1.7,23.13,180,1.0)
for x in(21.3,25.5): V.tube('steel',[(x,.95,22.3),(x,.95,22.99)],.028,8); V.cyl('steel',(x,.48,22.3),.025,.96,1,8); solid((x-.05,0,22.3),(x+.05,1.0,22.99),'soft')
column(22.4,19.6,'ucream',.3,False); column(25.2,19.6,'ucream',.3,False)
b=B(); Q(b,'bluegrey',(-.9,0,-.65),(.9,2.15,.65),.04,2,.45); Q(b,'black',(-.8,.1,.65),(-.05,1.95,.66),.003,1,.5); Q(b,'zstripe',(-.8,.4,.66),(-.45,1.9,.69),.015); Q(b,'glow_cool',(.2,1.3,.655),(.7,1.7,.658),.001); place(b,26.2,21.2,-90,sol=[(-.9,0,-.65,.9,2.15,.69)])
vending(20.55,25.2,90,'machine',True); barrier(21.8,21.6,20,1.4); crate(27.45,17.55,.7,.75); bin_(27.5,20.3); b,s=bench(4); place(b,20.45,18.0,90,sol=s)
tube(23.4,18.6,1.3,True,L=1.6,y=3.15); tube(23.4,21.6,1.0,False,y=3.15); tube(26.7,24.2,.8,True,y=3.15,rot=1,L=1.1)
sign('netz',20.095,1.6,24.8,90,1.3,None,False)

# ================= control room =================
b=B(); Q(b,'graypaint',(-1.6,.0,-.35),(1.6,.72,.2),.02,1,.45); Q(b,'black',(-1.65,.72,-.4),(1.65,.78,.45),.012,1,.45)
for k in range(5):
    x_=-1.24+.62*k; Q(b,'black',(x_-.29,.92,-.3),(x_+.29,1.28,-.25),.008); b.cyl('black',(x_,.85,-.28),.025,.14,1,8); Q(b,'black',(x_-.2,.78,.1),(x_+.2,.8,.26),.004)
for k in range(30): Q(b,['glow_green','black','black','glow_red','porcelain','black'][k%6],(-1.5+.1*k,.78,.32),(-1.47+.1*k,.792,.36),.003)
place(b,28.75,8.7,90,sol=[(-1.65,0,-.4,1.65,.8,.45)])
for k in range(5): sign(['cam','gleis','cam','gleis','cam'][k],28.75-.245,1.1,8.7+1.24-.62*k,90,.55,.33,True,False)
lamp(29.3,1.25,8.0,TVC,.45,.2); lamp(29.3,1.25,9.4,TVC,.45,.2)
for z,rt in((7.9,-100),(9.4,-70)): b,s=swivel('leather_black'); place(b,29.8,z,rt,sol=s)
sign('gleis',30.0,1.85,6.49,0,2.2,1.3,True); lamp(30.0,1.8,7.0,(.4,.9,.7),.2,.3)
switchcab(33.25,11.4,-90,2,.65,2.0,.55,11); b,s=cabinet(1.2,2.0,.45,'graypaint',2,1,.06,'steel'); place(b,31.4,12.09,180,sol=s); drawers(28.45,6.75,0,.6,.9,.5)
b,s=table(1.2,.8,.76,'wood_light'); stuff_on_table(b,.76,12,1.2,.8); place(b,31.5,8.6,90,sol=s); b,s=chair('steel','black'); place(b,32.25,8.3,-90,sol=s)
b,s=plant(1.0,72); place(b,33.2,6.8,0,sol=s); tube(31.2,9.0,.7,True,rot=1,y=3.25); tube(31.2,11.4,.5,False,y=3.25)

# ================= staff room =================
b,s=table(1.4,.9,.75,'wood_light'); stuff_on_table(b,.75,21,1.4,.9); place(b,30.6,14.7,0,sol=s)
for x,z,rt in((30.2,13.95,0),(31.05,15.5,180),(31.6,14.7,-90)): b,s=chair('wood','fabric_grey'); place(b,x,z,rt,sol=s)
b,s=sofa(1.9,'fabric_green'); place(b,29.3,16.45,180,sol=s)
b=B(); c_,_=cabinet(2.0,.86,.55,'white',3,1,.08,'steel'); b.merge(c_); Q(b,'counter',(-1.01,.86,-.29),(1.01,.9,.3),.006,1,.5); Q(b,'black',(-.7,.9,-.15),(-.4,1.3,.15),.02,2); Q(b,'steel',(.2,.9,-.15),(.65,1.15,.15),.03,2); place(b,32.0,12.78,0,sol=[(-1.01,0,-.29,1.01,.9,.3)]); b,s=cabinet(1.9,.65,.32,'white',4,1,.02,'steel'); place(b,32.0,12.64,0,1.5)
b,s=cabinet(1.6,1.9,.45,'bluegrey',4,1,.08,'steel'); place(b,28.32,15.4,90,sol=s); vending(33.1,16.4,-90,'zseat',False); tube(30.8,14.6,.9,True,y=3.25); place(lamp_table('steel'),28.55,16.55,0,.6); Q(V,'wood',(28.35,0,16.35),(28.75,.6,16.75),.01); solid((28.35,0,16.35),(28.75,.6,16.75),'soft'); lamp(28.55,.93,16.55,WARM,.8,.07)
sign('p3',33.51,1.6,13.4,-90,.6); sign('netz',29.9,1.7,16.91,180,1.0,None,False)

# ================= switch room =================
switchcab(30.3,21.13,180,6,.7,2.1,.55,21); switchcab(30.6,19.3,0,4,.65,1.6,.55,22); boxsol('graypaint',(32.6,0,17.15),(33.45,1.4,17.6),.02) if False else None
drawers(29.3,17.35,0,.9,.9,.45); barrel(33.15,21.0,'rust'); pipes([[(28.2,2.9,20.4),(33.4,2.9,20.4)],[(28.2,3.1,18.0),(33.4,3.1,18.0)]],'black',.04); sign('hoch',30.3,2.55,21.39,180,1.0)
tube(30.6,18.2,.8,True,y=3.25); tube(30.6,20.3,.5,False,y=3.25)

# ================= station office =================
b,s=table(1.6,.8,.75,'wood'); pc(b,-.3,-.1,180,True,.75); Q(b,'white',(.2,.752,-.15),(.5,.757,.25),.001); Q(b,'black',(.55,.75,-.1),(.72,.83,.08),.02); place(b,30.6,23.3,0,sol=s); b,s=swivel(); place(b,30.6,22.5,0,sol=s)
b,s=shelf(2.0,2.1,.36,51,'metal'); place(b,30.0,25.66,180,sol=s); b,s=cabinet(.7,.9,.6,'black',1,1,.03,'steel'); place(b,33.15,25.4,-90,sol=s); b,s=cabinet(1.4,1.3,.45,'graypaint',3,4,.04,'steel'); place(b,32.0,21.82,0,sol=s); b,s=chair('steel','fabric_red'); place(b,31.0,24.3,180,sol=s); b,s=plant(1.2,73); place(b,28.45,25.4,0,sol=s)
sign('netz',29.6,1.7,21.59,0,1.2,None,False); sign('aufsicht',27.91,2.45,23.4,-90,.7); place(lamp_table('steel'),31.15,23.45,0,.75); lamp(31.15,1.08,23.45,WARM,1.0,.07); tube(30.4,24.6,.45,True,y=3.25)

# ================= service corridor =================
for x_,y_,m_,r_ in((35.6,3.05,'rail',.08),(35.65,2.75,'steel',.06),(35.3,3.25,'black',.03),(35.75,2.45,'black',.025)): pipes([[(x_,y_,.3),(x_,y_,25.7)]],m_,r_)
for z in np.arange(1.0,26,2.4): Q(V,'zdark',(35.15,3.33,z),(35.85,3.37,z+.06),.004); 
for z,n in((5.2,0),(12.0,1),(17.4,2),(22.2,3)):
    if n==0: crate(35.45,z,.75,.8); crate(35.5,z+.8,.65,.55)
    elif n==1: b,s=cabinet(1.3,1.95,.42,'graypaint',3,1,.08,'steel'); place(b,35.65,z,-90,sol=s)
    elif n==2: barrel(35.52,z-.35); barrel(35.52,z+.3,'rust')
    else: b,s=crates(1.6,61); place(b,35.62,z,-90,sol=s)
crate(35.45,.55,.7,.7); cart(35.3,7.6,90,9) if False else None; crate(35.5,10.8,.6,.5,'box'); crate(34.05,13.0,.55,.7); crate(35.5,25.5,.6,.6,'box')
for z,on in((2.0,1),(7.0,0),(12.2,1),(17.0,0),(21.8,1),(25.0,0)): tube(34.8,z,.75,on,rot=1,y=3.2,L=1.1)
bulk(34.6,2.5,.22,'glow_green',(.25,1,.5),.35); sign('ausr',34.8,2.3,25.86,180,.9,None,True)
sign('nur',33.69,2.4,9.4,90,.7); sign('hoch',33.69,2.4,19.6,90,.7)
# dusty columns of dirt and paper in the corridor and tunnel
r=np.random.RandomState(9)
for _ in range(40):
    x,z=(r.uniform(1,27),r.uniform(.4,3.2)) if r.rand()<.6 else (r.uniform(33.9,35.6),r.uniform(1,25)); q=r.uniform(.03,.09); Q(V,['betonw','box','rust','fabric_grey'][r.randint(4)],(x-q,.008,z-q*.6),(x+q,.008+r.uniform(.004,.03),z+q*.6),.002)

# ================= more to see (second pass) =================
def clock(x,z,y=2.7,face_=0):
    b=B()
    for s_ in(-1,1):
        b.cyl('porcelain',(0,0,s_*.052),.26,.012,2,24); [b.box('black',(np.cos(a)*.22,np.sin(a)*.22,s_*.061),(.018,.018,.003),.001) for a in np.linspace(0,2*np.pi,13)[:-1]]
        b.box('black',(s_*.055,.035,s_*.063),(.14,.022,.003),.001); b.box('black',(0,.08,s_*.066),(.018,.19,.003),.001)
    b.cyl('black',(0,0,0),.29,.09,2,24); b.cyl('black',(0,.5,0),.014,.5,1,8); V.merge(b,T((x,y,z),(0,face_,0)))
clock(15.2,8.3,2.75,90); clock(11.6,20.6,2.75,90)
# kiosk: newspaper rack, magazines, posters, a safe
b=B(); Q(b,'zdark',(-.6,0,-.14),(.6,.1,.14),.01); [Q(b,'zdark',(s_*.6-.02,0,-.14),(s_*.6+.02,1.3,.14),.006) for s_ in(-1,1)]
for j in range(4):
    y=.2+.28*j; Q(b,'steel',(-.6,y,.06),(.6,y+.015,.14),.003)
    for i in range(4): x_=-.56+.29*i; quad_c=['white','fabric_cream','box','books','porcelain'][(i+j*3)%5]; Q(b,quad_c,(x_,y+.015,.05-.01*j),(x_+.24,y+.25,.075-.01*j),.002)
place(b,2.95,21.74,0,sol=[(-.62,0,-.15,.62,1.3,.15)])
sign('p0',4.05,1.75,21.59,0,.7); sign('p3',4.9,1.75,21.59,0,.7); crate(.45,22.0,.55,.45,'box'); crate(.45,22.0,.42,.35,'box',.45,False)
# pump room: tool trolley, hose reel, gauges, a second valve row
b=B(); [Q(b,'machine',(-.4,y,-.25),(.4,y+.04,.25),.006) for y in(.25,.55,.85)]; [Q(b,'steel',(sx*.38-.015,.08,sz*.23-.015),(sx*.38+.015,.95,sz*.23+.015),.003) for sx in(-1,1) for sz in(-1,1)]; [b.cyl('black',(sx*.36,.05,sz*.2),.05,.04,0,10) for sx in(-1,1) for sz in(-1,1)]; [Q(b,'steel',(-.3+.12*k,.89,-.15),(-.27+.12*k,.915,.12),.004) for k in range(5)]; Q(b,'bluegrey',(-.25,.29,-.15),(.2,.45,.15),.02); place(b,32.3,3.7,20,sol=[(-.42,0,-.28,.42,.95,.28)])
wheel(32.6,1.5,.16,.3,'rail'); b=B(); b.tube('black',[(np.cos(a)*(.22+.004*a/6),np.sin(a)*(.22+.004*a/6),.02*a/19) for a in np.linspace(0,19,49)],.022,6); V.merge(b,T((32.6,1.5,.19)))
for x in(28.9,29.5,30.1): V.cyl('porcelain',(x,1.6,6.29),.09,.04,2,16); V.cyl('black',(x,1.6,6.31),.1,.02,2,16); pipes([[(x,.55,6.24),(x,1.5,6.24)]],'rail',.022)
sign('nur',28.09,2.3,3.6,90,.8)
# workshop: drill press, bench stool, rail pieces on trestles, board of the plan
b=B(); Q(b,'greenpaint',(-.25,0,-.3),(.25,.06,.3),.01); b.cyl('steel',(0,.85,-.18),.045,1.6,1,12); Q(b,'greenpaint',(-.14,1.45,-.28),(.14,1.75,.18),.05,2); b.cyl('steel',(0,1.33,.1),.03,.24,1,10); Q(b,'black',(-.2,.95,-.1),(.2,.99,.22),.008); place(b,5.55,14.4,-90,sol=[(-.28,0,-.32,.28,1.75,.3)])
for x in(2.0,3.6): boxsol('wood',(x-.06,0,14.35),(x+.06,.6,14.95),.008)
for z in(14.5,14.8): Q(V,'rail',(1.3,.6,z-.04),(4.3,.72,z+.04),.008,1,.5)
solid((1.3,.55,14.42),(4.3,.75,14.88),'soft'); sign('netz',.095,1.75,16.4,90,.9,None,False) if False else None; sign('gleis',3.0,1.9,9.69,0,1.2,None,False)
# cleaning store, station office, switch room
for k in range(5): V.lathe(['white','bluegrey','machine','yellow','greenpaint'][k],[(0,0),(.06,0),(.065,.2),(.02,.25),(.02,.29),(0,.29)],(3.1+.13*k,.862,21.2),1,10)
crate(.45,17.45,.55,.5,'box')
for k in range(3): Q(V,['bluegrey','graypaint','black'][k],(28.12,1.3+.0*k,23.9+.45*k),(28.2,1.8,24.25+.45*k),.01)
boxsol('yellow',(28.1,0,17.15),(28.6,.5,17.6),.02) if False else None

# ceiling: beams over the columns, a ventilation duct, cable trays; advertising in the trains
def beam(x0,x1,z0,z1,d=.22,m='decke'): Q(V,m,(x0,H-d,z0),(x1,H-.001,z1),.012,1,.6)
for x in(9.4,13.4,17.4,21.4,25.4): beam(x-.14,x+.14,6.5,14.1)
beam(6.1,27.9,10.16,10.44,.16)
for x in np.arange(6.3,27.5,1.8): Q(V,'graypaint',(x,H-.5,6.65),(min(x+1.72,27.7),H-.22,7.15),.03,1,.9); Q(V,'black',(x+.5,H-.515,6.72),(x+1.1,H-.5,7.08),.003); Q(V,'zdark',(x+1.72,H-.51,6.64),(x+1.8,H-.21,7.16),.004); [V.cyl('black',(x+.1,H-.11,z),.008,.22,1,6) for z in(6.7,7.1)]
for z in(13.45,):
    Q(V,'zdark',(6.2,H-.3,z),(27.8,H-.28,z+.3),.003,1,1.2); pipes([[(6.2,H-.25,z+.1),(27.8,H-.25,z+.1)]],'black',.025); pipes([[(6.2,H-.25,z+.2),(27.8,H-.25,z+.2)]],'black',.018)
for x in(10.6,13.4): beam(x-.12,x+.12,17.15,25.85,.2)
beam(18-.12,18+.12,17.15,25.85,.2)
for c_,sg_,x0_,x1_,dd,dw in SIDES:
    for k,(a,b_) in enumerate(_spans(x0_,x1_,dd,dw)):
        if k%2: sign(['netz','ruhe','netz','kiosk'][(k//2)%4],(a+b_)/2,2.29,c_-sg_*.066,180 if sg_>0 else 0,.55 if k%4==1 else .9,None,False,False)
# tunnel: signal lamp, kilometre plates, a niche with a phone, loose things
for x in(5.0,12.0,19.0,26.0): Q(V,'white',(x-.14,1.95,.135),(x+.14,2.15,.15),.002); [Q(V,'black',(x-.1+.07*k,2.0,.15),(x-.06+.07*k,2.1,.153),.0005) for k in range(3)]
Q(V,'black',(27.75,1.5,.8),(27.9,2.3,1.05),.02); V.box('glow_red',(27.73,2.12,.925),(.02,.1,.1),.02); V.box('porcelain',(27.73,1.88,.925),(.02,.1,.1),.02); lamp(27.4,2.1,.925,(1,.1,.06),.15,.05)
Q(V,'yellow',(7.6,1.2,.135),(8.0,1.65,.25),.03,2); V.tube('black',[(7.7,1.3,.27),(7.72,1.05,.3),(7.9,1.1,.28),(7.9,1.4,.27)],.012,6)
