# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/villa.py in three parts: rooms, inner walls, furniture.
H=3.6
ROOMS={'halle':(0,6,14,16,'brick_in','concrete','tile','Lagerhalle'),'verladung':(14,9,22,16,'brick_in','floor_paint','tile','Verladung'),'gang':(0,4.4,14,6,'plaster_grey','tile_floor','tile','Gang'),
 'technik':(0,0,4.5,4.4,'plaster_grey','concrete','tile','Technikraum'),'umkleide':(4.5,0,9,4.4,'walltile','tile_floor','tile','Umkleide'),'kontor':(9,0,14,4.4,'plaster_green','carpet_floor','carpet','Kontor'),
 'chef':(14,0,22,5,'plaster_cream','parquet','wood','Chefbüro'),'werkstatt':(14,5,22,9,'plaster_grey','concrete','tile','Werkstatt')}
DOORS=[('d0','x',16,2.2,'aussen','halle',-1,-1),('d1','x',16,10.0,'aussen','halle',-1,1),('d2','z',14,13.0,'halle','verladung',1,1),('d3','x',6,3.0,'halle','gang',-1,-1),('d4','x',6,12.6,'halle','gang',-1,1),
 ('d5','x',4.4,2.2,'gang','technik',-1,-1),('d6','x',4.4,6.8,'gang','umkleide',-1,1),('d7','x',4.4,11.5,'gang','kontor',-1,-1),('d8','z',14,7.4,'halle','werkstatt',1,1),('d9','x',9,18.0,'verladung','werkstatt',-1,1),('d10','x',5,19.5,'werkstatt','chef',-1,-1),('d11','z',14,2.2,'kontor','chef',1,-1)]
WIN=[('x',16,5.9,2.6,2.0,2.9),('x',16,18.0,2.6,2.0,2.9),('z',0,11.0,3.0,2.0,2.9),('z',22,3.0,1.8,.8,2.4),('x',0,18.0,2.2,.8,2.4),('x',0,11.6,1.6,.9,2.4),('x',0,6.8,1.2,1.9,2.6),('z',22,7.0,1.4,1.9,2.6)]
#==
wall('x',4.4,0,14); wall('x',6,0,14); wall('x',5,14,22); wall('x',9,14,22); wall('z',14,0,16); wall('z',4.5,0,4.4); wall('z',9,0,4.4)
#==
def neon(x,z,I=.62,on=True,rot=0,m='glow_cool',col=COOL):
    s=(1.5,.05,.12) if not rot else (.12,.05,1.5); V.box(m if on else 'porcelain',(x,H-.36,z),s,.01,div=.3); V.box('white',(x,H-.32,z),(s[0]+.06,.04,s[2]+.06),.005,div=.3)
    for k in(-1,1): V.cyl('steel',(x+(k*.6 if not rot else 0),H-.15,z+(k*.6 if rot else 0)),.004,.3,1,6)
    if on:
        for k in(-.5,0,.5): lamp(x+(k if not rot else 0),H-.45,z+(k if rot else 0),col,I,.08)
def pallet(b,y=0):
    for z in(-.5,0,.5): Q(b,'crate',(-.6,y,z-.05),(.6,y+.1,z+.05),.004)
    for x in(-.52,-.26,0,.26,.52): Q(b,'crate',(x-.06,y+.1,-.55),(x+.06,y+.125,.55),.003)
def stack(seed,n=2,m='box'):
    b=B(); r=np.random.RandomState(seed); pallet(b); y=.125
    for j in range(n):
        for i in(-1,1):
            for k in(-1,1): h=.42; b.box([m,'box','fabric_grey'][r.randint(3)] if m=='box' else m,(i*.29,y+h/2,k*.27),(.54+r.uniform(-.04,.01),h-.005,.5),.012,div=.3,M=T((0,0,0),(0,r.uniform(-2,2),0)))
        y+=.42
    return b,[(-.6,0,-.55,.6,y,.55)]
def crate(s=.8,seed=0):
    b=B(); h=s/2; Q(b,'crate',(-h+.02,.02,-h+.02),(h-.02,s-.02,h-.02),.004)
    for x in(-1,1):
        for z in(-1,1): b.box('crate',(x*(h-.04),h,z*(h-.0)),(.08,s,.03),.005); b.box('crate',(x*(h-.0),h,z*(h-.04)),(.03,s,.08),.005)
        for y in(.04,s-.04): b.box('crate',(0,y,x*h),(s-.16,.08,.028),.005,div=.4); b.box('crate',(x*h,y,0),(.028,.08,s-.16),.005,div=.4)
    return b,[(-h,0,-h,h,s,h)]
def barrel(m='barrel'):
    b=B(); b.lathe(m,[(0,0),(.28,0),(.29,.02),(.285,.03),(.285,.28),(.297,.30),(.285,.32),(.285,.57),(.297,.59),(.285,.61),(.285,.85),(.29,.87),(.28,.88),(.27,.86),(0,.86)],n=26); b.cyl('steel',(.16,.865,0),.03,.02,1,10); return b,[(-.27,0,-.27,.27,.88,.27)]
def rack(w=2.6,seed=0,h=2.9):
    b=B(); r=np.random.RandomState(seed)
    for x in(-w/2,0,w/2):
        for z in(-.42,.42): Q(b,'barrel',(x-.04,0,z-.04),(x+.04,h,z+.04),.004)
    for y in(.95,1.9,2.8):
        for z in(-.42,.42): Q(b,'yellow',(-w/2,y-.05,z-.025),(w/2,y+.05,z+.025),.004)
        Q(b,'crate',(-w/2,y+.05,-.46),(w/2,y+.075,.46),.003)
    for y in(0,.975,1.925):
        for x in(-w/4,w/4):
            if r.rand()<.82: q=r.uniform(.45,.78); ww=r.uniform(.8,1.08); b.box(['box','box','fabric_grey','crate'][r.randint(4)],(x,y+q/2+.005,r.uniform(-.05,.05)),(ww,q,.72),.012,div=.35)
    return b,[(-w/2-.04,0,-.46,w/2+.04,h,.46)]
def put(f,x,z,rot=0): b,s=f; place(b,x,z,rot,sol=s)
# Lagerhalle: two rows of racks make three lanes
for i,(x,z) in enumerate(((3.9,13.2),(6.6,13.2),(3.9,9.6),(6.6,9.6))): put(rack(2.6,i+1),x,z)
put(stack(3,3),.75,14.2); put(stack(4,2),.75,8.0); put(stack(5,2),12.9,15.2,90); put(stack(6,3),11.0,8.2,8); put(crate(.9),9.6,11.4,12); put(crate(.7),10.45,11.9,-20); put(crate(1.0),12.9,10.0,4); put(crate(.8),8.2,6.75,0); put(barrel(),13.4,6.5); put(barrel('rust'),12.75,6.5); put(barrel(),.45,6.6); put(crate(.7),5.2,11.4,30)
b,_=crate(.6); place(b,12.95,9.95,28,1.0)
neon(2.0,12.8,.8,rot=90); neon(8.8,13.4,.8,rot=90); neon(5.2,8.0,.7); neon(11.8,8.0,.7,on=False); neon(12.0,12.8,.55,rot=90,on=False); neon(5.2,14.9,.5,on=False)
# Verladung: roller door on the east wall
for k in range(16): V.box('steel',(21.84,.1+.19*k,12.6),(.05,.182,4.2),.018,2,div=.5)
for z in(10.42,14.78): V.box('yellow',(21.8,1.55,z),(.14,3.1,.14),.01,div=.4)
solid((21.7,0,10.3),(22,3.2,14.9)); put(stack(8,3),19.6,15.1); put(stack(9,2),18.0,15.1,3); put(stack(10,3),20.4,9.8,0); put(crate(1.0),15.0,10.0,6); put(crate(.8),16.1,9.75,-9); put(barrel('rust'),14.6,15.4); put(barrel(),15.25,15.45); put(crate(.9),18.6,12.3,16)
b=B(); Q(b,'yellow',(-.55,.35,-1.1),(.55,1.05,.65),.06,3); Q(b,'black',(-.45,1.05,-1.05),(.45,1.25,-.35),.05,3); Q(b,'leather_black',(-.25,1.05,-.3),(.25,1.18,.2),.04,2); Q(b,'leather_black',(-.25,1.1,-.36),(.25,1.6,-.26),.04,2) # forklift
for x in(-.5,.5):
    for z in(-1.0,.6): b.tube('black',[(x,1.0,z),(x,2.15,z*.75)],.028,8)
    for z in(-.75,.45): b.cyl('rubber' if 'rubber' in MATS else 'black',(x*1.05,.27,z),.27,.2,0,22)
    Q(b,'steel',(x*.42-.05,.06,.8),(x*.42+.05,.1,1.9),.004); Q(b,'black',(x*.62-.05,.05,.68),(x*.62+.05,2.3,.8),.006)
Q(b,'black',(-.52,2.12,-.78),(.52,2.18,.5),.01); b.tube('black',[(0,1.05,.5),(0,1.35,.35)],.02,8); b.lathe('black',[(.13,0),(.15,.012),(.13,.024)],(0,1.35,.33),1,18); place(b,16.6,12.6,65,sol=[(-.6,0,-1.1,.6,1.3,.8)])
neon(18.0,11.4,.9,m='glow_warm',col=TUNG); neon(18.0,14.2,.5,on=False)
# Gang
for x in(3.6,): neon(x,5.2,.55)
neon(10.2,5.2,.5,on=False); wallp(5.4,4.49,0,.7,.5,2); b,s=cabinet(.8,1.1,.4,'metal',2,1,.04,'steel'); place(b,8.6,5.7,180,sol=s); put(crate(.5),.4,5.6,8); b,s=plant(.9,3); place(b,13.6,4.8,0,sol=s)
# Technik
b,s=cabinet(1.6,2.1,.5,'metal',3,1,.05,'steel'); place(b,1.2,.42,0,sol=s); b,s=cabinet(1.0,1.9,.45,'steel',2,1,.05,'black'); place(b,3.6,.4,0,sol=s); put(barrel('rust'),4.05,3.9)
for k in range(4): V.tube('steel',[(.12+.0*k,.0,1.4+.16*k),(.12,2.7,1.4+.16*k),(.5,3.2,1.4+.16*k),(4.3,3.2,1.4+.16*k)],.035,10)
V.lathe('rust',[(0,0),(.42,0),(.45,.05),(.45,1.75),(.3,1.95),(0,2.0)],(.62,0,3.4),1,26); solid((.2,0,3.0),(1.05,2,3.85)); neon(2.6,2.4,.42)
# Umkleide
for x in(5.35,6.75,8.15): b,s=cabinet(1.35,1.95,.48,'barrel',4,1,.08,'steel'); place(b,x,.4,0,sol=s)
b=B(); Q(b,'wood_light',(-1.2,.4,-.16),(1.2,.45,.16),.01,2)
for x in(-1,1): Q(b,'steel',(x-.03,0,-.13),(x+.03,.4,.13),.005)
place(b,6.7,2.2,0,sol=[(-1.2,0,-.16,1.2,.45,.16)]); neon(6.8,2.2,.5); b,s=cabinet(1.0,.82,.45,'white',2,1,.1,'steel'); place(b,8.7,3.0,-90,sol=s); V.box('mirror',(8.9,1.6,3.0),(.015,.8,.9),.003)
# Kontor
def desk(m='wood_light'):
    b,s=table(1.6,.8,.75,m); Q(b,'black',(-.3,.75,-.24),(.3,.77,-.06),.004); b.box('black',(0,1.05,-.2),(.58,.36,.03),.008); b.box('glow_tv',(0,1.05,-.183),(.54,.32,.002),.0005); b.cyl('black',(0,.81,-.2),.02,.12,1,8); Q(b,'black',(-.22,.75,.02),(.22,.77,.16),.004); return b,s
put(desk(),10.4,1.3,0); put(desk(),12.7,3.3,180); lamp(10.4,1.05,1.45,TVC,.3,.12)
for x,z,r in((10.4,2.0,180),(12.7,2.6,0)): b,s=chair('steel','fabric_grey'); place(b,x,z,r,sol=s)
for x in(9.7,10.6): b,s=cabinet(.55,1.4,.5,'metal',1,4,.03,'steel'); place(b,x-.3,4.02,180,sol=s)
b,s=shelf(1.3,2.1,.32,71,'metal'); place(b,13.1,.28,0,sol=s); place(lamp_table('steel'),13.2,3.2,0,.75); lamp(13.2,1.07,3.2,WARM,.9,.07)
# Chefbüro
place(rug(3.2,2.4),18.2,2.6); b=B(); Q(b,'wood',(-.95,.73,-.42),(.95,.78,.42),.01,2); Q(b,'leather',(-.7,.779,-.25),(.7,.783,.3),.001)
for x in(-.68,.68): c,_=cabinet(.45,.73,.74,'wood',1,3,.05); b.merge(c,T((x,0,0)))
place(b,19.6,1.8,0,sol=[(-.95,0,-.42,.95,.78,.42)]); place(lamp_table(),20.3,1.9,0,.78); lamp(20.3,1.11,1.9,WARM,1.3,.07); b,s=sofa(2.0,'leather'); place(b,14.7,3.9,90,sol=s) if False else place(b,16.6,4.45,180,sol=s); b,s=table(1.0,.55,.42); place(b,16.6,3.3,0,sol=s)
for x in(15.0,16.4): b,s=shelf(1.3,2.2,.34,int(x*10)); place(b,x,.3,0,sol=s)
b=B(); Q(b,'leather_black',(-.27,.44,-.27),(.27,.54,.27),.045,3); Q(b,'leather_black',(-.27,.56,-.32),(.27,1.2,-.22),.05,3); b.cyl('steel',(0,.27,0),.03,.34,1,12); b.lathe('black',[(0,.03),(.3,.03),(.28,.07),(0,.12)],n=5); place(b,19.6,.95,8,sol=[(-.28,0,-.28,.28,1.1,.28)])
b,s=cabinet(.8,1.0,.6,'black',1,1,.03,'steel'); place(b,21.6,4.5,-90,sol=s); b,s=plant(1.2,14); place(b,21.4,.6,0,sol=s); wallp(16.6,4.9,180,1.3,.85,0); wallp(21.88,1.3,-90,.6,.8,1); cl(17.6,2.6,TUNG,.7)
for s in(-1,1): V.merge(curtain(.5,2.4,seed=60+s),T((18+s*1.3,.03,.16)))
# Werkstatt
b,s=table(2.4,.75,.9,'wood_light',.08,.06); Q(b,'steel',(-.95,.9,-.2),(-.7,1.05,.05),.01); b.cyl('steel',(-.82,1.0,.15),.015,.26,2,10); r=np.random.RandomState(5)
for k in range(7): b.box(['steel','black','yellow','rust'][k%4],(-.4+.22*k,.925,r.uniform(-.2,.2)),(.16,.04,.05),.008,M=T((0,0,0)))
place(b,16.4,5.55,0,sol=s); V.box('crate',(16.4,1.75,5.1),(2.2,1.0,.02),.004,div=.4)
for k in range(9): V.box(['steel','black','rust'][k%3],(15.5+.23*k,1.75+.12*(k%2),5.13),(.04,.32,.02),.006)
b,s=shelf(1.4,2.1,.4,81,'metal',False); place(b,21.65,8.0,-90,sol=s); b,s=crates(1.3,8); place(b,21.6,6.4,-90,sol=s); put(barrel(),14.5,5.5); put(crate(.8),20.2,8.4,5); neon(17.6,7.2,.7)
