# PROTOTYPE - NOT FOR PRODUCTION
# One floor of an office tower, 14 storeys up: open-plan office around a core of lifts and stairs.
H=2.9; X1=30; Z1=22; YARD=False; TD=28; BARE=('wc','treppe')
XMATS={'terrazzo':('terrazzo',.4167,(.62,.62,.62),1,0),'city':('city',.0417,(1,1,1),1,0),'fibre':('fibre',.8333,(1,1,1),1,0),'carpet_blue':('carpet',1.2,(.24,.28,.34),1,0),'carpet_dark':('carpet',1.2,(.26,.25,.25),1,0),'screen_grey':('fabric',2.2,(.34,.38,.42),1,0),'screen_teal':('fabric',2.2,(.16,.34,.36),1,0)}; LUM={'city':1.6}
ROOMS={'grossraum':(0,13,30,22,'plaster_cream','carpet_blue','carpet','Großraumbüro'),'flur':(0,7,30,9,'plaster_grey','carpet_dark','carpet','Flur'),'chef':(0,0,7,7,'plaster_warm','parquet','wood','Chefbüro'),
 'konferenz':(7,0,16,7,'plaster_grey','carpet_blue','carpet','Konferenzraum'),'buero1':(16,0,21,7,'plaster_cream','carpet_blue','carpet','Büro 1'),'buero2':(21,0,26,7,'plaster_green','carpet_blue','carpet','Büro 2'),'server':(26,0,30,7,'plaster_grey','floor_paint','tile','Serverraum'),
 'kueche':(0,9,6,13,'plaster_cream','tile_floor','tile','Teeküche'),'treppe':(6,9,10,13,'concrete','concrete','tile','Treppenhaus'),'lobby':(10,9,18,13,'plaster_grey','terrazzo','tile','Aufzüge'),'wc':(18,9,23,13,'walltile','tile_floor','tile','Toiletten'),'archiv':(23,9,30,13,'plaster_grey','floor_paint','tile','Archiv')}
CEIL='fibre'
DOORS=[('d0','x',9,8.0,'treppe','flur',-1,-1),('d1','z',10,11.6,'treppe','lobby',1,-1),('d2','x',13,12.0,'lobby','grossraum',1,-1),('d3','x',13,3.0,'kueche','grossraum',1,1),('d4','x',9,3.4,'flur','kueche',1,-1),('d5','x',7,4.6,'chef','flur',-1,-1),
 ('d6','x',7,14.8,'konferenz','flur',-1,1),('d7','x',7,17.4,'buero1','flur',-1,-1),('d8','x',7,24.6,'buero2','flur',-1,1),('d9','x',7,28.0,'server','flur',-1,-1),('d10','x',9,20.4,'flur','wc',1,1),('d11','x',13,26.4,'archiv','grossraum',1,-1),('d12','x',9,28.8,'flur','archiv',1,1),('d13','z',21,4.8,'buero1','buero2',1,1)]
OPEN=[('x',9,14.6,2.4,2.4)]
WIN=[('x',22,s,3.2,.12,2.62) for s in(2.1,5.8,9.5,13.2,16.9,20.6,24.3,27.9)]+[('z',0,17.5,3.4,.12,2.62),('z',30,17.5,3.4,.12,2.62),('z',0,3.5,3.4,.12,2.62),('x',0,3.5,3.4,.12,2.62),('x',0,9.6,3.0,.12,2.62),('x',0,13.4,3.0,.12,2.62),('x',0,18.5,3.0,.5,2.62),('x',0,23.5,3.0,.5,2.62),('x',7,10.4,4.2,.25,2.5),('x',7,2.0,2.6,.25,2.5),('x',7,19.4,1.6,.9,2.5)]
#==
wall('x',7,0,30); wall('x',9,0,30); wall('x',13,0,30)
for c in(7,16,21,26): wall('z',c,0,7)
for c in(6,10,18,23): wall('z',c,9,13)
#==
def island(x,z,seed,m='screen_grey',n=2):
    """n pairs of desks back to back, a cloth screen between them"""
    r=np.random.RandomState(seed); b=B(); w=1.6*n; sol=[(-w/2,0,-.84,w/2,.74,-.04),(-w/2,0,.04,w/2,.74,.84),(-w/2,0,-.05,w/2,1.32,.05)]
    b.box(m,(0,.86,0),(w,.92,.05),.012,2,div=.4); b.box('steel',(0,1.325,0),(w+.02,.02,.06),.004)
    for i in range(n):
        cx=-w/2+.8+1.6*i
        for s in(-1,1):
            Q(b,'white',(cx-.79,.70,s*.44-.39),(cx+.79,.74,s*.44+.39),.006,2); 
            for e in(-.74,.74): Q(b,'steel',(cx+e-.02,0,s*.44-.34),(cx+e+.02,.7,s*.44+.34),.004)
            Q(b,'white',(cx+.32*s-.2,.08,s*.42-.28),(cx+.32*s+.2,.6,s*.42+.28),.01); [b.box('steel',(cx+.32*s,.2+.17*k,s*.705),(.16,.012,.01),.002) for k in range(3)]
            pc(b,cx-.1*s,s*.34,0 if s>0 else 180,r.rand()<.3)
            if r.rand()<.7: q=r.uniform(-.1,.1); Q(b,['fabric_cream','box','books'][r.randint(3)] if False else 'fabric_cream',(cx+.45*s-.12,.745,s*.5-.15+q),(cx+.45*s+.12,.745+r.uniform(.01,.07),s*.5+.15+q),.002)
            if r.rand()<.5: b.lathe('porcelain',[(0,0),(.035,0),(.04,.09),(.034,.09),(.03,.01),(0,.01)],(cx-.5*s,.74,s*.6),1,14)
            if r.rand()<.85: c,_=swivel(['fabric_grey','leather_black'][r.randint(2)]); X=cx+r.uniform(-.2,.2); Z=s*(1.12+r.uniform(0,.22)); b.merge(c,T((X,0,Z),(0,(180 if s>0 else 0)+r.uniform(-50,50),0))); sol.append((X-.22,0,Z-.22,X+.22,1.0,Z+.22))
    place(b,x,z,0,sol=sol)
# Großraumbüro: two rows of desk islands, columns, copier corner
for i,(x,z,m) in enumerate(((3.4,15.6,'screen_teal'),(9.2,15.6,'screen_grey'),(15.6,15.6,'screen_grey'),(21.6,15.6,'screen_teal'),(4.4,19.5,'screen_grey'),(10.6,19.5,'screen_teal'),(17.0,19.5,'screen_teal'),(23.2,19.5,'screen_grey'))): island(x,z,20+i,m)
for x in(7.2,13.4,20.0): V.box('plaster_cream',(x,H/2,17.5),(.46,H,.46),.02,2,div=.4); solid((x-.23,0,17.27),(x+.23,H,17.73))
b=B(); Q(b,'white',(-.35,0,-.32),(.35,.95,.32),.02,2); Q(b,'black',(-.36,.95,-.33),(.36,1.05,.3),.015,2); Q(b,'glow_tv',(.08,1.051,.1),(.3,1.056,.24),.001); Q(b,'black',(-.3,.3,.32),(.3,.34,.36),.004); place(b,27.6,13.5,0,sol=[(-.35,0,-.32,.35,1.05,.32)])
for x in(16.6,18.0,19.4): b,s=cabinet(1.35,1.15,.42,'white',2,1,.04,'steel'); place(b,x,13.32,0,sol=s)
b,s=sofa(2.0,'fabric_grey'); place(b,28.9,17.4,-90,sol=s); b,s=table(.9,.6,.42,'wood_light'); place(b,27.5,17.4,90,sol=s); b,s=plant(1.4,21); place(b,29.4,15.3,0,sol=s); b,s=plant(1.4,22); place(b,.6,21.4,0,sol=s); b,s=plant(1.2,23); place(b,.6,13.6,0,sol=s); b,s=plant(1.3,24); place(b,29.4,21.4,0,sol=s)
b,s=crates(1.4,9); place(b,22.2,13.34,0,sol=s); wallp(9.0,13.08,0,1.4,.9,2)
for x,on in((3.4,1),(9.2,0),(15.6,1),(21.6,1),(27.4,0)): panel(x,15.6,1.5,on)
for x,on in((4.4,0),(10.6,1),(17.0,0),(23.2,1),(28.2,1)): panel(x,19.5,1.5,on)
# Flur
for x,on in((2.5,1),(8,0),(14.6,1),(20.5,1),(26.5,0)): panel(x,8,1.1,on)
b,s=plant(1.1,31); place(b,.5,8.5,0,sol=s); wallp(12.6,8.91,180,.9,.6,1); wallp(17.2,8.91,180,.9,.6,3); b,s=cabinet(.7,1.0,.36,'white',1,2,.04,'steel'); place(b,22.6,7.28,0,sol=s)
# Aufzüge: three steel doors, a bench, a reception desk
for x in(15.2,16.6):
    V.box('steel',(x,1.06,12.9),(1.0,2.12,.04),.006,div=.5); V.box('black',(x,1.06,12.876),(.012,2.1,.01),.001); [V.box('metal',(x+k*.55,1.1,12.88),(.1,2.2,.1),.01,div=.5) for k in(-1,1)]; V.box('metal',(x,2.2,12.88),(1.2,.12,.1),.01,div=.5)
V.box('glow_warm',(15.9,1.15,12.9),(.05,.1,.02),.004); b=B(); Q(b,'wood',(-1.1,0,-.3),(1.1,1.1,-.22),.01,2); Q(b,'counter',(-1.15,1.1,-.36),(1.15,1.14,.0),.006,2); Q(b,'white',(-1.1,.7,-.22),(1.1,.74,.4),.006); [Q(b,'white',(s*1.08-.02,0,-.22),(s*1.08+.02,.7,.4),.004) for s in(-1,1)]; pc(b,.3,.1,180); place(b,17.0,10.6,-90,sol=[(-1.15,0,-.36,1.15,1.14,.4)])
b,s=plant(1.3,33); place(b,10.6,9.6,0,sol=s); panel(12.2,11,1.2); panel(15.8,11,1.2); wallp(10.09,10.2,90,.9,.7,0)
# Treppenhaus
for k in range(9): Q(V,'concrete',(8.9,.0+.17*k,12.75-.28*(k+1)),(9.9,.17*(k+1),12.75-.28*k),.006)
solid((8.9,0,10.2),(9.92,1.5,12.9)); V.tube('steel',[(8.88,.9,12.7),(8.88,2.3,10.3)],.022,8); [V.tube('steel',[(8.88,.17*k,12.6-.28*k),(8.88,.95+.17*k,12.6-.28*k)],.01,6) for k in range(1,9,2)]
V.box('yellow',(6.09,1.5,11.2),(.01,.5,.7),.001); panel(7.4,11.2,1.1)
# Teeküche
b=B(); c,_=cabinet(2.6,.88,.6,'white',4,1,.08,'steel'); b.merge(c); Q(b,'counter',(-1.31,.88,-.3),(1.31,.92,.32),.006,2); Q(b,'steel',(-.9,.918,-.2),(-.3,.926,.2),.003); b.tube('steel',[(-.6,.92,-.23),(-.6,1.2,-.23),(-.6,1.26,-.19),(-.6,1.27,-.12),(-.6,1.23,-.06)],.012,10); Q(b,'black',(.5,.92,-.2),(.85,1.3,.15),.02,2); place(b,.42,11.0,90,sol=[(-1.31,0,-.3,1.31,.92,.32)])
b,s=cabinet(.7,1.9,.65,'steel',1,2,.05,'steel'); place(b,.45,12.6,90,sol=s); b,s=table(.9,.9,.74,'white'); place(b,4.4,11.2,0,sol=s)
for x,z,r in((3.65,11.2,90),(5.15,11.2,-90),(4.4,11.95,180)): b,s=chair('steel','fabric_red'); place(b,x,z,r,sol=s)
V.box('glow_cool',(.5,1.62,11.0),(.05,.02,1.4),.004); V.box('white',(.27,1.95,11.0),(.34,.6,2.4),.006,div=.4); lamp(.55,1.55,10.7,COOL,.3,.05); lamp(.55,1.55,11.3,COOL,.3,.05); panel(3.4,11,1.2,False)
# Toiletten
for z in(9.9,11.0,12.1):
    if z<12: V.box('white',(21.9,1.05,z+.55),(1.9,1.9,.04),.004,div=.5); solid((20.95,0,z+.52),(22.92,2.0,z+.58))
    b=B(); b.lathe('porcelain',[(.11,0),(.1,.2),(.2,.38),(.205,.42),(0,.425)],(0,0,.05),1,20); Q(b,'porcelain',(-.2,.4,-.28),(.2,.8,-.12),.03,2); place(b,22.55,z,-90,sol=[(-.2,0,-.28,.2,.8,.26)])
b,s=cabinet(1.8,.82,.5,'white',2,1,.1,'steel'); Q(b,'counter',(-.92,.82,-.26),(.92,.86,.27),.005); place(b,18.4,11.4,90,sol=s); V.box('mirror',(18.1,1.6,11.4),(.015,.9,1.7),.003); panel(20.2,11,1.1)
# Archiv: rows of files
for z in(10.5,11.6): b,s=shelf(2.6,2.2,.36,int(z*10),'metal'); place(b,25.9,z,0,sol=s)
b,s=crates(2.0,14); place(b,29.65,11.0,-90,sol=s); b,s=cabinet(1.6,1.3,.5,'metal',4,4,.03,'steel'); place(b,24.0,12.6,180,sol=s); panel(27.7,11.1,1.0,rot=90)
# Chefbüro
place(rug(3.6,2.6),3.4,3.4); b=B(); Q(b,'wood',(-1.1,.72,-.45),(1.1,.77,.45),.01,2); Q(b,'wood',(-1.0,.05,-.4),(-.6,.72,.4),.008); Q(b,'wood',(.6,.05,-.4),(1.0,.72,.4),.008); Q(b,'wood',(-.6,.3,.3),(.6,.72,.33),.004); pc(b,-.45,-.05,180,True,.77); place(b,3.2,2.0,0,sol=[(-1.1,0,-.45,1.1,.77,.45)])
place(lamp_table(),4.05,1.95,0,.77); lamp(4.05,1.1,1.95,WARM,1.3,.07); b,s=swivel('leather_black'); place(b,3.2,1.05,10,sol=s); b,s=sofa(2.2,'leather'); place(b,6.35,3.4,-90,sol=s); b,s=table(1.1,.6,.4); place(b,5.2,3.4,90,sol=s); b,s=shelf(1.8,2.2,.36,91); place(b,6.0,.28,0,sol=s); b,s=cabinet(.7,.8,.6,'black',1,1,.03,'steel'); place(b,.5,6.4,90,sol=s); b,s=plant(1.4,41); place(b,.6,.6,0,sol=s); panel(3.4,4.6,1.2,False)
# Konferenzraum
b=B(); Q(b,'wood',(-2.3,.70,-.65),(2.3,.75,.65),.02,3); [Q(b,'steel',(x-.05,0,-.4),(x+.05,.7,.4),.01) for x in(-1.6,1.6)]; Q(b,'black',(-.15,.752,-.1),(.15,.80,.1),.03,2); place(b,11.3,3.4,0,sol=[(-2.3,0,-.65,2.3,.75,.65)])
for k in range(4):
    for s_ in(-1,1): b,s=swivel('leather_black'); place(b,9.5+1.2*k,3.4+s_*(1.05+.12*(k%2)),(180 if s_>0 else 0)+20*(k-1),sol=s)
V.box('black',(15.86,1.5,3.4),(.05,1.2,2.1),.01,div=.4); V.box('glow_tv',(15.83,1.5,3.4),(.004,1.12,2.0),.001,div=.3); lamp(15.6,1.5,3.0,TVC,1.0,.2); lamp(15.6,1.5,3.8,TVC,1.0,.2); panel(9.8,3.4,1.4,True); panel(12.9,3.4,1.4,False); b,s=cabinet(1.8,.75,.42,'wood',3); place(b,8.2,.35,0,sol=s); b,s=plant(1.2,43); place(b,7.6,6.4,0,sol=s)
# Büros
for x,sd in((18.5,1),(23.5,2)):
    b=B(); Q(b,'white',(-.8,.70,-.4),(.8,.74,.4),.006,2); [Q(b,'steel',(e-.02,0,-.34),(e+.02,.7,.34),.004) for e in(-.74,.74)]; pc(b,0,-.1,180,sd==1); place(b,x+(.7 if sd==1 else -.6),2.2,0,sol=[(-.8,0,-.4,.8,.74,.4)]); b,s=swivel(); place(b,x+(.7 if sd==1 else -.6),1.45,8,sol=s); b,s=shelf(1.3,2.1,.34,50+sd); place(b,x-1.7 if sd==1 else x+1.7,.3,0,sol=s); b,s=cabinet(.9,1.3,.45,'white',2,1,.04,'steel'); place(b,16.4 if sd==1 else 25.65,3.4,90 if sd==1 else -90,sol=s); b,s=plant(1.1,44+sd); place(b,x+2.0 if sd==1 else x-2.0,.55,0,sol=s)
place(lamp_table('steel'),19.8,2.3,0,.74); lamp(19.8,1.07,2.3,WARM,1.0,.07); panel(18.5,4.2,1.1,False); panel(23.5,3.6,1.2)
# Serverraum
for x in(27.0,28.2):
    for z in(1.0,2.0,3.9,4.9):
        b=B(); Q(b,'black',(-.3,0,-.48),(.3,2.0,.48),.008); r=np.random.RandomState(int(x*10+z*7))
        for k in range(14): b.box(['black','metal'][k%2],(0,.2+.125*k,.485),(.52,.09,.012),.002); b.box(['glow_cool','glow_warm','glow_tv'][r.randint(3)],(-.2+.04*r.randint(5),.2+.125*k,.493),(.012,.008,.003),.0005)
        place(b,x,z,90 if x<28 else -90,sol=[(-.3,0,-.48,.3,2.0,.48)])
panel(27.6,6.0,.9)
# the town outside
r=np.random.RandomState(12)
for k in range(30):
    a=k/30*2*np.pi+r.uniform(-.1,.1); d=r.uniform(46,78); w,l,h=r.uniform(9,20),r.uniform(9,18),r.uniform(22,74); x,z=15+np.cos(a)*d,11+np.sin(a)*d; V.box('city',(x,h/2-42,z),(w,h,l),.05)
