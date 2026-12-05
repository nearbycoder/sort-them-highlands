"""Four original folk tunes for Hamish's record player. Run: uv run --with numpy --with scipy audio/music.py"""
import re
from pathlib import Path
import numpy as np
import synth
from synth import *

SR = 32000
synth.SR = SR
OUT = Path(__file__).resolve().parent.parent / 'game/Assets/Resources/Music'
OUT.mkdir(parents=True, exist_ok=True)
R = np.random.default_rng(11)

NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
KEYS = {'D': {'F': 1, 'C': 1}, 'G': {'F': 1}, 'Am': {}, 'Dmix': {'F': 1}}


def parse(abc, key):
    """A little ABC: notes A-G (octave 4) a-g (octave 5), ' and , shift octave, digits are eighths, z rests."""
    acc = KEYS[key]
    out = []
    for m in re.finditer(r"([_^=]?)([A-Ga-gz])([',]*)(\d*)(/?\d*)", abc):
        a, n, o, d, frac = m.groups()
        dur = int(d) if d else 1
        if frac:
            dur = dur / int(frac[1:] or 2)
        if n == 'z':
            out.append((None, dur))
            continue
        octv = 4 if n.isupper() else 5
        octv += o.count("'") - o.count(',')
        semi = NOTE[n.upper()] + {'^': 1, '_': -1, '=': 0}.get(a, acc.get(n.upper(), 0))
        out.append((12 * (octv + 1) + semi, dur))
    return out


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


# ---- instruments ---------------------------------------------------------------------------
def fiddle(f, dur, vel=1.0):
    m = int((dur + .12) * SR)
    t = np.arange(m) / SR
    vib = .007 * np.sin(2 * np.pi * 5.6 * t + R.random() * 6) * np.clip((t - .15) / .25, 0, 1)
    ff = f * (1 + vib + .0015 * low(R.standard_normal(m), 20, SR))
    ph = phase(ff, SR)
    v = np.zeros(m)
    for k in range(1, 22):
        if f * k > SR * .45:
            break
        v += np.sin(k * ph) / k ** .85 * (1 + .6 * (2 <= k <= 5))
    # body resonances
    v = band(v, 200, 6000, SR) + .6 * band(v, 2200, 3600, SR, 1)
    bow = band(R.standard_normal(m), 2500, 8000, SR) * .015
    e = env(m, .035, .09, SR)
    e *= 1 - .12 * np.exp(-t / .05)  # bite at the start of the stroke
    return (v / 7 + bow) * e * vel


def whistle(f, dur, vel=1.0):
    m = int((dur + .06) * SR)
    t = np.arange(m) / SR
    ff = f * (1 + .004 * np.sin(2 * np.pi * 5 * t) * np.clip((t - .2) / .3, 0, 1))
    ph = phase(ff, SR)
    v = np.sin(ph) + .08 * np.sin(2 * ph) + .03 * np.sin(3 * ph)
    chiff = band(R.standard_normal(m), f, min(f * 4, 12000), SR) * np.exp(-t / .025) * .25
    breath = band(R.standard_normal(m), f * .9, f * 1.15, SR, 1) * .08
    return (v + chiff + breath) * env(m, .02, .05, SR) * vel * .6


def accordion(f, dur, vel=1.0):
    m = int((dur + .05) * SR)
    t = np.arange(m) / SR
    v = np.zeros(m)
    for det in (1.0, 1.0035):
        ph = phase(np.full(m, f * det), SR)
        for k in range(1, 16):
            if f * k > SR * .45:
                break
            v += np.sin(k * ph) / k
    v = low(v, 2600, SR) * (1 + .05 * np.sin(2 * np.pi * 3 * t))
    return v * env(m, .03, .06, SR) * vel * .1


def harp(f, dur, vel=1.0):
    return pluck(f, max(dur, 1.6), SR, bright=.5, harmonics=12) * vel * .9


def guitar(f, dur, vel=1.0):
    return pluck(f, max(dur, .9), SR, bright=.62, harmonics=18) * vel * .8


def bodhran(kind, vel=1.0):
    d = .35
    m = int(d * SR)
    if kind == 'low':
        x = thump(110, 62, d, SR, click=.25)
    else:
        x = thump(190, 120, .18, SR, click=.5) * .6
        x = np.concatenate([x, np.zeros(m - len(x))])
    return x * vel * .8


def drone(f, dur):
    m = int(dur * SR)
    t = np.arange(m) / SR
    v = np.zeros(m)
    for k in range(1, 8):
        v += np.sin(k * phase(np.full(m, f * (1 + .001 * k)), SR)) / k ** 1.6
    return low(v, 900, SR) * env(m, 2.0, 3.0, SR) * (1 + .1 * np.sin(2 * np.pi * .13 * t)) * .12


# ---- harmony ---------------------------------------------------------------------------------
def chord_for(notes_in_bar, tonic, minor=False):
    """Picks I/IV/V/vi (or i/III/iv/v/VII) that best fits the bar, strong beats weighted."""
    if minor:
        cands = {0: (0, 3, 7), 3: (3, 7, 10), 5: (5, 8, 0), 7: (7, 10, 2), 10: (10, 2, 5)}
    else:
        cands = {0: (0, 4, 7), 5: (5, 9, 0), 7: (7, 11, 2), 9: (9, 0, 4), 2: (2, 5, 9)}
    best, score = 0, -1
    for root, tones in cands.items():
        s = 0
        for i, (n, w) in enumerate(notes_in_bar):
            if n is not None and (n - tonic) % 12 in tones:
                s += w
        s += .3 if root == 0 else 0
        if s > score:
            best, score = root, s
    return tonic + best, cands[best]


def render(name, tune, key, tonic, minor, eighth, bar8, form, parts, out_len_pad=3.0):
    """parts: dict of A/B -> abc. form: list of (part, lead instrument, extras)"""
    total = 0
    events = []
    for pname, lead, extras in form:
        notes = parse(parts[pname], key)
        events.append((pname, lead, extras, notes, total))
        total += sum(d for _, d in notes) * eighth
    n = int((total + out_len_pad) * SR)
    mix = np.zeros((n, 2))

    def put(x, t, pan, gain=1.0):
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        at(mix, np.stack([x * l * gain, x * r * gain], 1), max(0, t), SR)

    for pname, lead, extras, notes, t0 in events:
        t = t0
        bar = []
        pos = 0
        bars = []
        for (mi, d) in notes:
            bar.append((mi, d, t, pos))
            t += d * eighth
            pos += d
            if pos >= bar8:
                bars.append(bar)
                for k in range(1, int(pos // bar8)):  # a long note across bars still gets its chords
                    bars.append([(mi, 0, bar[0][2] + k * bar8 * eighth, 0)])
                bar, pos = [], 0
        if bar:
            bars.append(bar)
        for bi, b in enumerate(bars):
            bstart = b[0][2]
            weights = [(mi, d * (1.6 if p % (3 if bar8 % 3 == 0 else 2) == 0 else 1)) for mi, d, _, p in b]
            root, tones = chord_for(weights, tonic, minor)
            # melody
            for mi, d, tt, p in b:
                if mi is None or d == 0:
                    continue
                strong = p == 0
                vel = (1.0 if strong else .82) * R.uniform(.92, 1.05)
                jitter = R.normal(0, .006)
                dur = d * eighth * .94
                if lead == 'fiddle':
                    put(fiddle(hz(mi), dur, vel), tt + jitter, -.15)
                elif lead == 'whistle':
                    put(whistle(hz(mi + 12 if mi < 74 else mi), dur, vel), tt + jitter, .15)
                if 'double' in extras:
                    put(whistle(hz(mi + 12), dur, vel * .45), tt + jitter + .004, .35)
                if 'fiddle2' in extras:
                    put(fiddle(hz(mi), dur, vel * .55), tt + jitter + .01, -.4)
            # accompaniment
            bass = root - 24 if root - 24 >= 40 else root - 12
            ctones = [root - 12 + ((tn - (root % 12)) % 12) for tn in [(tonic + x) % 12 for x in tones]]
            ctones = sorted(c if c >= 52 else c + 12 for c in ctones)
            beat = eighth * (3 if bar8 % 3 == 0 and bar8 != 6 or bar8 == 6 and key != 'Am' and 'waltz' not in extras else 2)
            if 'guitar' in extras:
                if bar8 == 6 and 'waltz' not in extras:  # jig: bass on 1 and 4, chord on the offs
                    put(guitar(hz(bass), .5, 1.0), bstart, -.3)
                    put(guitar(hz(bass + 7), .5, .8), bstart + 3 * eighth, -.3)
                    for c in ctones:
                        put(guitar(hz(c), .3, .35), bstart + 2 * eighth + .005 * c % 3, .3)
                        put(guitar(hz(c), .3, .3), bstart + 5 * eighth + .005 * c % 3, .3)
                else:  # reel: boom-chick
                    for q in range(4):
                        if q % 2 == 0:
                            put(guitar(hz(bass + (7 if q == 2 else 0)), .5, .95), bstart + q * 2 * eighth, -.3)
                        else:
                            for j, c in enumerate(ctones):
                                put(guitar(hz(c), .25, .32), bstart + q * 2 * eighth + j * .008, .3)
            if 'waltz' in extras:
                put(harp(hz(bass), 1.6, .9), bstart, -.25)
                for q in (1, 2):
                    for j, c in enumerate(ctones):
                        put(accordion(hz(c), eighth * 1.7, .9), bstart + q * 2 * eighth, .25)
            if 'harp' in extras:  # rolling arpeggio for the air
                arp = [bass, ctones[0], ctones[1], ctones[2], ctones[1] + 12 if ctones[1] + 12 < 84 else ctones[1], ctones[2]]
                for j, c in enumerate(arp):
                    put(harp(hz(c), 2.0, .65 if j else .9), bstart + j * eighth, -.2 + .1 * j)
            if 'bodhran' in extras:
                if bar8 == 6:
                    for q, kind, v in [(0, 'low', 1), (2, 'hi', .5), (3, 'low', .7), (5, 'hi', .5)]:
                        put(bodhran(kind, v * R.uniform(.85, 1.05)), bstart + q * eighth, 0)
                else:
                    for q in range(8):
                        kind = 'low' if q in (0, 4) else 'hi'
                        v = 1 if q in (0, 4) else (.7 if q in (2, 6) else .4)
                        put(bodhran(kind, v * R.uniform(.85, 1.05)), bstart + q * eighth, 0)
        if 'drone' in extras:
            dl = sum(d for _, d in notes) * eighth + 1.5
            put(drone(hz(tonic - 24), dl), t0, -.1)
            put(drone(hz(tonic - 12 + 7), dl) * .7, t0, .1)
    # ending: a held chord
    endt = total
    root = tonic
    put(harp(hz(root - 12), 3, .5), endt, -.2)
    for j, c in enumerate([0, 7, 12, 16 if not minor else 15]):
        put(harp(hz(root + c - 12), 3, .25), endt + j * .05, .1 * j)
    mix = reverb(mix, SR, size=2.2, wet=.28, damp=5000)
    mix = high(mix.T, 35, SR).T
    # gentle bus compression
    lvl = np.abs(mix).max(1)
    lvl = low(lvl, 3, SR)
    g = 1 / np.maximum(1, (lvl / (np.percentile(lvl, 95) + 1e-9)) ** .4)
    mix *= g[:, None]
    save(OUT / f'{name}.wav', mix, SR, peak=.8)
    print(name, f'{len(mix) / SR:.0f}s')


# ---- the tunes (all original) -----------------------------------------------------------------
JIG = {
    'A': "dfa afd|ecA ABc|dfa agf|edc d3|dfa afd|gbg fag|fed ecA|Bcd d3|",
    'B': "a3 agf|g3 gfe|fga afd|ecA ABc|d2f a2f|gfg bag|fed ecA|d3 d3|",
}
REEL = {
    'A': "GBdB GBdB|cAFA cAFA|GBdg fded|cAFA G2 GA|Bdgd edgd|Bdgd e2 ef|gfed cAFA|BGAF G4|",
    'B': "g2 bg dgbg|f2 af dfaf|g2 bg dgbg|afge d2 dc|BGBd gdBG|AFAc fcAF|GBdg fdcA|BGAF G4|",
}
AIR = {
    'A': "A2 c2 e2|d4 c2|B2 G2 A2|E6|A2 c2 e2|g3 f e2|d2 B2 G2|A6|",
    'B': "e2 a2 g2|e4 d2|c2 e2 d2|B6|c2 B2 A2|G2 E2 G2|A2 B2 G2|A6|",
}
WALTZ = {
    'A': "D2 G2 B2|d4 B2|c2 B2 A2|B4 G2|E2 G2 c2|e4 c2|B2 A2 G2|A6|D2 G2 B2|d4 g2|f2 e2 d2|c4 A2|B2 d2 c2|A2 F2 A2|G12|",
    'B': "B2 d2 g2|g4 f2|e2 g2 e2|d6|c2 e2 g2|b4 a2|g2 f2 e2|d6|B2 d2 g2|g4 a2|b2 a2 g2|e4 c2|B2 d2 c2|A2 F2 A2|G12|",
}

if __name__ == '__main__':
    for f in OUT.glob('*.wav'):
        f.unlink()
    # dotted crotchet = 112
    e = 60 / 112 / 3
    g = ['guitar', 'bodhran']
    render('1_the_wee_coo_jig', JIG, 'D', 62, False, e, 6, [
        ('A', 'fiddle', ['guitar']), ('A', 'fiddle', ['guitar']),
        ('B', 'fiddle', g), ('B', 'fiddle', g + ['double']),
        ('A', 'whistle', g + ['fiddle2']), ('A', 'whistle', g + ['fiddle2']),
        ('B', 'fiddle', g + ['double']), ('B', 'fiddle', g + ['double']),
    ], JIG)
    e = 60 / 108 / 2
    render('2_hamishs_reel', REEL, 'G', 55, False, e, 8, [
        ('A', 'whistle', ['guitar']), ('A', 'whistle', ['guitar', 'bodhran']),
        ('B', 'whistle', g), ('B', 'whistle', g + ['fiddle2']),
        ('A', 'fiddle', g + ['double']), ('A', 'fiddle', g + ['double']),
        ('B', 'fiddle', g + ['double']), ('B', 'fiddle', g + ['double']),
    ], REEL)
    e = 60 / 60 / 2
    render('3_heather_on_the_brae', AIR, 'Am', 57, True, e, 6, [
        ('A', 'whistle', ['harp', 'drone']), ('A', 'whistle', ['harp', 'drone']),
        ('B', 'fiddle', ['harp', 'drone']), ('A', 'whistle', ['harp', 'drone', 'fiddle2']),
    ], AIR)
    e = 60 / 132 / 2
    render('4_the_bothy_waltz', WALTZ, 'G', 55, False, e, 6, [
        ('A', 'fiddle', ['waltz']), ('B', 'fiddle', ['waltz']),
        ('A', 'whistle', ['waltz', 'fiddle2']), ('B', 'fiddle', ['waltz', 'double']),
    ], WALTZ)
