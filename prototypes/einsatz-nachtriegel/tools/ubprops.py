# PROTOTYPE - NOT FOR PRODUCTION
"""Six mission props -> glb, materials by their names in scripts/assets.gd. usage: ubprops.py <out dir>. Front is +Z."""
import sys, numpy as np
from glb import *
fine()
OUT=sys.argv[1]
src=open(__file__.replace('ubprops.py','models.py')).read()
exec(src[src.index('def inward('):src.index('def door():')]) # inward() and ao() as for the bomb
exec(src[src.index('class Gun(B):'):src.index('def ext(')]) # the lighter box
def Q(b,m,a,c,bev=.002,seg=1): b.box(m,(np.array(a,float)+c)/2,np.array(c,float)-a,bev,seg)
def tri(b,m,pts,z0,z1): b.prism(m,pts,z0,z1,.0004)
def panel():
    """grey cabinet 0.6 x 0.8 x 0.2, origin lower back centre"""
    b=Gun(); Q(b,'gas_can',(-.3,0,0),(.3,.8,.17),.006); Q(b,'gun_dark',(-.285,.015,.17),(.285,.785,.176)); Q(b,'gas_can',(-.28,.02,.174),(.28,.78,.194),.005)
    for y in(.12,.68): b.cyl('gun_steel',(-.285,y,.185),.009,.07,1,12)
    b.cyl('gun_yellow',(0,.40,.195),.055,.006,2,32); b.cyl('gun_red',(0,.40,.202),.036,.012,2,24); Q(b,'gun_red',(-.012,.345,.202),(.012,.455,.222),.005)
    b.cyl('gun_steel',(.235,.40,.197),.014,.008,2,16); Q(b,'gun_dark',(.232,.39,.2),(.238,.41,.203),.0005)
    tri(b,'gun_dark',[(-.085,.555),(.085,.555),(0,.70)],.1935,.1955); tri(b,'gun_yellow',[(-.068,.565),(.068,.565),(0,.681)],.1945,.1962)
    Q(b,'gun_dark',(-.006,.595,.196),(.006,.65,.1972),.0003); Q(b,'gun_dark',(-.006,.574,.196),(.006,.586,.1972),.0003)
    for k in range(3): b.cyl(['gun_dot','gun_red','gun_steel'][k],(-.07+.07*k,.27,.196),.011,.006,2,14)
    Q(b,'paper',(-.11,.19,.193),(.11,.235,.1955),.0005)
    for k in range(5): Q(b,'gun_dark',(-.18,.06+.018*k,.193),(.18,.067+.018*k,.196),.001)
    for x in(-.18,-.06,.08,.19): b.cyl('gun_dark',(x,.806,.09),.018,.012,1,14)
    return b
def card():
    """key card 9 x 6 cm on a lanyard, lying flat"""
    b=Gun(); Q(b,'paper',(-.045,0,-.03),(.045,.0012,.03),.0005); Q(b,'p_vest',(-.045,.0012,-.03),(.045,.0016,-.014),.0002); Q(b,'gun_brass',(.012,.0012,-.002),(.026,.0018,.011),.0002)
    Q(b,'gun_dark',(-.038,.0012,-.008),(-.014,.0016,.022),.0002); [Q(b,'gun_dark',(-.008,.0012,.015+.005*k),(.034-.006*k,.0015,.017+.005*k),.0001) for k in range(3)]
    Q(b,'gun_steel',(-.058,.0004,-.006),(-.042,.0034,.006),.001)
    pts=[(-.056,.0022,.002),(-.075,.0022,.028),(-.07,.0022,.065),(-.03,.0022,.082),(.02,.0025,.07),(.055,.0022,.048),(.075,.0022,.012),(.062,.0022,-.022),(.03,.003,-.045),(-.015,.003,-.052),(-.052,.0022,-.036),(-.066,.0022,-.014),(-.056,.0022,-.002)]
    b.tube('gun_red',pts,.0022,8); return b
def case():
    """black hard case 45 x 32 x 12 cm, lying, latches to the front"""
    b=Gun(); Q(b,'gun_poly',(-.225,0,-.16),(.225,.052,.16),.018,3); Q(b,'gun_dark',(-.218,.05,-.153),(.218,.062,.153),.004); Q(b,'gun_poly',(-.225,.06,-.16),(.225,.112,.16),.018,3)
    for x in(-.15,-.075,0,.075,.15): Q(b,'gun_poly',(x-.014,.11,-.13),(x+.014,.12,.13),.004)
    for x in(-.12,.12): Q(b,'gun_steel',(x-.028,.032,.158),(x+.028,.088,.168),.003); Q(b,'gun_dark',(x-.02,.052,.167),(x+.02,.066,.172),.002); b.cyl('gun_dark',(x,.056,-.16),.008,.07,0,10)
    b.tube('rubber',[(-.06,.05,.162),(-.055,.05,.19),(.055,.05,.19),(.06,.05,.162)],.009,10)
    for sx in(-1,1):
        for sz in(-1,1): b.cyl('gun_dark',(sx*.2,.06,sz*.14),.016,.118,1,14,.004)
    Q(b,'gun_yellow',(.11,.1121,.135),(.19,.1128,.15),.0002); return b
def server():
    """19 inch rack 0.6 x 1.9 x 0.8, origin bottom centre"""
    b=Gun(); r=np.random.RandomState(3)
    for sx in(-1,1):
        Q(b,'gun_dark',(min(sx*.3,sx*.28),.03,-.4),(max(sx*.3,sx*.28),1.87,.4),.004)
        for sz in(-.36,.36): b.cyl('rubber',(sx*.25,.015,sz),.03,.03,1,12)
    Q(b,'gun_dark',(-.3,1.86,-.4),(.3,1.9,.4),.005); Q(b,'gun_dark',(-.3,.03,-.4),(.3,.08,.4),.005); Q(b,'gun_dark',(-.28,.08,-.4),(.28,1.86,-.385))
    for sx in(-1,1): Q(b,'gun_steel',(sx*.262-.012,.08,.35),(sx*.262+.012,1.86,.362),.001)
    y=.10; k=0
    while y<1.78:
        h=[.0444,.0889,.0444,.1333,.0889][k%5]
        if y+h>1.84: break
        if k%7==5: y+=h; k+=1; continue
        Q(b,['gun_metal','gun_dark','gas_can','gun_metal'][k%4],(-.248,y+.003,-.3),(.248,y+h-.003,.37),.003)
        for sx in(-1,1): b.cyl('gun_steel',(sx*.262,y+h/2,.366),.006,.006,2,10)
        for i in range(r.randint(3,9)): Q(b,['gun_dot','gun_dot','screen','gun_red','gun_dot'][r.randint(5)],(-.22+.018*i,y+h-.018,.37),(-.212+.018*i,y+h-.010,.373),.0003)
        for j in range(max(1,int(h/.04))):
            for i in range(5): Q(b,'gun_dark' if k%4!=1 else 'gun_metal',(.0+.044*i,y+.012+.038*j,.37),(.03+.044*i,y+.034+.038*j,.3715),.0004)
        if k%5==3: Q(b,'screen',(-.21,y+.02,.37),(-.09,y+h-.035,.372),.0005)
        y+=h; k+=1
    for i in range(5): x=-.2+.09*i; b.tube(['rubber','gun_yellow','rubber','gun_red','rubber'][i],[(x,1.6-.2*i,.37),(x+.02,1.5-.2*i,.392),(x+.06,1.3-.18*i,.395),(x+.08,1.1-.16*i,.37)],.006,8)
    return b
def jammer():
    """suitcase-sized jammer with four antennas, origin bottom centre"""
    b=Gun(); Q(b,'gun_tan',(-.26,.012,-.16),(.26,.19,.16),.02,3); Q(b,'gun_dark',(-.235,.188,-.135),(.235,.2,.135),.004)
    for sx in(-1,1):
        for sz in(-1,1): Q(b,'rubber',(sx*.23-.025,0,sz*.13-.025),(sx*.23+.025,.016,sz*.13+.025),.004)
    for i,x in enumerate((-.19,-.065,.065,.19)):
        L=.34 if i%2 else .42; b.cyl('gun_steel',(x,.215,-.095),.017,.032,1,18); b.cyl('gun_dark',(x,.245,-.095),.012,.03,1,16); b.lathe('rubber',[(0,0),(.011,0),(.011,.05),(.0085,.07),(.0065,L-.02),(.0045,L),(0,L+.003)],(x,.258,-.095),1,16)
    Q(b,'screen',(-.19,.2,-.03),(-.03,.203,.06),.0005)
    for k in range(4): b.cyl('gun_dark',(.035+.052*k,.21,.0),.017,.022,1,18); Q(b,'paper',(.034+.052*k,.2215,-.014),(.036+.052*k,.2225,-.002),.0001); Q(b,['gun_dot','gun_dot','gun_red','gun_dot'][k],(.03+.052*k,.2,.045),(.04+.052*k,.206,.055),.001)
    b.cyl('gun_red',(.17,.21,.095),.02,.022,1,20)
    for k in range(9): Q(b,'gun_dark',(-.2+.022*k,.2,.085),(-.188+.022*k,.202,.125),.0005)
    for x in(-.14,.14): Q(b,'gun_steel',(x-.022,.11,.158),(x+.022,.16,.168),.002)
    b.tube('rubber',[(-.07,.1,.162),(-.065,.1,.2),(.065,.1,.2),(.07,.1,.162)],.01,10); b.tube('rubber',[(.26,.09,-.06),(.31,.07,-.04),(.33,.012,.05),(.3,.008,.13),(.2,.008,.19)],.007,8); return b
def charge():
    """door breaching charge 0.12 x 0.5 x 0.03, origin at the middle of its back"""
    b=Gun(); Q(b,'rubber',(-.06,-.25,0),(.06,.25,.004),.001); Q(b,'gun_tan',(-.042,-.245,.004),(.042,.245,.02),.006,2)
    for y in(-.2,-.1,.11,.2): Q(b,'gun_dark',(-.061,y-.014,.002),(.061,y+.014,.0225),.002)
    Q(b,'gun_poly',(-.035,-.045,.018),(.035,.055,.03),.004,2); Q(b,'gun_red',(.008,.028,.029),(.022,.042,.034),.002); b.cyl('gun_steel',(-.015,.035,.031),.007,.006,2,14); Q(b,'gun_yellow',(-.026,-.032,.0298),(.026,-.012,.0306),.0002)
    b.tube('gun_red',[(-.02,.05,.026),(-.038,.09,.024),(-.02,.13,.023),(0,.16,.021)],.0022,8); b.tube('gun_dot',[(.02,-.04,.026),(.036,-.09,.023),(.012,-.14,.022),(0,-.17,.021)],.0022,8)
    return b
for n,f,rad in(('panel',panel,.05),('card',card,.008),('case',case,.04),('server',server,.06),('jammer',jammer,.05),('charge',charge,.02)):
    P=ao({'prop_'+n:f().prims()},rad,48); write_glb(f'{OUT}/prop_{n}.glb',P)
    ps=P['prop_'+n]; v=np.concatenate([p.pos for p in ps]); print(n,'tris',sum(len(p.idx)//3 for p in ps),'min',v.min(0).round(3),'max',v.max(0).round(3),sorted({p.mat for p in ps}))
