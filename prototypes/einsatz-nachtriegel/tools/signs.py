# PROTOTYPE - NOT FOR PRODUCTION
"""Textures for the big buildings: lit town, flight board, panel ceiling, gas. usage: signs.py <textures dir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT=sys.argv[1]; F=os.path.join(OUT,'../fonts/BarlowCondensed-SemiBold.ttf'); r=np.random.RandomState(4)
def flat(n,rough,size=64): Image.fromarray(np.tile(np.array([127,127,int(rough*255)],np.uint8),(size,size,1))).save(f'{OUT}/{n}_n.png')
def noise(S,beta,lo,hi,seed): q=np.random.RandomState(seed); f=np.hypot(np.fft.fftfreq(S)[:,None]*S,np.fft.fftfreq(S)[None]*S); f[0,0]=1; n=np.fft.ifft2(np.fft.fft2(q.randn(S,S))*f**-beta*(f>=lo)*(f<=hi)).real; return n/n.std()
# facade: 8 floors, 12 windows each, most of them dark at this hour
S=1024; im=Image.new('RGB',(S,S),(9,10,12)); d=ImageDraw.Draw(im); fh=S/8; fw=S/12
for y in range(8):
    row=r.rand()<.14
    for x in range(12):
        on=r.rand()<(.8 if row else .16); c=np.array([(255,196,120),(255,214,160),(190,215,255)][r.randint(3)])*r.uniform(.35,1) if on else np.array([14,17,22])*r.uniform(.7,1.4)
        a=(x*fw+8,y*fh+26,(x+1)*fw-8,(y+1)*fh-20); d.rectangle(a,tuple(int(v) for v in c))
        if on and r.rand()<.6: h=r.uniform(.2,.7)*(a[3]-a[1]); d.rectangle((a[0],a[1],a[2],a[1]+h),tuple(int(v*.45) for v in c))
        d.line(((a[0]+a[2])/2,a[1],(a[0]+a[2])/2,a[3]),(8,9,11),3)
im.filter(ImageFilter.GaussianBlur(1.2)).save(f'{OUT}/city_a.jpg',quality=88); flat('city',.7)
# departures (invented numbers and places in the evening plan)
W,H=1024,512; im=Image.new('RGB',(W,H),(5,8,14)); d=ImageDraw.Draw(im); big=ImageFont.truetype(F,54); f=ImageFont.truetype(F,40); d.rectangle((0,0,W,70),(16,30,54)); d.text((24,6),'Abflug',(250,214,90),big); d.text((830,6),'03:26',(230,236,242),big)
for i,(t,z,n,g,s) in enumerate((('05:40','Lissabon','NR 218','B4',''),('05:55','Oslo','NR 604','B2',''),('06:10','Palermo','KV 71','A7','verspätet'),('06:15','Zürich','NR 330','B4',''),('06:30','Krakau','KV 118','A3','gestrichen'),('06:45','Dublin','NR 452','B1',''),('07:05','Athen','KV 906','A5',''))):
    y=84+i*60; 
    if i%2: d.rectangle((0,y-4,W,y+54),(10,15,25))
    for x,w,c in((24,t,(235,238,240)),(170,z,(235,238,240)),(470,n,(160,180,205)),(660,g,(250,214,90)),(770,s,(240,110,80))): d.text((x,y),w,c,f)
im.save(f'{OUT}/board_a.jpg',quality=92); flat('board',.25)
# mineral fibre ceiling, 0.6 m tiles, 2x2 per picture
S=512; Y,X=np.mgrid[0:S,0:S]; e=np.minimum(np.minimum(X%256,255-X%256),np.minimum(Y%256,255-Y%256)); rail=e<5; dots=np.zeros((S,S)); p=r.randint(0,S,(5200,2)); dots[p[:,0],p[:,1]]=1; dots=np.array(Image.fromarray((dots*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)))/255.*(~rail)
a=np.where(rail,214,190-dots*230+noise(S,1.2,3,90,2)*2); Image.fromarray(np.clip(np.stack([a,a,a*.97],-1),0,255).astype(np.uint8)).save(f'{OUT}/fibre_a.jpg',quality=90)
h=np.where(rail,0,3-dots*8.); gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); l=np.sqrt(gx**2+gy**2+4); Image.fromarray(np.clip(np.stack([-gx/l*.5+.5,gy/l*.5+.5,np.where(rail,.5,.95)],-1)*255,0,255).astype(np.uint8)).save(f'{OUT}/fibre_n.png')
# terrazzo: pale ground, small stone chips, slabs of 1.2 m with a thin joint
S=1024; im=Image.new('RGB',(S,S),(150,150,146)); d=ImageDraw.Draw(im)
for k in range(9000):
    x,y=r.randint(0,S,2); q=r.uniform(1.2,5.5); a=r.uniform(0,6.28); c=[(196,194,186),(110,108,104),(172,160,142),(82,84,88),(208,206,202)][r.randint(5)]; pts=[(x+np.cos(a+t)*q*r.uniform(.6,1.2),y+np.sin(a+t)*q*r.uniform(.6,1.2)) for t in (0,1.3,2.6,3.9,5.2)]; d.polygon(pts,c)
for k in(0,S//2): d.line((k,0,k,S),(92,92,90),3); d.line((0,k,S,k),(92,92,90),3)
im.filter(ImageFilter.GaussianBlur(.6)).save(f'{OUT}/terrazzo_a.jpg',quality=88); flat('terrazzo',.30)
# one wisp of gas: soft, uneven, fades out at the rim
S=256; Y,X=np.mgrid[0:S,0:S]/(S/2)-1; q=np.clip(1-np.hypot(X,Y)+noise(S,1.9,1,40,8)*.13,0,1)**1.3; q*=np.clip((1-np.hypot(X,Y))*4,0,1); g=np.clip(205+noise(S,1.7,2,60,9)*22,0,255)
Image.fromarray(np.dstack([g,g,g*.97,np.clip(q*300,0,255)]).astype(np.uint8),'RGBA').save(f'{OUT}/gas_a.png')
