# PROTOTYPE - NOT FOR PRODUCTION
"""Gas mask, night goggles, gas grenade. Masks: origin between the eyes, looking along +z. usage: gear.py <out dir>"""
import sys, numpy as np
from glb import *
fine()
OUT=sys.argv[1]
def mask():
    b=B(); R=.082; n=26; P=[];I=[] # shell around the face, tighter at the chin
    ys=np.linspace(-.125,.062,11)
    for y in ys:
        t=(y+.125)/.187; w=.058+.028*np.sin(np.pi*min(1,t*.72+.08)); d=.088+.012*np.sin(np.pi*t)
        for k in range(n+1): a=np.radians(-98+196*k/n); P.append([np.sin(a)*w,y,np.cos(a)*d-.062])
    for j in range(10):
        for k in range(n): a=j*(n+1)+k; I+=[a,a+1,a+n+2,a,a+n+2,a+n+1]
    b.add('rubber_mask',P,I); b.add('rubber_mask',P,np.array(I).reshape(-1,3)[:,::-1].reshape(-1))
    for s in(-1,1): # two panes in heavy rims
        M=T((s*.034,.002,.030),(0,s*20,0)); b.lathe('rubber_mask',[(.027,.0),(.031,.004),(.031,.012),(.026,.016),(.024,.012)],(0,0,0),2,24,M=M); b.cyl('visor',(0,0,.008),.026,.004,2,24,.001,M=M)
        M=T((s*.062,-.082,.012),(12,s*52,0)); b.cyl('rubber_mask',(0,0,.014),.030,.03,2,20,.004,M=M); b.cyl('gas_can',(0,0,.044),.040,.034,2,24,.005,M=M); b.lathe('rubber_mask',[(.0,.062),(.026,.062),(.034,.060)][::-1],(0,0,0),2,20,M=M)
        for y0,y1 in((.03,.055),(-.03,-.01)): b.tube('rubber_mask',[(s*.075,y0,-.03),(s*.088,(y0+y1)/2,-.09),(s*.07,y1,-.15),(0,y1+.005,-.185)],.0065,6)
    b.cyl('rubber_mask',(0,-.075,.044),.022,.03,2,18,.005); b.cyl('gas_can',(0,-.075,.061),.017,.006,2,16)
    return b
def goggles():
    b=B(); b.box('gun_dark',(0,.056,.050),(.05,.03,.03),.006,2); b.box('gun_dark',(0,.022,.075),(.085,.022,.03),.006,2); b.tube('gun_dark',[(0,.056,.05),(0,.045,.075),(0,.028,.078)],.009,8)
    for s in(-1,1): b.lathe('gun_dark',[(.016,-.03),(.019,-.026),(.019,.0),(.022,.01),(.022,.045),(.019,.05)],(s*.033,.0,.062),2,20); b.cyl('gun_glass',(s*.033,0,.108),.018,.004,2,18); b.cyl('gun_dark',(s*.033,0,.034),.015,.006,2,18)
    return b
def can():
    b=B(); b.cyl('gas_can',(0,0,0),.029,.115,1,22,.004); b.cyl('gas_band',(0,.022,0),.0296,.016,1,22,.001); b.cyl('gun_dark',(0,.066,0),.014,.02,1,14); b.box('gun_metal',(.017,.052,0),(.004,.055,.012),.001); [b.cyl('gun_dark',(np.cos(k*np.pi/3)*.018,.0585,np.sin(k*np.pi/3)*.018),.003,.002,1,8) for k in range(6)]
    return b
for n,f in(('gasmask',mask),('goggles',goggles),('gascan',can)): write_glb(f'{OUT}/{n}.glb',{n:f().prims()})
