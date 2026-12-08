"""Voiceover: Kokoro TTS line by line -> cleaned VO + line timings + Whisper word timings.

Usage: python voiceover.py lines.json outdir [--voice am_michael] [--speed 1.12] [--gap-scale 0.7]
lines.json: [["Their radios keep security teams talking.", 0.2], ["But online? Nobody was listening.", 0.45], ...]
            (text, pause after in seconds). Write the brand as "Eye-Ocean" so it is pronounced i-Ocean.
Outputs: vo_raw.wav, vo_clean.wav (48k), lines.json (start/end per line), words.json (Whisper), transcript printed.
Aim for total <= 39s; if longer, raise --speed slightly (max ~1.15) or cut words.
"""
import argparse, json, os, subprocess, urllib.request
import numpy as np, soundfile as sf
ap = argparse.ArgumentParser(); ap.add_argument('lines'); ap.add_argument('out')
ap.add_argument('--voice', default='am_michael'); ap.add_argument('--speed', type=float, default=1.12); ap.add_argument('--gap-scale', type=float, default=0.7)
ap.add_argument('--pronounce', default='{}', help='JSON dict of extra respellings')
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)

MD = next((d for d in ['/opt/creator/models/kokoro', '/opt/videostudio/models', os.path.expanduser('~/.cache/kokoro')]
           if os.path.exists(f'{d}/kokoro-v1.0.onnx') and os.path.exists(f'{d}/voices-v1.0.bin')), None)
if not MD:  # fresh machine: fetch the free model files
    MD = os.path.expanduser('~/.cache/kokoro'); os.makedirs(MD, exist_ok=True)
    base = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
    for f in ['kokoro-v1.0.onnx', 'voices-v1.0.bin']:
        if not os.path.exists(f'{MD}/{f}'): urllib.request.urlretrieve(base + f, f'{MD}/{f}')
from kokoro_onnx import Kokoro
k = Kokoro(f'{MD}/kokoro-v1.0.onnx', f'{MD}/voices-v1.0.bin')

sr = 24000; out = [np.zeros(int(0.15 * sr))]; t = 0.15; marks = []
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spoken import speak
for txt, gap in json.load(open(a.lines)):
    said = speak(txt, json.loads(a.pronounce)); print('SAY', said)
    w, sr = k.create(said, voice=a.voice, speed=a.speed, lang='en-us')
    env = np.abs(w); idx = np.where(env > 0.02 * env.max())[0]          # trim TTS edge silence
    w = w[max(0, idx[0] - int(0.03 * sr)):min(len(w), idx[-1] + int(0.08 * sr))]
    marks.append({'text': txt, 'start': round(t, 3), 'end': round(t + len(w) / sr, 3)})
    out.append(w); t += len(w) / sr
    g = gap * a.gap_scale; out.append(np.zeros(int(g * sr))); t += g
out.append(np.zeros(int(0.8 * sr)))
sf.write(f'{a.out}/vo_raw.wav', np.concatenate(out), sr)
json.dump(marks, open(f'{a.out}/lines.json', 'w'), indent=1)
print('VO length', round(t, 2), 's')

# Clean: highpass, light denoise, de-ess, warm EQ, gentle compression
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{a.out}/vo_raw.wav', '-af',
    'highpass=f=80,afftdn=nr=8:nf=-45,deesser=i=0.4:m=0.5:f=0.5,equalizer=f=160:t=q:w=1:g=2.5,'
    'equalizer=f=3200:t=q:w=1.5:g=1.2,equalizer=f=7500:t=q:w=2:g=-1.5,'
    'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2', '-ar', '48000', f'{a.out}/vo_clean.wav'], check=True)

# Whisper check (pass numpy: some faster-whisper/PyAV combos fail decoding files)
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
x, s2 = sf.read(f'{a.out}/vo_clean.wav'); x = resample_poly(x, 1, 3).astype(np.float32)
segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(x, word_timestamps=True)
words = []
for s in segs:
    print(round(s.start, 2), s.text)
    words += [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for w in s.words]
json.dump(words, open(f'{a.out}/words.json', 'w'))
print(' '.join(f"{w['w']}@{w['s']}" for w in words))
