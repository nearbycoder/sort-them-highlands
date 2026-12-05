"""Every sound effect, synthesised. Run: uv run --with numpy --with scipy audio/sfx.py"""
import sys
from pathlib import Path
import numpy as np
from synth import *

OUT = Path(__file__).resolve().parent.parent / 'game/Assets/Resources/Audio'
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob('*.wav'):
    f.unlink()
made = []


def out(name, x, peak=.9, wet=0.0, size=.8):
    if wet:
        x = reverb(tail(x, size * .6), size=size, wet=wet)
    save(OUT / f'{name}.wav', x, peak=peak)
    made.append(name)


def glide(n, pts):
    """Piecewise curve through (fraction, value) points, eased."""
    xs, ys = zip(*pts)
    u = np.linspace(0, 1, n)
    return np.interp(u, xs, ys)


# ---- moos: a wee hum through closed lips, opening into "oo-aw", closing again -------------
def moo(f, dur, seed, shape='normal'):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    if shape == 'question':
        pts = [(0, .92), (.3, 1.0), (.75, 1.08), (1, 1.22)]
    elif shape == 'happy':
        pts = [(0, .95), (.2, 1.18), (.55, 1.05), (1, .86)]
    else:
        pts = [(0, .9), (.25, 1.1), (.6, 1.0), (1, .78)]
    f0 = f * glide(n, pts)
    t = np.arange(n) / SR
    f0 *= 1 + .012 * np.sin(2 * np.pi * (5 + r.random()) * t) * np.clip(t / .25, 0, 1)
    f0 *= 1 + .004 * low(r.standard_normal(n), 30)
    o = r.uniform(.4, .6)  # how wide the mouth gets
    F1 = glide(n, [(0, 260), (.15, 300), (.45, 450 + 300 * o), (.8, 500 + 150 * o), (1, 320)])
    F2 = glide(n, [(0, 900), (.15, 800), (.45, 950 + 150 * o), (.8, 900), (1, 750)])
    F3 = np.full(n, 2600.0)
    nasal = glide(n, [(0, 1), (.16, 1), (.28, .15), (.85, .1), (1, .6)])
    x = voice(f0, [(F1, 90, 1.0), (F2, 130, .55), (F3, 260, .12), (np.full(n, 250.0), 60, .0 + 1.2 * nasal)], dur, breath=.012)
    loud = glide(n, [(0, .35), (.12, .45), (.3, 1), (.75, .9), (1, 0)])
    x *= loud * env(n, .03, .12)
    return x


for i, (f, d, sh) in enumerate([(175, .78, 'normal'), (196, .62, 'happy'), (160, .95, 'normal'),
                                (210, .55, 'question'), (185, .85, 'happy'), (168, .7, 'normal')]):
    out(f'moo_{i + 1}', moo(f, d, i, sh), peak=.85, wet=.18)

# Aww: a little crowd of voices sighing an "aww"
n = int(1.8 * SR)
x = np.zeros(n)
for k in range(9):
    f = rng.uniform(210, 340)
    d = rng.uniform(1.3, 1.7)
    m = int(d * SR)
    f0 = f * glide(m, [(0, 1.15), (.25, 1.12), (1, .82)])
    F1 = glide(m, [(0, 700), (.6, 650), (1, 420)])
    F2 = glide(m, [(0, 1100), (.6, 1000), (1, 700)])
    v = voice(f0, [(F1, 120, 1), (F2, 150, .6), (np.full(m, 2700.), 300, .15)], d, breath=.12)
    v *= env(m, .12, .6)
    at(x, v * rng.uniform(.6, 1), rng.uniform(0, .12))
out('aww', x, wet=.3, size=1.4)

# ---- body sounds ---------------------------------------------------------------------------
for i in range(4):
    out(f'bump_{i + 1}', thump(180 + 40 * i, 70, .14, click=.15) + .2 * low(noise(int(.14 * SR)), 900) * decay(int(.14 * SR), .03), peak=.7)
for i in range(5):
    d = .16
    n = int(d * SR)
    x = thump(95 + 12 * i, 55, d, click=.5) * .8 + band(noise(n), 300 + 60 * i, 2500, order=1) * decay(n, .018) * .5
    out(f'step_{i + 1}', x, peak=.55)

n = int(.09 * SR)
out('pop', sine_sweep(380, 980, .09) * env(n, .002, .05) + .3 * sine_sweep(760, 1900, .09) * decay(n, .02), peak=.75)
n = int(.12 * SR)
out('pick', (sine_sweep(520, 880, .12) * .8 + .25 * sine_sweep(1040, 1760, .12)) * env(n, .003, .08)
    + .3 * high(noise(n), 3000) * decay(n, .004), peak=.7)
n = int(.16 * SR)
out('drop', sine_sweep(700, 330, .16) * env(n, .003, .1) + .2 * thump(150, 70, .16), peak=.65)

d = .38
n = int(d * SR)
c = glide(n, [(0, 500), (.5, 2400), (1, 900)])
x = np.zeros(n)
nz = noise(n)
for lo_, hi_ in [(.7, 1.3)]:
    # band-pass sweep done in short frames
    fr = 256
    for s in range(0, n, fr):
        seg = nz[max(0, s - 512):s + fr]
        y = band(seg, c[s] * lo_, c[s] * hi_, order=1)
        x[s:s + fr] = y[-len(x[s:s + fr]):]
x *= np.sin(np.linspace(0, np.pi, n)) ** 1.5
out('throw', x, peak=.6)

n = int(.36 * SR)
t = np.arange(n) / SR
sq = np.sign(np.sin(2 * np.pi * 140 * t)) * .5 + np.sin(2 * np.pi * 140 * t)
gate = ((t < .14) | (t > .19)).astype(float)
fz = np.where(t < .16, 1.0, .8)
sq = np.sign(np.sin(phase(140 * fz))) * .4 + np.sin(phase(140 * fz))
out('nope', low(sq, 1200) * gate * env(n, .005, .06), peak=.55)

n = int(.03 * SR)
out('tick', band(noise(n), 2500, 7000) * decay(n, .004) + .5 * np.sin(phase(np.full(n, 2200.))) * decay(n, .006), peak=.5)
n = int(.06 * SR)
out('click', thump(900, 600, .06, click=.6) * .7 + .3 * band(noise(n), 1500, 5000) * decay(n, .005), peak=.6)
n = int(.07 * SR)
out('hover', np.sin(phase(np.full(n, 1650.))) * env(n, .005, .05) * .5 + .2 * np.sin(phase(np.full(n, 2475.))) * decay(n, .02), peak=.35)

d = .5
n = int(d * SR)
x = sine_sweep(300, 900, .25)
x = np.concatenate([x, np.zeros(n - len(x))]) * env(n, .005, .2) * .4
out('jump', low(noise(int(.25 * SR)), 1800) * env(int(.25 * SR), .01, .2) * .2 + thump(220, 420, .25, click=.1) * .7, peak=.5)

# ---- magic -------------------------------------------------------------------------------------
x = np.zeros(int(1.4 * SR))
for i, f in enumerate([784, 988, 1175, 1568, 1976, 2349]):
    at(x, bell(f, .9) * (.9 - i * .07), i * .06)
s = high(noise(len(x)), 6000) * decay(len(x), .3) * .08
out('spot', x + s, wet=.35, size=1.6)
x = np.zeros(int(1.8 * SR))
for i, f in enumerate([523, 659, 784, 1047]):
    m = int((1.6 - i * .2) * SR)
    v = (np.sin(phase(np.full(m, f))) + .3 * np.sin(phase(np.full(m, f * 2)))) * env(m, .25, .7)
    at(x, v * .5, i * .14)
out('sense', x, wet=.4, size=1.8)

# shepherd's whistle: "wheet — whee-oo"
def whistle_tone(fr, dur):
    m = int(dur * SR)
    f = glide(m, fr)
    v = np.sin(phase(f)) + .05 * np.sin(2 * phase(f))
    return v * env(m, .02, .06) + band(noise(m), 1800, 4000) * .03 * env(m, .02, .06)
x = np.zeros(int(1.0 * SR))
at(x, whistle_tone([(0, 1500), (.3, 2350), (1, 2400)], .28), 0)
at(x, whistle_tone([(0, 2100), (.4, 2500), (1, 1600)], .45), .38)
out('whistle', x, peak=.6, wet=.2)

# ---- shelving and rewards ----------------------------------------------------------------------
for i, f in enumerate([1047, 1175, 1319, 1568]):
    n = int(.7 * SR)
    x = thump(260, 120, .12, click=.4) * .6
    x = np.concatenate([x, np.zeros(n - len(x))])
    at(x, bell(f, .6) * .45, .02)
    out(f'shelf_{i + 1}', x, peak=.7, wet=.15)

x = np.zeros(int(1.2 * SR))
at(x, cowbell(560, 1.0), 0)
for i, f in enumerate([1568, 2093, 2637]):
    at(x, bell(f, .8) * .35, .05 + i * .07)
out('bell', x, wet=.3, size=1.4)

def coin():
    x = np.zeros(int(.45 * SR))
    for t0, f in [(0, 1976), (.07, 2637)]:
        m = int((.38 - t0) * SR)
        v = np.sign(np.sin(phase(np.full(m, f)))) * .3 + np.sin(phase(np.full(m, f)))
        at(x, low(v, 6000) * decay(m, .09) * env(m, .001, .05), t0)
    return x
out('coin', coin(), peak=.5, wet=.12)

n = int(.5 * SR)
x = np.zeros(n)
at(x, coin()[:int(.3 * SR)] * .7, 0)
at(x, bell(2093, .45) * .6, .0)
at(x, bell(3136, .4) * .4, .08)
at(x, thump(400, 200, .05, click=.8) * .5, 0)
out('buy', x, peak=.65, wet=.15)

# fiddle-ish note for jingles
def fid(f, dur, vib=.006):
    m = int(dur * SR)
    t = np.arange(m) / SR
    ff = f * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - .08) / .2, 0, 1))
    ph = phase(ff)
    v = sum(np.sin(k * ph) / k ** .9 for k in range(1, 14) if f * k < SR * .45)
    v = band(v, 250, 5000)
    return v * env(m, .03, .08) / 4


x = np.zeros(int(2.2 * SR))
notes = [(0, 392, .12), (.12, 494, .12), (.24, 587, .12), (.36, 784, .7), (1.08, 740, .12), (1.2, 784, .8)]
for t0, f, d in notes:
    at(x, fid(f, d), t0)
    at(x, pluck(f / 2, 1.0) * .35, t0)
for i, f in enumerate([1568, 1976, 2349, 3136]):
    at(x, bell(f, 1) * .25, .36 + i * .05)
out('fanfare', x, wet=.3, size=1.5)

x = np.zeros(int(1.4 * SR))
for i, f in enumerate([659, 784, 1047, 1319]):
    at(x, bell(f, 1.0) * .7, i * .08)
    at(x, pluck(f / 2, .8) * .3, i * .08)
out('ach', x, wet=.3, size=1.4)

x = np.zeros(int(3.0 * SR))
for i in range(22):
    c = coin()
    at(x, c * rng.uniform(.4, .8), .05 + i * .08 + rng.uniform(0, .03))
for t0, f, d in [(.2, 523, .14), (.34, 659, .14), (.48, 784, .14), (.62, 1047, .9)]:
    at(x, fid(f, d) * 1.4, t0)
out('jackpot', x, wet=.25, size=1.5)

# ---- the Haggis Pot -----------------------------------------------------------------------------
n = int(.45 * SR)
x = np.zeros(n)
for i in range(6):
    at(x, band(noise(int(.02 * SR)), 1500, 5000) * decay(int(.02 * SR), .004) * .5, i * .035)
at(x, thump(160, 60, .2, click=.8), .25)
out('lever', x, peak=.7)
n = int(1.6 * SR)
x = np.zeros(n)
t0 = 0
k = 0
while t0 < 1.55:
    at(x, (band(noise(int(.015 * SR)), 2000, 6000) * decay(int(.015 * SR), .003) + .3 * np.sin(phase(np.full(int(.015 * SR), 1800.))) * decay(int(.015 * SR), .004)) * (.6 + .4 * (k % 2)), t0)
    t0 += .045
    k += 1
out('reels', x, peak=.5)
n = int(.5 * SR)
x = thump(300, 140, .12, click=.9) * .8
x = np.concatenate([x, np.zeros(n - len(x))])
at(x, bell(1319, .4) * .3, .02)
out('reel_stop', x, peak=.6)

# record player: the needle finds the groove
n = int(1.2 * SR)
x = thump(120, 60, .15, click=.3) * .6
x = np.concatenate([x, np.zeros(n - len(x))])
crack = np.zeros(n)
idx = rng.integers(0, n, 70)
crack[idx] = rng.uniform(-1, 1, 70)
crack = band(crack, 1000, 8000) * 1.5
hiss = band(noise(n), 2000, 9000) * .05
at(x, (crack + hiss) * env(n, .05, .3), .05)
out('needle', x, peak=.6)

# ---- bagpipes ---------------------------------------------------------------------------------
def reed(f, dur, bright=.8, sr=SR):
    m = int(dur * sr)
    f = np.broadcast_to(f, (m,))
    ph = phase(f)
    v = np.zeros(m)
    for k in range(1, 30):
        if np.max(f) * k > sr * .45:
            break
        v += np.sin(k * ph) * (k ** -.75) * (bright ** (k - 1) + .05)
    return v


def drones(dur, pitch=1.0):
    m = int(dur * SR)
    p = np.broadcast_to(pitch, (m,))
    return (reed(110 * p, dur, .82) * .5 + reed(220 * p * 1.002, dur, .8) * .3 + reed(220 * p * .997, dur, .8) * .3)


CHANTER = {'G': 392, 'A': 440, 'B': 494, 'c': 554, 'd': 587, 'e': 659, 'f': 740, 'g': 784, 'a': 880}


def chanter(seq, unit, sr=SR):
    """seq like 'gA A e A c B A' with grace notes as lowercase prefix 'g'."""
    fs = []
    for tok in seq.split():
        main, dur = tok[-1], unit * (2 if tok[0] == '+' else 1)
        tok = tok.lstrip('+')
        m = int(dur * sr)
        f = np.full(m, CHANTER[main] * 1.0)
        if len(tok) > 1:
            g = int(.03 * sr)
            f[:g] = CHANTER[tok[0]]
        fs.append(f)
    f = np.concatenate(fs)
    f = low(f, 120)  # tiny pitch smear between notes
    f[:300] = fs[0][0]
    return reed(f, len(f) / sr, .9)


# lighting the bag: a breath, a groan up to pitch, then the chanter squeals in
d = 1.2
n = int(d * SR)
pitch = glide(n, [(0, .5), (.45, .95), (.6, 1.0), (1, 1.0)])
x = drones(d, pitch) * glide(n, [(0, 0), (.3, .5), (.6, 1), (1, 1)]) * .6
x += low(noise(n), 1500) * glide(n, [(0, .6), (.4, .3), (.6, 0), (1, 0)]) * .5
ch = chanter('A gA', .32)
at(x, ch * env(len(ch), .05, .05) * .5, .55)
x = band(x, 90, 6000)
out('pipes_start', x, peak=.8, wet=.15)

# the wheeze: drones plus a wobbly little tune, looping
d = 2.4
seg = chanter('gA gA e +A dc B A gB +A', .2)
m = int(d * SR)
x = drones(d)[:m] * .55
seg = np.resize(seg, m)
wob = 1 + .5 * np.sin(np.linspace(0, 2 * np.pi * 3, m))
x += seg * .5
x = band(x, 90, 6500) * (.85 + .15 * wob)
out('pipes_wheeze', loopable(x, .3), peak=.75)

# the burst: a whump of air, a squeal falling out of tune, fluff everywhere
d = 1.8
n = int(d * SR)
x = np.zeros(n)
at(x, thump(90, 32, .7, click=1.0) * 1.2, 0)
at(x, low(noise(int(.5 * SR)), 1200) * decay(int(.5 * SR), .12) * 1.0, 0)
sq = reed(glide(int(1.4 * SR), [(0, 900), (.2, 700), (1, 160)]), 1.4, .9) * env(int(1.4 * SR), .01, .5) * .45
at(x, band(sq, 150, 5000), .08)
at(x, band(noise(int(1.2 * SR)), 800, 6000) * decay(int(1.2 * SR), .3) * .2, .05)
out('pipes_burst', x, peak=.9, wet=.25, size=1.6)

# ---- the stampede rumble ----------------------------------------------------------------------
d = 4.0
n = int(d * SR)
x = low(np.cumsum(noise(n)) * .01, 200) * glide(n, [(0, 0), (.25, 1), (.75, 1), (1, 0)])
x -= np.convolve(x, np.ones(2000) / 2000, 'same')
for i in range(260):
    t0 = rng.uniform(0, d - .2)
    w = np.interp(t0 / d, [0, .25, .75, 1], [.1, 1, 1, .1])
    at(x, thump(rng.uniform(110, 200), 60, .12, click=.6) * w * rng.uniform(.1, .25), t0)
out('rumble', x, peak=.85, wet=.2)

# ---- the shop at rest: room tone, wind about the eaves, a creak now and then -----------------
d = 40
n = int(d * SR)
room = low(noise(n), 300) * .25
lfo = low(rng.standard_normal(n // 4410 + 2), .5, sr=10)
gust = np.interp(np.arange(n), np.arange(len(lfo)) * 4410, np.clip(lfo * 3 + .5, 0, 2))
wind = band(noise(n), 250, 900) * gust * .5 + band(noise(n), 1200, 2400) * gust ** 2 * .06
x = room + wind
for t0 in [5.3, 14.1, 23.8, 31.2]:
    m = int(.6 * SR)
    f = glide(m, [(0, 260), (1, 210)])
    cr = (np.sign(np.sin(phase(f * 9 / 9))) * .2 + np.sin(phase(f))) * env(m, .05, .3)
    cr = band(cr * (1 + (rng.random(m) < .02) * 3), 180, 1500)
    at(x, cr * .25, t0)
x = loopable(x, 2.0)
out('amb_shop', x, peak=.5)

print('made', len(made), ' '.join(made))
