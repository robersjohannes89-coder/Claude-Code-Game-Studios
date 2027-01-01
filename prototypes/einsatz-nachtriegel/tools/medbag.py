# PROTOTYPE - NOT FOR PRODUCTION
"""The medic's bag -> models/prop_medbag.glb, same builders and materials by name as tools/warprops.py (new: gun_medcloth, gun_web, gun_medwhite, gun_medgreen).
usage: medbag.py <out assets dir>
Origin: centre of the back panel (the side that lies on the back); the bag stands out to +Z, up is +Y. 0.40 x 0.45 x 0.20 m.
The cross is GREEN on white, never red on white (protected emblem)."""
import sys, os, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
sys.path.insert(0, HERE)
w = open(f'{HERE}/warprops.py').read(); argv = sys.argv; sys.argv = ['warprops.py', OUT]
exec(w[:w.index('def designator(')])
exec(w[w.index('def tubev('):w.index('def radio(')])
m = open(f'{HERE}/models.py').read(); exec(m[m.index('def loft('):m.index('def screw(')])
sys.argv = argv
C, WEB, WH, GR, BK = 'gun_medcloth', 'gun_web', 'gun_medwhite', 'gun_medgreen', 'gun_poly'


def strip(b, mat, path, width, t, k=3, x=0.):
    """a flat band of cloth along a line in (y, z), rounded edges; outside = away from the bag's middle"""
    p = smooth_line(np.array([(y, z) for y, z in path], float), k); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([d[:, 1], -d[:, 0]], 1); mid = np.array([0, .085])
    if ((p - mid) * n).sum() < 0: n = -n
    sec = [(-width / 2, 0), (-width / 2, t * .65), (-width / 2 + t * .6, t), (0, t * 1.1), (width / 2 - t * .6, t), (width / 2, t * .65), (width / 2, 0), (0, -.001), (-width / 2, 0)]
    V = np.array([[x + a, p[i, 0] + n[i, 0] * h, p[i, 1] + n[i, 1] * h] for i in range(len(p)) for a, h in sec]); s = len(sec); I = []
    for i in range(len(p) - 1):
        for j in range(s - 1): q = i * s + j; I += [q, q + s, q + s + 1, q, q + s + 1, q + 1]
    for i, flip in ((0, 0), (len(p) - 1, 1)):
        for j in range(1, s - 2): tri = [i * s, i * s + j, i * s + j + 1]; I += tri[::-1] if flip else tri
    I = np.array(I).reshape(-1, 3); f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
    # orient: the large faces look outwards
    c = V[I].mean(1); ref = np.array([[x, np.interp(0, [0], [0]), 0]] * len(I)); seg = np.clip(I[:, 0] // s, 0, len(p) - 1)
    ref = np.stack([np.full(len(I), x), p[seg, 0] + n[seg, 0] * t * .5, p[seg, 1] + n[seg, 1] * t * .5], 1)
    if ((c - ref) * f).sum() < 0: I = I[:, ::-1]
    b.add(mat, V, I.reshape(-1))


def flat(b, mat, poly, z0, z1, M=None): b.prism(mat, poly, z0, z1, .0008, M)


def plus(a, t): return [(-t, -a), (t, -a), (t, -t), (a, -t), (a, t), (t, t), (t, a), (-t, a), (-t, t), (-a, t), (-a, -t), (-t, -t)]


def medbag():
    big(.05, 4, 8); b = Gun()
    # body: back flat at z=0, belly and top rounded; sections (y, front, back, half width) with z negated as stack() wants
    S_ = lambda y, d, hx: (y, -d, -.004, hx)
    stack(b, C, [S_(-.225, .120, .145), S_(-.212, .150, .165), S_(-.16, .170, .172), S_(-.02, .172, .170), S_(.11, .160, .168), S_(.185, .140, .162), S_(.215, .110, .140)], r=.035, k=2, end=.008)
    # padded back panel
    stack(b, WEB, [(y, -.012, .002, h) for y, h in ((-.20, .125), (-.185, .138), (.17, .138), (.19, .120))], r=.008, k=2, end=.003)
    # lid flap over the top and down the front
    strip(b, C, [(.150, .001), (.218, .012), (.232, .070), (.226, .128), (.192, .164), (.100, .177), (.010, .180), (-.030, .180)], .325, .011)
    strip(b, WEB, [(-.022, .1835), (-.037, .1835)], .322, .0115, 2)  # bound edge of the flap
    # front pocket below the flap with its zipper
    stack(b, C, [(y, -d, -.150, h) for y, d, h in ((-.200, .188, .110), (-.188, .202, .128), (-.085, .207, .130), (-.060, .198, .122), (-.050, .178, .110))], r=.022, k=2, end=.006)
    strip(b, BK, [(-.083, .2065), (-.075, .2040)], .215, .0035, 2)
    b.box('gun_steel', (-.072, -.080, .213), (.006, .008, .005), .001)
    tubev(b, WEB, [(-.072, -.083, .214), (-.070, -.100, .216), (-.068, -.118, .213)], .0032, 5)
    # side pockets
    for s in (-1, 1):
        k = Gun(); stack(k, C, [(y, -d, -.0, h) for y, d, h in ((-.185, .020, .042), (-.17, .036, .056), (-.02, .036, .056), (.005, .024, .048))], r=.018, k=2, end=.005)
        M = T((s * .170, 0, .085), (0, 90 * s, 0)); b.merge(k, M)
        k = Gun(); k.box(WEB, (0, -.012, .036), (.104, .040, .010), .003); k.box(BK, (0, -.035, .043), (.022, .018, .008), .002); b.merge(k, M)
    # two straps with buckles over the flap
    for x in (-.118, .118):
        strip(b, WEB, [(.160, .183), (.100, .190), (.000, .1930), (-.050, .1940), (-.100, .2000), (-.160, .1900), (-.200, .165), (-.220, .120)], .024, .005, 1, x)
        b.box(BK, (x, -.062, .201), (.036, .040, .012), .004)
    # shoulder straps lie along the back panel, short ends out at the top and bottom
    for x in (-.080, .080):
        tubev(b, WEB, smooth_line(np.array([(x, .205, .012), (x * 1.05, .236, -.004), (x * 1.08, .215, -.016), (x * 1.1, .150, -.013)]), 2), .008, 4)
        b.box(WEB, (x * 1.15, -.01, -.007), (.052, .36, .012), .004); b.box(BK, (x * 1.15, -.150, -.012), (.040, .028, .008), .002)
    # carrying grip on top
    tubev(b, WEB, smooth_line(np.array([(-.060, .220, .045), (-.040, .250, .048), (.040, .250, .048), (.060, .220, .045)]), 2), .0085, 5)
    # white field with the green cross, on the flap
    M = T((0, .072, .1900), (-2, 0, 0))
    flat(b, WH, [(-.076, -.076), (.076, -.076), (.076, .076), (-.076, .076)], -.004, .0025, M)
    flat(b, GR, plus(.060, .020), .0015, .0050, M)
    put(f'{OUT}/models/prop_medbag.glb', dict(prop_medbag=b), .03)


medbag()
