# PROTOTYPE - NOT FOR PRODUCTION
"""<gun>.glb -> <gun>_w.glb: all moving parts in one piece, for people and for guns lying about. usage: fuse.py <models dir> <gun>..."""
import sys, json, struct, numpy as np
from glb import Prim, write_glb
T={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def read(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); bin_=b[28+n:]
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; x=np.frombuffer(bin_,T[a['componentType']],a['count']*N[a['type']],v['byteOffset']+a.get('byteOffset',0)).reshape(-1,N[a['type']])
        return x/65535. if a.get('normalized') else x
    out={}
    for nd in j['nodes']:
        if 'mesh' in nd: out[nd['name']]=[(j['materials'][q['material']]['name'],{k:acc(v) for k,v in q['attributes'].items()},acc(q['indices']).reshape(-1)) for q in j['meshes'][nd['mesh']]['primitives']]
    return out
if __name__=='__main__':
    d=sys.argv[1]
    for g in sys.argv[2:]:
        body={}; iron=[]; src=read(f'{d}/{g}.glb')
        for name,ps in src.items():
            if name=='magbig': continue
            for m,a,i in ps:
                if name=='iron': iron.append(Prim(m,a['POSITION'],i,a['NORMAL'],a['TEXCOORD_0'],col=a.get('COLOR_0'))); continue
                L=body.setdefault(m,[[],[],[],[],[],0]); L[0].append(a['POSITION']);L[1].append(a['NORMAL']);L[2].append(a['TEXCOORD_0']);L[3].append(a.get('COLOR_0',np.ones((len(a['POSITION']),4)))[:,:3]);L[4].append(i+L[5]);L[5]+=len(a['POSITION'])
        out={'gun':[Prim(m,np.concatenate(L[0]),np.concatenate(L[4]),np.concatenate(L[1]),np.concatenate(L[2]),col=np.concatenate(L[3])) for m,L in body.items()]}
        if iron: out['iron']=iron
        write_glb(f'{d}/{g}_w.glb',out); print(g,sum(len(p.idx)//3 for p in out['gun']),'tris')
