# PROTOTYPE - NOT FOR PRODUCTION
# A ward on the ground floor of a hospital: waiting room, long corridor, patient rooms, theatre.
H=2.8; X1=28; Z1=20; YARD=False; TD=30; CEIL='fibre'; BARE=('op','labor')
XMATS={'fibre':('fibre',.8333,(1,1,1),1,0),'lino':('paint',.5,(.50,.62,.60),.75,0),'lino_grey':('paint',.5,(.62,.64,.64),.75,0),'mint':('plaster',.4,(.62,.74,.68),1,0),'scrub':('fabric',2.2,(.18,.42,.40),1,0),'sheet':('fabric',2.2,(1.3,1.32,1.34),1,0),'seat':('leather',2,(.12,.28,.32),1,0)}
ROOMS={'warte':(0,11.4,9,20,'plaster_cream','lino_grey','tile','Anmeldung'),'flur':(0,8.8,28,11.4,'mint','lino','tile','Stationsflur'),'zimmer1':(0,0,5.6,8.8,'plaster_cream','lino_grey','tile','Zimmer 1'),'zimmer2':(5.6,0,11.2,8.8,'plaster_blue','lino_grey','tile','Zimmer 2'),'op':(11.2,0,18.2,8.8,'walltile','tile_floor','tile','OP-Saal'),
 'schleuse':(18.2,0,22,8.8,'mint','tile_floor','tile','Schleuse'),'labor':(22,0,28,8.8,'plaster_grey','tile_floor','tile','Labor'),'station':(9,11.4,14.4,20,'plaster_cream','lino_grey','tile','Stationszimmer'),'roentgen':(14.4,11.4,20.6,20,'plaster_grey','lino_grey','tile','Röntgen'),'zimmer3':(20.6,11.4,28,20,'plaster_cream','lino_grey','tile','Zimmer 3')}
DOORS=[('d0','x',11.4,6.8,'warte','flur',-1,1),('d1','x',8.8,3.0,'flur','zimmer1',-1,-1),('d2','x',8.8,8.4,'flur','zimmer2',-1,1),('d3','x',8.8,20.0,'flur','schleuse',-1,-1),('d4','z',18.2,4.2,'op','schleuse',1,-1),('d5','x',8.8,25.0,'flur','labor',-1,1),('d6','x',11.4,13.4,'flur','station',1,1),('d7','x',11.4,17.6,'flur','roentgen',1,-1),('d8','x',11.4,24.4,'flur','zimmer3',1,1),('d9','z',9,17.6,'warte','station',1,1),('d10','z',22,6.6,'schleuse','labor',1,1),('d11','x',8.8,13.0,'flur','op',-1,-1),('d12','z',20.6,18.2,'roentgen','zimmer3',1,1)]
OPEN=[]
WIN=[('x',0,2.8,2.6,.8,2.4),('x',0,8.4,2.6,.8,2.4),('x',0,25,2.6,1.0,2.4),('x',20,2.4,2.8,.3,2.4),('x',20,6.4,2.8,.3,2.4),('x',20,11.8,2.2,.9,2.4),('x',20,24.4,3.4,.8,2.4),('z',28,15.6,2.6,.8,2.4),('z',28,4.4,2.6,1.0,2.4),('z',0,15.6,2.6,.8,2.4),('z',0,4.4,2.6,.8,2.4),('x',11.4,10.8,2.4,1.05,2.3),('x',8.8,15.6,2.2,1.1,2.2),('z',0,10.1,1.3,.5,2.3),('z',28,10.1,1.3,.5,2.3),('z',9,13.6,1.8,1.05,2.3)]
#==
wall('x',8.8,0,28); wall('x',11.4,0,28)
for c in(5.6,11.2,18.2,22): wall('z',c,0,8.8)
for c in(9,14.4,20.6): wall('z',c,11.4,20)
#==
def hbed(n=0,m='sheet'):
    b=B(); Q(b,'steel',(-.44,.36,-1.0),(.44,.44,1.0),.01); Q(b,'white',(-.47,.3,-1.06),(.47,1.05,-1.0),.02,2); Q(b,'white',(-.47,.3,1.0),(.47,.85,1.06),.02,2); Q(b,m,(-.42,.44,-.98),(.42,.62,.98),.05,3); b.box(m,(0,.68,-.72),(.62,.13,.38),.06,3,div=.2); Q(b,'fabric_cream' if n%2 else 'scrub',(-.45,.5,-.35),(.45,.67,1.0),.06,3,.2)
    for x in(-.4,.4):
        for z in(-.85,.85): b.cyl('black',(x,.07,z),.07,.04,0,14); b.cyl('steel',(x,.24,z),.018,.26,1,8)
        b.tube('steel',[(x*1.15,.6,-.5),(x*1.15,.86,-.45),(x*1.15,.86,.2),(x*1.15,.6,.25)],.012,8)
    return b,[(-.47,0,-1.06,.47,.75,1.06)]
def drip():
    b=B(); b.cyl('steel',(0,.95,0),.012,1.8,1,8); b.tube('steel',[(-.12,1.82,0),(0,1.86,0),(.12,1.82,0)],.006,6); b.box('sheet',(.12,1.66,0),(.1,.2,.03),.012,2); [b.tube('black',[(0,.06,0),(np.cos(a)*.24,.04,np.sin(a)*.24)],.012,6) for a in np.arange(5)*1.2566]; return b
def monitor():
    b=B(); b.cyl('steel',(0,.6,0),.02,1.1,1,8); b.cyl('black',(0,.02,0),.22,.04,1,16); b.box('white',(0,1.25,0),(.36,.3,.12),.02,2); b.box('glow_tv',(0,1.26,.062),(.3,.22,.002),.0005); return b
def cloth(x,z,w,rot): V.merge(curtain(w,1.9,'scrub',int(x*9+z)),T((x,.35,z),(0,rot,0))); V.tube('steel',[(x-(w/2 if rot==0 else 0),2.28,z-(w/2 if rot else 0)),(x+(w/2 if rot==0 else 0),2.28,z+(w/2 if rot else 0))],.012,8)
def seats(n):
    b=B(); w=.58*n
    for i in range(n): x=-w/2+.29+.58*i; Q(b,'seat',(x-.26,.42,-.22),(x+.26,.48,.24),.02,2); Q(b,'seat',(x-.26,.5,-.28),(x+.26,.9,-.23),.02,2)
    Q(b,'steel',(-w/2,.36,-.03),(w/2,.42,.03),.005); [Q(b,'steel',(x-.02,0,-.24),(x+.02,.38,.24),.005) for x in(-w/2+.3,w/2-.3)]; return b,[(-w/2,0,-.28,w/2,.9,.24)]
# Anmeldung
b=B(); Q(b,'white',(-1.6,0,-.3),(1.6,1.08,-.2),.012,2); Q(b,'wood_light',(-1.66,1.08,-.4),(1.66,1.13,.05),.01,2); Q(b,'white',(-1.6,.7,-.2),(1.6,.74,.45),.006); pc(b,-.7,.12,180); pc(b,.8,.12,180,False); place(b,7.2,14.9,-90,sol=[(-1.66,0,-.4,1.66,1.13,.45)]); b,s=swivel(); place(b,8.2,14.4,-80,sol=s)
for x,z,rt,n in((.5,14.2,90,3),(.5,17.4,90,4),(3.2,15.2,0,4),(3.2,16.3,180,4),(4.4,19.4,180,5)): b,s=seats(n); place(b,x,z,rt,sol=s)
b,s=table(.7,.7,.42,'wood_light'); place(b,1.6,19.2,0,sol=s); b,s=plant(1.4,61); place(b,8.4,19.3,0,sol=s); b,s=plant(1.2,62); place(b,.6,12.1,0,sol=s); b,s=cabinet(.8,1.85,.7,'black',1,1,.05,'steel'); place(b,3.4,11.9,0,sol=s); V.box('glow_warm',(3.4,1.2,12.252),(.55,.9,.004),.001); lamp(3.4,1.2,12.6,WARM,.8,.15); wallp(.14,19.0,90,.9,.7,1)
panel(3.0,14.2,1.2); panel(6.4,17.6,1.2,False); panel(2.6,18.2,1.1)
# Flur
for x,on in((2,1),(6.6,0),(11.2,1),(15.8,1),(20.4,0),(25.4,1)): panel(x,10.1,1.1,on)
for s in(-1,1): 
    for a,c in(((0.3,5.9),(7.6,11.7),(14.3,16.8),(18.3,23.6),(25.2,27.7)) if s>0 else ((.3,2.2),(3.8,7.6),(9.2,12.2),(13.8,19.2),(20.8,24.2),(25.8,27.7))): V.tube('wood_light',[(a,.9,10.1+s*1.16),(c,.9,10.1+s*1.16)],.022,8)
b,s=hbed(1); place(b,16.8,9.5,90,sol=s); b,s=cabinet(.6,.95,.45,'white',1,4,.1,'steel'); place(b,22.6,11.1,180,sol=s); V.merge(drip(),T((4.2,0,11.0))); b=B(); Q(b,'seat',(-.24,.44,-.22),(.24,.5,.22),.02,2); Q(b,'seat',(-.24,.5,-.26),(.24,.92,-.22),.02,2); [b.lathe('black',[(.26,-.015),(.29,0),(.26,.015)],(x,.29,-.05),0,22) for x in(-.3,.3)]; [b.cyl('steel',(x,.08,.35),.08,.03,0,12) for x in(-.22,.22)]; place(b,9.8,9.3,25,sol=[(-.3,0,-.3,.3,.92,.42)])
# Zimmer
for i,(x,z,rt) in enumerate(((1.2,2.6,90),(1.2,5.8,90),(6.8,2.6,90),(6.8,5.8,90),(26.8,13.6,-90),(26.8,17.4,-90),(21.8,14.6,90))):
    b,s=hbed(i); place(b,x,z,rt,sol=s); d=1 if rt==90 else -1; b,s=cabinet(.45,.8,.45,'white',1,3,.08,'steel'); place(b,x-d*.85,z+.85,rt,sol=s); V.merge(monitor() if i in(0,3,5) else drip(),T((x-d*.7,0,z-.8),(0,rt,0)))
cloth(1.7,4.2,2.4,0); cloth(7.3,4.2,2.4,0); cloth(26.3,15.6,2.6,0)
for x,z in((4.8,1.6),(10.4,1.6),(23.6,19.2)): b,s=chair('steel','scrub'); place(b,x,z,-60,sol=s)
for x,z,rt in((5.2,6.4,-90),(10.8,6.4,-90),(22.0,19.7,180)): b,s=cabinet(1.2,2.0,.5,'wood_light',2,1,.06,'steel'); place(b,x,z,rt,sol=s)
place(lamp_table('steel'),.35,3.45,0,.8); lamp(.4,1.13,3.45,WARM,1.0,.07); place(lamp_table('steel'),27.65,14.45,0,.8); lamp(27.6,1.13,14.45,WARM,1.0,.07); place(lamp_table('steel'),5.95,6.65,0,.8); lamp(6.0,1.13,6.65,WARM,1.0,.07)
panel(3.2,4.4,1.0,False); panel(8.6,4.4,1.0,False); panel(24.2,15.8,1.1,False); b,s=table(.8,.8,.74,'white'); place(b,24.0,17.6,0,sol=s)
# OP: table under the big lamp, trolleys, anaesthesia
b=B(); Q(b,'black',(-.3,.82,-1.0),(.3,.92,1.0),.03,3); Q(b,'scrub',(-.33,.91,-.55),(.33,.94,.95),.012,2); Q(b,'steel',(-.12,.1,-.2),(.12,.82,.2),.02,2); Q(b,'steel',(-.3,0,-.45),(.3,.1,.45),.03,2); place(b,14.7,4.4,90,sol=[(-.33,0,-1.0,.33,.94,1.0)])
for dx,dz in((-.45,0),(.5,.25)): V.lathe('white',[(0,.1),(.12,.09),(.36,.03),(.37,0)],(14.7+dx,2.05,4.4+dz),1,28); V.lathe('glow_cool',[(0,-.012),(.33,-.012),(.34,.0)],(14.7+dx,2.05,4.4+dz),1,28); V.tube('white',[(14.7,H,4.4),(14.7,2.5,4.4),(14.7+dx,2.45,4.4+dz),(14.7+dx,2.14,4.4+dz)],.03,10); lamp(14.7+dx,1.96,4.4+dz,COOL,1.7,.2)
for x,z,rt in((12.6,3.2,20),(16.9,5.6,-30)):
    b=B(); [Q(b,'steel',(-.35,y,-.22),(.35,y+.02,.22),.004) for y in(.3,.88)]; [b.cyl('steel',(sx*.33,.45,sz*.2),.012,.88,1,8) for sx in(-1,1) for sz in(-1,1)]; Q(b,'scrub',(-.3,.9,-.18),(.3,.912,.18),.003); [b.box('steel',(-.2+.08*k,.918,0),(.012,.008,.16),.001) for k in range(6)]; place(b,x,z,rt,sol=[(-.35,0,-.22,.35,.92,.22)])
b=B(); Q(b,'white',(-.32,.1,-.3),(.32,1.1,.3),.02,2); Q(b,'black',(-.28,1.1,-.25),(.28,1.5,-.15),.01); Q(b,'glow_tv',(-.25,1.13,-.148),(.25,1.47,-.146),.0005); [b.cyl('steel',(x,.55,-.38),.07,.9,1,14) for x in(-.18,.0,.18)]; place(b,12.6,5.8,120,sol=[(-.32,0,-.45,.32,1.5,.3)])
b,s=cabinet(2.6,2.0,.45,'white',4,1,.08,'steel'); place(b,14.6,.36,0,sol=s); b,s=cabinet(1.6,.9,.5,'steel',3,1,.08,'black'); place(b,17.8,1.4,-90,sol=s); panel(12.6,7.4,1.1,False); panel(16.8,2.4,1.0,False)
# Schleuse
b,s=cabinet(1.8,.86,.5,'steel',2,1,.1,'black'); b.lathe('steel',[(0,.87),(.2,.88),(.26,.99),(.24,.99),(.18,.89),(0,.885)],n=24); place(b,21.6,2.4,-90,sol=s); b,s=cabinet(2.0,2.0,.45,'white',4,1,.08,'steel'); place(b,20.0,.36,0,sol=s); b,s=seats(2); place(b,18.65,6.8,90,sol=s); panel(20.1,4.6,1.0)
# Labor
b=B(); c,_=cabinet(3.4,.88,.7,'white',5,1,.08,'steel'); b.merge(c); Q(b,'counter',(-1.72,.88,-.36),(1.72,.92,.37),.006,2); Q(b,'black',(-1.1,.92,-.2),(-.6,1.35,.2),.03,2); Q(b,'white',(.0,.92,-.25),(.7,1.25,.2),.03,2); Q(b,'glow_cool',(.45,1.1,.2),(.62,1.2,.203),.001); [b.cyl('porcelain',(1.0+.09*k,1.0,.05*(k%2)),.02,.16,1,10) for k in range(6)]; place(b,25.0,.42,0,sol=[(-1.72,0,-.36,1.72,1.35,.37)])
b=B(); Q(b,'white',(-1.4,.0,-.5),(1.4,.88,.5),.012,2); Q(b,'counter',(-1.45,.88,-.55),(1.45,.92,.55),.006,2); pc(b,-.8,0,0,True,.92); b.cyl('steel',(.3,1.05,0),.12,.26,1,18); b.box('black',(.9,1.08,0),(.18,.32,.24),.03,2); place(b,25.0,3.8,0,sol=[(-1.45,0,-.55,1.45,1.2,.55)])
b,s=cabinet(.8,1.95,.7,'steel',1,2,.05,'black'); place(b,27.5,7.6,-90,sol=s); b,s=shelf(1.6,2.0,.36,63,'metal'); place(b,22.4,3.0,90,sol=s); panel(25.0,2.4,1.1); panel(25.0,6.4,1.0,False)
# Stationszimmer
for x,z,rt in((10.0,14.0,90),(13.4,16.8,-90)): b,s=table(1.6,.75,.74,'white'); pc(b,0,-.1,0); place(b,x if x>11 else 11.4,z,0 if x<11 else -90,sol=s); c,s=swivel(); place(c,(11.4 if x<11 else 12.5),(z+.8 if x<11 else z),(180 if x<11 else 90),sol=s)
b,s=cabinet(1.8,2.0,.45,'white',3,1,.08,'steel'); place(b,14.05,13.6,-90,sol=s); b,s=table(1.0,.8,.74,'wood_light'); place(b,10.6,18.8,0,sol=s); b,s=chair('steel','fabric_red'); place(b,11.5,18.8,-90,sol=s); place(lamp_table('steel'),12.0,14.0,0,.74); lamp(12.0,1.07,14.0,WARM,1.1,.07); panel(11.6,16.4,1.1)
# Röntgen
b=B(); Q(b,'white',(-.4,0,-.5),(.4,.7,.5),.03,2); Q(b,'black',(-.4,.7,-1.1),(.4,.76,1.1),.02,2); place(b,17.6,16.6,0,sol=[(-.4,0,-1.1,.4,.76,1.1)]); b=B(); Q(b,'white',(-.12,0,-.12),(.12,2.4,.12),.02,2); Q(b,'white',(.0,1.6,-.1),(1.1,1.75,.1),.03,2); Q(b,'white',(.85,1.35,-.2),(1.25,1.62,.2),.05,3); Q(b,'black',(.95,1.28,-.1),(1.15,1.35,.1),.01); place(b,16.5,16.6,0,sol=[(-.12,0,-.12,.12,2.4,.12)])
V.box('metal',(15.6,1.05,13.2),(.08,2.1,1.6),.01,div=.4); solid((15.55,0,12.4),(15.65,2.1,14.0)); [V.box('glow_cool',(18.0+.6*k,1.6,19.84),(.5,.6,.02),.004) for k in range(3)]; [lamp(18.0+.6*k,1.6,19.55,COOL,.3,.1) for k in range(3)]; b,s=cabinet(1.4,.9,.45,'white',2,1,.08,'steel'); place(b,20.1,13.4,-90,sol=s); panel(17.4,14.2,.9,False)
# car park lights far off, black trees
r=np.random.RandomState(3)
V.box('concrete',(14,-.25,50),(120,.1,60),.01,div=6); V.box('ground',(14,-.25,-31),(120,.1,60),.01,div=6); V.box('ground',(61,-.25,10),(64,.1,60),.01,div=6); V.box('ground',(-33,-.25,10),(64,.1,60),.01,div=6)
for x,z in((-6,30),(8,33),(22,30),(36,34),(40,8),(-14,12)): V.cyl('black',(x,2.2,z),.05,5,1,8); V.box('glow_warm',(x,4.7,z),(.5,.1,.2),.02)
