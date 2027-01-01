# PROTOTYPE - NOT FOR PRODUCTION
"""Places for people on the map "front". usage: front_entry.py <level folder> <front_plan.json> <maps_entry.json>"""
import sys, os, json, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..'); sys.path.insert(0,os.environ.get('CHECK','.')); from check import *
K=Karte(sys.argv[1]); P=json.load(open(sys.argv[2])); R=K.feld(*P['start'][1]); r=np.random.RandomState(4); ok=lambda x,z:bool(K.frei(x,z) and R[K.cell(x,z)]); weit=ndimage.binary_erosion(R,iterations=2)
def snap(x,z,rad=4.,m=R):
    i,j=K.cell(x,z); n=int(rad*4); I,J=np.meshgrid(np.arange(max(0,i-n),min(K.gw,i+n+1)),np.arange(max(0,j-n),min(K.gh,j+n+1)),indexing='ij'); d=np.hypot(I-i,J-j)+(~m[I,J])*1e6; k=d.argmin(); assert d.reshape(-1)[k]<1e6,(x,z); return [round(float(I.reshape(-1)[k]*.25-3),2),round(float(J.reshape(-1)[k]*.25),2)]
HI=[[p[0],p[1]+1.5,p[2]] for p in P['perch'] if p[2]>200]
def start(x,z): # not under the eyes of the raised hides
    for a,b in sorted([(a,b) for a in np.arange(-9,9.1,.75) for b in np.arange(-8,4.1,.75)],key=lambda q:np.hypot(*q)):
        X,Z=x+a,z+b
        if 301<Z<317 and ok(X,Z) and weit[K.cell(X,Z)] and not any(K.sicht(h,[[X+u,float(K.h(X+u,Z))+1.62,Z]])[0] for h in HI for u in(-.5,0,.5)): return [round(X*4)/4,round(Z*4)/4,0]
    raise SystemExit('no start')
ST=[start(x,z) for x,z in P['start']]; eye=[[x,float(K.h(x,z))+1.62,z] for x,z,_ in ST]
room=lambda x,z:next((k for k,v in K.J['rooms'].items() if v['rect'][0]<x<v['rect'][2] and v['rect'][1]<z<v['rect'][3]),None)
def deckung(x,z,y=180): # something low before him, and a free look over it
    g=float(K.h(x,z)); d=yawd(y); a=[x,g+.75,z]; b=[x,g+1.62,z]; return not K.sicht(a,[[x+d[0]*1.6,g+.5,z+d[2]*1.6]])[0], K.sicht(b,[[x+d[0]*q+c,float(K.h(x+d[0]*q+c,z+d[2]*q))+1.3,z+d[2]*q] for q in(9.,16.) for c in(-4,0,4)]).mean()
ALL=[]
def setze(n,x0,z0,x1,z1,inside=None,gap=3.,near=None,cov=True):
    out=[]; k=0
    while len(out)<n and k<9000:
        k+=1; x,z=snap(r.uniform(x0,x1),r.uniform(z0,z1),.3) if False else (round(r.uniform(x0,x1)*4)/4,round(r.uniform(z0,z1)*4)/4)
        if not ok(x,z) or not weit[K.cell(x,z)] and k<3000: continue
        q=room(x,z)
        if inside is not None and (q is not None)!=inside or q and 'flur' in q: continue
        if near and np.hypot(x-near[0],z-near[1])>near[2]: continue
        if any(np.hypot(x-a[0],z-a[1])<gap for a in ALL): continue
        if any(np.hypot(x-a[0],z-a[1])<1.2 for a in MGA): continue
        low,see=deckung(x,z)
        if cov and not(low and see>.3) and k<6000: continue
        if not cov and see<.12 and k<6000 and not inside: continue
        if any(K.sicht(e,[[x,float(K.h(x,z))+1.5,z]])[0] for e in eye): continue
        out.append([x,z,180]); ALL.append(out[-1])
    if len(out)<n: print('only',len(out),'of',n,(x0,z0,x1,z1))
    return out
hx,hz=P['sect'][0][3][:2]; MG=[[*snap(97.5,243.6,2.5),180,110],[*snap(109.2,241.8,2.5),180,110]]; NE=[[*snap(x,z,1.0),y,a] for x,z,y,a in P['nest']]; MT=[[*snap(x,z,1.5),y,a] for x,z,y,a in P['mgt']]; MGA=MG+NE+MT
foe={}; foe['wald']=setze(7,90,222,118,247,None,2.5)+setze(5,20,236,90,290)+setze(5,118,236,180,290)+setze(4,40,212,160,232,None,4)
g=[]
for a,b,zc in P['bays']:
    for x in np.linspace(a+2.4,b-2.4,2):
        for _ in range(12):
            X,Z=snap(x+r.uniform(-2,2),zc+.75,1.5)
            if not any(K.sicht(e,[[X,float(K.h(X,Z))+1.55,Z]])[0] for e in eye): break
        x,z=X,Z; g+=[[x,z,180]] if all(np.hypot(x-q[0],z-q[1])>1.4 for q in g+MGA) else []
foe['graben']=g[:24] if len(g)<=24 else [g[i] for i in np.linspace(0,len(g)-1,23).astype(int)]; ALL+=foe['graben']
foe['rand']=setze(4,62,114,76,126,True,2)+setze(4,114,114,128,126,True,2)+setze(3,22,113,36,124,True,2)+setze(3,160,114,174,125,True,2)+setze(6,76,112,118,139,False)+setze(2,20,128,60,138,False)+setze(2,130,112,175,138,False)
foe['strasse']=setze(4,75,86,89,100,True,2)+setze(4,105,86,119,100,True,2)+setze(3,76,68,89,80,True,2)+setze(3,105,68,118,81,True,2)+setze(6,88,60,106,108,False)+setze(2,30,60,70,108,False)+setze(2,125,60,170,108,False)
foe['markt']=setze(7,84,6,112,24,True,2.2)+setze(3,56,32,70,46,True,2)+setze(3,124,43,138,57,True,2)+setze(8,70,25,124,58,False)+setze(3,130,24,146,42,False,2.5)
L=P['perch']; per={'wald':[p for p in L if p[2]>205],'rand':[p for p in L if 110<p[2]<205],'strasse':[p for p in L if 60<p[2]<=110],'markt':[p for p in L if p[2]<=60],'graben':[]}
def hinten(C,view,n=4,hh=1.5):
    V=[[x,float(K.h(x,z))+1.62,z] for x,z in view]; out=[]
    for x,z in C:
        for d in sorted([(a,b) for a in np.arange(-9,9.1,1.5) for b in np.arange(-5,5.1,1.)],key=lambda q:np.hypot(*q)):
            X,Z=x+d[0],z+d[1]
            if ok(X,Z) and weit[K.cell(X,Z)] and not any(K.sicht(v,[[X,float(K.h(X,Z))+hh,Z]])[0] for v in V) and all(np.hypot(X-o[0],Z-o[1])>3 for o in out): out.append([round(X*4)/4,round(Z*4)/4]); break
        if len(out)==n: break
    return out
ein={'wald':hinten(((60,216),(100,209),(142,214),(176,222),(20,218)),((97,262),(60,262),(140,262),(103,238))),'graben':hinten(((119.5,144.5),(108,145),(69,127.5),(121,128),(29.5,128.5),(166,129)),((97,190),(60,190),(140,190),(97,206)),hh=1.0),'rand':hinten(((97,104),(66,105),(128,105),(40,105),(150,104)),((97,140),(70,140),(125,140),(97,128))),'strasse':hinten(((97,55),(70,61),(126,61),(46,62),(150,62)),((97,110),(97,100),(97,90))),'markt':hinten(((120,4.6),(50,12),(150,10),(80,10),(127,22)),((97,58),(97,48),(80,50),(112,50)))}
W=P['weg']; F_=P['pfad']; way=lambda pts:[[*snap(x,z,4,weit),w] for x,z,w in pts]
rou={'wald':[way([(103,246,5),(92,243,0),(76,251,3),(64,265,6),(70,250,0),(88,238,4)]),way([(60,268,6),(66,278,0),(80,287,5),(92,298,3),(82,286,0),(66,276,2)]),way([(150,240,4),(157,259,0),(152,282,7),(161,292,2),(153,272,0)]),way([(118,240,3),(134,246,5),(146,238,0),(130,228,4),(116,234,0)]),way([(22,240,5),(40,252,3),(48,240,0),(36,228,4)])],'graben':[way([(30,149,4),(65,154,2),(94,154,5),(65,154,0)]),way([(114,144,3),(120,154,4),(160,149,5),(120,154,0)])],'rand':[way([(50,130,4),(80,128.6,0),(97,122,5),(80,108,3),(56,106,0)])],'strasse':[way([(97,104,3),(97,80,0),(97,66,5),(72,63,2)])],'markt':[way([(80,50,4),(112,52,0),(116,34,5),(84,30,2)])]}
S=[]
for id_,name,line,hold in P['sect']: S.append({'id':id_,'name':name,'line':line,'hold':hold,'foes':foe[id_],'mg':{'wald':MG,'graben':NE,'rand':MT[:3],'strasse':MT[3:6],'markt':MT[6:]}[id_],'perch':per[id_],'in':ein[id_],'routes':rou[id_]})
def bahn(p,z0,z1): return [q for q in p if z0<=q[1]<=z1]
json.dump({'starts':ST,'sectors':S,'targets':[{'type':t,'pos':list(p),'sector':s} for t,p,s in P['ziele']],'command':snap(*P['command'],2),'flag':P['flag'],'approach':{'west ditch':bahn(P['graben_w'],160,206),'east lane':bahn(P['hohlweg'],160,206)}},open(sys.argv[3],'w'),indent=1,ensure_ascii=False)
