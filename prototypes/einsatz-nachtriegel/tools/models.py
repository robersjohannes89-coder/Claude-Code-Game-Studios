# PROTOTYPE - NOT FOR PRODUCTION
"""Weapons, door and small props -> assets/models/*.glb. Forward is -Z, metres."""
import sys, numpy as np
from glb import *
fine()
OUT=sys.argv[1]
def side(b,mat,poly,w,x=0,bev=.0015):
    # poly given as (z_forward, y): drawn in the side view, extruded along x
    P=[(z,y) for z,y in poly]; P=P if area(P)>0 else P[::-1]
    # local (px,py,pz): px=forward -> world -z ; pz -> world x*? keep right-handed
    M=np.eye(4); M[:3,:3]=np.array([[0,0,1.],[0,1,0],[-1,0,0]]); M[0,3]=x
    b.prism(mat,P,-w/2,w/2,bev,M)
def area(p): return .5*sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
def supp(r,l,y,z,seg=5):
    b=B(); p=[(0,-l/2),(.0052,-l/2),(.0052,-l/2+.006),(.0065,-l/2),(r-.0025,-l/2),(r,-l/2+.0025)]
    for k in range(seg): q=-l/2+.010+k*.0085; p+=[(r,q),(r-.0011,q+.001),(r-.0011,q+.0035),(r,q+.0045)]
    p+=[(r,l/2-.032),(r-.001,l/2-.031),(r-.001,l/2-.028),(r,l/2-.027),(r,l/2-.004),(r-.003,l/2),(0,l/2)]
    b.lathe('gun_supp',p,(0,y,z),2,30); return b
def shift(b,x,y,z): o=B(); o.merge(b,T((x,y,z))); return o
def rail(b,y,z0,z1):
    b.box('gun_metal',(0,y-.0072,(z0+z1)/2),(.0158,.0055,abs(z1-z0)),.0012)
    for k in range(int(abs(z1-z0)/.01)): b.box('gun_metal',(0,y-.0024,max(z0,z1)-.005-.01*k),(.0212,.0048,.0053),.0010)
def irons(y,zr,zf):
    """raised folding sights; the line of sight is .0404 above the rail"""
    b=B(); G='gun_metal'; e=y+.0404
    b.box(G,(0,y+.004,zr),(.0225,.009,.026),.002); [b.box(G,(s*.0085,y+.022,zr),(.0035,.036,.010),.001) for s in(-1,1)]
    b.lathe(G,[(.0044,-.002),(.0098,-.002),(.0098,.002),(.0044,.002),(.0044,-.002)],(0,e,zr),2,24)
    b.box(G,(0,y+.004,zf),(.0225,.009,.026),.002); [b.box(G,(s*.0098,y+.026,zf),(.0032,.040,.010),.001) for s in(-1,1)]; b.box(G,(0,y+.021,zf),(.006,.030,.006),.001); b.box('gun_steel',(0,e-.0035,zf),(.0019,.0090,.0019),.0002); b.box('gun_dot',(0,e-.0005,zf+.0011),(.0013,.0022,.0004),.0001)
    return b
def laser():
    b=B(); G,K='gun_metal','gun_dark'; b.box('gun_tan',(0,.0735,-.365),(.037,.017,.072),.003,2); b.cyl('lens',(-.0105,.0745,-.4015),.0044,.0015,2,14); b.cyl('gun_red',(.0095,.0745,-.4015),.0052,.0015,2,14); b.cyl(K,(0,.0825,-.35),.0052,.0025,1,14); b.box(G,(.0205,.0715,-.36),(.005,.007,.02),.0015); return shift(b,0,-.0646,.365)
def angle():
    b=B(); P='gun_poly'; side(b,P,[(-.052,0),(-.044,-.0190),(-.036,-.0275),(-.022,-.0300),(.012,-.0400),(.026,-.0410),(.037,-.0360),(.046,-.0150),(.050,0)],.0235,bev=.007); side(b,P,[(-.054,.001),(-.054,-.006),(.052,-.006),(.052,.001)],.0262,bev=.0018)
    for k in range(9): z=-.028+.0062*k; y=-.0288-.0014*max(0,k-1.5); side(b,'gun_dark',[(z,y+.004),(z+.0008,y-.0016),(z+.0026,y-.0020),(z+.0034,y+.004)],.0160,bev=.0007)
    for x in(-1,1): side(b,'gun_dark',[(-.020,-.012),(.022,-.013),(.030,-.026),(.018,-.031),(-.016,-.0235)],.0010,x*.0118,.0004); b.cyl('gun_steel',(x*.0132,-.0025,.030),.0032,.0014,0,16,.0005); b.cyl('gun_steel',(x*.0132,-.0025,-.030),.0032,.0014,0,16,.0005)
    return b
def vert():
    b=B(); side(b,'gun_poly',[(-.022,0),(.022,0),(.022,-.008),(-.022,-.008)],.026,bev=.002); b.lathe('gun_poly',[(0,-.088),(.0125,-.088),(.0145,-.084),(.0135,-.05),(.0148,-.02),(.0140,-.006),(0,-.006)],(0,0,0),1,22)
    for k in range(7): b.lathe('gun_dark',[(.0138,-.001),(.0152,-.001),(.0152,.001),(.0138,.001)],(0,-.075+.008*k,0),1,22)
    return b
def comp(r=.0112,l=.058):
    b=B(); b.lathe('gun_steel',[(0,-l),(.0055,-l),(.0055,-l+.006),(r-.0015,-l),(r,-l+.0015),(r,.004),(r-.002,.008),(0,.008)],(0,0,0),2,24)
    for k in range(3):
        for a in(20,90,160): c=np.radians(a); b.box('gun_dark',(np.cos(c)*(r-.0006),np.sin(c)*(r-.0006),-.014-.014*k),(.004 if a!=90 else .009,.004 if a==90 else .006,.0065),.0006)
    return b
def mini():
    b=B(); D='gun_poly'; b.box('gun_metal',(0,.003,.004),(.024,.006,.042),.0015); b.box(D,(0,.0085,.016),(.023,.007,.016),.002)
    for s in(-1,1): b.box(D,(s*.0112,.019,-.010),(.0024,.024,.008),.0008)
    b.box(D,(0,.0315,-.010),(.0248,.0025,.008),.0008); b.box(D,(0,.0085,-.010),(.0235,.003,.008),.0008); b.cyl('gun_dark',(-.0118,.0085,.016),.0022,.002,0,10); return b
def tubeext():
    b=B(); b.cyl('gun_metal',(0,.006,-.575),.0118,.075,2,24); b.lathe('gun_metal',[(0,-.012),(.0105,-.012),(.0136,-.008),(.0136,.006),(0,.006)],(0,.006,-.612),2,22); return b
def bomb():
    b=B(); b.box('gun_tan',(0,.09,0),(.42,.18,.28),.012,2); b.box('gun_metal',(0,.187,0),(.38,.014,.24),.003)
    for k in range(5): b.cyl('gun_red',(-.13+.045*k,.218,-.045),.021,.17,2,16,.004)
    b.box('gun_dark',(.02,.205,.085),(.17,.032,.06),.004); b.box('gun_dot',(.02,.2215,.085),(.10,.001,.034),.0003); b.box('gun_dark',(-.04,.218,-.045),(.24,.047,.016),.003)
    for k,m in enumerate(('gun_red','gun_steel','gun_dot')): b.tube(m,[(-.1+.05*k,.23,.03),(-.09+.05*k,.265,.05),(-.05+.05*k,.25,.08),(-.03+.05*k,.215,.085)],.0028,6)
    return b
def inward(p,d):
    """a step from every corner towards the middle of its faces, so that a buried edge does not blacken a whole wall"""
    if not d: return 0
    t=p.idx.reshape(-1,3); c=p.pos[t].mean(1); a=np.zeros((len(p.pos),3)); n=np.zeros(len(p.pos))
    for k in range(3): np.add.at(a,t[:,k],c-p.pos[t[:,k]]); np.add.at(n,t[:,k],1)
    a/=np.maximum(n,1)[:,None]; l=np.linalg.norm(a,axis=1,keepdims=True); return a*np.minimum(1,d/np.maximum(l,1e-9))
def ao(meshes,rad=.05,ns=96,inset=0):
    """baked occlusion per vertex, so that seams and slots read as depth"""
    from embreex import rtcore_scene; from embreex.mesh_construction import TriangleMesh
    ps=[p for q in meshes.values() for p in q]; tri=np.concatenate([p.pos[p.idx.reshape(-1,3)] for p in ps]).astype(np.float32); s=rtcore_scene.EmbreeScene(); keep=TriangleMesh(s,tri); r=np.random.RandomState(0)
    for p in ps:
        a=np.zeros(len(p.pos)); O=(p.pos+p.nrm*.0006+inward(p,inset)).astype(np.float32)
        for k in range(ns): d=r.randn(len(O),3); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d+p.nrm*1.02; d/=np.linalg.norm(d,axis=1,keepdims=True); a+=s.run(O,d.astype(np.float32),dists=np.full(len(O),rad,np.float32),query='OCCLUDED')<0
        c=np.clip(.12+.95*(a/ns)**1.1,0,1); p.col=np.repeat(c[:,None],3,1).astype(np.float32)
    return meshes
def door():
    b=B(); w,h,t=.94,2.06,.044; f=.11
    # stiles, rails and recessed panels; origin at the hinge, leaf along +x
    b.box('door',(f/2,h/2,0),(f,h,t),.003); b.box('door',(w-f/2,h/2,0),(f,h,t),.003)
    for y,s in((.1,.2),(.88,.16),(h-.07,.14)): b.box('door',(w/2,y,0),(w-2*f,s,t),.003)
    for y0,y1 in((.2,.8),(.96,h-.14)):
        for x0,x1 in((f,w/2-.03),(w/2+.03,w-f)): 
            b.box('door',((x0+x1)/2,(y0+y1)/2,0),(x1-x0,y1-y0,t*.45),.002); b.box('door',((x0+x1)/2,(y0+y1)/2,0),(x1-x0-.07,y1-y0-.07,t*.75),.012)
        b.box('door',(w/2,(y0+y1)/2,0),(.06,y1-y0,t),.002)
    for s in(-1,1):
        z=s*(t/2+.004); b.box('brass',(w-.055,.98,z),(.04,.2,.008),.003); b.cyl('brass',(w-.055,1.03,z+s*.018),.009,.036,2,12); b.box('brass',(w-.105,1.03,z+s*.034),(.13,.018,.014),.006,2); b.cyl('gun_dark',(w-.055,.93,z+s*.0045),.006,.002,2,10)
    for y in(.25,1.8): b.cyl('brass',(0,y,.0),.008,.09,1,8)
    return b
def bang():
    b=B(); b.cyl('gun_metal',(0,0,0),.021,.09,1,18,.003); b.cyl('gun_dark',(0,.053,0),.013,.018,1,14); b.box('gun_metal',(.013,.045,0),(.004,.05,.012),.001)
    for k in range(6):
        for r in(-.025,.0,.025): b.cyl('gun_dark',(np.cos(k*np.pi/3)*.0208,r,np.sin(k*np.pi/3)*.0208),.0045,.0015,1,8)
    return b
def laptop():
    b=B(); b.box('gun_metal',(0,.01,0),(.36,.016,.25),.004); b.box('gun_dark',(0,.0185,-.02),(.32,.002,.12),.0005); M=T((0,.018,-.125),(-18,0,0)); b.box('gun_metal',(0,.12,0),(.36,.24,.01),.004,M=M); b.box('screen',(0,.12,.0055),(.335,.215,.002),.0005,M=M)
    for k in range(3): b.box('paper',(.3+.01*k,.004+.006*k,.02*k),(.21,.006,.3),.001,M=T((0,0,0),(0,4*k,0)))
    return b
def bipod():
    b=B(); G='gun_metal'; b.box(G,(0,-.008,0),(.034,.016,.040),.003,2); b.cyl('gun_steel',(0,-.014,0),.006,.052,0,14)
    for s in(-1,1):
        b.tube(G,[(s*.020,-.014,.0),(s*.024,-.030,-.004),(s*.040,-.135,-.030)],.0062,12); b.tube('gun_steel',[(s*.038,-.120,-.026),(s*.051,-.205,-.047)],.0044,10); b.cyl('rubber',(s*.052,-.210,-.048),.0085,.012,1,14)
        for k in range(4): b.box('gun_dark',(s*(.0395+.0022*k),-.132-.016*k,-.029-.0042*k),(.0098,.002,.0098),.0004)
    return b
# ---------- finer parts: lofts, screws, markings, cartridges ----------
class Gun(B):
    """builder with a lighter bevelled box: one chamfer with soft normals instead of rings"""
    def box(s,mat,c,size,bev=0.006,seg=1,M=None,div=None):
        c=np.asarray(c,float); h=np.asarray(size,float)/2; bv=min(bev,h.min()*.9); P=[];N=[];I=[]; ix={}
        for k in range(8):
            sg=np.array([1 if k&(1<<a) else -1 for a in range(3)])
            for ax in range(3):
                p=sg*(h-bv); p[ax]=sg[ax]*h[ax]; n=np.zeros(3); n[ax]=sg[ax]; ix[k,ax]=len(P); P.append(p+c); N.append(n)
        def tri(a,b_,d):
            q=[P[a],P[b_],P[d]]; m=np.cross(q[1]-q[0],q[2]-q[0])
            if np.dot(m,(q[0]+q[1]+q[2])/3-c)<0: b_,d=d,b_
            I.extend((a,b_,d))
        def quad(a,b_,d,e): tri(a,b_,d); tri(a,d,e)
        for ax in range(3):
            u,v=1<<(ax+1)%3,1<<(ax+2)%3
            for k in(0,1<<ax): quad(ix[k,ax],ix[k+u,ax],ix[k+u+v,ax],ix[k+v,ax])
            a1,a2=(ax+1)%3,(ax+2)%3
            for k in(0,u,v,u+v): j=k+(1<<ax); quad(ix[k,a1],ix[j,a1],ix[j,a2],ix[k,a2])
        for k in range(8): tri(ix[k,0],ix[k,1],ix[k,2])
        P=np.array(P);N=np.array(N); uv=boxuv(P,N)
        if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
        s.add(mat,P,np.array(I),N,uv); return s
def ext(b,mat,xy,z0,z1,bev=.0004):
    p=np.asarray(xy,float); p=p if area(p)>0 else p[::-1]; b.prism(mat,p,min(z0,z1),max(z0,z1),bev)
def loft(b,mat,rings,crease=38,M=None):
    """skin over rings of equal length (each closed); caps: give a ring shrunk to one point; hollow things: go on inwards and back"""
    R=np.array(rings,float); nj,n=R.shape[:2]; a=R[:-1]; c=R[1:]; a1=np.roll(a,-1,1); c1=np.roll(c,-1,1)
    f=np.cross(c1-a,c-a1); f/=np.linalg.norm(f,axis=2,keepdims=True)+1e-12
    vol=(np.einsum('ijk,ijk->ij',a,np.cross(a1,c1))+np.einsum('ijk,ijk->ij',a,np.cross(c1,c))).sum(); sg=1 if vol>0 else -1; f=f*sg
    cs=np.cos(np.radians(crease)); inc=[[[] for i in range(n)] for j in range(nj)]
    for j in range(nj-1):
        for i in range(n):
            for jj,ii in((j,i),(j,(i+1)%n),(j+1,(i+1)%n),(j+1,i)): inc[jj][ii].append(f[j,i])
    old=[[list(x) for x in r] for r in inc]
    for j in range(nj): # points that lie on each other (seams, poles) share their faces
        for i in range(n):
            for jj,ii in((j,i-1),(j-1,i)):
                if jj>=0 and np.abs(R[j,i]-R[jj,ii]).max()<1e-7: inc[j][i]=inc[jj][ii]=inc[j][i]+inc[jj][ii]
    P=[];N=[];I=[];k=0
    for j in range(nj-1):
        for i in range(n):
            c4=((j,i),(j,(i+1)%n),(j+1,(i+1)%n),(j+1,i)); q=[R[x] for x in c4]
            if np.linalg.norm(np.cross(q[2]-q[0],q[3]-q[1]))<1e-12: continue
            for x in c4:
                F=np.array(inc[x[0]][x[1]]); m=F[(F@f[j,i])>cs].sum(0); N.append(m/(np.linalg.norm(m)+1e-12))
            P+=q; o=[0,1,2,0,2,3] if sg>0 else [0,2,1,0,3,2]; I+=[k+v for v in o]; k+=4
    P=np.array(P);N=np.array(N)
    if M is not None: P=P@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T
    b.add(mat,P,np.array(I),N)
def rr(cx,cy,hx,hy,r,k=4):
    """rounded rectangle, counter-clockwise"""
    r=max(min(r,hx*.999,hy*.999),1e-6); out=[]
    for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for t in np.linspace(0,np.pi/2,k+1)+q*np.pi/2: out.append((cx+sx*(hx-r)+r*np.cos(t),cy+sy*(hy-r)+r*np.sin(t)))
    return np.array(out)
def stack(b,mat,secs,r=.008,k=4,end=.0022,crease=50):
    """rounded body from level sections (y, z_front, z_back, half width), z forward; used for grips and stocks"""
    secs=sorted(secs)
    def ring(y,f,a,hx,d=0): p=rr(0,-(f+a)/2,hx-d,abs(f-a)/2-d,r,k); return np.column_stack([p[:,0],np.full(len(p),y),p[:,1]])
    def pole(y,f,a): return np.tile([0,y,-(f+a)/2],(4*(k+1),1))
    y0,f0,a0,h0=secs[0]; y1,f1,a1,h1=secs[-1]
    rings=[pole(y0,f0,a0),ring(y0,f0,a0,h0,end),ring(y0+end*.6,f0,a0,h0,end*.25)]+[ring(*s) for s in secs[1:-1]]+[ring(y1-end*.6,f1,a1,h1,end*.25),ring(y1,f1,a1,h1,end),pole(y1,f1,a1)]
    loft(b,mat,rings,crease)
def screw(b,p,r,axis=0,sg=1,kind='hex',mat='gun_steel',h=.0009):
    """head lying on a surface at p, looking along sg*axis"""
    p=np.array(p,float); e=np.zeros(3); e[axis]=sg; b.cyl(mat,p+e*h*.5-e*.0002,r,h+.0004,axis,14,.0004)
    top=p+e*(h+.0001)
    if kind=='hex': b.cyl('gun_dark',top,r*.52,.0004,axis,6,.0001)
    else:
        u,v=[a for a in range(3) if a!=axis]; s=np.zeros(3); s[axis]=.0004; s[u]=r*1.7; s[v]=r*.32; b.box('gun_dark',top,s,.0001)
def pin(b,z,y,w,r=.0028,mat='gun_steel'):
    """cross pin through a body of width w, z forward"""
    b.cyl(mat,(0,y,-z),r,w+.0010,0,14,.0004)
    for s in(-1,1): b.cyl('gun_dark',(s*(w/2+.00055),y,-z),r*.38,.0003,0,10,.0001)
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abfgcd','-':'g','A':'abcefg','E':'adefg','F':'aefg','C':'adef','H':'bcefg','L':'def','P':'abefg','U':'bcdef','S':'afgcd'}
def mark(b,s,x,y,z,h=.0032,mat='gun_steel'):
    """engraved characters on a side face at x (sign = side), starting at z forward"""
    sx=1 if x>0 else -1; w=h*.55; t=h*.13
    for k,c in enumerate(s):
        u0=k*h*.85
        for g in SEG.get(c,''):
            du,dv,lu,lv={'a':(w/2,h,w,t),'g':(w/2,h/2,w,t),'d':(w/2,0,w,t),'f':(0,h*.75,t,h/2),'b':(w,h*.75,t,h/2),'e':(0,h*.25,t,h/2),'c':(w,h*.25,t,h/2)}[g]
            b.box(mat,(x,y+dv,-z+(u0+du)*(-sx)),(.0003,lv,lu),0)
# case: length, rim radius, rim thickness, groove radius, base radius, shoulder (from the head), shoulder radius, neck start, neck radius, wall ; bullet: length out of the case, radius
CAL={'556':(.0447,.0048,.00114,.0042,.0048,.0365,.0045,.0395,.0032,.00035,.0126,.00285),'762':(.0512,.0060,.0013,.0052,.0060,.0397,.0057,.0432,.0043,.0004,.0188,.0039),
 '9':(.0191,.0050,.0013,.0044,.00497,.0185,.00483,.0186,.00482,.0003,.0105,.0045),'45':(.0228,.0061,.0012,.0052,.00605,.022,.00600,.0222,.00599,.0003,.0095,.0057),
 '57':(.0288,.0039,.0010,.0034,.0040,.0213,.0039,.0242,.0032,.0003,.0118,.00285),'300':(.0666,.0067,.0013,.0058,.0065,.0560,.0062,.0582,.0043,.0004,.0200,.0039),
 'ak':(.0387,.0057,.0014,.0049,.0057,.0305,.0050,.0332,.0043,.0004,.0175,.0039)}
def round_cal(b,kind,c=(0,0,0),bullet=True,n=16,M=None):
    """a cartridge (or with bullet=False the empty case), axis along z, mouth to -z, c = centre of the case"""
    L,rim,rt,gr,base,sh,shr,nk,nr,w,bl,br=CAL[kind]; h=L/2; old=Q_.lo,Q_.hi; Q_.lo=Q_.hi=n
    A=lambda d: h-d # distance from the head -> along the axis
    out=[(shr,A(sh)),(nr,A(nk)),(nr,-h+.0002),(nr-.0001,-h)] if nk-sh>.001 else [(nr,-h+.0002),(nr-.0001,-h)]
    prof=[(0,-h+.007),(nr-w,-h+.007),(nr-w,-h+.0001)]+out[::-1]+[(base,A(rt+.0022)),(gr,A(rt+.0014)),(gr,A(rt+.0002)),(rim,A(rt)),(rim,A(.00025)),(rim-.0003,A(0)),(.0022,A(0)),(.0022,A(.0004)),(.0018,A(.0004)),(.0018,A(.0001)),(0,A(.0001))]
    b.lathe('gun_brass',prof,c,2,n,M,smooth=25)
    if bullet: b.lathe('gun_brass',[(0,-h-bl),(br*.34,-h-bl+.0004),(br*.62,-h-bl*.76),(br*.86,-h-bl*.45),(br*.99,-h-bl*.14),(br,-h+.003),(0,-h+.003)],c,2,n,M)
    Q_.lo,Q_.hi=old
# ---------- AR type rifle ----------
def teeth(b,z0,z1,y=.0646,pitch=.01,ln=.0053,w=.0106):
    """rail teeth with the dovetail cross section; z0..z1 world"""
    xs=[(-.0078,y-.0050),(.0078,y-.0050),(w,y-.0028),(w,y-.0009),(w-.0010,y),(-w+.0010,y),(-w,y-.0009),(-w,y-.0028)]
    xs=np.array(xs); c=xs.mean(0)
    def at(zz,f): p=c+(xs-c)*f; return np.column_stack([p,np.full(len(p),zz)])
    for k in range(int((z1-z0-ln)/pitch+1e-6)+1):
        a=z1-k*pitch-ln; e=a+ln; loft(b,'gun_metal',[at(a,.02),at(a,.9),at(a+.0006,1),at(e-.0006,1),at(e,.9),at(e,.02)],30)
def rifle():
    b=Gun(); G,D,K,S='gun_metal','gun_poly','gun_dark','gun_steel'
    # upper receiver: one cross section, open on the right where the port is
    full=[(-.0153,-.006),(.0153,-.006),(.0153,.012),(.0172,.018),(.0179,.027),(.0172,.036),(.0122,.0455),(.0108,.0560),(-.0108,.0560),(-.0122,.0455),(-.0172,.036),(-.0179,.027),(-.0172,.018),(-.0153,.012)]
    cut=full[:4]+[(.0095,.0166),(.0085,.0000),(-.0062,.0000),(-.0062,.0368),(.0167,.0368)]+full[6:]
    ext(b,G,full,-.045,.056,.0009); ext(b,G,cut,-.108,-.045,.0002); ext(b,G,full,-.1596,-.108,.0009)
    for z in(-.0455,-.1075): b.box(K,(.0017,.0190,z),(.0150,.0350,.0006),.0001) # ends of the open chamber
    b.box(K,(-.0059,.0190,-.0765),(.0004,.0350,.0620),.0001); b.cyl(S,(.0045,.0272,-.1092),.0062,.0018,2,20,.0004); b.cyl(K,(.0045,.0272,-.1082),.0034,.0008,2,14,.0001) # barrel extension
    for k in range(8): a=k*np.pi/4+.4; b.box(S,(.0045+np.cos(a)*.0068,.0272+np.sin(a)*.0068,-.1090),(.0017,.0017,.0024),.0003)
    side(b,S,[(.098,.0012),(.108,.0012),(.108,.0095),(.103,.0035)],.0080,bev=.0006) # feed ramp
    side(b,G,[(-.050,.040),(.040,.040),(.052,.045),(-.050,.046)],.0262,bev=.0012); side(b,G,[(.046,.0405),(.108,.0405),(.112,.0445),(.046,.045)],.0268,bev=.001)
    side(b,G,[(-.013,.018),(-.038,.017),(-.040,.034),(-.016,.040),(-.013,.033)],.0042,x=.0185,bev=.0016) # brass deflector
    M=T((.0150,.034,.030),(-14,-9,0)); b.cyl(G,(0,0,.004),.0075,.030,2,18,.0012,M=M); b.cyl(G,(0,0,.0205),.0068,.0065,2,16,.0012,M=M); b.cyl(K,(0,0,.0240),.0032,.0008,2,10,.0001,M=M)
    # rail on receiver and handguard
    b.box(G,(0,.0572,-.198),(.0158,.0055,.504),.0012); teeth(b,-.448,.0535)
    b.box(G,(0,.0054,-.285),(.012,.0018,.120),.0005) # slot rail underneath, where the hand stop sits
    # lower receiver: rear half, then the walls of the magazine well
    side(b,G,[(-.066,-.002),(-.058,-.030),(-.030,-.036),(.054,-.036),(.055,-.050),(.062,-.050),(.062,.004),(-.060,.006)],.0265,bev=.0028)
    for s in(-1,1):
        side(b,G,[(.055,-.062),(.060,-.067),(.128,-.063),(.131,-.055),(.131,.003),(.055,.003)],.0030,x=s*.01365,bev=.0007)
        side(b,G,[(.056,-.052),(.057,-.0668),(.1305,-.0628),(.1315,-.046),(.127,-.047),(.125,-.058),(.064,-.062),(.062,-.051)],.0020,x=s*.0156,bev=.0007) # flared mouth
        side(b,G,[(.070,-.044),(.116,-.042),(.116,-.020),(.070,-.022)],.0008,x=s*.01535,bev=.0003) # flat for the markings
    side(b,G,[(.055,-.036),(.0615,-.036),(.0615,.003),(.055,.003)],.0262,bev=.0006); side(b,G,[(.055,-.062),(.060,-.067),(.0615,-.0668),(.0615,-.036),(.055,-.036)],.0262,bev=.0006)
    side(b,G,[(.1255,-.0632),(.128,-.063),(.131,-.055),(.131,-.022),(.150,-.013),(.163,-.005),(.163,.001),(.1255,.001)],.0265,bev=.0012)
    for k in range(5): b.box(K,(0,-.034-.0058*k,-.1312),(.018,.0022,.0012),.0004)
    mark(b,'556',-.01585,-.030,.078,.0042); mark(b,'0417-52',-.01585,-.038,.076,.0030); mark(b,'30',.01585,-.036,.085,.0040)
    for z,y in((-.047,-.008),(.142,-.0065)): pin(b,z,y,.0265,.0042,G)
    for z,y in((.014,-.017),(-.012,-.015)): pin(b,z,y,.0265,.0024,G)
    for s in(-1,1): b.box(G,(s*.0140,-.0205,-.031),(.0016,.0030,.010),.0005) # fences round the controls
    for z0,z1 in((.033,.0355),(.050,.0525)): side(b,G,[(z0,-.012),(z1,-.012),(z1,-.031),(z0,-.031)],.0022,x=.0142,bev=.0008)
    # selector marks
    b.cyl('gun_red',(-.0134,-.0125,.014),.0014,.0006,0,10,.0001); b.cyl('gun_steel',(-.0134,-.0105,.040),.0014,.0006,0,10,.0001); mark(b,'S',-.01335,-.0150,-.046,.0030); mark(b,'F',-.01335,-.0150,-.006,.0030,'gun_red')
    # trigger guard and grip
    b.tube(G,[(0,-.035,-.0005),(0,-.036,.024),(0,-.056,.020),(0,-.0665,.004),(0,-.0672,-.030),(0,-.062,-.047),(0,-.052,-.0535)],.0028,10)
    side(b,G,[(.052,-.033),(.057,-.033),(.057,-.056),(.052,-.050)],.011,bev=.0012)
    stack(b,D,[(-.140,-.048,-.078,.0125),(-.134,-.0430,-.0825,.0145),(-.118,-.0400,-.0775,.0150),(-.098,-.0355,-.0715,.0146),(-.078,-.0310,-.0665,.0140),(-.062,-.0285,-.0655,.0134),(-.050,-.0250,-.0660,.0132),(-.040,-.0200,-.0760,.0134),(-.031,-.0155,-.0690,.0128)],r=.0095)
    for k in range(11):
        t=k/10; z=-.0455-.0235*t; y=-.070-.058*t
        for s in(-1,1): b.box(K,(s*(.01385+.0010*t),y,-z),(.0010,.0022,.018),0)
    for k in range(6): y=-.058-.012*k; z=-.0295-.003*k; b.box(K,(0,y,-z),(.016,.0022,.0012),.0004)
    screw(b,(0,-.1400,.066),.0035,1,-1,'slot')
    # free-float handguard: eight flat walls with open slots, barrel inside
    AP=.0208; fw=2*AP*np.tan(np.pi/8); z0,z1=-.452,-.170
    for f in range(8):
        a=f*np.pi/4; M=T((0,.027,0),(0,0,np.degrees(a)-90)) # local +y points out
        if f==2: b.box(G,(0,AP-.0013,(z0+z1)/2),(fw,.0026,z1-z0),.0004,M=M); continue
        for s in(-1,1): b.box(G,(s*(fw/2-.0023),AP-.0013,(z0+z1)/2),(.0046,.0026,z1-z0),.0005,M=M)
        edges=[z1]+[v for k in range(6) for v in(-.1895-.0420*k,-.2215-.0420*k)]+[z0]
        for k in range(0,len(edges),2): b.box(G,(0,AP-.0013,(edges[k]+edges[k+1])/2),(fw-.0080,.0024,edges[k]-edges[k+1]),.0004,M=M)
    for z,l in((-.1665,.014),(-.4545,.005)):
        A=np.radians(np.arange(22.5,360,45)); o=lambda r,zz: np.column_stack([np.cos(A)*r,np.sin(A)*r+.027,np.full(8,zz)]); R=AP/np.cos(np.pi/8)
        loft(b,G,[o(R-.004,z-l/2),o(R+.0006,z-l/2),o(R+.0012,z-l/2+.001),o(R+.0012,z+l/2-.001),o(R+.0006,z+l/2),o(R-.004,z+l/2),o(R-.004,z-l/2)],20)
    for sx in(-1,1):
        for z in(-.163,-.171): screw(b,(sx*.0222,.027,z),.0028,0,sx,mat=G)
        screw(b,(sx*.0216,.027,-.4545),.0024,0,sx,mat=G)
    # barrel, gas tube and block, flash hider
    b.lathe(S,[(0,-.343),(.0064,-.343),(.0074,-.33),(.0074,-.118),(.0092,-.11),(.0092,.075),(.0112,.078),(.0112,.092),(0,.092)],(0,.027,-.19),2,24)
    b.cyl(G,(0,.030,-.385),.0092,.022,2,22,.001); b.box(G,(0,.039,-.385),(.012,.010,.022),.002); b.cyl(S,(0,.0432,-.275),.0021,.21,2,10,.0003)
    b.lathe(G,[(0,-.012),(.0100,-.012),(.0100,0),(0,0)],(0,.027,-.524),2,24) # crush washer and base
    for a in range(5):
        c=a*2*np.pi/5+np.pi/2+np.pi/5; M=T((0,.027,0),(0,0,np.degrees(c)-90)); b.box(G,(0,.0083,-.5375),(.0046,.0034,.0210),.0012,M=M)
    b.lathe(G,[(.0048,-.0025),(.0090,-.0025),(.0104,-.0012),(.0104,.0025),(.0048,.0025),(.0048,-.0025)],(0,.027,-.5455),2,24); b.cyl(K,(0,.027,-.530),.0055,.016,2,16,.001)
    # stock: buffer tube with its notches, castle nut, adjustable stock with cheek piece
    b.cyl(G,(0,.0275,.128),.0142,.150,2,26,.002); b.lathe(G,[(0,-.0045),(.0182,-.0045),(.0188,-.0035),(.0188,.0035),(.0182,.0045),(0,.0045)],(0,.0275,.0625),2,24)
    for k in range(8): a=k*np.pi/4; b.box(K,(np.cos(a)*.0186,.0275+np.sin(a)*.0186,.0625),(.0028,.0028,.0094),.0004)
    b.box(G,(0,.0150,.128),(.008,.006,.145),.002); [b.cyl(K,(0,.0118,.091+.018*k),.0034,.0012,1,10,.0002) for k in range(5)]
    side(b,D,[(-.122,.0455),(-.150,.0505),(-.262,.0505),(-.268,.044),(-.270,-.082),(-.262,-.089),(-.244,-.087),(-.228,-.056),(-.188,-.008),(-.165,.001),(-.122,.006)],.0235,bev=.006)
    for s in(-1,1):
        side(b,D,[(-.128,.042),(-.150,.0485),(-.252,.0485),(-.258,.040),(-.256,.024),(-.130,.018)],.0070,x=s*.0150,bev=.0032)
        side(b,K,[(-.196,.004),(-.232,.005),(-.244,-.040),(-.230,-.046),(-.200,-.012)],.0008,x=s*.01185,bev=.0003); screw(b,(s*.0118,.010,.150),.0045,0,s,'slot')
        for k in range(5): b.box(K,(s*.0186,.0335,.215+.0075*k),(.0006,.012,.0028),.0002)
    side(b,D,[(-.124,.004),(-.165,.000),(-.160,-.015),(-.128,-.010)],.012,bev=.003); b.box('rubber',(0,-.0190,.2755),(.033,.136,.012),.005,3)
    for k in range(10): b.box('rubber',(0,-.074+.012*k,.2820),(.027,.0045,.0024),.001)
    b.lathe(K,[(.0036,-.0122),(.0058,-.0122),(.0058,.0122),(.0036,.0122),(.0036,-.0122)],(0,-.030,.250),0,16)
    # light on the right side of the handguard
    b.box(G,(.0245,.0285,-.392),(.009,.014,.032),.002); [screw(b,(.0290,.0285,-.392+s*.01),.0022,0,1) for s in(-1,1)]
    b.lathe(G,[(0,-.049),(.0112,-.049),(.0124,-.047),(.0124,-.030),(.0092,-.022),(.0092,.030),(.0104,.031),(.0104,.041),(.0088,.044),(0,.044)],(.0378,.029,-.395),2,26); b.cyl('lens',(.0378,.029,-.4447),.0104,.0012,2,22)
    for k in range(12): a=k*np.pi/6; b.box(K,(.0378+np.cos(a)*.0104,.029+np.sin(a)*.0104,-.3593),(.0014,.0014,.008),.0003)
    b.cyl('rubber',(.0378,.029,-.3505),.0072,.0035,2,16,.001)
    return b
def rifle_bolt():
    b=Gun(); S,K='gun_steel','gun_dark'; x,y=.0063,.0272
    b.lathe(S,[(0,-.023),(.0070,-.023),(.0070,-.032),(.0090,-.036),(.0090,-.064),(.0083,-.065),(.0083,-.069),(.0090,-.070),(.0090,-.101),(.0072,-.103),(.0062,-.103),(.0062,-.109),(.0068,-.109),(.0068,-.113),(0,-.113)][::-1],(x,y,0),2,26)
    for k in range(7): b.box(K,(x+.0085,y+.0035,-.049-.0032*k),(.0012,.0052,.0015),.0003)
    for z in(-.080,-.091): b.cyl(K,(x+.0089,y-.0012,z),.0022,.0007,0,12,.0001)
    b.box(S,(x+.0068,y+.0062,-.085),(.0030,.0030,.030),.0007); b.cyl(S,(x+.0050,y+.0075,-.096),.0032,.0030,0,12,.0006) # cam pin
    side(b,S,[(.100,y-.0022),(.1125,y-.0022),(.1135,y-.0008),(.1135,y+.0028),(.100,y+.0028)],.0022,x=x+.0075,bev=.0004); b.cyl(K,(x+.0086,y+.0004,-.104),.0008,.0006,0,8,.0001)
    return b
def rifle_dust():
    b=Gun(); G,K='gun_metal','gun_dark'; z0,z1=-.1100,-.0430; zc=(z0+z1)/2
    ext(b,G,[(.0182,.0172),(.0192,.0170),(.0196,.0190),(.0196,.0362),(.0190,.0374),(.0182,.0372)],z0,z1,.0005)
    b.box(G,(.0198,.0272,zc),(.0008,.0095,.050),.0004); b.box(G,(.0198,.0345,zc),(.0008,.0018,.058),.0004)
    b.cyl(G,(.0188,.0170,zc),.0011,z1-z0+.006,2,10,.0002); b.cyl(G,(.0188,.0170,zc),.0016,.008,2,10,.0003)
    b.box(G,(.0180,.0355,zc),(.0012,.0028,.007),.0003); b.box(K,(.0181,.027,zc),(.0004,.012,.040),.0001)
    return b
def rifle_handle():
    b=Gun(); G,K='gun_metal','gun_dark'
    b.box(G,(0,.0485,.012),(.0078,.0056,.092),.0012); b.box(G,(0,.0462,-.028),(.006,.004,.012),.0006)
    ext(b,G,[(-.0125,.0440),(.0125,.0440),(.0135,.0485),(.0105,.0528),(-.0105,.0528),(-.0135,.0485)],.0575,.0690,.001)
    for s in(-1,1):
        b.box(G,(s*.0180,.0482,.0645),(.0130,.0064,.0095),.0022)
        for k in range(3): b.box(K,(s*(.0170+.0028*k),.0515,.0645),(.0010,.0004,.0080),.0001)
    b.box(G,(-.0195,.0482,.0585),(.0052,.0055,.012),.0012); b.cyl('gun_steel',(-.0175,.0522,.062),.0016,.0014,1,8,.0002)
    return b
def rifle_trigger():
    b=Gun(); side(b,'gun_metal',[(.0135,-.030),(.0100,-.040),(.0092,-.047),(.0118,-.0548),(.0085,-.0580),(.0040,-.0520),(.0022,-.044),(.0040,-.036),(.0065,-.030)],.0066,bev=.0012); return b
def rifle_release():
    b=Gun(); G,K='gun_metal','gun_dark'
    side(b,G,[(.043,.0005),(.054,.0005),(.054,-.012),(.050,-.0135),(.043,-.0100)],.0030,x=-.0167,bev=.0008); side(b,G,[(.046,-.012),(.0515,-.012),(.051,-.026),(.046,-.026)],.0030,x=-.0162,bev=.001)
    for k in range(4): b.box(K,(-.0184,-.0015-.0026*k,-.0485),(.0006,.0011,.008),.0002)
    return b
def rifle_magrel():
    b=Gun(); b.cyl('gun_metal',(.0150,-.0215,-.0425),.0056,.0050,0,20,.001)
    for k in range(3): b.box('gun_dark',(.0176,-.0235+.0020*k,-.0425),(.0005,.0009,.008),.0002)
    return b
def rifle_selector():
    b=Gun(); G='gun_metal'; y,z=-.0205,.026
    for s in(-1,1):
        b.cyl(G,(s*.0142,y,z),.0052,.0034,0,18,.0006); b.cyl('gun_dark',(s*.0162,y,z),.0022,.0006,0,6,.0001)
        l=1 if s<0 else .55; side(b,G,[(-.026+.0035,y+.0030),(-.026+.022*l,y+.0022),(-.026+.022*l,y-.0022),(-.026+.0035,y-.0030)],.0030,x=s*.0168,bev=.0008)
    return b
def rifle_mag(big=False):
    b=Gun(); c=[(.0640,-.05),(.0665,-.09),(.0735,-.13),(.0850,-.17),(.0990,-.203)]; w=.059
    if big: c=c+[(.1170,-.240),(.1390,-.276)]
    front=[(z+w,y+.004*i) for i,(z,y) in enumerate(c)]
    side(b,'gun_tan',[(.0640,-.012)]+c+front[::-1]+[(.0640+w,-.012)],.0215,bev=.0022)
    for i in range(len(c)-1):
        (z0,y0),(z1,y1)=c[i],c[i+1]
        for u in(.35,.8): z=z0+(z1-z0)*u; y=y0+(y1-y0)*u; side(b,'gun_tan',[(z+.006,y),(z+.007,y-.004),(z+w-.006,y+.001),(z+w-.007,y+.005)],.0238,bev=.0009)
        for s in(-1,1):
            za=z0+w*.22; zb=z1+w*.22
            if i>0: side(b,'gun_tan',[(za,y0),(za+.0025,y0),(zb+.0025,y1),(zb,y1)],.0007,x=s*.0110,bev=.0003)
    side(b,'gun_tan',[(.0650,-.060),(.1225,-.058),(.1228,-.064),(.0655,-.066)],.0232,bev=.001)
    lips_and_follower(b,'gun_tan','gun_metal',.064,.123,-.012,.0105,.010)
    z,y=c[-1]; f=front[-1]; side(b,'gun_tan',[(z-.0025,y+.004),(z,y-.006),(f[0]+.005,f[1]-.006),(f[0]+.0025,f[1]+.004)],.0265,bev=.002)
    return b
def lips_and_follower(b,mat,lip,z0,z1,y,hx,h):
    """open top of a box magazine: walls round the mouth, curled feed lips at the rear half, the follower inside (z forward)"""
    for s in(-1,1): side(b,lip,[(z0+.0008,y-.001),(z0+.0008,y+h),(z0+.010,y+h+.0004),(z0+(z1-z0)*.55,y+h*.55),(z0+(z1-z0)*.62,y-.001)],.0014,x=s*(hx-.0008),bev=.0004)
    side(b,mat,[(z0,y-.002),(z0+.0022,y-.002),(z0+.0022,y+h*.7),(z0,y+h*.7)],hx*2,bev=.0006)
    side(b,mat,[(z1-.0022,y-.002),(z1,y-.002),(z1,y+.0035),(z1-.0022,y+.0035)],hx*2,bev=.0006)
    for s in(-1,1): side(b,mat,[(z0+(z1-z0)*.55,y-.002),(z1,y-.002),(z1,y+.0035),(z0+(z1-z0)*.55,y+.0035)],.0014,x=s*(hx-.0008),bev=.0004)
    side(b,'gun_dark',[(z0+.003,y-.0005),(z1-.003,y-.0005),(z1-.003,y+.0006),(z0+.003,y+.0006)],hx*2-.0035,bev=.0003) # follower
    side(b,'gun_dark',[(z0+.008,y),(z1-.012,y),(z1-.014,y+.002),(z0+.010,y+.002)],hx*.8,x=-hx*.25,bev=.0006)
def two_rounds(kind,y,z_head,dx=.0029,dy=.0078):
    """the top two cartridges between the lips; z_head world"""
    b=Gun(); L=CAL[kind][0]
    round_cal(b,kind,(dx,y,z_head-L/2),n=18); round_cal(b,kind,(-dx,y-dy,z_head-L/2),n=18); return b
# ---------- pistols: frame with a hollow grip, hollow slide, barrel, controls ----------
def grip_shell(b,mat,outer,inner,r=.008,ri=.0025,k=4):
    """a hollow grip from level sections (y, z_front, z_back, half width) top to bottom, open at both ends"""
    def ring(y,f,a,hx,rad,d=0): p=rr(0,-(f+a)/2,hx-d,abs(f-a)/2-d,rad,k); return np.column_stack([p[:,0],np.full(len(p),y),p[:,1]])
    outer=[outer[0],tuple(a+(c-a)*.36 for a,c in zip(outer[0],outer[1])),*outer[1:]] # a ring just under the top keeps the shading of the buried edge small
    o=[ring(*s,r) for s in outer]; i=[ring(*s,ri) for s in inner]; last=outer[-1]
    loft(b,mat,o+[ring(last[0]-.0012,*last[1:],r,.0012),ring(last[0]-.0012,*inner[-1][1:],ri,-.0004)]+i[::-1]+[ring(inner[0][0],*outer[0][1:],r,.0004),o[0]],48)
def mag_line(y,m):
    """front and back of a pistol magazine at height y; m = (top y, front, back, bottom y, front, back)"""
    t=(m[0]-y)/(m[0]-m[3]); return m[1]+(m[4]-m[1])*t, m[2]+(m[5]-m[2])*t
P9M=(.006,-.0115,-.0445,-.100,-.0285,-.0660)
P45M=(.006,-.0120,-.0450,-.100,-.0290,-.0645)
def pistol_mag(m,hx,D,kind,big=False,body='gun_metal'):
    b=Gun(); y0,f0,a0,y1,f1,a1=m; y1b=y1-(.026 if big else 0); f1b,a1b=mag_line(y1b,m)
    side(b,body,[(a0,y0),(f0,y0),(f1b,y1b),(a1b,y1b)],hx*2,bev=.0014)
    for y in np.arange(y0-.022,y1b+.008,-.014): # witness holes
        f,a=mag_line(y,m)
        for s in(-1,1): b.cyl('gun_dark',(s*(hx+.0001),y,-(f+a)/2+.006),.0018,.0004,0,10,.0001)
    lips_and_follower(b,body,body,a0,f0,y0,hx,.0062)
    side(b,D,[(a1b-.005,y1b+.001),(f1b+.006,y1b+.001),(f1b+.008,y1b-.008),(f1b+.004,y1b-.011),(a1b-.004,y1b-.011),(a1b-.007,y1b-.006)],.0262,bev=.0025)
    b.cyl('gun_dark',(0,y1b-.0111,-(f1b+a1b)/2),.0035,.0006,1,12,.0001)
    return b
def pistol_ammo(kind,m,y,dx):
    b=Gun(); L=CAL[kind][0]
    for x,dy in((dx,0),(-dx,-.0072)): round_cal(b,kind,(x,y+dy,-(m[2]+.0035+L/2)),n=18)
    return b
def bore_c(hx,top,yb,bore,r,slot,n=11,ch=.0022):
    """cross section of a slide around the barrel: a C open to the bottom"""
    a0=np.arccos(-slot/r); a0=2*np.pi-a0; a1=-(a0-np.pi)
    arc=[(r*np.cos(a),bore+r*np.sin(a)) for a in np.linspace(a0,a1,n)]
    return [(-hx,yb),(-slot,yb)]+arc+[(slot,yb),(hx,yb)]+top
def pistol(G='gun_metal',D='gun_poly',iron=True):
    b=Gun(); K,S='gun_dark','gun_steel'
    inner=[(y,mag_line(y,P9M)[0]+.0008,mag_line(y,P9M)[1]-.0008,.0101) for y in(.000,-.030,-.065,-.1005)]
    grip_shell(b,D,[(.001,.000,-.0530,.01215),(-.015,-.0068,-.0512,.0124),(-.032,-.0082,-.0548,.0132),(-.052,-.0122,-.0605,.0133),(-.075,-.0168,-.0668,.0133),(-.094,-.0208,-.0720,.0138),(-.100,-.0198,-.0752,.0150)],inner,r=.010)
    # frame above the grip: tang, walls round the magazine, dust cover with its rail
    side(b,D,[(-.047,-.012),(-.051,-.012),(-.050,-.002),(-.0615,.0062),(-.0605,.0092),(-.055,.0130),(-.0455,.0130)],.0243,bev=.0028)
    for s in(-1,1): side(b,D,[(-.046,-.004),(-.004,-.004),(-.004,.0130),(-.046,.0130)],.0024,x=s*.01105,bev=.0008)
    side(b,D,[(-.0050,.0130),(-.0050,-.0250),(.004,-.0200),(.030,-.0130),(.060,-.0105),(.127,-.0085),(.130,-.0050),(.130,.0130)],.0243,bev=.0032)
    for k in range(4): b.box(D,(0,-.0112,-.072-.0105*k),(.0200,.0062,.0055),.0006) # accessory rail
    for s in(-1,1):
        side(b,K,[(.066,.000),(.124,.000),(.124,.0024),(.066,.0024)],.0006,x=s*.01225,bev=.0002)
        for z,l in((-.050,.008),(.050,.014)): b.box(S,(s*.0092,.0131,-z),(.0026,.0005,l),.0001) # steel rails
        pin(b,-.0005,.0065,.0243,.0018,G)
    pin(b,.026,-.002,.0243,.0026,G); b.box(G,(-.0126,.0040,-.030),(.0012,.0042,.013),.0006)
    # recoil spring and guide
    b.cyl(S,(0,.0178,-.078),.0024,.100,2,10,.0004)
    for k in range(26): b.lathe(G,[(.0028,-.0011),(.0039,-.0005),(.0039,.0005),(.0028,.0011)],(0,.0178,-.034-.0036*k),2,12)
    # grip texture, front strap grooves, back strap
    for k in range(11):
        y=-.028-.0064*k; f,a=mag_line(y,P9M); f+=.0045; a-=.0040
        for s in(-1,1): b.box(K,(s*(.01305+.0006*min(1,k/3)),y,-(f+a)/2),(.0010,.0022,abs(f-a)*.62),0)
    for k in range(3):
        y=-.040-.019*k; f=np.interp(-y,[.032,.052,.075,.094],[-.0082,-.0122,-.0168,-.0208]); b.cyl(D,(0,y,-f+.0006),.0016,.019,0,10,.0006)
    for k in range(8): y=-.038-.0068*k; a=np.interp(-y,[.032,.052,.075,.094],[-.0548,-.0605,-.0668,-.0720]); b.box(K,(0,y,-a),(.014,.0016,.0012),0)
    # trigger guard
    b.tube(D,[(0,-.018,.001),(0,-.034,-.0035),(0,-.0415,-.014),(0,-.0425,-.034),(0,-.040,-.0465),(0,-.030,-.0500),(0,-.011,-.0525)],.0031,10)
    # tactical light
    b.box(D,(0,-.0230,-.090),(.0265,.019,.052),.004,2); b.lathe(G,[(0,-.0085),(.0108,-.0085),(.0118,-.007),(.0118,.0085),(0,.0085)],(0,-.0230,-.122),2,20); b.cyl('lens',(0,-.0230,-.1307),.0094,.001,2,18)
    for s in(-1,1): b.box(G,(s*.0140,-.0220,-.072),(.0030,.007,.014),.001); screw(b,(s*.0133,-.0230,-.100),.0026,0,s,mat=G)
    return b
def serrations(b,z0,n,x,yb=.0170,yt=.0385,step=.0047,lean=8):
    for k in range(n):
        for s in(-1,1): b.box('gun_dark',(0,0,0),(.0008,yt-yb,.0020),0,M=T((s*x,(yb+yt)/2,-(z0+step*k)),(lean,0,0)))
def sights(b,zf=.120,zr=-.046):
    G='gun_metal'
    b.box(G,(0,.0440,-zf),(.0036,.0068,.0075),.0009); b.cyl('gun_dot',(0,.0452,-zf+.0040),.0011,.0005,2,10,.0001)
    ext(b,G,[(-.0105,.0412),(.0105,.0412),(.0100,.0477),(.0024,.0477),(.0024,.0440),(-.0024,.0440),(-.0024,.0477),(-.0100,.0477)],-zr-.0045,-zr+.0045,.0005)
    for s in(-1,1): b.cyl('gun_dot',(s*.0064,.0452,-zr+.0047),.0011,.0005,2,10,.0001)
def pistol_slide():
    b=Gun(); G,K,S='gun_metal','gun_dark','gun_steel'; hx=.0126; top=[(hx,.0365),(.0100,.0415),(-.0100,.0415),(-hx,.0365)]
    ext(b,G,[(-hx,.0133),(-.0094,.0133),(-.0094,.0160),(.0094,.0160),(.0094,.0133),(hx,.0133)]+top,.060,-.002,.0009)
    ext(b,G,[(-hx,.0133),(-.0078,.0133),(-.0056,.0200),(-.0056,.0415),(-.0100,.0415),(-hx,.0365)],-.002,-.040,.0003)
    ext(b,G,[(.0078,.0133),(hx,.0133),(hx,.0213),(.0078,.0213)],-.002,-.040,.0003)
    ext(b,G,bore_c(hx,top,.0133,.0292,.0074,.0060),-.040,-.1335,.0010)
    serrations(b,-.053,7,hx+.00005); serrations(b,.094,5,hx+.00005)
    b.box(K,(0,.0280,.06015),(.0150,.0200,.0006),.0001); b.box(S,(0,.0280,.0605),(.0105,.0150,.0006),.0001); b.cyl(K,(0,.0300,.0609),.0018,.0006,2,10,.0001) # firing pin plate
    side(b,S,[(-.022,.0286),(.0015,.0286),(.0030,.0300),(.0030,.0325),(-.022,.0325)],.0012,x=hx+.0001,bev=.0003); b.box(K,(hx+.0002,.0306,.0105),(.0010,.0050,.0012),0)
    b.cyl(K,(0,.0292,.0016),.0016,.0010,2,8,.0001)
    b.cyl(G,(0,.0180,-.1322),.0038,.0030,2,16,.0006); b.cyl(K,(0,.0180,-.1339),.0016,.0006,2,10,.0001)
    mark(b,'9-19',hx+.00005,.0250,.050,.0050); mark(b,'PL-0386',-hx-.00005,.0250,.062,.0048)
    sights(b)
    return b
def pistol_barrel(r=.0069,end=.137,hood_y=.0216,rim=.0048,hr=.0122):
    b=Gun(); K,S='gun_dark','gun_steel'; bore=.0292
    ext(b,S,[(-.0052,hood_y),(hr,hood_y),(hr,.0392),(hr-.002,.0412),(-.0032,.0412),(-.0052,.0392)],-.0042,-.0396,.0006)
    b.lathe(S,[(0,-end),(r*.55,-end),(r*.62,-end+.0004),(r-.0006,-end),(r,-end+.0006),(r,-.0395),(0,-.0395)],(0,bore,0),2,22)
    b.cyl(K,(0,bore,-end-.0001),rim,.0006,2,18,.0001); b.cyl(K,(0,bore,-.0040),rim+.0002,.0006,2,18,.0001) # bore and chamber
    side(b,S,[(.006,hood_y+.001),(.024,hood_y+.001),(.019,.0168),(.010,.0162)],.0090,bev=.0012) # locking lug and feed ramp
    b.box(K,(.0035,.0413,-.022),(.0080,.0003,.0018),.0001)
    return b
def pistol_trigger():
    b=Gun(); side(b,'gun_poly',[(.020,-.008),(.0142,-.017),(.0132,-.025),(.0165,-.034),(.0128,-.0366),(.0082,-.029),(.0075,-.019),(.011,-.009)],.0072,bev=.0016)
    side(b,'gun_dark',[(.0185,-.015),(.0170,-.024),(.0192,-.0315),(.0166,-.032),(.0144,-.024),(.0160,-.015)],.0024,bev=.0006); return b
def pistol_release():
    b=Gun(); G,K='gun_metal','gun_dark'
    side(b,G,[(-.026,.0078),(-.006,.0078),(.012,.0050),(.012,.0010),(-.004,.0040),(-.026,.0035)],.0022,x=-.0133,bev=.0006)
    side(b,G,[(-.028,.0128),(-.018,.0128),(-.018,.0078),(-.026,.0050),(-.028,.0060)],.0034,x=-.0146,bev=.0008)
    for k in range(3): b.box(K,(-.0164,.0100,.0260-.0030*k),(.0006,.0048,.0011),0)
    return b
def pistol_magrel():
    b=Gun(); b.box('gun_poly',(-.0130,-.0215,.0125),(.0052,.0095,.0095),.0022)
    for k in range(3): b.box('gun_dark',(-.0157,-.0238+.0024*k,.0125),(.0006,.0009,.007),0)
    return b
def p45():
    """heavy single action pistol: steel frame, walnut panels, hammer, thumb safety and grip safety"""
    b=Gun(); G,F,K,S='gun_metal','gun_steel','gun_dark','gun_steel'; W_='gun_wood'; F='gun_supp'
    inner=[(y,mag_line(y,P45M)[0]+.0008,mag_line(y,P45M)[1]-.0008,.0080) for y in(.000,-.030,-.065,-.1005)]
    grip_shell(b,F,[(.001,-.0010,-.0515,.0106),(-.015,-.0070,-.0505,.0106),(-.035,-.0090,-.0540,.0108),(-.060,-.0135,-.0610,.0110),(-.085,-.0185,-.0690,.0110),(-.100,-.0215,-.0735,.0112)],inner,r=.006)
    side(b,F,[(-.047,-.008),(-.052,-.006),(-.056,.004),(-.062,.0075),(-.060,.0130),(-.0455,.0130)],.0205,bev=.0025)
    side(b,F,[(-.050,.000),(-.060,.0045),(-.0735,.0030),(-.0765,-.0005),(-.072,-.0035),(-.060,-.0050),(-.054,-.016),(-.049,-.016)],.0125,bev=.0028) # grip safety with beavertail
    for s in(-1,1): side(b,F,[(-.046,-.004),(-.004,-.004),(-.004,.0130),(-.046,.0130)],.0030,x=s*.0098,bev=.001)
    side(b,F,[(-.005,.0130),(-.005,-.0240),(.006,-.0180),(.016,-.0090),(.092,-.0080),(.097,-.0030),(.097,.0130)],.0232,bev=.0024)
    for s in(-1,1): b.box(S,(s*.0090,.0131,-.050),(.0026,.0005,.016),.0001); b.box(K,(s*.01162,.0070,-.050),(.0004,.0016,.070),0)
    b.cyl(S,(0,.0178,-.080),.0026,.095,2,10,.0004)
    for k in range(24): b.lathe(G,[(.0030,-.0011),(.0042,-.0005),(.0042,.0005),(.0030,.0011)],(0,.0178,-.036-.0038*k),2,12)
    # walnut panels with two screws, checkered diamonds; flat mainspring housing
    for s in(-1,1):
        side(b,W_,[(-.0455,-.010),(-.0130,-.010),(-.0165,-.040),(-.0270,-.092),(-.0600,-.092),(-.0480,-.040)],.0046,x=s*.0119,bev=.0022)
        for y,z in((-.021,-.029),(-.082,-.043)): screw(b,(s*.0141,y,-z),.0036,0,s,'slot')
        for k in range(8):
            for j in range(5):
                y=-.031-.0062*k; z=-.0215-.0052*j-.0014*k-(.0026 if k%2 else 0)
                b.box(K,(0,0,0),(.0006,.0026,.0026),0,M=T((s*.01425,y,-z),(45,0,0)))
    for k in range(13): y=-.040-.0046*k; a=np.interp(-y,[.035,.060,.085,.100],[-.0540,-.0610,-.0690,-.0735]); b.box(K,(0,y,-a),(.015,.0014,.0012),0)
    pin(b,-.052,-.070,.0205,.0022,G); pin(b,-.0005,.0065,.0232,.0020,G); pin(b,-.052,.004,.0205,.0024,G)
    b.tube(F,[(0,-.017,.000),(0,-.032,-.004),(0,-.0405,-.015),(0,-.0410,-.033),(0,-.035,-.0455),(0,-.022,-.0480),(0,-.008,-.0470)],.0030,10)
    return b
def p45_slide():
    b=Gun(); G,K,S='gun_metal','gun_dark','gun_steel'; hx=.0118
    top=[(hx,.0325)]+[(hx*np.cos(a),.0325+.0090*np.sin(a)) for a in np.linspace(0,np.pi,9)[1:-1]]+[(-hx,.0325)]
    ext(b,G,[(-hx,.0133),(-.0088,.0133),(-.0088,.0160),(.0088,.0160),(.0088,.0133),(hx,.0133)]+top,.055,-.002,.0009)
    ext(b,G,[(-hx,.0133),(-.0076,.0133),(-.0056,.0200),(-.0056,.0412),(-.0090,.0385),(-hx,.0325)],-.002,-.040,.0003)
    ext(b,G,[(.0076,.0133),(hx,.0133),(hx,.0213),(.0076,.0213)],-.002,-.040,.0003)
    ext(b,G,bore_c(hx,top,.0133,.0292,.0090,.0062),-.040,-.1335,.0010)
    serrations(b,-.050,9,hx+.00005,.0165,.0330,.0030,14)
    for s in(-1,1): side(b,K,[(.030,.0185),(.100,.0185),(.100,.0192),(.030,.0192)],.0005,x=s*(hx+.0001),bev=.0001)
    b.box(K,(0,.0270,.05515),(.0140,.0180,.0006),.0001); b.cyl(S,(0,.0300,.0556),.0036,.0010,2,14,.0002)
    side(b,S,[(-.024,.0288),(.0015,.0288),(.0030,.0300),(.0030,.0322),(-.024,.0322)],.0012,x=hx+.0001,bev=.0003)
    # barrel bushing and recoil spring plug
    b.lathe(S,[(.0073,-.1390),(.0090,-.1390),(.0096,-.1384),(.0096,-.1320),(.0073,-.1320),(.0073,-.1390)],(0,.0292,0),2,24)
    b.lathe(S,[(0,-.1384),(.0050,-.1384),(.0058,-.1376),(.0058,-.1320),(0,-.1320)],(0,.0146+.0010,0),2,20)
    mark(b,'45',hx+.00005,.0235,.046,.0060); mark(b,'1102-7',-hx-.00005,.0235,.030,.0046)
    sights(b,.122,-.043)
    return b
def p45_barrel(): return pistol_barrel(.0070,.1405,.0216,.0059,.0115)
def p45_hammer():
    b=Gun(); G,K='gun_metal','gun_dark'
    side(b,G,[(-.0565,.0040),(-.0635,.0035),(-.0660,.0090),(-.0700,.0150),(-.0775,.0185),(-.0790,.0235),(-.0755,.0250),(-.0700,.0215),(-.0620,.0165),(-.0565,.0120)],.0068,bev=.0012)
    for k in range(5): z=-.0712-.0016*k; y=.0222+.0007*k; b.box(K,(0,y,-z),(.0058,.0007,.0008),0)
    for s in(-1,1): b.cyl(K,(s*.0035,.0095,.0605),.0024,.0004,0,12,.0001)
    return b
def p45_trigger():
    b=Gun(); side(b,'gun_steel',[(.0215,-.010),(.0185,-.018),(.0185,-.029),(.0135,-.0300),(.0105,-.028),(.0105,-.012),(.012,-.009)],.0070,bev=.0012)
    for k,y in enumerate((-.015,-.0195,-.024)):
        for s in(-1,1): b.cyl('gun_dark',(s*.00355,y,-.0150),.0018,.0004,0,10,.0001)
    return b
def p45_release():
    b=Gun(); G,K='gun_metal','gun_dark'
    side(b,G,[(-.030,.0125),(-.016,.0125),(-.012,.0085),(.012,.0075),(.016,.0045),(.012,.0020),(-.014,.0035),(-.028,.0060)],.0026,x=-.0133,bev=.0007)
    b.cyl('gun_steel',(-.0146,.0048,-.012),.0028,.0012,0,12,.0003)
    for k in range(4): b.box(K,(-.0147,.0105,.0280-.0030*k),(.0006,.0040,.0010),0)
    return b
def p45_magrel():
    b=Gun(); b.cyl('gun_metal',(-.0125,-.0195,.0100),.0044,.0050,0,18,.0009)
    for k in range(3): b.box('gun_dark',(-.0151,-.0214+.0019*k,.0100),(.0005,.0008,.0060),0)
    return b
def p45_selector():
    b=Gun(); G,K='gun_metal','gun_dark'
    side(b,G,[(-.049,.0110),(-.041,.0110),(-.026,.0090),(-.022,.0062),(-.025,.0045),(-.042,.0050),(-.049,.0050)],.0030,x=-.0133,bev=.0009)
    b.cyl(G,(-.0124,.0075,.046),.0042,.0048,0,16,.0007); b.cyl(K,(-.0150,.0075,.046),.0014,.0006,0,8,.0001)
    for k in range(3): b.box(K,(-.0153,.0078,.0290-.0026*k),(.0005,.0030,.0009),0)
    return b
# ---------- pump shotgun ----------
def octo2(hx,y0,y1,c): return [(-hx+c,y0),(hx-c,y0),(hx,y0+c),(hx,y1-c),(hx-c,y1),(-hx+c,y1),(-hx,y1-c),(-hx,y0+c)]
def shotgun():
    """pump-action shotgun: receiver with ejection port and loading port, barrel over magazine tube, synthetic stock"""
    b=Gun(); G,D,K,S='gun_metal','gun_poly','gun_dark','gun_steel'; hx=.0170
    full=[(-hx+.004,-.022),(hx-.004,-.022),(hx,-.017),(hx,.043),(.0120,.0545),(.0090,.0567),(-.0090,.0567),(-.0120,.0545),(-hx,.043),(-hx,-.017)]
    # z forward -0.085..0.128; loading port underneath .030...115, ejection port right .010...085
    ext(b,G,full,.085,-.010,.0012)                                                  # rear
    ext(b,G,[(-hx+.004,-.022),(-.0125,-.022),(-.0125,.012),(-.0060,.012),(-.0060,.0405),(.0168,.0405)]+full[4:],-.085,-.030,.0003)   # both ports
    ext(b,G,[(.0125,-.022),(hx-.004,-.022),(hx,-.017),(hx,.0150),(.0125,.0150)],-.030,-.085,.0003)     # wall under the ejection port
    ext(b,G,[(-hx+.004,-.022),(-.0125,-.022),(-.0125,.012),(.0125,.012),(.0125,-.022),(hx-.004,-.022),(hx,-.017)]+full[3:],-.115,-.085,.0003) # loading port only
    ext(b,G,full,-.128,-.115,.0012)
    ext(b,G,[(-hx+.004,-.022),(-.0125,-.022),(-.0125,.012),(.0125,.012),(.0125,-.022),(hx-.004,-.022),(hx,-.017)]+full[3:],-.030,-.010,.0003)
    for z in(-.0105,-.0848): b.box(K,(.0052,.0270,z),(.0215,.0265,.0005),0)
    b.box(K,(-.0058,.0265,-.048),(.0004,.0275,.074),0); b.box(K,(0,.0115,-.072),(.0246,.0004,.084),0); b.cyl(S,(.0040,.036,-.0852),.0130,.0010,2,20,.0002); b.cyl(K,(.0040,.036,-.0844),.0096,.0006,2,18,.0001)
    rail(b,.0646,.045,-.125)
    mark(b,'12-76',-hx-.00005,.024,.040,.0055); mark(b,'SF-2207',-hx-.00005,.014,.042,.0042)
    for z,y in((-.055,-.012),(.070,-.012)): pin(b,z,y,hx*2,.0030,G)
    # trigger group
    side(b,D,[(-.056,-.018),(.026,-.020),(.022,-.031),(-.052,-.031)],.0250,bev=.002)
    b.tube(D,[(0,-.028,-.020),(0,-.052,-.018),(0,-.0630,-.002),(0,-.0630,.026),(0,-.048,.045),(0,-.028,.050)],.0036,10)
    # barrel and magazine tube with cap, ring and bead
    b.lathe(G,[(0,-.2400),(.0106,-.2400),(.0118,-.2388),(.0118,.2400),(0,.2400)],(0,.036,-.363),2,26); b.cyl(K,(0,.036,-.6032),.0093,.0008,2,20,.0001)
    b.cyl(G,(0,.006,-.335),.0118,.415,2,24,.001); b.lathe(G,[(0,-.012),(.0100,-.012),(.0132,-.008),(.0132,.010),(0,.010)],(0,.006,-.548),2,24); b.cyl(S,(0,.006,-.5605),.0045,.004,2,8,.0006)
    for k in range(18): a=k*np.pi/9; b.box(K,(np.cos(a)*.0131,.006+np.sin(a)*.0131,-.549),(.0011,.0011,.014),0)
    ext(b,G,[(-.010,-.004),(.010,-.004),(.014,.006),(.012,.036),(.006,.047),(-.006,.047),(-.012,.036),(-.014,.006)],-.506,-.494,.001) # barrel ring
    b.cyl(S,(0,.0490,-.592),.0022,.0030,1,10,.0005); b.cyl('gun_dot',(0,.0515,-.592),.0019,.0024,1,10,.0006)
    screw(b,(.0135,.012,-.500),.0030,0,1,mat=G)
    # synthetic stock and grip
    side(b,D,[(-.080,.038),(-.105,.033),(-.140,.022),(-.255,.014),(-.300,.012),(-.306,-.112),(-.298,-.118),(-.240,-.092),(-.165,-.045),(-.120,-.040),(-.078,-.020)],.0345,bev=.010)
    stack(b,D,[(-.118,-.104,-.140,.0130),(-.110,-.0990,-.1415,.0150),(-.085,-.0900,-.1330,.0148),(-.062,-.0820,-.1240,.0144),(-.045,-.0740,-.1230,.0142),(-.030,-.0700,-.1220,.0140),(-.018,-.0650,-.1150,.0135)],r=.010)
    for k in range(10):
        y=-.052-.0062*k; a=np.interp(-y,[.045,.062,.085,.110],[-.1230,-.1240,-.1330,-.1415]); f=np.interp(-y,[.045,.062,.085,.110],[-.0740,-.0820,-.0900,-.0990])
        for s in(-1,1): b.box(K,(s*.01488,y,-(f+a)/2),(.0010,.0020,(f-a)*.55),0)
    for s in(-1,1): side(b,K,[(-.180,.000),(-.270,-.004),(-.284,-.070),(-.250,-.066)],.0008,x=s*.01735,bev=.0003)
    b.box('rubber',(0,-.052,.309),(.036,.132,.019),.006,3)
    for k in range(9): b.box('rubber',(0,-.106+.0135*k,.3190),(.028,.0048,.0022),.001)
    # light on a clamp round the tube
    b.box(G,(.021,.006,-.46),(.012,.014,.032),.002); b.lathe(G,[(0,-.045),(.0112,-.045),(.0124,-.043),(.0124,-.028),(.0092,-.02),(.0092,.030),(.0088,.043),(0,.043)],(.034,.006,-.475),2,24); b.cyl('lens',(.034,.006,-.5207),.0104,.0012,2,20)
    for s in(-1,1): screw(b,(.0272,.006,-.460+s*.01),.0022,0,1,mat=G)
    return b
def shotgun_bolt():
    b=Gun(); S,K='gun_steel','gun_dark'
    b.lathe(S,[(0,-.098),(.0098,-.098),(.0104,-.097),(.0104,-.012),(0,-.012)],(.0060,.0280,0),2,24)
    for k in range(6): b.box(K,(.0164,.0280,-.022-.0038*k),(.0006,.0100,.0016),0)
    side(b,S,[(.070,.0262),(.096,.0262),(.098,.0285),(.096,.0325),(.070,.0325)],.0022,x=.0158,bev=.0005) # extractor
    b.box(K,(.0165,.0293,-.058),(.0005,.0040,.018),0); b.box(S,(.0070,.0388,-.060),(.0070,.0030,.040),.0008)
    return b
def shotgun_pump():
    b=Gun(); D,K,S='gun_poly','gun_dark','gun_steel'; R=.0238
    A=np.radians(np.arange(0,361,11.25))[:-1]
    def ring(z,rx,ry): return np.column_stack([np.cos(A)*rx,np.sin(A)*ry+.003,np.full(len(A),z)])
    z=[(-.385,.0185,.0185),(-.383,.0220,.0215),(-.377,.0262,.0248),(-.372,.0232,.0222)]
    for k in range(9): c=-.362+.0140*k; z+=[(c-.0035,.0232,.0222),(c-.0022,.0215,.0206),(c+.0022,.0215,.0206),(c+.0035,.0232,.0222)]
    z+=[(-.238,.0232,.0222),(-.232,.0258,.0244),(-.226,.0218,.0212),(-.225,.0185,.0185)]
    inner=[ring(-.225,.0122,.0122),ring(-.385,.0122,.0122)]
    loft(b,D,[ring(*v) for v in z]+inner+[ring(*z[0])],28)
    for s in(-1,1):
        side(b,S,[(.085,-.0060),(.232,-.0060),(.232,.0030),(.085,.0030)],.0024,x=s*.0138,bev=.0006) # action bars
    return b
def shotgun_lifter():
    b=Gun(); G='gun_metal'
    for s in(-1,1): side(b,G,[(.028,-.0180),(.112,-.0205),(.112,-.0165),(.028,-.0130)],.0040,x=s*.0095,bev=.0008)
    side(b,G,[(.094,-.0205),(.112,-.0205),(.112,-.0180),(.094,-.0180)],.0150,bev=.0006)
    side(b,G,[(.030,-.0175),(.046,-.0180),(.046,-.0150),(.030,-.0145)],.0150,bev=.0006)
    return b
def shotgun_trigger():
    b=Gun(); side(b,'gun_metal',[(.004,-.029),(-.0005,-.037),(-.0010,-.045),(.0022,-.0525),(-.0015,-.0550),(-.0065,-.049),(-.0075,-.041),(-.006,-.033),(-.003,-.029)],.0070,bev=.0013); return b
def shotgun_selector():
    b=Gun(); b.cyl('gun_metal',(0,-.0245,.036),.0040,.0285,0,14,.001); b.cyl('gun_red',(-.0147,-.0245,.036),.0032,.0012,0,14,.0003); return b
def shotgun_release():
    b=Gun(); side(b,'gun_metal',[(.026,-.0215),(.040,-.0230),(.044,-.0290),(.038,-.0345),(.032,-.0300),(.026,-.0270)],.0040,x=-.0140,bev=.001); return b
# ---------- roller delayed submachine gun ----------
def mp():
    """compact submachine gun: tube receiver with a real port, cocking tube on top, hollow magazine well, slim forearm"""
    b=Gun(); G,D,K,S='gun_metal','gun_poly','gun_dark','gun_steel'
    full=[(-.0157,-.0035),(.0157,-.0035),(.0157,.0200),(.0180,.0240),(.0182,.0360),(.0150,.0430),(.0095,.0478),(.0090,.0565),(-.0090,.0565),(-.0095,.0478),(-.0150,.0430),(-.0182,.0360),(-.0180,.0240),(-.0157,.0200)]
    cut=full[:3]+[(.0172,.0222),(.0095,.0200),(.0085,.0000),(-.0062,.0000),(-.0062,.0405),(.0164,.0405)]+full[5:]
    ext(b,G,full,.078,-.066,.0009); ext(b,G,cut,-.066,-.112,.0002); ext(b,G,full,-.112,-.186,.0009)
    for z in(-.0665,-.1115): b.box(K,(.0016,.0196,z),(.0152,.0380,.0006),0)
    b.box(K,(-.0059,.020,-.089),(.0004,.040,.044),0); b.cyl(S,(.0045,.0300,-.1130),.0064,.0016,2,18,.0003); b.cyl(K,(.0045,.0300,-.1121),.0050,.0006,2,14,.0001)
    for s in(-1,1): side(b,G,[(-.060,.008),(.055,.008),(.055,.015),(-.060,.015)],.0016,x=s*.0160,bev=.0006) # stock rails
    side(b,G,[(.060,.0425),(.112,.0425),(.116,.0448),(.060,.0455)],.0270,bev=.0008)
    rail(b,.0646,.06,-.165)
    # trigger housing, grip and guard
    side(b,D,[(-.074,.0060),(.0690,.0060),(.0690,-.0240),(.052,-.030),(.004,-.034),(-.018,-.034),(-.060,-.036),(-.074,-.030)],.0280,bev=.004)
    for z,y in((-.062,-.004),(.050,-.004),(.010,-.020)): pin(b,z,y,.0280,.0030,G)
    stack(b,D,[(-.137,-.048,-.078,.0125),(-.131,-.0440,-.0820,.0146),(-.115,-.0400,-.0770,.0150),(-.095,-.0355,-.0710,.0145),(-.075,-.0310,-.0660,.0140),(-.060,-.0285,-.0645,.0136),(-.046,-.0250,-.0650,.0134),(-.031,-.0160,-.0720,.0134)],r=.0095)
    for k in range(10):
        t=k/9; z=-.0455-.0235*t; y=-.066-.058*t
        for s in(-1,1): b.box(K,(s*(.01395+.0009*t),y,-z),(.0010,.0022,.018),0)
    b.tube(D,[(0,-.032,.018),(0,-.056,.015),(0,-.067,-.002),(0,-.067,-.034),(0,-.055,-.05),(0,-.032,-.054)],.0036,8)
    mark(b,'0-S-F',-.01405,-.012,-.050,.0042); b.box('gun_red',(-.0141,-.0180,.028),(.0004,.0020,.005),0)
    mark(b,'9-19',-.01825,.0262,-.030,.0050); mark(b,'MP-30816',.01575,.0095,-.052,.0040)
    # magazine well
    for s in(-1,1): side(b,G,[(.070,.005),(.114,.005),(.114,-.044),(.110,-.049),(.073,-.046),(.070,-.040)],.0028,x=s*.0126,bev=.0009)
    side(b,G,[(.1095,.005),(.114,.005),(.114,-.044),(.1095,-.048)],.0250,bev=.0008); side(b,G,[(.070,.005),(.0755,.005),(.0755,-.045),(.070,-.040)],.0250,bev=.0008)
    # slim forearm with grooves, barrel, lugs
    A=np.radians(np.arange(22.5,360,45)); o=lambda z,rx,ry: np.column_stack([np.cos(A)*rx,np.sin(A)*ry+.018,np.full(8,z)])
    loft(b,D,[o(-.186,.010,.010),o(-.186,.0255,.0270),o(-.192,.0262,.0280),o(-.196,.0240,.0255),o(-.318,.0232,.0248),o(-.324,.0262,.0276),o(-.335,.0250,.0266),o(-.337,.0150,.0150),o(-.337,.009,.009)],30)
    for k in range(7):
        for s in(-1,1): b.box(K,(s*.0219,.019,-.206-.0165*k),(.0010,.018,.0055),0)
        b.box(K,(0,-.0052,-.206-.0165*k),(.015,.0010,.0055),0)
    pin(b,.192,.014,.048,.0032,G)
    b.cyl(G,(0,.030,-.350),.0122,.028,2,22,.001); b.lathe(S,[(0,-.415),(.0062,-.415),(.0072,-.4135),(.0076,-.409),(.0076,-.355),(0,-.355)],(0,.027,0),2,20); b.cyl(K,(0,.027,-.4152),.0046,.0006,2,16,.0001)
    for k in range(3): a=k*2*np.pi/3+np.pi/2; b.box(S,(np.cos(a)*.0082,.027+np.sin(a)*.0082,-.400),(.0030,.0030,.006),.0008)
    # cocking tube with the slot for the handle
    b.lathe(G,[(0,-.318),(.0080,-.318),(.0092,-.3165),(.0092,-.186),(0,-.186)],(0,.047,0),2,22); b.cyl(K,(0,.047,-.3182),.0058,.0006,2,16,.0001)
    b.box(K,(-.00905,.047,-.230),(.0006,.0052,.090),.0001); b.box(K,(-.0082,.0505,-.190),(.0012,.0030,.010),.0001)
    # end cap, sliding stock
    b.box(G,(0,.024,.0850),(.038,.052,.014),.004); pin(b,-.084,.008,.038,.0032,G)
    for s in(-1,1):
        b.box(G,(s*.0165,.030,.175),(.0045,.010,.175),.0015); [b.cyl(K,(s*.0189,.030,.11+.03*k),.0017,.0004,0,8,.0001) for k in range(3)]
    side(b,D,[(-.252,.052),(-.270,.050),(-.272,-.078),(-.258,-.082),(-.246,-.04),(-.243,.0)],.030,bev=.005); b.box('rubber',(0,-.014,.2745),(.031,.126,.007),.003,2)
    for k in range(9): b.box('rubber',(0,-.064+.0125*k,.2790),(.025,.0045,.0022),.0009)
    # light
    b.box(G,(.0245,.0185,-.292),(.008,.014,.032),.002); b.lathe(G,[(0,-.045),(.0112,-.045),(.0124,-.043),(.0124,-.028),(.0092,-.02),(.0092,.030),(.0088,.043),(0,.043)],(.0368,.019,-.300),2,24); b.cyl('lens',(.0368,.019,-.3457),.0104,.0012,2,20)
    return b
def mp_bolt():
    b=Gun(); S,K='gun_steel','gun_dark'
    b.lathe(S,[(0,-.114),(.0078,-.114),(.0088,-.113),(.0088,-.100),(.0082,-.099),(.0082,-.095),(.0090,-.094),(.0090,-.034),(0,-.034)],(.0065,.0305,0),2,24)
    b.box(K,(.01545,.0305,-.092),(.0005,.0100,.0014),0); side(b,S,[(.098,.0285),(.112,.0285),(.114,.030),(.114,.0335),(.098,.0335)],.0022,x=.0148,bev=.0004)
    for k in(0,1): b.cyl(K,(.0154,.0292,-.084+.011*k),.0026,.0006,0,12,.0001)
    b.box(S,(.0090,.0388,-.072),(.0060,.0028,.036),.0008)
    return b
def mp_handle():
    b=Gun(); G='gun_metal'
    b.cyl(G,(-.0185,.047,-.262),.0036,.0190,0,14,.0006); b.lathe(G,[(0,-.008),(.0048,-.008),(.0060,-.005),(.0060,.006),(.0048,.008),(0,.008)],(-.0310,.047,-.262),0,16)
    for k in range(6): a=k*np.pi/3; b.box('gun_dark',(-.031,.047+np.sin(a)*.0058,-.262+np.cos(a)*.0058),(.010,.0012,.0012),0)
    return b
def mp_trigger():
    b=Gun(); side(b,'gun_metal',[(.0135,-.030),(.0100,-.040),(.0092,-.047),(.0118,-.0548),(.0085,-.0580),(.0040,-.0520),(.0022,-.044),(.0040,-.036),(.0065,-.030)],.0066,bev=.0012); return b
def mp_selector():
    b=Gun(); G='gun_metal'; y,z=-.0180,.040
    for s in(-1,1):
        b.cyl(G,(s*.0146,y,z),.0056,.0040,0,18,.0007); b.cyl('gun_dark',(s*.0168,y,z),.0022,.0006,0,6,.0001)
        side(b,G,[(-.040+.004,y+.0032),(-.040+.0245,y+.0024),(-.040+.0245,y-.0024),(-.040+.004,y-.0032)],.0030,x=s*.0172,bev=.0008)
    return b
def mp_magrel():
    b=Gun(); G='gun_metal'
    side(b,G,[(.0665,-.028),(.0700,-.030),(.0700,-.052),(.0655,-.056),(.0620,-.050),(.0650,-.046)],.0130,bev=.0012); b.cyl(G,(0,-.029,-.068),.0030,.0250,0,10,.0005)
    for k in range(3): b.box('gun_dark',(0,-.0485-.0022*k,-.0628),(.010,.0008,.0008),0)
    return b
def mp_mag(big=False):
    b=Gun(); c=[(.077,-.03),(.0785,-.09),(.084,-.15),(.0935,-.205)]+([(.108,-.262)] if big else []); f=[(z+.031,y+.002*i) for i,(z,y) in enumerate(c)]
    side(b,'gun_metal',[(.077,-.010)]+c+f[::-1]+[(.108,-.010)],.0205,bev=.002)
    for i in range(0,len(c)-1):
        for u in((.1,.55) if i else (.5,)): z=c[i][0]+(c[i+1][0]-c[i][0])*u; y=c[i][1]+(c[i+1][1]-c[i][1])*u; side(b,'gun_metal',[(z+.005,y),(z+.005,y-.003),(z+.026,y-.002),(z+.026,y+.001)],.0214,bev=.0004)
    lips_and_follower(b,'gun_metal','gun_metal',.077,.108,-.010,.01025,.0062)
    z,y=c[-1]; side(b,'gun_poly',[(z-.003,y+.004),(z-.001,y-.006),(z+.035,y),(z+.033,y+.010)],.0255,bev=.002); return b
# ---------- the enemy rifle ----------
def ak_dome(r,h,y,k=11):
    pts=[]
    for t in np.linspace(0,np.pi,k):
        c=np.cos(t); pts.append((r*np.sign(c)*abs(c)**.55,y+h*np.sin(t)**.8))
    return pts
def ak():
    """enemy long gun: generic wood-and-steel rifle, stamped receiver with an open port and magazine opening"""
    b=Gun(); G,S,W_,K='gun_metal','gun_steel','gun_wood','gun_dark'
    def slab(m,p,z0,z1,bev=.0012): p=p if area(p)>0 else p[::-1]; b.prism(m,p,z0,z1,bev)
    dome=ak_dome; top=dome(.0158,.0225,.0245)
    full=[(-.0158,-.019),(.0158,-.019),(.0158,.0235)]+top+[(-.0158,.0235)]
    over=[p for p in top if p[1]>.0385]; left_top=[(.0143,.038)]+over+[(-p[0],p[1]) for p in []]+[(-.0158,.038*0+.0235)]
    left_top=[(.0143,.038)]+over+[top[-2],top[-1],(-.0158,.0235)]
    ext(b,G,full,.104,-.030,.0009)
    ext(b,G,[(-.0158,-.019),(.0158,-.019),(.0158,.018),(.008,.016),(.007,.002),(-.008,.002),(-.008,.038)]+left_top,-.030,-.046,.0003)
    ext(b,G,[(-.0158,-.019),(-.0125,-.019),(-.0125,.002),(-.008,.002),(-.008,.038)]+left_top,-.046,-.098,.0003)
    ext(b,G,[(.0125,-.019),(.0158,-.019),(.0158,.018),(.008,.016),(.007,.002),(.0125,.002)],-.046,-.098,.0003)
    ext(b,G,[(-.0158,-.019),(-.0125,-.019),(-.0125,.004),(.0125,.004),(.0125,-.019)]+full[1:],-.098,-.114,.0003)
    ext(b,G,full,-.114,-.146,.0009)
    for z in(-.0305,-.0975): b.box(K,(.0028,.0210,z),(.0215,.0350,.0006),0)
    b.box(K,(-.0077,.020,-.064),(.0004,.036,.068),0); b.cyl(S,(.0040,.028,-.0990),.0066,.0016,2,18,.0003); b.cyl(K,(.0040,.028,-.0981),.0042,.0006,2,14,.0001)
    for z in(-.020,.005,.030,.055,.080): slab(G,dome(.0168,.0220,.0255),z-.0045,z+.0045,.0016)
    side(b,G,[(-.108,.004),(-.104,-.016),(-.094,-.019),(-.094,.024),(-.108,.030)],.0290,bev=.002)
    for x in(-1,1):
        side(b,G,[(.052,-.006),(.102,-.006),(.102,.010),(.052,.010)],.0012,x*.0160,.0005)
        for z,y in((-.088,-.008),(-.088,.012),(-.070,-.010),(.132,-.006),(.132,.014),(.112,-.013),(.020,-.012),(.036,-.012)): b.cyl(G,(x*.0160,y,-z),.0026,.0018,0,10,.0006); b.cyl(K,(x*.0170,y,-z),.0010,.0003,0,8,.0001)
    side(b,K,[(-.020,.0175),(.030,.0175),(.030,.0195),(-.020,.0195)],.0004,.01595,.0001) # slot of the handle
    mark(b,'7-62',-.01595,-.006,-.030,.0048); mark(b,'KA-5521',-.01595,-.014,-.030,.0038)
    for y in(-.0,): b.box(K,(-.0159,y+.0145,.010),(.0003,.0016,.050),0)
    # stock with a steel plate, grip
    side(b,W_,[(-.104,.022),(-.128,.024),(-.200,.018),(-.352,.004),(-.360,-.006),(-.352,-.108),(-.340,-.114),(-.250,-.074),(-.170,-.036),(-.135,-.020),(-.104,-.017)],.0355,bev=.0085); side(b,G,[(-.3525,.006),(-.359,.004),(-.3655,-.010),(-.3575,-.110),(-.345,-.115),(-.340,-.112),(-.3500,-.100),(-.3565,-.006)],.0372,bev=.0016)
    [b.cyl(S,(0,y,.3615+(-.010-y)*-.06),.0032,.006,2,12,.001) for y in(-.020,-.092)]; b.tube(G,[(-.018,-.060,.235),(-.026,-.066,.225),(-.026,-.078,.250),(-.018,-.072,.262)],.0016,10)
    side(b,W_,[(-.034,-.019),(-.040,-.040),(-.057,-.104),(-.063,-.110),(-.092,-.104),(-.095,-.097),(-.080,-.050),(-.074,-.019)],.0285,bev=.0085)
    for k in range(8): [b.box(K,(x*.0141,-.048-.0066*k,.0640+.0021*k),(.0010,.0016,.022),.0004) for x in(-1,1)]
    b.tube(G,[(0,-.019,.030),(0,-.036,.026),(0,-.050,.014),(0,-.0535,-.004),(0,-.0535,-.024),(0,-.047,-.036),(0,-.026,-.040)],.0030,12)
    # wood fore-end with a finger groove, upper guard over the gas tube
    side(b,W_,[(.148,-.016),(.165,-.0205),(.215,-.0190),(.318,-.0120),(.322,-.004),(.322,.018),(.316,.0235),(.148,.0235)],.0395,bev=.0085); [side(b,K,[(.180,.004),(.300,.007),(.300,.0095),(.180,.0065)],.0012,x*.0195,.0005) for x in(-1,1)]
    slab(W_,dome(.0165,.0265,.0275),-.314,-.196,.003); b.box(G,(0,.012,-.325),(.0375,.038,.010),.003); b.box(G,(0,.030,-.190),(.0350,.036,.010),.002); [b.cyl(K,(x*.0150,.040,-.214-.026*k),.0034,.0050,0,16,.0008) for x in(-1,1) for k in range(4)]
    # barrel, gas system, rod
    b.lathe(G,[(0,-.31),(.0100,-.31),(.0104,-.305),(.0092,-.12),(.0078,-.10),(.0076,.215),(0,.215)][::1],(0,.016,-.310),2,28); b.cyl(G,(0,.0425,-.336),.0086,.050,2,28,.001); side(b,G,[(.352,.004),(.380,.004),(.384,.016),(.380,.030),(.366,.0525),(.352,.0525)],.0215,bev=.0024); b.cyl(S,(0,-.0015,-.420),.0021,.190,2,14,.0006); b.box(G,(0,.003,-.404),(.0100,.014,.012),.002)
    b.lathe(G,[(0,-.024),(.0062,-.024),(.0072,-.021),(.0098,-.020),(.0110,-.017),(.0110,.012),(.0096,.016),(0,.016)],(0,.016,-.524),2,28); b.cyl('gun_dark',(0,.016,-.5485),.0040,.0012,2,18,.0003)
    # sights
    b.box(G,(0,.050,-.158),(.0240,.018,.044),.003); side(b,G,[(.128,.0600),(.186,.0580),(.186,.0605),(.128,.0650)],.0130,bev=.0008); b.box(S,(0,.0640,-.128),(.0190,.0070,.0034),.0008); b.box(K,(0,.0668,-.1262),(.0024,.0022,.0008),.0002)
    side(b,G,[(.462,.006),(.494,.006),(.492,.028),(.486,.050),(.474,.050),(.466,.028)],.0165,bev=.0024); b.cyl(S,(0,.0570,-.480),.0012,.016,1,14,.0004)
    for x in(-1,1): b.tube(G,[(x*.0062,.048,-.480),(x*.0098,.058,-.480),(x*.0082,.069,-.480),(x*.0050,.0735,-.480)],.0022,12)
    b.tube(G,[(-.010,.006,-.360),(-.020,.002,-.362),(-.020,-.010,-.372),(-.010,-.006,-.378)],.0016,10)
    return b
def ak_bolt():
    b=Gun(); S,K='gun_steel','gun_dark'
    b.lathe(S,[(0,-.100),(.0062,-.100),(.0062,-.092),(.0088,-.091),(.0088,-.022),(0,-.022)],(.0064,.0278,0),2,22)
    b.box(S,(.0110,.0250,-.070),(.0075,.0100,.052),.0014); b.box(K,(.0150,.0285,-.048),(.0006,.0090,.0018),0)
    side(b,S,[(.084,.029),(.101,.029),(.102,.031),(.101,.0345),(.084,.0345)],.0022,x=.0141,bev=.0004)
    for k in range(4): b.box(K,(.01525,.0285,-.028-.0035*k),(.0005,.0090,.0014),0)
    return b
def ak_handle():
    b=Gun(); S='gun_steel'
    b.tube(S,[(.014,.026,-.090),(.026,.0262,-.091),(.038,.0274,-.0905)],.0034,10); b.cyl(S,(.0405,.0276,-.0905),.0048,.0085,0,16,.0018)
    return b
def ak_selector():
    b=Gun(); G,S='gun_metal','gun_steel'
    side(b,G,[(-.062,.0180),(-.048,.0195),(.034,.0150),(.040,.0110),(.034,.0075),(-.048,.0100),(-.060,.0090)],.0018,.0173,.0007)
    b.cyl(S,(.0188,.0145,.054),.0056,.0022,0,18,.0007); side(b,G,[(.022,.0075),(.034,.0075),(.034,.0030),(.024,.0030)],.0042,.0187,.001)
    return b
def ak_trigger():
    b=Gun(); side(b,'gun_steel',[(-.0065,-.019),(-.0095,-.031),(-.0070,-.0445),(-.0110,-.0465),(-.0160,-.034),(-.0145,-.019)],.0070,bev=.0014); return b
def ak_magrel():
    b=Gun(); side(b,'gun_metal',[(.036,-.019),(.040,-.044),(.0455,-.044),(.0465,-.019)],.0100,bev=.0014)
    for k in range(3): b.box('gun_dark',(0,-.034-.0030*k,-.0362-.0004*k),(.0085,.0009,.0008),0)
    return b
def ak_mag():
    b=Gun(); G='gun_metal'
    c=[(.050,-.010),(.0535,-.052),(.0625,-.094),(.0790,-.134),(.1010,-.170)]; w=.060; fr=[(z+w-.004*i,y+.0085*i) for i,(z,y) in enumerate(c)]; side(b,G,c+fr[::-1],.0235,bev=.0022)
    for u in(.26,.50,.74): rib=[((1-u)*p[0]+u*q[0],(1-u)*p[1]+u*q[1]) for p,q in zip(c[1:],fr[1:])]; side(b,G,[(z-.0032,y) for z,y in rib]+[(z+.0032,y+.0005) for z,y in rib[::-1]],.0258,bev=.0011)
    (z0,y0),(z1,y1)=c[-1],fr[-1]; side(b,G,[(z0-.003,y0+.007),(z0+.002,y0-.0045),(z1+.005,y1-.002),(z1+.001,y1+.009)],.0262,bev=.0018); side(b,G,[(z+.0015,y) for z,y in fr[1:]]+[(z-.006,y) for z,y in fr[1:][::-1]],.0120,bev=.0016)
    lips_and_follower(b,G,G,.050,.110,-.010,.01175,.0085)
    side(b,G,[(.110,-.020),(.1125,-.018),(.1125,-.011),(.110,-.009)],.008,bev=.0006) # front lug the magazine rocks on
    return b
# ---------- bolt action precision rifle ----------
def ring_xy(r,ri,a0,a1,y=.027,n=16):
    """part of a tube as a cross section, angles in degrees, counter-clockwise from +x"""
    a=np.radians(np.linspace(a0,a1,max(3,int(n*(a1-a0)/360)+2)))
    return [(r*np.cos(t),y+r*np.sin(t)) for t in a]+[(ri*np.cos(t),y+ri*np.sin(t)) for t in a[::-1]]
def sr():
    b=Gun(); G,D,K,TN,S='gun_metal','gun_poly','gun_dark','gun_tan','gun_steel'; R,RI=.0172,.0104
    O=[(R*np.cos(t),.027+R*np.sin(t)) for t in np.linspace(0,2*np.pi,27)[:-1]]
    ext(b,G,O,-.011,.068,.0009); ext(b,G,O,-.170,-.089,.0009)
    ext(b,G,ring_xy(R,RI,70,240),-.011,-.089,.0004); ext(b,G,ring_xy(R,RI,290,330),-.011,-.089,.0004)
    b.box(K,(-.0094,.027,-.050),(.0004,.014,.076),0)
    side(b,G,[(-.068,.036),(.011,.036),(.011,.0555),(-.068,.0555)],.0205,bev=.0025); side(b,G,[(.089,.036),(.168,.036),(.168,.0555),(.089,.0555)],.0205,bev=.0025)
    side(b,G,[(.011,.0445),(.089,.0445),(.089,.0555),(.011,.0555)],.0205,bev=.0012)
    b.box(G,(0,.0572,-.048),(.0158,.0055,.235),.0012); teeth(b,-.158,.0675)
    for z in(.050,-.135):
        for s in(-1,1): screw(b,(s*.01025,.047,z),.0032,0,s,mat=G)
    mark(b,'300',-R-.00005,.0245,.095,.0050); mark(b,'PSG-0192',-R-.00005,.0245,.115,.0040)
    # chassis: rear and front solid, between them the two walls of the magazine well
    side(b,TN,[(-.082,.012),(-.080,-.020),(-.050,-.034),(.0515,-.0357),(.0515,.0170),(.040,.0200),(-.066,.0200),(-.070,.0120)],.044,bev=.005)
    for s in(-1,1): side(b,TN,[(.0500,-.0358),(.060,-.036),(.064,-.052),(.140,-.050),(.144,-.034),(.145,-.033),(.145,.0205),(.0500,.0205)],.0094,x=s*.0173,bev=.002)
    side(b,TN,[(.1435,-.0340),(.200,-.030),(.440,-.020),(.452,-.010),(.452,.016),(.440,.0205),(.1435,.0205)],.044,bev=.006)
    for k in range(6):
        z=-.215-.038*k
        for s in(-1,1): b.box(K,(s*.0219,.0,z),(.0008,.0085,.026),.0003); b.box(K,(s*.0219,.0125,z),(.0008,.003,.026),.0002)
    for z,y in((-.040,-.012),(.030,-.018),(.170,-.008)):
        for s in(-1,1): screw(b,(s*.022,y,-z),.0042,0,s,mat=G)
    # grip, guard
    stack(b,D,[(-.139,-.061,-.093,.0128),(-.133,-.0560,-.0955,.0152),(-.115,-.0520,-.0900,.0158),(-.095,-.0475,-.0845,.0152),(-.075,-.0440,-.0800,.0145),(-.058,-.0420,-.0790,.0140),(-.045,-.0380,-.0820,.0140),(-.030,-.0300,-.0900,.0140),(-.022,-.0300,-.0800,.0135)],r=.010)
    for k in range(10):
        t=k/9; z=-.0600-.0235*t; y=-.066-.058*t
        for s in(-1,1): b.box(K,(s*(.0150+.0008*t),y,-z),(.0010,.0022,.019),0)
    b.tube(G,[(0,-.034,.012),(0,-.056,.008),(0,-.0665,-.008),(0,-.0675,-.038),(0,-.060,-.054),(0,-.048,-.058)],.0030,10)
    # stock: low under the bolt's way, then the raised cheek piece
    side(b,TN,[(-.078,.0135),(-.080,-.016),(-.150,-.012),(-.200,-.024),(-.262,-.075),(-.300,-.080),(-.318,-.074),(-.318,.022),(-.300,.028),(-.220,.022),(-.205,.0135)],.034,bev=.006)
    side(b,K,[(-.205,-.002),(-.285,-.004),(-.285,-.052),(-.262,-.052)],.0352,bev=.001)
    side(b,D,[(-.222,.020),(-.296,.026),(-.296,.052),(-.286,.058),(-.232,.058),(-.222,.052)],.038,bev=.009)
    b.cyl(S,(.0185,.008,.232),.0062,.006,0,16,.001); b.box('rubber',(0,-.026,.3255),(.036,.112,.016),.006,3)
    for k in range(8): b.box('rubber',(0,-.072+.013*k,.3345),(.028,.0048,.0022),.001)
    # heavy fluted barrel with brake
    b.lathe(G,[(0,-.310),(.0093,-.310),(.0098,-.306),(.0100,.18),(.0130,.27),(.0140,.33),(0,.33)],(0,.027,-.470),2,26)
    for k in range(6): a=k*np.pi/3+.52; b.box(K,(np.cos(a)*.00975,.027+np.sin(a)*.00975,-.560),(.0022,.0022,.30),.0006,M=None)
    b.lathe(G,[(.0050,-.020),(.0112,-.020),(.0125,-.018),(.0125,.019),(.0100,.022),(0,.022)],(0,.027,-.780),2,24); b.cyl(K,(0,.027,-.8001),.0048,.0008,2,14,.0001)
    for z in(-.773,-.789):
        for s in(-1,1): b.box(K,(s*.0121,.027,z),(.0016,.012,.009),.0008)
    return b
def sr_bolt():
    b=Gun(); S,K,G='gun_steel','gun_dark','gun_metal'
    b.lathe(S,[(0,-.092),(.0075,-.092),(.0094,-.089),(.0096,.066),(.0075,.070),(0,.070)],(0,.027,0),2,24)
    for k in range(3):
        a=np.radians(k*120+20); b.box(K,(np.cos(a)*.0095,.027+np.sin(a)*.0095,-.040),(.0022,.0022,.076),.0006)
    side(b,S,[(.074,.0285),(.090,.0285),(.092,.030),(.090,.0325),(.074,.0325)],.0018,x=.0092,bev=.0004)
    b.lathe(G,[(0,.064),(.0118,.064),(.0122,.066),(.0122,.108),(.0105,.112),(.0070,.114),(.0070,.122),(.0045,.124),(0,.124)],(0,.027,0),2,24); b.cyl('gun_red',(0,.027,.1246),.0022,.0010,2,10,.0001)
    b.tube(G,[(.009,.0265,.0755),(.026,.0215,.076),(.046,.0040,.080)],.0046,10); b.lathe(K,[(0,-.017),(.007,-.016),(.0100,-.004),(.0100,.008),(.006,.017),(0,.018)],(.054,-.0050,.083),0,20)
    for k in range(7): a=k*2*np.pi/7; b.box(G,(.056,-.0050+np.sin(a)*.0097,.083+np.cos(a)*.0097),(.012,.0010,.0010),0)
    return b
def sr_trigger():
    b=Gun(); side(b,'gun_steel',[(.000,-.034),(-.0045,-.046),(-.0025,-.0555),(-.0065,-.0575),(-.0115,-.048),(-.009,-.034)],.0065,bev=.0012); return b
def sr_selector():
    b=Gun(); G='gun_metal'
    b.cyl(G,(.0172,.0335,.048),.0046,.0040,0,16,.0008); side(b,G,[(-.046,.0355),(-.028,.0345),(-.027,.0320),(-.046,.0310)],.0032,x=.0192,bev=.0008)
    for k in range(3): b.box('gun_dark',(.0209,.0335,.031+.0028*k),(.0004,.0030,.0009),0)
    return b
def sr_magrel():
    b=Gun(); side(b,'gun_metal',[(.040,-.036),(.048,-.036),(.052,-.056),(.047,-.059),(.043,-.050)],.0110,bev=.0012); return b
def sr_mag():
    b=Gun(); G='gun_metal'
    side(b,G,[(.052,.002),(.054,-.030),(.064,-.094),(.142,-.090),(.142,.002)],.0240,bev=.002)
    for s in(-1,1):
        for y in(-.050,-.070): side(b,G,[(.072,y),(.134,y+.003),(.134,y-.003),(.072,y-.006)],.0008,x=s*.0121,bev=.0003)
    lips_and_follower(b,G,G,.052,.142,.002,.012,.0085)
    side(b,'gun_poly',[(.060,-.090),(.144,-.087),(.145,-.098),(.141,-.104),(.064,-.108),(.059,-.101)],.030,bev=.0025); return b
# ---------- optics, origin at the rail top; the sight line stays .0404 above it ----------
def knurl(b,mat,c,r,h,axis,n=24,w=None):
    """ribs round a cylinder"""
    u,v=[a for a in range(3) if a!=axis]; w=w or r*.13
    for k in range(n):
        a=k*2*np.pi/n; p=np.array(c,float); p[u]+=np.cos(a)*r; p[v]+=np.sin(a)*r
        d=np.zeros(3); d[axis]=1; rad=np.zeros(3); rad[u]=np.cos(a); rad[v]=np.sin(a); M=np.eye(4); M[:3,0]=rad; M[:3,1]=np.cross(d,rad); M[:3,2]=d; M[:3,3]=p
        b.box(mat,(0,0,0),(w*1.3,w,h),w*.3,M=M)
def jaws(b,z,ln):
    for s in(-1,1): side(b,'gun_metal',[(-z-ln/2,.0035),(-z+ln/2,.0035),(-z+ln/2-.002,-.0045),(-z-ln/2+.002,-.0045)],.0032,x=s*.0128,bev=.0008)
def frame(b,mat,cy,iw,ih,ri,ow,y0,y1,ro,zf,zr,lean=0,k=6):
    """rounded hood around an open window: inner centre cy, outer from y0 to y1; lean pushes the top of the rear face forward"""
    def ring(p,z,l=0,d=0): return np.column_stack([p[:,0],p[:,1],z-l*np.clip((p[:,1]-y0)/(y1-y0),0,1)+d])
    o=rr(0,(y0+y1)/2,ow,(y1-y0)/2,ro,k); os=rr(0,(y0+y1)/2,ow-.0016,(y1-y0)/2-.0016,ro-.001,k); i=rr(0,cy,iw,ih,ri,k); ic=rr(0,cy,iw+.0012,ih+.0012,ri+.001,k)
    loft(b,mat,[ring(ic,zf),ring(os,zf),ring(o,zf+.0016),ring(o,zr-.0016,lean),ring(os,zr,lean),ring(ic,zr,lean),ring(i,zr-.0014,lean),ring(i,zf+.0014),ring(ic,zf)],40)
def holo():
    b=Gun(); G,D,K,S='gun_metal','gun_poly','gun_dark','gun_steel'; y=.0404
    side(b,G,[(-.046,.000),(.046,.000),(.046,.009),(.041,.012),(-.046,.012)],.0300,bev=.0018); jaws(b,.022,.018); jaws(b,-.026,.018)
    b.box(D,(0,.0170,.004),(.0420,.011,.086),.0045,2)
    b.box(D,(0,.0218,.028),(.0380,.0062,.036),.003,2) # electronics behind the window
    frame(b,D,y,.0172,.0138,.0045,.0238,.0190,.0635,.0095,-.034,.002,.006)
    for s in(-1,1):
        side(b,D,[(-.004,.018),(.040,.018),(.040,.024),(.006,.040),(-.004,.040)],.0036,x=s*.0222,bev=.0014)
        for yy,zz in((.0300,-.026),(.0490,-.026)): screw(b,(s*.0238,yy,zz),.0022,0,s,mat=S)
        screw(b,(s*.0172,.0590,-.0035),.0026,2,1,mat=S)                                  # the two screws of the rear face
    for x in(-.0085,.0085):
        b.box(K,(x,.0176,.0472),(.0124,.0082,.0030),.0014); b.box('rubber',(x,.0176,.0488),(.0100,.0060,.0022),.0016)
        b.box(S,(x,.0176,.0501),(.0038,.0007,.0003),0); 
        if x>0: b.box(S,(x,.0176,.0501),(.0007,.0038,.0003),0)
    b.box('lens',(0,.0248,.0125),(.010,.0016,.0065),.0004); b.box(K,(0,.0258,.0085),(.013,.0030,.0016),.0004) # emitter in its cowl, under the window
    b.cyl(D,(0,.0150,-.040),.0092,.0480,0,26,.0014); b.cyl(G,(.0262,.0150,-.040),.0098,.0050,0,28,.001); knurl(b,G,(.0262,.0150,-.040),.0098,.0046,0,26,.0012)
    b.box(K,(.0290,.0150,-.040),(.0006,.0022,.0120),.0002); screw(b,(-.0240,.0150,-.040),.0050,0,-1,'slot',mat=G)
    # quick detach lever and its pivot, left side
    side(b,S,[(-.034,.0070),(.006,.0080),(.012,.0050),(.012,.0020),(-.034,.0010)],.0030,x=-.0172,bev=.001)
    screw(b,(-.0186,.0042,.031),.0042,0,-1,mat=G)
    for k in range(5): b.box(K,(-.0188,.0045,-.002-.003*k),(.0006,.0048,.0012),0)
    for z in(-.022,.022): b.cyl(G,(.0158,.0045,z),.0044,.0026,0,6,.0005)
    mark(b,'3-9',-.02105,.0140,-.030,.0050)
    return b
def dot():
    b=Gun(); G,D,K,S='gun_metal','gun_poly','gun_dark','gun_steel'; y=.0404
    side(b,G,[(-.022,.000),(.022,.000),(.022,.008),(.018,.011),(-.018,.011),(-.022,.008)],.0255,bev=.0016); jaws(b,0,.030)
    b.cyl('gun_steel',(.0145,.0045,0),.0042,.0050,0,6,.0008); b.box(G,(.0140,.0045,0),(.003,.009,.018),.0012); screw(b,(-.01275,.0045,0),.0030,0,-1,'slot',mat=G)
    side(b,G,[(-.018,.0095),(.018,.0095),(.011,.0250),(-.011,.0250)],.0125,bev=.002)
    b.lathe(D,[(r,h) for r,h in((.0138,-.036),(.0164,-.036),(.0174,-.035),(.0176,-.034),(.0176,-.022),(.0166,-.0205),(.0158,-.019),(.0158,.017),(.0166,.0185),(.0176,.020),(.0176,.0315),(.0170,.033),(.0160,.034),(.0138,.034))],(0,y,0),2,36)
    b.lathe(K,[(.0138,.034),(.0134,.020),(.0136,-.036),(.0138,-.036)],(0,y,0),2,36)
    b.lathe(K,[(.0150,-.0015),(.0161,-.0015),(.0161,.0015),(.0150,.0015)],(0,y,-.0125),2,32)
    for c,ax in(((.0188,y,0),0),((0,y+.0188,0),1)):
        b.cyl(D,c,.0078,.0075,ax,24,.0012); knurl(b,D,c,.0077,.0055,ax,20,.0010); top=np.array(c,float); top[ax]+=.0039; b.cyl(K,top,.0052,.0006,ax,20,.0001); b.box(S,top+np.eye(3)[ax]*.0004,(.0004,.0004,.0072) if ax!=2 else (.0072,.0004,.0004),0)
    b.cyl(G,(-.0176,y,.004),.0090,.0052,0,28,.001); knurl(b,G,(-.0176,y,.004),.0090,.0040,0,26,.0011); screw(b,(-.0202,y,.004),.0050,0,-1,'slot',mat=G) # brightness dial
    return b
def mini():
    b=Gun(); D,G,K,S='gun_poly','gun_metal','gun_dark','gun_steel'
    side(b,G,[(-.026,.000),(.017,.000),(.017,.0050),(.012,.0062),(-.026,.0062)],.0240,bev=.0012)
    side(b,D,[(-.026,.0055),(.006,.0055),(.012,.0105),(-.004,.0118),(-.026,.0100)],.0236,bev=.0022)
    frame(b,D,.0208,.0100,.0094,.0042,.0128,.0080,.0328,.0062,-.0145,-.0060,.0030,5)
    for s in(-1,1): side(b,D,[(-.008,.006),(.010,.006),(.006,.011),(-.008,.020)],.0026,x=s*.0114,bev=.001); screw(b,(s*.0128,.0140,-.0102),.0016,0,s,mat=S)
    for z in(.0140,.0225): screw(b,(0,.0100,z),.0022,1,1,mat=S)
    b.box('lens',(0,.0112,.0030),(.0046,.0012,.0036),.0003)
    b.box('rubber',(-.0122,.0075,.014),(.0018,.0042,.0085),.0008); b.box(K,(.0121,.0030,.006),(.0004,.0014,.016),0)
    return b
def scope(l,r1,r2,turret):
    b=Gun(); G,D,K,S='gun_metal','gun_poly','gun_dark','gun_steel'; y=.0404; h=l/2; t=.0128
    # profile along z: objective at the front (-h), eyepiece at the back (+h)
    pr=[(r1-.0040,-h+.006),(r1-.0040,-h),(r1-.0006,-h),(r1,-h+.0008),(r1,-h+.006),(r1-.0006,-h+.0066),(r1-.0006,-h+.0076),(r1,-h+.0082),(r1,-h+l*.24),(t,-h+l*.40),(t,h-l*.33),(t+.0022,h-l*.31),(t+.0022,h-l*.27),(r2-.0008,h-l*.22),(r2-.0008,h-l*.20),(r2,h-l*.19),(r2,h-.0070),(r2-.0010,h-.0062),(r2-.0010,h-.0020),(r2-.0022,h),(r2-.0035,h),(r2-.0035,h-.006)]
    b.lathe(D,pr,(0,y,0),2,40)
    b.lathe(K,[(r1-.0040,-h+.006),(r1-.0046,-h+.012),(t-.002,-h+l*.40)][::-1],(0,y,0),2,32); b.lathe(K,[(r2-.0035,h-.006),(r2-.0040,h-.012),(t-.002,h-l*.30)],(0,y,0),2,32)
    b.cyl('gun_glass',(0,y,-h+.008),r1-.0041,.0012,2,32); b.cyl('gun_glass',(0,y,h-.0075),r2-.0038,.0012,2,32)
    b.lathe('rubber',[(r2-.0010,h-.0062),(r2+.0006,h-.0054),(r2+.0006,h-.0028),(r2-.0010,h-.0020)],(0,y,0),2,40)
    zr=h-l*.125; knurl(b,D,(0,y,zr),r2,l*.085,2,30,.0017); b.box(K,(0,y+r2+.0011,zr),(.0022,.0022,.007),.0006) # power ring with its lever
    b.box(S,(0,y+r2+.00015,h-l*.205),(.0006,.0004,.0042),0)
    b.box(D,(0,y,0),(.0296,.0296,.028),.006,2)
    for p,ax,sg in(((0,y+.0205,0),1,1),((.0205,y,0),0,1),((-.0195,y,0),0,-1)):
        th=turret if sg>0 else turret*.75; c=np.array(p,float); e=np.eye(3)[ax]*sg
        b.cyl(G,c-e*(th*.5-.001),.0108,.0030,ax,30,.0006); b.cyl(G,c+e*.0015,.0094,th,ax,30,.0012); knurl(b,G,c+e*(.0015+th*.16),.0093,th*.55,ax,28,.0011)
        top=c+e*(.0015+th/2); b.cyl(K,top+e*.0003,.0062,.0007,ax,24,.0002); b.cyl(S,top+e*.0008,.0022,.0006,ax,6,.0001)
        for k in range(12):
            a=k*np.pi/6; u,v=[q for q in range(3) if q!=ax]; m=top+e*.0007; m[u]+=np.cos(a)*.0047; m[v]+=np.sin(a)*.0047; s_=np.full(3,.0005); s_[u]=.0009 if k%3==0 else .0005; b.box(S,m,s_,0)
    for z in(-l*.13,l*.15):
        b.lathe(G,[(t-.001,-.0065),(t+.0040,-.0065),(t+.0048,-.0055),(t+.0048,.0055),(t+.0040,.0065),(t-.001,.0065)],(0,y,z),2,36)
        side(b,G,[(-z-.0065,.0060),(-z+.0065,.0060),(-z+.0065,y-t-.001),(-z-.0065,y-t-.001)],.0215,bev=.0022)
        for s in(-1,1):
            b.box(K,(s*(t+.0040),y,z),(.0022,.0007,.0125),0); b.box(G,(s*(t+.0036),y,z),(.0042,.0078,.0118),.0012)
            for dz in(-.0034,.0034): screw(b,(s*(t+.0038),y+.0039,z+dz),.0022,1,1,mat=S,h=.0006)
    side(b,G,[(-l*.21,.000),(l*.21,.000),(l*.21,.008),(l*.19,.010),(-l*.19,.010),(-l*.21,.008)],.0262,bev=.0016); jaws(b,-l*.12,.016); jaws(b,l*.13,.016)
    for z in(-l*.12,l*.13): b.cyl(S,(.0152,.0045,z),.0046,.0042,0,6,.0008); screw(b,(-.0131,.0045,z),.0028,0,-1,'slot',mat=G)
    return b
# ---------- empty cases, a loaded shell ----------
def case(kind):
    b=Gun(); round_cal(b,kind,bullet=False,n=18); return b
def shell12(loaded):
    """12 gauge: ribbed plastic hull on a brass head, axis z, mouth -z, origin in the middle"""
    b=Gun(); L=.060 if loaded else .070; h=L/2; old=Q_.lo,Q_.hi; Q_.lo=Q_.hi=24; R=.01015
    head=[(R,h-.016),(.01045,h-.0156),(.01045,h-.0016),(.01125,h-.0016),(.01125,h-.0003),(.0110,h),(.0038,h),(.0038,h-.0005),(.0030,h-.0005),(.0030,h-.0001),(0,h-.0001)]
    b.lathe('gun_brass',head,(0,0,0),2,24)
    if loaded:
        b.lathe('gun_red',[(0,-h+.0024),(.0045,-h+.0016),(.0078,-h),(.0092,-h+.0001),(R,-h+.0014),(R,h-.0165),(R+.00005,h-.016)],(0,0,0),2,24,smooth=25)
        for k in range(6): a=k*np.pi/3; b.box('gun_dark',(0,0,0),(.0068,.0006,.0006),0,M=T((np.cos(a)*.0036,np.sin(a)*.0036,-h+.0013),(0,0,k*60))) # folds of the crimp
    else:
        b.lathe('gun_red',[(0,h-.020),(.0092,h-.020),(.0092,-h+.0002),(.0095,-h),(R,-h+.0006),(R,h-.0165),(R+.00005,h-.016)],(0,0,0),2,24,smooth=25)
    Q_.lo,Q_.hi=old; return b
# ---------- taser ----------
def taser():
    b=Gun(); Y,D,K,S='gun_yellow','gun_poly','gun_dark','gun_steel'
    side(b,Y,[(-.052,.006),(.100,.006),(.104,.010),(.104,.040),(.100,.044),(-.040,.044),(-.052,.036)],.0320,bev=.004)
    for s in(-1,1): side(b,Y,[(.099,.0075),(.118,.0140),(.118,.0360),(.106,.0430),(.099,.0430)],.0022,x=s*.0154,bev=.0008)
    side(b,Y,[(.099,.0395),(.108,.0395),(.106,.0432),(.099,.0432)],.0300,bev=.0008); side(b,Y,[(.099,.0070),(.108,.0090),(.108,.0100),(.099,.0100)],.0300,bev=.0004)
    b.box(K,(0,.025,-.1043),(.0274,.0284,.0006),0); [b.cyl('gun_brass',(s*.007,.025,-.1048),.0022,.0010,2,10,.0002) for s in(-1,1)]
    stack(b,Y,[(-.098,-.0300,-.0700,.0128),(-.090,-.0240,-.0710,.0140),(-.068,-.0180,-.0630,.0138),(-.045,-.0110,-.0570,.0134),(-.025,-.0060,-.0530,.0132),(-.008,.0040,-.0520,.0134),(.008,.0100,-.0540,.0136)],r=.010)
    for k in range(7):
        y=-.036-.0075*k; f=np.interp(-y,[.025,.045,.068,.090],[-.0060,-.0110,-.0180,-.0240]); a=np.interp(-y,[.025,.045,.068,.090],[-.0530,-.0570,-.0630,-.0710])
        for s in(-1,1): b.box(D,(s*.01375,y,-(f+a)/2),(.0014,.0030,(f-a)*.62),.0004)
    side(b,Y,[(-.004,-.016),(.060,-.010),(.100,-.004),(.102,.008),(-.004,.008)],.0270,bev=.003)
    b.tube(D,[(0,-.016,-.004),(0,-.038,-.010),(0,-.044,-.022),(0,-.042,-.040),(0,-.030,-.050),(0,-.010,-.054)],.0034,8)
    b.box(K,(0,-.0978,.0505),(.0180,.0008,.030),0) # battery well
    for s in(-1,1):
        b.box(D,(s*.0163,.025,-.052),(.0014,.016,.062),.0006); b.box(K,(s*.0171,.032,-.070),(.0003,.0022,.018),0)
        for z,yy in((-.088,.014),(.044,.014),(-.010,.038)): screw(b,(s*.0160,yy,z),.0026,0,s,mat=S)
        mark(b,'26',s*.01715,.0170,-.045+(.010 if s<0 else 0),.0070,K)
    b.box(K,(0,.0465,-.090),(.004,.007,.006),.0008); [b.box(K,(s*.0068,.0465,.034),(.006,.007,.008),.0009) for s in(-1,1)]; b.box('gun_dot',(0,.0478,-.0868),(.0018,.0026,.0006),.0002)
    b.box(D,(0,.0448,-.020),(.012,.0018,.070),.0006)
    b.box(D,(0,.0030,-.096),(.014,.007,.016),.002); b.cyl('lens',(0,.0030,-.1043),.0030,.0012,2,12) # light and laser under the front
    return b
def taser_mag():
    """the cartridge: two darts behind blast doors"""
    b=Gun(); D,K,Y='gun_poly','gun_dark','gun_yellow'
    side(b,D,[(.1052,.0108),(.1385,.0140),(.1400,.0180),(.1400,.0380),(.1365,.0390),(.1052,.0390)],.0272,bev=.0016)
    b.box(Y,(0,.0250,-.1406),(.0240,.0230,.0016),.0007)
    for y in(.0180,.0320): b.cyl(K,(0,y,-.1416),.0052,.0006,2,16,.0001); b.cyl('gun_steel',(0,y,-.1419),.0018,.0008,2,10,.0002)
    for s in(-1,1):
        for k in range(4): b.box(K,(s*.0137,.025,-.112-.0042*k),(.0005,.016,.0016),0)
    for s in(-1,1): b.cyl('gun_brass',(s*.007,.025,-.1052),.0020,.0008,2,10,.0002)
    return b
def taser_trigger():
    b=Gun(); side(b,'gun_poly',[(.020,-.008),(.0142,-.017),(.0132,-.025),(.0165,-.034),(.0128,-.0366),(.0082,-.029),(.0075,-.019),(.011,-.009)],.0072,bev=.0016); return b
def taser_cover():
    b=Gun(); D,K='gun_poly','gun_dark'
    side(b,D,[(-.0720,-.0985),(-.0290,-.0985),(-.0280,-.1030),(-.0320,-.1060),(-.0700,-.1060),(-.0750,-.1030)],.0270,bev=.0016)
    b.cyl(K,(0,-.0990,.0725),.0024,.0280,0,10,.0004)
    for k in range(4): b.box(K,(0,-.1062,.040+.0038*k),(.016,.0005,.0014),0)
    return b
def taser_selector():
    b=Gun(); G='gun_dark'
    for s in(-1,1):
        b.cyl(G,(s*.0164,.0170,.012),.0044,.0022,0,16,.0005); side(b,G,[(-.012,.0192),(.006,.0182),(.006,.0158),(-.012,.0148)],.0024,x=s*.0174,bev=.0007)
    return b
# every node is baked on its own, so that what moves is not black when it comes out; the body sees all but the magazines
def emit(n,m):
    if ONLY and n not in ONLY: return
    P={k:v.prims() for k,v in m.items()}; body=next(iter(P))
    rest={k:v for k,v in P.items() if k not in('mag','magbig','ammo','iron') and not k.startswith('ammo')}
    # occluders for the body are the moving parts in place; their own colours are baked afterwards, each alone
    ao(dict(rest),inset=.0018)
    for k,v in P.items():
        if k!=body: ao({k:v},inset=.0012)
    write_glb(f'{OUT}/{n}.glb',P)
W=lambda n,**m: emit(n,m)
ONLY=set(sys.argv[2:])
# attachments and props that did not change, built exactly as before
for n,f in dict(att_laser=laser,att_angle=angle,att_vert=vert,att_comp=comp,att_comp9=lambda:comp(.0125,.036),att_supp=lambda:supp(.0185,.168,0,-.084),att_suppmp=lambda:supp(.0195,.150,0,-.075),
  att_suppsg=lambda:supp(.0215,.215,.0045,-.1075,7),att_supp9=lambda:supp(.0152,.135,0,-.0675),att_suppsr=lambda:supp(.0225,.225,0,-.1125,7),att_bipod=bipod,bomb=bomb).items():
    if not ONLY or n in ONLY: k=n[4:] if n.startswith('att_') else n; write_glb(f'{OUT}/{n}.glb',ao({k:f().prims()}))
for n,f in dict(door=door,bang=bang,laptop=laptop).items():
    if not ONLY or n in ONLY: write_glb(f'{OUT}/{n}.glb',{n:f().prims()})
Q_.fine=False; Q_.chord=.0014; Q_.lo=12; Q_.hi=40 # these are seen close, but every face counts
W('rifle',rifle=rifle(),mag=rifle_mag(),magbig=rifle_mag(True),iron=irons(.0646,.030,-.425),bolt=rifle_bolt(),dust=rifle_dust(),handle=rifle_handle(),trigger=rifle_trigger(),release=rifle_release(),magrel=rifle_magrel(),selector=rifle_selector(),ammo=two_rounds('556',-.0006,-.066))
W('pistol',pistol=pistol(),slide=pistol_slide(),barrel=pistol_barrel(),trigger=pistol_trigger(),release=pistol_release(),magrel=pistol_magrel(),mag=pistol_mag(P9M,.0094,'gun_poly','9'),magbig=pistol_mag(P9M,.0094,'gun_poly','9',True),ammo=pistol_ammo('9',P9M,.0078,.0020))
W('pistol45',pistol=p45(),slide=p45_slide(),barrel=p45_barrel(),hammer=p45_hammer(),trigger=p45_trigger(),release=p45_release(),magrel=p45_magrel(),selector=p45_selector(),mag=pistol_mag(P45M,.0072,'gun_metal','45'),magbig=pistol_mag(P45M,.0072,'gun_metal','45',True),ammo=pistol_ammo('45',P45M,.0068,.0008))
W('shotgun',shotgun=shotgun(),pump=shotgun_pump(),magbig=tubeext(),iron=irons(.0646,.032,-.112),bolt=shotgun_bolt(),lifter=shotgun_lifter(),trigger=shotgun_trigger(),selector=shotgun_selector(),release=shotgun_release())
W('mp',mp=mp(),mag=mp_mag(),magbig=mp_mag(True),iron=irons(.0646,.045,-.150),bolt=mp_bolt(),handle=mp_handle(),trigger=mp_trigger(),selector=mp_selector(),magrel=mp_magrel(),ammo=two_rounds('9',-.0006,-.0785,.0020,.0072))
W('ak',ak=ak(),mag=ak_mag(),bolt=ak_bolt(),handle=ak_handle(),selector=ak_selector(),trigger=ak_trigger(),magrel=ak_magrel(),ammo=two_rounds('ak',-.0004,-.0515,.0030,.0080))
def sr_ammo():
    b=Gun(); L=CAL['300'][0]
    for x,y in((.0014,.0103),(-.0014,-.0006)): round_cal(b,'300',(x,y,-.0545-L/2),n=18)
    return b
W('sr',sr=sr(),mag=sr_mag(),bolt=sr_bolt(),trigger=sr_trigger(),selector=sr_selector(),magrel=sr_magrel(),ammo=sr_ammo())
for n,p in dict(dot=dot,holo=holo,mini=mini).items():
    if not ONLY or 'att_'+n in ONLY: W('att_'+n,**{n:p()})
for n,a in dict(x2=(.118,.0195,.0175,.012),x4=(.205,.0225,.0195,.016),x6=(.300,.0265,.0205,.018),x10=(.345,.0300,.0215,.020)).items():
    if not ONLY or 'att_'+n in ONLY: W('att_'+n,**{n:scope(*a)})
W('taser',taser=taser(),mag=taser_mag(),trigger=taser_trigger(),cover=taser_cover(),selector=taser_selector())
for k in('556','762','9','45','57','300'): W('case_'+k,**{'case_'+k:case(k)})
W('case_12',case_12=shell12(False)); W('round_12',round_12=shell12(True))
