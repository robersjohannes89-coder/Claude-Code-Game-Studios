# PROTOTYPE - NOT FOR PRODUCTION
"""Cut-out pictures of plants (drawn, not photographed): fir branch, grass tuft, hedge twig. usage: leaves.py <assets/textures>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT=sys.argv[1]; r=np.random.RandomState(4); K=3
def done(im,name,base):
    # bleed the colour under the transparent parts, or the edges turn black at a distance
    w,h=im.size; im=im.resize((w//K,h//K),Image.LANCZOS); a=np.asarray(im).astype(float); al=a[...,3:]/255; c=a[...,:3]*1.; m=al>.15; c=np.where(m,c,0); q=Image.fromarray(np.concatenate([c,m*255.],2).astype(np.uint8))
    b=np.asarray(q.filter(ImageFilter.GaussianBlur(6))).astype(float); fill=np.where(b[...,3:]>3,b[...,:3]/np.maximum(b[...,3:]/255,.02),np.array(base)); o=np.concatenate([np.where(m,a[...,:3],np.clip(fill,0,255)),a[...,3:]],2); Image.fromarray(o.astype(np.uint8)).save(f'{OUT}/{name}_a.png')
def fir():
    W,H=256*K,512*K; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); cx=W/2
    def needles(x0,y0,x1,y1,n,L):
        for i in range(n):
            t=i/n; x=x0+(x1-x0)*t;y=y0+(y1-y0)*t; a=np.arctan2(y1-y0,x1-x0)
            for s in(-1,1): b=a+s*r.uniform(.55,1.0); l=L*r.uniform(.7,1.15)*(1-.45*t); g=r.uniform(.55,1.25); d.line([x,y,x+np.cos(b)*l,y+np.sin(b)*l],fill=(int(58*g),int(82*g),int(50*g),255),width=int(1.5*K))
    n=17
    for i in range(n):
        t=i/n; y=H*(.985-.90*t); L=W*.47*(1-t)**.75*(1 if t>.08 else .55)
        for s in(-1,1):
            a=r.uniform(.45,.75); l=L*r.uniform(.8,1.05); x1=cx+s*l*np.cos(a)*1.08; y1=y-l*np.sin(a); d.line([cx,y,x1,y1],fill=(62,48,36,255),width=2*K); needles(cx,y,x1,y1,int(l/(2.1*K)),15*K)
    d.line([cx,H,cx,H*.06],fill=(66,50,38,255),width=4*K); needles(cx,H*.98,cx,H*.02,150,17*K); done(im,'fir',(48,66,42))
def tuft():
    W,H=512*K,256*K; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for i in range(120):
        x=W*r.uniform(.06,.94); h=H*r.uniform(.35,.97)*(1-.5*abs(x/W-.5)); lean=r.randn()*W*.07; w=K*r.uniform(1.6,3.6); g=r.uniform(.6,1.25); dry=r.rand(); c=np.array([92,98,52])*(1-dry)+np.array([150,132,86])*dry; P=[];Q=[]
        for k in range(9): t=k/8; px=x+lean*t*t; py=H-h*t; ww=w*(1-t)**.7; P.append((px-ww,py)); Q.append((px+ww,py))
        d.polygon(P+Q[::-1],fill=(*(int(v) for v in np.clip(c*g,0,255)),255))
        if r.rand()<.22: # seed head
            for k in range(14): t=.80+.2*k/14; px=x+lean*t*t; py=H-h*t; d.line([px,py,px+r.uniform(-1,1)*5*K,py-6*K],fill=(150,128,88,255),width=K)
    done(im,'tuft',(98,96,58))
def twig():
    W=H=256*K; im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for i in range(16): a=r.rand()*6.28; d.line([W/2,H/2,W/2+np.cos(a)*W*.42,H/2+np.sin(a)*H*.42],fill=(58,46,34,255),width=2*K)
    for i in range(250):
        a=r.rand()*6.28; q=W*.45*r.rand()**.6; x,y=W/2+np.cos(a)*q,H/2+np.sin(a)*q; b=r.rand()*6.28; l=K*r.uniform(8,14); w=l*.42; g=r.uniform(.5,1.3); u=np.array([np.cos(b),np.sin(b)]);v=np.array([-u[1],u[0]]); c=np.array([x,y])
        d.polygon([tuple(c-u*l),tuple(c-u*l*.3+v*w),tuple(c+u*l*.4+v*w*.8),tuple(c+u*l),tuple(c+u*l*.4-v*w*.8),tuple(c-u*l*.3-v*w)],fill=(int(66*g),int(84*g),int(44*g),255))
    done(im,'twig',(56,70,40))
fir(); tuft(); twig()
