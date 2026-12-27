# PROTOTYPE - NOT FOR PRODUCTION
"""A level: geometry, colliders and baked light. usage: LEVEL=<name in tools/levels> villa.py <assets dir> [fast]"""
import sys, json, time, numpy as np, os
from concurrent.futures import ProcessPoolExecutor
from glb import *
OUT=sys.argv[1]; FAST=len(sys.argv)>2
TI=.16; TE=.26
LEVEL=os.environ.get('LEVEL','villa'); PART=open(os.path.dirname(os.path.abspath(__file__))+f'/levels/{LEVEL}.py').read().split('#==\n'); exec(PART[0])
_g=lambda n,d:globals().get(n,d)
X1=_g('X1',22); Z1=_g('Z1',16); YARD=_g('YARD',True); OPEN=_g('OPEN',[]); TD=_g('TD',40); ZM=27 if YARD else Z1+1 # size, yard in front, openings without a door, light texels per metre
DW,DH=1.0,2.1
MATS={ # name: tex, uv repeats per metre, tint, roughness mul, metallic
 'plaster_grey':('plaster',.4,(.62,.64,.64),1,0),'plaster_cream':('plaster',.4,(.92,.86,.74),1,0),'plaster_warm':('plaster',.4,(.80,.66,.50),1,0),'plaster_blue':('plaster',.4,(.50,.58,.66),1,0),
 'plaster_green':('plaster',.4,(.42,.50,.42),1,0),'plaster_red':('plaster',.4,(.50,.24,.20),1,0),'ceiling':('plaster',.4,(.92,.91,.88),1,0),'walltile':('walltile',.5,(1,1,1),1,0),
 'tile_floor':('tile',.55,(1,1,1),1,0),'parquet':('parquet',.7,(1,1,1),1,0),'marble':('marble',.45,(1,1,1),1,0),'carpet_floor':('carpet',1.2,(.44,.42,.44),1,0),
 'brick':('brick',.9,(1,1,1),1,0),'concrete':('concrete',.5,(1,1,1),1,0),'ground':('mud',.35,(.62,.58,.54),.9,0),'trim':('paint',.8,(1,1,1),1,0),'wood':('wood',.9,(1,1,1),1,0),'wood_light':('ply',.9,(.62,.60,.58),.8,0),
 'fabric_green':('fabric',2.2,(.30,.38,.30),1,0),'fabric_grey':('fabric',2.2,(.48,.48,.50),1,0),'fabric_red':('fabric',2.2,(.46,.10,.09),1,0),'fabric_cream':('fabric',2.2,(1.15,1.08,.95),1,0),'curtain':('fabric',1.6,(.36,.30,.26),1,0),
 'leather':('leather',2.0,(.42,.24,.14),1,0),'leather_black':('leather',2.0,(.16,.15,.15),1,0),'metal':('metal',1,(1,1,1),1,.85),'steel':('metal',1,(1.25,1.25,1.25),.8,.8),'black':('polymer',2,(.12,.12,.13),.8,0),'white':('paint',.8,(1.12,1.13,1.14),.5,0),
 'brass':('metal',1,(1.15,.82,.42),.8,.9),'counter':('counter',.6,(.55,.55,.56),1.0,0),'books':('books',.95,(1,1,1),1,0),'art':('art',1,(1,1,1),1,0),'rug':('rug',1,(.85,.74,.55),1,0),'leaf':('leather',3,(.12,.24,.07),1,0),'pot':('concrete',2,(.75,.52,.42),1,0),
 'box':('card',.7,(1,1,1),1,0),'porcelain':('paint',.8,(1.18,1.18,1.18),.25,0),'shade':('fabric',2,(1.5,1.3,1.0),1,0),'glow_warm':('paint',1,(1,.72,.42),1,0),'glow_cool':('paint',1,(.72,.86,1),1,0),'glow_tv':('paint',1,(.35,.55,1),1,0),'fire':('paint',1,(1,.42,.12),1,0),'floor_paint':('concrete',.5,(.62,.62,.64),.8,0),'brick_in':('brick',.9,(.62,.58,.55),1,0),'rust':('rust',.6,(1,1,1),1,.2),'barrel':('sheet',.7,(.16,.30,.42),1,.2),'yellow':('paint',1,(.95,.62,.10),1,0),'crate':('ply',.8,(.80,.78,.74),1.1,0),'mirror':('metal',1,(.8,.85,.9),.08,1)}
MATS.update(globals().get('XMATS',{}))
GLOW={'glow_warm':3.2,'glow_cool':2.4,'glow_tv':.42,'fire':3.5,'shade':1.1}
RECT=[]; SOLID=[]; V=B(); LAMPS=[]
def rect(o,u,v,mat): # normal = u x v
    o,u,v=(np.array(a,float) for a in(o,u,v)); 
    if min(np.linalg.norm(u),np.linalg.norm(v))<.01: return
    RECT.append((o,u,v,mat))
def solid(a,b,k='wall'): 
    a,b=np.minimum(a,b),np.maximum(a,b); SOLID.append([round(float(x),3) for x in(*a,*b)]+[k])
def room_at(x,z):
    for k,r in ROOMS.items():
        if r[0]<x<r[2] and r[1]<z<r[3]: return k
# ---------- walls ----------
def P(ax,c,s,y,off): return (s,y,c+off) if ax=='x' else (c+off,y,s)
def wall(ax,c,s0,s1):
    ext=(ax=='x' and c in(0,Z1)) or(ax=='z' and c in(0,X1)); t=TE if ext else TI; sh=0
    ops=[(d[3]-DW/2,d[3]+DW/2,0,DH,'d') for d in DOORS if d[1]==ax and d[2]==c and s0<d[3]<s1]+[(w[2]-w[3]/2,w[2]+w[3]/2,w[4],w[5],'w') for w in WIN if w[0]==ax and w[1]==c and s0<w[2]<s1]+[(o[2]-o[3]/2,o[2]+o[3]/2,0,o[4],'d') for o in OPEN if o[0]==ax and o[1]==c and s0<o[2]<s1]
    perp=sorted({v for r in ROOMS.values() for v in((r[0],r[2]) if ax=='x' else(r[1],r[3])) if s0<v<s1})
    cuts=sorted({s0,s1,*perp,*[x for o in ops for x in o[:2]]}); 
    top=H+(.0 if not ext else .0)
    for a,b in zip(cuts,cuts[1:]):
        m=(a+b)/2; o=[q for q in ops if q[0]<=m<=q[1]]
        spans=[(0,H)] if not o else [(y0,y1) for y0,y1 in((0,o[0][2]),(o[0][3],H)) if y1-y0>.01]
        for y0,y1 in spans:
            for sg in(1,-1):
                pr=P(ax,c,m,0,sg*.5); r=room_at(pr[0],pr[2]); mat=ROOMS[r][4] if r else 'brick'; h=(y1-y0)
                yy1=y1+(.35 if not r and y1==H else 0)
                d=np.array(P(ax,0,b-a,0,0)); up=np.array([0,yy1-y0,0]); n=np.cross(d,up); want=P(ax,0,0,0,sg)
                if np.dot(n,want)>0: rect(P(ax,c,a,y0,sg*t/2),d,up,mat)
                else: rect(P(ax,c,b,y0,sg*t/2),-d,up,mat)
            solid(P(ax,c,a,y0,-t/2),P(ax,c,b,y1,t/2))
    for a,b,y0,y1,k in ops: frame(ax,c,a,b,y0,y1,k,t)
def bx(mat,a,b,bev=.004,div=.45,seg=1): 
    a,b=np.minimum(a,b),np.maximum(a,b); V.box(mat,(np.array(a)+b)/2,b-a,bev,seg,div=div)
def frame(ax,c,a,b,y0,y1,k,t):
    w=t/2+.012; j=.045
    for s in(a,b-j): bx('trim',P(ax,c,s,y0,-w),P(ax,c,s+j,y1,w))
    bx('trim',P(ax,c,a,y1-j,-w),P(ax,c,b,y1,w))
    for sg in(-1,1): # casing
        o0,o1=sg*(t/2),sg*(t/2+.018)
        for s in(a-.07,b): bx('trim',P(ax,c,s,y0 if k=='d' else y0-.07,o0),P(ax,c,s+.07,y1+.07,o1),.006)
        bx('trim',P(ax,c,a-.07,y1,o0),P(ax,c,b+.07,y1+.07,o1),.006)
        if k=='w': bx('trim',P(ax,c,a-.1,y0-.05,o0),P(ax,c,b+.1,y0,sg*(t/2+.07)),.008)
    if k=='w':
        bx('trim',P(ax,c,a,y0,-w),P(ax,c,b,y0+j,w)); m=(a+b)/2; bx('trim',P(ax,c,m-.025,y0,-.03),P(ax,c,m+.025,y1,.03)); ym=y0+(y1-y0)*.68; bx('trim',P(ax,c,a,ym-.02,-.03),P(ax,c,b,ym+.02,.03))
        solid(P(ax,c,a,y0,-.03),P(ax,c,b,y1,.03),'glass'); GLASS.append([*P(ax,c,a+j,y0+j,0),*P(ax,c,b-j,y1-j,0),0 if t==TE else 1])
GLASS=[]
for c in(0,Z1): wall('x',c,-.13,X1+.13)
for c in(0,X1): wall('z',c,-.13,Z1+.13)
exec(PART[1])
for k,(x0,z0,x1,z1,wm,fm,_,_) in ROOMS.items():
    rect((x0,0,z1),(x1-x0,0,0),(0,0,z0-z1),fm); rect((x0,H,z0),(x1-x0,0,0),(0,0,z1-z0),_g('CEIL','ceiling'))
    # skirting and cornice around the room, cut at the doors
    for ax,c,s0,s1,sg in(('x',z0,x0,x1,1),('x',z1,x0,x1,-1),('z',x0,z0,z1,1),('z',x1,z0,z1,-1)):
        t=(TE if (ax,c) in(('x',0),('x',Z1),('z',0),('z',X1)) else TI)/2
        cut=sorted([(d[3]-DW/2-.07,d[3]+DW/2+.07) for d in DOORS if d[1]==ax and d[2]==c and s0<d[3]<s1]+[(o[2]-o[3]/2-.07,o[2]+o[3]/2+.07) for o in OPEN if o[0]==ax and o[1]==c and s0<o[2]<s1]); p=s0+.08
        if k not in _g('BARE',('bad',)):
            for a,b in cut+[(s1-.08,0)]:
                bx('trim',P(ax,c,p,0,sg*t),P(ax,c,a,.11,sg*(t+.016)),.005,.6); p=b
        bx('trim',P(ax,c,s0+.08,H-.07,sg*t),P(ax,c,s1-.08,H,sg*(t+.06)),.02,.6)
# outside
bx('concrete',(-.6,H+.03,-.6),(X1+.6,H+.36,Z1+.6),.02,1.2)
if YARD:
    for x in np.arange(-3,9.1,3):
        for z in np.arange(16.13,27,3): rect((x,-.02,min(z+3,27)),(3,0,0),(0,0,-(min(z+3,27)-z)),'ground')
    rect((1.4,-.01,27),(1.6,0,0),(0,0,-10.87),'concrete')
    for a,b in(((-3,0,27),(12.3,2.6,27.25)),((-3.25,0,16),(-3,2.6,27.2)),((12,0,16),(12.3,2.6,27.2))): bx('brick',a,b,.01,.6); solid(a,b)
    bx('concrete',(-3.3,2.6,26.95),(12.35,2.68,27.3),.01,1); solid((-3.3,0,15.7),(-.1,2.6,16),'wall'); bx('brick',(-3.3,0,15.7),(-.1,2.6,16),.01,.6)
    bx('trim',(1.55,2.5,16.1),(2.85,2.56,17.0),.01)
# ---------- furniture ----------
def place(b,x,z,rot=0,y=0,sol=()):
    V.merge(b,T((x,y,z),(0,rot,0))); R=T((x,y,z),(0,rot,0))
    for s in sol:
        a=(R@np.array([*s[:3],1]))[:3]; c=(R@np.array([*s[3:6],1]))[:3]; solid(a,c,s[6] if len(s)>6 else 'soft')
Q=lambda b,m,a,c,bev=.006,seg=1,div=.3: b.box(m,(np.array(a,float)+c)/2,np.array(c,float)-a,bev,seg,div=div)
def sofa(w=2.1,m='fabric_green'):
    b=B(); Q(b,m,(-w/2,.12,-.42),(w/2,.30,.42),.03,2); Q(b,m,(-w/2,.2,-.46),(w/2,.84,-.24),.07,3); n=2 if w>1.3 else 1; q=(w-.36)/n
    for s in(-1,1): Q(b,m,(s*w/2-(.2 if s>0 else 0),.12,-.44),(s*w/2+(.2 if s<0 else 0),.60,.43),.06,3)
    for i in range(n):
        x=-w/2+.18+i*q; Q(b,m,(x+.004,.28,-.26),(x+q-.004,.47,.44),.05,3,.2); b.box(m,(x+q/2,.66,-.18),(q-.03,.42,.17),.07,3,M=None,div=.2)
    for x in(-w/2+.08,w/2-.08):
        for z in(-.36,.36): b.cyl('wood',(x,.06,z),.025,.12,1,10)
    b.box('fabric_red',(-w/2+.42,.64,.0),(.40,.36,.12),.055,3,div=.2,M=T((0,0,0),(-10,0,0))) if w>1.3 else 0
    return b,[(-w/2,0,-.46,w/2,.84,.44)]
def table(w,d,h,m='wood',leg=.06,th=.04):
    b=B(); Q(b,m,(-w/2,h-th,-d/2),(w/2,h,d/2),.008,2); Q(b,m,(-w/2+.06,h-th-.08,-d/2+.06),(w/2-.06,h-th,d/2-.06),.004)
    for x in(-w/2+.08,w/2-.08):
        for z in(-d/2+.08,d/2-.08): b.lathe(m,[(leg*.35,0),(leg*.4,.03),(leg*.55,h*.5),(leg*.65,h-th-.09),(leg*.65,h-th)],(x,0,z),1,12)
    return b,[(-w/2,0,-d/2,w/2,h,d/2)]
def chair(m='wood',c='fabric_green'):
    b=B(); Q(b,m,(-.22,.41,-.22),(.22,.45,.22),.008); Q(b,c,(-.21,.44,-.2),(.21,.49,.21),.022,2)
    for x in(-.19,.19): b.cyl(m,(x,.205,.19),.018,.41,1,8); b.box(m,(x,.48,-.2),(.035,.96,.035),.006)
    for y in(.62,.76,.90): b.box(m,(0,y,-.205),(.36,.07,.02),.006,div=.2)
    return b,[(-.22,0,-.22,.22,.95,.22)]
def shelf(w=1.2,h=2.1,d=.32,seed=0,m='wood',books=True):
    b=B(); r=np.random.RandomState(seed)
    for x in(-w/2,w/2-.03): Q(b,m,(x,0,-d/2),(x+.03,h,d/2),.004)
    Q(b,m,(-w/2,0,-d/2),(w/2,h,-d/2+.012),.001); n=int(h/.36)
    for i in range(n+1):
        y=.06+i*(h-.09)/n; Q(b,m,(-w/2+.03,y-.012,-d/2),(w/2-.03,y+.012,d/2),.003)
        if i<n and books:
            x=-w/2+.05; g=(h-.09)/n
            while x<w/2-.2:
                k=r.rand()
                if k<.72:
                    L=min(r.uniform(.18,.4),w/2-.05-x); hh=r.uniform(.6,.85)*g; dd=d*.72; u=r.rand()
                    pz=-d/2+.02+dd; p=np.array([[x,y+.012,pz],[x+L,y+.012,pz],[x+L,y+.012+hh,pz],[x,y+.012+hh,pz]]); b.add('books',p,[0,1,2,0,2,3],np.tile([0,0,1.],(4,1)),np.array([[u,1],[u+L,1],[u+L,0],[u,0]]))
                    p=np.array([[x,y+.012+hh,pz],[x+L,y+.012+hh,pz],[x+L,y+.012+hh,-d/2],[x,y+.012+hh,-d/2]]); b.add('fabric_cream',p,[0,1,2,0,2,3],np.tile([0,1,0.],(4,1)))
                    for X,s in((x,-1),(x+L,1)):
                        p=np.array([[X,y+.012,-d/2],[X,y+.012,pz],[X,y+.012+hh,pz],[X,y+.012+hh,-d/2]]); b.add('leather',p,[0,1,2,0,2,3] if s<0 else [0,2,1,0,3,2],np.tile([s,0,0.],(4,1)))
                    x+=L+.01
                elif k<.86: b.lathe('pot',[(0,0),(.05,0),(.075,.07),(.045,.15),(.03,.17),(.036,.19)],(x+.09,y+.012,.02),1,14); x+=.2
                else: x+=.14
    return b,[(-w/2,0,-d/2,w/2,h,d/2)]
def crates(w=1.6,seed=1):
    b,s=shelf(w,1.9,.45,m='metal',books=False); r=np.random.RandomState(seed)
    for i in range(5):
        x=-w/2+.05
        while x<w/2-.3:
            L=r.uniform(.22,.42);hh=r.uniform(.14,.3); y=.075+i*1.81/5
            if r.rand()<.78: Q(b,['box','box','white','fabric_grey'][r.randint(4)],(x,y,-.18),(min(x+L,w/2-.05),y+hh,.17),.006)
            x+=L+.03
    return b,s
def cabinet(w,h,d,m='wood',cols=2,rows=1,h0=.06,knob='brass'):
    b=B(); Q(b,m,(-w/2,h0,-d/2),(w/2,h,d/2-.02),.004); Q(b,'black',(-w/2+.03,0,-d/2+.02),(w/2-.03,h0,d/2-.07),.002)
    for i in range(cols):
        for j in range(rows):
            cw=w/cols;ch=(h-h0)/rows;x=-w/2+i*cw;y=h0+j*ch; Q(b,m,(x+.004,y+.004,d/2-.02),(x+cw-.004,y+ch-.004,d/2),.003); 
            if ch>.3: Q(b,m,(x+.06,y+.06,d/2),(x+cw-.06,y+ch-.06,d/2+.006),.005)
            b.cyl(knob,(x+cw/2 if ch<.3 else(x+cw-.05 if i%2==0 else x+.05),y+ch*.5,d/2+.022),.013,.03,2,12)
    return b,[(-w/2,0,-d/2,w/2,h,d/2)]
def lamp_floor():
    b=B(); b.lathe('brass',[(0,0),(.15,0),(.15,.015),(.02,.035),(.012,.06),(.012,1.42)],n=20); b.lathe('shade',[(.23,1.36),(.15,1.68)],n=24); b.lathe('shade',[(.15,1.68),(.23,1.36)],n=24); b.cyl('glow_warm',(0,1.5,0),.035,.09,1,12); return b,[(-.12,0,-.12,.12,1.6,.12)]
def lamp_table(m='brass',g='glow_warm'):
    b=B(); b.lathe(m,[(0,0),(.07,0),(.07,.012),(.02,.03),(.045,.11),(.05,.15),(.015,.24),(.01,.28)],n=16); b.lathe('shade',[(.14,.25),(.09,.42)],n=20); b.lathe('shade',[(.09,.42),(.14,.25)],n=20); b.cyl(g,(0,.32,0),.025,.06,1,10); return b
def plant(s=1.,seed=0):
    b=B(); r=np.random.RandomState(seed); b.lathe('pot',[(0,0),(.13,0),(.18,.3),(.2,.32),(.2,.35),(.17,.35),(.16,.3),(0,.3)],n=18)
    for i in range(15):
        a=r.uniform(0,6.28);l=r.uniform(.5,1.)*s;w=.055+.03*r.rand();p=[];nn=6
        for k in range(nn+1):
            t=k/nn; rr=.04+l*.62*t**1.4; y=.3+l*(t*1.15-.75*t*t*r.uniform(.6,1)); ww=w*np.sin(np.pi*min(1,t*.92+.06)); d=np.array([np.cos(a),0,np.sin(a)]);q=np.array([-d[2],0,d[0]]); c=d*rr+[0,y,0]; p+=[c-q*ww+[0,.02,0],c,c+q*ww+[0,.02,0]]
        I=[]
        for k in range(nn):
            for j in range(2): u=k*3+j; I+=[u,u+1,u+4,u,u+4,u+3]
        I=np.array(I); b.add('leaf',p,I); b.add('leaf',p,I.reshape(-1,3)[:,::-1].reshape(-1))
    return b,[(-.18,0,-.18,.18,.5,.18)]
def painting(w,h,k):
    b=B(); f=.05
    for a,c in(((-w/2,-h/2,0),(w/2,-h/2+f,.035)),((-w/2,h/2-f,0),(w/2,h/2,.035)),((-w/2,-h/2,0),(-w/2+f,h/2,.035)),((w/2-f,-h/2,0),(w/2,h/2,.035))): Q(b,'brass',a,c,.012,2)
    u,v=(k%2)*.5,(k//2)*.5; x,y=w/2-f,h/2-f; b.add('art',[[-x,-y,.015],[x,-y,.015],[x,y,.015],[-x,y,.015]],[0,1,2,0,2,3],np.tile([0,0,1.],(4,1)),[[u+.01,v+.49],[u+.49,v+.49],[u+.49,v+.01],[u+.01,v+.01]]); return b
def rug(w,d):
    b=B(); n=8; xs=np.linspace(-w/2,w/2,n+1);zs=np.linspace(-d/2,d/2,n+1); p=[[x,.012,z] for z in zs for x in xs]; uv=[[(x/w+.5),(z/d+.5)] for z in zs for x in xs]; I=[]
    for j in range(n):
        for i in range(n): a=j*(n+1)+i; I+=[a,a+n+1,a+n+2,a,a+n+2,a+1]
    b.add('rug',p,I,np.tile([0,1.,0],(len(p),1)),uv); return b
def curtain(w,h,m='curtain',seed=0):
    b=B(); n=int(w/.022); r=np.random.RandomState(seed); x=np.linspace(-w/2,w/2,n+1); ph=np.cumsum(r.uniform(.8,1.3,n+1))*.42; ys=np.linspace(0,h,9); p=[];
    for y in ys:
        for i in range(n+1): p.append([x[i],y,.035*np.sin(ph[i])*(1-.35*y/h)+.05])
    I=[]
    for j in range(8):
        for i in range(n): a=j*(n+1)+i; I+=[a,a+1,a+n+2,a,a+n+2,a+n+1]
    I=np.array(I); b.add(m,p,I); b.add(m,p,I.reshape(-1,3)[:,::-1].reshape(-1)); return b
def ceiling_lamp(x,z,col,I,on=True,drop=.0):
    b=B(); b.lathe('brass',[(0,H-.03),(.09,H-.03),(.09,H-.001)],n=18); b.lathe('glow_warm' if on else 'porcelain',[(0,H-.13),(.08,H-.12),(.15,H-.075),(.17,H-.03)],n=24); V.merge(b)
    if on: LAMPS.append((x,H-.2,z,*[c*I for c in col],.1)); 
    V_last=None
    return b
def lamp(x,y,z,col,I,r=.06): LAMPS.append((x,y,z,*[c*I for c in col],r))
WARM=(1,.62,.30); TUNG=(1,.72,.44); COOL=(.70,.86,1.); TVC=(.35,.55,1.)
def cl(x,z,col=TUNG,I=2.,on=True,m='glow_warm'):
    b=B(); b.lathe('brass',[(0,-.03),(.09,-.03),(.09,-.001)],(0,0,0),1,18); b.lathe(m if on else 'porcelain',[(0,-.13),(.08,-.12),(.15,-.075),(.17,-.03)],(0,0,0),1,24); V.merge(b,T((x,H,z)))
    if on: lamp(x,H-.22,z,col,I,.1)
def wallp(x,z,face,w,h,k,y=1.62): V.merge(painting(w,h,k),T((x,y,z),(0,face,0)))
def panel(x,z,I=1.,on=True,rot=0,col=COOL,m='glow_cool'):
    s=(1.2,.03,.3) if not rot else (.3,.03,1.2); V.box(m if on else 'porcelain',(x,H-.016,z),s,.004,div=.3); V.box('white',(x,H-.006,z),(s[0]+.05,.02,s[2]+.05),.004,div=.4)
    if on:
        for k in(-.35,.35): lamp(x+(k if not rot else 0),H-.13,z+(k if rot else 0),col,I*.5,.1)
def pc(b,x,z,rot=0,on=True,y=.74):
    o=B(); o.box('black',(0,.29,-.1),(.56,.34,.03),.008); o.box('glow_tv' if on else 'black',(0,.29,-.083),(.52,.30,.002),.0005); o.cyl('black',(0,.06,-.1),.02,.12,1,8); Q(o,'black',(-.12,0,-.18),(.12,.012,0),.003); Q(o,'black',(-.22,0,.08),(.22,.02,.22),.004); o.box('black',(.32,.012,.15),(.06,.025,.1),.01); b.merge(o,T((x,y,z),(0,rot,0)))
def swivel(m='fabric_grey'):
    b=B(); Q(b,m,(-.24,.44,-.24),(.24,.53,.24),.04,3); Q(b,m,(-.22,.6,-.28),(.22,1.08,-.21),.035,3); b.box('black',(0,.55,-.26),(.06,.3,.03),.008); b.cyl('steel',(0,.27,0),.028,.34,1,12)
    for k in range(5): a=k*1.2566; b.tube('black',[(0,.1,0),(np.cos(a)*.28,.05,np.sin(a)*.28)],.018,8)
    return b,[(-.24,0,-.26,.24,1.05,.24)]
exec(PART[2])
# outside clutter, wall lamp
if YARD:
    V.box('black',(3.05,2.2,16.2),(.14,.22,.14),.01); V.box('glow_warm',(3.05,2.12,16.24),(.09,.1,.09),.01); lamp(3.05,2.05,16.42,WARM,1.5,.08)
    for x,z in((5.2,16.7),(6.0,16.75)): V.box('black',(x,.55,z),(.6,1.0,.7),.04,2,div=.4); V.box('black',(x,1.08,z),(.66,.08,.76),.03,2,div=.4); solid((x-.3,0,z-.35),(x+.3,1.1,z+.35),'soft')
    for x in(-1.9,8.5,11): b,s=plant(2.,int(x)+30); V.merge(b,T((x,-.3,25.6),s=2.2))
# ---------- lamps that can be shot: tubes and bulbs close together are one fitting ----------
FIX=[]; REST=[]
for L in LAMPS:
    if L[4]<L[3]*.45: REST.append(L); continue # an open fire
    q=next((g for g in FIX if any(abs(L[1]-o[1])<.06 and np.hypot(L[0]-o[0],L[2]-o[2])<1.06 and abs(L[4]/L[3]-o[4]/o[3])<.02 for o in g)),None)
    if q is None: FIX.append([L])
    else: q.append(L)
# ---------- bake ----------
D=min(16,TD) if FAST else TD
def tones(name):
    from PIL import Image; t=MATS[name]; a=np.asarray(Image.open(f'{OUT}/textures/{t[0]}_a.jpg').convert('RGB').resize((1,1)))/255.; a=(a.reshape(3)**2.2)*np.array(t[2])**2.2 if False else (a.reshape(3)**2.2)*np.array(t[2]); return np.clip(a,0,.85)
ALB={k:tones(k) for k in MATS}
VP=V.prims(); vtx=np.concatenate([p.pos for p in VP]); vn=np.concatenate([p.nrm for p in VP]); vmat=np.concatenate([[i]*len(p.pos) for i,p in enumerate(VP)]); off_=np.cumsum([0]+[len(p.pos) for p in VP]); vtri=np.concatenate([p.idx.reshape(-1,3)+o for p,o in zip(VP,off_)]); valb=np.array([ALB[p.mat] for p in VP])[vmat]; vem=np.array([np.array(MATS[p.mat][2])*GLOW.get(p.mat,0)*.25 for p in VP])[vmat]
vfix=np.zeros(len(vtx),int); FBOX=[[[9e9]*3,[-9e9]*3] for _ in FIX] # which fitting a glowing vertex belongs to, 0 = none
_gv=np.where(np.array([VP[m].mat in GLOW for m in vmat]))[0]
if len(_gv) and FIX:
    dd=np.stack([np.min([np.linalg.norm((vtx[_gv]-np.array(o[:3]))*[1,.8,1],axis=1) for o in g],0) for g in FIX]); near=dd.argmin(0); ok=dd.min(0)<.75; ok&=np.array([VP[m].mat!='fire' for m in vmat[_gv]]); vfix[_gv[ok]]=near[ok]+1
    for i in range(len(FIX)):
        w=vtx[vfix==i+1]; FBOX[i]=[list(w.min(0)),list(w.max(0))] if len(w) else [[min(o[k] for o in FIX[i])-.05 for k in range(3)],[max(o[k] for o in FIX[i])+.05 for k in range(3)]]
glowtri=np.array([VP[m].mat in GLOW for m in vmat[vtri[:,0]]])
rt=[]; dim=[]
for o,u,v,m in RECT: rt+=[[o,o+u,o+u+v],[o,o+u+v,o+v]]; dim.append((max(2,int(np.linalg.norm(u)*D*(.4 if m=='ground' else 1))+1),max(2,int(np.linalg.norm(v)*D*(.4 if m=='ground' else 1))+1)))
rt=np.array(rt,np.float32); alltri=np.concatenate([rt,vtx[vtri]]).astype(np.float32); NR=len(rt)
occl=np.concatenate([np.ones(NR,bool),~glowtri]) # lamps' own shells do not shadow them
shade=np.array([VP[m].mat=='shade' for m in vmat[vtri[:,0]]]); 
MOON=np.array([.52,.62,.60]); MOON/=np.linalg.norm(MOON); MCOL=np.array([.42,.56,.86])*1.55; SKY=np.array([.10,.14,.22])*.55; GOLD=False
SUN=np.array(_g('SUN',(.42,.20,.885)),float); SUN/=np.linalg.norm(SUN); SCOL=np.array([1.,.50,.19])*3.5
def evening():
    """the last hour of sun: low, warm, long shadows; blue light from above"""
    global MOON,MCOL,GOLD; MOON=SUN; MCOL=SCOL; GOLD=True
def sky(w):
    if not GOLD: return np.where(w[:,1:2]>0,SKY,0.0)*np.ones((len(w),3))
    y=np.clip(w[:,1:2],0,1); t=np.clip(w@SUN,0,1)[:,None]; c=np.array([.62,.44,.32])*(1-y)**2.5+np.array([.20,.27,.40])*(1-(1-y)**2.5)+np.array([1.,.52,.20])*(t**6*.9+t**40*2.)
    return np.where(w[:,1:2]>0,c*.62,np.array([.16,.11,.07]))
_S={}
def scene(which):
    if which not in _S:
        from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
        s=rtcore_scene.EmbreeScene(); m=TriangleMesh(s,alltri if which=='all' else alltri[occl]); _S[which]=(s,m)
    return _S[which][0]
def direct(a):
    P,N,seed,ns,lamps,sun=a; r=np.random.RandomState(seed); E=np.zeros((len(P),3)); s=scene('occ'); O=(P+N*.012)
    nd=N@MOON; i=np.where(nd>0)[0]
    for k in range(ns if sun else 0):
        d=MOON+r.randn(len(i),3)*.012; d/=np.linalg.norm(d,axis=1,keepdims=True)
        if len(i): h=s.run(O[i].astype(np.float32),d.astype(np.float32),dists=np.full(len(i),60,np.float32),query='OCCLUDED'); E[i]+=np.where(h[:,None]<0,1,0)*nd[i,None]*MCOL/ns if (h<0).any() or True else 0
    for L in lamps:
        c=np.array(L[:3]); I=np.array(L[3:6]); d=c-P; r2=(d*d).sum(1); i=np.where((r2<81)&((d*N).sum(1)>0))[0]
        if not len(i): continue
        for k in range(ns):
            q=c+r.randn(len(i),3)*L[6]*.6-O[i]; l=np.linalg.norm(q,axis=1); q/=l[:,None]; cs=np.clip((q*N[i]).sum(1),0,None)
            h=s.run(O[i].astype(np.float32),q.astype(np.float32),dists=(l-.02).astype(np.float32),query='OCCLUDED')
            E[i]+=(h<0)[:,None]*(cs/(l*l+.02))[:,None]*I/ns
    return E
def gather(a):
    P,N,seed,ns,E3,full=a; r=np.random.RandomState(seed); s=scene('all'); out=np.zeros((len(P),3)); O=P+N*.012
    t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]); T1=np.cross(t,N); T1/=np.linalg.norm(T1,axis=1,keepdims=True)+1e-9; T2=np.cross(N,T1)
    for k in range(ns):
        u=(k+r.rand(len(P)))/ns; ph=2*np.pi*((k*.618034+r.rand())%1+r.rand(len(P))*.15); 
        if full: z=1-2*u; q=np.sqrt(np.clip(1-z*z,0,1)); w=np.stack([q*np.cos(ph),z,q*np.sin(ph)],1)
        else: q=np.sqrt(u); w=T1*(q*np.cos(ph))[:,None]+T2*(q*np.sin(ph))[:,None]+N*np.sqrt(1-u)[:,None]
        h=s.run(O.astype(np.float32),w.astype(np.float32),output=True); p=h['primID']; hit=p>=0; 
        L=sky(w); L[hit]=E3[p[hit]]
        # do not count faces seen from behind (inside of solids)
        back=np.zeros(len(P),bool); back[hit]=(TN[p[hit]]*w[hit]).sum(1)>0; L[back]=0; out+=L/ns
    return out
e1=alltri[:,1]-alltri[:,0];e2=alltri[:,2]-alltri[:,0]; TN=np.cross(e1,e2)
def run(ex,f,P,N,*rest):
    n=max(1,len(P)//20000); c=np.array_split(np.arange(len(P)),n); return np.concatenate(list(ex.map(f,[(P[i],N[i],k,*rest) for k,i in enumerate(c)])))
def sunny(a):
    P,N,seed=a; r=np.random.RandomState(seed); s=scene('occ'); v=np.zeros(len(P))
    for k in range(8): d=SUN+r.randn(len(P),3)*.02; d/=np.linalg.norm(d,axis=1,keepdims=True); v+=(s.run((P+r.uniform(-.12,.12,P.shape)).astype(np.float32),d.astype(np.float32),dists=np.full(len(P),60,np.float32),query='OCCLUDED')<0)/8
    return v
def grid(i,w,h):
    o,u,v,m=RECT[i]; a=(np.arange(w)+.5)/w; b=(np.arange(h)+.5)/h; A,Bb=np.meshgrid(a,b); p=o+A.reshape(-1,1)*u+Bb.reshape(-1,1)*v; n=np.cross(u,v); n/=np.linalg.norm(n); return p,np.tile(n,(len(p),1))
def blur(a,k=1):
    for ax in(0,1):
        p=np.pad(a,[(1,1) if x==ax else (0,0) for x in range(3)],'edge'); s=lambda i:p[i:p.shape[0]-2+i] if ax==0 else p[:,i:p.shape[1]-2+i]; a=.25*s(0)+.5*s(1)+.25*s(2)
    return a if k<=1 else blur(a,k-1)
def up(a,w,h):
    H0,W0=a.shape[:2]; y=np.clip((np.arange(h)+.5)/h*H0-.5,0,H0-1);x=np.clip((np.arange(w)+.5)/w*W0-.5,0,W0-1); y0=y.astype(int);x0=x.astype(int);y1=np.minimum(y0+1,H0-1);x1=np.minimum(x0+1,W0-1);fy=(y-y0)[:,None,None];fx=(x-x0)[None,:,None]
    return (a[y0][:,x0]*(1-fx)+a[y0][:,x1]*fx)*(1-fy)+(a[y1][:,x0]*(1-fx)+a[y1][:,x1]*fx)*fy
def main():
    t=time.time(); print(LEVEL,'rects',len(RECT),'verts',len(vtx),'tris',len(vtri),'lamps',len(LAMPS),'fittings',len(FIX),'texels',sum(a*b for a,b in dim),flush=True)
    low=[(max(2,w//6),max(2,h//6)) for w,h in dim]; rooms=list(ROOMS)
    xs=np.arange(-3,X1+.6,.5);zs=np.arange(0,ZM+.1,.5);ys=(.4,1.4); pp=np.array([[x,y,z] for y in ys for z in zs for x in xs]); half=len(pp)//2
    G=[grid(i,*d) for i,d in enumerate(dim)]; GP=np.concatenate([g[0] for g in G]); GN=np.concatenate([g[1] for g in G]); c=np.cumsum([0]+[a*b for a,b in dim])
    lg=[grid(i,*d) for i,d in enumerate(low)]; lp=np.concatenate([g[0] for g in lg]);ln=np.concatenate([g[1] for g in lg]); lc=np.cumsum([0]+[a*b for a,b in low])
    ralb=np.array([ALB[r[3]] for r in RECT])
    # rects are big: replace them in the gather scene by their low-res patches
    global alltri,TN
    patches=[]
    for i,(w,h) in enumerate(low):
        o,u,v,m=RECT[i]; w,h=max(1,w//2),max(1,h//2); pw.append((w,h))
        for y in range(h):
            for x in range(w): a=o+u*x/w+v*y/h; b=a+u/w; d=a+v/h; patches+=[[a,b,b+v/h],[a,b+v/h,d]]
    np.save(f'/tmp/bake_tri_{LEVEL}.npy',np.concatenate([np.array(patches,np.float32),vtx[vtri]]).astype(np.float32))
    def probes(ex,P,lamps,sun,n=3):
        q=np.zeros((len(P),3))
        for d in([1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[0,1,0]): q=q+run(ex,direct,P,np.tile(np.array(d,float),(len(P),1)),n,lamps,sun)*.3
        return q
    def solve(lamps,em,bounces,n1,n2,nd):
        """all light in the building with these lamps burning"""
        with ProcessPoolExecutor(4) as ex: Ed=run(ex,direct,GP,GN,nd,lamps,True); Evd=run(ex,direct,vtx.astype(float),vn.astype(float),6,lamps,True); PD=probes(ex,pp,lamps,not GOLD)
        print('direct',round(time.time()-t),flush=True); D0=[Ed[c[i]:c[i+1]].reshape(d[1],d[0],3) for i,d in enumerate(dim)]
        def pl(Ir,Iv):
            L=[]
            for i,(w,h) in enumerate(pw):
                a=D0[i]+(up(Ir[i],*dim[i]) if Ir else 0); H0,W0=a.shape[:2]; yy=np.linspace(0,H0,h+1).astype(int);xx=np.linspace(0,W0,w+1).astype(int); q=np.array([[a[yy[y]:max(yy[y]+1,yy[y+1]),xx[x]:max(xx[x]+1,xx[x+1])].mean((0,1)) for x in range(w)] for y in range(h)]).reshape(-1,3)*ralb[i]; L.append(np.repeat(q,2,0))
            v=(Evd+(Iv if Iv is not None else 0))*valb+em; return np.concatenate(L+[v[vtri].mean(1)])
        Ir=None;Iv=None
        for b in range(bounces):
            np.save(f'/tmp/bake_E_{LEVEL}.npy',pl(Ir,Iv)); last=b==bounces-1; ns=n2 if last else n1
            with ProcessPoolExecutor(4,initializer=ginit) as gx:
                R=run(gx,g2,lp,ln,ns,False); Iv=run(gx,g2,vtx.astype(float),vn.astype(float),min(ns,96),False); Ir=[blur(R[lc[i]:lc[i+1]].reshape(d[1],d[0],3),1) for i,d in enumerate(low)]
                if last: PI=run(gx,g2,pp,np.tile([0,1.,0],(len(pp),1)),160,True)
            print('bounce',b,round(time.time()-t),flush=True)
        return [blur(D0[i],1)+up(Ir[i],*dim[i]) for i in range(len(RECT))],Evd+Iv,PI*.9+PD
    A=2048; uv2=[None]*len(RECT); order=sorted(range(len(RECT)),key=lambda i:-dim[i][1]); x=y=sh_=0
    for i in order:
        w,h=dim[i]
        if x+w+4>A: x=0;y+=sh_;sh_=0
        assert y+h+4<=A,(y,h)
        uv2[i]=(x+2,y+2,w,h); x+=w+4; sh_=max(sh_,h+4)
    print('atlas used',y+sh_,'of',A)
    from PIL import Image; import base64
    lum=lambda E:E@[.3,.6,.1]; enc=lambda E:np.clip(np.sqrt(np.clip(E,0,4)/4),0,1); VH=int(np.ceil(len(vtx)/1024)); vuv=np.stack([(np.arange(len(vtx))%1024+.5)/1024,(np.arange(len(vtx))//1024+.5)/VH],1)
    def bake(tag,dimmer):
        """light with and without lamps -> two pictures (walls, vertices) and the light of the places in between"""
        LL=[(*l[:3],l[3]*dimmer,l[4]*dimmer,l[5]*dimmer,l[6]) for l in LAMPS]
        on=solve(LL,vem*dimmer,*((2,24,24,4) if FAST else (3,48,220,10)))
        off=solve([],vem*(vfix==0)[:,None]*dimmer,*((1,24,24,2) if FAST else (2,40,120,6))) # moon or sun and sky only, for rooms whose lamps are shot
        with ProcessPoolExecutor(4) as ex: # how much of the light at each place comes from which fitting
            P1=pp[half:]; rk=np.array([rooms.index(k) if (k:=room_at(p[0],p[2])) else -1 for p in P1]); own=[]
            for g in FIX+([REST] if REST else []):
                q=np.zeros(len(P1)); ctr=np.mean([o[:3] for o in g],0); i=np.where(np.hypot(P1[:,0]-ctr[0],P1[:,2]-ctr[2])<9.5)[0]
                if len(i): q[i]=probes(ex,P1[i],g,False,2)@[.3,.6,.1]
                m=np.array([q[rk==k].mean() if (rk==k).any() else 0 for k in range(len(rooms))]+[0]); own.append(q+.45*m[rk])
        nz,nx=len(zs),len(xs); own=np.array(own).reshape(-1,nz,nx) if own else np.zeros((0,nz,nx)); bad=(rk<0).reshape(nz,nx)&(np.array([-.3<p[0]<X1+.3 and p[2]<Z1+.3 for p in P1]).reshape(nz,nx))
        good=(~bad).astype(float); sh=lambda a,y,x:np.pad(a,1)[1+y:1+y+nz,1+x:1+x+nx]; cnt=sum(sh(good,y,x) for y in(-1,0,1) for x in(-1,0,1))+1e-9
        own=np.array([np.where(bad,sum(sh(o*good,y,x) for y in(-1,0,1) for x in(-1,0,1))/cnt,o) for o in own]); frac=own/np.maximum(own.sum(0),1e-5) if len(own) else own
        img=np.zeros((A,A,4)); rr=np.random.RandomState(0)
        for i in order:
            x,y,w,h=uv2[i]; e=np.concatenate([on[0][i],lum(off[0][i])[...,None]],2); img[y-2:y+h+2,x-2:x+w+2]=np.pad(e,((2,2),(2,2),(0,0)),'edge')
        Image.fromarray(np.clip(enc(img)*255+rr.uniform(0,1,img.shape),0,255).astype(np.uint8),'RGBA').save(f'{OUT}/level/{LEVEL}{tag}_light.png')
        ve=np.concatenate([enc(on[1]),enc(lum(off[1]))[:,None]],1); q=np.zeros((VH*1024,4)); q[:len(ve)]=ve; Image.fromarray((q.reshape(VH,1024,4)*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/level/{LEVEL}{tag}_v.png')
        lj=[]
        for i,g in enumerate(FIX):
            q=np.round(frac[i]*255).astype(np.uint8); q[q<3]=0; yy,xx=np.where(q>0); z0,z1,x0,x1=(yy.min(),yy.max()+1,xx.min(),xx.max()+1) if len(yy) else (0,1,0,1)
            lj.append({'a':[round(float(v)-.04,3) for v in FBOX[i][0]],'b':[round(float(v)+.04,3) for v in FBOX[i][1]],'r':[int(x0),int(z0),int(x1-x0),int(z1-z0)],'f':base64.b64encode(q[z0:z1,x0:x1].tobytes()).decode()})
        o=off[1]; w=np.maximum(lum(o),1e-6); mt=(o*1.0).mean(0)/w.mean()
        J={'lamps':lj,'off_tint':[round(float(v),3) for v in mt],'probes':{'x0':-3,'z0':0,'step':.5,'nx':nx,'nz':nz,'rgb':[round(float(v),3) for v in on[2].reshape(-1)],'off':[round(float(v),4) for v in lum(off[2])]}}
        if GOLD:
            with ProcessPoolExecutor(4) as ex: J['sun']={'dir':[round(float(v),4) for v in SUN],'col':[float(v) for v in SCOL],'vis':[round(float(v),2) for v in run(ex,sunny,pp,pp*0)]}
        return J
    night=bake('',1.); evening(); gold=bake('_gold',.5)
    json.dump(gold,open(f'{OUT}/level/{LEVEL}_gold.json','w'),separators=(',',':'))
    # chunks: one mesh per room for culling
    def key(p): 
        k=room_at(p[0],p[2]); return k or 'aussen'
    M={}
    for i,(o,u,v,m) in enumerate(RECT):
        n=np.cross(u,v);n/=np.linalg.norm(n); k=key(o+u/2+v/2+n*.4) if (o+u/2+v/2)[1]<H+.3 else 'aussen'; X,Y,w,h=uv2[i]; b=M.setdefault(k,{}).setdefault(('L',m),[[],[],[],[],[],0]); p=np.array([o,o+u,o+u+v,o+v]); N=np.tile(n,(4,1)); uv=boxuv(p,N)
        l=np.array([[X,Y],[X+w,Y],[X+w,Y+h],[X,Y+h]])/A; b[0].append(p);b[1].append(N);b[2].append(uv);b[3].append(l);b[4].append(np.array([0,1,2,0,2,3])+b[5]);b[5]+=4
    cen=vtx[vtri].mean(1)+vn[vtri[:,0]]*.1; ks=np.array([key(c) for c in cen])
    # door and window frames sit in two rooms at once: own mesh, never hidden
    ct=vtx[vtri].mean(1); triv=np.array([p.mat=='trim' for p in VP])[vmat[vtri[:,0]]]; ks=ks.astype(object)
    for ax,c_,s0,hw in [(d[1],d[2],d[3],DW/2) for d in DOORS]+[(w[0],w[1],w[2],w[3]/2) for w in list(WIN)+OPEN]:
        al,ac=(ct[:,0],ct[:,2]) if ax=='x' else (ct[:,2],ct[:,0]); ks[triv&(np.abs(ac-c_)<.24)&(np.abs(al-s0)<hw+.11)]='rahmen'
    for pi_,p in enumerate(VP):
        tr=np.where(vmat[vtri[:,0]]==pi_)[0]
        for k in set(ks[tr]):
            f=vtri[tr[ks[tr]==k]]; q,inv=np.unique(f,return_inverse=True); M.setdefault(k,{})[('V',p.mat)]=(q,inv.reshape(-1),pi_)
    ms={}
    for k,g in M.items():
        ms[k]=[]
        for (ty,m),d in g.items():
            if ty=='L': ms[k].append(Prim('L_'+m,np.concatenate(d[0]),np.concatenate(d[4]),np.concatenate(d[1]),np.concatenate(d[2]),uv2=np.concatenate(d[3])))
            else: q,inv,pi_=d; o=off_[pi_]; ms[k].append(Prim('V_'+m,vtx[q],inv,vn[q],VP[pi_].uv[q-o],col=np.repeat(((vfix[q]+.5)/128)[:,None],3,1) if m in GLOW else None,uv2=vuv[q]))
    write_glb(f'{OUT}/level/{LEVEL}.glb',ms)
    links=[]
    for ax,c_,s0,*q in list(WIN)+OPEN:
        a,b=[(room_at(p[0],p[2]) or 'aussen') for p in(P(ax,c_,s0,0,.5),P(ax,c_,s0,0,-.5))]
        if a!=b and (not YARD or 'aussen' not in(a,b)): links.append(sorted((a,b)))
    LUM=_g('LUM',{}); used={p.mat for p in VP}|{r[3] for r in RECT}
    json.dump({'rooms':{k:{'rect':r[:4],'floor':r[6],'name':r[7]} for k,r in ROOMS.items()},'doors':[dict(zip(('id','axis','c','s','a','b','swing','hinge'),d)) for d in DOORS],'solids':SOLID,'glass':GLASS,'h':H,'yard':YARD,'links':[list(l) for l in sorted({tuple(l) for l in links})],**night,
      'grid':[int((X1+4)/.25),int(ZM/.25)+2],'mats':{k:{'tex':v[0],'scale':v[1],'tint':v[2],'rough':v[3],'metal':v[4],'glow':GLOW.get(k,0),'lum':LUM.get(k,0)} for k,v in MATS.items() if k in used}},open(f'{OUT}/level/{LEVEL}.json','w'),separators=(',',':'))
    print('done',time.time()-t)
pw=[]
def ginit():
    global alltri,TN,GE
    alltri=np.load(f'/tmp/bake_tri_{LEVEL}.npy'); TN=np.cross(alltri[:,1]-alltri[:,0],alltri[:,2]-alltri[:,0]); GE=np.load(f'/tmp/bake_E_{LEVEL}.npy'); _S.clear()
def g2(a): return gather((a[0],a[1],a[2],a[3],GE,a[4]))
if __name__=='__main__': main()
