# lofi3.py DUR OUT STYLE SEED  – jede STYLE klingt anders (Instrument, Groove, Tempo, Tonart)
import numpy as np, sys
from scipy.signal import butter, lfilter
from scipy.io import wavfile
SR = 44100
DUR = float(sys.argv[1]) + 0.5; OUT = sys.argv[2]; STYLE = sys.argv[3]
rng = np.random.default_rng(int(sys.argv[4]))
N = int(SR * DUR); out = np.zeros((N, 2))

def lp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'low'); return lfilter(b, a, x)
def hp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def T(d): return np.arange(int(SR * d)) / SR
def add(sig, start, pan=0.5, gain=1.0):
    i = int(start * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    out[i:j, 0] += s * (1 - pan) * 1.4; out[i:j, 1] += s * pan * 1.4

# ---------- Instrumente ----------
def piano(f, d):
    t = T(d); s = 0
    for k, a in enumerate([1, .5, .28, .15, .08], 1):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        s = s + a * np.sin(2 * np.pi * fk * t) * np.exp(-t * (1.2 + k * 0.9))
    return s * (1 - np.exp(-t * 300))
def rhodes(f, d):
    t = T(d)
    s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 5))
    return s * np.exp(-t * 1.3) * (1 - np.exp(-t * 80)) * (1 + 0.1 * np.sin(2 * np.pi * 5 * t))
def guitar(f, d):  # Karplus-Strong, Nylon
    n = int(SR * d); p = max(2, int(SR / f)); buf = lp(rng.uniform(-1, 1, p), 3000)
    y = np.zeros(n); y[:p] = buf
    for i in range(p, n): y[i] = 0.996 * 0.5 * (y[i - p] + y[i - p + 1 if i - p + 1 < i else i - p])
    return lp(y, 2500)
def musicbox(f, d):
    t = T(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 8)) * np.exp(-t * 3) * (1 - np.exp(-t * 400))
def pad(f, d):
    t = T(d); s = 0
    for det in (-0.004, 0, 0.005):
        ph = (f * (1 + det) * t) % 1; s = s + (2 * ph - 1)
    env = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8 + 0.001)
    return lp(s / 3, 900) * env
def marimba(f, d):
    t = T(d)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 20)) * np.exp(-t * 6)
def bassnote(f, d, kind='sine'):
    t = T(d)
    if kind == 'pluck': s = np.sin(2 * np.pi * f * t + 0.8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 8)); env = np.exp(-t * 3)
    else: s = np.sin(2 * np.pi * f * t); env = np.exp(-t * 0.9)
    return s * env * (1 - np.exp(-t * 60))

# ---------- Drums ----------
def kick(punch=1.0):
    t = T(0.4); f = 45 + 100 * punch * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
def snare(): n = rng.standard_normal(int(SR * .22)); t = T(.22)[:len(n)]; return lp(hp(n, 1500), 6000) * np.exp(-t * 20)
def rim(): t = T(.05); return (np.sin(2 * np.pi * 1700 * t) + .5 * hp(rng.standard_normal(len(t)), 3000)) * np.exp(-t * 90)
def clap():
    n = rng.standard_normal(int(SR * .2)); t = T(.2)[:len(n)]
    env = sum(np.exp(-np.clip(t - o, 0, None) * 60) * (t >= o) for o in (0, .012, .024))
    return lp(hp(n, 1000), 4000) * env
def hat(open_=False): d = .25 if open_ else .05; n = rng.standard_normal(int(SR * d)); t = T(d)[:len(n)]; return hp(n, 7500) * np.exp(-t * (14 if open_ else 80))
def shaker(): n = rng.standard_normal(int(SR * .09)); t = T(.09)[:len(n)]; return hp(lp(n, 9000), 4000) * np.sin(np.pi * t / .09)
def brush(): n = rng.standard_normal(int(SR * .3)); t = T(.3)[:len(n)]; return lp(hp(n, 2000), 5000) * np.sin(np.pi * t / .3) ** 2

# ---------- Stile ----------
# key = Grundton-Transposition, prog = Akkordstufen (Moll/Dur gemischt, als Intervalle)
S = {
 'piano':    dict(bpm=78, key=0, inst=piano, gain=.13, voicing='block', bass='sine', drums='boombap', mel=None, crackle=0, lpf=4500),
 'gitarre':  dict(bpm=92, key=-3, inst=guitar, gain=.22, voicing='arp8', bass='pluck', drums='rimshaker', mel=None, crackle=0, lpf=6000),
 'spieluhr': dict(bpm=70, key=4, inst=pad, gain=.10, voicing='pad', bass='sine', drums='soft', mel=musicbox, crackle=0, lpf=7000),
 'jazz':     dict(bpm=68, key=2, inst=rhodes, gain=.12, voicing='comp', bass='walk', drums='brush', mel=None, crackle=0, lpf=4000),
 'marimba':  dict(bpm=100, key=-5, inst=pad, gain=.07, voicing='pad', bass='pluck', drums='clap', mel=marimba, crackle=0, lpf=8000),
}
P = {
 'piano':    [[0,3,7,10],[5,8,12,15],[-2,2,5,9],[3,7,10,14]],
 'gitarre':  [[0,4,7,11],[9,12,16,19],[5,9,12,16],[7,11,14,17]],
 'spieluhr': [[0,4,7,11],[5,9,12,16],[2,5,9,12],[7,11,14,17]],
 'jazz':     [[2,5,9,12],[7,11,14,17],[0,4,7,11],[9,12,16,19]],
 'marimba':  [[0,3,7,10],[-4,0,3,7],[-7,-3,0,3],[-5,-1,2,5]],
}
st = S[STYLE]; prog = P[STYLE]
beat = 60 / st['bpm']; bar = 4 * beat; base = 57 + st['key']  # A3 + Transposition
nb = int(np.ceil(DUR / bar))

for k in range(nb):
    t0 = k * bar; ch = [base + i for i in prog[k % 4]]; root = base - 12 + prog[k % 4][0]
    inst, g = st['inst'], st['gain']; v = st['voicing']
    if v == 'block':
        for n, m in enumerate(ch): add(inst(mtof(m), bar + .8), t0 + n * .02, .35 + .1 * n, g)
        if k % 2: add(inst(mtof(ch[-1] + 12), beat * 1.5), t0 + beat * 2.5, .7, g * .6)
    elif v == 'arp8':
        pat = [0, 1, 2, 3, 2, 1, 3, 2]
        for s in range(8): add(inst(mtof(ch[pat[s]]), beat * 1.6), t0 + s * beat / 2, .3 + .1 * (s % 4), g * (1 if s % 2 == 0 else .75))
    elif v == 'pad':
        for n, m in enumerate(ch): add(inst(mtof(m), bar + .6), t0, .3 + .13 * n, g)
    elif v == 'comp':
        for hit in (0, 1.5 + rng.choice([0, .5]), 3):
            for n, m in enumerate(ch): add(inst(mtof(m), beat * 1.4), t0 + hit * beat + n * .015, .35 + .1 * n, g)
    # Melodie
    if st['mel'] is not None:
        tones = ch + [c + 12 for c in ch]
        steps = rng.choice([0, 1, 2], p=[.2, .5, .3])
        grid = beat / 2 if STYLE == 'marimba' else beat
        for s in range(int(bar / grid)):
            if rng.random() < (.55 if STYLE == 'marimba' else .45):
                m = int(rng.choice(tones)) + 12
                add(st['mel'](mtof(m), 1.2), t0 + s * grid, rng.uniform(.3, .7), .09 if STYLE == 'marimba' else .07)
    # Bass
    if st['bass'] == 'walk':
        for b, iv in enumerate([0, prog[k % 4][1] - prog[k % 4][0], 7, rng.choice([5, 9, 10])]):
            add(bassnote(mtof(root + iv), beat * .95), t0 + b * beat, .5, .2)
    elif st['bass'] == 'pluck':
        for b in (0, 1.5, 2.5): add(bassnote(mtof(root), beat * 1.2, 'pluck'), t0 + b * beat, .5, .22)
    else:
        add(bassnote(mtof(root), bar * .9), t0, .5, .24)

# Drums
d = st['drums']; start = bar; t = start; step = 0
while t < DUR - bar * .5:
    pos = step % 16; sw = (.07 * beat / 2) if pos % 2 else 0; tt = t + sw
    if d == 'boombap':
        if pos in (0, 7, 10): add(kick(), tt, .5, .55)
        if pos in (4, 12): add(snare(), tt, .5, .18)
        if pos % 2 == 0: add(hat(), tt, .62, .07)
    elif d == 'rimshaker':
        if pos in (0, 6, 8): add(kick(.6), tt, .5, .45)
        if pos in (4, 12): add(rim(), tt, .45, .1)
        add(shaker(), tt, .65, .05 if pos % 2 else .08)
    elif d == 'soft':
        if pos in (0, 8): add(kick(.4), tt, .5, .35)
        if pos == 14: add(hat(True), tt, .6, .03)
    elif d == 'brush':
        if pos in (0, 10): add(kick(.3), tt, .5, .3)
        if pos in (4, 12): add(brush(), tt, .5, .12)
        if pos % 4 == 2: add(hat(), tt, .6, .04)
    elif d == 'clap':
        if pos in (0, 3, 8, 11): add(kick(1.2), tt, .5, .5)
        if pos in (4, 12): add(clap(), tt, .5, .16)
        add(hat(), tt, .6, .06 if pos % 2 else .04)
        if pos == 15 and rng.random() < .5: add(hat(True), tt, .6, .04)
    t += beat / 4; step += 1

# Atmosphäre + Master
if st['crackle'] > 0:
    cr = np.zeros(N); idx = rng.integers(0, N, int(DUR * 22)); cr[idx] = rng.uniform(-1, 1, len(idx))
    cr = lp(cr, 3000) * st['crackle'] + lp(rng.standard_normal(N), 2500) * .003
    out[:, 0] += cr; out[:, 1] += cr
for c in range(2): out[:, c] = lp(out[:, c], st['lpf'])
out = np.tanh(out * 1.2)
fi, fo = int(SR * 1.0), int(SR * 3.0)
out[:fi] *= np.linspace(0, 1, fi)[:, None]; out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out /= np.max(np.abs(out)) * 1.12
wavfile.write(OUT, SR, (out * 32767).astype(np.int16)); print('ok', STYLE)
