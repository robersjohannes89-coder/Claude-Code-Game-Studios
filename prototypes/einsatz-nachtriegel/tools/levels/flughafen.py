# PROTOTYPE - NOT FOR PRODUCTION
# Terminal of a regional airport at night: check-in hall, security lane, gate, and the staff side behind it.
H=4.4; X1=40; Z1=24; YARD=False; TD=22; BARE=(); CEIL='fibre'
XMATS={'board':('board',1,(1,1,1),1,0),'fibre':('fibre',.8333,(.9,.9,.9),1,0),'terrazzo':('terrazzo',.4167,(.8,.8,.8),1,0),'apron':('concrete',.25,(.22,.23,.25),1.2,0),'carpet_gate':('carpet',1.2,(.20,.26,.36),1,0),'seat':('leather',2,(.13,.15,.19),1,0),'signal':('paint',1,(.05,.16,.42),1,0),'plane':('paint',.4,(1.15,1.16,1.18),.5,0),'plane_red':('paint',.4,(.55,.08,.07),.5,0)}; LUM={'board':2.2}
ROOMS={'checkin':(0,12,20,24,'plaster_grey','terrazzo','tile','Abflughalle'),'sicher':(20,12,27,24,'plaster_grey','terrazzo','tile','Sicherheitskontrolle'),'gate':(27,9,40,24,'plaster_cream','carpet_gate','carpet','Gate B4'),'gang':(0,9.4,27,12,'plaster_cream','floor_paint','tile','Personalgang'),
 'gepaeck':(0,0,13,9.4,'brick_in','floor_paint','tile','Gepäckhalle'),'wache':(13,0,19,9.4,'plaster_grey','tile_floor','tile','Wache'),'zoll':(19,0,27,9.4,'plaster_cream','tile_floor','tile','Zoll'),'lounge':(27,0,40,9,'plaster_warm','parquet','wood','Lounge')}
DOORS=[('d0','x',12,3.0,'gang','checkin',1,-1),('d1','x',12,16.4,'gang','checkin',1,1),('d2','x',9.4,5.0,'gang','gepaeck',-1,-1),('d3','x',9.4,16.0,'gang','wache',-1,-1),('d4','x',9.4,22.6,'gang','zoll',-1,1),('d5','x',12,24.0,'gang','sicher',1,-1),('d6','z',27,10.7,'gang','gate',1,-1),('d7','x',9,36.4,'lounge','gate',1,1),('d8','z',13,6.6,'gepaeck','wache',1,1),('d9','z',19,3.0,'wache','zoll',1,-1),('d10','z',27,4.4,'zoll','lounge',1,-1)]
OPEN=[('z',20,18.6,5.0,3.0),('z',27,18.6,4.4,3.0)]
WIN=[('x',24,s,3.6,.15,3.7) for s in(2.4,6.6,10.8,15.0,29.6,33.7,37.7)]+[('z',40,s,3.6,.15,3.7) for s in(11.6,16.0,20.4)]+[('x',0,s,3.2,.4,3.2) for s in(29.6,33.6,37.4)]+[('x',9,30.6,4.0,.5,2.6),('x',0,16,1.8,1.3,2.4),('x',0,23,1.8,1.3,2.4),('x',9.4,20.6,1.4,1.0,2.2)]
#==
wall('x',12,0,27); wall('x',9.4,0,27); wall('x',9,27,40); wall('z',20,12,24); wall('z',27,0,24); wall('z',13,0,9.4); wall('z',19,0,9.4)
#==
def tube(x,z,I=.9,on=True,rot=0,y=None,m='glow_cool',col=COOL): # long light on two rods
    y=y or H-.7; s=(1.5,.05,.14) if not rot else (.14,.05,1.5); V.box(m if on else 'porcelain',(x,y,z),s,.01,div=.3); V.box('white',(x,y+.045,z),(s[0]+.06,.05,s[2]+.08),.006,div=.4); [V.cyl('steel',(x+(k*.6 if not rot else 0),(y+H)/2,z+(k*.6 if rot else 0)),.005,H-y,1,6) for k in(-1,1)]
    if on:
        for k in(-.5,0,.5): lamp(x+(k if not rot else 0),y-.1,z+(k if rot else 0),col,I*.6,.08)
def bench(n=4):
    b=B(); w=.6*n
    for i in range(n): x=-w/2+.3+.6*i; Q(b,'seat',(x-.27,.40,-.22),(x+.27,.46,.26),.02,2); Q(b,'seat',(x-.27,.48,-.30),(x+.27,.92,-.24),.02,2)
    for i in range(n+1): x=-w/2+.6*i; Q(b,'steel',(x-.02,.42,-.2),(x+.02,.64,.18),.005); Q(b,'steel',(x-.025,.62,-.2),(x+.025,.65,.2),.006)
    Q(b,'steel',(-w/2,.34,-.04),(w/2,.40,.04),.006); [Q(b,'steel',(x-.03,0,-.26),(x+.03,.36,.26),.006) for x in(-w/2+.4,w/2-.4)]; return b,[(-w/2,0,-.3,w/2,.92,.26)]
def case(seed):
    r=np.random.RandomState(seed); b=B(); w,h,d=r.uniform(.4,.52),r.uniform(.5,.75),r.uniform(.22,.3); m=['black','signal','fabric_red','steel','fabric_green','leather'][r.randint(6)]; Q(b,m,(-w/2,.05,-d/2),(w/2,h,d/2),.04,3); [Q(b,'black',(x-.01,h,-.02),(x+.01,h+.18,.0),.003) for x in(-.1,.1)]; Q(b,'black',(-.11,h+.17,-.02),(.11,h+.19,.0),.004); return b,[(-w/2,0,-d/2,w/2,h,d/2)]
def column(x,z,r=.3): V.lathe('steel',[(r,0),(r,.12),(r-.02,.13)],(x,0,z),1,28); V.lathe('plaster_cream',[(r-.02,.13),(r-.02,H)],(x,0,z),1,28); solid((x-r*.9,0,z-r*.9),(x+r*.9,H,z+r*.9))
def screen(x,y,z,face,w=3.2,h=1.6,I=.8): # departures board, readable from both far and near
    b=B(); Q(b,'black',(-w/2-.05,-h/2-.05,-.06),(w/2+.05,h/2+.05,.0),.01); b.add('board',[[-w/2,-h/2,.004],[w/2,-h/2,.004],[w/2,h/2,.004],[-w/2,h/2,.004]],[0,1,2,0,2,3],np.tile([0,0,1.],(4,1)),[[0,1],[1,1],[1,0],[0,0]]); V.merge(b,T((x,y,z),(0,face,0)))
def post(x,z): V.lathe('steel',[(.16,0),(.16,.02),(.03,.04),(.025,.9),(.035,.95),(0,.96)],(x,0,z),1,16); solid((x-.05,0,z-.05),(x+.05,.95,z+.05))
# Abflughalle: counters along the west side, belts behind them, queue lanes, seats, a kiosk
for i in range(5):
    z=14.0+1.95*i; b=B(); Q(b,'white',(-.8,0,-.3),(.8,1.1,-.22),.01,2); Q(b,'signal',(-.8,.0,-.31),(.8,.28,-.30),.002); Q(b,'counter',(-.85,1.1,-.38),(.85,1.14,.02),.008,2); Q(b,'white',(-.8,.70,-.22),(.8,.74,.4),.006); [Q(b,'white',(e-.02,0,-.22),(e+.02,.7,.4),.004) for e in(-.78,.78)]; pc(b,.25,.12,180,i in(1,3)); place(b,3.5,z,-90,sol=[(-.85,0,-.38,.85,1.14,.4)])
    b=B(); Q(b,'steel',(-.36,0,-.7),(.36,.32,.7),.01); Q(b,'black',(-.3,.32,-.7),(.3,.34,.7),.004); place(b,1.5,z,90,sol=[(-.36,0,-.7,.36,.34,.7)]) if i%2==0 else 0
    b,s=swivel('fabric_grey'); place(b,2.55,z+.2,90,sol=s); screen(3.5,2.55,z,90,1.2,.5) if i in(0,2,4) else V.box('signal',(3.5,2.55,z),(.05,.5,1.25),.01,div=.4)
V.box('steel',(3.45,2.9,17.9),(.08,.08,9.4),.01,div=.6); Q(V,'black',(.15,.0,12.9),(.7,.5,23.3),.02,2,.5); solid((.1,0,12.9),(.7,.5,23.3),'soft')
for i,z in enumerate((14.4,17.2,20.0)):
    for x in(6.2,7.7,9.2): post(x,z)
    for x in(6.95,8.45): V.box('signal',(x,.88,z),(1.42,.05,.006),.001,div=.4)
for x,z,rt in((13.2,15.2,0),(13.2,16.4,180),(16.8,15.2,0),(16.8,16.4,180),(13.0,20.6,0),(13.0,21.8,180),(16.6,20.6,0),(16.6,21.8,180)): b,s=bench(5 if x<16 else 4); place(b,x,z,rt,sol=s)
for x,z in((11.0,18.4),(17.9,18.4),(5.4,22.6)): column(x,z)
b=B(); Q(b,'signal',(-1.3,0,-.7),(1.3,1.05,.7),.02,2); Q(b,'counter',(-1.36,1.05,-.76),(1.36,1.1,.76),.01,2); [b.box('steel',(sx*1.25,1.75,sz*.65),(.05,1.3,.05),.006) for sx in(-1,1) for sz in(-1,1)]; Q(b,'signal',(-1.4,2.4,-.8),(1.4,2.75,.8),.02,2); Q(b,'black',(-.9,1.1,-.3),(-.3,1.6,.2),.02,2); [b.box(['fabric_red','yellow','fabric_green','white'][k%4],(.0+.22*k,1.2,0),(.18,.2,.3),.01) for k in range(5)]; place(b,9.0,13.4,0,sol=[(-1.36,0,-.76,1.36,1.1,.76)])
screen(11.8,3.05,12.12,0,4.2,2.0); lamp(11.8,2.9,12.9,TVC,1.2,.3); screen(19.88,3.6,21.9,-90,2.4,1.1)
for k,(x,z) in enumerate(((7.0,15.8),(8.3,18.4),(12.0,19.2),(15.2,18.1),(6.8,21.5),(18.9,13.2))): b,s=case(k+1); place(b,x,z,37*k,sol=s)
for x,z in((19.4,23.4),(.9,23.5),(11.6,23.5)): b,s=plant(1.6,int(x*7)); place(b,x,z,0,sol=s)
for x,z,on in((3.4,15.0,1),(3.4,20.6,0),(8.4,15.8,1),(8.4,21.0,1),(14.6,14.0,0),(14.6,18.4,1),(17.6,21.6,0),(12.2,22.6,1)): tube(x,z,1.7,on)
# Sicherheitskontrolle: two lanes with scanner, arch and tables
for z in(15.2,21.6):
    b=B(); Q(b,'white',(-.95,0,-.48),(.95,.55,.48),.02,2); Q(b,'steel',(-1.9,.55,-.36),(1.9,.62,.36),.008); Q(b,'white',(-.8,.62,-.5),(.8,1.45,.5),.04,3); Q(b,'black',(-.82,.64,-.34),(.82,1.08,.34),.004); [Q(b,'steel',(x-.03,0,-.3),(x+.03,.55,.3),.005) for x in(-1.75,1.75)]; Q(b,'black',(-.3,1.45,-.3),(.3,1.9,-.24),.01); Q(b,'glow_tv',(-.27,1.48,-.238),(.27,1.87,-.236),.001); [Q(b,'fabric_grey',(x-.2,.62,-.26),(x+.2,.74,.26),.02,2) for x in(-1.4,1.5)]; place(b,23.4,z,0,sol=[(-1.9,0,-.5,1.9,1.45,.5)])
for z in(17.4,19.7):
    for e in(-.48,.48): Q(V,'plane',(23.1,0,z+e-.05),(23.7,2.2,z+e+.05),.02,2); solid((23.1,0,z+e-.05),(23.7,2.2,z+e+.05))
    Q(V,'plane',(23.1,2.2,z-.53),(23.7,2.42,z+.53),.02,2); V.box('glow_cool',(23.08,2.31,z),(.01,.05,.3),.002)
b,s=table(1.6,.7,.8,'white'); place(b,25.9,14.0,90,sol=s); b,s=cabinet(1.2,1.0,.45,'white',2,1,.04,'steel'); place(b,20.5,13.4,90,sol=s); 
for z in(16.4,20.7): post(21.4,z); post(25.6,z)
tube(23.4,14.6,1.5); tube(23.4,18.6,1.5,False); tube(23.4,22.4,1.5)
# Gate: rows of seats, desk, column, board
for x in(30.4,34.0): 
    for z,rt in((13.0,0),(14.1,180),(17.0,0),(18.1,180),(21.0,0)): b,s=bench(5); place(b,x+(z>16)*.5,z,rt,sol=s)
b=B(); Q(b,'signal',(-1.2,0,-.3),(1.2,1.12,-.2),.01,2); Q(b,'counter',(-1.25,1.12,-.38),(1.25,1.16,.05),.008,2); Q(b,'white',(-1.2,.7,-.2),(1.2,.74,.35),.006); pc(b,-.5,.08,180); pc(b,.5,.08,180,False); place(b,38.3,13.6,-90,sol=[(-1.25,0,-.38,1.25,1.16,.35)]); screen(39.8,3.6,13.8,-90,2.4,1.0); lamp(39.4,3.4,13.8,TVC,.6,.2)
for x,z in((32.3,15.6),(32.3,20.0),(37.6,18.4)): column(x,z,.26)
for k,(x,z) in enumerate(((29.2,15.5),(33.5,19.4),(36.6,14.6),(31.5,22.4))): b,s=case(k+11); place(b,x,z,50*k,sol=s)
b,s=plant(1.5,51); place(b,39.3,23.3,0,sol=s); b,s=plant(1.5,52); place(b,27.6,23.3,0,sol=s); b=B(); Q(b,'black',(-.45,0,-.4),(.45,1.85,.38),.02,2); Q(b,'glow_warm',(-.36,.75,.38),(.2,1.7,.385),.002); place(b,27.6,13.4,90,sol=[(-.45,0,-.4,.45,1.85,.4)]); lamp(28.4,1.25,13.4,WARM,.9,.15)
for x,z,on in((30.6,11.2,1),(36.6,11.2,0),(30.6,16.2,0),(36.0,16.4,1),(30.8,21.6,1),(36.4,21.8,0)): tube(x,z,1.5,on)
# Personalgang
for x,on in((2.4,1),(8.6,0),(14.2,1),(20.2,0),(25.2,1)): tube(x,10.7,.8,on,y=3.0)
for x,rt in((9.6,0),(11.0,0),(19.4,0)): b,s=cabinet(1.3,1.95,.48,'barrel',4,1,.08,'steel'); place(b,x,9.78,rt,sol=s)
b,s=crates(1.4,71); place(b,12.8,11.62,180,sol=s)
b=B(); Q(b,'steel',(-.5,.18,-.9),(.5,.24,.9),.01); [b.cyl('black',(x,.09,z),.09,.05,0,14) for x in(-.4,.4) for z in(-.7,.7)]; b.tube('steel',[(-.48,.2,-.88),(-.48,1.05,-.95),(.48,1.05,-.95),(.48,.2,-.88)],.018,8); [Q(b,m,(x-.22,.24,z-.3),(x+.22,.24+h,z+.3),.03,2) for m,x,z,h in(('black',-.24,-.5,.5),('signal',.24,-.45,.62),('fabric_red',-.2,.3,.45))]; place(b,7.0,11.3,82,sol=[(-.5,0,-.95,.5,.9,.9)])
# Gepäckhalle: loop of belts, trolleys, stacked cases
for a,c in(((3.0,.0,2.6),(10.4,.55,3.5)),((3.0,.0,5.7),(10.4,.55,6.6)),((3.0,0,3.5),(3.9,.55,5.7)),((9.5,0,3.5),(10.4,.55,5.7))): Q(V,'steel',a,c,.02,2,.5); solid(a,c,'soft'); Q(V,'black',(a[0]+.08,.55,a[2]+.08),(c[0]-.08,.575,c[2]-.08),.004,1,.5)
r=np.random.RandomState(9)
for k in range(11): x,z=[(3.8+.62*k,3.05),(3.9+.8*(k-6),6.15)][k>5]; b,_=case(30+k); V.merge(b,T((x,.53,z),(0,r.uniform(-30,30),0))); solid((x-.22,.5,z-.2),(x+.22,1.15,z+.2),'soft')
for x,z,ro in((1.3,2.2,0),(1.3,6.8,4),(11.8,1.6,90)):
    b=B(); Q(b,'yellow',(-.7,.3,-1.0),(.7,.38,1.0),.01); [Q(b,'steel',(x_-.03,.38,z_-.03),(x_+.03,1.9,z_+.03),.004) for x_ in(-.67,.67) for z_ in(-.97,.97)]; Q(b,'fabric_grey',(-.72,1.9,-1.02),(.72,1.96,1.02),.02,2); [b.cyl('black',(x_,.17,z_),.17,.1,0,16) for x_ in(-.6,.6) for z_ in(-.7,.7)]
    for k in range(5): h=r.uniform(.3,.55); Q(b,['black','signal','fabric_red','leather','fabric_green'][k],(-.6+.62*(k%2),.38+(.5 if k>3 else 0),-.9+.62*(k//2)),(-.05+.62*(k%2),.38+h+(.5 if k>3 else 0),-.35+.62*(k//2)),.04,2)
    place(b,x,z,ro,sol=[(-.72,0,-1.02,.72,1.96,1.02)])
b,s=crates(1.8,81); place(b,7.4,.42,0,sol=s); b,s=crates(1.8,82); place(b,5.2,.42,0,sol=s); tube(4.4,1.5,1.0,False); tube(6.8,4.5,1.6,y=3.2); tube(11.6,6.0,1.1); tube(2.2,8.4,.9,False)
# Wache
for x,z,rt in((14.6,2.2,0),(17.2,2.2,0),(16.0,5.6,180)):
    b,s=table(1.6,.8,.74,'white'); pc(b,0,-.12,0,z<3); place(b,x,z,rt,sol=s); c,s=swivel('leather_black'); place(c,x,z+(.85 if rt==0 else -.85),180-rt,sol=s)
b,s=cabinet(2.4,2.0,.5,'barrel',4,1,.08,'steel'); place(b,18.65,6.8,-90,sol=s); b,s=shelf(1.4,2.1,.34,83); place(b,14.4,.3,0,sol=s); wallp(13.09,4.0,90,1.3,.9,3); tube(16,3.0,1.0,y=3.0); tube(16,7.0,1.0,False,y=3.0); place(lamp_table('steel'),16.6,5.6,0,.74); lamp(16.6,1.07,5.6,WARM,.9,.07)
# Zoll
b,s=table(2.6,1.0,.85,'steel',.06,.05); place(b,23.0,4.6,0,sol=s)
for k in range(2): b,_=case(90+k); V.merge(b,T((22.4+1.1*k,.83,4.6),(0,20*k,0)))
b,s=crates(2.0,91); place(b,26.62,7.6,-90,sol=s); b,s=crates(2.0,92); place(b,20.6,.42,0,sol=s); put_=[(24.4,1.0,95),(25.3,1.2,96),(19.8,7.0,97),(20.0,7.9,98)]
for x,z,sd in put_: b,s=case(sd); place(b,x,z,sd*7,sol=s)
b,s=cabinet(1.4,1.1,.45,'white',2,1,.04,'steel'); place(b,25.6,8.98,180,sol=s); tube(23,4.6,1.2,y=3.0); tube(21,8.2,.9,False,y=3.0)
# Lounge
for x,z,rt in((29.4,2.0,0),(29.4,5.2,180),(33.6,2.0,0),(33.6,5.2,180)): b,s=sofa(2.1,'leather' if x<31 else 'fabric_grey'); place(b,x,z,rt,sol=s)
for x in(29.4,33.6): b,s=table(1.2,.6,.42); place(b,x,3.6,0,sol=s); place(rug(3.0,3.4),x,3.6)
b=B(); Q(b,'wood',(-1.7,0,-.35),(1.7,1.08,.3),.012,2); Q(b,'counter',(-1.78,1.08,-.45),(1.78,1.13,.35),.008,2); [b.lathe('porcelain',[(0,0),(.035,0),(.04,.1),(.034,.1),(0,.01)],(-1.2+.3*k,1.13,.0),1,12) for k in range(4)]; Q(b,'black',(.7,1.13,-.2),(1.3,1.6,.25),.02,2); place(b,38.0,3.4,-90,sol=[(-1.78,0,-.45,1.78,1.13,.35)]); b,s=shelf(3.0,2.1,.34,99); place(b,39.7,3.4,-90,sol=s)
for z in(2.2,3.4,4.6): b=B(); b.cyl('leather_black',(0,.74,0),.18,.07,1,18,.02); b.cyl('steel',(0,.37,0),.025,.7,1,10); b.cyl('steel',(0,.01,0),.2,.02,1,18); place(b,36.8,z,0,sol=[(-.18,0,-.18,.18,.77,.18)])
b,s=lamp_floor(); place(b,31.5,1.0,0,sol=s); lamp(31.5,1.55,1.0,WARM,1.6,.1); b,s=lamp_floor(); place(b,35.6,.8,0,sol=s) ; lamp(35.6,1.55,.8,WARM,1.6,.1); b,s=lamp_floor(); place(b,27.7,7.6,0,sol=s); lamp(27.7,1.55,7.6,WARM,1.3,.1); b,s=plant(1.5,53); place(b,39.3,8.3,0,sol=s); b,s=plant(1.4,54); place(b,31.4,8.4,0,sol=s); V.box('glow_warm',(39.45,1.9,3.4),(.04,.03,2.4),.004); lamp(39.2,1.9,2.9,WARM,.8,.1); lamp(39.2,1.9,3.9,WARM,.8,.1)
# the apron outside: an aircraft, markings, blue taxi lights
V.box('apron',(20,-.9,60),(150,.1,70),.01,div=6); V.box('apron',(65,-.9,10),(48,.1,60),.01,div=6)
def two(b,m,P): b.add(m,P,[0,1,2,0,2,3],None); b.add(m,P,[0,2,1,0,3,2],None)
def aircraft(x,z,rot):
    b=B(); n=14; b.lathe('plane',[(.05,-13),(.7,-12.2),(1.3,-11),(1.7,-9),(1.8,-6),(1.8,6),(1.5,9),(.9,12),(.35,14)],(0,2.6,0),2,28)
    for s in(-1,1):
        two(b,'plane',[[s*1.5,1.9,-3.5],[s*13,2.8,1.8],[s*13,2.8,3.0],[s*1.5,1.9,1.6]]); two(b,'plane',[[s*.5,3.4,10.5],[s*5,3.7,13.2],[s*5,3.7,14.2],[s*.5,3.4,13.2]]); b.lathe('steel',[(.55,-1.4),(.75,-1.1),(.75,.6),(.4,1.5)],(s*4.6,1.4,-2.0),2,20); b.lathe('black',[(0,-1.3),(.62,-1.3)],(s*4.6,1.4,-2.0),2,20)
        for k in range(22): b.box('glow_warm' if k%5 else 'black',(s*1.76,3.0,-7+.62*k),(.05,.32,.22),.01)
        b.cyl('black',(s*2.4,-.45,.4),.42,.3,0,16); b.cyl('steel',(s*2.4,.6,.4),.08,2.0,1,8)
    two(b,'plane_red',[[0,4.2,9.2],[0,8.6,13.4],[0,8.6,15.0],[0,3.6,14.0]]); b.cyl('black',(0,-.55,-9.5),.3,.3,0,16); b.box('glow_tv',(0,3.3,-11.6),(1.5,.28,.3),.05); V.merge(b,T((x,0,z),(0,rot,0)))
aircraft(14,40,70); aircraft(57,16,8)
for k in range(12): V.box('glow_tv',(-8+6*k,-.7,33 if k%2 else 52),(.14,.2,.14),.02); V.box('yellow',(-8+6*k,-.84,45),(3.5,.02,.18),.002)
