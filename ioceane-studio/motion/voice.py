"""VO with Kokoro (offline): one clip per line, edge-trimmed, joined with pauses; cleaned; Whisper word timings.
Run with /opt/creator/venv/bin/python:  voice.py lines.json outdir voice speed
lines.json: [[text, pause_after_s], ...]  ->  vo_clean.wav, marks.json (start/end per line), words.json
"""
import json, subprocess, sys
import numpy as np, soundfile as sf
lines, out, voice, speed = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3], float(sys.argv[4])
bass = float(sys.argv[5]) if len(sys.argv) > 5 else 2.5
if 'Neural' in voice:   # Microsoft neural voice via the free Edge-TTS Hugging Face Space (no key needed)
    from gradio_client import Client
    import tempfile
    _c = Client('innoai/Edge-TTS-Text-to-Speech', verbose=False)
    _loc = voice.split('-')[0] + '-' + voice.split('-')[1]
    def synth(txt):
        a, _ = _c.predict(text=txt, voice=f"{voice} - {_loc} (Male)", rate=round((speed - 1) * 100), pitch=-6, api_name='/tts_interface')
        f = tempfile.mktemp(suffix='.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-ac', '1', '-ar', '24000', f], check=True)
        return sf.read(f)[0]
else:
    from kokoro import KPipeline
    pipe = KPipeline(lang_code='b' if voice.startswith('b') else 'a')
    def synth(txt):
        return np.concatenate([c[2].numpy() if hasattr(c[2], 'numpy') else c[2] for c in pipe(txt, voice=voice, speed=speed)])
sr = 24000; parts = [np.zeros(int(.25 * sr))]; t = .25; marks = []
for txt, gap in lines:
    w = synth(txt)
    env = np.abs(w); idx = np.where(env > .02 * env.max())[0]
    w = w[max(0, idx[0] - int(.03 * sr)):min(len(w), idx[-1] + int(.08 * sr))]
    marks.append({'text': txt, 'start': round(t, 3), 'end': round(t + len(w) / sr, 3)})
    parts += [w, np.zeros(int(gap * sr))]; t += len(w) / sr + gap
parts.append(np.zeros(int(.5 * sr)))
sf.write(f'{out}/vo_raw.wav', np.concatenate(parts), sr)
json.dump(marks, open(f'{out}/marks.json', 'w'), indent=1)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{out}/vo_raw.wav', '-af',
    'highpass=f=70,afftdn=nr=8:nf=-45,deesser=i=0.4:m=0.5:f=0.5,' f'lowshelf=f=150:g={bass},equalizer=f=250:t=q:w=1:g=-1,'
    'equalizer=f=3200:t=q:w=1.5:g=1.2,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2',
    '-ar', '48000', f'{out}/vo_clean.wav'], check=True)
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
x, _ = sf.read(f'{out}/vo_clean.wav'); x = resample_poly(x, 1, 3).astype(np.float32)
segs, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(x, word_timestamps=True)
words = [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for s in segs for w in s.words]
json.dump(words, open(f'{out}/words.json', 'w'))
print('VO', round(t, 2), 's ·', ' '.join(w['w'] for w in words))
