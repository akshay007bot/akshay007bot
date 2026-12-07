"""Original, licence-safe music bed (synthesised, so no copyright risk). Dark cinematic pulse in D minor.

Usage: python music.py out.wav --dur 40 --hook-end 13.35 --drop-end 16.1 --main-end 34.7 --hats 24.1 --impacts 0.1,13.4,16.1,38.6 [--bpm 96]
Sections: 0..hook-end = tension (sub, ticks, soft pad, light bass from 5s); hook-end..drop-end = near-silence drop
(use it under the "twist" line); drop-end..main-end = full groove with kick (the reveal); then soft outro.
A riser leads into drop-end; impacts are low hits at the given times (put one on the logo reveal).
"""
import argparse, numpy as np, soundfile as sf, subprocess
from scipy.signal import butter, sosfilt
ap = argparse.ArgumentParser(); ap.add_argument('out')
for k, v in [('dur', 40), ('hook_end', 13.35), ('drop_end', 16.1), ('main_end', 34.7), ('hats', 24.1), ('bpm', 96)]:
    ap.add_argument('--' + k.replace('_', '-'), type=float, default=v)
ap.add_argument('--impacts', default='0.1,13.4,16.1,38.6'); a = ap.parse_args()
sr = 48000; D = a.dur; N = int(D * sr); t = np.arange(N) / sr; rng = np.random.default_rng(7)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=sr, output='sos'), x)
def seg(s, e, fi=.5, fo=.5): return ((t >= s) & (t < e)) * np.clip((t - s) / fi, 0, 1) * np.clip((e - t) / fo, 0, 1)
saw = lambda f, ph=0: 2 * ((t * f + ph) % 1) - 1
beat = 60 / a.bpm; idx = ((t // (8 * beat)).astype(int)) % 4
roots = [73.42, 58.27, 87.31, 65.41]; chords = [[293.66, 349.23, 440], [233.08, 293.66, 349.23], [261.63, 349.23, 440], [261.63, 329.63, 392]]
pad = np.zeros(N); sub = np.zeros(N); bass = np.zeros(N)
for c in range(4):
    m = lp((idx == c).astype(float), 3)
    for f in chords[c]:
        for d in (-.15, .15): pad += m * saw(f * (1 + d / 100), rng.random())
    sub += m * np.sin(2 * np.pi * roots[c] * t); bass += m * lp(saw(roots[c] * 2), 500)
pad = lp(pad, 1400) * .05; bass *= np.exp(-((t % (beat / 2)) / (beat / 2)) * 5) * .22
kick = np.zeros(N)
for bt in np.arange(0, D, beat):
    i = int(bt * sr); L = int(.35 * sr)
    if i + L > N: break
    tt = np.arange(L) / sr; kick[i:i + L] += np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 9)
hat = hp(rng.standard_normal(N), 7000) * np.exp(-((t % (beat / 4)) / (beat / 4)) * 30) * .05
tick = np.zeros(N)
for bt in np.arange(0, D, beat / 2):
    i = int(bt * sr); L = int(.03 * sr)
    if i + L < N: tick[i:i + L] += hp(rng.standard_normal(L), 3000) * np.exp(-np.arange(L) / sr * 200) * .12
I, Dr, M, O = seg(0, a.hook_end, .05, .15), seg(a.hook_end, a.drop_end, .05, .05), seg(a.drop_end, a.main_end, .05, 1.2), seg(a.main_end, D, .6, 1.5)
mix = sub * .18 * (I + Dr * .6 + M + O) + pad * (I * .6 + M + O * 1.2) + tick * I + bass * (M + seg(5, a.hook_end, .5, .1) * .5) + kick * .5 * M + hat * seg(a.hats, a.main_end, .5, 1)
def riser(s, e, amp):
    x = np.zeros(N); i0, i1 = int(s * sr), int(e * sr); tt = np.arange(i1 - i0) / sr
    x[i0:i1] = hp(rng.standard_normal(i1 - i0), 800) * (tt / tt[-1]) ** 2 * amp; return x
def impact(at, amp):
    x = np.zeros(N); i = int(at * sr); L = min(int(2.5 * sr), N - i); tt = np.arange(L) / sr
    x[i:i + L] = (np.sin(2 * np.pi * (38 + 60 * np.exp(-tt * 8)) * tt) * np.exp(-tt * 2.2) + lp(rng.standard_normal(L), 2500) * np.exp(-tt * 6) * .4) * amp; return x
mix += riser(a.drop_end - 1.5, a.drop_end, .08)
for k, at in enumerate(float(x) for x in a.impacts.split(',')): mix += impact(at, .45)
R = np.copy(mix); d = int(.012 * sr); R[d:] = mix[:-d] * .9 + mix[d:] * .1
st = np.stack([mix, R], 1); st /= np.abs(st).max() * 1.1
sf.write(a.out + '.raw.wav', st, sr)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.out + '.raw.wav', '-af', 'aecho=0.8:0.7:60|120:0.25|0.15,highpass=f=30', a.out], check=True)
print('music', a.out)
