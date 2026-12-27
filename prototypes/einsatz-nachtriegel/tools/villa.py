# PROTOTYPE - NOT FOR PRODUCTION
"""Villa: geometry, colliders and baked light. usage: villa.py <assets dir> [fast]"""
import sys, json, time, numpy as np, os
from concurrent.futures import ProcessPoolExecutor
from glb import *
OUT=sys.argv[1]; FAST=len(sys.argv)>2
H=2.9; TI=.16; TE=.26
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
DW,DH=1.0,2.1
MATS={ # name: tex, uv repeats per metre, tint, roughness mul, metallic
 'plaster_grey':('plaster',.4,(.62,.64,.64),1,0),'plaster_cream':('plaster',.4,(.92,.86,.74),1,0),'plaster_warm':('plaster',.4,(.80,.66,.50),1,0),'plaster_blue':('plaster',.4,(.50,.58,.66),1,0),
 'plaster_green':('plaster',.4,(.42,.50,.42),1,0),'plaster_red':('plaster',.4,(.50,.24,.20),1,0),'ceiling':('plaster',.4,(.92,.91,.88),1,0),'walltile':('walltile',.83,(1,1,1),1,0),
 'tile_floor':('tile',.55,(1,1,1),1,0),'parquet':('parquet',.7,(1,1,1),1,0),'marble':('marble',.45,(1,1,1),1,0),'carpet_floor':('carpet',1.2,(.44,.42,.44),1,0),
 'brick':('brick',.9,(1,1,1),1,0),'concrete':('concrete',.5,(1,1,1),1,0),'ground':('ground',.35,(.62,.55,.52),.8,0),'trim':('paint',.8,(1,1,1),1,0),'wood':('wood',.9,(1,1,1),1,0),'wood_light':('wood',.9,(1.9,1.8,1.7),1,0),
 'fabric_green':('fabric',2.2,(.30,.38,.30),1,0),'fabric_grey':('fabric',2.2,(.48,.48,.50),1,0),'fabric_red':('fabric',2.2,(.46,.10,.09),1,0),'fabric_cream':('fabric',2.2,(1.15,1.08,.95),1,0),'curtain':('fabric',1.6,(.36,.30,.26),1,0),
 'leather':('leather',2.0,(.42,.24,.14),1,0),'leather_black':('leather',2.0,(.16,.15,.15),1,0),'metal':('metal',1,(1,1,1),1,.85),'steel':('metal',1,(1.25,1.25,1.25),.8,.8),'black':('polymer',2,(.12,.12,.13),.8,0),'white':('paint',.8,(1.12,1.13,1.14),.5,0),
 'brass':('metal',1,(1.15,.82,.42),.8,.9),'counter':('marble',.9,(.42,.42,.42),1.0,0),'books':('books',.95,(1,1,1),1,0),'art':('art',1,(1,1,1),1,0),'rug':('rug',1,(.85,.74,.55),1,0),'leaf':('ground',2,(1.1,1.7,1.1),.7,0),'pot':('concrete',2,(.75,.52,.42),1,0),
 'box':('fabric',.7,(1.0,.72,.46),1,0),'porcelain':('paint',.8,(1.18,1.18,1.18),.25,0),'shade':('fabric',2,(1.5,1.3,1.0),1,0),'glow_warm':('paint',1,(1,.72,.42),1,0),'glow_cool':('paint',1,(.72,.86,1),1,0),'glow_tv':('paint',1,(.35,.55,1),1,0),'fire':('paint',1,(1,.42,.12),1,0),'mirror':('metal',1,(.8,.85,.9),.08,1)}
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
    ext=(ax=='x' and c in(0,16)) or(ax=='z' and c in(0,22)); t=TE if ext else TI; sh=0
    ops=[(d[3]-DW/2,d[3]+DW/2,0,DH,'d') for d in DOORS if d[1]==ax and d[2]==c and s0<d[3]<s1]+[(w[2]-w[3]/2,w[2]+w[3]/2,w[4],w[5],'w') for w in WIN if w[0]==ax and w[1]==c and s0<w[2]<s1]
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
        solid(P(ax,c,a,y0,-.03),P(ax,c,b,y1,.03),'glass'); GLASS.append([*P(ax,c,a+j,y0+j,0),*P(ax,c,b-j,y1-j,0)])
GLASS=[]
for ax,c in(('x',0),('x',16)): wall(ax,c,-.13,22.13)
for c in(0,22): wall('z',c,-.13,16.13)
wall('x',11,0,22); wall('x',8.6,0,15); wall('x',6,15,22); wall('z',4.5,11,16); wall('z',10.5,11,16); wall('z',6,0,8.6); wall('z',9.5,0,8.6); wall('z',15,0,11)
for k,(x0,z0,x1,z1,wm,fm,_,_) in ROOMS.items():
    rect((x0,0,z1),(x1-x0,0,0),(0,0,z0-z1),fm); rect((x0,H,z0),(x1-x0,0,0),(0,0,z1-z0),'ceiling')
    # skirting and cornice around the room, cut at the doors
    for ax,c,s0,s1,sg in(('x',z0,x0,x1,1),('x',z1,x0,x1,-1),('z',x0,z0,z1,1),('z',x1,z0,z1,-1)):
        t=(TE if (ax,c) in(('x',0),('x',16),('z',0),('z',22)) else TI)/2
        cut=sorted([(d[3]-DW/2-.07,d[3]+DW/2+.07) for d in DOORS if d[1]==ax and d[2]==c and s0<d[3]<s1]); p=s0+.08
        if k!='bad':
            for a,b in cut+[(s1-.08,0)]:
                bx('trim',P(ax,c,p,0,sg*t),P(ax,c,a,.11,sg*(t+.016)),.005,.6); p=b
        bx('trim',P(ax,c,s0+.08,H-.07,sg*t),P(ax,c,s1-.08,H,sg*(t+.06)),.02,.6)
# outside
bx('concrete',(-.6,H+.03,-.6),(22.6,H+.36,16.6),.02,1.2)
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
# outside clutter, wall lamp
V.box('black',(3.05,2.2,16.2),(.14,.22,.14),.01); V.box('glow_warm',(3.05,2.12,16.24),(.09,.1,.09),.01); lamp(3.05,2.05,16.42,WARM,1.5,.08)
for x,z in((5.2,16.7),(6.0,16.75)): V.box('black',(x,.55,z),(.6,1.0,.7),.04,2,div=.4); V.box('black',(x,1.08,z),(.66,.08,.76),.03,2,div=.4); solid((x-.3,0,z-.35),(x+.3,1.1,z+.35),'soft')
for x in(-1.9,8.5,11): b,s=plant(2.,int(x)+30); V.merge(b,T((x,-.3,25.6),s=2.2))
# ---------- bake ----------
D=16 if FAST else 40
def tones(name):
    from PIL import Image; t=MATS[name]; a=np.asarray(Image.open(f'{OUT}/textures/{t[0]}_a.jpg').convert('RGB').resize((1,1)))/255.; a=(a.reshape(3)**2.2)*np.array(t[2])**2.2 if False else (a.reshape(3)**2.2)*np.array(t[2]); return np.clip(a,0,.85)
ALB={k:tones(k) for k in MATS}
VP=V.prims(); vtx=np.concatenate([p.pos for p in VP]); vn=np.concatenate([p.nrm for p in VP]); vmat=np.concatenate([[i]*len(p.pos) for i,p in enumerate(VP)]); off=np.cumsum([0]+[len(p.pos) for p in VP]); vtri=np.concatenate([p.idx.reshape(-1,3)+o for p,o in zip(VP,off)]); valb=np.array([ALB[p.mat] for p in VP])[vmat]; vem=np.array([np.array(MATS[p.mat][2])*GLOW.get(p.mat,0)*.25 for p in VP])[vmat]
glowtri=np.array([VP[m].mat in GLOW for m in vmat[vtri[:,0]]])
rt=[]; dim=[]
for o,u,v,m in RECT: rt+=[[o,o+u,o+u+v],[o,o+u+v,o+v]]; dim.append((max(2,int(np.linalg.norm(u)*D*(.4 if m=='ground' else 1))+1),max(2,int(np.linalg.norm(v)*D*(.4 if m=='ground' else 1))+1)))
rt=np.array(rt,np.float32); alltri=np.concatenate([rt,vtx[vtri]]).astype(np.float32); NR=len(rt)
occl=np.concatenate([np.ones(NR,bool),~glowtri]) # lamps' own shells do not shadow them
shade=np.array([VP[m].mat=='shade' for m in vmat[vtri[:,0]]]); 
MOON=np.array([.52,.62,.60]); MOON/=np.linalg.norm(MOON); MCOL=np.array([.42,.56,.86])*1.55; SKY=np.array([.10,.14,.22])*.55
_S={}
def scene(which):
    if which not in _S:
        from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
        s=rtcore_scene.EmbreeScene(); m=TriangleMesh(s,alltri if which=='all' else alltri[occl]); _S[which]=(s,m)
    return _S[which][0]
def direct(a):
    P,N,seed,ns=a; r=np.random.RandomState(seed); E=np.zeros((len(P),3)); s=scene('occ'); O=(P+N*.012)
    nd=N@MOON; i=np.where(nd>0)[0]
    for k in range(ns):
        d=MOON+r.randn(len(i),3)*.012; d/=np.linalg.norm(d,axis=1,keepdims=True)
        if len(i): h=s.run(O[i].astype(np.float32),d.astype(np.float32),dists=np.full(len(i),60,np.float32),query='OCCLUDED'); E[i]+=np.where(h[:,None]<0,1,0)*nd[i,None]*MCOL/ns if (h<0).any() or True else 0
    for L in LAMPS:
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
        L=np.where((w[:,1:2]>0),SKY,0.0)*np.ones((len(P),3)); L[hit]=E3[p[hit]]
        # do not count faces seen from behind (inside of solids)
        back=np.zeros(len(P),bool); back[hit]=(TN[p[hit]]*w[hit]).sum(1)>0; L[back]=0; out+=L/ns
    return out
e1=alltri[:,1]-alltri[:,0];e2=alltri[:,2]-alltri[:,0]; TN=np.cross(e1,e2)
def run(ex,f,P,N,*rest):
    n=max(1,len(P)//20000); c=np.array_split(np.arange(len(P)),n); return np.concatenate(list(ex.map(f,[(P[i],N[i],k,*rest) for k,i in enumerate(c)])))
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
    t=time.time(); print('rects',len(RECT),'verts',len(vtx),'tris',len(vtri),'lamps',len(LAMPS),'texels',sum(a*b for a,b in dim),flush=True)
    low=[(max(2,w//6),max(2,h//6)) for w,h in dim]
    with ProcessPoolExecutor(4) as ex:
        G=[grid(i,*d) for i,d in enumerate(dim)]; Ed=run(ex,direct,np.concatenate([g[0] for g in G]),np.concatenate([g[1] for g in G]),4 if FAST else 10); Evd=run(ex,direct,vtx.astype(float),vn.astype(float),6); print('direct',time.time()-t,flush=True)
        c=np.cumsum([0]+[a*b for a,b in dim]); D0=[Ed[c[i]:c[i+1]].reshape(d[1],d[0],3) for i,d in enumerate(dim)]
        lg=[grid(i,*d) for i,d in enumerate(low)]; lp=np.concatenate([g[0] for g in lg]);ln=np.concatenate([g[1] for g in lg]); lc=np.cumsum([0]+[a*b for a,b in low])
        ralb=np.array([ALB[r[3]] for r in RECT]); 
        def triL(Ir,Iv): # one radiance per triangle, coarse for walls -> split below by vertices of the low grid
            a=np.array([ (D0[i].mean((0,1))+(Ir[i].mean((0,1)) if Ir else 0)) for i in range(len(RECT))])*ralb; a=np.repeat(a,2,0); v=(Evd+(Iv if Iv is not None else 0))*valb+vem; return np.concatenate([a,v[vtri].mean(1)])
        # rects are big: replace them in the gather scene by their low-res patches
        global alltri,TN
        patches=[];pi=[]
        for i,(w,h) in enumerate(low):
            o,u,v,m=RECT[i]; w,h=max(1,w//2),max(1,h//2); pw.append((w,h))
            for y in range(h):
                for x in range(w): a=o+u*x/w+v*y/h; b=a+u/w; d=a+v/h; patches+=[[a,b,b+v/h],[a,b+v/h,d]]
        pt=np.array(patches,np.float32); alltri2=np.concatenate([pt,vtx[vtri]]).astype(np.float32)
        def pl(Ir,Iv):
            L=[]
            for i,(w,h) in enumerate(pw):
                a=D0[i]+(up(Ir[i],*dim[i]) if Ir else 0); H0,W0=a.shape[:2]; yy=np.linspace(0,H0,h+1).astype(int);xx=np.linspace(0,W0,w+1).astype(int); q=np.array([[a[yy[y]:max(yy[y]+1,yy[y+1]),xx[x]:max(xx[x]+1,xx[x+1])].mean((0,1)) for x in range(w)] for y in range(h)]).reshape(-1,3)*ralb[i]; L.append(np.repeat(q,2,0))
            v=(Evd+(Iv if Iv is not None else 0))*valb+vem; return np.concatenate(L+[v[vtri].mean(1)])
        np.save('/tmp/bake_tri.npy',alltri2)
        Ir=None;Iv=None
        for b in range(2 if FAST else 3):
            E3=pl(Ir,Iv); np.save('/tmp/bake_E.npy',E3); last=b==(1 if FAST else 2); ns=24 if FAST else (220 if last else 48)
            with ProcessPoolExecutor(4,initializer=ginit) as gx:
                R=run(gx,g2,lp,ln,ns,False); Iv=run(gx,g2,vtx.astype(float),vn.astype(float),ns if not last else 96,False); Ir=[blur(R[lc[i]:lc[i+1]].reshape(d[1],d[0],3),1) for i,d in enumerate(low)]
            print('bounce',b,time.time()-t,flush=True)
        # probes
        xs=np.arange(-3,22.6,.5);zs=np.arange(0,27.1,.5);ys=(.4,1.4); pp=np.array([[x,y,z] for y in ys for z in zs for x in xs]); 
        with ProcessPoolExecutor(4,initializer=ginit) as gx: PI=run(gx,g2,pp,np.tile([0,1.,0],(len(pp),1)),160,True)
        PD=np.zeros((len(pp),3)); 
        for n in([1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[0,1,0]): PD=PD+run(ex,direct,pp,np.tile(np.array(n,float),(len(pp),1)),3)*.3
    PR=PI*.9+PD
    A=2048; img=np.zeros((A,A,3)); x=y=sh=0; uv2=[None]*len(RECT)
    for i in sorted(range(len(RECT)),key=lambda i:-dim[i][1]):
        w,h=dim[i]
        if x+w+4>A: x=0;y+=sh;sh=0
        assert y+h+4<=A,(y,h)
        e=blur(D0[i],1)+up(Ir[i],w,h); img[y:y+h+4,x:x+w+4]=np.pad(e,((2,2),(2,2),(0,0)),'edge'); uv2[i]=(x+2,y+2,w,h); x+=w+4; sh=max(sh,h+4)
    print('atlas used',y+sh,'of',A)
    enc=lambda E:np.clip(np.sqrt(np.clip(E,0,4)/4),0,1)
    from PIL import Image; r=np.random.RandomState(0); Image.fromarray(np.clip(enc(img)*255+r.uniform(0,1,img.shape),0,255).astype(np.uint8)).save(f'{OUT}/level/lightmap.png')
    cx={}
    # chunks: one mesh per room for culling
    def key(p): 
        k=room_at(p[0],p[2]); return k or 'aussen'
    M={}
    for i,(o,u,v,m) in enumerate(RECT):
        n=np.cross(u,v);n/=np.linalg.norm(n); k=key(o+u/2+v/2+n*.4) if (o+u/2+v/2)[1]<3.2 else 'aussen'; X,Y,w,h=uv2[i]; b=M.setdefault(k,{}).setdefault(('L',m),[[],[],[],[],[],0]); p=np.array([o,o+u,o+u+v,o+v]); N=np.tile(n,(4,1)); uv=boxuv(p,N)
        l=np.array([[X,Y],[X+w,Y],[X+w,Y+h],[X,Y+h]])/A; b[0].append(p);b[1].append(N);b[2].append(uv);b[3].append(l);b[4].append(np.array([0,1,2,0,2,3])+b[5]);b[5]+=4
    Ev=enc(Evd+Iv); cen=vtx[vtri].mean(1)+vn[vtri[:,0]]*.1; ks=np.array([key(c) for c in cen])
    # door and window frames sit in two rooms at once: own mesh, never hidden
    ct=vtx[vtri].mean(1); triv=np.array([p.mat=='trim' for p in VP])[vmat[vtri[:,0]]]; ks=ks.astype(object)
    for ax,c,s0,hw in [(d[1],d[2],d[3],DW/2) for d in DOORS]+[(w[0],w[1],w[2],w[3]/2) for w in WIN]:
        al,ac=(ct[:,0],ct[:,2]) if ax=='x' else (ct[:,2],ct[:,0]); ks[triv&(np.abs(ac-c)<.24)&(np.abs(al-s0)<hw+.11)]='rahmen'
    for pi_,p in enumerate(VP):
        tr=np.where(vmat[vtri[:,0]]==pi_)[0]
        for k in set(ks[tr]):
            f=vtri[tr[ks[tr]==k]]; q,inv=np.unique(f,return_inverse=True); M.setdefault(k,{})[('V',p.mat)]=(q,inv.reshape(-1),pi_)
    ms={}
    for k,g in M.items():
        ms[k]=[]
        for (ty,m),d in g.items():
            if ty=='L': ms[k].append(Prim('L_'+m,np.concatenate(d[0]),np.concatenate(d[4]),np.concatenate(d[1]),np.concatenate(d[2]),uv2=np.concatenate(d[3])))
            else: q,inv,pi_=d; o=off[pi_]; ms[k].append(Prim('V_'+m,vtx[q],inv,vn[q],VP[pi_].uv[q-o],col=Ev[q]))
    write_glb(f'{OUT}/level/villa.glb',ms)
    json.dump({'rooms':{k:{'rect':r[:4],'floor':r[6],'name':r[7]} for k,r in ROOMS.items()},'doors':[dict(zip(('id','axis','c','s','a','b','swing','hinge'),d)) for d in DOORS],'solids':SOLID,'glass':GLASS,
      'mats':{k:{'tex':v[0],'scale':v[1],'tint':v[2],'rough':v[3],'metal':v[4],'glow':GLOW.get(k,0)} for k,v in MATS.items()},
      'probes':{'x0':-3,'z0':0,'step':.5,'nx':len(xs),'nz':len(zs),'rgb':[round(float(c),3) for c in PR.reshape(-1)]}},open(f'{OUT}/level/villa.json','w'),separators=(',',':'))
    print('done',time.time()-t)
pw=[]
def ginit():
    global alltri,TN,GE
    alltri=np.load('/tmp/bake_tri.npy'); TN=np.cross(alltri[:,1]-alltri[:,0],alltri[:,2]-alltri[:,0]); GE=np.load('/tmp/bake_E.npy'); _S.clear()
def g2(a): return gather((a[0],a[1],a[2],a[3],GE,a[4]))
if __name__=='__main__': main()
