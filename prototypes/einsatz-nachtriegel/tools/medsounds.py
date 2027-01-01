# PROTOTYPE - NOT FOR PRODUCTION
"""The medic's sounds, synthesised from filtered noise only (no tones, so nothing beeps). usage: medsounds.py <out dir>
Writes bandage0..2 (packet torn open, cloth wound), inject (autoinjector: spring snap and hiss), zipper_bag."""
import sys, wave
import numpy as np
OUT = sys.argv[1]; R = 44100


def filt(x, lo, hi, o=2):
    n = len(x) + 4096; F = np.fft.rfft(x, n); f = np.fft.rfftfreq(n, 1 / R) + 1e-6
    return np.fft.irfft(F / np.sqrt(1 + (lo / f) ** (2 * o)) / np.sqrt(1 + (f / hi) ** (2 * o)), n)[:len(x)]


def put(y, s, x, g=1.):
    i = int(s * R); m = min(len(x), len(y) - i)
    if m > 0: y[i:i + m] += x[:m] * g


def burst(r, d, lo, hi, dec):
    n = int(d * R); t = np.arange(n) / R
    return filt(r.randn(n), lo, hi) * np.exp(-t / dec) * np.minimum(1, t / .0004)


def wander(r, n, rate):
    """a slowly, unevenly changing level between 0 and 1"""
    k = int(n / R * rate) + 3; v = r.rand(k)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), v)


def crackle(r, d, rate, lo, hi, rise=.0):
    """paper and plastic: very many tiny cracks of very different strength"""
    y = np.zeros(int(d * R)); s = 0.
    while s < d:
        u = s / d; g = r.lognormal(0, .8) * (1 - rise + rise * u * 2)
        put(y, s, burst(r, .012, lo * r.uniform(.7, 1.4), hi * r.uniform(.7, 1.2), r.uniform(.0004, .0022)), g)
        s += r.exponential(1 / rate)
    return y


def swish(r, d, lo, hi):
    """cloth drawn over cloth: noise that swells and dies, grainy with the weave"""
    n = int(d * R); env = np.sin(np.pi * np.linspace(0, 1, n) ** r.uniform(.7, 1.1)) ** 1.6
    x = filt(r.randn(n), lo, hi) * env * (.45 + .55 * wander(r, n, 38)) * (.6 + .4 * wander(r, n, 160))
    return x + filt(r.randn(n), 120, 500) * env ** 2 * .35


def norm(x): return x / (np.abs(x).max() + 1e-9)


def save(name, x, pk):
    x = filt(x, 70, 13000); x = np.tanh(norm(x) * 1.4) / np.tanh(1.4) * pk
    k = 900; x[-k:] *= np.linspace(1, 0, k); x[:60] *= np.linspace(0, 1, 60)
    w = wave.open(f'{OUT}/{name}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()


def bandage(i):
    r = np.random.RandomState(40 + i); L = (2.15, 1.85, 2.35)[i]; y = np.zeros(int(L * R))
    put(y, .02, norm(crackle(r, .16, 90, 900, 7000)), .35)                               # the packet is gripped
    tear = .30 + .06 * i; n = int(tear * R)
    rip = norm(crackle(r, tear, 850, 1700, 10500, .6)) * .8 + norm(filt(r.randn(n), 2200, 9000) * wander(r, n, 55)) * .35
    put(y, .20, rip * np.minimum(1, np.linspace(0, 12, n)) * np.minimum(1, np.linspace(6, 0, n)), .9)
    put(y, .24 + tear, norm(crackle(r, .22, 120, 1100, 8000)), .30)                      # wrapper pulled away
    s = .52 + tear; k = 0
    while s < L - .36:                                                                   # turns round the limb
        d = r.uniform(.24, .36); d = min(d, L - s - .12)
        put(y, s, norm(swish(r, d, 350 + 150 * (k % 2), 3800 + 900 * (k % 2))), r.uniform(.42, .62))
        put(y, s + d * .85, norm(burst(r, .05, 200, 2600, .008)), .18)                   # a tug to pull it tight
        s += d + r.uniform(.015, .07); k += 1
    put(y, L - .14, norm(burst(r, .09, 150, 1800, .016)), .45)                           # pressed down
    save(f'bandage{i}', y, .55)


def inject():
    r = np.random.RandomState(51); y = np.zeros(int(.95 * R))
    put(y, .015, norm(burst(r, .03, 1500, 7000, .0025)), .35)                            # cap
    put(y, .17, norm(burst(r, .04, 1200, 9000, .0030)), 1.0)                             # spring lets go
    put(y, .173, norm(burst(r, .09, 130, 900, .018)), .85)                               # body of the click
    put(y, .181, norm(burst(r, .05, 2500, 6000, .006)), .45)
    n = int(.55 * R); t = np.arange(n) / R
    hiss = filt(r.randn(n), 3200, 10500) * np.minimum(1, t / .025) * np.exp(-t / .19) * (.75 + .25 * wander(r, n, 30))
    put(y, .21, norm(hiss), .34)
    put(y, .80, norm(burst(r, .04, 900, 6000, .004)), .30)
    save('inject', y, .6)


def zipper():
    r = np.random.RandomState(63); L = .95; y = np.zeros(int(L * R)); s = .05; d = .74
    while s < .05 + d:
        u = (s - .05) / d; v = np.sin(np.pi * np.clip(u * .92 + .04, 0, 1)) ** .7           # the hand speeds up and slows
        put(y, s, burst(r, .012, r.uniform(1300, 2300), r.uniform(4500, 8000), r.uniform(.0008, .0018)), r.uniform(.5, 1.0) * (.45 + .55 * v))
        put(y, s, burst(r, .012, 350, 1200, .0025), .35 * v)                              # the bag answers each tooth
        s += 1 / (45 + 120 * v) * r.uniform(.8, 1.25)
    y = norm(y); n = int(d * R)
    put(y, .05, norm(filt(r.randn(n), 900, 5500) * np.sin(np.pi * np.linspace(0, 1, n)) * (.5 + .5 * wander(r, n, 45))), .22)
    put(y, .80, norm(burst(r, .05, 700, 5000, .006)), .55)                               # the slider stops
    put(y, .84, norm(crackle(r, .09, 90, 300, 2500)), .15)
    save('zipper_bag', y, .45)


for i in range(3): bandage(i)
inject(); zipper()
