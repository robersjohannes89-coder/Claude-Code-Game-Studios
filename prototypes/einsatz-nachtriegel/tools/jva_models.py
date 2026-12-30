# PROTOTYPE - NOT FOR PRODUCTION
"""door_steel.glb and prop_console.glb. usage: jva_models.py <out dir>. Materials: names known to GameAssets.DYN."""
import sys, numpy as np
from glb import *
Q_.chord=.006; Q_.lo=8; Q_.hi=20 # seen close, but a few of them stand in one view
OUT=sys.argv[1]
def door():
    """same size, origin (hinge, leaf along +x) and single node 'door' as assets/models/door.glb"""
    b=B(); w,h,t=.94,2.06,.044; G='helmet'
    b.box(G,(w/2,h/2,0),(w,h,t),.004)
    for s in(-1,1):
        z=s*(t/2+.002)
        # folded edge strips and two cross braces, riveted
        for x in(.028,w-.028): b.box(G,(x,h/2,z),(.05,h-.008,.006),.002)
        for y in(.03,.52,1.12,h-.03): b.box(G,(w/2,y,z),(w-.11,.055,.006),.002)
        for y in(.03,.52,1.12,h-.03):
            for x in np.linspace(.1,w-.1,7): b.cyl('gun_steel',(x,y,z+s*.0035),.0085,.004,2,10,.0018)
        for x in(.028,w-.028):
            for y in np.linspace(.16,h-.16,11): b.cyl('gun_steel',(x,y,z+s*.0035),.0085,.004,2,10,.0018)
        # small window: closed, opaque glass behind three bars
        cx,cy,ww,wh=w/2,1.55,.24,.34
        b.box('gun_glass',(cx,cy,s*(t/2+.0012)),(ww,wh,.0024),.0004)
        for x in(cx-ww/2-.018,cx+ww/2+.018): b.box('gun_metal',(x,cy,s*(t/2+.009)),(.036,wh+.072,.018),.004)
        for y in(cy-wh/2-.018,cy+wh/2+.018): b.box('gun_metal',(cx,y,s*(t/2+.009)),(ww,.036,.018),.004)
        for k in(-1,0,1): b.cyl('gun_steel',(cx+k*.062,cy,s*(t/2+.012)),.007,wh,1,10,.001)
        for x in(cx-ww/2-.018,cx+ww/2+.018):
            for y in(cy-wh/2-.018,cy+wh/2+.018): b.cyl('gun_steel',(x,y,s*(t/2+.019)),.0075,.004,2,10,.0018)
        # food flap below the window
        b.box('gun_metal',(cx,.95,s*(t/2+.006)),(.34,.17,.012),.003); b.box('gun_dark',(cx,.95,s*(t/2+.013)),(.28,.11,.003),.001); b.box('gun_steel',(cx,1.01,s*(t/2+.018)),(.07,.018,.012),.003)
        # heavy lock: case, cylinder, lever handle, slide bolt
        b.box('gun_metal',(w-.095,1.0,s*(t/2+.014)),(.12,.3,.028),.006,2); b.cyl('gun_steel',(w-.075,.92,s*(t/2+.031)),.022,.008,2,18,.002); b.box('gun_dark',(w-.075,.92,s*(t/2+.0352)),(.005,.018,.001),.0002)
        b.cyl('gun_steel',(w-.065,1.07,s*(t/2+.033)),.014,.022,2,14); b.box('gun_steel',(w-.125,1.07,s*(t/2+.044)),(.145,.022,.016),.007,2)
        b.box('gun_dark',(w-.15,1.25,s*(t/2+.012)),(.2,.03,.02),.008); b.cyl('gun_steel',(w-.2,1.25,s*(t/2+.03)),.012,.022,2,12)
        for x in(w-.245,w-.08): b.box('gun_metal',(x,1.25,s*(t/2+.014)),(.022,.056,.028),.004)
    for y in(.22,1.03,1.84): b.cyl('gun_metal',(0,y,0),.017,.13,1,12,.003)
    return b
def console():
    """control desk 1.4 x .75 x 1.05, origin bottom centre, operator side +Z"""
    b=B(); K,D,P='helmet','gun_dark','gun_poly'
    for x in(-.675,.675): b.box(K,(x,.37,-.01),(.05,.74,.71),.008,2)
    b.box(K,(0,.39,-.30),(1.3,.66,.03),.004); b.box(D,(0,.04,-.24),(1.3,.08,.04),.003)
    b.box(P,(0,.74,0),(1.4,.03,.75),.01,2); b.box(D,(0,.74,.372),(1.4,.022,.008),.002)
    b.box(K,(-.46,.46,-.06),(.36,.5,.42),.006); [b.box('gun_metal',(-.46,y,.152),(.33,.14,.006),.002) for y in(.3,.46,.62)]; [b.box('gun_steel',(-.46,y+.03,.16),(.09,.014,.01),.003) for y in(.3,.46,.62)]
    # raised button panel, keyboard, handset
    M=T((0,.772,.14),(9,0,0)); b.box('gun_metal',(0,0,0),(.7,.022,.24),.004,M=M)
    for r,z in enumerate((-.07,-.02)):
        for k in range(12):
            m=['gun_red','gas_band','gun_dot','gun_steel','gun_dark','gun_dark'][(k+r*2)%6]; b.cyl(D,(-.31+.056*k,.014,z),.017,.006,1,12,M=M); b.cyl(m,(-.31+.056*k,.021,z),.012,.01,1,12,M=M)
    for k in range(10): b.box(D,(-.30+.066*k,.014,.045),(.04,.008,.03),.002,M=M); b.cyl('gun_steel',(-.30+.066*k,.03,.045),.005,.034,1,8,M=M)
    b.box(D,(0,.763,.31),(.42,.016,.13),.004); [b.box(P,(-.18+.033*i,.773,.27+.028*j),(.027,.006,.022),.002) for i in range(12) for j in range(4)]
    b.box(D,(.53,.775,.14),(.16,.04,.21),.012,2); b.tube(D,[(.49,.805,.07),(.49,.815,.14),(.49,.805,.21)],.022,10); b.tube(D,[(.49,.8,.21),(.53,.77,.27),(.58,.765,.25),(.6,.79,.2)],.004,6)
    b.cyl(D,(-.55,.762,.16),.045,.014,1,18); b.tube(D,[(-.55,.765,.16),(-.55,.87,.14),(-.55,.9,.18)],.006,8); b.cyl('gun_metal',(-.55,.903,.2),.013,.05,2,12)
    # two monitors, turned a little towards the operator
    for s in(-1,1):
        o=B(); o.box(D,(0,.905,0),(.5,.29,.028),.006,2); o.box('screen',(0,.907,.015),(.47,.262,.002),.0004); o.box(P,(0,.905,-.026),(.3,.18,.026),.008,2)
        for k in range(6): o.box(D,(-.11-.01*((k*7)%3),.99-.03*k,.0165),(.18+.02*((k*5+s)%4),.006,.0004),.0001)
        o.box(D,(.12,.86,.0165),(.11,.09,.0004),.0001); o.cyl(D,(0,.79,-.03),.016,.09,1,10); o.box(D,(0,.762,-.02),(.17,.012,.11),.004)
        b.merge(o,T((s*.3,0,-.22),(0,-s*13,0)))
    return b
write_glb(f'{OUT}/door_steel.glb',{'door':door().prims()})
write_glb(f'{OUT}/prop_console.glb',{'prop_console':console().prims()})
for n in('door_steel','prop_console'):
    m=door() if n[0]=='d' else console(); P=np.concatenate([p.pos for p in m.prims()]); print(n,P.min(0).round(3),P.max(0).round(3),sum(len(p.idx)//3 for p in m.prims()))
