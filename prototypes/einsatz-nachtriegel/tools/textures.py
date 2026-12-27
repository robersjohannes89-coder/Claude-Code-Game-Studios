# PROTOTYPE - NOT FOR PRODUCTION
"""Procedural tileable PBR textures. X_a.jpg = albedo, X_n.png = normal x,y + roughness in blue."""
import sys, numpy as np
from PIL import Image
OUT=sys.argv[1]; S=1024; rs=np.random.RandomState(7)
fy=np.fft.fftfreq(S)[:,None]*S; fx=np.fft.fftfreq(S)[None]*S
def noise(beta=1.6,lo=1,hi=400,ax=1,ay=1,seed=None):
    r=np.random.RandomState(seed) if seed is not None else rs
    f=np.sqrt((fx*ax)**2+(fy*ay)**2); f[0,0]=1; a=f**-beta*(f>=lo)*(f<=hi); n=np.fft.ifft2(np.fft.fft2(r.randn(S,S))*a).real
    return n/n.std()
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
Y,X=np.mgrid[0:S,0:S]/S
def save(name,alb,h,rough,strength,size=S):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    l=np.sqrt(gx**2+gy**2+1); N=np.stack([-gx/l*.5+.5,gy/l*.5+.5,np.clip(rough*np.ones((S,S)),0.04,1)],-1)
    A=np.clip(alb,0,1)
    for a,f,q in((A,f'{OUT}/{name}_a.jpg',{'quality':90}),(N,f'{OUT}/{name}_n.png',{})): 
        im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); im=im.resize((size,size),Image.LANCZOS) if size!=S else im; im.save(f,**q)
C=lambda r,g,b:np.array([r,g,b])[None,None]/255.
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
# plaster (warm), used tinted
h=noise(1.1,4,300)*.16+noise(2,1,8)*.3; d=sm(noise(1.8,1,40),.6,2.6)
save('plaster',C(196,188,174)*(1+.02*noise(1.2,2,200)[...,None])*(1-.06*d[...,None]),h,.86-.05*d,.9)
# parquet: 8 rows of planks per 1.2m, staggered
rows=10; r=np.floor(Y*rows).astype(int); off=np.random.RandomState(3).rand(rows); u=(X*1.0+off[r])%1.0; pl=np.floor(u*2).astype(int); pid=r*2+pl
fu=(u*2)%1; fv=(Y*rows)%1; e=np.minimum(np.minimum(fu,1-fu)*S/2,np.minimum(fv,1-fv)*S/rows); gap=1-sm(e,0,2.6)
g=np.zeros((S,S)); gr=[noise(1.25,2,420,ax=.09,ay=1,seed=50+k) for k in range(5)]
tone=np.random.RandomState(5).rand(rows*2)
for k in range(5): m=pid%5==k; g[m]=gr[k][m]
ring=np.sin(g*2.2+noise(1.8,1,30,ax=.2)*3)*.5+.5
base=mix(C(118,74,42),C(78,46,25),np.clip(ring*.55+tone[pid]*.55-.1,0,1)); base=base*(1+.10*g[...,None]*.5)*(1-.75*gap[...,None])
scr=sm(noise(1.0,20,300,ax=.3),2.2,3.5)
save('parquet',base,-gap*3+g*.10,.36+.10*ring+.35*gap+.2*scr,1.0)
# dark furniture wood
g=noise(1.3,2,420,ax=.07,seed=9);ring=np.sin(g*2+noise(2,1,20,ax=.15,seed=10)*4)*.5+.5
save('wood',mix(C(92,58,34),C(52,30,17),ring)*(1+.08*g[...,None]),g*.12,.42+.12*ring,.9)
# painted door / trim
save('paint',C(205,200,190)*(1-.05*sm(noise(1.6,1,60,seed=12),.5,2.5)[...,None])*(1+.012*noise(.9,30,300,ax=.05,seed=13)[...,None]),noise(1,20,300,ax=.05,seed=13)*.12,.46+.05*noise(1.5,2,60,seed=14),.8,512)
# tiles
def tiles(name,nx,ny,c1,c2,grout,rough,check=False,marb=0,var=.05,gw=5,bev=9):
    i=np.floor(X*nx).astype(int);j=np.floor(Y*ny).astype(int);fu=(X*nx)%1;fv=(Y*ny)%1
    e=np.minimum(np.minimum(fu,1-fu)*S/nx,np.minimum(fv,1-fv)*S/ny); gm=1-sm(e,gw*.5,gw*.5+1.5); hb=sm(e,gw*.5,gw*.5+bev)
    t=np.random.RandomState(4).rand(ny,nx)[j,i]; a=mix(c1,c2,((i+j)%2).astype(float)) if check else c1*np.ones((S,S,1))
    if marb:
        v=np.abs(noise(1.7,1,120,seed=21)+.4*(t-.5)*6); vein=np.exp(-(v*5)**2)*marb; a=a*(1+.05*noise(1.6,2,100,seed=22)[...,None]); a=mix(a,mix(C(120,112,104),C(150,140,130),((i+j)%2).astype(float)) if check else C(130,125,120),vein)
    a=a*(1+var*(t-.5)[...,None]*2)*(1-.08*sm(noise(1.5,2,80,seed=23),1,3)[...,None]); a=mix(a,grout,gm)
    save(name,a,hb*2.2+noise(1.6,2,40,seed=24)*.06,rough+.5*gm+.05*noise(1.4,2,100,seed=25),1.0)
tiles('tile',4,4,C(150,146,138),None,C(74,70,66),.26,marb=.25,gw=6)
tiles('walltile',6,12,C(188,196,196),None,C(120,120,116),.16,var=.03,gw=4,bev=7)
tiles('marble',4,4,C(198,190,178),C(44,42,42),C(60,56,52),.13,check=True,marb=.7,gw=2,bev=3)
# brick
ny,nx=14,4; j=np.floor(Y*ny).astype(int); uu=X*nx+.5*(j%2); i=np.floor(uu).astype(int)%nx; fu=uu%1; fv=(Y*ny)%1; w=noise(1.3,8,200,seed=31)*1.6
e=np.minimum(np.minimum(fu,1-fu)*S/nx,np.minimum(fv,1-fv)*S/ny)+w; m=1-sm(e,4,9); t=np.random.RandomState(6).rand(ny,nx)[j,i]
save('brick',mix(mix(C(112,62,48),C(76,46,40),t)*(1+.09*noise(1.0,5,300,seed=32)[...,None]),C(112,106,98)*(1+.06*noise(1,5,300,seed=33)[...,None]),m),sm(e,3,14)*2.5+noise(1,8,400,seed=34)*.22,.88,1.1)
# fabrics
wv=np.sin(X*2*np.pi*128)*np.sin(Y*2*np.pi*128); wv2=np.sin((X*1+Y)*2*np.pi*90)
save('fabric',C(150,150,150)*(1+.10*wv[...,None]+.05*noise(1.2,3,200,seed=41)[...,None]),wv*.35+noise(1.4,3,100,seed=42)*.25,.95,1.0)
save('sleeve',C(150,150,150)*(1+.12*wv2[...,None]+.05*noise(1.2,3,200,seed=41)[...,None]),wv2*.35+noise(1.8,2,30,seed=43)*1.6,.93,1.0,512)
p=noise(.5,40,500,seed=44); save('carpet',C(150,150,150)*(1+.15*p[...,None]+.06*noise(1.8,1,20,seed=45)[...,None]),p*.6,.98,1.0,512)
# leather via worley-ish ridges
n1=noise(.9,18,90,seed=46); cr=np.abs(n1); save('leather',C(150,150,150)*(.86+.12*sm(cr,0,.5)[...,None]),sm(cr,0,.35)*.9+noise(1.8,2,20,seed=47)*.5,.44+.12*(1-sm(cr,0,.4)),1.0,512)
# concrete, metal, polymer, ground
save('concrete',C(128,126,122)*(1+.07*noise(1.3,1,300,seed=51)[...,None])*(1-.2*sm(noise(1.8,1,30,seed=52),.5,2.5)[...,None]),noise(1.0,4,400,seed=53)*.3,.8+.05*noise(1.5,2,60,seed=54),1.0)
br=noise(.7,30,500,ax=.03,seed=55); save('metal',C(150,150,152)*(1+.04*br[...,None]),br*.05,.34+.05*br+.12*sm(noise(1.6,2,80,seed=56),.6,2.4),1.0,512)
po=noise(.2,120,500,seed=57); save('polymer',C(150,150,150)*(1+.03*po[...,None])*(1+.04*noise(1.6,2,40,seed=58)[...,None]),po*.22,.56+.05*noise(1.4,2,100,seed=59),1.0,512)
gn=noise(.8,20,500,seed=61); save('ground',mix(C(46,54,30),C(58,46,34),sm(noise(1.6,2,40,seed=62),-.3,1.2))*(1+.28*gn[...,None]),gn*.9,.9,1.0)
# persian-style rug (1 repeat = whole rug)
bx=np.minimum(X,1-X)*2.6; by=np.minimum(Y,1-Y)*1.8; b=np.minimum(bx,by); a=C(70,24,22)*np.ones((S,S,1)); a=mix(a,C(24,28,46),((b<.32)&(b>.09)).astype(float)); a=mix(a,C(168,138,88),(((b<.36)&(b>.32))|((b<.09)&(b>.06))).astype(float))
px,py=(X-.5)*2.6,(Y-.5)*1.8; q=np.cos(px*11)*np.cos(py*11); a=mix(a,C(160,124,78),((np.abs(q)<.10)&(b>.36)).astype(float)*.8); dm=np.abs(px)*.9+np.abs(py)*1.2; a=mix(a,C(24,28,46),(dm<.62).astype(float)); a=mix(a,C(168,138,88),((np.abs(dm-.62)<.02)|(np.abs(dm-.32)<.018)).astype(float)); a=mix(a,C(110,30,26),(dm<.30).astype(float)); fl=np.cos(px*26)*np.cos(py*26); a=mix(a,C(170,140,92),((fl>.72)&(b>.10)&(b<.32)).astype(float)*.8)
save('rug',a*(1+.10*p[...,None])*.95,p*.5,.97,1.0)
# foliage/bark, books
u=X*40; bi=np.floor(u).astype(int); f=u%1; rb=np.random.RandomState(8); col=rb.rand(40,3)*np.array([.5,.35,.3])+np.array([.08,.07,.06]); a=col[bi]; bandp=rb.rand(40)[bi]; a=np.where(((np.abs(Y-.15-.2*bandp)<.012)|(np.abs(Y-.85+.1*bandp)<.01))[...,None],np.array([.62,.5,.26]),a); ed=sm(np.minimum(f,1-f),0,.16)
save('books',a*(.35+.65*ed[...,None])*(1+.06*noise(1,3,300,seed=71)[...,None]),ed*4,.6,1.0,512)
# four paintings on one atlas: moody landscapes
At=np.zeros((S,S,3)); 
for k in range(4):
    n=noise(2.0,1,60,seed=80+k); n2=noise(1.7,1,200,seed=90+k); hz=.45+.1*k%.2+.08*n[S//2][None,:]*.5; sky=mix(C(160,120,70) if k%2 else C(90,110,120),C(40,46,60),np.clip(1-Y*1.6+.12*n2,0,1)); land=mix(C(40,38,24),C(16,18,14),np.clip((Y-.4)*1.6+.15*n2,0,1)); im=mix(sky,land,sm(Y+.05*n,hz,hz+.03)); q=np.asarray(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).resize((S//2,S//2)))/255.; At[(k//2)*S//2:(k//2+1)*S//2,(k%2)*S//2:(k%2+1)*S//2]=q
save('art',At,noise(.8,20,400,ax=.4,seed=99)*.4,.5,1.0)
