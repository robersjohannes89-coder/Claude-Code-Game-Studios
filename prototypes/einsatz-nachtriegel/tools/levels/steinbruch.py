# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/field.py: a disused quarry, a terrace on the west wall, a spoil heap in the east.
def hat(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); w=noise2(x,z,7,4)*3
    rim=np.maximum.reduce([ss(6+w*.4,1.5,x),ss(73-w*.4,78,x),ss(5.5+w*.2,1,z)])*(9.5+noise2(x,z,5,5)*2.5)
    ter=6.2*ss(17.5,14.2,x)*ss(48,50.5,z)*(1-ss(70,92,z)); heap=dome(x,z,65,64,16,5.6,.2)
    hp=np.maximum.reduce([dome(x,z,a,b,r,h,.12) for a,b,r,h in((31,60,6.5,3.0),(47,74,8,3.4),(51,49,5.5,2.4),(26,82,6,2.4),(37,40,4.5,1.8))])
    return np.maximum.reduce([rim,ter,heap,hp])+ss(36,50,z)*noise2(x,z,4,6)*.25
def paint(x,z,slope):
    n=noise2(x,z,2.6,11)*.6+noise2(x,z,.9,12)*.4; gr=ss(.40,.62,noise2(x,z,7,9)+(n-.5)*.5)*ss(38,60,z); g=np.stack([.95+.55*n,.90+.50*n,.82+.42*n],-1); m=np.array([.52,.56,.40])*(.7+.6*n[...,None]); g=g*(1-gr[...,None])+m*gr[...,None]
    return np.where(slope>.62,'rock','gravel'),np.where((slope>.62)[...,None],np.stack([.8+.45*n]*3,-1),g)
ZC,GAP,RISE,DEEP=36,400,26,11
CLEAR+=[(13,53.5,2.8),(15,51,2.4),(63.8,62,2.8),(61.5,59.5,2.4),(60,57,2)]+[(a+(42-a)*.0009*k,b-k,1.8) for a,b in((13,53.5),(63.8,62)) for k in range(2,24)]
# site office, crusher, silo
def office(x,z,on):
    put(*container('white',7.0),x,z)
    for k,o in zip((-2.2,0,2.2),on): window(x+k,z+1.26,0,1.05,1.0,.9,o)
office(32,9,(True,True,False)); lamp(31,2.5,11.4,WARM,6); V.box('glow_warm',(33.1,2.35,10.32),(.16,.16,.12),.02); lamp(33.1,2.3,10.9,WARM,3.5)
for x,z in((54,9),(60,9),(54,14.5),(60,14.5)): bx('rust',(x-.18,0,z-.18),(x+.18,6.4,z+.18),.02,1); solid((x-.2,0,z-.2),(x+.2,6,z+.2))
bx('rust',(53.4,6.2,8.4),(60.6,6.5,15.1),.03,1); bx('steel',(54.6,6.5,9.4),(59.4,9.2,14.2),.05,1); V.lathe('steel',[(.5,4.2),(2.3,6.2)],(57,0,11.8),1,16); quad('steel',(57,4.1,12.5),(-1.1,0,0),(-13*.62,-2.7,13*.78)); quad('steel',(55.9,4.0,12.5),(1.1,0,0),(-13*.62,-2.7,13*.78))
V.box('glow_warm',(57,6.05,15.2),(.4,.16,.2),.02); lamp(57,5.8,15.9,FLOOD,20)
for x in(66.5,70.2): V.lathe('steel',[(0,.0),(1.5,0),(1.5,7.2),(.4,8.6),(0,8.7)],(x,0,11),1,22); solid((x-1.4,0,9.6),(x+1.4,8,12.4))
mast(24,24,6,FLOOD,30,34,16); mast(63,27,6,FLOOD,26,54,20)
put(*van('white'),41.5,9.4,100); put(*excavator(),49.5,22,200); put(*container('blue'),68.5,33,95); put(*container('rust'),24.5,31,90); put(*container('rust'),36.5,48,4); put(*container('blue'),58,38,80); put(*container('rust'),22,55,95)
for x,z in((38.5,14),(39.1,13.3),(27,13),(52,17.4),(61.5,16.8)): put(*barrel(['rust','blue'][int(x*2)%2]),x,z)
for x,z,s,r in((29,19,1.0,12),(30.1,19.5,.8,-20),(46,14.6,1.0,5),(35,27.5,1.1,30),(55,29,.9,0),(41,37,1.0,14)): put(*crate(s),x,z,r)
wallrow(28,35,40,36,1.0,'concrete',.6); wallrow(46,36,56,35,1.0,'concrete',.6)
for k in range(46): # boulders
    x,z=rnd.uniform(8,72),rnd.uniform(38,106); s=rnd.uniform(.35,1.15)
    if any(np.hypot(x-a,z-b)<4 for a,b in((40,103),(13,53.5),(63.8,62),(24,103),(62,102))): continue
    n=9; th=np.linspace(0,2*np.pi,n,endpoint=False); P=[[0,s*1.05,0]]; I=[]
    for h,r in((.85,.6),(.35,1.),(-.15,.95)): P+=[[np.cos(a)*s*r*rnd.uniform(.8,1.15),h*s,np.sin(a)*s*r*rnd.uniform(.8,1.15)] for a in th]
    for q in range(n): j=(q+1)%n; I+=[0,1+j,1+q]; [I.extend([1+n*l+q,1+n*l+j,1+n*(l+1)+j,1+n*l+q,1+n*(l+1)+j,1+n*(l+1)+q]) for l in(0,1)]
    b=B(); b.add('rock',np.array(P)[np.array(I)],np.arange(len(I))); put(b,[(-s*.8,0,-s*.8,s*.8,s*.95,s*.8)],x,z)
for a in((12,75,20,86),(34,64,42,70),(52,78,62,86),(40,52,46,58),(56,54,60,60),(7,56,13,62),(62,61,68,67),(28,88,38,96),(26,42,33,47),(44,86,52,94)): grass(*a,7)
START=[(40,103),(24,103),(62,102)]; VAN=[(13,53.5),(63.8,62)]
forest(42,lambda x,z:z>78 and x>6 and x<74 and all(np.hypot(x-a,z-b)>4 for a,b in START),5,9,3)
