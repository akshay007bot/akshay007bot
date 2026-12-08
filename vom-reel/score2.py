"""Original cinematic score + sound design + VO mix for the VOM Standard reel v2 (120 BPM, no samples).

make(plan, out_wav): plan = dict(dur, sections=[start...], end_card, cuts=[...], vo=[(t, wav_path)], hook_cuts=[...])
Everything is synthesised here, so there is nothing to license.
"""
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
rng = np.random.default_rng(11)


def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def tt(d): return np.arange(int(d * SR)) / SR


class Bus:
    def __init__(s, n): s.L = np.zeros(n); s.R = np.zeros(n); s.n = n
    def add(s, sig, t, g=1.0, pan=0.0):
        i = int(t * SR)
        if i >= s.n: return
        sig = sig[:s.n - i]
        s.L[i:i + len(sig)] += sig * g * np.sqrt(1 - pan)
        s.R[i:i + len(sig)] += sig * g * np.sqrt(1 + pan)
    def st(s): return np.stack([s.L, s.R])


def reverb_ir(d=2.6, damp=3000):
    t = tt(d)
    irs = []
    for k in range(2):
        n = rng.standard_normal(len(t)) * np.exp(-t * 6.9 / d)
        n = lp(n, damp) ; n[:int(.012 * SR)] *= 0
        irs.append(n / np.sqrt(np.sum(n ** 2)))
    return irs
IR = reverb_ir()
def verb(st, wet=0.3):
    return np.stack([fftconvolve(st[0], IR[0])[:st.shape[1]], fftconvolve(st[1], IR[1])[:st.shape[1]]]) * wet


# ---------- instruments ----------
def kick(big=False):
    t = tt(0.7 if big else 0.42)
    f = 40 + 150 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * (4.5 if big else 8.5))
    click = hp(rng.standard_normal(len(t)), 3500) * np.exp(-t * 320) * 0.22
    return np.tanh(1.7 * (s + click))

def hat(op=False):
    t = tt(0.2 if op else 0.05)
    return hp(rng.standard_normal(len(t)), 7500, 4) * np.exp(-t * (22 if op else 120))

def clap():
    t = tt(0.32); n = bp(rng.standard_normal(len(t)), 900, 6000)
    env = np.exp(-t * 16)
    for d in (0.0, 0.012, 0.024): env += 0.6 * np.exp(-np.maximum(t - d, 0) * 170) * (t >= d)
    return (n * env + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28) * 0.4) * 0.6

def braam(root=38, d=3.4):
    t = tt(d); s = np.zeros_like(t)
    for m, g in ((root, 1), (root + 7, .55), (root + 12, .5), (root - 12, .8), (root + 3, .25)):
        f = hz(m) * (1 + 0.035 * np.exp(-t * 3))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s += g * sum(np.sin(k * ph) / k for k in range(1, 10))
    s = lp(s, 1000) * np.exp(-t * 1.0) * np.minimum(1, t / 0.008)
    sub = np.sin(2 * np.pi * np.cumsum(46 * (1 + .7 * np.exp(-t * 6))) / SR) * np.exp(-t * 1.2)
    burst = lp(rng.standard_normal(len(t)), 2800) * np.exp(-t * 6) * .5
    return np.tanh(1.25 * (0.5 * s + 0.95 * sub + burst))

def riser(d):
    t = tt(d); n = rng.standard_normal(len(t)); out = np.zeros_like(t); seg = int(0.02 * SR)
    for i in range(0, len(t), seg):
        c = 300 + 8000 * (i / len(t)) ** 2
        out[i:i + seg] = bp(n[max(0, i - 2000):i + seg], c * .7, min(c * 1.4, 20000))[-len(n[i:i + seg]):]
    tone = np.sin(2 * np.pi * np.cumsum(98 * 2 ** (2 * t / d)) / SR) * 0.28
    return (out + tone) * (t / d) ** 2.4

def reverse_swell(d=1.2, root=50):
    t = tt(d); s = sum(np.sin(2 * np.pi * hz(m) * t) for m in (root, root + 3, root + 7, root + 12)) / 4
    return lp(s, 2500) * (t / d) ** 3

def whoosh(d=0.4):
    t = tt(d); env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * (t / d)
    return bp(rng.standard_normal(len(t)), 350, 5000) * env

def tick():
    t = tt(0.3)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dc) for f, dc in ((2350, 42), (3710, 58), (5230, 78), (1180, 30)))
    return (s + hp(rng.standard_normal(len(t)), 4000) * np.exp(-t * 420) * 2) / 3

def key_drop():
    out = np.zeros(int(0.9 * SR))
    for d, g in ((0.0, 1.0), (0.11, 0.5), (0.19, 0.28)):
        t = tt(0.6)
        s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * dc) for f, dc in ((3100, 22), (4870, 30), (6650, 38), (1920, 18), (8200, 55)))
        s += hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 250) * 2.5
        i = int(d * SR); out[i:i + len(t)] += g * s[:len(out) - i] / 3
    return out

def scan(d=1.3):
    t = tt(d); f = 600 + 1800 * t / d
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * .3 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * .12
    return s * np.sin(np.pi * t / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 16 * t))



# ---------- engine (synthesised V8: firing pulses at rpm/60*4, exhaust resonance, intake noise) ----------
def _engine(rpm, load):
    n = len(rpm); f = rpm / 60 * 4
    ph = np.cumsum(f / SR); jit = 1 + 0.03 * lp(rng.standard_normal(n), 30)
    frac = (ph * jit) % 1.0
    pulse = np.exp(-frac * 9) - 0.15                               # combustion pulse train
    cyl = np.sin(2 * np.pi * np.cumsum(f / 8) / SR) * 0.25          # cross-plane V8 burble (uneven firing)
    x = pulse * (1 + cyl)
    body = lp(x, 900, 4) * 1.6 + bp(x, 900, 3500) * 0.35 * load
    noise = bp(rng.standard_normal(n), 300, 2500) * (0.10 + 0.25 * load) * (rpm / 7000)
    y = np.tanh((body + noise) * (1.4 + 1.2 * load))
    return hp(y, 35)

def engine_start():
    d = 2.2; t = tt(d)
    crank = np.where(t < 0.55, 1, 0)
    rpm = np.where(t < 0.55, 240, 900 + 2600 * np.exp(-((t - 0.95) / 0.28) ** 2) + 300 * np.exp(-(t - 0.55) * 3))
    load = np.clip(np.where(t < 0.55, .1, np.exp(-((t - 0.9) / 0.3) ** 2)), 0, 1)
    e = _engine(rpm, load)
    starter = np.sin(2 * np.pi * 52 * t) * (1 + .5 * np.sign(np.sin(2 * np.pi * 9 * t))) * crank * 0.25
    env = np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.6, 0, 1)
    return (e * np.where(t < 0.55, .35, 1.0) + starter) * env * 0.8

def engine_rev(d=1.6):
    t = tt(d)
    rpm = 1100 + 5600 * np.exp(-((t - 0.45) / 0.22) ** 2) * (t < 0.45) + 5600 * np.exp(-(t - 0.45) * 3.2) * (t >= 0.45)
    load = np.clip((rpm - 1100) / 5600, 0, 1) ** 0.7
    e = _engine(rpm, load)
    pops = np.zeros_like(t)                                          # overrun crackle on lift-off
    for p0 in rng.uniform(0.6, 1.2, 6):
        i = int(p0 * SR); pt = tt(0.04); pops[i:i + len(pt)] += bp(rng.standard_normal(len(pt)), 200, 3000) * np.exp(-pt * 90)[:len(pops) - i] * 0.8
    env = np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    return (e + pops) * env * 0.8


def make(plan, out_wav):
    TI = plan.get('title', 4.0); DUR = plan['dur']; N = int(DUR * SR); T = np.arange(N) / SR
    secs = plan['sections']; END = plan['end_card']; DROP = plan['drop']; BEAT = 0.5
    ME = plan.get('music_end', END)            # bed stops here (trailer silence beat before the logo)
    music, fx, send = Bus(N), Bus(N), Bus(N)

    # --- harmony: D minor, chord per 2 bars (4 s): Dm  Bb  Gm  A(sus) -> cinematic, resolves to D on end card
    CH = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]
    pad = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N); drone = np.zeros(N)
    # opening drone (hook): low D + fifth, filtered, breathing
    dr = (np.sin(2 * np.pi * hz(38) * T) + .5 * np.sin(2 * np.pi * hz(45) * T) + .3 * np.sin(2 * np.pi * hz(50) * T))
    drone = lp(dr * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * T)), 500) * np.clip((TI + 0.2 - T) / 0.3, 0, 1) * np.clip(T / 0.05, 0, 1)
    for i in range(int(DUR // 4) + 1):
        t0 = TI + i * 4.0
        if t0 >= ME: break
        c = CH[i % 4]; s, e = int(t0 * SR), min(int((t0 + 4) * SR), int(ME * SR))
        t = T[s:e] - t0; ln = (e - s) / SR
        env = np.minimum(1, t / 0.5) * np.minimum(1, (ln - t) / 0.25 + 0.0)
        for m in c:
            for det in (-0.09, 0.0, 0.09):
                ph = 2 * np.pi * hz(m) * (1 + det / 100) * t
                pad[s:e] += env * (np.sin(ph) + .28 * np.sin(2 * ph) + .1 * np.sin(3 * ph)) / 9
        fb = hz(c[0] - 24)
        gate = np.exp(-((t % 0.25) * 9))
        bass[s:e] += env * gate * (np.sin(2 * np.pi * fb * t) + .45 * np.sin(4 * np.pi * fb * t) + .2 * np.sin(6 * np.pi * fb * t)) * .5
        if t0 >= secs[1]:
            notes = [c[0] + 12, c[2] + 12, c[1] + 24, c[2] + 12]
            for k in range(16):
                j = s + int(k * 0.25 * SR)
                if j >= e: break
                m = notes[k % 4]; pt = tt(0.24)
                pl = (np.sin(2 * np.pi * hz(m) * pt) + .3 * np.sin(4 * np.pi * hz(m) * pt)) * np.exp(-pt * 15)
                arp[j:j + len(pl)] += pl[:max(0, N - j)]
    pad = lp(pad, 2000); arp = lp(arp, 3800)
    # sidechain from kicks
    duck = np.ones(N)
    kicks = [b * BEAT for b in range(int(TI / BEAT), int(ME / BEAT))]
    for kt in kicks:
        i = int(kt * SR); d = tt(0.35); seg = duck[i:i + len(d)]
        duck[i:i + len(d)] = np.minimum(seg, (1 - 0.5 * np.exp(-d * 9))[:len(seg)])
    music.L += (drone * .55 + pad * .5 + bass * .85) * duck + arp * .16 * duck
    music.R += (drone * .55 + pad * .5 + bass * .85) * duck
    dl = int(0.375 * SR); arpd = np.zeros(N); arpd[dl:] = arp[:-dl]
    music.R += (arp * .1 + arpd * .14) * duck; music.L += arpd * .05 * duck
    send.L += pad * .4 + arp * .25; send.R += pad * .4 + arp * .25

    # drums
    for b in plan.get('heartbeat', (0.5, 1.5, 2.5)): music.add(kick(), b, .5)   # heartbeat under the hook
    for kt in kicks: music.add(kick(big=kt in secs), kt, .82)
    for b in range(int(secs[1] / .25), int(ME / .25)):
        t = b * .25
        if b % 2: music.add(hat(), t, .085 + (.04 if t >= DROP else 0), pan=.3)
        if b % 4 == 2 and t >= secs[3]: music.add(hat(True), t, .045, pan=-.3)
    for b in range(int(secs[2] / BEAT), int(ME / BEAT)):
        t = b * BEAT
        if t >= DROP and b % 2 == 1: music.add(clap(), t, .4); send.add(clap(), t, .2)
        elif b % 4 == 3: music.add(clap(), t, .22)
    for k, t in enumerate(np.arange(DROP - 1.0, DROP, .125)): music.add(kick(), t, .22 + .05 * k)
    for k, t in enumerate(np.arange(ME - 1.0, ME, .125)): music.add(clap(), t, .12 + .04 * k)

    # sound design
    if plan.get('engine'):
        for t0, kind, g in plan['engine']:
            e = engine_start() if kind == 'start' else engine_rev(); fx.add(e, t0, g); send.add(e, t0, g * .25)
    fx.add(key_drop(), plan.get('key_t', 0.02), .75)
    fx.add(riser(1.5), TI - 1.5, .36); fx.add(riser(1.5), ME - 1.5, .3)
    fx.add(reverse_swell(1.0), TI - 1.0, .35)
    for t, g in [(TI, .8), (DROP, .55), (END, 1.0)] + [(h, .5) for h in plan.get('hits', [])] + ([(ME, .7)] if ME != END else []):
        b = braam(); fx.add(b, t, g); send.add(b, t, g * .35)
    for t in secs: fx.add(tick(), t + .02, .45, pan=.15); send.add(tick(), t + .02, .2)
    for t in plan['cuts']: fx.add(whoosh(.32), t - .28, .2, pan=-.2 if int(t * 2) % 2 else .2)
    for t in plan.get('wrench', []): fx.add(tick(), t, .3, pan=-.25)
    for t in plan.get('scan', []): fx.add(scan(1.3), t, .22)
    # resolve on end card: D major, long tail
    t = tt(DUR - END); res = np.zeros_like(t)
    for m in (38, 50, 54, 57, 62, 66):
        for det in (-0.1, 0.1):
            ph = 2 * np.pi * hz(m) * (1 + det / 100) * t; res += (np.sin(ph) + .25 * np.sin(2 * ph)) / 12
    res = lp(res, 2400) * np.minimum(1, t / 0.06) * np.exp(-t * 0.38) * np.clip((DUR - END - t) / 1.4, 0, 1)
    music.add(res, END, .95); send.add(res, END, .5)

    bed = music.st() + fx.st() + verb(send.st(), 0.55)

    # VO: placed on its marks, small room, ducks the bed ~7 dB
    vo = Bus(N)
    for t0, path in plan['vo']:
        x, sr = sf.read(path)
        if x.ndim > 1: x = x.mean(1)
        vo.add(x, t0, 1.0)
    vst = vo.st(); vst = vst + verb(vst, 0.06)
    env = np.abs(vst[0]); w = int(0.03 * SR)
    env = np.convolve(env, np.ones(w) / w, 'same'); env = np.clip(env / (np.percentile(env[env > 1e-4], 70) + 1e-9), 0, 1)
    att = int(0.08 * SR); env = np.convolve(env, np.ones(att) / att, 'same')       # smooth gain riding
    gain = 1 - 0.55 * np.clip(env * 1.4, 0, 1)
    mix = bed * gain * 0.9 + vst * 1.15

    mix = hp(mix, 30)
    mix = np.tanh(mix * 1.15) / np.tanh(1.15)
    fade = np.clip((DUR - T) / 0.5, 0, 1); mix *= fade
    mix /= np.max(np.abs(mix)) + 1e-9
    sf.write(out_wav, (mix.T * 0.9).astype(np.float32), SR, subtype='PCM_24')
    print('mix', out_wav, DUR)
