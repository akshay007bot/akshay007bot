"""Original score + sound design for the VOM Standard reel (120 BPM, no samples, fully royalty-free).

Usage: python score.py <seconds> <out.wav>
Hit points are fixed to the edit in build_reel.py (beat = 0.5 s).
"""
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 40.0
OUT = sys.argv[2] if len(sys.argv) > 2 else 'out/score.wav'
N = int(SR * DUR)
rng = np.random.default_rng(6)
L = np.zeros(N); R = np.zeros(N)

STATIONS = [6, 10, 14, 18, 22, 26, 30]          # station starts
WHIPS = [8, 12, 16, 20, 23, 24, 25, 28, 32, 1, 1.5, 2, 2.5]   # cuts inside sections
IMPACTS = [4.0, 34.0, 36.0]
END_MUSIC = 36.0


def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)


def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[:N - i]
    if i < 0: sig = sig[-i:]; i = 0
    L[i:i + len(sig)] += sig * gain * np.sqrt((1 - pan) / 2) * 1.414
    R[i:i + len(sig)] += sig * gain * np.sqrt((1 + pan) / 2) * 1.414


def tt(d): return np.arange(int(d * SR)) / SR


# ---------- instruments ----------
def kick(big=False):
    t = tt(0.6 if big else 0.4)
    f = 42 + 140 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * (5 if big else 9))
    click = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 300) * 0.25
    return np.tanh(1.6 * (s + click))


def hat(open_=False):
    t = tt(0.18 if open_ else 0.05)
    return hp(rng.standard_normal(len(t)), 7000, 4) * np.exp(-t * (25 if open_ else 110))


def clap():
    t = tt(0.3)
    n = bp(rng.standard_normal(len(t)), 900, 5000)
    env = np.exp(-t * 18)
    for d in (0.0, 0.011, 0.022):
        env += 0.6 * np.exp(-np.maximum(t - d, 0) * 160) * (t >= d)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.4
    return (n * env + body) * 0.6


def braam(root=38):
    """Low brass-like impact with pitch drop + sub + noise burst."""
    t = tt(3.2)
    s = np.zeros_like(t)
    for m, g in ((root, 1), (root + 7, .5), (root + 12, .45), (root - 12, .7)):
        f = hz(m) * (1 + 0.04 * np.exp(-t * 3))
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = sum(np.sin(k * ph) / k for k in range(1, 9))
        s += g * saw
    s = lp(s, 900) * np.exp(-t * 1.1) * np.minimum(1, t / 0.01)
    sub = np.sin(2 * np.pi * np.cumsum(45 * (1 + .6 * np.exp(-t * 6))) / SR) * np.exp(-t * 1.4)
    burst = lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 7) * .5
    return np.tanh(1.3 * (0.5 * s + 0.9 * sub + burst))


def riser(d):
    t = tt(d)
    n = rng.standard_normal(len(t))
    out = np.zeros_like(t); seg = int(0.02 * SR)
    for i in range(0, len(t), seg):            # sweeping band-pass, chunked
        k = i / len(t); c = 300 + 7000 * k ** 2
        out[i:i + seg] = bp(n[max(0, i - 2000):i + seg], c * .7, min(c * 1.4, 20000))[-len(n[i:i + seg]):]
    tone = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (2 * t / d)) / SR) * 0.25
    return (out + tone) * (t / d) ** 2.2


def whoosh(d=0.4):
    t = tt(d); n = rng.standard_normal(len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * (t / d)
    return bp(n, 400, 4500) * env


def tick():
    """Precision click (torque-wrench style): short inharmonic metallic transient."""
    t = tt(0.25)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dcy) for f, dcy in ((2350, 45), (3710, 60), (5230, 80), (1180, 35)))
    s += hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 400) * 2
    return s / 3


def key_drop():
    """Car key landing on a hard surface: two bounces + jingle."""
    out = np.zeros(int(0.9 * SR))
    for d, g in ((0.0, 1.0), (0.11, 0.55), (0.19, 0.3)):
        t = tt(0.6)
        s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dc) for f, dc in ((3100, 22), (4870, 30), (6650, 38), (1920, 18), (8200, 55)))
        s += hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 250) * 2.5
        i = int(d * SR); out[i:i + len(t)] += g * s[:len(out) - i] / 3
    return out


def scan(d=1.2):
    t = tt(d)
    f = 600 + 1800 * t / d
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.12
    return s * np.sin(np.pi * t / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 16 * t))


# ---------- music bed ----------
BEAT = 0.5
# D minor: Dm - Bb - F - C per 4 s (one station), roots for bass
CH = [[50, 53, 57], [46, 50, 53], [53, 57, 60], [48, 52, 55]]
t_all = np.arange(N) / SR
pad = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N)
for i in range(int(DUR // 4) + 1):
    t0 = i * 4.0
    if t0 >= END_MUSIC + 4: break
    c = CH[i % 4]
    s, e = int(t0 * SR), min(int((t0 + 4) * SR), N)
    t = t_all[s:e] - t0
    env = np.minimum(1, t / 0.4) * np.minimum(1, (4 - t) / 0.3)
    for m in c:
        for det in (-0.08, 0.0, 0.08):
            ph = 2 * np.pi * hz(m) * (1 + det / 100) * t
            pad[s:e] += env * (np.sin(ph) + .3 * np.sin(2 * ph) + .1 * np.sin(3 * ph)) / 9
    if t0 >= 4.0 and t0 < END_MUSIC:
        fb = hz(c[0] - 24)
        gate = np.exp(-((t % 0.25) * 10))                     # 8th-note pulse
        b = np.sin(2 * np.pi * fb * t) + .45 * np.sin(4 * np.pi * fb * t) + .2 * np.sin(6 * np.pi * fb * t)
        bass[s:e] += env * gate * b * 0.5
    if t0 >= 6.0 and t0 < END_MUSIC:                        # 16th-note pluck arp
        notes = [c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 24]
        for k in range(16):
            ts = k * 0.25 / 1.0 * 1.0
            ts = k * 0.25
            if ts >= 4: break
            m = notes[k % 4]
            pt = tt(0.22)
            pl = (np.sin(2 * np.pi * hz(m) * pt) + .3 * np.sin(4 * np.pi * hz(m) * pt)) * np.exp(-pt * 16)
            j = s + int(ts * SR)
            arp[j:j + len(pl)] += pl[:max(0, N - j)]

pad = lp(pad, 1800) * 0.55
arp = lp(arp, 3500)
# hook: filtered pad only (dark), opens up at 4.0
open_env = np.clip((t_all - 3.0) / 1.0, 0, 1)
pad = pad * (0.5 + 0.5 * open_env)
# fade music bed out into end card
bed_fade = np.clip((END_MUSIC + 0.05 - t_all) / 0.05, 0, 1)

# sidechain ducking from kicks
duck = np.ones(N)
kick_times = [b * BEAT for b in range(int(4.0 / BEAT), int(END_MUSIC / BEAT))]
for kt in kick_times:
    i = int(kt * SR); d = tt(0.35)
    duck[i:i + len(d)] = np.minimum(duck[i:i + len(d)], 1 - 0.55 * np.exp(-d * 9)[:max(0, N - i)])

bedL = (pad + bass * 0.9 + arp * 0.18) * duck * bed_fade
bedR = (pad + bass * 0.9) * duck * bed_fade
# ping-pong delay on arp for width
dly = int(0.375 * SR)
arpd = np.zeros(N); arpd[dly:] = arp[:-dly] * 0.35
bedR += arp * 0.12 * duck * bed_fade + arpd * 0.18 * duck * bed_fade
L += bedL * 0.8; R += bedR * 0.8

# ---------- drums ----------
# hook heartbeat
for b in (0.5, 1.5, 2.5):
    add(kick(), b, 0.55)
for kt in kick_times:
    add(kick(big=(kt in STATIONS)), kt, 0.85)
for b in range(int(6 / 0.25), int(END_MUSIC / 0.25)):
    t = b * 0.25
    if b % 2: add(hat(), t, 0.10 + (0.05 if t >= 22 else 0), pan=0.3)
    if b % 4 == 2 and t >= 14: add(hat(True), t, 0.05, pan=-0.3)
for b in range(int(14 / BEAT), int(END_MUSIC / BEAT)):
    t = b * BEAT
    if b % 2 == 1 and t >= 22: add(clap(), t, 0.42)
    elif b % 4 == 3 and t >= 14: add(clap(), t, 0.25)
# fill into the drop of station 05 and the final hit
for k, t in enumerate(np.arange(21.0, 22.0, 0.125)): add(kick(), t, 0.25 + 0.05 * k)
for k, t in enumerate(np.arange(33.0, 34.0, 0.125)): add(clap(), t, 0.15 + 0.04 * k)

# ---------- sound design ----------
add(key_drop(), 0.02, 0.9)
add(riser(1.5), 2.5, 0.38)
add(riser(2.0), 32.0, 0.30)
for t in IMPACTS: add(braam(), t, 0.75 if t != 36.0 else 0.95)
for t in STATIONS: add(tick(), t + 0.02, 0.55, pan=0.15)
for t in WHIPS: add(whoosh(0.32), t - 0.28, 0.22, pan=-0.2 if int(t * 2) % 2 else 0.2)
for t in (22, 23, 24, 25): add(tick(), t + 0.25, 0.35, pan=-0.25)          # wrench clicks on THE WORK
add(scan(1.4), 26.3, 0.3); add(scan(1.4), 28.3, 0.25)
add(whoosh(0.5), 5.6, 0.3)

# end card resolve: D major chord, long tail
t = tt(DUR - 36.0)
res = np.zeros_like(t)
for m in (50, 54, 57, 62, 38):
    for det in (-0.1, 0.1):
        ph = 2 * np.pi * hz(m) * (1 + det / 100) * t
        res += (np.sin(ph) + .25 * np.sin(2 * ph)) / 10
res = lp(res, 2200) * np.minimum(1, t / 0.08) * np.exp(-t * 0.45)
res *= np.clip((DUR - 36.0 - t) / 1.2, 0, 1)
add(res, 36.0, 0.9)

# ---------- master ----------
mix = np.stack([L, R], 1)
mix = hp(mix.T, 28).T
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
fade = np.clip((DUR - t_all) / 0.4, 0, 1) * np.clip(t_all / 0.005, 0, 1)
mix *= fade[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
wavfile.write(OUT, SR, (mix * 0.89 * 32767).astype(np.int16))
print('score', OUT, DUR)
