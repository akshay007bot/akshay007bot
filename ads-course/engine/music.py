"""Original soft background loop (synthesised, no samples). Usage: music.py out.wav"""
import sys
import wave

import numpy as np

SR, BAR = 44100, 4.0
chords = [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]  # Cmaj7 Am7 Fmaj7 G7
dur = BAR * len(chords) * 4
t = np.arange(int(SR * dur)) / SR
out = np.zeros_like(t)
f = lambda m: 440 * 2 ** ((m - 69) / 12)
for i in range(int(dur / BAR)):
    c = chords[i % 4]
    s, e = int(i * BAR * SR), int((i + 1) * BAR * SR)
    tt = t[s:e] - i * BAR
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (BAR - tt) / 0.8)
    for n in c:
        out[s:e] += env * (np.sin(2 * np.pi * f(n) * tt) + 0.2 * np.sin(4 * np.pi * f(n) * tt)) * 0.06
    out[s:e] += env * np.sin(2 * np.pi * f(c[0] - 24) * tt) * 0.10
    # soft plucked arpeggio, 8th notes at 90 bpm
    step = 60 / 90 / 2
    for k in range(int(BAR / step)):
        n = c[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12
        a = int((i * BAR + k * step) * SR)
        L = int(0.6 * SR)
        if a + L > len(t):
            break
        x = np.arange(L) / SR
        out[a:a + L] += np.sin(2 * np.pi * f(n) * x) * np.exp(-x * 6) * 0.05
out /= np.abs(out).max()
out *= 0.8
fade = int(SR * 0.05)
out[:fade] *= np.linspace(0, 1, fade)
out[-fade:] *= np.linspace(1, 0, fade)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
