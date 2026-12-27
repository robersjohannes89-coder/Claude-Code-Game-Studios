# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/stadt.py: an invented quarter with a bar, a gambling hall, a garage, a boarding house, a warehouse and the patron's club.
MATS.update({'strasse':('asphalt',.3,(.50,.50,.52),.85,0),'gehweg':('stone',.5,(.62,.62,.62),.9,0),'hof':('concrete',.4,(.52,.51,.49),.95,0),'strich':('paint',1,(.62,.62,.58),1,0),'dunkel':('polymer',1,(.025,.03,.04),.25,.5),'scheibe':('polymer',1,(.02,.03,.04),.2,.6),
 'sims':('plaster',.5,(.50,.47,.42),1,0),'dach':('roof',.45,(.4,.4,.42),1,0),'sockel':('stone',.45,(.5,.5,.5),1,0),'rollo':('sheet',.5,(.50,.52,.54),1,.2),'rollo_gruen':('sheet',.5,(.22,.32,.27),1,.2),'lack_grau':('paint',.5,(.20,.21,.23),.35,.2),'lack_rot':('paint',.5,(.30,.035,.03),.35,.2),'lack_schwarz':('paint',.5,(.03,.03,.035),.3,.3),'lack_blau':('paint',.5,(.05,.09,.17),.35,.2),'lack_weiss':('paint',.5,(.72,.72,.70),.4,.1),
 'gruen':('sheet',.6,(.14,.26,.18),1,.1),'ruecklicht':('paint',1,(.28,.02,.02),.4,0),'glow_strasse':('paint',1,(1,.72,.42),1,0),'glow_rot':('paint',1,(1,.13,.09),1,0),'glow_blau':('paint',1,(.16,.42,1),1,0),'glow_gruen':('paint',1,(.18,1,.45),1,0),'fenster':('paint',1,(1,.66,.34),1,0),'vorhang':('fabric',1.6,(.62,.42,.26),1,0),
 'putz_ocker':('plaster',.4,(.62,.50,.34),1,0),'putz_grau':('plaster',.4,(.50,.51,.51),1,0),'putz_rot':('plaster',.4,(.44,.25,.20),1,0),'putz_gruen':('plaster',.4,(.36,.42,.36),1,0),'ziegel_dunkel':('brick',.9,(.62,.56,.54),1,0),'filz':('fabric',2,(.05,.26,.13),1,0),'filz_rot':('fabric',2,(.34,.05,.05),1,0),'terrazzo':('terrazzo',.42,(.7,.68,.64),1,0),'lino':('lino',.5,(.55,.50,.42),.8,0),'teppich_rot':('carpet',1.2,(.36,.09,.08),1,0),'tapete':('plaster',.4,(.42,.13,.12),1,0),'laken':('fabric',2.2,(1.1,1.08,1.0),1,0)})
GLOW.update({'glow_strasse':3.2,'glow_rot':2.8,'glow_blau':2.6,'glow_gruen':2.2,'fenster':.8,'vorhang':.10})
# ---------- houses with rooms ----------
house({'bar_saal':(25,78,35,88,'tapete','parquet','wood','Schankraum'),'bar_kueche':(20,78,25,83,'walltile','tile_floor','tile','Barküche'),'bar_lager':(20,83,25,88,'plaster_grey','concrete','tile','Getränkelager'),'bar_hinter':(20,88,28,92,'plaster_green','parquet','wood','Hinterzimmer'),'bar_wc':(28,88,35,92,'walltile','tile_floor','tile','Toiletten')},
 [('b0','z',35,81.4,'aussen','bar_saal',-1,1),('b1','z',25,80.4,'bar_saal','bar_kueche',-1,1),('b2','x',83,21.6,'bar_kueche','bar_lager',1,-1),('b3','z',25,86.4,'bar_saal','bar_lager',-1,-1),('b4','x',88,26.6,'bar_saal','bar_hinter',1,1),('b5','x',88,31.6,'bar_saal','bar_wc',1,-1),('b6','z',20,80.4,'aussen','bar_kueche',1,-1),('b7','z',20,90.2,'aussen','bar_hinter',1,1)],
 [('z',35,85.2,2.6,.9,2.4)],[],12.2,'putz_rot',11)
house({'sp_saal':(45,78,55,86,'plaster_blue','teppich_rot','carpet','Spielsaal'),'sp_hinter':(55,78,61,84,'plaster_red','teppich_rot','carpet','Kartenzimmer'),'sp_buero':(55,84,61,92,'plaster_cream','parquet','wood','Büro'),'sp_lager':(45,86,50,92,'plaster_grey','concrete','tile','Automatenlager'),'sp_kasse':(50,86,55,92,'plaster_grey','lino','tile','Kasse')},
 [('s0','z',45,80.6,'aussen','sp_saal',1,-1),('s1','z',55,81.0,'sp_saal','sp_hinter',1,1),('s2','x',86,47.2,'sp_saal','sp_lager',1,-1),('s3','x',86,52.6,'sp_saal','sp_kasse',1,1),('s4','z',55,89.6,'sp_kasse','sp_buero',1,1),('s5','x',84,58.2,'sp_hinter','sp_buero',1,-1),('s6','x',78,59.6,'aussen','sp_hinter',1,1),('s7','x',92,47.4,'aussen','sp_lager',-1,1)],
 [('z',45,83.8,2.4,.9,2.4)],[],9.4,'putz_grau',12)
house({'we_halle':(23,48,35,60,'brick_in','floor_paint','tile','Werkstatthalle'),'we_teile':(18,48,23,54,'plaster_grey','concrete','tile','Teilelager'),'we_buero':(18,54,23,60,'plaster_cream','lino','tile','Werkstattbüro'),'we_lack':(18,60,28,64,'plaster_grey','concrete','tile','Lackierraum'),'we_pause':(28,60,35,64,'plaster_green','lino','tile','Pausenraum')},
 [('w0','z',35,57.6,'aussen','we_halle',-1,1),('w1','z',23,50.6,'we_halle','we_teile',-1,-1),('w2','z',23,56.6,'we_halle','we_buero',-1,1),('w3','x',54,19.8,'we_teile','we_buero',1,-1),('w4','x',60,25.4,'we_halle','we_lack',1,1),('w5','x',60,31.8,'we_halle','we_pause',1,-1),('w6','z',28,62.6,'we_lack','we_pause',1,1),('w7','z',18,62.2,'aussen','we_lack',1,-1)],
 [('x',64,31.4,1.8,1.0,2.3)],[('z',35,52,3.4,2.75)],6.4,'ziegel_dunkel',13)
house({'wo_flur':(45,55,62,57,'plaster_green','lino','tile','Hausflur'),'wo_a':(45,48,51,55,'plaster_warm','parquet','wood','Zimmer 1'),'wo_b':(51,48,56,55,'walltile','tile_floor','tile','Gemeinschaftsküche'),'wo_c':(56,48,62,55,'plaster_cream','parquet','wood','Zimmer 2'),'wo_d':(45,57,52,64,'plaster_blue','carpet_floor','carpet','Zimmer 3'),'wo_e':(52,57,57,64,'walltile','tile_floor','tile','Waschraum'),'wo_f':(57,57,62,64,'plaster_warm','parquet','wood','Zimmer 4')},
 [('o0','z',45,56,'aussen','wo_flur',1,-1),('o1','z',62,56,'aussen','wo_flur',-1,1),('o2','x',55,49.4,'wo_flur','wo_a',-1,1),('o3','x',55,53.4,'wo_flur','wo_b',-1,-1),('o4','x',55,59.0,'wo_flur','wo_c',-1,1),('o5','x',57,47.4,'wo_flur','wo_d',1,-1),('o6','x',57,54.4,'wo_flur','wo_e',1,1),('o7','x',57,60.0,'wo_flur','wo_f',1,-1),('o8','z',51,49.8,'wo_a','wo_b',1,1)],
 [('z',45,61.2,1.6,.9,2.3),('x',48,59.2,1.6,.9,2.3)],[],15.0,'putz_ocker',14)
house({'la_halle':(19,8,35,20,'brick_in','concrete','tile','Lagerhalle'),'la_rampe':(19,20,35,28,'brick_in','floor_paint','tile','Laderampe'),'la_buero':(12,8,19,13,'plaster_cream','lino','tile','Lagerbüro'),'la_kuehl':(12,13,19,20,'walltile','tile_floor','tile','Kühlraum'),'la_versteck':(12,20,19,28,'plaster_grey','concrete','tile','Verschlag')},
 [('l0','z',35,17.4,'aussen','la_halle',-1,1),('l1','z',19,10.4,'la_halle','la_buero',-1,-1),('l2','z',19,16.0,'la_halle','la_kuehl',-1,1),('l3','z',19,24.6,'la_rampe','la_versteck',-1,-1),('l4','x',13,13.6,'la_buero','la_kuehl',1,-1),('l5','x',20,14.2,'la_kuehl','la_versteck',1,1),('l6','x',8,15.4,'aussen','la_buero',1,-1),('l7','z',12,24.4,'aussen','la_versteck',1,1)],
 [('z',35,24.4,2.4,1.5,2.5)],[('x',28,30.6,3.6,2.75),('x',20,27.0,4.0,2.75)],7.0,'ziegel_dunkel',15)
house({'pa_diele':(55,18,61,28,'plaster_cream','marble','tile','Diele'),'pa_salon':(47,18,55,28,'tapete','parquet','wood','Salon'),'pa_speise':(61,18,69,28,'plaster_green','parquet','wood','Speisezimmer'),'pa_flur':(47,15.6,69,18,'plaster_cream','teppich_rot','carpet','Flur'),'pa_schlaf':(47,8,54,15.6,'plaster_blue','carpet_floor','carpet','Schlafzimmer'),'pa_arbeit':(54,8,62,15.6,'plaster_red','parquet','wood','Arbeitszimmer'),'pa_tresor':(62,8,69,15.6,'plaster_grey','concrete','tile','Tresorraum')},
 [('p0','x',28,58,'aussen','pa_diele',-1,-1),('p1','z',55,22.8,'pa_diele','pa_salon',-1,1),('p2','z',61,24.2,'pa_diele','pa_speise',1,1),('p3','x',18,58,'pa_diele','pa_flur',-1,1),('p4','x',15.6,50.4,'pa_flur','pa_schlaf',-1,-1),('p5','x',15.6,57.4,'pa_flur','pa_arbeit',-1,1),('p6','x',15.6,65.4,'pa_flur','pa_tresor',-1,-1),('p7','z',62,10.2,'pa_arbeit','pa_tresor',1,1),('p8','z',47,16.8,'aussen','pa_flur',1,1),('p9','z',69,16.8,'aussen','pa_flur',-1,-1),('p10','x',18,67.4,'pa_speise','pa_flur',-1,1)],
 [('x',28,51.2,2.2,.8,2.5),('x',28,65.2,2.2,.8,2.5),('z',47,22.8,1.8,.8,2.5)],[],9.0,'plaster_cream',16)
# ---------- houses without ----------
for a in((16,37.6,35,45,12,'putz_grau',21),(45,37.6,64,45,15,'putz_gruen',22),(16,95.6,35,110,14.5,'putz_ocker',23),(45,95.6,66,110,12,'putz_rot',24),(35,107.6,45,110,14,'putz_grau',25),(-3,0,20,3.4,10,'putz_ocker',26),(20,0,45,2.6,13,'ziegel_dunkel',27),(45,0,81,3.4,11,'putz_grau',28),
 (-3,3.4,4,26,12,'putz_gruen',29),(-3,26,3.2,42,14.5,'putz_ocker',30),(-3,42,4,66,11,'putz_rot',31),(-3,66,3.2,80,13.5,'putz_grau',32),(-3,80,4,110,12,'ziegel_dunkel',33),(4,97,16,110,11,'putz_grau',34),(75,3.4,81,27,13,'putz_ocker',35),(75.8,27,81,40,11,'putz_rot',36),(75,40,81,64,14.5,'putz_grau',37),(75.8,64,81,79,12,'putz_gruen',38),(75,79,81,110,13,'putz_ocker',39),(66,97,75,110,10.5,'ziegel_dunkel',40),(8,82,14,89,6.6,'putz_gruen',41),(67,49,71,57,6.6,'putz_grau',42),(67,83,71,91,6.6,'putz_ocker',43)): block(*a)
STREETS=((36.8,2,43.2,108),(3,29.8,76,36),(3,67,76,75)); WALKS=((35,2,45,108),(3,28,76,37.6),(3,64,76,78))
def paint(x,z):
    I=lambda R:np.any([(x>a)&(x<c)&(z>b)&(z<d) for a,b,c,d in R],0); return np.where(I(STREETS),'strasse',np.where(I(WALKS),'gehweg','hof'))
def kerb(ax,c,a,b): bx('stone',P(ax,c,a,0,-.07),P(ax,c,b,.035,.07),.01,2.5)
for x in(36.8,43.2):
    for a,b in((2.6,29.8),(36,67),(75,107.6)): kerb('z',x,a,b)
for z in(29.8,36,67,75):
    for a,b in((3.6,36.8),(43.2,75.6)): kerb('x',z,a,b)
def dash(x,z,w,d): quad('strich',(x-w/2,.012,z+d/2),(w,0,0),(0,0,-d),1.5)
for z in np.arange(5,107,4.): 
    if not(28<z<38 or 65<z<77): dash(40,z,.13,1.8)
for z in(32.9,71):
    for x in np.arange(6,75,4.):
        if not 35<x<45: dash(x,z,1.8,.13)
for z in(38,65.8,76.2):
    for x in np.arange(37.3,43,.95): dash(x,z,.5,1.9)
# lamps along the streets
for i,(x,z,dx,dz) in enumerate(((36.2,11,1,0),(43.8,24,-1,0),(36.2,41,1,0),(43.8,54,-1,0),(36.2,62,1,0),(43.8,88,-1,0),(36.2,96,1,0),(43.8,104,-1,0),(12,37,0,-1),(24,29.2,0,1),(56,37,0,-1),(70,29.2,0,1),(12,66.4,0,1),(26,75.6,0,-1),(56,66.4,0,1),(69,75.6,0,-1))): slamp(x,z,dx,dz,15 if i%5 else 11,i not in(2,12))
def wlamp(x,z,face,y=2.55,I=2.6,col=WARM):
    d=T((0,0,0),(0,face,0))[:3,2]; bx('black',(x-.09,y,z-.09),(x+.09,y+.2,z+.09),.02); V.box('glow_warm',(x+d[0]*.05,y-.04,z+d[2]*.05),(.12,.07,.12),.01); lamp(x+d[0]*.35,y-.1,z+d[2]*.35,col,I)
for a in((19.75,81.6,-90),(19.75,91.3,-90),(46.2,92.25,0),(58.4,77.75,180),(17.75,60.9,-90),(62.25,54.6,90),(14.2,7.75,180),(11.75,25.6,-90),(46.75,15.2,-90),(69.25,15.2,90),(59.4,28.25,0),(56.6,28.25,0),(35.25,58.9,90),(44.75,54.6,-90),(35.25,18.8,90),(33.2,28.25,0),(14.2,85.5,90),(66.8,53,-90),(71.2,87,90)): wlamp(*a)
neon('AURORA BAR',35.22,3.35,84.0,90,.5); neon('SPIELSALON',44.78,3.35,82.4,-90,.5,'glow_blau',(.12,.34,1.)); neon('REIFEN',35.22,3.35,52,90,.5,'glow_gruen',(.12,.9,.36),2.); neon('PENSION',44.78,3.35,57.6,-90,.45,'glow_rot',(1.,.12,.08),2.2); neon('KASINO',58,3.4,28.2,0,.62,'glow_rot',(1.,.14,.08),3.5)
# ---------- things in the streets and yards ----------
for m,x,z,r in(('lack_grau',44.2-1.9,12,180),('lack_schwarz',42.2,20.4,180),('lack_rot',37.8,45.5,0),('lack_blau',42.2,45,180),('lack_grau',42.2,61.5,180),('lack_weiss',37.8,89,0),('lack_schwarz',42.2,94.5,180),('lack_blau',16,30.9,90),('lack_grau',52,35,-90),('lack_schwarz',58.5,30.9,90),('lack_schwarz',64.6,30.9,90),('lack_rot',14,74,-90),('lack_grau',31,68.1,90),('lack_weiss',52,68.1,90),('lack_blau',62.5,74,-90),('lack_rot',9,57,15),('lack_grau',14,52.6,95),('lack_blau',72.6,20,0)): pt(sedan(m),x,z,r)
pt(van('lack_weiss'),8.5,15.4,4); pt(van('lack_grau'),24.6,31.1,90); pt(van('lack_schwarz'),40.6,103.6,180); POLICE=(40.6,103.6)
V.box('glow_blau',(40.3,2.1,103),(.3,.12,.3),.03); V.box('glow_blau',(40.9,2.1,103),(.3,.12,.3),.03); lamp(40.6,2.9,103,(.12,.3,1.),3.)
for m,x,z,r in(('gruen',18.7,85,90),('gruen',52.5,93.2,0),('gruen',63.4,59.5,90),('gruen',15.6,63.6-1.5,90),('gruen',10.6,21,90),('gruen',70.6,11,90),('gruen',21,46.4,0),('gruen',58,46.4,0),('gruen',24,93.4,0)): pt(dumpster(m),x,z,r)
for x,z,r in((36.0,6.5,-90),(44.0,50.4,-90),(36,76.9-6,-90)): pt(bench(),x,z,-90 if x>40 else 90)
pt(container('blue'),7.5,49.6,90); pt(container('rust'),72.4,71-24,90); pt(container('gruen'),8.2,8.6,0)
for x,z,s,r in((6.4,24,.9,10),(7.3,23.2,.7,40),(15,46.4,.9,5),(66,94.4,.9,15),(65,20,.0,0),(72.4,60.6,1.0,20),(71.4,61.2,.7,50),(16.4,79.6,.9,12),(17.2,79.2,.7,33),(66.4,46.6,.9,8)):
    if s: pt(crate(s),x,z,r)
for x,z in((13.2,64.8),(12.5,65.2),(70.8,33.6-5),(17.2,56.4),(17.3,57.1),(73.6,84.4),(63.6,89),(16.6,94.4)): pt(barrel(),x,z)
for a in((4.2,46.2,14.6,46.2),(5.2,94.8,14.6,94.8),(67.4,46.0,74.6,46.0),(66.6,95.4,74.6,95.4),(9.2,78.6,17.6,78.6),(63,78.6,72,78.6)): wallrow(*a,1.25,'brick',.3)
# market stalls on the square
for x,z,r,m in((22,65.4,0,'fabric_red'),(65.4,65.4,0,'fabric_green'),(20.6,77,180,'fabric_green'),(66.4,76.9,180,'fabric_red')):
    b=B(); Q(b,'planks',(-1.2,.78,-.45),(1.2,.84,.45),.01); Q(b,'planks',(-1.15,.1,-.4),(1.15,.78,-.36),.01); Q(b,m,(-1.35,2.18,-.7),(1.35,2.24,.7),.01)
    for u in(-1.15,1.15):
        for w in(-.55,.55): Q(b,'black',(u-.025,0,w-.025),(u+.025,2.2,w+.025),.004)
    Q(b,'box',(-.9,.84,-.3),(-.4,1.1,.2),.01); Q(b,'crate',(.2,.84,-.3),(.8,1.05,.25),.01); pt((b,[(-1.2,0,-.45,1.2,.95,.45)]),x,z,r)
# ---------- furniture ----------
def tisch(x,z,w=1.2,d=.8,h=.75,m='wood',rot=0,seats=((0,-.62,0),(0,.62,180))):
    pt(table(w,d,h,m),x,z,rot); R=T((x,0,z),(0,rot,0))
    for u,v,q in seats: p=R@np.array([u,0,v,1]); pt(chair(),p[0],p[2],rot+q)
def tresen(L,m='wood',top='counter',d=.6,h=1.06): b=B(); Q(b,m,(-L/2,0,-d/2+.06),(L/2,h-.05,d/2-.1),.01); Q(b,top,(-L/2-.04,h-.05,-d/2),(L/2+.04,h,d/2),.012,2); Q(b,'brass',(-L/2,.16,d/2-.06),(L/2,.2,d/2-.02),.01); return b,[(-L/2,0,-d/2,L/2,h,d/2)]
def hocker(m='leather'): b=B(); b.cyl(m,(0,.72,0),.18,.09,1,18,.02); b.cyl('steel',(0,.36,0),.025,.7,1,10); b.cyl('steel',(0,.015,0),.19,.03,1,18); return b,[(-.17,0,-.17,.17,.75,.17)]
def flaschen(L=2.4,seed=1):
    b=B(); r=np.random.RandomState(seed); Q(b,'wood',(-L/2,0,-.18),(L/2,.95,.18),.01); Q(b,'mirror',(-L/2,.98,-.17),(L/2,2.2,-.15),.002)
    for y in(.95,1.4,1.85):
        Q(b,'wood',(-L/2,y,-.16),(L/2,y+.03,.14),.004); x=-L/2+.08
        while x<L/2-.06: h=r.uniform(.2,.3); b.lathe(['gruen','leather','dunkel','lack_rot','brass'][r.randint(5)],[(0,0),(.034,0),(.036,h*.6),(.013,h*.78),(.013,h),(0,h)],(x,y+.03,r.uniform(-.06,.06)),1,8); x+=r.uniform(.08,.14)
    return b,[(-L/2,0,-.18,L/2,2.2,.18)]
def automat(k=0): # a gambling machine
    b=B(); g=['glow_blau','glow_rot','glow_gruen'][k%3]; Q(b,'black',(-.33,0,-.3),(.33,.85,.28),.02); Q(b,'lack_schwarz',(-.33,.85,-.3),(.33,1.8,.1),.02); Q(b,g,(-.27,1.0,.1),(.27,1.42,.11),.001); Q(b,'steel',(-.33,.85,.1),(.33,.9,.3),.01); Q(b,'glow_tv',(-.27,1.5,.1),(.27,1.72,.112),.001); return b,[(-.33,0,-.3,.33,1.8,.3)]
def billard(): b=B(); Q(b,'wood',(-1.3,.62,-.75),(1.3,.84,.75),.03); Q(b,'filz',(-1.15,.84,-.6),(1.15,.845,.6),.001); [Q(b,'wood',(x-.08,0,z-.08),(x+.08,.62,z+.08),.01) for x in(-1.1,1.1) for z in(-.55,.55)]; [b.lathe(m,[(0,0),(.02,.004),(.0286,.0286),(.02,.053),(0,.057)],(x,.845,z),1,10) for m,x,z in(('white',-.6,.1),('lack_rot',.5,0),('lack_blau',.56,.05),('yellow',.56,-.05),('black',.3,.3))]; return b,[(-1.3,0,-.75,1.3,.86,.75)]
def bett(m='fabric_grey',w=.95): b=B(); Q(b,'wood',(-w/2,.1,-1.02),(w/2,.32,1.02),.01); Q(b,'laken',(-w/2+.02,.32,-.98),(w/2-.02,.5,.98),.05,3); Q(b,m,(-w/2,.36,-.35),(w/2,.55,1.0),.05,3); Q(b,'laken',(-w*.36,.49,-.92),(w*.36,.6,-.56),.05,3); Q(b,'wood',(-w/2,.1,-1.06),(w/2,.95,-1.01),.01); return b,[(-w/2,0,-1.05,w/2,.6,1.02)]
def regal(w=2.,seed=0,h=2.2,m='steel'):
    b=B(); r=np.random.RandomState(seed); [Q(b,m,(x-.02,0,z-.02),(x+.02,h,z+.02),.002) for x in(-w/2,w/2) for z in(-.22,.22)]
    for y in(.12,.72,1.32,1.92):
        Q(b,m,(-w/2,y,-.24),(w/2,y+.025,.24),.003); x=-w/2+.05
        while x<w/2-.3:
            L=r.uniform(.25,.5)
            if r.rand()<.8: Q(b,['box','box','crate','black','rust'][r.randint(5)],(x,y+.025,-.2),(min(x+L,w/2-.03),y+r.uniform(.2,.48),.2),.006)
            x+=L+.05
    return b,[(-w/2,0,-.24,w/2,h,.24)]
def tresor(w=.8,h=1.2): b=B(); Q(b,'gruen',(-w/2,0,-.35),(w/2,h,.3),.03,2); Q(b,'gruen',(-w/2+.06,.08,.3),(w/2-.06,h-.08,.35),.015,2); b.cyl('steel',(0,h*.55,.4),.09,.04,2,18); b.cyl('steel',(.2,h*.55,.38),.035,.05,2,12); return b,[(-w/2,0,-.35,w/2,h,.4)]
def werkbank(L=2.2,seed=3):
    b=B(); r=np.random.RandomState(seed); Q(b,'planks',(-L/2,.82,-.35),(L/2,.9,.35),.01); [Q(b,'steel',(x-.03,0,z-.03),(x+.03,.82,z+.03),.004) for x in(-L/2+.08,L/2-.08) for z in(-.28,.28)]; Q(b,'steel',(-L/2+.1,.2,-.3),(L/2-.1,.23,.3),.003); Q(b,'lack_rot',(-.4,.23,-.25),(.3,.6,.25),.02); Q(b,'black',(.4,.9,-.2),(.62,1.1,.05),.02); Q(b,'planks',(-L/2,1.2,-.36),(L/2,1.9,-.33),.004)
    for i in range(9): x=-L/2+.2+i*(L-.4)/8; Q(b,['steel','black','lack_rot'][i%3],(x-.015,1.3,-.33),(x+.015,1.3+r.uniform(.18,.42),-.31),.004)
    return b,[(-L/2,0,-.36,L/2,.92,.35)]
def reifen(n=4): b=B(); [b.cyl('rubber',(0,.11+i*.22,0),.32,.21,1,20,.05) for i in range(n)]; return b,[(-.32,0,-.32,.32,.22*n,.32)]
def waschb(): b=B(); Q(b,'porcelain',(-.28,.74,-.22),(.28,.86,.2),.05,3); Q(b,'porcelain',(-.08,0,-.2),(.08,.74,-.06),.03,2); b.tube('steel',[(0,.86,-.18),(0,1.02,-.18),(0,1.02,-.04)],.012,8); Q(b,'mirror',(-.26,1.25,-.22),(.26,1.95,-.21),.002); return b,[(-.28,0,-.22,.28,.86,.2)]
def wcwand(): b=B(); Q(b,'plaster_blue',(-.02,.12,-.8),(.02,2.0,.8),.004); return b,[(-.03,0,-.8,.03,2.0,.8)]
def klo(): b=B(); b.lathe('porcelain',[(0,0),(.12,0),(.1,.16),(.19,.38),(.2,.41),(.15,.41),(.1,.3),(0,.28)],(0,0,.05),1,18); Q(b,'porcelain',(-.19,.4,-.3),(.19,.78,-.14),.03,2); return b,[(-.2,0,-.3,.2,.75,.25)]
def herd(): return cabinet(.6,.9,.6,'steel',1,2)
# Aurora Bar
pt(tresen(4.4,'walnut' if 'walnut' in MATS else 'wood'),29.6,79.9); pt(flaschen(3.6,4),29.6,78.3)
for x in(28.2,29.2,30.2,31.2): pt(hocker(),x,80.6)
tisch(33.2,86.4,.9,.9); tisch(27.2,84.0,.9,.9,rot=25); tisch(30.4,85.6,.9,.9,rot=-15); pt(sofa(1.9,'leather'),28.9,87.45,180); pt(automat(1),25.45,84.2,90); pt(plant(1.2,4),34.5,78.6)
wallp(25.14,82.2,90,.9,.7,1); wallp(34.8,79.2,-90,.7,.9,2)
cl(29.6,80.6,WARM,2.2); cl(28.0,85.0,WARM,2.0); cl(32.6,85.4,WARM,2.0)
pt(cabinet(2.0,.9,.6,'steel',3,1),21.2,78.45); pt(herd(),22.7,78.45); pt(table(1.6,.7,.88,'steel'),22.4,80.9); pt(cabinet(1.0,2.0,.6,'white',1,2),24.4,82.5,180); panel(22.5,80.6,1.5)
pt(regal(1.9,2),24.6,84.9,-90); pt(crates(1.5,3),21.0,87.3); pt(barrel('steel'),22.8,87.4); pt(barrel('steel'),23.5,87.4); cl(22.4,85.6,TUNG,1.7)
tisch(22.8,90.2,1.3,1.3,seats=((0,-.85,0),(0,.85,180),(-.85,0,90),(.85,0,-90))); pt(cabinet(1.0,1.9,.45,'wood',2,1),26.9,91.6,180); pt(tresor(.6,.8),20.6,88.6,90) ; cl(22.8,90.2,WARM,2.2)
for x in(29.6,30.9): pt(wcwand(),x,91.1)
for x in(29.0,30.2): pt(klo(),x,91.6,180)
pt(waschb(),34.7,89.6,-90); pt(waschb(),34.7,90.7,-90); panel(32.4,90,1.3)
# Spielsalon
for i in range(5): pt(automat(i),46.4+i*.95,85.5,180)
for i in range(4): pt(automat(i+1),50.4+i*.95,78.45)
pt(billard(),49.8,82.0); pt(tresen(2.4,'lack_schwarz'),53.6,84.0,90); pt(hocker(),52.9,83.6); pt(hocker(),52.9,84.5)
b=B(); Q(b,'brass',(48.9,1.95,81.9),(50.7,2.02,82.1),.01); V.merge(b); [bx('gruen',(x-.16,1.8,81.84),(x+.16,1.95,82.16),.02) for x in(49.2,49.8,50.4)]; V.box('glow_warm',(49.8,1.78,82),(1.5,.03,.2),.005); lamp(49.8,1.72,82,WARM,2.0,.1); cl(47.6,79.8,WARM,1.6); cl(52.8,81.6,WARM,1.7)
b=B(); b.cyl('wood',(0,.36,0),.12,.7,1,14); b.cyl('filz',(0,.74,0),.75,.05,1,30,.01); b.cyl('wood',(0,.73,0),.8,.05,1,30,.015); [Q(b,'white',(x,.767,z),(x+.06,.77,z+.09),.0005) for x,z in((.2,.1),(.3,.12),(-.4,.2),(-.3,-.4),(.1,-.5))]; [b.cyl(m,(x,.78+k*.006,z),.02,.006,1,12) for m,x,z,n in(('lack_rot',.05,.0,6),('lack_blau',-.06,.05,5),('white',0,-.09,8)) for k in range(n)]
pt((b,[(-.75,0,-.75,.75,.77,.75)]),58.2,81.2); [pt(chair('wood','fabric_red'),58.2+np.sin(a)*1.1,81.2+np.cos(a)*1.1,np.degrees(a)+180) for a in(.3,1.6,2.9,4.4,5.4)]; cl(58.2,81.2,WARM,2.4); pt(cabinet(1.2,1.0,.45),55.6,83.0,90); wallp(60.8,81.2,-90,1.0,.7,0)
pt(table(1.6,.8,.75),58.6,89.6); pt(swivel('leather_black'),58.6,90.5,180); pc(V,58.4,89.6,180) if False else None
b=B(); pc(b,0,0,180); V.merge(b,T((58.4,0,89.6))); pt(shelf(1.2,2.1,.32,5),60.75,86.6,-90); pt(tresor(),55.6,85.0,90); pt(sofa(1.7,'leather_black'),60.4,88.3+.4,-90) if False else None; pt(rug(2.2,1.6) if False else (rug(2.2,1.6),[]),58.2,87.2); cl(58,87.8,TUNG,2.2)
pt(automat(2),45.6,90.6,90); pt(automat(0),45.6,89.7,90); pt(regal(1.8,7),49.6,88.0,-90); pt(crate(.8),49.2,91.2,8); cl(47.4,89.0,TUNG,1.6)
pt(tresen(2.6,'wood'),52.0,88.6); pt(swivel(),52.0,89.7,180); pt(cabinet(1.2,1.3,.5,'metal',2,4),51.0,91.6,180); pt(tresor(.7,1.0),54.4,91.5,180); panel(52.4,89.4,1.4)
# garage
pt(sedan('lack_blau'),27.0,52.2,0); pt(sedan('lack_grau'),31.2,51.6,8) if False else None
for s in(-1,1): bx('yellow',(27+s*1.35-.12,0,51.6),(27+s*1.35+.12,2.7,51.9),.01); solid((27+s*1.35-.12,0,51.6),(27+s*1.35+.12,2.7,51.9))
pt(werkbank(2.6),28.4,59.5,180); pt(werkbank(2.0,8),29.6,48.5); pt(reifen(5),33.9,49.2); pt(reifen(4),33.1,49.0); pt(reifen(3),34.0,55.4); pt(barrel('barrel'),24.0,59.3); pt(barrel('rust'),24.7,59.4); pt(crate(.8),32.8,58.6,14); pt(cabinet(1.0,1.0,.5,'lack_rot',1,5),30.6,54.8,90)
panel(27,50.8,1.7); panel(30.6,56.8,1.7); panel(31.6,50.6,1.4,rot=90)
pt(regal(2.4,11),22.5,52.9-.2,-90) if False else pt(regal(2.0,11),19.4,53.6,180); pt(regal(2.2,12),18.45,50.6,90); pt(regal(1.8,13),21.6,48.45); cl(20.8,51.2,TUNG,1.8)
pt(table(1.5,.75,.75),20.2,57.6,90); pt(swivel(),19.2,57.6,90); b=B(); pc(b,0,0,90); V.merge(b,T((20.2,0,57.6))); pt(cabinet(1.2,1.9,.45,'metal',2,1),21.6,59.6,180); pt(tresor(.6,.8),18.6,59.4,90); cl(20.6,57,TUNG,1.9)
pt(regal(2.2,14),21.4,60.5); pt(barrel('barrel'),27.4,63.5); pt(barrel('blue'),26.7,63.5); pt(barrel(),19.0,63.4); pt(crate(.9),23.4,63.2,6); panel(22.6,62.2,1.3)
tisch(30.6,62.4,1.4,.8,seats=((-.35,-.62,0),(.35,.62,180))); pt(sofa(1.7,'fabric_grey'),34.35,62.2,-90); pt(cabinet(1.4,.9,.55,'white',2,1),29.2,60.5); cl(31.4,62.0,TUNG,1.9)
# boarding house
for x,on in((48.4,1),(53.6,0),(59.0,1)): cl(x,56,TUNG,1.4,bool(on))
pt(cabinet(.9,1.0,.35),51.4,56.75,180)
pt(bett('fabric_green'),45.75,49.3); pt(bett('fabric_red'),47.6,49.3); pt(cabinet(1.1,1.95,.55),50.5,53.2,-90); tisch(46.4,53.4,.8,.7,seats=((0,-.6,0),)); cl(48,51.6,WARM,2.0)
pt(cabinet(2.4,.9,.6,'white',4,1),53.6,48.5); pt(herd(),55.6,48.5); pt(cabinet(.65,1.9,.6,'white',1,2),55.55,50.0,-90); tisch(53.2,52.2,1.2,.8); panel(53.4,51.2,1.4)
pt(bett('fabric_grey',1.4),61.1,49.3); pt(cabinet(1.2,1.95,.55),56.5,51.0,90); tisch(60.9,53.2,.8,.8,seats=((-.65,0,90),)); pt((rug(2,1.4),[]),58.6,51.6); wallp(61.8,51.6,-90,.8,.6,3); cl(58.8,51.6,WARM,2.0)
pt(bett('fabric_red'),45.8,62.7,180); pt(bett('fabric_grey'),51.3,62.7,180); pt(sofa(1.8,'fabric_green'),48.6,63.4,180); pt(table(1.0,.5,.42),48.6,62.2); pt(cabinet(1.0,1.95,.5),51.5,58.8,-90); cl(48.6,60.4,WARM,2.1)
for z in(62.0,63.3): pt(waschb(),52.4,z,90)
b=B(); 
for k in range(3): Q(b,'white',(-.95+k*.66,0,-.3),(-.35+k*.66,.86,.28),.02); b.cyl('dunkel',(-.65+k*.66,.46,.29),.18,.02,2,22); b.cyl('steel',(-.65+k*.66,.46,.285),.21,.02,2,22)
pt((b,[(-.95,0,-.3,.97,.86,.3)]),55.6,63.5,180); pt(regal(1.6,15),56.5,60.0,-90); panel(54.4,60.6,1.3)
pt(bett('fabric_green',1.4),61.2,62.6,180); pt(cabinet(1.0,1.95,.5),57.5,62.6,90); pt(table(1.1,.55,.75),61.5,59.6,-90); pt(swivel(),60.6,59.6,90); cl(59.4,60.6,WARM,2.0)
# warehouse
for i,(x,z) in enumerate(((23.2,10.4),(28.4,10.4),(23.2,14.2),(28.4,14.2),(32.2,12.6))): pt(regal(3.4 if x<32 else 2.6,30+i,2.5),x,z,0 if x<32 else 90)
def palette(seed,n=2):
    b=B(); r=np.random.RandomState(seed); [Q(b,'planks',(-.6,0,z-.05),(.6,.1,z+.05),.004) for z in(-.5,0,.5)]; Q(b,'planks',(-.6,.1,-.55),(.6,.125,.55),.003)
    for j in range(n):
        for i in(-1,1):
            for k in(-1,1): Q(b,['box','box','crate'][r.randint(3)],(i*.29-.27,.125+j*.42,k*.27-.25),(i*.29+.27,.54+j*.42,k*.27+.25),.012)
    return b,[(-.6,0,-.55,.6,.125+n*.42,.55)]
for i,(x,z,n,r) in enumerate(((21.0,18.4,3,5),(24.0,18.8,2,0),(34.0,9.2,3,3),(20.2,12.4,2,90),(21.4,22.0,2,4),(22.6,26.8,3,0),(25.4,26.6,2,8),(33.6,21.4,3,0),(27.0,24.0,2,20))): pt(palette(i+3,n),x,z,r)
pt(crate(1.0),30.6,17.6,12); pt(crate(.8),31.5,18.2,40); pt(crate(.9),33.8,26.6,5)
for x,z in((22.8,12.3),(29.6,12.3),(26,17.2),(33,17)): panel(x,z,1.7)
panel(24,24,1.7); panel(31,24.4,1.7)
pt(table(1.5,.75,.75),14.6,10.6); pt(swivel(),14.6,9.7); b=B(); pc(b,0,0,0); V.merge(b,T((14.6,0,10.6))); pt(shelf(1.2,2.1,.32,8,books=True),12.4,11.6,90); pt(cabinet(1.2,1.3,.45,'metal',2,4),17.6,12.6,180); cl(15.4,10.6,TUNG,2.0)
b=B(); b.tube('steel',[(12.4,2.7,16.4),(18.6,2.7,16.4)],.03,8); [Q(b,m,(x-.16,1.15,16.26),(x+.16,2.55,16.54),.12,3) for m,x in(('lack_rot',13.2),('leather',14.0),('lack_rot',16.6),('leather',17.4))]; V.merge(b); solid((12.9,1.1,16.2),(14.2,2.6,16.6),'soft'); solid((16.3,1.1,16.2),(17.7,2.6,16.6),'soft'); pt(table(1.8,.8,.88,'steel'),15.4,18.6); panel(15.5,15,1.3); pt(regal(1.8,41),12.5,18.6,90)
pt(bett('fabric_grey'),12.8,27.0-.3,180); pt(crate(.8),16.8,27.2,10); pt(crate(.6),17.7,27.4,30); tisch(15.6,23.2,.9,.8,seats=((-.7,0,90),)); pt(barrel(),18.5,21.0); cl(15.6,23.8,WARM,1.7)
# the patron's club
pt((rug(3.2,2.2),[]),58,23.4); pt(table(1.0,1.0,.78),58,24.2); V.merge(plant(1.,8)[0],T((58,.78,24.2),s=.8)); pt(plant(1.5,2),55.7,27.3); pt(plant(1.5,3),60.3,27.3); wallp(55.14,25.8,90,1.0,1.3,0); wallp(60.86,20.4,-90,1.0,1.3,1); cl(58,21.2,WARM,2.6); cl(58,26,WARM,2.0)
pt(sofa(2.4,'leather'),51,26.9,180) ; pt(sofa(2.0,'leather'),47.75,24.8,90); pt(table(1.3,.7,.42,'wood'),50.6,24.9); pt((rug(3.4,2.6),[]),50.6,24.6); pt(tresen(2.6),52.6,19.9); pt(flaschen(2.6,9),52.6,18.35); pt(lamp_floor(),47.6,27.4); lamp(47.6,1.55,27.4,WARM,1.0,.08); cl(51,23,WARM,2.4)
pt(table(3.2,1.15,.77),65,23.2); [pt(chair('wood','fabric_red'),63.9+i*1.1,23.2+s*.85,0 if s<0 else 180) for i in range(3) for s in(-1,1)]; pt(cabinet(2.0,1.0,.45),65.2,18.45); pt(cabinet(1.2,2.0,.45),68.6,26.4,-90); wallp(68.8,23,-90,1.4,1.0,2); cl(64,23.2,WARM,2.1); cl(66.2,23.2,WARM,2.1)
for x in(50,58,66): cl(x,16.8,WARM,1.5)
pt(plant(1.3,6),53.4,17.6); pt(cabinet(1.2,.85,.35),61.8,17.7,180)
pt(bett('fabric_red',1.8),50.4,9.4); [pt(cabinet(.45,.5,.4,cols=1),x,8.4) for x in(49.1,51.7)]; pt(cabinet(2.0,2.1,.6),53.6,12.4,-90); pt(sofa(1.6,'fabric_cream'),47.7,13.2,90); pt((rug(2.6,1.8),[]),50.4,12.2); cl(50.4,11.8,WARM,2.2)
pt(table(2.2,1.0,.78),58,10.2); pt(swivel('leather'),58,9.2); [pt(shelf(1.2,2.3,.34,20+i),55.4+i*1.25,8.35) for i in range(1)]; pt(shelf(1.2,2.3,.34,24),60.8,8.35); pt(shelf(1.2,2.3,.34,25),54.35,12.0,90); pt((rug(3,2),[]),58,12.6); [pt(chair('wood','leather'),x,11.7,180) for x in(57.3,58.7)]; pt(sofa(1.7,'leather'),61.45,13.2,-90); wallp(58,8.14,0,1.4,1.0,3); cl(58,11.4,WARM,2.6)
pt(tresor(1.0,1.7),68.5,9.2,-90); pt(tresor(.8,1.2),68.5,10.5,-90); pt(regal(2.0,50),64.0,8.45); pt(table(1.6,.8,.8,'steel'),65.4,12.2); pt(crate(.7),68.4,14.8,6); panel(65.4,11.6,1.6)
