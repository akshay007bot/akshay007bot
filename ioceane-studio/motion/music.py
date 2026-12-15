"""Original synthesised music bed + sound design (licence-safe). Moods: dark | warm | bright | luxe.
music.py out.wav --dur 34 --bpm 100 --mood warm --hits 0.1,3.2,30 --whoosh 3.1,8.0 --drop 3.0
"""
import argparse, numpy as np, soundfile as sf, subprocess
from scipy.signal import butter, sosfilt
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--dur', type=float); ap.add_argument('--bpm', type=float, default=100)
ap.add_argument('--mood', default='dark'); ap.add_argument('--hits', default=''); ap.add_argument('--whoosh', default=''); ap.add_argument('--drop', type=float, default=3)
a = ap.parse_args(); sr = 48000; D = a.dur; N = int(D * sr); t = np.arange(N) / sr; rng = np.random.default_rng(11)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=sr, output='sos'), x)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], 'band', fs=sr, output='sos'), x)
saw = lambda f, ph=0: 2 * ((t * f + ph) % 1) - 1
MOODS = {  # roots (Hz) and chord tones per bar-pair
 'dark':  ([73.42, 58.27, 87.31, 65.41], [[293.66, 349.23, 440], [233.08, 293.66, 349.23], [261.63, 349.23, 440], [261.63, 329.63, 392]], 1.0, 1400),
 'warm':  ([73.42, 61.74, 98.0, 110.0], [[293.66, 369.99, 440], [246.94, 293.66, 369.99], [293.66, 392, 493.88], [277.18, 329.63, 440]], .55, 1900),
 'bright':([82.41, 110.0, 73.42, 98.0], [[329.63, 415.3, 493.88], [329.63, 440, 554.37], [293.66, 369.99, 440], [293.66, 392, 493.88]], .85, 2600),
 'luxe':  ([65.41, 55.0, 87.31, 98.0], [[261.63, 329.63, 392, 493.88], [220, 261.63, 329.63, 392], [261.63, 349.23, 440, 523.25], [246.94, 293.66, 392, 440]], .4, 1600)}
roots, chords, kick_amt, pad_lp = MOODS[a.mood]
beat = 60 / a.bpm; idx = ((t // (8 * beat)).astype(int)) % 4
pad = np.zeros(N); sub = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N)
for c in range(4):
    m = lp((idx == c).astype(float), 3)
    for f in chords[c]:
        for d in (-.12, .12): pad += m * saw(f * (1 + d / 100), rng.random())
    sub += m * np.sin(2 * np.pi * roots[c] * t); bass += m * lp(saw(roots[c] * 2), 420)
    step = ((t // (beat / 2)).astype(int)) % len(chords[c]); f = np.array(chords[c])[step] * 2
    arp += m * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-((t % (beat / 2)) / (beat / 2)) * 6)
pad = lp(pad, pad_lp) * .05; bass *= np.exp(-((t % (beat / 2)) / (beat / 2)) * 4) * .2; arp *= .05
kick = np.zeros(N); snare = np.zeros(N)
for k, bt in enumerate(np.arange(0, D, beat)):
    i = int(bt * sr); L = int(.35 * sr)
    if i + L > N: break
    tt = np.arange(L) / sr; kick[i:i + L] += np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 9)
    if k % 2: snare[i:i + L] += bp(rng.standard_normal(L), 1500, 6000) * np.exp(-tt * 18) * .35
hat = hp(rng.standard_normal(N), 7500) * np.exp(-((t % (beat / 4)) / (beat / 4)) * 32) * .04
def env(s, e, fi=.4, fo=.8): return ((t >= s) & (t < e)) * np.clip((t - s) / fi, 0, 1) * np.clip((e - t) / fo, 0, 1)
intro, main = env(0, a.drop, .05, .1), env(a.drop, D, .05, 1.8)
mix = sub * .16 * (intro + main) + pad * (intro * .7 + main) + arp * (intro * .6 + main) + bass * main + (kick * .45 + snare * .3) * kick_amt * main + hat * main
def riser(e, L=1.4, amp=.07):
    x = np.zeros(N); i0, i1 = int(max(0, e - L) * sr), int(e * sr); tt = np.linspace(0, 1, i1 - i0); x[i0:i1] = hp(rng.standard_normal(i1 - i0), 900) * tt ** 2 * amp; return x
def hit(at, amp=.4):
    x = np.zeros(N); i = int(at * sr); L = min(int(2.2 * sr), N - i); tt = np.arange(L) / sr
    x[i:i + L] = (np.sin(2 * np.pi * (38 + 70 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 2.4) + lp(rng.standard_normal(L), 2500) * np.exp(-tt * 7) * .35) * amp; return x
def whoosh(at, amp=.11, L=.5):
    x = np.zeros(N); i = int(max(0, at - L * .6) * sr); n = min(int(L * sr), N - i); tt = np.linspace(0, 1, n)
    nz = rng.standard_normal(n); y = np.zeros(n)
    for k in range(8): s = slice(k * n // 8, (k + 1) * n // 8); f = 400 + 3500 * (k / 7); y[s] = bp(nz[s], f, f * 1.8)
    x[i:i + n] = y * np.sin(np.pi * tt) ** 2 * amp; return x
mix += riser(a.drop)
for h in filter(None, a.hits.split(',')): mix += hit(float(h))
for w in filter(None, a.whoosh.split(',')): mix += whoosh(float(w))
R = np.copy(mix); d = int(.014 * sr); R[d:] = mix[:-d] * .85 + mix[d:] * .15
st = np.stack([mix, R], 1); st /= np.abs(st).max() * 1.1
sf.write(a.out + '.raw.wav', st, sr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.out + '.raw.wav', '-af', 'aecho=0.8:0.6:70|140:0.2|0.12,highpass=f=30', a.out], check=True)
