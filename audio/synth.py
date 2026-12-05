"""Tiny additive synth used to make every sound in Sort Them Highlands. numpy + scipy only."""
import wave
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)


def t_(dur, sr=None):
    return np.arange(int(dur * (sr or SR))) / (sr or SR)


def env(n, a=.01, r=.1, sr=None, curve=2.0):
    """Attack/release envelope over n samples."""
    sr = sr or SR
    e = np.ones(n)
    na, nr = max(1, int(a * sr)), max(1, int(r * sr))
    na, nr = min(na, n), min(nr, n)
    e[:na] = np.linspace(0, 1, na) ** 1.5
    e[n - nr:] *= np.linspace(1, 0, nr) ** curve
    return e


def decay(n, tau, sr=None):
    return np.exp(-np.arange(n) / ((sr or SR) * tau))


def phase(freq, sr=None):
    """Running phase (radians) for a frequency that may change every sample."""
    return 2 * np.pi * np.cumsum(np.broadcast_to(freq, np.shape(freq))) / (sr or SR)


def noise(n):
    return rng.standard_normal(n)


def band(x, lo, hi, sr=None, order=2):
    sr = sr or SR
    hi = min(hi, sr / 2 * .95)
    b, a = signal.butter(order, [lo / (sr / 2), hi / (sr / 2)], 'band')
    return signal.lfilter(b, a, x)


def low(x, f, sr=None, order=2):
    sr = sr or SR
    b, a = signal.butter(order, min(f, sr / 2 * .95) / (sr / 2))
    return signal.lfilter(b, a, x)


def high(x, f, sr=None, order=2):
    sr = sr or SR
    b, a = signal.butter(order, f / (sr / 2), 'high')
    return signal.lfilter(b, a, x)


def sine_sweep(f0, f1, dur, sr=None, curve='exp'):
    n = int(dur * (sr or SR))
    f = np.geomspace(f0, f1, n) if curve == 'exp' else np.linspace(f0, f1, n)
    return np.sin(phase(f, sr))


def at(buf, x, t, sr=None):
    """Mix x into buf starting at t seconds (grows nothing; clips at the end)."""
    i = int(t * (sr or SR))
    if i >= len(buf):
        return buf
    m = min(len(x), len(buf) - i)
    if buf.ndim == 2:
        buf[i:i + m] += x[:m] if x.ndim == 2 else x[:m, None]
    else:
        buf[i:i + m] += x[:m]
    return buf


def voice(f0, formants, dur, sr=None, harmonics=48, tilt=1.1, breath=.04):
    """Harmonic voice. f0: array per sample; formants: list of (F array, bandwidth, gain).
    Each harmonic is weighted by the formant curve at its own frequency, so vowels can glide."""
    sr = sr or SR
    n = int(dur * sr)
    f0 = np.broadcast_to(f0, (n,)).astype(float)
    ph = phase(f0, sr)
    out = np.zeros(n)
    for k in range(1, harmonics + 1):
        fk = f0 * k
        if fk.min() > sr * .45:
            break
        g = np.zeros(n)
        for F, B, A in formants:
            g += A / (1 + ((fk - F) / B) ** 2)
        g *= k ** -tilt * (fk < sr * .45)
        out += g * np.sin(k * ph + k * .7)
    hiss = band(noise(n), 500, 3500, sr) * breath
    return out / (np.abs(out).max() + 1e-9) + hiss


def bell(f, dur, sr=None, partials=((1, 1, 1), (2.76, .5, .6), (5.4, .25, .35), (8.93, .12, .2)), bright=1.0):
    """Struck bell: inharmonic partials (ratio, amp, decay mult)."""
    sr = sr or SR
    n = int(dur * sr)
    out = np.zeros(n)
    for r, a, d in partials:
        if f * r > sr * .45:
            continue
        out += a * bright ** (r > 1) * np.sin(phase(np.full(n, f * r), sr)) * decay(n, dur * .3 * d, sr)
    out *= env(n, .002, .02, sr)
    return out


def cowbell(f, dur, sr=None):
    # two square-ish oscillators through a band filter: the classic hollow clank
    sr = sr or SR
    n = int(dur * sr)
    t = np.arange(n) / sr
    x = np.sign(np.sin(2 * np.pi * f * t)) + np.sign(np.sin(2 * np.pi * f * 1.48 * t))
    x = band(x, f * .8, f * 4, sr, 2)
    return x * (decay(n, .05, sr) * .7 + decay(n, dur * .35, sr) * .3) * env(n, .001, .03, sr)


def pluck(f, dur, sr=None, bright=.6, harmonics=24):
    """Plucked string: harmonics decaying faster the higher they go."""
    sr = sr or SR
    n = int(dur * sr)
    out = np.zeros(n)
    ph = phase(np.full(n, f), sr)
    for k in range(1, harmonics + 1):
        if f * k > sr * .45:
            break
        a = (1 / k) * bright ** (k - 1) * (1.0 if k % 7 else .3)
        out += a * np.sin(k * ph) * decay(n, .9 / (1 + .35 * k) * min(1, 220 / f) ** .4, sr)
    out *= env(n, .002, .05, sr)
    return out


def thump(f0, f1, dur, sr=None, click=.3):
    sr = sr or SR
    n = int(dur * sr)
    x = sine_sweep(f0, f1, dur, sr) * decay(n, dur * .3, sr)
    c = low(noise(n), 2500, sr) * decay(n, .006, sr) * click
    return (x + c) * env(n, .001, .02, sr)


def reverb(x, sr=None, size=1.2, wet=.25, damp=4000, seed=3):
    """Convolution with a made-up room: decaying, darkening noise."""
    sr = sr or SR
    r = np.random.default_rng(seed)
    n = int(size * sr)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / (sr * size / 6))
    ir = low(ir, damp, sr)
    ir[:int(.012 * sr)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    if x.ndim == 1:
        w = signal.fftconvolve(x, ir)[:len(x)]
        return x * (1 - wet * .5) + w * wet
    out = np.empty_like(x)
    for c in range(x.shape[1]):
        ir2 = np.roll(ir, int(c * .007 * sr))
        out[:, c] = x[:, c] * (1 - wet * .5) + signal.fftconvolve(x[:, c], ir2)[:len(x)] * wet
    return out


def tail(x, secs=.4, sr=None):
    """Room for a reverb tail."""
    pad = np.zeros((int(secs * (sr or SR)),) + x.shape[1:])
    return np.concatenate([x, pad])


def loopable(x, fade, sr=None):
    """Crossfade the end over the start so it loops without a click. Returns len(x)-fade samples."""
    nf = int(fade * (sr or SR))
    body = x[:-nf].copy()
    w = np.linspace(0, 1, nf)
    if x.ndim == 2:
        w = w[:, None]
    body[:nf] = body[:nf] * w + x[-nf:] * (1 - w)
    return body


def norm(x, peak=.9):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x


def save(path, x, sr=None, peak=.9):
    sr = sr or SR
    x = norm(np.asarray(x, float), peak)
    # tiny fades so nothing clicks
    nf = min(64, len(x) // 4)
    if nf:
        f = np.linspace(0, 1, nf)
        if x.ndim == 2:
            f = f[:, None]
        x[:nf] *= f
        x[-nf:] *= f[::-1]
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1 if x.ndim == 1 else x.shape[1])
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
