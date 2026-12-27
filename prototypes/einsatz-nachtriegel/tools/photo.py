# PROTOTYPE - NOT FOR PRODUCTION
"""Photo-scanned surfaces (Poly Haven, CC0) -> assets/textures/<name>_a.jpg (colour) + <name>_n.png (normal.xy, roughness).
usage: photo.py <dir with <asset>_diff|nor_gl|rough|ao.jpg> <textures dir> [names]   Brightness is set to a fixed mean, so tints keep their meaning."""
import sys, os, numpy as np
from PIL import Image, ImageFilter
SRC,OUT=sys.argv[1:3]; ONLY=sys.argv[3:]
CROP={} # part of a scan without seams or joints: left, top, size in shares; its edges are blended so that it repeats
def img(n,k,S,rgb=True):
    if n not in CROP: return full(n,k,S,rgb)
    m,x,y,z=CROP[n]; im=Image.open(f'{SRC}/{m}_{k}.jpg').convert('RGB' if rgb else 'L'); W=im.size[0]; b=S//8; a=np.asarray(im.crop((int(x*W),int(y*W),int((x+z)*W),int((y+z)*W))).resize((S+b,S+b),Image.LANCZOS)).astype(float)/255
    t=np.linspace(0,1,b); t=t*t*(3-2*t)
    for ax in(0,1):
        a=np.moveaxis(a,ax,0); q=t.reshape(-1,*[1]*(a.ndim-1)); h=a[:S].copy(); h[:b]=a[:b]*q+a[S:]*(1-q); a=np.moveaxis(h,0,ax)
    return a
def full(n,k,S,rgb=True): return np.asarray(Image.open(f'{SRC}/{n}_{k}.jpg').convert('RGB' if rgb else 'L').resize((S,S),Image.LANCZOS)).astype(float)/255
CROP.update(gcoat=('blue_metal_plate2k',.02,.40,.25),gbare=('metal_plate_022k',.405,.44,.155),grub=('rubber_tiles2k',.05,.30,.20))
def wblur(a,r): # wrapped blur
    S=a.shape[0]; f=np.fft.fftfreq(S); g=np.exp(-2*(np.pi*r)**2*(f[:,None]**2+f[None]**2)); return np.stack([np.fft.ifft2(np.fft.fft2(a[...,k])*g).real for k in range(a.shape[-1])],-1)
L=lambda a:(a*[.3,.6,.1]).sum(-1,keepdims=True)
#      name: source, linear mean, saturation kept, contrast, evened out (0..1), roughness x + , normal strength, rot90, size
T={
 'plaster':('painted_plaster_wall',(.546,.498,.423),.0,1.25,.45,1.0,.0,1.0,0,1024),
 'concrete':('concrete_floor_worn_001',(.215,.211,.196),.2,1.7,.3,1.0,.0,1.0,0,1024),
 'concwall':('concrete_wall_008',(.235,.232,.215),.35,1.2,.3,1.0,.0,1.0,0,1024),
 'brick':('factory_brick',(.150,.072,.050),.9,1.1,.2,1.0,.0,1.0,0,1024),
 'parquet':('herringbone_parquet',(.165,.080,.034),1.05,1.15,.3,.9,.0,1.0,0,1024),
 'wood':('walnut_veneer',(.080,.036,.017),1.2,1.5,.5,1.0,.0,1.0,0,1024),
 'planks':('weathered_planks',(.085,.062,.046),1.0,1.1,.2,1.0,.0,1.0,0,1024),
 'ply':('plywood',(.260,.155,.075),.9,1.1,.3,1.0,.0,1.0,0,1024),
 'card':('beige_wall_001',(.311,.222,.140),1.0,2.0,.3,1.2,.0,1.0,0,512),
 'carpet':('dirty_carpet',(.304,.304,.304),.0,.55,.85,1.0,.1,1.0,0,1024),
 'fabric':('rough_linen',(.311,.311,.311),.0,1.6,.6,1.0,.0,1.3,0,1024),
 'sleeve':('hessian_380',(.313,.313,.313),.0,1.0,.8,1.0,.05,1.2,0,1024),
 'leather':('leather_white',(.282,.282,.282),.0,1.8,.5,1.0,-.05,1.3,0,1024),
 'counter':('granite_tile_03',(.240,.232,.220),.5,1.3,.2,.55,.0,.5,0,1024),
 'tile':('large_grey_tiles',(.250,.245,.232),.45,.85,.35,.8,.0,.8,0,1024),
 'marble':('floor_tiles_06',(.270,.250,.225),.35,1.35,.1,.45,-.02,.45,0,1024),
 'walltile':('long_white_tiles',(.520,.530,.500),.35,1.0,.3,.8,.0,1.0,0,1024),
 'terrazzo':('terrazzo_tiles',(.321,.320,.298),.12,1.2,.2,1.0,.0,.6,0,1024),
 'lino':('linoleum_brown',(.550,.535,.500),.0,1.6,.4,1.0,.0,.8,0,512),
 'ground':('forrest_ground_01',(.046,.044,.022),.8,1.1,.4,1.0,.0,1.0,0,1024),
 'mud':('grass_path_2',(.085,.074,.052),.9,1.1,.3,1.0,.0,1.0,0,1024),
 'gravel':('gravel_floor_02',(.215,.205,.190),.6,1.0,.2,1.0,.0,1.0,0,1024),
 'asphalt':('asphalt_02',(.190,.190,.190),.3,1.1,.2,1.0,.0,1.0,0,1024),
 'rust':('rust_coarse_01',(.130,.050,.022),1.0,1.0,.3,1.0,.0,1.0,0,1024),
 'sheet':('green_metal_rust',(.309,.309,.309),.25,1.0,.2,1.0,.0,1.0,0,1024),
 'bark':('pine_bark',(.075,.052,.038),.6,1.1,.3,1.0,.0,1.0,0,1024),
 'rock':('rock_face_03',(.180,.150,.120),.6,1.1,.4,1.0,.0,1.1,0,1024),
 'stone':('stone_wall',(.200,.175,.140),.7,1.0,.2,1.0,.0,1.0,0,1024),
 'roof':('clay_roof_tiles',(.120,.055,.034),.75,.9,.3,1.0,.0,1.0,2,1024),
 'hay':('thatch_roof_angled',(.150,.118,.062),.0,1.0,.4,1.0,.0,1.0,0,1024),
 # weapons: phosphated steel, bare worn steel, grained plastic, rubber, oiled walnut
 'gunmetal':('gcoat',(.310,.310,.310),.0,1.5,.55,1.35,.05,1.0,0,1024),
 'gunsteel':('gbare',(.310,.310,.305),.12,1.0,.6,.8,.0,.8,0,1024),
 'gunpoly':('rubberized_track',(.310,.310,.310),.0,1.6,.8,.72,.0,1.5,0,1024),
 'gunrubber':('grub',(.310,.310,.310),.0,1.4,.6,1.0,.05,1.0,0,512),
 'walnut':('smoked_walnut_veneer2k',(.150,.066,.028),1.1,1.25,.3,.75,.0,1.0,0,1024),
 'bare':('white_plaster_02',(.270,.255,.225),.5,1.2,.3,1.0,.05,1.0,0,1024),
}
def conv(name):
    s,mean,sat,con,ev,rk,ra,ns,rot,S=T[name]; a=img(s,'diff',S)**2.2
    if os.path.exists(f'{SRC}/{s}_ao.jpg') and s not in CROP and os.path.exists(f'{SRC}/{s}_ao.jpg'): a=a*(.35+.65*img(s,'ao',S))
    if ev: b=wblur(a,S/10); a=a*(a.mean((0,1))/np.maximum(b,1e-3))**ev
    l=L(a); m=np.array(mean); lm=L(a.mean((0,1)))[0]; hue=(a/np.maximum(l,1e-4))/(a.mean((0,1))/lm) # colour next to the average colour of the scan
    v=(l/lm); v=np.where(v>0,v,1e-4)**con; v/=v.mean(); a=m*v*(1+(hue-1)*sat); a*=m/np.maximum(a.mean((0,1)),1e-4)
    n=img(s,'nor_gl',S)*2-1; n[...,:2]*=ns; n/=np.linalg.norm(n,axis=-1,keepdims=True); r=np.clip(img(s,'rough',S,False)*rk+ra,.05,1)
    if name=='carpet': r[:]=.97
    if rot: a=np.rot90(a,rot); r=np.rot90(r,rot); n=np.rot90(n,rot); n=n*[-1,-1,1] if rot==2 else n
    Image.fromarray((np.clip(a,0,1)**(1/2.2)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_a.jpg',quality=93)
    Image.fromarray((np.clip(np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,r],-1),0,1)*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_n.png')
def eq(a): o=np.argsort(np.argsort(a.reshape(-1),kind='stable'),kind='stable'); return (o/(a.size-1)).reshape(a.shape)
def masks():
    """R chips and rust islands, G scratches and fine wear, B stains. Every value is as common as any other: a threshold is a share of the area."""
    S=1024; r=img('rusty_metal_02','diff',S); sat=(r.max(-1)-r.min(-1)); sat=wblur(sat[...,None],1.2)[...,0]
    c=img('concrete_floor_worn_001','diff',S).mean(-1); hi=c-wblur(c[...,None],14)[...,0]; hi=wblur(hi[...,None],.7)[...,0]
    w=img('white_plaster_02','diff',S).mean(-1)*.7+img('rust_coarse_01','diff',S).mean(-1)*.3; w=wblur(w[...,None],2.5)[...,0]
    Image.fromarray((np.stack([eq(sat),eq(hi),1-eq(w)],-1)*255).astype(np.uint8)).save(f'{OUT}/layers_m.png')
def rug():
    a=np.asarray(Image.open(f'{sys.argv[2]}/../../tools/rug_base.jpg').convert('RGB')).astype(float)/255; w=img('dirty_carpet','diff',512).mean(-1); w=w-wblur(w[...,None],20)[...,0]; w=np.tile(w/w.std(),(2,2)); a=a*np.clip(1+.16*w[...,None],.3,1.7)
    n=np.tile(img('dirty_carpet','nor_gl',512),(2,2,1)); Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{OUT}/rug_a.jpg',quality=92); Image.fromarray((np.stack([n[...,0],n[...,1],np.full(n.shape[:2],.97)],-1)*255).astype(np.uint8)).save(f'{OUT}/rug_n.png')
for k in T:
    if not ONLY or k in ONLY: conv(k)
if not ONLY or 'layers' in ONLY: masks()
if not ONLY or 'rug' in ONLY: rug()
