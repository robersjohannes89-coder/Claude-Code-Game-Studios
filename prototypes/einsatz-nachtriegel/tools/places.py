# PROTOTYPE - NOT FOR PRODUCTION
"""Finds places for switch cabinets, desks and defensive positions in a finished level and writes them into data/maps.json.
usage: places.py <map> [steel door ids, comma separated]. Keys that are already there stay, except with FORCE=1."""
import json,sys,os,math
from collections import deque
K=sys.argv[1]; J=json.load(open('data/maps.json')); M=J[K]; L=json.load(open(f'assets/level/{K}.json')); F=os.environ.get('FORCE')
R={k:v['rect'] for k,v in L['rooms'].items()}; S=[s for s in L['solids'] if s[1]<1.9 and s[4]>.12]
N=tuple(L.get('grid',[104,110]))
def cells(ss,r=.24):
    b=set()
    for s in ss:
        if s[1]>=1.2: continue
        for x in range(math.ceil((s[0]-r+3)/.25),math.floor((s[3]+r+3)/.25)+1):
            for z in range(math.ceil((s[2]-r)/.25),math.floor((s[5]+r)/.25)+1): b.add((x,z))
    return b
def door_cells(d):
    o=set()
    for k in range(-3,4):
        for n in(-.12,.12):
            x,z=(d['s']+k*.25,d['c']+n) if d['axis']=='x' else (d['c']+n,d['s']+k*.25); o.add((round((x+3)/.25),round(z/.25)))
    return o
at=lambda c:(c[0]*.25-3,c[1]*.25); cell=lambda x,z:(round((x+3)/.25),round(z/.25))
def room(x,z):
    for k,r in R.items():
        if r[0]<=x<=r[2] and r[1]<=z<=r[3]: return k
    return 'aussen'
def flood(p,b):
    q=deque([p]); s={p}
    while q:
        c=q.popleft()
        for d in((1,0),(-1,0),(0,1),(0,-1)):
            n=(c[0]+d[0],c[1]+d[1])
            if n not in s and n not in b and 0<=n[0]<N[0] and 0<=n[1]<N[1]: s.add(n); q.append(n)
    return s
B=cells(L['solids'])
def near(c,b):
    if c not in b: return c
    return min((n for n in((c[0]+i,c[1]+j) for i in range(-4,5) for j in range(-4,5)) if n not in b),key=lambda n:abs(n[0]-c[0])+abs(n[1]-c[1]))
ALL=flood(near(cell(*M['starts'][0][:2]),B),B)
def free(x0,z0,x1,z1,y=2.0): return all(not(s[0]<x1 and s[3]>x0 and s[2]<z1 and s[5]>z0 and s[1]<y) for s in S)
def against(w,d,gap,pad,near_door=1.0):
    """places w wide and d deep with the back to a wall and room in front"""
    o=[]
    for k,r in R.items():
        for side in range(4):
            a,b=(r[0],r[2]) if side<2 else (r[1],r[3]); u=a+.6+w/2
            while u<b-.6-w/2:
                t=.13 if (side==0 and r[1]<=0) or (side==2 and r[0]<=0) or side in(1,3) and (r[3] if side==1 else r[2])>=max(q[3 if side==1 else 2] for q in R.values()) else .08
                x,z,yaw,dx,dz=[(u,r[1]+t,0,0,1),(u,r[3]-t,180,0,-1),(r[0]+t,u,90,1,0),(r[2]-t,u,-90,-1,0)][side]
                e=.015; h=w/2+pad
                box=lambda a0,a1:(min(x-dz*0-(h if dx==0 else 0)+dx*a0,x+dx*a1),min(z-(h if dz==0 else 0)+dz*a0,z+dz*a1),max(x+(h if dx==0 else 0)+dx*a0,x+(h if dx==0 else 0)+dx*a1),max(z+(h if dz==0 else 0)+dz*a0,z+(h if dz==0 else 0)+dz*a1))
                wall=free(*box(-.05,-.01)) # nothing behind it means a window or an opening
                fc=cell(x+dx*(d+.55),z+dz*(d+.55)); ok=not wall and free(*box(e,d+gap)) and fc in ALL and not any((q['id'] and math.hypot((q['s'] if q['axis']=='x' else q['c'])-x,(q['c'] if q['axis']=='x' else q['s'])-z)<near_door+w/2) for q in L['doors'])
                back=[s for s in S if s[6]=='wall' and s[0]<=x-dx*.03<=s[3] and s[2]<=z-dz*.03<=s[5] and s[1]<.2 and s[4]>1.9]
                if ok and back: o.append((k,round(x,2),round(z,2),yaw))
                u+=.4
    return o
def spread(l,n,at=lambda p:(p[1],p[2])):
    o=[]
    while l and len(o)<n:
        p=max(l,key=lambda q:min([math.dist(at(q),at(k)) for k in o]+[99-abs(at(q)[0])*.01])-6*sum(k[0]==q[0] for k in o)); o.append(p); l=[q for q in l if q!=p]
    return o
if F or 'walls' not in M: M['walls']=[[x,.9,z,y] for _,x,z,y in spread(against(.62,.22,.7,.05),6)]
if F or 'racks' not in M: M['racks']=[[round(x+.44*(y==90)-.44*(y==-90),2),0,round(z+.44*(y==0)-.44*(y==180),2),y] for _,x,z,y in spread(against(1.45,.8,.75,.05,1.1),6)]
if F or 'holds' not in M:
    l=[]
    for k,r in R.items():
        n=sum(k in(d['a'],d['b']) for d in L['doors']); A=(r[2]-r[0])*(r[3]-r[1])
        if n>=2 and A>16:
            c=min((c for c in ALL if room(*at(c))==k),key=lambda c:math.dist(at(c),((r[0]+r[2])/2,(r[1]+r[3])/2)),default=None)
            if c: l.append((k,*at(c),n))
    M['holds']=[[x,z,L['rooms'][k]['name']] for k,x,z,_ in spread(l,4)]
if len(sys.argv)>2: M['steel']=sys.argv[2].split(',')
if 'steel' in M:
    b=set(B)
    for d in L['doors']:
        if d['id'] in M['steel']: b|=door_cells(d)
    seen=[flood(near(cell(*s[:2]),b),b) for s in M['starts']]; M['steel_rooms']=[k for k in R if not any(room(*at(c))==k for f in seen for c in f if R[k][0]+.4<at(c)[0]<R[k][2]-.4 and R[k][1]+.4<at(c)[1]<R[k][3]-.4)]
    print('starts reach',[len({room(*at(c)) for c in f}-{'aussen'}) for f in seen],'of',len(R))
json.dump(J,open('data/maps.json','w'),ensure_ascii=False)
print(K,{k:M.get(k) for k in('walls','racks','holds','steel','steel_rooms')})
bad=[(n,p) for n in('foes','hostages','starts') for p in M[n] if near(cell(*p[:2]),B) not in ALL]+[(n,p) for n in('objects','floor','walls','racks') for p in M[n] if not any(c in ALL for c in((cell(p[0],p[2])[0]+i,cell(p[0],p[2])[1]+j) for i in range(-6,7) for j in range(-6,7)))]
print('unreachable',bad)
