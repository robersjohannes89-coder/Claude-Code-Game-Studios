# PROTOTYPE - NOT FOR PRODUCTION
"""mp45, revolver, speedloader and the .357 case. usage: arms2_g2.py <out dir> [mp45 revolver loader case_357]"""
import sys, os, json, numpy as np
_T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tools'); sys.path.insert(0,_T)
_me=__file__; __file__=_T+'/arms.py'; _src=open(__file__).read(); exec(_src[:_src.index("ONLY=sys.argv[2:]; want=")]); __file__=_me
ONLY=sys.argv[2:]; want=lambda n:not ONLY or n in ONLY
CAL['357']=(.0328,.0056,.0015,.0047,.00482,.0322,.00481,.0324,.0048,.0004,.0080,.00455)

def dense(b,maxlen=.006,rounds=4):
    """halve long edges (both neighbours agree, so no gaps): the baked occlusion then has vertices where it needs them"""
    for mat,v in b.m.items():
        P=np.concatenate(v[0]); N=np.concatenate(v[1]); U=np.concatenate(v[2]); I=np.concatenate(v[3]).reshape(-1,3)
        for _ in range(rounds):
            P,N,U=list(P),list(N),list(U); mid={}; out=[]
            def m(i,j):
                k=(min(i,j),max(i,j))
                if k not in mid:
                    mid[k]=len(P); n=N[i]+N[j]; P.append((P[i]+P[j])/2); N.append(n/(np.linalg.norm(n)+1e-12)); U.append((U[i]+U[j])/2)
                return mid[k]
            for t in I:
                L=[np.linalg.norm(P[t[(k+1)%3]]-P[t[k]])>maxlen for k in range(3)]; c=sum(L)
                if c==0: out.append(tuple(t)); continue
                if c==3: a,b_,d=t; ab,bd,da=m(a,b_),m(b_,d),m(d,a); out+=[(a,ab,da),(ab,b_,bd),(da,bd,d),(ab,bd,da)]; continue
                r=next(k for k in range(3) if L[k] and (c==1 or not L[(k+2)%3])); a,b_,d=t[r],t[(r+1)%3],t[(r+2)%3]; ab=m(a,b_)
                if c==1: out+=[(a,ab,d),(ab,b_,d)]
                else: bd=m(b_,d); out+=[(ab,b_,bd),(a,ab,bd),(a,bd,d)]
            P,N,U,I=np.array(P),np.array(N),np.array(U),np.array(out)
        v[0],v[1],v[2],v[3],v[4]=[P],[N],[U],[I.reshape(-1)],len(P)
    return b

# ================= MP .45 =================
MAG0,MAG1=.0715,.1105   # magazine back and front (z forward)
def mp45():
    b=B()
    prof=[(-.080,-.002),(.116,-.002),(.130,-.016),(.238,-.016),(.248,-.006),(.248,.044),(.236,.055),(-.068,.055),(-.080,.045)]
    F=B(); recv(F,D,prof,.042,[rect(.056,.1085,.0095,.0415)],bev=.0036,lholes=[rect(.118,.214,.0425,.0505)],xl=-.010); b.merge(F)
    rail(b,.0646,.066,-.236)
    # port frame, brass deflector, forward end of the chamber
    for y in(.0428,.0083): side(b,G,rect(.052,.111,y-.0010,y+.0010),.0014,.0212,.0003)
    side(b,G,rect(.1090,.1112,.0095,.0415),.0012,.0211,.0003)
    side(b,D,[(.036,.016),(.054,.022),(.054,.036),(.040,.040)],.006,.0222,.0018)
    b.box(S,(.0075,.027,-.1086),(.017,.022,.0012),.0002); b.cyl(K,(.0070,.027,-.1078),.0062,.0006,2,18,.0001)
    side(b,S,[(.094,.0096),(.1085,.0096),(.1085,.0175)],.012,.006,.0004) # feed ramp
    # moulded ribs and panels of the receiver
    for s in(-1,1):
        side(b,D,rect(-.072,.108,-.0005,.0050),.0024,s*.0214,.0009)
        side(b,D,rect(-.070,.030,.0465,.0520),.0022,s*.0208,.0008)
        side(b,D,[(.128,-.011),(.236,-.011),(.240,-.006),(.240,.030),(.232,.035),(.122,.035),(.118,.028),(.120,-.002)],.0050,s*.0222,.0020)
        for k in range(5):
            z=.140+.019*k; side(b,K,[(z,-.002),(z+.007,-.002),(z+.012,.022),(z+.005,.022)],.0008,s*.02465,.0003)
        for z,y in((-.071,.040),(-.070,.010),(.046,.005),(.120,.006),(.232,.040)): hexs(b,s*.0212,y,z,.0034,.0016)
    marks(b,.0211,-.040,.027,'45-25073',.0048); marks(b,-.0211,.100,.031,'45',.0070); marks(b,-.0211,.103,.019,'0-1186',.0038)
    side(b,K,rect(-.078,.246,.0366,.0372),.0004,-.0211,.0001); side(b,K,rect(-.076,.030,.0366,.0372),.0004,.0211,.0001) # mould line
    # cocking slot lips on the left
    for y in(.0416,.0514): side(b,G,rect(.116,.216,y-.0008,y+.0008),.0012,-.0212,.0003)
    # lower: trigger group, grip, guard
    side(b,D,[(-.078,.000),(.066,.000),(.066,-.030),(.052,-.033),(-.010,-.034),(-.064,-.035),(-.078,-.022)],.0320,bev=.005)
    for z,y in((-.062,-.010),(.046,-.010),(-.004,-.006)): pins(b,[(z,y)],.0334)
    grip(b,D); guard(b,D)
    for s in(-1,1): marks(b,s*.0161,-.060 if s>0 else -.036,-.0235,'0-1-30',.0038,'gun_dot' if s<0 else K)
    dot_(b,-.0162,-.019,-.030)
    # magazine well
    magwell(b,D,MAG0-.0004,MAG1+.0004,-.046,-.040,-.001,.0164,.0036)
    for s in(-1,1): side(b,D,[(MAG0-.0046,-.040),(MAG1+.0046,-.043),(MAG1+.0046,-.049),(MAG0-.0046,-.046)],.0030,s*.0164,.0010)
    for k in range(3): side(b,K,rect(MAG0+.004,MAG1-.006,-.012-.008*k,-.0095-.008*k),.0006,.0166,.0002); side(b,K,rect(MAG0+.004,MAG1-.006,-.012-.008*k,-.0095-.008*k),.0006,-.0166,.0002)
    # under rail on the handguard, front end, barrel with three lugs
    b.box(G,(0,-.0180,-.185),(.0150,.0050,.094),.0010)
    for k in range(9): b.box(G,(0,-.0222,-.145-.01*k),(.0208,.0044,.0052),.0009)
    b.lathe(D,[(.0095,-.012),(.0165,-.012),(.0165,.004),(.0150,.008),(.0095,.008),(.0095,-.012)],(0,.027,-.252),2,28)
    b.lathe(S,[(.0046,-.292),(.0072,-.292),(.0082,-.2908),(.0082,-.2865),(.0072,-.2855),(.0072,-.280),(.0090,-.279),(.0090,-.256),(.0100,-.255),(.0100,-.250),(0,-.250)],(0,.027,0),2,24)
    b.cyl(K,(0,.027,-.2918),.0047,.0008,2,18,.0001)
    for k in range(3): a=k*2*np.pi/3+np.pi/2; b.box(S,(np.cos(a)*.0090,.027+np.sin(a)*.0090,-.2830),(.0040,.0040,.0050),.0009)
    # folding stock, opened: hinge, two struts, cheek piece, butt
    side(b,D,[(-.094,.047),(-.079,.050),(-.079,-.014),(-.094,-.010)],.040,0,.004)
    b.cyl(G,(.0215,.018,.0865),.0052,.066,1,18,.0012); [b.cyl(D,(.0215,y,.0865),.0064,.012,1,18,.0012) for y in(.044,-.008)]
    side(b,D,[(-.092,.048),(-.274,.050),(-.278,.034),(-.150,.030),(-.120,.026),(-.092,.026)],.020,0,.006)
    side(b,D,[(-.120,.049),(-.140,.056),(-.236,.056),(-.248,.049)],.026,0,.006) # cheek rest
    side(b,D,[(-.092,.006),(-.118,.004),(-.262,-.056),(-.276,-.060),(-.276,-.080),(-.252,-.076),(-.112,-.014),(-.092,-.012)],.018,0,.0055)
    side(b,D,[(-.262,.052),(-.284,.050),(-.286,-.082),(-.272,-.087),(-.260,-.074),(-.256,.000),(-.264,.030)],.030,0,.006)
    b.box('rubber',(0,-.017,.2885),(.032,.134,.008),.0035,3)
    for k in range(9): b.box(K,(0,-.070+.0135*k,.2928),(.027,.0022,.0012),.0004)
    for s in(-1,1):
        for z in(-.150,-.200): side(b,K,rect(z-.018,z+.014,.0345,.0415),.0008,s*.0100,.0003)
        screw(b,s*.0152,-.062,-.273,.0030,.0012)
    b.tube(S,[(-.014,.044,.100),(-.022,.040,.104),(-.022,.026,.104),(-.014,.022,.100)],.0022,8)
    for s in(-1,1): b.cyl(G,(s*.0214,.012,-.1185),.0050,.0016,0,18,.0004); b.cyl(K,(s*.0223,.012,-.1185),.0022,.0006,0,10,.0001)
    b.tube(S,[(-.022,.020,-.233),(-.029,.018,-.238),(-.029,.004,-.238),(-.022,.002,-.233)],.0020,8)
    # ---- moving
    m={}
    h=B(); ax=(.0062,.027)
    h.lathe(S,[(0,-.108),(.0046,-.108),(.0050,-.1074),(.0086,-.1074),(.0094,-.1066),(.0094,-.096),(.0086,-.095),(.0086,-.091),(.0096,-.090),(.0096,-.026),(.0070,-.022),(0,-.022)],(ax[0],ax[1],0),2,28)
    h.box(K,(.01625,.027,-.094),(.0006,.012,.0016),.0001); side(h,S,[(.094,.0305),(.108,.0305),(.108,.0340),(.098,.0345)],.0026,.0152,.0005) # extractor
    for k in range(5): h.box(K,(.01595,.027,-.060-.0046*k),(.0006,.010,.0018),.0002) # relief cuts
    h.cyl(S,(.0150,.027,-.082),.0022,.0030,0,12,.0004); h.box(K,(.0062,.0368,-.070),(.0050,.0006,.046),.0001)
    m['bolt']=h
    h=B(); side(h,S,rect(.184,.200,.0437,.0493),.0085,-.0160,.0005)
    side(h,D,[(.182,.0430),(.202,.0430),(.204,.0462),(.202,.0505),(.182,.0505),(.180,.0462)],.0075,-.0232,.0014)
    side(h,D,[(.182,.0415),(.202,.0415),(.206,.0462),(.202,.0520),(.182,.0520),(.178,.0462)],.0095,-.0310,.0028)
    for k in range(5): side(h,K,rect(.184+.0038*k,.1855+.0038*k,.0432,.0502),.0006,-.0359,.0001)
    m['handle']=h
    m['trigger']=blade()
    r=B(); side(r,G,[(.012,.0035),(.050,.0035),(.052,.0075),(.048,.0095),(.020,.0085),(.012,.0125),(.006,.0110),(.006,.0060)],.0030,-.0232,.0008)
    side(r,G,[(.004,.0080),(.018,.0080),(.018,.0170),(.010,.0180),(.004,.0150)],.0042,-.0248,.0012)
    for k in range(4): side(r,K,rect(.006+.003*k,.0072+.003*k,.0100,.0160),.0005,-.0271,.0001)
    r.cyl(S,(-.0248,.0058,-.040),.0026,.0012,0,12,.0003)
    m['release']=r
    p=B(); side(p,G,[(.0600,-.033),(.0662,-.033),(.0668,-.056),(.0640,-.064),(.0575,-.062),(.0600,-.050)],.0150,0,.0015); p.cyl(S,(0,-.0345,-.0630),.0025,.0240,0,10,.0005)
    for k in range(4): side(p,K,rect(.0574,.0584,-.060+.0032*k,-.0587+.0032*k),.013,0,.0002)
    m['magrel']=p
    sl=selector(-.012,-.028,.0164,.018); m['selector']=sl
    return b,m
def mp45_mag(big=False):
    b=B(); yb=-.285 if big else -.190; zc=(MAG0+MAG1)/2; w=MAG1-MAG0; hx=.0125
    side(b,D,[(MAG0,-.004),(MAG0,yb),(MAG1,yb),(MAG1,-.004)],hx*2,0,.0034)
    lips_and_follower(b,D,D,MAG0,MAG1,-.0040,hx-.0004,.0150) # tall walls up to the lips
    for s in(-1,1):
        side(b,D,rect(MAG0+.003,MAG0+.007,yb+.012,-.050),.0012,s*(hx+.0001),.0005); side(b,D,rect(MAG1-.010,MAG1-.006,yb+.012,-.050),.0012,s*(hx+.0001),.0005)
        side(b,K,rect(zc-.004,zc+.001,yb+.020,-.062),.0005,s*(hx+.0001),.0001) # witness strip
        for k,y in enumerate(np.arange(-.075,yb+.024,-.022)):
            side(b,'gun_brass',rect(zc-.0032,zc+.0002,y-.0035,y+.0035),.0003,s*(hx+.00045),.0001)
            marks(b,s*hx,zc+(.0030 if s>0 else .0092),y-.0022,str(5*(k+1)),.0042,'gun_dot')
    side(b,D,[(MAG0-.0025,yb+.006),(MAG0-.0035,yb-.008),(MAG0,yb-.012),(MAG1+.003,yb-.012),(MAG1+.006,yb-.006),(MAG1+.0025,yb+.006)],hx*2+.005,0,.0030)
    return b
def mp45_ammo(): return two_rounds('45',.0100,-(MAG0+.0032),.0034,.0092)

# ================= revolver =================
BORE=.0285; CY=BORE-.0128; CR=.0192; ZR,ZF=-.004,.038   # bore height, cylinder axis, radius, rear and front face (z forward)
CHR=.0128
def chamber_xy(k): a=np.radians(90-60*k); return CHR*np.cos(a), CY+CHR*np.sin(a)
def circle(x,y,r,n): t=np.linspace(0,2*np.pi,n+1)[:-1]; return np.column_stack([x+r*np.cos(t),y+r*np.sin(t)])
def holed_face(b,mat,outer,holes,z,sg):
    q=np.array(outer,float)
    for h in sorted(holes,key=lambda h:-h[:,0].max()): q=bridge(q,h[::-1])
    tri=earclip(q); ar=area(outer)-sum(area(h) for h in holes); t=q[tri]
    got=abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,1,1]-t[:,0,1])*(t[:,2,0]-t[:,0,0])).sum()/2
    if abs(got-ar)>.02*ar: print('cylinder face does not fit',got/ar)
    b.add(mat,np.column_stack([q,np.full(len(q),z)]),(tri if sg>0 else tri[:,::-1]).reshape(-1),np.tile([0,0,sg*1.],(len(q),1)))
def cylinder():
    b=B(); n=144; th=np.linspace(0,2*np.pi,n+1)[:-1]
    def radius(zf):
        d=(np.degrees(th)+30)%60-30; hw=17.0; depth=.0030*np.clip((zf-.0085)/.0060,0,1)**.5
        return CR-depth*np.sqrt(np.clip(1-(d/hw)**2,0,1))
    def ring(zf,d=0): r=radius(zf)-d; return np.column_stack([r*np.cos(th),CY+r*np.sin(th),np.full(n,-zf)])
    ch=.0008
    zs=[ZR+ch,.0040,.0085,.0090,.0100,.0112,.0128,.0145,.025,ZF-ch]
    loft(b,G,[ring(ZR,ch),ring(ZR+ch*.3,ch*.3)]+[ring(z) for z in zs]+[ring(ZF-ch*.3,ch*.3),ring(ZF,ch)],45)
    holes=[circle(*chamber_xy(k),.00505,28) for k in range(6)]+[circle(0,CY,.0033,16)]
    for zf,sg in((ZR,1),(ZF,-1)): holed_face(b,G,ring(zf,ch)[:,:2],holes,-zf,sg)
    for k in range(6):
        x,y=chamber_xy(k)
        b.lathe(G,[(.00505,-ZR),(.00505,-ZF)],(x,y,0),2,28)
    b.lathe(K,[(.0033,-ZR),(.0033,-ZF)],(0,CY,0),2,16)
    for k in range(6): # stop notches behind the chambers, lead-in cuts
        a=np.radians(90-60*k); M=np.eye(4); M[:3,0]=(-np.sin(a),np.cos(a),0); M[:3,1]=(np.cos(a),np.sin(a),0); M[:3,2]=(0,0,-1); M[:3,3]=((CR-.0001)*np.cos(a),CY+(CR-.0001)*np.sin(a),-.0030)
        b.box(K,(0,0,0),(.0036,.0006,.0064),.0002,M=M)
    b.lathe(G,[(.0033,-ZF),(.0033,-ZF-.0003),(.0062,-ZF-.0002),(.0062,-ZF)],(0,CY,0),2,24)
    return b
def cartridge357(x,y,zbase,loaded=True):
    """a round with its base at world z = zbase, bullet towards -z"""
    b=Gun(); L=CAL['357'][0]; round_cal(b,'357',(x,y,zbase-L/2),bullet=False,n=24)
    if loaded:
        h=-L # mouth, relative to the base
        b.lathe('gun_brass',[(.0030,h-.0062),(.0039,h-.0050),(.00455,h-.0024),(.00458,h+.001)],(x,y,zbase),2,20)
        b.lathe(S,[(0,h-.0084),(.0016,h-.0083),(.0026,h-.0076),(.0030,h-.0062)],(x,y,zbase),2,20) # soft point
        b.lathe(K,[(.00462,h-.0018),(.00462,h-.0012)],(x,y,zbase),2,20)
    b.cyl(S,(x,y,zbase-.00035),.00205,.0009,2,16,.0002); b.cyl(K,(x,y,zbase+.00012),.0005,.0002,2,8,.00005)
    return b
RB=.0055 # world z of the case heads
def rod():
    b=B()
    b.lathe(S,[(0,-.0915),(.0022,-.0915),(.0030,-.0905),(.0030,-.0850),(.0024,-.0840),(.0024,-.0395),(.0030,-.0390),(.0030,.0040),(0,.0040)],(0,CY,0),2,18)
    b.lathe(S,[(.0030,-.0905),(.0037,-.0895),(.0037,-.0815),(.0030,-.0805)],(0,CY,0),2,18)
    for k in range(18): a=k*np.pi/9; b.box(K,(np.cos(a)*.0037,CY+np.sin(a)*.0037,-.0855),(.0005,.0005,.0076),0)
    # the star behind the rear face, its arms between the case rims
    pts=[]
    for k in range(6):
        a=np.radians(k*60)
        for da,r in((-24,.0064),(-8,.0118),(8,.0118),(24,.0064)):
            q=a+np.radians(da); pts.append((r*np.cos(q),CY+r*np.sin(q)))
    b.prism(S,pts,.0041,.0054,.0003)
    b.cyl(S,(0,CY,.0056),.0032,.0008,2,18,.0002); b.cyl(K,(0,CY,.00605),.0012,.0002,2,10,.00005)
    return b
def crane():
    b=B(); p=(-.002,-.012)
    b.prism(G,[(p[0]-.0052,p[1]-.001),(p[0]+.0030,p[1]-.0036),(p[0]+.0062,p[1]+.004),(.0052,CY-.002),(.0040,CY+.0040),(0,CY+.0058),(-.0042,CY+.0040),(-.0068,CY-.004),(p[0]-.0062,p[1]+.008)],-.0468,-.0387,.0008)
    b.cyl(G,(p[0],p[1],-.0525),.0040,.0130,2,18,.0006)
    b.cyl(S,(0,CY,-.0392),.0047,.0012,2,20,.0003)
    b.cyl(S,(p[0],p[1],-.0432),.0022,.0090,2,12,.0004)
    return b
def revolver():
    b=B()
    # one-piece frame: two walls (the hammer runs between them) and a middle web; the window notched for the yoke
    OUT_=[(.056,-.0182),(.064,-.0040),(.064,.0330),(.0595,.0410),(-.0115,.0410),(-.0185,.0335),(-.0300,.0220),(-.0430,.0130),(-.0525,.0085),(-.0548,.0030),(-.0505,-.0040),(-.0470,-.0140),(-.0480,-.0290),(-.0410,-.0335),(-.0230,-.0320),(-.0130,-.0180),(.0100,-.0180)]
    WIN=[(-.0062,-.0046),(.0383,-.0046),(.0385,.0354),(-.0062,.0354)]
    NOTCH=[(-.0062,-.0046),(.0383,-.0046),(.0383,-.0138),(.0472,-.0138),(.0472,.0205),(.0385,.0205),(.0385,.0354),(-.0062,.0354)]
    F=B(); slab(F,G,OUT_,.0042,.0088,.00001,.0024,[WIN]); slab(F,G,OUT_,-.0088,-.0042,.0024,.00001,[NOTCH]); b.merge(dense(F,.007,4))
    web=[(.056,-.0182),(.064,-.0040),(.064,.0330),(.0595,.0410),(-.0095,.0410),(-.0095,-.0170),(.0100,-.0180)]
    slab(b,G,web,-.0042,.0042,.00001,.00001,[NOTCH])
    slab(b,G,rect(-.041,-.0220,-.0320,-.0100),-.0042,.0042,.00001)
    for k in range(6): b.box(G,(0,.04105,-(.0135+.0062*k)),(.0130,.0009,.0036),.0003)
    # recoil shield behind the cylinder
    pts=[(max(-.0150,min(.0150,x)),min(y,.0400)) for x,y in circle(0,CY,.0196,48)]
    q=[]; [q.append(p) for p in pts if not q or np.hypot(p[0]-q[-1][0],p[1]-q[-1][1])>1e-5]
    b.prism(G,q,.0062,.0103,.0014)
    b.cyl(K,(0,BORE,.00615),.0016,.0003,2,12,.0001); b.cyl(S,(0,CY,.00605),.0050,.0003,2,20,.0001)
    b.box(K,(0,-.003,.018),(.0082,.012,.014),.0004)
    for s in(-1,1):
        for z,y in((-.0410,.0010),(-.037,-.024),(-.016,-.012)): screw(b,s*.0086,y,z,.0028,.0012)
    screw(b,.0086,-.0075,.0540,.0028,.0012)
    # side plate seam (right), markings
    seam=[(-.0130,.0020),(-.0160,.0180),(-.0260,.0190),(-.0400,.0095),(-.0455,-.0080),(-.0330,-.0180),(-.0130,-.0100)]
    for p,q_ in zip(seam,seam[1:]):
        d=np.subtract(q_,p); l=np.hypot(*d); c=np.add(p,q_)/2
        b.box(K,(0,0,0),(.0004,.0005,l+.0004),.0001,M=T((.00885,c[1],-c[0]),(np.degrees(np.arctan2(d[1],d[0])),0,0)))
    marks(b,.0089,.0470,.0100,'357',.0050); marks(b,-.0089,.030,-.0142,'6-20418',.0040)
    # barrel with its rib and the full underlug in one section
    def sect(z0,z1,r,hx,yb,bev):
        a=np.linspace(np.radians(-25),np.radians(205),20); p=[(r*np.cos(t),BORE+r*np.sin(t)) for t in a]
        p+=[(-hx,.0222),(-hx+.0018,.0196),(-hx+.0018,.0180),(-hx,.0156),(-hx,yb+.0055),(-hx+.0016,yb+.0018),(-hx+.0046,yb),(hx-.0046,yb),(hx-.0016,yb+.0018),(hx,yb+.0055),(hx,.0156),(hx-.0018,.0180),(hx-.0018,.0196),(hx,.0222)]
        b.prism(G,p,-z1,-z0,bev)
    sect(.0642,.1392,.0094,.0072,.0012,.0010)
    b.lathe(G,[(.0050,-.1400),(.0078,-.1400),(.0086,-.1391),(.0060,-.1388)],(0,BORE,0),2,32) # muzzle crown
    b.lathe(G,[(.0060,-.0650),(.0102,-.0642),(.0102,-.0590),(.0060,-.0590)],(0,BORE,0),2,32)
    b.lathe(S,[(.0046,-.0420),(.0058,-.0386),(.0074,-.0385),(.0074,-.0420)],(0,BORE,0),2,24) # forcing cone
    b.lathe(G,[(.0090,-.0642),(.0090,-.0420),(.0060,-.0420)],(0,BORE,0),2,32)
    b.cyl(K,(0,BORE,-.14005),.0051,.0004,2,20,.0001)
    for k in range(6): a=k*np.pi/3; b.box(G,(np.cos(a)*.0046,BORE+np.sin(a)*.0046,-.1402),(.0009,.0009,.0003),0) # lands
    b.cyl(K,(0,CY,-.06405),.0036,.0004,2,18,.0001); b.cyl(K,(0,CY,-.13925),.0034,.0004,2,18,.0001); b.cyl(S,(0,CY,-.1394),.0022,.0005,2,14,.0002)
    slab(b,G,[(.060,.033),(.1388,.033),(.1388,.0408),(.060,.0408)],-.0046,.0046,.0008)
    for k in range(13): b.box(G,(0,.0410,-(.064+.0042*k)),(.0086,.0008,.0022),.0002)
    for s in(-1,1):
        side(b,K,rect(.069,.133,.0064,.0071),.0004,s*.0072,.0001)
    marks(b,.0073,.0780,.0102,'357',.0052)
    # sights: ramp with a red insert, rear notch
    slab(b,G,[(.118,.0406),(.138,.0406),(.138,.0446),(.135,.0478),(.131,.0478)],-.0018,.0018,.0005)
    b.box('gun_red',(0,.0445,-.1262),(.0022,.0038,.0005),.0001,M=None)
    ext(b,G,[(-.0090,.0406),(.0090,.0406),(.0084,.0478),(.0022,.0478),(.0022,.0440),(-.0022,.0440),(-.0022,.0478),(-.0084,.0478)],.0035,.0115,.0005)
    for s in(-1,1): b.cyl('gun_dot',(s*.0054,.0455,.01165),.0010,.0005,2,10,.0001)
    # trigger guard
    b.tube(G,[(0,-.016,-.0440),(0,-.034,-.0420),(0,-.047,-.030),(0,-.0505,-.010),(0,-.047,.006),(0,-.036,.014),(0,-.030,.020)],.0031,10)
    # grip: walnut over the frame, open backstrap, screw, chequering
    secs=[(-.114,-.0455,-.0945,.0140),(-.108,-.0420,-.0930,.0158),(-.090,-.0390,-.0855,.0150),(-.072,-.0300,-.0760,.0140),(-.056,-.0245,-.0685,.0134),(-.044,-.0240,-.0620,.0132),(-.034,-.0190,-.0565,.0134),(-.022,-.0180,-.0515,.0132),(-.013,-.0215,-.0505,.0124),(-.0045,-.0300,-.0548,.0108)]
    stack(b,'gun_wood',secs,r=.010,end=.0030)
    ys=[s[0] for s in secs]; F=lambda y:np.interp(y,ys,[s[1] for s in secs]); A=lambda y:np.interp(y,ys,[s[2] for s in secs]); HX=lambda y:np.interp(y,ys,[s[3] for s in secs])
    for k in range(14):
        y=-.045-.0042*k; f=F(y)-.009; a=A(y)+.009
        for j in range(int((f-a)/.0040)+1):
            z=f-.0040*j-(.0020 if k%2 else 0)
            if z<a or (abs(y+.070)<.007 and abs(z-(F(-.070)+A(-.070))/2)<.009): continue
            for s in(-1,1): b.box(K,(0,0,0),(.0005,.0022,.0022),0,M=T((s*(HX(y)+.00002),y,-z),(45,0,0)))
    for s in(-1,1): screw(b,s*(HX(-.070)+.0001),-.070,(F(-.070)+A(-.070))/2,.0044,.0014,m=S)
    b.box(G,(0,-.1148,.0695),(.019,.0016,.040),.0005)
    # ---- moving
    m={}
    m['cyl']=cylinder(); m['crane']=crane(); m['rod']=rod()
    for k in range(6): x,y=chamber_xy(k); m['round%d'%k]=cartridge357(x,y,RB)
    h=B(); slab(h,S,[(-.0245,.0000),(-.0150,.0060),(-.0122,.0140),(-.0118,.0295),(-.0140,.0360),(-.0185,.0380),(-.0235,.0385),(-.0295,.0440),(-.0365,.0448),(-.0380,.0418),(-.0310,.0385),(-.0262,.0310),(-.0262,.0220),(-.0310,.0100),(-.0320,.0020)],-.0038,.0038,.0008)
    slab(h,S,[(-.0300,.0432),(-.0372,.0442),(-.0384,.0420),(-.0318,.0392)],-.0050,.0050,.0008)
    for k in range(5): h.box(K,(0,0,0),(.0092,.0006,.0008),0,M=T((0,.04475-.00012*k,.0312+.0013*k),(5,0,0)))
    h.box(S,(0,BORE+.0004,.0115),(.0024,.0024,.0036),.0006)
    for s in(-1,1): h.cyl(K,(s*.0038,.006,.026),.0022,.0004,0,12,.0001)
    m['hammer']=h
    t=B(); slab(t,S,[(.0090,-.0110),(.0052,-.0180),(.0048,-.0260),(.0080,-.0340),(.0142,-.0398),(.0120,-.0425),(.0048,-.0390),(-.0010,-.0300),(-.0026,-.0200),(-.0010,-.0110)],-.0036,.0036,.0012)
    m['trigger']=t
    l=B(); slab(l,G,[(-.0245,.0070),(-.0120,.0088),(-.0098,.0140),(-.0110,.0190),(-.0150,.0196),(-.0235,.0150),(-.0262,.0105)],-.0150,-.0111,.0012,.0003)
    for k in range(6): l.box(K,(-.0151,.0128,.0128+.0019*k),(.0005,.0075,.0007),0)
    m['latch']=l
    return b,m

# ================= speedloader =================
def loader():
    b=B(); r=B()
    b.lathe(D,[(0,-.0062),(.0172,-.0062),(.0188,-.0046),(.0188,.0050),(.0180,.0062),(.0188,.0074),(.0188,.0096),(.0164,.0124),(.0100,.0128),(0,.0128)],(0,0,0),2,48)
    b.lathe(D,[(0,-.0150),(.0050,-.0150),(.0064,-.0136),(.0064,-.0060),(0,-.0060)],(0,0,0),2,24) # centre post between the cases
    b.lathe(G,[(.0062,.0126),(.0066,.0150),(.0090,.0166),(.0096,.0176),(.0096,.0272),(.0086,.0284),(.0040,.0284),(.0036,.0276),(0,.0276)],(0,0,0),2,36)
    for k in range(30): a=k*np.pi/15; b.box(G,(0,0,0),(.0010,.0011,.0092),.0003,M=T((np.cos(a)*.0096,np.sin(a)*.0096,.0224),(0,0,np.degrees(a))))
    b.box(K,(0,0,.02782),(.0062,.0012,.0004),.0001)
    for k in range(6):
        a=np.radians(90-60*k); x,y=CHR*np.cos(a),CHR*np.sin(a)
        b.cyl(K,(x,y,-.0062),.00535,.0004,2,28,.0001)
        r.merge(cartridge357(x,y,0))
    for k in range(48): # fine grip ribs round the body
        a=k*np.pi/24; b.box(D,(0,0,0),(.0007,.0012,.0090),.0003,M=T((np.cos(a)*.0188,np.sin(a)*.0188,-.0004),(0,0,np.degrees(a))))
    b.lathe(K,[(.0187,.0061),(.0184,.0062),(.0187,.0073)],(0,0,0),2,48)
    b.lathe(S,[(.0112,.01275),(.0112,.0131),(.0128,.0130),(.0132,.01245)],(0,0,0),2,32) # witness ring
    return b,r

# ================= build =================
def emit2(name,body,move,mags,iron=None):
    """as arms.emit, but occlusion is sampled a little inside each face, so a buried corner does not streak a whole wall"""
    rest={k:v.prims() for k,v in [(name,body)]+list(move.items())}; ao(rest,inset=.0018); out={name:rest[name]}
    for k,v in list(mags.items())+list(move.items())+([('iron',iron)] if iron else []): out.update(ao({k:v.prims()},inset=.0012))
    write_glb(f'{OUT}/{name}.glb',out); print(name,{k:sum(len(p.idx)//3 for p in v) for k,v in out.items()},sum(len(p.idx)//3 for k,v in out.items() if k!='magbig' for p in v),flush=True)
os.makedirs(OUT,exist_ok=True)
def jload(n):
    p=f'{OUT}/{n}'; return json.load(open(p)) if os.path.exists(p) else {}
P=jload('parts.json'); WP=jload('weapons.json')
if want('mp45'):
    b,m=mp45(); emit2('mp45',b,m,dict(mag=mp45_mag(),magbig=mp45_mag(True),ammo=mp45_ammo()),irons(.0646,.045,-.222))
    P['mp45']=dict(action='blowback',parts=dict(bolt=dict(move=[0,0,.066]),handle=dict(move=[0,0,.070],recip=False,grab=[-.032,.0466,-.192]),
        trigger=dict(pivot=[0,-.030,-.0075],rot=[-14,0,0]),selector=dict(pivot=[0,-.012,.028],rot=[-55,0,0]),release=dict(pivot=[-.0232,.0058,-.040],rot=[6,0,0],grab=[-.026,.013,-.011]),
        magrel=dict(pivot=[0,-.0345,-.063],rot=[15,0,0])),port=[.021,.027,-.083],eject=[2.3,1.4,.6],case='45',lock=True,openbolt=False,
        mag=dict(out=[0,-.17,0],rot=[0,0,0],pivot=[0,-.05,-.091],grab=[0,-.128,-.091],well=[0,-.046,-.091]))
    WP['mp45']=dict(name='MP .45',slot='rifle',model='mp45',sound='mp',mag=25,big=40,mags=7,rpm=600,auto=True,pellets=1,damage=1.05,recoil=.0135,spread_hip=.017,spread_ads=.0036,
        reload=1.8,noise=23,move=1.06,ads_t=7.6,optic=[.0646,-.050],laser=[.0646,-.200],grip=[-.0244,-.185],muzzle=[.027,-.292],supp=['suppmp',.15],
        hip=[.092,-.135,-.17],eye=-.125,hand=[.036,-.060,.118],fore=[-.047,-.062,-.170],hands='smg')
if want('revolver'):
    b,m=revolver(); emit2('revolver',b,m,{})
    P['revolver']=dict(action='revolver',parts=dict(crane=dict(pivot=[-.002,-.012,-.045],rot=[0,0,85]),cyl=dict(pivot=[0,round(CY,4),-.017],rot=[0,0,60]),
        rod=dict(move=[0,0,.024]),hammer=dict(pivot=[0,.006,.026],rot=[36,0,0]),trigger=dict(pivot=[0,-.011,-.004],rot=[-20,0,0]),latch=dict(move=[0,0,-.0035],grab=[-.015,.013,.016])),
        port=[-.029,-.022,.006],eject=[-.25,-.6,.9],case='357',lock=False,openbolt=False,
        mag=dict(out=[0,0,.06],rot=[0,0,0],pivot=[0,round(CY,4),RB],grab=[-.029,-.022,.040],well=[-.029,-.022,RB]))
    WP['revolver']=dict(name='Revolver',slot='pistol',model='revolver',sound='p45',mag=6,big=6,mags=7,rpm=190,auto=False,pellets=1,damage=1.45,recoil=.046,spread_hip=.02,spread_ads=.0028,
        reload=2.7,noise=25,move=1.0,ads_t=6.6,optic=[.0415,-.018],muzzle=[BORE,-.140],supp=['supp9',.135],hip=[.078,-.116,-.225],eye=-.205,hand=[.03,-.045,.115],fore=[-.045,-.085,.09],hands='side')
if want('loader'):
    b,r=loader(); write_glb(f'{OUT}/loader.glb',{**ao({'loader':b.prims()}),**ao({'rounds':r.prims()})}); print('loader',sum(len(p.idx)//3 for x in(b,r) for p in x.prims()))
if want('case_357'):
    c=Gun(); round_cal(c,'357',bullet=False,n=18); write_glb(f'{OUT}/case_357.glb',ao({'case_357':c.prims()}))
json.dump(P,open(f'{OUT}/parts.json','w'),indent=1); json.dump(WP,open(f'{OUT}/weapons.json','w'),indent=1,ensure_ascii=False)
