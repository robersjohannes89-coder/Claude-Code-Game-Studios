# PROTOTYPE - NOT FOR PRODUCTION
"""New pictures for two more men of our side on kamerad's body (same mesh, same unwrapping; no new .glb).
usage: medic.py <makehuman data> <asset base> <tex dir> <out assets dir> <work dir> [sani] [kamerad_b]
sani: white armbands, helmet band and panels, back panel, each with a GREEN cross (never a red one: protected emblem).
kamerad_b: browner camouflage laid out differently, other skin, no face paint.
Writes people/sani_kit.jpg, kamerad_b_kit.jpg, kamerad_b_suit.jpg, skin_kamerad_b.jpg; normal maps are kamerad's."""
import sys, os, shutil
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
MH, AS, TX, OUT, WORK = sys.argv[1:6]
NAMES = sys.argv[6:] or ['sani', 'kamerad_b']
sys.argv = ['soldiers.py', MH, AS, TX, WORK]
import soldiers as S

WHITE = np.array([.80, .80, .77]); CROSS = np.array([.015, .36, .15])
DIM = np.array([1.147, .734, .594])  # the shipped kamerad_kit has its blue toned down by this much
TONE = np.array([1.09, .965, .90])   # kamerad_b: browner, washed out differently
GREEN_B = [(.350, .338, .222), (.228, .218, .136), (.430, .385, .262), (.135, .112, .082)]
ORIG = {k: getattr(S, k) for k in ('dress_up', 'finish', 'skin_tex', 'write_glb', 'save', 'use')}
man = {}


def plus(u, v, a, t):
    """soft mask of an upright cross: half length a, half thickness t (metres)"""
    def bar(x, y, w, h): return S.sst(.0009, -.0009, np.maximum(np.abs(x) - w, np.abs(y) - h))
    return np.maximum(bar(u, v, a, t), bar(u, v, t, a))


def wrapang(a): return (a + np.pi) % (2 * np.pi) - np.pi


def put(col, mask, c): return col * (1 - mask[..., None]) + c * mask[..., None]


def medic_marks(paint):
    shell = paint.__name__ == 'shell'

    def f(X, Y, P, ch):
        col, h = paint(X, Y, P, ch); s = man['s']; e = s.eye; col = col.copy()
        blue = (col[..., 2] > .6) & (col[..., 0] < .25)
        P = np.asarray(P, float); head = blue & (P[..., 1] > e[1] + .02) & (np.abs(P[..., 0]) < .18)
        arm = blue & (np.abs(P[..., 0]) > .17)
        back = blue & ~head & ~arm & (P[..., 2] < 0)
        # armbands: white all round, a cross to the front, the outside and the back
        if arm.any():
            shade = np.clip(col[..., 2:3] / .90, .6, 1.15); col = np.where(arm[..., None], WHITE * shade, col)
            for side, g in (('L', 1.), ('R', -1.)):
                a, b = s.H['uparm_' + side], s.H['loarm_' + side]; ax = S.unit(b - a)
                e1 = S.unit(np.cross(ax, (0, 0, 1.))); e2 = np.cross(ax, e1); c = a + (b - a) * .44
                rel = P - c; v = rel @ ax; r = rel - v[..., None] * ax; rad = np.linalg.norm(r, axis=-1)
                phi = np.arctan2(r @ e2, r @ e1)
                on = arm & (np.sign(P[..., 0]) == g)
                for d in ((.75 * g, 0, .66), (.75 * g, 0, -.66)):  # one seen from front and side, one from back and side
                    d = np.array(d, float); u = wrapang(phi - np.arctan2(d @ e2, d @ e1)) * rad
                    col = put(col, plus(u, v, .036, .0125) * on, CROSS * shade)
        # helmet: white band and four panels above it
        if head.any() or shell:
            th = np.arctan2(P[..., 0], P[..., 2] - s.cz); r = .128; v = P[..., 1] - e[1]
            panel = np.zeros(th.shape); cross = np.zeros(th.shape)
            for t0, v0 in ((.66, .102), (-.66, .102), (np.pi / 2 + .25, .100), (np.pi, .098), (-np.pi / 2 - .25, .100)):  # none straight ahead: the goggle mount sits there
                u = wrapang(th - t0) * r
                box = S.sst(.0012, -.0012, np.maximum(np.abs(u) - .046, np.abs(v - v0) - .040))
                panel = np.maximum(panel, box); cross = np.maximum(cross, plus(u, v - v0, .033, .0112))
            where = head | (shell & (v > .06))
            shade = np.where(head[..., None], np.clip(col[..., 2:3] / .90, .6, 1.15), 1.)
            col = np.where(head[..., None], WHITE * shade, col)
            if shell: col = put(col, panel * where, WHITE * (1 + .05 * S.Z(P, .01, 1, 2))[..., None]); h = h + .0009 * panel * where
            col = put(col, cross * where, CROSS * shade)
        # the panel on the back
        if back.any() and hasattr(ch, 'box'):
            lo, hi = ch.box; m = (lo + hi) / 2
            shade = np.clip(col[..., 2:3] / .90, .6, 1.15); col = np.where(back[..., None], WHITE * shade, col)
            col = put(col, plus(X - m[0], Y - m[1], .033, .0115) * back, CROSS * shade)
        # what stays blue (chest) looks like the others'
        rest = blue & ~head & ~arm & ~back
        col = np.where(rest[..., None], col * DIM, col)
        return col, h
    return f


def b_marks(paint):
    def f(X, Y, P, ch):
        col, h = paint(X, Y, P, ch)
        blue = (col[..., 2] > .6) & (col[..., 0] < .25)
        return np.where(blue[..., None], col * DIM, col * TONE * .97), h
    return f


def dress_up(*a, **k):
    man['s'] = ORIG['dress_up'](*a, **k); return man['s']


def finish(kit, size, scene, mud=1., seed=1):
    mark = medic_marks if man['who'] == 'sani' else b_marks
    for c in kit.charts: c.paint = mark(c.paint)
    return ORIG['finish'](kit, size, scene, mud, seed)


def use(pal, *a, **k):
    ORIG['use'](GREEN_B if man['who'] == 'kamerad_b' else pal, *a, **k)


def skin_tex(s, src, dst, stubble=.5, scalp=None, **k):
    if man['who'] == 'sani': return  # the sani shares kamerad's face picture
    def smudge(a, P, e):  # soot under the eyes and on one cheek, no stripes
        q = S.sst(.2, 1.4, S.Z(P + .41, .035, 2, 3)) * (P[..., 2] > .03)
        y = P[..., 1] - e[1]; x = np.abs(P[..., 0]); st = .5 + .5 * S.sst(-1, 1, S.Z(P, .0030, 2, 2))
        beard = S.sst(-.040, -.056, y) * S.sst(-.140, -.112, y) * S.sst(.035, .070, P[..., 2]) * S.sst(.012, .040, x + np.clip(-y - .088, 0, 1) * 2.0)
        must = S.sst(.036, .024, x) * S.sst(-.052, -.058, y) * S.sst(-.076, -.070, y) * (P[..., 2] > .07)
        a = a * (1 - .40 * q[..., None] * np.array([.85, .92, 1.]))
        b = (np.clip(beard + must, 0, 1) * (.55 + .35 * st))[..., None]
        a = a * np.where(P[..., 1:2] > e[1] - .26, np.array([.96, .87, .80]), 1.)  # face and neck tanned
        return a * (1 - b) + np.array([.075, .052, .038]) * b
    # the middle-aged MakeHuman skin, darkened and warmed: a tanned man, unlike the pale one beside him
    ORIG['skin_tex'](s, 'middleage_lightskinned_male_diffuse.png', 'skin_kamerad_b', 1.0, (.045, .032, .025), dirt=.5, sat=1.0, br=.70, paint=smudge)


S.dress_up = dress_up; S.finish = finish; S.use = use; S.skin_tex = skin_tex; S.write_glb = lambda *a, **k: None
os.makedirs(f'{OUT}/people', exist_ok=True)
for who in NAMES:
    man['who'] = who; os.makedirs(f'{WORK}/{who}/people', exist_ok=True); S.OUT = f'{WORK}/{who}'
    S.NC = S.Noise(23 if who == 'kamerad_b' else 11)
    S.kamerad()
    take = {'sani': [('kamerad_kit', 'sani_kit')],
            'kamerad_b': [('kamerad_kit', 'kamerad_b_kit'), ('kamerad_suit', 'kamerad_b_suit'), ('skin_kamerad_b', 'skin_kamerad_b')]}[who]
    for a, b in take: shutil.copy(f'{WORK}/{who}/people/{a}.jpg', f'{OUT}/people/{b}.jpg')
    print('written', who, [b for _, b in take])
