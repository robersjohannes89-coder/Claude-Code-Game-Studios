# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/villa.py in three parts: rooms, inner walls, furniture.
H=2.9
ROOMS={ # x0,z0,x1,z1, wall, floor, step sound, name
 'hw':(0,11,4.5,16,'plaster_grey','tile_floor','tile','Hauswirtschaft'),'kueche':(4.5,11,10.5,16,'plaster_cream','tile_floor','tile','Küche'),
 'wohn':(10.5,11,22,16,'plaster_warm','parquet','wood','Wohnzimmer'),'flur':(0,8.6,15,11,'plaster_cream','parquet','wood','Flur'),
 'foyer':(15,6,22,11,'plaster_cream','marble','tile','Foyer'),'schlaf':(0,0,6,8.6,'plaster_blue','carpet_floor','carpet','Schlafzimmer'),
 'bad':(6,0,9.5,8.6,'walltile','tile_floor','tile','Bad'),'arbeit':(9.5,0,15,8.6,'plaster_green','parquet','wood','Arbeitszimmer'),'salon':(15,0,22,6,'plaster_red','parquet','wood','Salon')}
DOORS=[ # id, axis the wall runs along, wall coord, centre, from-room, to-room, swing sign (towards + side), hinge side
 ('d0','x',16,2.2,'aussen','hw',-1,-1),('d1','x',11,2.2,'hw','flur',-1,-1),('d2','z',4.5,13.6,'hw','kueche',1,-1),('d3','x',11,7.6,'kueche','flur',1,-1),
 ('d4','z',10.5,13.4,'kueche','wohn',1,1),('d5','x',11,18.4,'wohn','foyer',-1,1),('d6','x',8.6,3.0,'flur','schlaf',-1,1),('d7','x',8.6,7.7,'flur','bad',-1,-1),
 ('d8','x',8.6,12.0,'flur','arbeit',-1,1),('d9','z',15,9.8,'flur','foyer',1,1),('d10','x',6,18.4,'foyer','salon',-1,-1),('d11','z',15,3.6,'arbeit','salon',1,-1)]
WIN=[('x',16,7.4,1.6,1.0,2.2),('x',16,12.8,1.8,.5,2.35),('x',16,16.2,1.8,.5,2.35),('x',16,19.6,1.8,.5,2.35),('z',22,13.5,1.8,.5,2.35),('z',22,8.2,1.2,1.2,2.3),('z',22,3.0,1.8,.5,2.35),
 ('x',0,18.5,1.8,.8,2.3),('x',0,12.2,1.6,.9,2.3),('x',0,7.75,.8,1.4,2.2),('x',0,3.0,1.6,.9,2.3),('z',0,4.4,1.6,.9,2.3),('z',0,13.6,.8,1.3,2.2)]
#==
wall('x',11,0,22); wall('x',8.6,0,15); wall('x',6,15,22); wall('z',4.5,11,16); wall('z',10.5,11,16); wall('z',6,0,8.6); wall('z',9.5,0,8.6); wall('z',15,0,11)
#==
# Hauswirtschaft
place(*[*crates(1.7,1)][:1],.42,13.6,90,sol=crates()[1]); b,s=cabinet(.6,.86,.6,'white',1,1,knob='steel'); b.lathe('steel',[(.0,.01),(.15,.01),(.2,.03),(.2,0.0)][::-1],(0,.46,.3),2,24); b.cyl('black',(0,.46,.312),.14,.012,2,24); place(b,3.95,11.42+.02,0,sol=s); place(b,3.3,11.44,0,sol=s)
b,s=table(1.2,.6,.88,'wood_light'); place(b,3.95,15.0,90,sol=s); place(crates(1.2,5)[0],.36,11.75+.2,90,sol=crates(1.2,5)[1])
for x,z,q,c in((1.0,15.6,.36,'box'),(1.02,15.62,.26,'box')): V.box(c,(x,(.18 if q==.36 else .49),z),(q*1.3,q if q==.36 else .24,q),.008,div=.3)
solid((.76,0,15.4),(1.26,.6,15.82),'soft'); V.box('glow_cool',(2.3,H-.05,13.4),(1.2,.05,.12),.01,div=.3); V.box('white',(2.3,H-.015,13.4),(1.3,.03,.2),.005,div=.3)
for dx in(-.4,0,.4): lamp(2.3+dx,H-.12,13.4,COOL,.62,.08)
# Küche
def counter(w): 
    b,s=cabinet(w,.88,.6,'trim',max(1,int(w/.6)),1,.1,'steel'); Q(b,'counter',(-w/2-.01,.88,-.3),(w/2+.01,.92,.33),.006,2); return b,[(-w/2,0,-.3,w/2,.92,.32)]
b,s=counter(3.0); place(b,7.6,15.52,180,sol=s); Vsink=B(); Q(Vsink,'steel',(-.35,.918,-.2),(.35,.926,.2),.003); Q(Vsink,'black',(-.3,.925,-.16),(.3,.928,.16),.001); Vsink.tube('steel',[(0,.92,-.23),(0,1.2,-.23),(0,1.26,-.19),(0,1.27,-.12),(0,1.23,-.06)],.012,10); place(Vsink,7.4,15.52,180)
b,s=counter(1.8); place(b,9.6-.2+.3,11.44,0,sol=s); b,s=cabinet(1.8,.7,.34,'trim',3,1,0,'steel'); place(b,9.7,11.27,0,1.45); V.box('glow_warm',(9.7,1.435,11.3),(1.4,.02,.04),.004,div=.3)
for dx in(-.55,0,.55): lamp(9.7+dx,1.40,11.34,WARM,.34,.05)
b,s=cabinet(.75,1.95,.7,'steel',1,2,.05,'steel'); place(b,4.99,11.5,0,sol=s); b,s=counter(.9); Q(b,'black',(-.3,.92,-.26),(.3,.928,.26),.003); [b.cyl('gun',(x,.93,z),.08,.008,1,20) if False else b.cyl('black',(x,.932,z),.085,.008,1,20) for x in(-.15,.15) for z in(-.13,.13)]; place(b,5.0-.12,15.0,90,sol=s)
b,s=table(1.7,.9,.76,'wood_light'); place(b,7.6,13.3,0,sol=s)
for x,z,r in((7.1,14.0,180),(8.1,14.0,186),(7.1,12.6,0),(8.25,12.55,-14)): b,s=chair('wood_light','fabric_grey'); place(b,x,z,r,sol=s if r in(0,180) else [(-.24,0,-.24,.24,.95,.24)])
for x,z in((7.3,13.2),(7.95,13.45),(8.1,13.2)): V.lathe('porcelain',[(0,0),(.03,0),(.04,.09),(.035,.09),(.03,.01),(0,.01)],(x,.76,z),1,14)
V.lathe('porcelain',[(0,0),(.09,0),(.13,.018),(.125,.02),(.085,.006),(0,.006)],(7.55,.76,13.45),1,24); V.lathe('black',[(0,0),(.035,0),(.035,.17),(.013,.23),(.013,.3),(0,.3)],(7.62,.76,13.12),1,14)
cl(7.6,13.3,on=False)
# Wohnzimmer
place(rug(3.4,2.4),13.6,13.6); b,s=sofa(2.2); place(b,13.4,12.35,0,sol=s); b,s=sofa(.95); place(b,15.6,13.5,-90,sol=s); b,s=table(1.1,.6,.42); place(b,13.5,13.6,0,sol=s)
b,s=cabinet(2.0,.5,.42,'wood',3); place(b,13.4,15.6,180,sol=s); V.box('black',(13.4,.94,15.68),(1.5,.86,.05),.01,div=.4); V.box('glow_tv',(13.4,.94,15.652),(1.44,.8,.004),.001,div=.4); V.box('black',(13.4,.505,15.6),(.4,.02,.2),.004)
for dx in(-.4,.4): lamp(13.4+dx,.95,15.5,TVC,.8,.18)
b,s=lamp_floor(); place(b,11.1,11.65,0,sol=s); lamp(11.1,1.55,11.65,WARM,1.1,.1)
for x in(19.6,21.0): b,s=shelf(1.3,2.2,.34,int(x)); place(b,x,11.28,0,sol=s)
b,s=table(2.0,1.0,.76); place(b,19.4,13.7,0,sol=s)
for x,z,r in((18.9,14.45,180),(19.9,14.45,180),(18.9,12.95,0),(19.9,12.95,0),(20.7,13.7,-90)): b,s=chair(); place(b,x,z,r,sol=s)
b=B(); b.lathe('porcelain',[(0,0),(.05,0),(.09,.08),(.05,.2),(.035,.24),(.045,.26)],n=18); place(b,19.4,13.7,0,.76); b,s=plant(1.1,3); place(b,17.75,15.45,0,sol=s); b,s=plant(1.2,4); place(b,21.4,15.4,0,sol=s)
cl(19.4,13.7,TUNG,.55); wallp(15.4,11.08,0,1.2,.8,0); wallp(10.58,15.0,90,.8,.6,1)
for x in(12.8,16.2,19.6):
    for s in(-1,1): V.merge(curtain(.5,2.45,seed=int(x)+s),T((x+s*1.12,.03,15.84),(0,180,0)))
    V.cyl('brass',(x,2.52,15.78),.012,2.9,0,10)
# Flur
place(rug(6.5,1.1),7.5,9.8); b,s=table(1.0,.34,.8); place(b,5.4,10.72,0,sol=s); place(lamp_table(),5.4,10.72,0,.8); lamp(5.4,1.12,10.72,WARM,.85,.07); wallp(5.4,10.91,180,.7,.5,2,1.75); wallp(9.8,8.69,0,1.1,.7,3); wallp(5.0,8.69,0,.6,.8,1)
b,s=plant(1.,5); place(b,.4,10.6,0,sol=s); b,s=shelf(1.1,1.0,.3,31); place(b,12.6,10.75,180,sol=s); wallp(.08,9.8,90,.7,.9,0)
for x in(3,11.5): cl(x,9.8,on=False)
# Foyer
place(rug(2.6,2.6),18.5,8.5); b,s=table(1.3,.38,.82); place(b,21.6,9.9,90,sol=s); b,s=plant(1.3,7); place(b,15.5,6.5,0,sol=s); b,s=plant(1.3,8); place(b,21.4,6.55,0,sol=s); place(lamp_table(),21.6,9.9,0,.82); lamp(21.55,1.14,9.9,WARM,.8,.07)
b=B(); b.cyl('brass',(0,-.25,0),.01,.5,1,8); b.lathe('brass',[(0,-.62),(.05,-.6),(.03,-.5),(0,-.48)],n=14)
for k in range(6): a=k*np.pi/3; d=np.array([np.cos(a),0,np.sin(a)]); b.tube('brass',[d*.03+[0,-.55,0],d*.2+[0,-.62,0],d*.34+[0,-.56,0],d*.36+[0,-.49,0]],.008,6); b.cyl('glow_warm',d*.36+np.array([0,-.44,0]),.014,.08,1,8)
V.merge(b,T((18.5,H,8.5))); lamp(18.5,H-.45,8.5,TUNG,1.35,.3); wallp(17.0,6.09,0,.9,1.1,3,1.6); wallp(20.6,10.91,180,1.2,.8,2); b,s=sofa(1.5,'leather'); place(b,16.6,10.4,180,sol=s)
for x in(15.45,21.55): V.lathe('trim',[(.17,0),(.17,.08),(.12,.12),(.115,2.62),(.16,2.68),(.18,H)],(x,0,8.5+(0 if x>20 else -1.0)),1,24); solid((x-.14,0,8.36+(0 if x>20 else -1.0)),(x+.14,H,8.64+(0 if x>20 else -1.0)))
# front door leaf (locked, never opens)
b=B(); Q(b,'wood',(-.7,0,0),(.7,2.3,.05),.01); [Q(b,'wood',(x,y,.05),(x+.5,y+.9,.07),.02,2) for x in(-.6,.1) for y in(.15,1.2)]; b.cyl('brass',(.08,1.05,.09),.03,.05,2,16); V.merge(b,T((21.87-.02,0,7.0),(0,-90,0)))
# Schlafzimmer
def bed():
    b=B(); Q(b,'wood',(-.85,.1,-1.05),(.85,.32,1.05),.02,2); Q(b,'wood',(-.9,0,-1.12),(.9,1.15,-1.04),.02,2); Q(b,'fabric_cream',(-.8,.3,-1.0),(.8,.55,1.0),.05,3); Q(b,'fabric_grey',(-.86,.32,-.35),(.86,.6,1.05),.06,3,.18)
    for x in(-.4,.4): b.box('fabric_cream',(x,.63,-.72),(.68,.16,.42),.075,3,div=.18)
    return b,[(-.9,0,-1.12,.9,.62,1.05)]
b,s=bed(); place(b,1.35,2.2,90,sol=s)
for z in(.85,3.6): b,s=cabinet(.45,.5,.4,'wood',1,2); place(b,.42,z,90,sol=s)
place(lamp_table(),.4,3.6,0,.5); lamp(.4,.83,3.6,WARM,1.0,.07); b,s=cabinet(2.0,2.2,.6,'wood',4); place(b,5.55,2.2,-90,sol=s); place(rug(2.2,1.6),3.6,5.4); b,s=cabinet(1.2,.8,.45,'wood',2,3); place(b,5.6,6.0,-90,sol=s); V.box('mirror',(5.9,1.5,6.0),(.02,.9,.7),.004); wallp(.14,6.6,90,1.0,.7,1); b,s=sofa(.95,'fabric_red'); place(b,.75,7.7,135,sol=[(-.4,0,-.4,.4,.8,.4)]); cl(3,4.4,on=False)
for s in(-1,1): V.merge(curtain(.45,2.4,seed=20+s),T((3+s*1.0,.03,.16))); V.merge(curtain(.45,2.4,seed=24+s),T((.16,.03,4.4+s*1.0),(0,90,0)))
# Bad
b=B(); Q(b,'porcelain',(-.85,0,-.38),(.85,.56,.38),.06,3); Q(b,'black',(-.72,.555,-.27),(.72,.563,.27),.001) ; b.tube('steel',[(-.7,.56,0),(-.7,.72,0),(-.62,.75,0),(-.56,.7,0)],.014,8); place(b,7.75,.65,0,sol=[(-.85,0,-.38,.85,.56,.38)])
b,s=cabinet(1.3,.82,.5,'white',2,1,.1,'steel'); Q(b,'counter',(-.66,.82,-.26),(.66,.86,.27),.005); b.lathe('porcelain',[(.0,.86),(.13,.865),(.2,.98),(.185,.98),(.12,.885),(0,.88)],(0,0,0),1,24); place(b,9.12,4.4,-90,sol=s); V.box('mirror',(9.4,1.6,4.4),(.015,.9,1.2),.003)
b=B(); b.lathe('porcelain',[(.11,0),(.1,.2),(.2,.38),(.205,.42),(0,.425)],(0,0,.05),1,20); Q(b,'porcelain',(-.2,.4,-.28),(.2,.8,-.12),.03,2); place(b,6.42,3.2,90,sol=[(-.2,0,-.28,.2,.8,.26)]); b,s=cabinet(.7,1.7,.4,'white',1,3,.06,'steel'); place(b,6.32,6.4,90,sol=s); cl(7.75,4.4,COOL,.35,m='glow_cool')
# Arbeitszimmer
b=B(); Q(b,'wood',(-.95,.73,-.42),(.95,.78,.42),.01,2); Q(b,'leather',(-.7,.779,-.25),(.7,.783,.3),.001)
for x in(-.68,.68): c,_=cabinet(.45,.73,.74,'wood',1,3,.05); b.merge(c,T((x,0,0)))
Q(b,'wood',(-.46,.2,.3),(.46,.73,.33),.004); place(b,12.0,2.6,0,sol=[(-.95,0,-.42,.95,.78,.42)]); place(lamp_table(g='glow_warm'),11.3,2.75,0,.78); lamp(11.3,1.11,2.75,WARM,1.25,.07)
b=B(); Q(b,'leather_black',(-.27,.44,-.27),(.27,.54,.27),.045,3); Q(b,'leather_black',(-.27,.56,-.32),(.27,1.2,-.22),.05,3); b.cyl('steel',(0,.27,0),.03,.34,1,12)
for k in range(5): a=k*1.2566; b.tube('black',[(0,.1,0),(np.cos(a)*.3,.05,np.sin(a)*.3)],.018,8)
for s in(-1,1): Q(b,'black',(s*.3-.025,.68,-.2),(s*.3+.025,.71,.15),.01); Q(b,'black',(s*.3-.015,.48,-.05),(s*.3+.015,.68,0),.005)
place(b,12.1,1.5,20,sol=[(-.28,0,-.28,.28,1.1,.28)])
for z in(1.2,2.5,3.8): b,s=shelf(1.28,2.3,.34,int(z*10)); place(b,9.78,z,90,sol=s)
place(rug(3.0,2.2),12.2,4.6); b,s=sofa(2.0,'leather'); place(b,14.45,6.6,-90,sol=s); b,s=cabinet(.5,1.35,.6,'metal',1,4,.03,'steel'); place(b,14.6,.55,0,sol=s); b,s=cabinet(.8,.9,.6,'black',1,1,.03,'steel'); place(b,10.1,7.9,90,sol=s); wallp(14.9,5.4+1.2,-90,1.3,.85,0); b,s=plant(1.,11); place(b,10.0,.55,0,sol=s); cl(12.2,4.6,on=False)
for s in(-1,1): V.merge(curtain(.45,2.4,seed=30+s),T((12.2+s*1.0,.03,.16)))
# Salon
b=B(); Q(b,'concrete',(-.95,0,-.2),(-.55,1.15,.28),.02); Q(b,'concrete',(.55,0,-.2),(.95,1.15,.28),.02); Q(b,'concrete',(-.95,.85,-.2),(.95,1.15,.28),.02); Q(b,'wood',(-1.1,1.15,-.2),(1.1,1.22,.36),.012,2); Q(b,'black',(-.55,0,-.2),(.55,.85,-.17),.002); Q(b,'concrete',(-1.05,0,.28),(1.05,.05,.7),.01); Q(b,'brick',(-.7,1.22,-.2),(.7,H,.1),.01)
for k in range(3): b.cyl('wood',(0,.09+.05*(k==2),-.02+.1*k-.1*(k==2)),.045,.62,0,10)
r=np.random.RandomState(2)
for k in range(9): b.lathe('fire',[(0,0),(.035,.04),(.028,.1),(0,.2+.12*r.rand())],(r.uniform(-.26,.26),.1,r.uniform(-.06,.1)),1,7)
place(b,21.62,.9+.2,-90,sol=[(-.95,0,-.22,.95,1.2,.45,'wall')]); lamp(21.3,.35,1.1,(1,.38,.10),1.9,.22); lamp(21.05,.3,1.1,(1,.38,.10),.6,.2)
place(rug(3.2,2.6),18.7,2.8); b,s=sofa(.95,'leather'); place(b,19.8,2.9,200+90,sol=[(-.42,0,-.42,.42,.8,.42)]); b,s=sofa(2.1,'leather'); place(b,16.0,1.6,90,sol=s); b,s=table(1.2,.7,.45); place(b,17.6,1.6,90,sol=s); b,s=shelf(1.4,2.3,.34,61); place(b,15.8+.25,5.72,180,sol=s); b,s=shelf(1.4,2.3,.34,62); place(b,20.9,5.72,180,sol=s); b,s=cabinet(1.4,.95,.45,'wood',2); place(b,16.3,.42,0,sol=s); wallp(15.09,1.6,90,1.1,.75,2); b,s=lamp_floor(); place(b,21.5,4.8,0,sol=s); lamp(21.5,1.55,4.8,WARM,.55,.1)
for s in(-1,1): V.merge(curtain(.5,2.4,'fabric_red',40+s),T((18.5+s*1.12,.03,.16))); V.merge(curtain(.5,2.4,'fabric_red',44+s),T((21.84,.03,3.0+s*1.12),(0,-90,0)))
