# PROTOTYPE - NOT FOR PRODUCTION
# Read by tools/field.py: a farm in a clearing, two knolls to the south, wood behind.
def hat(x,z):
    x=np.asarray(x,float);z=np.asarray(z,float); far=ss(38,62,z)
    return dome(x,z,11,61,15,5.2,.22)+dome(x,z,68,65,16,6.0,.2)+far*(noise2(x,z,9,1)*.9+noise2(x,z,3,2)*.18)*(1-ss(.4,2,dome(x,z,11,61,15,5,.22)+dome(x,z,68,65,16,6,.2)))
def paint(x,z,slope):
    n=noise2(x,z,2.2,11)*.6+noise2(x,z,.9,12)*.4; tr=ss(2.6,.5,np.abs(x-(43-np.clip(z-34,0,80)*.09+3*np.sin(z*.07)))+(n-.5)*1.6)*(z>30); yard=(z<34)&(x>14)&(x<71)&(z>3); rut=.75+.25*np.abs(np.sin(2.2*(x-(43-np.clip(z-34,0,80)*.09+3*np.sin(z*.07)))))
    g=np.stack([.80+.45*n,.92+.35*n,.72+.25*n],-1); t=np.array([1.75,1.45,1.15])*rut[...,None] if np.ndim(x) else 1; g=g*(1-tr[...,None])+t*tr[...,None]
    return np.where(yard,'gravel','field'),np.where(yard[...,None],np.stack([.8+.4*n]*3,-1),g)
ZC,GAP,RISE,DEEP=36,264,20,8 # the valley between the farm and the wood
CLEAR+=[(11,61,2.6),(12,58,2.2),(13.5,55.5,2),(68,65,2.6),(65.5,62.5,2.2),(63.5,60,2)]+[(a+(39-a)*.0009*k,b-k,1.8) for a,b in((11,61),(68,65)) for k in range(2,28)]
# house
bx('plaster_cream',(24,0,5),(38,3.4,14),.03,.8); solid((24,0,5),(38,6,14)); bx('stone',(23.9,0,4.9),(38.1,.5,14.1),.02,1)
for s,z in((1,14.6),(-1,4.4)): quad('roof',(23.4,3.25,z) if s>0 else (38.6,3.25,z),(15.2*s,0,0),(0,3.1,-5.1*s),.9); quad('planks',(38.6,3.2,z) if s>0 else (23.4,3.2,z),(-15.2*s,0,0),(0,3.1,-5.1*s),1.5)
for x,s in((24,-1),(38,1)): V.add('plaster_cream',[[x,3.4,5],[x,3.4,14],[x,6.2,9.5]],[0,1,2] if s<0 else [0,2,1],np.tile([s,0,0.],(3,1)))
bx('brick',(34,5,8.4),(34.8,7.4,9.2),.02,.8)
for x,o in((26,True),(28.7,False),(33.6,True),(36.2,True)): window(x,14.03,0,1.0,on=o)
for z,o in((7.5,False),(11.5,True)): window(38.03,z,90,1.0,on=o)
V.box('planks',(31.2,1.05,14.03),(1.05,2.1,.08),.01); bx('stone',(30.4,0,14),(32,.16,15.2),.02,.6); lamp(31.2,2.55,14.6,WARM,5); V.box('glow_warm',(31.2,2.5,14.12),(.14,.22,.12),.02)
lamp(38.9,1.7,11.5,WARM,1.6); lamp(36.2,1.7,14.8,WARM,1.4); lamp(26,1.7,14.8,WARM,1.2)
# barn, open to the yard
for a,b in(((48,0,6),(48.2,4.2,18)),((61.8,0,6),(62,4.2,18)),((48,0,6),(62,4.2,6.2)),((48,0,17.8),(51,4.2,18)),((59,0,17.8),(62,4.2,18)),((51,3.4,17.8),(59,4.2,18))): bx('planks',a,b,.01,.9); solid(a,b)
for s,x in((1,47.3),(-1,62.7)): quad('roof',(x,4.0,18.8) if s<0 else (x,4.0,5.2),(0,0,-13.6 if s<0 else 13.6),(7.7*s,3.4,0),1.); quad('planks',(x,3.95,5.2) if s<0 else (x,3.95,18.8),(0,0,13.6 if s<0 else -13.6),(7.7*s,3.4,0),1.4)
for z,s in((6,-1),(18,1)): V.add('planks',[[48,4.2,z],[62,4.2,z],[55,7.2,z]],[0,1,2] if s>0 else [0,2,1],np.tile([0,0,float(s)],(3,1)))
V.box('glow_warm',(55,3.7,12),(.2,.2,.2),.04); V.cyl('black',(55,4.6,12),.01,1.7,1,5); lamp(55,3.5,12,WARM,9); V.box('glow_warm',(55,3.2,18.2),(.3,.14,.2),.03); lamp(55,3.0,18.7,FLOOD,9)
for x,z in((50,8),(50,9.6),(51.5,8),(60.6,8),(60.6,9.6)): put(*bale(),x,z)
put(*tractor(),57.6,9.4,150); put(*crate(1.0),53.2,7.3,10); put(*barrel(),61,16.4)
# yard
put(*van(),43,11.6,160); mast(45.5,24.5,5.2,FLOOD,26,42,18); put(*pile(6,2.6),40.2,8.0,90); put(*crate(.9),39.4,18.4,20); put(*crate(.7),40.3,18.9,-10); put(*barrel('blue'),47.2,19.2); put(*pile(5),27,20.5,8); put(*barrel(),24.8,17)
b=B(); b.box('planks',(0,1.3,0),(5,2.6,4),.02,div=.9); b.box('roof',(0,2.72,0),(5.6,.16,4.7),.02,div=.9); put(b,[(-2.5,0,-2,2.5,2.7,2,'wall')],68,26)
for x,z,r in((64,21,30),(65.6,22,80),(20,24,10),(21.4,25.2,60)): put(*bale(),x,z,r)
wallrow(14,34,40,34); wallrow(46.5,34,71,34); wallrow(14,12,14,34); wallrow(71,14,71,34)
# field between farm and wood
hedge(17,44,31,45); hedge(50,43,62,44); hedge(27,57,38,56); hedge(47,58,55,59.5); hedge(22,70,32,71)
for x,z,r in((35,40,0),(47,48,70),(57,52,20),(25,51,40),(40,63,10),(33,64,80),(53,68,30),(20,38,50)): put(*bale(),x,z,r)
wallrow(36,49,43,50,1.0)
for a in((18,46,27,53),(28,59,37,66),(44,51,54,57),(56,45,64,51),(38,68,50,76),(4,72,18,80),(8,57,14,63),(65,61,71,68),(58,74,70,82),(22,78,34,86)): grass(*a)
grass(16,35,70,70,.5,False)
VAN=[(11,61),(68,65)]; START=[(40,104),(10,104),(70,104)]
forest(150,lambda x,z:(z>74 and abs(x-(43-(z-34)*.09+3*np.sin(z*.07)))>2.2 and all(np.hypot(x-a,z-b)>3.5 for a,b in START) and all(np.hypot(x-a,z-b)>12 for a,b in VAN)) or (z<3.4) or (x<12 and z<35) or (x>74 and z<35))
