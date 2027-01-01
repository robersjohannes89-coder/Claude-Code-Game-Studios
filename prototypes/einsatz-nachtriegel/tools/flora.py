# PROTOTYPE - NOT FOR PRODUCTION
"""Pictures for the big wood and the ruined town, drawn or mixed from surfaces that are already there: one sheet with all cut-out plants (flora_a.png),
forest floor (waldboden), rubble (schutt), birch bark (birke). usage: flora.py <assets/textures>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
OUT=sys.argv[1]; r=np.random.RandomState(11); K=2; S=2048
REG={'fichte':(0,0,512,1024),'fichte2':(512,0,384,1024),'duerr':(896,0,256,1024),'farn':(1152,0,256,1024),'rf':(1408,0,128,512),'rb':(1536,0,128,512),'rw':(1664,0,128,512),'draht':(1408,512,640,256),'efeu':(1408,768,640,256),
 'buche':(0,1024,512,512),'buche2':(512,1024,512,512),'hasel':(1024,1024,512,512),'brom':(1536,1024,512,512),'gras':(0,1536,1024,512),'kraut':(1024,1536,512,512),'kurz':(1536,1536,512,256),'laub':(1536,1792,512,256)}
def rgb(c,g=1.): return tuple(int(v) for v in np.clip(np.array(c,float)*g,0,255))+(255,)
class C:
    def __init__(s,n): s.x,s.y,s.w,s.h=REG[n]; s.W,s.H=s.w*K,s.h*K; s.im=Image.new('RGBA',(s.W,s.H)); s.d=ImageDraw.Draw(s.im)
    def line(s,a,b,c,w): s.d.line([*a,*b],fill=c,width=max(1,int(w*K)))
    def leaf(s,p,a,l,w,c,c2=None):
        u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]]); p=np.array(p,float); q=lambda t,o:tuple(p+u*l*t+v*w*o); up=[q(0,0),q(.25,.42),q(.5,.5),(q(.78,.30)),q(1,0)]; dn=[q(0,0),q(.25,-.42),q(.5,-.5),q(.78,-.30),q(1,0)]
        s.d.polygon(up,fill=c); s.d.polygon(dn,fill=c2 or c)
def lerp(a,b,t): return np.array(a,float)*(1-t)+np.array(b,float)*t
def fichte(n,seed,dens,twigs):
    """a hanging spruce branch from above: axis, side twigs in turn with twigs of their own, needles all round"""
    r=np.random.RandomState(seed); c=C(n); W,H=c.W,c.H; cx=W/2; ops=[]
    def needles(a,b,m,L,tone):
        a,b=np.array(a),np.array(b); d=b-a; an=np.arctan2(d[1],d[0])
        for i in range(m):
            t=r.rand(); p=a+d*t; s=r.choice([-1,1]); q=an+s*r.uniform(.45,1.05); l=L*r.uniform(.6,1.1)*(1-.35*t); g=tone*r.uniform(.55,1.3); y=r.rand(); col=lerp((40,56,37),(64,78,46),y**2)
            ops.append((g,p,p+np.array([np.cos(q),np.sin(q)])*l,rgb(col,g)))
    for i in range(twigs):
        t=i/twigs; y=H*(.99-.93*t); L=W*.5*min(1,(1-t)*1.25+.06)*(.55+.45*min(1,t*7)); 
        for s in(-1,1):
            a=r.uniform(.30,.62); l=L*r.uniform(.72,1.0)/np.cos(a); p0=np.array([cx,y]); p1=p0+[s*l*np.cos(a),-l*np.sin(a)*.8]; c.line(p0,p1,rgb((58,44,32)),1.6); needles(p0,p1,int(l/K*dens),11*K,1.)
            for k in range(int(l/(26*K))+1):
                u=(k+.6)/(l/(26*K)+1); m=p0+(p1-p0)*u; b=l*.34*(1-u*.55)*r.uniform(.6,1.1)
                for z in(-1,1):
                    e=np.arctan2(p1[1]-p0[1],p1[0]-p0[0])+z*r.uniform(.5,.8); m2=m+np.array([np.cos(e),np.sin(e)])*b; c.line(m,m2,rgb((60,48,34)),1.); needles(m,m2,int(b/K*dens*.95),9*K,r.uniform(.75,1.2))
    ops.sort(key=lambda o:o[0]); [c.line(a,b,f,1.15) for _,a,b,f in ops]; c.line((cx,H),(cx,H*.05),rgb((64,50,38)),3); needles((cx,H*.9),(cx,H*.01),int(500*dens),12*K,1.); [c.line(a,b,f,1.15) for _,a,b,f in ops[-int(500*dens):]]; return c
def duerr():
    c=C('duerr'); W,H=c.W,c.H; r=np.random.RandomState(5)
    def tw(p,a,l,w,k):
        for j in range(5):
            q=p+np.array([np.cos(a),np.sin(a)])*l/5; c.line(p,q,rgb((96,88,76),r.uniform(.6,1.15)),w*(1-j*.12)); 
            if k and l>14*K:
                for s in(-1,1):
                    if r.rand()<.8: tw(q,a+s*r.uniform(.4,.95),l*r.uniform(.28,.5),w*.55,k-1)
            p=q; a+=r.uniform(-.12,.12)
    tw(np.array([W/2,H*1.]),-np.pi/2,H*.96,4.2,3)
    for i in range(260): # lichen
        x,y=r.randint(W),r.randint(H)
        if c.im.getpixel((x,y))[3]: c.d.ellipse([x-3*K,y-2*K,x+3*K,y+2*K],fill=rgb((124,136,108),r.uniform(.7,1.1)))
    return c
def farn():
    c=C('farn'); W,H=c.W,c.H; r=np.random.RandomState(6); cx=W/2; n=44
    for i in range(n):
        t=i/n; y=H*(.90-.88*t); L=W*.49*np.sin(np.pi*min(1,.18+.82*(1-t)))**.8*(1-t*.55)
        for s in(-1,1):
            a=-s*.0+(-.42); m=int(9+L/(5*K)); d=np.array([s*np.cos(a),np.sin(a)]); g=r.uniform(.75,1.2); col=lerp((62,80,42),(112,100,58),r.rand()**2)
            for k in range(m):
                u=k/m; p=np.array([cx,y])+d*L*u; l=max(2.*K,14*K*(1-u)**.8*(L/(W*.49))**.5)
                for z in(-1,1): c.leaf(p,np.arctan2(d[1],d[0])+z*1.15,l,l*.5,rgb(col,g*r.uniform(.8,1.1)),rgb(col,g*.8))
            c.line((cx,y),np.array([cx,y])+d*L,rgb((88,84,46)),1)
    c.line((cx,H),(cx,H*.04),rgb((96,80,48)),3); return c
def laubast(n,seed,base,dry,leaf=(15,8.5),sprays=22,N=520):
    """a branch with leaves in layers, dark ones behind"""
    c=C(n); W,H=c.W,c.H; r=np.random.RandomState(seed); P=[]
    def br(p,a,l,w,k):
        for j in range(4):
            q=p+np.array([np.cos(a),np.sin(a)])*l/4; c.line(p,q,rgb((74,62,48),r.uniform(.7,1.1)),w); P.append(q)
            if k: 
                for s in(-1,1):
                    if r.rand()<.85: br(q,a+s*r.uniform(.35,.95),l*r.uniform(.40,.62),w*.6,k-1)
            p=q; a+=r.uniform(-.16,.16)
    br(np.array([W*.5,H*1.]),-np.pi/2,H*.72,4,2); P=np.array(P); L=[]
    for i in range(N):
        p=P[r.randint(len(P))]+r.randn(2)*W*.045; e=((p[0]-W/2)/(W*.47))**2+((p[1]-H*.47)/(H*.47))**2
        if e>1: continue
        L.append((r.rand(),p))
    L.sort(key=lambda o:o[0])
    for g,p in L:
        l=r.uniform(.7,1.2)*leaf[0]*K; b=r.uniform(0,6.28)*.35+np.arctan2(p[1]-H*.6,p[0]-W/2)*.65; col=lerp(base,dry,r.rand()**2.2); f=.42+.75*g; c.leaf(p,b,l,l*leaf[1]/leaf[0],rgb(col,f*1.1),rgb(col,f*.82))
    return c
def gras(n,m,seed,hi,dryk):
    c=C(n); W,H=c.W,c.H; r=np.random.RandomState(seed); B=[]
    for i in range(m): B.append((r.rand(),W*r.uniform(.03,.97)))
    B.sort()
    for f,x in B:
        h=H*r.uniform(.35,1)*hi*(1-.35*abs(x/W-.5)); lean=r.randn()*W*.045; w=K*r.uniform(1.,2.4); dry=r.rand()**dryk; col=lerp((70,78,46),(136,126,98),dry); g=.45+.7*f; prev=None; k=10; bend=r.uniform(1.6,3)
        L=[];Q=[]
        for j in range(k+1): t=j/k; px=x+lean*t**bend+np.sign(lean)*(W*.02 if f>.8 else 0)*t**6; py=H-h*t; ww=w*(1-t)**.6; L.append((px-ww,py)); Q.append((px+ww*.4,py))
        c.d.polygon(L+Q[::-1],fill=rgb(col,g)); M=[(a[0]+w*.5,a[1]) for a in L]; c.d.polygon(M+Q[::-1],fill=rgb(col,g*.74))
        if r.rand()<.30 and n!='kurz':
            for j in range(18): t=.80+.2*j/18; px=x+lean*t**bend; py=H-h*t; c.line((px,py),(px+r.uniform(-1,1)*6*K,py-8*K),rgb((140,126,100),g),1)
    return c
def kraut():
    c=C('kraut'); W,H=c.W,c.H; r=np.random.RandomState(9)
    for i in range(17):
        x=W*r.uniform(.12,.88); h=H*r.uniform(.45,.97); lean=r.randn()*W*.05; g0=r.uniform(.6,1.1); br=r.rand()<.35; n=int(h/(13*K))
        c.line((x,H),(x+lean,H-h),rgb((92,84,56),g0),2)
        for k in range(2,n):
            t=k/n; p=np.array([x+lean*t,H-h*t]); l=K*26*(1-t*.75)*r.uniform(.7,1.1); col=lerp((74,92,46),(120,96,60),1 if br else r.rand()**3)
            for s in(-1,1): c.leaf(p,-.35 if s>0 else np.pi+.35,l,l*.42,rgb(col,g0*r.uniform(.8,1.15)),rgb(col,g0*.7))
    return c
def draht():
    c=C('draht'); W,H=c.W,c.H; r=np.random.RandomState(12)
    n=26
    for ph,g in((0,.7),(.5,1.)):
        for i in range(-2,n+2):
            cx=W*(i+ph)/n*1.; R=H*.43; pts=[(cx+np.cos(a)*R*.55+a*W/n*.16,H*.54+np.sin(a)*R*r.uniform(.96,1.03)) for a in np.linspace(0,6.283,30)]; c.d.line(pts,fill=rgb((78,66,58),g*r.uniform(.8,1.1)),width=int(1.8*K))
            for q in pts[::3]: a=r.rand()*6.28; v=np.array([np.cos(a),np.sin(a)])*6*K; c.line(np.array(q)-v,np.array(q)+v,rgb((98,88,80),g),1.5)
    return c
def liegt():
    c=C('laub'); W,H=c.W,c.H; r=np.random.RandomState(13)
    for i in range(9):
        a=r.rand()*6.28; p=np.array([W*r.uniform(.2,.8),H*r.uniform(.25,.75)]); 
        for j in range(5): q=p+np.array([np.cos(a),np.sin(a)])*W*.05; c.line(p,q,rgb((78,64,50),r.uniform(.6,1.1)),2.2-j*.3); p=q; a+=r.uniform(-.3,.3)
    for i in range(330):
        a=r.rand()*6.28; q=r.rand()**.5; p=(W/2+np.cos(a)*q*W*.46,H/2+np.sin(a)*q*H*.44); l=K*r.uniform(9,17); col=[(84,62,42),(68,50,36),(96,76,52),(60,46,36),(66,62,42)][r.randint(5)]; g=r.uniform(.55,1.15); c.leaf(p,r.rand()*6.28,l,l*.6,rgb(col,g),rgb(col,g*.8))
    return c
def tile(n,s): return Image.open(f'{OUT}/{n}_a.jpg').convert('RGB').resize((s,s),Image.LANCZOS)
def noise(S,s,seed):
    r=np.random.RandomState(seed).rand(s,s); i=np.arange(S)*s/S; a=np.floor(i).astype(int); f=i-a; f=f*f*(3-2*f); b=(a+1)%s; q=lambda y,x:r[np.ix_(y,x)]; u,v=f[:,None],f[None]
    return (q(a,a)*(1-v)+q(a,b)*v)*(1-u)+(q(b,a)*(1-v)+q(b,b)*v)*u
def fbm(S,seed,o=(4,8,16,32,64)): return sum(noise(S,k,seed+i)*.5**i for i,k in enumerate(o))/sum(.5**i for i in range(len(o)))
def birke(S=512):
    r=np.random.RandomState(20); a=np.ones((S,S,3))*[176,170,158]; a*=(.80+.36*fbm(S,3))[...,None]; im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for i in range(170): x,y=r.randint(S),r.randint(S); l=int(r.uniform(6,60)); w=r.randint(1,4); [d.line([x+o,y,x+l+o,y+r.randint(-1,2)],fill=rgb((70,62,56),r.uniform(.5,1.2))[:3],width=w) for o in(0,-S)]
    for i in range(9):
        x,y=r.randint(S),r.randint(S); q=r.uniform(14,40); P=[(x+np.cos(t)*q*r.uniform(.7,1.5),y+np.sin(t)*q*r.uniform(.4,.8)) for t in np.linspace(0,6.28,14)]; [[d.polygon([(u+o,v+z) for u,v in P],fill=(52,46,42)) for o in(-S,0,S)] for z in(-S,0,S)]
    return im.filter(ImageFilter.GaussianBlur(.8))
def bump(rgbim,k,rough,h=None):
    """normal.xy + roughness from the brightness of the picture"""
    a=np.asarray(rgbim.convert('L')).astype(float)/255 if h is None else h; gx=(np.roll(a,-1,1)-np.roll(a,1,1))*k; gy=(np.roll(a,-1,0)-np.roll(a,1,0))*k; l=np.sqrt(gx*gx+gy*gy+1); return Image.fromarray(np.stack([(.5-.5*gx/l)*255,(.5+.5*gy/l)*255,np.full_like(a,rough*255)],-1).clip(0,255).astype(np.uint8))
def waldboden(S=1024):
    """needles, leaves of last year, twigs and moss, seen from above; one picture = 2.5 m"""
    r=np.random.RandomState(30); g=np.asarray(tile('mud',S)).astype(float); n=fbm(S,40); m=fbm(S,60,(3,6,12,24,48)); base=np.array([64,47,33])*(.55+.9*n[...,None]); a=g*.35+base*.75; mo=np.clip((m-.54)*7,0,1)[...,None]; moss=np.array([58,68,30])*(.45+1.1*fbm(S,80,(32,64,128,256))[...,None]); a=a*(1-mo)+moss*mo
    im=Image.fromarray(a.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); h=Image.new('L',(S,S),90); dh=ImageDraw.Draw(h)
    def wrap(f):
        for o in(-S,0,S):
            for z in(-S,0,S): f(o,z)
    for i in range(15000): x,y,q=r.rand()*S,r.rand()*S,r.rand()*6.28; l=r.uniform(4,9); c=rgb([(104,76,50),(74,54,38),(126,98,66)][r.randint(3)],r.uniform(.5,1.1))[:3]; d.line([x,y,x+np.cos(q)*l,y+np.sin(q)*l],fill=c,width=1); dh.line([x,y,x+np.cos(q)*l,y+np.sin(q)*l],fill=int(r.uniform(80,150)),width=1)
    for i in range(1500):
        x,y,q=r.rand()*S,r.rand()*S,r.rand()*6.28; l=r.uniform(9,19); w=l*r.uniform(.4,.62); u=np.array([np.cos(q),np.sin(q)]); v=np.array([-u[1],u[0]]); col=[(118,82,48),(92,64,42),(132,100,62),(76,58,44),(104,72,40)][r.randint(5)]; g=r.uniform(.5,1.12)*(.55+.45*i/1500); cc=rgb(col,g)[:3]; c2=rgb(col,g*.76)[:3]; z=int(70+130*i/1500)
        P=lambda s,o,t:[tuple(np.array([x+o,y+t])+u*l*a+v*w*b*s) for a,b in((0,0),(.25,.42),(.5,.5),(.8,.28),(1,0))]
        wrap(lambda o,t:(d.polygon(P(1,o,t),fill=cc),d.polygon(P(-1,o,t),fill=c2),dh.polygon(P(1,o,t),fill=z),dh.polygon(P(-1,o,t),fill=max(0,z-25))) if -30<x+o<S+30 and -30<y+t<S+30 else None)
    for i in range(46):
        x,y,q=r.rand()*S,r.rand()*S,r.rand()*6.28; l=r.uniform(30,150); w=r.uniform(1.5,5); P=[]
        for k in range(6): P.append((x,y)); x+=np.cos(q)*l/5; y+=np.sin(q)*l/5; q+=r.uniform(-.25,.25)
        g=r.uniform(.6,1.1); wrap(lambda o,t:(d.line([(a+o+1.5,b+t+2) for a,b in P],fill=(26,20,16),width=int(w)+1),d.line([(a+o,b+t) for a,b in P],fill=rgb((98,82,64),g)[:3],width=max(1,int(w))),dh.line([(a+o,b+t) for a,b in P],fill=235,width=max(1,int(w)))))
    im.save(f'{OUT}/waldboden_a.jpg',quality=90); bump(im,2.2,.9,np.asarray(h.filter(ImageFilter.GaussianBlur(1))).astype(float)/255).save(f'{OUT}/waldboden_n.png')
def schutt(S=1024):
    """broken bricks, lumps of concrete and plaster, dust; one picture = 2 m"""
    r=np.random.RandomState(50); src={k:tile(k,S) for k in('brick','bare','concrete','plaster')}; n=fbm(S,90); a=np.asarray(tile('gravel',S)).astype(float)*np.array([.62,.55,.47])*(.55+.7*n[...,None]); im=Image.fromarray(a.clip(0,255).astype(np.uint8)); h=Image.fromarray((40+30*n).astype(np.uint8)); N=1500
    for i in range(N):
        f=i/N; z=r.uniform(8,26) if r.rand()<.72 else r.uniform(26,62); x,y=r.rand()*S,r.rand()*S; q=r.rand()*6.28; kind=r.rand(); k='brick' if kind<.52 else 'bare' if kind<.72 else 'concrete' if kind<.86 else 'plaster'; m=6 if k!='brick' else 4
        if k=='brick' and z<30: th=np.array([.35,2.79,3.49,5.93]); rad=np.ones(4)*z*r.uniform(.8,1.1,4)
        else: th=np.sort(r.rand(m)*6.28); rad=z*r.uniform(.6,1.1,m)
        P=np.stack([np.cos(th+q)*rad,np.sin(th+q)*rad],1); g=(.40+.62*f)*r.uniform(.75,1.15); R=int(rad.max())+3; box=(2*R,2*R); mask=Image.new('L',box); ImageDraw.Draw(mask).polygon([tuple(p+R) for p in P],fill=255); sx,sy=r.randint(S-2*R),r.randint(S-2*R); t=np.asarray(src[k].crop((sx,sy,sx+2*R,sy+2*R))).astype(float); 
        if k=='brick': t=t*.4+np.array([112,62,46])*.6
        yy,xx=np.mgrid[0:2*R,0:2*R]; sh=1+.34*((xx-R)*-.7+(yy-R)*-.7)/R; t=Image.fromarray((t*g*sh[...,None]*[1,.97,.92]).clip(0,255).astype(np.uint8)); dark=Image.new('RGB',box,(26,23,20))
        for o in(-S,0,S):
            for v in(-S,0,S):
                X,Y=int(x+o-R),int(y+v-R)
                if X>-2*R and Y>-2*R and X<S and Y<S: im.paste(dark,(X+2,Y+3),mask.point(lambda c:c*150//255)); im.paste(t,(X,Y),mask); h.paste(int(60+185*f),(X,Y),mask)
    im.save(f'{OUT}/schutt_a.jpg',quality=90); bump(im,2.6,.92,np.asarray(h.filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255*.8+np.asarray(im.convert('L')).astype(float)/255*.2).save(f'{OUT}/schutt_n.png')
def main():
    b=birke(); b.save(f'{OUT}/birke_a.jpg',quality=92); bump(b,1.2,.8).save(f'{OUT}/birke_n.png'); waldboden(); schutt()
    A=np.zeros((S,S,4),float); L=[fichte('fichte',1,1.5,30),fichte('fichte2',2,1.05,24),duerr(),farn(),laubast('buche',3,(64,82,38),(122,98,52),(11,6.5),N=950),laubast('buche2',4,(64,84,36),(128,108,50),leaf=(11,6.5),sprays=16,N=720),laubast('hasel',7,(66,88,42),(118,104,54),(12,8),N=900),laubast('brom',8,(54,72,38),(104,74,50),(11,7.5),N=1150),gras('gras',560,10,1.,.8),kraut(),gras('kurz',330,14,.95,3.2),draht(),laubast('efeu',15,(44,60,30),(70,70,40),(13,11),N=1),liegt()]
    for c in L:
        im=np.asarray(c.im.resize((c.w,c.h),Image.LANCZOS)).astype(float); A[c.y:c.y+c.h,c.x:c.x+c.w]=im
    for n,src,t in(('rf','bark',(.78,.78,.80)),('rb','bare',(.62,.62,.57)),('rw','birke',(1,1,1))):
        x,y,w,h=REG[n]; q=np.asarray(Image.open(f'{OUT}/{src}_a.jpg').convert('RGB').resize((w,w*2 if src!='bark' else w),Image.LANCZOS)).astype(float)*t; q=np.concatenate([q]*4)[:h]; A[y:y+h,x:x+w,:3]=q; A[y:y+h,x:x+w,3]=255
    # colour under the clear parts, spread wide, or small copies turn dark at the edges
    a=A[...,3:]/255; c=A[...,:3]*(a>.2); w=(a>.2)*1.; 
    for k in(3,12,40):
        q=Image.fromarray(np.concatenate([c,w*255],2).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k)); q=np.asarray(q).astype(float); f=q[...,3:]/255; fill=q[...,:3]/np.maximum(f,.004); new=(w<.5)&(f>.03); c=np.where(new,fill,c); w=np.where(new,1.,w)
    c=np.where(w>.5,c,np.array([70,72,46])); c=np.round(c/8)*8; A[...,3]=np.round(A[...,3]/15)*15; Image.fromarray(np.concatenate([c,A[...,3:]],2).clip(0,255).astype(np.uint8)).save(f'{OUT}/flora_a.png',optimize=True)
if __name__=='__main__': main()
