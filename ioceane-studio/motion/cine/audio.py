"""Original synthesised film score + sound design (licence-safe, no samples).
score(dur, **opts) -> stereo float array at 48 kHz; sfx(name, **kw) -> mono array."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
rng = np.random.default_rng(7)
lp = lambda x, f, o=2: sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f, o=2: sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def ramp(t, a, b): return np.clip((t - a) / max(1e-6, b - a), 0, 1)
def reverb(x, sec=2.8, mix=.35, seed=3):
    r = np.random.default_rng(seed); n = int(sec * SR); ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / sec)
    ir = lp(ir, 6000); ir /= np.abs(ir).sum() ** .5 * 6
    w = fftconvolve(x, ir)[:len(x)]; return x * (1 - mix) + w * mix
CHORDS = {'tension': [0, 3, 7, 10], 'warm': [0, 4, 7, 11], 'hope': [0, 4, 7, 14], 'dark': [0, 3, 6, 10]}
def score(dur, root=55.0, mood='tension', bpm=None, tick=None, pulse=None, shepard=None, hits=(), silence=(), swell=(), resolve=None,
          piano=(), level=1.0, tick_fast=None):
    N = int(dur * SR); t = np.arange(N) / SR; L = np.zeros(N); R = np.zeros(N)
    iv = CHORDS[mood]
    # drone: root + fifth, detuned saws, filter breathing
    saw = lambda f, ph: 2 * ((t * f + ph) % 1) - 1
    dr = sum(saw(root * m * (1 + d), rng.random()) for m in (1, 1.5, 2) for d in (-.002, .0015))
    sw = np.ones(N) * .35
    for a, b in swell: sw += .65 * np.clip(1 - np.abs(t - b) / max(.1, b - a), 0, 1) ** 1.5
    dr = lp(dr, 380) * .05 * sw
    # pad: chord tones two octaves up, slow attack
    pad = np.zeros(N)
    for k in iv:
        f = root * 4 * 2 ** (k / 12)
        for d in (-.003, .003): pad += np.sin(2 * np.pi * f * (1 + d) * t + rng.random() * 6)
    pad = pad * .018 * ramp(t, 0, 3.5) * sw
    mix = dr + pad
    if pulse:
        a, b = pulse; beat = 60 / (bpm or 100) / 2; env = np.exp(-((t % beat) / beat) * 5) * ((t >= a) & (t < b)) * ramp(t, a, a + 2)
        mix += lp(saw(root, 0), 500) * env * .09
    if tick:
        a, b = tick; per = 60 / (bpm or 60)
        for bt in np.arange(a, b, per): _add(mix, sfx('tick') * .5, bt)
        if tick_fast:
            fa, fb = tick_fast
            for bt in np.arange(fa, fb, per / 2): _add(mix, sfx('tick') * .35, bt + per / 4)
    if shepard:
        a, b = shepard; m = (t >= a) & (t < b); x = np.zeros(N); ph = np.zeros(N)
        for o in range(6):
            pos = ((t - a) / 6 + o / 6) % 1; f = 55 * 2 ** (pos * 6); amp = np.exp(-((pos - .5) ** 2) / .06)
            x += np.sin(2 * np.pi * np.cumsum(f) / SR) * amp
        mix += x * m * .02 * ramp(t, a, b) ** 1.3
    for h in hits: _add(mix, sfx('braam') * .6, h)
    for p in piano:
        tt, semi = p; f = root * 8 * 2 ** (semi / 12); n = int(3 * SR); u = np.arange(n) / SR
        _add(mix, (np.sin(2 * np.pi * f * u) + .3 * np.sin(4 * np.pi * f * u) + .1 * np.sin(6 * np.pi * f * u)) * np.exp(-u * 1.6) * .05, tt)
    if resolve is not None:
        e = ramp(t, resolve, resolve + .08) * np.exp(-np.clip(t - resolve, 0, None) * .45)
        ch = sum(np.sin(2 * np.pi * root * 2 * 2 ** (k / 12) * t) for k in [0, 7, 12] + [iv[1] + 12])
        mix += ch * e * .03 + lp(saw(root / 2, 0), 200) * e * .05
    for a, b in silence:
        mix *= 1 - ((t >= a) & (t < b))
    mix = reverb(mix, 3.2, .38)
    for a, b in silence:   # keep the cut to silence clean (reverb tail allowed only after)
        mix *= 1 - ((t >= a) & (t < b)) * .97
    mix *= np.clip(t / .3, 0, 1) * np.clip((dur - t) / 1.2, 0, 1) * level
    L = mix + reverb(mix, 1.2, .5, 9) * .15; R = mix + reverb(mix, 1.3, .5, 11) * .15
    return np.stack([L, R], 1)
def _add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf) or i + len(x) <= 0: return
    j = max(0, -i); x = x[j:]; i = max(0, i); n = min(len(x), len(buf) - i); buf[i:i + n] += x[:n]
def sfx(name, dur=1.0):
    u = lambda s: np.arange(int(s * SR)) / SR
    if name == 'tick':
        x = u(.06); return bp(rng.standard_normal(len(x)), 2500, 7000) * np.exp(-x * 90) * .8 + np.sin(2 * np.pi * 1900 * x) * np.exp(-x * 120) * .3
    if name == 'click':   # torque wrench break-over
        x = u(.25); c = bp(rng.standard_normal(len(x)), 1200, 9000) * np.exp(-x * 60)
        return (c + np.sin(2 * np.pi * 180 * x) * np.exp(-x * 30) * .6 + np.sin(2 * np.pi * 3400 * x) * np.exp(-x * 80) * .3) * 1.1
    if name == 'braam':
        x = u(3.2); f = 41.2; s = sum(2 * ((x * f * m * (1 + d)) % 1) - 1 for m in (1, 2, 3) for d in (-.004, .004))
        return lp(s, 900) * (1 - np.exp(-x * 30)) * np.exp(-x * 1.1) * .18
    if name == 'boom':
        x = u(2.5); return (np.sin(2 * np.pi * (30 + 60 * np.exp(-x * 6)) * x) * np.exp(-x * 2.2) + lp(rng.standard_normal(len(x)), 200) * np.exp(-x * 5) * .5) * .9
    if name == 'whoosh':
        x = u(dur); e = np.sin(np.pi * x / dur) ** 2; n = rng.standard_normal(len(x))
        return sosfilt(butter(2, [300, 3000], 'band', fs=SR, output='sos'), n) * e * .5
    if name == 'riser':
        x = u(dur); return hp(rng.standard_normal(len(x)), 800) * (x / dur) ** 2.5 * .35
    if name == 'rain':
        x = u(dur); n = rng.standard_normal(len(x)); drops = (rng.random(len(x)) > .9993) * rng.random(len(x))
        return lp(hp(n, 400), 5000) * .09 + bp(np.convolve(drops, np.exp(-np.arange(200) / 30), 'same'), 1500, 6000) * .5
    if name == 'room':
        x = u(dur); return lp(rng.standard_normal(len(x)), 180) * .12 + np.sin(2 * np.pi * 50 * x) * .004
    if name == 'crackle':
        x = u(dur); n = rng.standard_normal(len(x)) * (rng.random(len(x)) > .7); return bp(n, 1500, 5000) * .25 * (1 + .5 * np.sin(2 * np.pi * 7 * x))
    if name == 'squelch':
        x = u(.22); return bp(rng.standard_normal(len(x)), 1000, 6000) * np.exp(-x * 8) * .6 + np.sin(2 * np.pi * 2100 * x) * np.exp(-x * 25) * .1
    if name == 'buzz':     # phone vibrate x2
        x = u(.9); g = ((x % .45) < .3).astype(float); return np.sin(2 * np.pi * 165 * x) * (1 + .5 * np.sin(2 * np.pi * 330 * x)) * g * .25
    if name == 'ding':
        x = u(1.4); return (np.sin(2 * np.pi * 1318 * x) + .5 * np.sin(2 * np.pi * 1975 * x)) * np.exp(-x * 4) * .18
    if name == 'ring':
        x = u(dur); g = ((x % 3) < 1.6).astype(float); return (np.sin(2 * np.pi * 440 * x) + np.sin(2 * np.pi * 480 * x)) * g * .07
    if name == 'heart':
        x = u(.9); b = lambda s: np.sin(2 * np.pi * 55 * (x - s)) * np.exp(-np.clip(x - s, 0, None) * 18) * (x >= s)
        return lp(b(0) + .7 * b(.22), 150) * 1.4
    if name == 'rewind':
        x = u(dur); f = 300 + 2400 * (x / dur) ** 1.5; return np.sin(2 * np.pi * np.cumsum(f) / SR) * .06 + hp(rng.standard_normal(len(x)), 2000) * .05 * (x / dur)
    if name == 'breath':
        x = u(1.6); return bp(rng.standard_normal(len(x)), 300, 2500) * np.sin(np.pi * x / 1.6) ** 2 * .12
    if name == 'paper':
        x = u(.6); return bp(rng.standard_normal(len(x)), 2000, 8000) * (rng.random(len(x)) > .5) * np.exp(-x * 4) * .25
    if name == 'kettle':
        x = u(dur); return bp(rng.standard_normal(len(x)), 2500, 4000) * ramp(x, 0, dur) * .05
    if name == 'birds':
        x = u(dur); y = np.zeros(len(x))
        for s in np.arange(.3, dur - .4, .7):
            i = int(s * SR); m = int(.12 * SR); v = np.arange(m) / SR
            f = 3200 + 1500 * np.sin(2 * np.pi * 18 * v); y[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * v / .12) * .05 * rng.random()
        return y
    if name == 'plate':   # gym plate clank
        x = u(1.2); return (np.sin(2 * np.pi * 620 * x) + .6 * np.sin(2 * np.pi * 1530 * x) + .4 * np.sin(2 * np.pi * 2710 * x)) * np.exp(-x * 5) * .2 + bp(rng.standard_normal(len(x)), 800, 5000) * np.exp(-x * 40) * .4
    raise ValueError(name)
