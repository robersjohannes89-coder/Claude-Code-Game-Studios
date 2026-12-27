# PROTOTYPE - NOT FOR PRODUCTION
"""A part of town: streets, blocks and houses that can be entered, light baked into the vertices, lamps indoors can be shot.
usage: LEVEL=viertel stadt.py <assets dir>"""
import sys, os, json, time, base64, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); LEVEL=os.environ.setdefault('LEVEL','viertel')
F=open(HERE+'/field.py').read(); exec(F[F.index('import sys'):F.index("exec(open(HERE+f'/levels/")])
TI=.16; TE=.26; DW,DH=1.0,2.1; H=3.0; ROOMS={}; DOORS=[]; WIN=[]; OPEN=[]; GLASS=[]; HOUSES=[]; ALL=B(); IN=[] # IN: lamps indoors
S=open(HERE+'/villa.py').read(); cutout=lambda a,b:S[S.index(a):S.index(b,S.index(a))]
exec(cutout('def P(ax','def wall(')); exec(cutout('def frame(','GLASS=[]')); exec(cutout('# ---------- furniture','exec(PART[2])').replace('place(b,x,z','place(b,x,z'))
YARD=False; hat=lambda x,z:0.; LUM={}
def lamp(x,y,z,c,I,r=.12):
    (IN if room_at(x,z) and y<H else LAMPS).append((x,y,z,*[q*I for q in c],r))
def room_at(x,z):
    for k,r in ROOMS.items():
        if r[0]<x<r[2] and r[1]<z<r[3]: return k
def pt(f,x,z,rot=0,y=0): b,s=f; place(b,x,z,rot,y,sol=s)
def face(ax,c,a,b,y0,y1,sg,mat,step):
    if b-a<.01 or y1-y0<.01: return
    d=np.array(P(ax,0,b-a,0,0)); up=np.array([0,y1-y0,0]); n=np.cross(d,up); want=np.array(P(ax,0,0,0,sg))
    if n@want>0: quad(mat,P(ax,c,a,y0,0),d,up,step)
    else: quad(mat,P(ax,c,b,y0,0),-d,up,step)
def pb(m,a,b,step=2.5,only=None):
    """a plain box without rounded edges, for everything seen from afar"""
    a,b=np.minimum(a,b).astype(float),np.maximum(a,b).astype(float); d=b-a
    for k in range(3):
        i,j=(k+1)%3,(k+2)%3; u=np.zeros(3); v=np.zeros(3); u[i]=d[i]; v[j]=d[j]; o=a.copy(); o[k]=b[k]
        if only is None or (k,1) in only: quad(m,o,u,v,step)
        if only is None or (k,-1) in only: quad(m,a,v,u,step)
def pane(ax,c,s,y,w,h,sg,on):
    """a window high up that nobody looks through: frame and pane, few triangles"""
    n_=2 if ax=='x' else 0; f=lambda a,b,u,v,o0,o1,m:pb(m,P(ax,c,a,u,sg*o0),P(ax,c,b,v,sg*o1),2.5,((n_,sg),(1,-1))+(((2-n_,1),(2-n_,-1)) if v-u>.3 else ((1,1),)))
    face(ax,c+sg*.02,s-w/2,s+w/2,y,y+h,sg,on if on else 'dunkel',3)
    f(s-w/2-.07,s-w/2,y-.05,y+h+.07,0,.06,'sims'); f(s+w/2,s+w/2+.07,y-.05,y+h+.07,0,.06,'sims'); f(s-w/2,s+w/2,y+h,y+h+.07,0,.06,'sims'); f(s-w/2-.1,s+w/2+.1,y-.08,y,0,.12,'sims'); f(s-.02,s+.02,y,y+h,0,.045,'sims')
def storeys(x0,z0,x1,z1,y0,Hb,seed,base=0,step=2.4,skip=''):
    r=np.random.RandomState(seed); n=int((Hb-y0-.5)/2.9)
    for ax,c,a,b,sg,k in(('x',z0,x0,x1,-1,'n'),('x',z1,x0,x1,1,'s'),('z',x0,z0,z1,-1,'w'),('z',x1,z0,z1,1,'o')):
        if k in skip: continue
        m=max(1,int((b-a-.8)/step)); q=(b-a)/m
        for j in range(n):
            for i in range(m): u=r.rand(); pane(ax,c,a+q*(i+.5),y0+.85+j*2.9,1.05,1.4,sg,'fenster' if u<.13 else 'vorhang' if u<.3 else None)
def roof(x0,z0,x1,z1,Hb,mat):
    quad('dach',(x0,Hb,z1),(x1-x0,0,0),(0,0,z0-z1),3)
    for a,b in(((x0-.12,Hb-.1,z0-.12),(x1+.12,Hb+.5,z0+.2)),((x0-.12,Hb-.1,z1-.2),(x1+.12,Hb+.5,z1+.12)),((x0-.12,Hb-.1,z0+.2),(x0+.2,Hb+.5,z1-.2)),((x1-.2,Hb-.1,z0+.2),(x1+.12,Hb+.5,z1-.2))): bx(mat,a,b,.02,3)
def block(x0,z0,x1,z1,Hb,mat,seed,skip='',low=True):
    """a house without a way in"""
    HOUSES.append((x0,z0,x1,z1)); solid((x0,0,z0),(x1,Hb,z1)); skip+='w'*(x0<=X0)+'o'*(x1>=X1)+'n'*(z0<=Z0)+'s'*(z1>=Z1); r=np.random.RandomState(seed+99)
    for ax,c,a,b,sg,k in(('x',z0,x0,x1,-1,'n'),('x',z1,x0,x1,1,'s'),('z',x0,z0,z1,-1,'w'),('z',x1,z0,z1,1,'o')):
        if k in skip: continue
        face(ax,c,a,b,0,3.2,sg,mat,.9); face(ax,c,a,b,3.2,Hb,sg,mat,1.8); pb('sockel',P(ax,c,a,0,0),P(ax,c,b,.45,sg*.05)); pb('sims',P(ax,c,a,3.1,0),P(ax,c,b,3.25,sg*.08))
        if low: # shutters, doors and dark shop fronts at street level
            m=max(1,int((b-a)/3.2)); q=(b-a)/m
            for i in range(m):
                s=a+q*(i+.5); u=r.rand()
                if u<.45:
                    for j in range(11): pb('rollo',P(ax,c,s-1.05,.1+j*.2,0),P(ax,c,s+1.05,.285+j*.2,sg*.05))
                    pb('sims',P(ax,c,s-1.15,2.3,0),P(ax,c,s+1.15,2.62,sg*.14))
                elif u<.65: bx('wood',P(ax,c,s-.5,.05,0),P(ax,c,s+.5,2.15,sg*.05),.01,.7); pb('sims',P(ax,c,s-.6,2.15,0),P(ax,c,s+.6,2.27,sg*.07)); bx('stone',P(ax,c,s-.7,0,0),P(ax,c,s+.7,.12,sg*.45),.01,1)
                else: pane(ax,c,s,.95,1.2,1.4,sg,None)
    storeys(x0,z0,x1,z1,3.2,Hb,seed,skip=skip); roof(x0,z0,x1,z1,Hb,mat)
def house(rooms,doors,win,opens,Hb,mat,seed):
    """a house with rooms: walls with openings from the edges the rooms share"""
    ROOMS.update(rooms); DOORS.extend(doors); WIN.extend(win); OPEN.extend(opens); R=list(rooms.values()); X0_,Z0_,X1_,Z1_=min(r[0] for r in R),min(r[1] for r in R),max(r[2] for r in R),max(r[3] for r in R); HOUSES.append((X0_,Z0_,X1_,Z1_))
    for ax,i0,i1 in(('x',0,1),('z',1,0)):
        for c in sorted({v for r in R for v in(r[i1],r[i1+2])}):
            pts=sorted({v for r in R for v in(r[i0],r[i0+2])}); seg=[]
            for a,b in zip(pts,pts[1:]):
                q=[room_at(*(P(ax,c,(a+b)/2,0,o)[k] for k in(0,2))) for o in(.3,-.3)]
                if q[0]==q[1]: continue
                if seg and seg[-1][2]==q and abs(seg[-1][1]-a)<1e-6: seg[-1][1]=b
                else: seg.append([a,b,q])
            for a,b,q in seg:
                ext=None in q; t=TE if ext else TI; ops=[(d[3]-DW/2,d[3]+DW/2,0,DH,'d') for d in doors if d[1]==ax and d[2]==c and a<d[3]<b]+[(w[2]-w[3]/2,w[2]+w[3]/2,w[4],w[5],'w') for w in win if w[0]==ax and w[1]==c and a<w[2]<b]+[(o[2]-o[3]/2,o[2]+o[3]/2,0,o[4],'d') for o in opens if o[0]==ax and o[1]==c and a<o[2]<b]
                cuts=sorted({a,b,*[x for o in ops for x in o[:2]]})
                for u,v in zip(cuts,cuts[1:]):
                    o=[p for p in ops if p[0]<=(u+v)/2<=p[1]]; sp=[(0,H)] if not o else [(y0,y1) for y0,y1 in((0,o[0][2]),(o[0][3],H)) if y1-y0>.01]
                    for y0,y1 in sp:
                        for sg,k in((1,q[0]),(-1,q[1])):
                            if k: face(ax,c+sg*t/2,u,v,y0,y1,sg,ROOMS[k][4],.45)
                            else: face(ax,c+sg*t/2,u-(.13 if u==a else 0),v+(.13 if v==b else 0),y0,y1 if y1<H else H+.05,sg,mat,.9)
                        solid(P(ax,c,u-(.13 if ext and u==a else 0),y0,-t/2),P(ax,c,v+(.13 if ext and v==b else 0),y1 if y1<H else (Hb if ext else H),t/2))
                for u,v,y0,y1,k in ops: frame(ax,c,u,v,y0,y1,k,t)
                if ext:
                    sg=1 if q[0] is None else -1; face(ax,c+sg*.13,a-.13,b+.13,H+.05,Hb,sg,mat,1.8); pb('sims',P(ax,c,a-.13,H+.05,sg*.12),P(ax,c,b+.13,H+.2,sg*.21))
    for k,r in rooms.items():
        quad(r[5],(r[0],0,r[3]),(r[2]-r[0],0,0),(0,0,r[1]-r[3]),.3); quad('ceiling',(r[0],H,r[1]),(r[2]-r[0],0,0),(0,0,r[3]-r[1]),.6)
        for ax,c,a,b,sg in(('x',r[1],r[0],r[2],1),('x',r[3],r[0],r[2],-1),('z',r[0],r[1],r[3],1),('z',r[2],r[1],r[3],-1)):
            p=a+.08
            for u,v in sorted([(d[3]-.57,d[3]+.57) for d in doors if d[1]==ax and d[2]==c and a<d[3]<b]+[(o[2]-o[3]/2-.07,o[2]+o[3]/2+.07) for o in opens if o[0]==ax and o[1]==c and a<o[2]<b])+[(b-.08,0)]:
                if u-p>.05: bx('trim',P(ax,c,p,0,sg*.08),P(ax,c,u,.1,sg*.15),.004,.8)
                p=v
    storeys(X0_-.13,Z0_-.13,X1_+.13,Z1_+.13,H+.2,Hb,seed); roof(X0_-.13,Z0_-.13,X1_+.13,Z1_+.13,Hb,mat)
def slamp(x,z,dx,dz,I=15,on=True):
    V.cyl('black',(x,2.9,z),.055,5.8,1,8); V.cyl('black',(x,.35,z),.1,.7,1,8); V.tube('black',[(x,5.7,z),(x+dx*.5,6.0,z+dz*.5),(x+dx*1.5,6.05,z+dz*1.5)],.035,6); solid((x-.09,0,z-.09),(x+.09,5.8,z+.09))
    c=np.array([x+dx*1.6,6.0,z+dz*1.6]); bx('black',c-[.22,0,.22],c+[.22,.1,.22],.03); bx('glow_strasse' if on else 'dunkel',c-[.16,.05,.16],c+[.16,0,.16],.01)
    if on: lamp(c[0],5.8,c[2],(1,.70,.40),I,.1)
def sedan(m='lack_grau'):
    b=B(); M=T((0,0,0),(0,-90,0)); b.prism(m,[(-2.2,.38),(2.15,.38),(2.27,.55),(2.2,.78),(1.15,.92),(-1.55,.96),(-2.2,.9),(-2.28,.6)],-.88,.88,.05,M); b.prism(m,[(.42,1.40),(-.75,1.42),(-1.1,1.36),(-1.72,.95),(1.18,.91)],-.72,.72,.05,M)
    for s in(-1,1): b.prism('scheibe',[(.98,.96),(.38,1.33),(-.18,1.35),(-.18,.97)],s*.735-.006,s*.735+.006,.002,M); b.prism('scheibe',[(-.26,.97),(-.26,1.35),(-.78,1.35),(-1.4,.98)],s*.735-.006,s*.735+.006,.002,M); b.box('white',(s*.62,.70,2.24),(.34,.13,.05),.015); b.box('ruecklicht',(s*.64,.75,-2.24),(.32,.13,.05),.015); [wheel(b,s*.8,z,.32,.2) for z in(1.35,-1.38)]; b.box(m,(s*.95,.98,.72),(.14,.1,.08),.02)
    for p in([[-.62,.945,1.13],[.62,.945,1.13],[.56,1.385,.45],[-.56,1.385,.45]],[[.62,.985,-1.70],[-.62,.985,-1.70],[-.56,1.375,-1.12],[.56,1.375,-1.12]]): b.add('scheibe',np.array(p)+[0,.02,0],[0,1,2,0,2,3])
    b.box('black',(0,.42,2.24),(1.5,.12,.06),.02); b.box('black',(0,.42,-2.26),(1.5,.12,.06),.02); return b,[(-.88,0,-2.25,.88,.95,2.25),(-.72,.9,-1.6,.72,1.42,1.0)]
def dumpster(m='gruen'):
    b=B(); b.prism(m,[(-.55,.2),(.5,.2),(.62,1.1),(-.62,1.25)],-.95,.95,.02,T((0,0,0),(0,-90,0))); b.box('black',(0,1.22,.02),(1.96,.06,1.28),.02,M=T((0,0,0),(6,0,0))); [b.cyl('black',(x,.1,z),.1,.07,0,10) for x in(-.75,.75) for z in(-.4,.4)]; return b,[(-.95,0,-.62,.95,1.25,.62)]
def bench():
    b=B(); [Q(b,'planks',(-.9,.43,z),(.9,.47,z+.1),.008) for z in(-.2,-.06,.08)]; [Q(b,'planks',(-.9,y,-.27),(.9,y+.1,-.23),.008) for y in(.6,.76)]; [Q(b,'black',(x-.03,0,-.25),(x+.03,.43,.2),.01) for x in(-.75,.75)]; return b,[(-.9,0,-.28,.9,.86,.2)]
STRICH={'A':[(0,0,.5,1),(.5,1,1,0),(.2,.4,.8,.4)],'B':[(0,0,0,1),(0,1,.8,1),(.8,1,.8,.55),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)],'D':[(0,0,0,1),(0,1,.7,1),(.7,1,1,.6),(1,.6,1,.3),(1,.3,.7,0),(.7,0,0,0)],'E':[(0,0,0,1),(0,1,1,1),(0,.5,.8,.5),(0,0,1,0)],'F':[(0,0,0,1),(0,1,1,1),(0,.5,.8,.5)],'G':[(1,1,0,1),(0,1,0,0),(0,0,1,0),(1,0,1,.45),(1,.45,.5,.45)],'I':[(.5,0,.5,1)],'K':[(0,0,0,1),(0,.4,1,1),(.3,.55,1,0)],'L':[(0,1,0,0),(0,0,1,0)],'M':[(0,0,0,1),(0,1,.5,.4),(.5,.4,1,1),(1,1,1,0)],'N':[(0,0,0,1),(0,1,1,0),(1,0,1,1)],'O':[(0,0,0,1),(0,1,1,1),(1,1,1,0),(1,0,0,0)],'P':[(0,0,0,1),(0,1,1,1),(1,1,1,.5),(1,.5,0,.5)],'R':[(0,0,0,1),(0,1,1,1),(1,1,1,.5),(1,.5,0,.5),(.4,.5,1,0)],'S':[(1,1,0,1),(0,1,0,.5),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)],'T':[(.5,0,.5,1),(0,1,1,1)],'U':[(0,1,0,0),(0,0,1,0),(1,0,1,1)],'Z':[(0,1,1,1),(1,1,0,0),(0,0,1,0)]}
def neon(text,x,y,z,rot,h=.55,m='glow_rot',col=(1.,.12,.08),I=3.):
    b=B(); w=h*.62; W=len(text)*w*1.35; b.box('black',(0,h/2,-.05),(W+.3,h+.34,.06),.01,div=1)
    for i,ch in enumerate(text):
        for a in STRICH.get(ch,[]):
            q=lambda u,v:(-W/2+w*.18+i*w*1.35+u*w,v*h,.02); b.tube(m,[q(*a[:2]),q(*a[2:])],.022,6)
    V.merge(b,T((x,y,z),(0,rot,0))); d=T((0,0,0),(0,rot,0))[:3,2]
    for k in(-.3,.3): t=T((0,0,0),(0,rot,0))[:3,0]*k*W; LAMPS.append((x+d[0]*.6+t[0],y+h/2,z+d[2]*.6+t[2],*[c*I/2 for c in col],.1))
exec(open(HERE+f'/levels/{LEVEL}.py').read())
# ---------- ground ----------
st=.5; xs=np.arange(X0,X1+.01,st); zs=np.arange(Z0,Z1+.01,st); GX,GZ=np.meshgrid(xs,zs); PG=np.stack([GX,GX*0,GZ],-1).reshape(-1,3); w=len(xs)
i=(np.arange(len(zs)-1)[:,None]*w+np.arange(w-1)).reshape(-1); q=np.stack([i,i+w,i+w+1,i,i+w+1,i+1],1); cm=PG[q[:,0]]+[st/2,0,st/2]; mat=paint(cm[:,0],cm[:,2]).astype(object)
for h_ in HOUSES: mat[(cm[:,0]>h_[0])&(cm[:,0]<h_[2])&(cm[:,2]>h_[1])&(cm[:,2]<h_[3])]=''
for m in sorted(set(mat)-{''}): f=q[mat==m]; u,inv=np.unique(f,return_inverse=True); V.add(m,PG[u]-[0,.004,0],inv.reshape(-1),np.tile([0,1.,0],(len(u),1)),PG[u][:,[0,2]])
for a,b in(((X0-.5,0,Z0),(X0+.4,8,Z1)),((X1-.4,0,Z0),(X1+.5,8,Z1)),((X0,0,Z0-.5),(X1,8,Z0+.5)),((X0,0,Z1-.5),(X1,8,Z1+.5))): solid(a,b)
# ---------- light ----------
FIX=[]
for L in IN:
    g=next((g for g in FIX if any(abs(L[1]-o[1])<.06 and np.hypot(L[0]-o[0],L[2]-o[2])<1.06 for o in g)),None)
    if g is None: FIX.append([L])
    else: g.append(L)
VP=V.prims(); vtx=np.concatenate([p.pos for p in VP]); vn=np.concatenate([p.nrm for p in VP]); vm=np.concatenate([[k]*len(p.pos) for k,p in enumerate(VP)]); off=np.cumsum([0]+[len(p.pos) for p in VP]); tri=np.concatenate([p.idx.reshape(-1,3)+o for p,o in zip(VP,off)])
GL=np.array([p.mat in GLOW for p in VP]); solidtri=~np.array([p.mat in GLOW or p.mat in('grass',) for p in VP])[vm[tri[:,0]]]; RN=list(ROOMS); RR=np.array([ROOMS[k][:4] for k in RN],float)
def rid(p): # which room a point is in, -1 = outside
    r=np.full(len(p),-1)
    for k,(a,b,c,d) in enumerate(RR): r[(p[:,0]>a)&(p[:,0]<c)&(p[:,2]>b)&(p[:,2]<d)&(p[:,1]<H+.06)]=k
    return r
exec(F[F.index('MOON='):F.index('def light(a)')]); exec(F[F.index('def sunny('):F.index('def main()')])
MCOL=MCOL*.8; NIGHTSKY=1.
def base(a):
    """moon or sun, sky and the lamps in the street"""
    P,N,seed,ns,full=a; r=np.random.RandomState(seed); E=np.zeros((len(P),3)); O=P+N*.03; inside=rid(P+N*.1)>=0
    nd=np.clip(N@MOON,0,None) if not full else np.full(len(P),0. if GOLD else .45)
    for k in range(6): d=MOON+r.randn(len(P),3)*.02; d/=np.linalg.norm(d,axis=1,keepdims=True); E+=(~occ(O,d,150))[:,None]*nd[:,None]*MCOL/6
    A=np.zeros((len(P),3)); AO=np.zeros(len(P))
    for k in range(ns):
        d=r.randn(len(P),3); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d+N if not full else d*[1,0,1]+[0,1,0]*np.abs(d); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; A+=((d[:,1]>0)*(~occ(O,d,45)))[:,None]*sky(d)/ns; AO+=~occ(O,d,1.1)/ns
    E+=A+(np.array([.20,.15,.12])*.55 if GOLD else np.array([.018,.021,.03]))*(np.where(inside,.35,1.)*(.35+.65*AO))[:,None]
    for L in LAMPS:
        c=np.array(L[:3]); I=np.array(L[3:6])*DIM; v=c-P; l2=(v*v).sum(1); g=np.where(l2<30**2)[0]
        if not len(g): continue
        for k in range(3):
            q=c+r.randn(len(g),3)*L[6]-O[g]; l=np.linalg.norm(q,axis=1); q/=l[:,None]; cs=np.clip((q*N[g]).sum(1),0,None) if not full else np.full(len(g),.5); E[g]+=((~occ(O[g],q,l-.05))*(cs*.95+.05)*np.clip(1-l/30,0,1)/(l*l+.3))[:,None]*I/3
        g2=g[~inside[g]]; E[g2]+=(.007*np.clip(1-np.sqrt(l2[g2])/16,0,1)*(.3+.7*AO[g2]))[:,None]*I
    return E
def inner(a):
    """one row per fitting: its light on these points, with a share thrown back by the walls of its room"""
    P,N,seed,ns,full,g=a; r=np.random.RandomState(seed); O=P+N*.02; E=np.zeros((len(P),3)); R=rid(P+N*.1)
    for L in g:
        c=np.array(L[:3]); I=np.array(L[3:6])*DIM; v=c-P; l2=(v*v).sum(1); i=np.where(l2<14**2)[0]; same=R[i]==rid(c[None])[0]
        for k in range(ns):
            q=c+r.randn(len(i),3)*L[6]*.6-O[i]; l=np.linalg.norm(q,axis=1); q/=l[:,None]; cs=np.clip((q*N[i]).sum(1),0,None) if not full else np.full(len(i),.5); E[i]+=((~occ(O[i],q,l-.03))*cs/(l*l+.05))[:,None]*I/ns
        E[i]+=(same*.085*np.clip(1-np.sqrt(l2[i])/12,0,1))[:,None]*I*[1,.92,.82]
    return E
def main():
    t=time.time(); print(LEVEL,'verts',len(vtx),'tris',len(tri),'solids',len(SOLID),'street lamps',len(LAMPS),'fittings',len(FIX),'rooms',len(ROOMS),flush=True)
    assert len(FIX)<126
    vfix=np.zeros(len(vtx),int); gv=np.where(GL[vm])[0]; dd=np.stack([np.min([np.linalg.norm((vtx[gv]-np.array(o[:3]))*[1,.8,1],axis=1) for o in g],0) for g in FIX]); ok=(dd.min(0)<.75)&(rid(vtx[gv])>=0); vfix[gv[ok]]=dd.argmin(0)[ok]+1; BOX=[]
    for k,g in enumerate(FIX): w=vtx[vfix==k+1]; BOX.append((w.min(0),w.max(0)) if len(w) else (np.array(g[0][:3])-.06,np.array(g[0][:3])+.06))
    px=np.arange(X0,X1+.1,.5); pz=np.arange(Z0,Z1+.1,.5); nx,nz=len(px),len(pz); pp=np.array([[x,y,z] for y in(.4,1.4) for z in pz for x in px]); up=np.tile([0,1.,0],(len(pp),1)); half=nx*nz
    sol=np.array([s[:6] for s in SOLID if s[6]=='wall'],float); buried=np.zeros(half,bool)
    for s in sol: buried|=(pp[half:,0]>s[0])&(pp[half:,0]<s[3])&(pp[half:,2]>s[2])&(pp[half:,2]<s[5])&(s[1]<1.4)&(s[4]>1.4)
    from PIL import Image; VH=int(np.ceil(len(vtx)/1024)); vuv=np.stack([(np.arange(len(vtx))%1024+.5)/1024,(np.arange(len(vtx))//1024+.5)/VH],1); lum=lambda E:E@[.3,.6,.1]; enc=lambda E:np.clip(np.sqrt(np.clip(E,0,4)/4),0,1)
    def bake(tag):
        def run(ex,f,P,N,ns,full,*r): c=np.array_split(np.arange(len(P)),max(4,len(P)//12000)); return np.concatenate(list(ex.map(f,[(P[i].astype(float),N[i].astype(float),k,ns,full,*r) for k,i in enumerate(c)])))
        with ProcessPoolExecutor(4) as ex:
            E0=run(ex,base,vtx,vn,40,False); P0=run(ex,base,pp,up,40,True); print('base',round(time.time()-t),flush=True); E1=E0.copy(); P1=P0.copy(); own=np.zeros((len(FIX),half)); jobs=[]
            for k,g in enumerate(FIX):
                c=np.array(g[0][:3]); i=np.where(np.hypot(vtx[:,0]-c[0],vtx[:,2]-c[2])<14)[0]; j=np.where(np.hypot(pp[:,0]-c[0],pp[:,2]-c[2])<14)[0]; jobs.append((k,i,j,ex.submit(inner,(vtx[i].astype(float),vn[i].astype(float),k,6,False,g)),ex.submit(inner,(pp[j],up[j],k,4,True,g))))
            for k,i,j,a,b in jobs: E1[i]+=a.result(); q=b.result(); P1[j]+=q; m=j>=half; own[k,j[m]-half]+=lum(q[m])
            vis=np.concatenate(list(ex.map(sunny,np.array_split(pp,16)))) if GOLD else None
        for a in(P0,P1): a[:half][buried]=0; a[half:][buried]=0
        q=np.zeros((VH*1024,4)); q[:len(E1),:3]=enc(E1); q[:len(E1),3]=enc(lum(E0)); Image.fromarray((q.reshape(VH,1024,4)*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/level/{LEVEL}{tag}_v.png')
        fr=own/np.maximum(own.sum(0),1e-5); fr[:,own.sum(0)<.0004]=0; R=rid(np.c_[pp[half:,0],pp[half:,1]*0+1,pp[half:,2]]); lj=[]
        for k in range(len(FIX)): # places in the walls take what the nearest free place has
            f=fr[k].reshape(nz,nx); b=buried.reshape(nz,nx); s=lambda y,x:np.pad(f,1)[1+y:1+y+nz,1+x:1+x+nx]; f=np.where(b,np.max([s(y,x) for y in(-1,0,1) for x in(-1,0,1)],0),f); u=np.round(f*255).astype(np.uint8); u[u<4]=0; yy,xx=np.where(u>0); z0,z1,x0,x1=(yy.min(),yy.max()+1,xx.min(),xx.max()+1) if len(yy) else (0,1,0,1)
            lj.append({'a':[round(float(v)-.04,3) for v in BOX[k][0]],'b':[round(float(v)+.04,3) for v in BOX[k][1]],'r':[int(x0),int(z0),int(x1-x0),int(z1-z0)],'f':base64.b64encode(u[z0:z1,x0:x1].tobytes()).decode()})
        ins=R>=0; o=P0[half:][ins&~buried].mean(0); J={'lamps':lj,'off_tint':[round(float(v),3) for v in o/lum(o)],'probes':{'x0':X0,'z0':Z0,'step':.5,'nx':nx,'nz':nz,'rgb':[round(float(c),3) for c in P1.reshape(-1)],'off':[round(float(c),4) for c in lum(P0)]}}
        if GOLD: J['sun']={'dir':[round(float(v),4) for v in SUN],'col':[float(v) for v in SCOL],'vis':[round(float(v),2) for v in vis]}
        for n,k in(('bar_saal',0),('street',1)): m=R==RN.index(n) if n in RN else (R<0)&~buried; print(tag or 'night',n,'mean light',P1[half:][m].mean(0).round(3),flush=True)
        print(tag or 'night',round(time.time()-t,1),flush=True); return J
    if os.environ.get('COUNT'):
        c=sorted(((int((vm[tri[:,0]]==k).sum()),p.mat) for k,p in enumerate(VP)),reverse=True); print(c[:22]); return
    night=bake(''); evening(); json.dump(bake('_gold'),open(f'{OUT}/level/{LEVEL}_gold.json','w'),separators=(',',':'))
    cen=vtx[tri].mean(1); fn=np.cross(vtx[tri[:,1]]-vtx[tri[:,0]],vtx[tri[:,2]]-vtx[tri[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9; R=rid(cen+fn*.1); tm=vm[tri[:,0]]; ct=cen; mt=np.array([p.mat=='trim' for p in VP])[tm]; frame_=np.zeros(len(tri),bool)
    for ax,c_,s0,hw in [(d[1],d[2],d[3],DW/2) for d in DOORS]+[(w[0],w[1],w[2],w[3]/2) for w in WIN+OPEN]: al,ac=(ct[:,0],ct[:,2]) if ax=='x' else(ct[:,2],ct[:,0]); frame_|=mt&(np.abs(ac-c_)<.24)&(np.abs(al-s0)<hw+.11)&(ct[:,1]<H)
    G=21; CH=((cen[:,0]-X0)//G).astype(int).clip(0,3)*10+((cen[:,2]-Z0)//G).astype(int).clip(0,5); key=np.where((R>=0)&~frame_,R,np.where(frame_,2000,1000)+CH); ms={}
    for k in sorted(set(key)):
        L=[]; s=key==k
        for m in sorted(set(tm[s])): f=tri[s&(tm==m)]; u,inv=np.unique(f,return_inverse=True); L.append(Prim('V_'+VP[m].mat,vtx[u],inv.reshape(-1),vn[u],VP[m].uv[u-off[m]],col=np.repeat(((vfix[u]+.5)/128)[:,None],3,1) if GL[m] else None,uv2=vuv[u]))
        ms[RN[k] if k<1000 else f'feld_{k-1000}' if k<2000 else f'rahmen_{k-2000}']=L
    write_glb(f'{OUT}/level/{LEVEL}.glb',ms,tan=False); used={p.mat for p in VP}; links=set(); front=set()
    for ax,c_,s0,*_ in WIN+OPEN:
        a,b=[room_at(*(P(ax,c_,s0,0,o)[k] for k in(0,2))) or 'aussen' for o in(.4,-.4)]; links.add(tuple(sorted((a,b)))); front|={k for k in(a,b) if 'aussen' in(a,b) and k!='aussen'}
    json.dump({'rooms':{k:{'rect':r[:4],'floor':r[6],'name':r[7]} for k,r in ROOMS.items()},'doors':[dict(zip(('id','axis','c','s','a','b','swing','hinge'),d)) for d in DOORS],'solids':SOLID,'glass':GLASS,'h':H,'yard':True,'open':True,'links':[list(l) for l in sorted(links)],'front':sorted(front),'houses':HOUSES,**night,
      'grid':[(X1-X0)*4+1,(Z1-Z0)*4+1],'mats':{k:{'tex':v[0],'scale':v[1],'tint':v[2],'rough':v[3],'metal':v[4],'glow':GLOW.get(k,0),'lum':LUM.get(k,0),'two':int(k in('grass','needle','hedge'))} for k,v in MATS.items() if k in used}},open(f'{OUT}/level/{LEVEL}.json','w'),separators=(',',':')); print('done',round(time.time()-t))
if __name__=='__main__': main()
