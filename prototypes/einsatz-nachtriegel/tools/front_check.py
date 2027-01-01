# PROTOTYPE - NOT FOR PRODUCTION
"""Checks the map "front". usage: check.py <folder with front.json, front_gold.json, front_inst.json, *.glb> <maps_entry.json>"""
import sys, os, json, base64, struct, glob, numpy as np
from scipy import ndimage
class Karte:
    def __init__(s,d):
        s.d=d; s.J=J=json.load(open(d+'/front.json')); H=J['height']; s.x0,s.z0,s.nx,s.nz=H['x0'],H['z0'],H['nx'],H['nz']; s.H=np.frombuffer(base64.b64decode(H['h64']),'<f4').reshape(s.nz,s.nx).astype(float); s.gw,s.gh=J['grid']; s.B=np.zeros((s.gw,s.gh),bool)
        for x,z,w,h in J['blocked']: s.B[x:x+w,z:z+h]=True
        S=[q for q in J['solids'] if q[6]!='glass']; s.S=np.array([q[:6] for q in S],float); s.lo,s.hi=s.S[:,:3],s.S[:,3:]
    def h(s,x,z): x=np.clip(np.asarray(x,float)-s.x0,0,s.nx-1.001); z=np.clip(np.asarray(z,float)-s.z0,0,s.nz-1.001); i=x.astype(int); j=z.astype(int); f=x-i; g=z-j; H=s.H; return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
    def steil(s,x,z): return np.hypot(s.h(x+.4,z)-s.h(x-.4,z),s.h(x,z+.4)-s.h(x,z-.4))
    def cell(s,x,z): return int(round((x+3)*4)),int(round(z*4))
    def frei(s,x,z): i,j=s.cell(x,z); return 0<=i<s.gw and 0<=j<s.gh and not s.B[i,j]
    def feld(s,x,z): # cells one can walk to from here (no cutting corners)
        L,_=ndimage.label(~s.B); return L==L[s.cell(x,z)] if s.frei(x,z) else np.zeros_like(s.B)
    def sicht(s,a,Q,own=.0):
        """from eye a to points Q (n,3): free of walls, soft cover and ground"""
        a=np.asarray(a,float); Q=np.atleast_2d(np.asarray(Q,float)); out=np.ones(len(Q),bool); m=np.minimum(a,Q.min(0)),np.maximum(a,Q.max(0)); k=((s.lo<=m[1])&(s.hi>=m[0])).all(1); lo,hi=s.lo[k],s.hi[k]
        for i,q in enumerate(Q):
            d=q-a; L=np.linalg.norm(d); dd=np.where(np.abs(d)<1e-9,1e-9,d); t1=(lo-a)/dd; t2=(hi-a)/dd; t0=np.minimum(t1,t2).max(1); t3=np.maximum(t1,t2).min(1)
            if ((t0<=t3)&(t3>0)&(t0<1)).any(): out[i]=False; continue
            t=np.linspace(0,1,max(3,int(L/.4))); p=a+d*t[:,None]; out[i]=(p[:,1]>s.h(p[:,0],p[:,2])-.005).all()
        return out
def glb(p):
    f=open(p,'rb').read(); n=struct.unpack('<I',f[12:16])[0]; return json.loads(f[20:20+n])
def tris(p): J=glb(p); return sum(J['accessors'][q['indices']]['count']//3 for m in J['meshes'] for q in m['primitives'])
yawd=lambda y:np.array([-np.sin(np.radians(y)),0,-np.cos(np.radians(y))])
def main(d,e):
    K=Karte(d); M=json.load(open(e)); bad=[]; say=lambda ok,t:(print(('ok   ' if ok else 'BAD  ')+t),bad.append(t) if not ok else 0)
    say(len(K.J['solids'])<4300,f"solids {len(K.J['solids'])}, blocked {len(K.J['blocked'])}, doors {len(K.J['doors'])}, rooms {len(K.J['rooms'])}"); ST=M['starts']; R=K.feld(*ST[0][:2]); say(all(K.frei(*q[:2]) and R[K.cell(*q[:2])] for q in ST),'starts on one walking field')
    foes=[]; nf=lambda q:bool(K.frei(*q) and R[K.cell(*q)])
    for s in M['sectors']:
        w=lambda L:[q for q in L if not nf(q[:2])]; n=len(s['foes']); b=w(s['foes']); say(not b and 16<=n<=24,f"{s['id']}: {n} foes, off the field {b}"); P=np.array([q[:2] for q in s['foes']]); dd=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1))+np.eye(n)*9; say(dd.min()>=1.2,f"{s['id']}: nearest two {dd.min():.2f} m"); b=w(s['in']); say(not b and 3<=len(s['in'])<=4,f"{s['id']}: in {b}"); b=[q for r in s['routes'] for q in r if not nf(q[:2])]; say(not b,f"{s['id']}: {len(s['routes'])} routes {b}"); b=w(s['mg']); say(not b,f"{s['id']}: {len(s['mg'])} mg {b}")
        x,z,r=s['hold']; g=[(x+a,z+b) for a in np.arange(-3,3.1,.5) for b in np.arange(-3,3.1,.5) if nf((x+a,z+b))]; say(len(g)>20,f"{s['id']}: hold place reachable ({len(g)} spots near the middle)"); foes+=s['foes']
        for p in s['perch']:
            e=np.array([p[0],p[1]+1.62,p[2]]); dr=yawd(p[3]); c=np.cross(dr,[0,1,0]); Q=[]; 
            for a in np.linspace(-32,32,17):
                v=dr*np.cos(np.radians(a))+c*np.sin(np.radians(a))
                for L in (18,30,45,60,80) if e[1]-K.h(p[0],p[2])>8 else (18,30,45): q=e+v*L; Q.append([q[0],float(K.h(q[0],q[2]))+1.3,q[2]])
            f=K.sicht(e,np.array(Q)).mean(); say(f>(.12 if s['id']=='wald' else .25),f"{s['id']}: perch {p} sees {f*100:.0f} % of what lies before it")
    MG=[]
    for s in M['sectors']:
        for x,z,y,arc in s['mg']:
            e=np.array([x,K.h(x,z)+1.5,z]); A=np.linspace(-arc/2,arc/2,45); L=40. if s['id']=='graben' else 22.; v=[yawd(y+a) for a in A]; f=K.sicht(e,np.array([[*(e+q*L)[[0]],float(K.h((e+q*L)[0],(e+q*L)[2]))+1.2,(e+q*L)[2]] for q in v])).mean()
            if s['id']=='graben': MG.append(e); say(f>=.6,f"nest {x:.1f} {z:.1f}: sees {f*100:.0f} % of its arc at 40 m")
            else: say(f>=.3,f"{s['id']}: mg {x:.1f} {z:.1f} sees {f*100:.0f} % of its arc at {L:.0f} m")
    # trench
    fl=[(x,z) for x in np.arange(6,189,.5) for z in np.arange(143,157,.5) if abs(K.h(x,z)+1.25)<.01 and nf((x,z))]; say(len(fl)>600,f'trench: {len(fl)} floor spots of half a metre, all 1.25 deep'); n=up=dn=0; st=0
    for x,z in fl[::5]:
        if z<150: continue
        zz=np.arange(z,z+4,.1); h=K.h(np.full(len(zz),x),zz); k=np.argmax(h>-.02)
        if not k or K.steil(x,zz[max(k-4,0)])<.5: continue
        n+=1; q=np.array([[x,float(K.h(x,z+25))+1.2,z+25]]); up+=bool(K.sicht([x,-1.25+1.62,z],[[x,.2,zz[k]+1]])[0]); dn+=bool(K.sicht([x,-1.25+1.12,zz[max(k-10,0)]],q)[0])
        m=max(K.steil(np.full(len(zz),x),zz)); st+=m>.76
    say(n>20 and up/n>.8 and dn<=n*.05,f'trench: {n} spots, a standing man looks out at {up/n*100:.0f} %, a crouching one at the wall is seen from 25 m at {dn}'); say(st==n,f'trench wall too steep to walk at {st} of {n}')
    say(nf((120,139)) and sum(nf((x,146)) for x in range(5,190))>3,'the way back to the town and ramps are on the field')
    # seen from the start
    b=0
    for q in ST:
        a=[q[0],float(K.h(q[0],q[1]))+1.62,q[1]]; T=[[f[0],float(K.h(f[0],f[1]))+1.5,f[1]] for f in foes]+[[p[0],p[1]+1.5,p[2]] for s in M['sectors'] for p in s['perch'] if np.hypot(p[0]-q[0],p[2]-q[1])<170]; b+=int(K.sicht(a,T).sum())
    say(b==0,f'foes (and perches nearer than 170 m) that see a start: {b}')
    for nme,L in M['approach'].items():
        P=[]; 
        for a,b_ in zip(L,L[1:]): n=max(2,int(np.hypot(b_[0]-a[0],b_[1]-a[1])/.5)); P+=[[a[0]+(b_[0]-a[0])*t,a[1]+(b_[1]-a[1])*t] for t in np.linspace(0,1,n,endpoint=False)]
        P=np.array(P); Q=np.c_[P[:,0],K.h(P[:,0],P[:,1])+1.12,P[:,1]]; s=np.zeros(len(Q),bool); 
        for m in MG: s|=K.sicht(m,Q)
        say((~s).mean()>.75 and all(nf(p) for p in P),f"approach {nme}: {(~s).mean()*100:.0f} % out of sight of every nest, walkable {np.mean([nf(p) for p in P])*100:.0f} %")
    # floating and buried
    S=K.J['solids']; A=np.array([q[:6] for q in S],float); cx,cz=(A[:,0]+A[:,3])/2,(A[:,2]+A[:,5])/2; g=K.h(cx,cz); bur=np.where((A[:,4]<g-.05)&(cx>-3)&(cx<197)&(cz>0)&(cz<320))[0]; say(len(bur)<12,f'buried solids {len(bur)} {[S[i][:6] for i in bur[:3]]}'); fl=[]
    for i in np.where(A[:,1]>g+.35)[0]:
        t=(A[:,0]<=A[i,3]+.35)&(A[:,3]>=A[i,0]-.35)&(A[:,2]<=A[i,5]+.35)&(A[:,5]>=A[i,2]-.35)&(A[:,1]<A[i,1]+.01)&(A[:,4]>=A[i,1]-.45); t[i]=False
        if not t.any(): fl.append(S[i])
    say(len(fl)<12,f'floating solids {len(fl)} {fl[:4]}')
    # sizes
    F=sorted(glob.glob(d+'/front*')); sz={os.path.basename(f):os.path.getsize(f) for f in F if not f.endswith('.import')}; tot=sum(sz.values()); say(max(sz.values())<60e6 and sz['front.glb']<=45e6*1.05 and tot<75e6,f"front.glb {sz['front.glb']/1e6:.1f} MB, all level files {tot/1e6:.1f} MB")
    # triangles in view: everything within its range, in a cone of 80 degrees
    I=json.load(open(d+'/front_inst.json')); T={k:(tris(f"{d}/{v['glb']}"),tris(f"{d}/{v['low']}") if v['low'] else 0,v) for k,v in I['kinds'].items()}; IT={k:np.frombuffer(base64.b64decode(v),'<f4').reshape(-1,9) for k,v in I['items'].items()}; G=glb(d+'/front.glb'); N=[]
    for G,m in[(G,m) for G in(G,glb(d+'/front_weit.glb')) for m in G['meshes']]: a=[G['accessors'][q['attributes']['POSITION']] for q in m['primitives']]; N.append((np.min([q['min'] for q in a],0),np.max([q['max'] for q in a],0),sum(G['accessors'][q['indices']]['count']//3 for q in m['primitives']),len(m['primitives']),m['name']))
    print('front.glb and front_weit.glb: triangles',sum(q[2] for q in N),'nodes',len(N),'surfaces',sum(q[3] for q in N)); worst=0
    for nme,x,z in(('start',97,312),('wood',70,270),('outpost',104,246),('edge',97,206),('field',90,184),('trench',98,154),('outskirts',97,134),('street',97,108),('street 2',97,66),('square',97,52),('town hall',97,26),('church',146,46)):
        for y in range(0,360,45):
            dr=yawd(y)[[0,2]]; t=c=0; see=lambda X,Z,r:((X-x)*dr[0]+(Z-z)*dr[1])>np.cos(np.radians(43))*np.hypot(X-x,Z-z)-r
            for a,b_,n_,s_,nn in N:
                X,Z=np.clip(x,a[0],b_[0]),np.clip(z,a[2],b_[2]); q=np.hypot(X-x,Z-z)
                kl=nn[:6]; q=np.hypot((a[0]+b_[0])/2-x,(a[2]+b_[2])/2-z)
                if kl=='feld_f' and q>44 or kl=='feld_g' and q>62 or nn in K.J['rooms'] and q>64 or nn.startswith('weit_') and (q<=62 or q>215): continue
                if see(X,Z,2) or see((a[0]+b_[0])/2,(a[2]+b_[2])/2,np.hypot(b_[0]-a[0],b_[2]-a[2])/2): t+=n_; c+=s_
            for k,(f,l,v) in T.items():
                q=IT[k]; ti=v.get('tile',25); X,Z=(np.floor(q[:,0]/ti)+.5)*ti,(np.floor(q[:,2]/ti)+.5)*ti; D=np.hypot(X-x,Z-z); vis=see(X,Z,ti*.7); nr=vis&(D<v['near']+ti*.5 if l else D<v['far']+ti*.5); fr=vis&~nr&(D<v['far']+ti*.5) if l else nr&False; t+=nr.sum()*f+fr.sum()*l; c+=len(set(zip(X[nr],Z[nr])))+len(set(zip(X[fr],Z[fr])))
            if y==0 or t>worst: print(f'   {nme} yaw {y}: {t/1e3:.0f}k triangles, {c} draws before hidden things are left out')
            worst=max(worst,t)
    say(worst<900e3,f'most triangles in one view {worst/1e3:.0f}k'); print('\n%d things are wrong'%len(bad)); return bad
if __name__=='__main__': sys.exit(1 if main(sys.argv[1],sys.argv[2]) else 0)
