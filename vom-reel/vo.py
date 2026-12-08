"""Voice-over: natural male neural voice (free Edge-TTS), one clip per line, warmed with a little bass.

Usage: python vo.py   -> out/vo/line_XX.wav (48 kHz mono, cleaned) + out/vo/lines.json (durations)
"""
import json, os, subprocess
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'vo'); os.makedirs(OUT, exist_ok=True)
VOICE, RATE, PITCH = 'en-US-BrianMultilingualNeural', -3, 0     # clearest in a scored audition of 8 free male voices; no pitch shift (it made the voice sound processed)
# Microsoft neural voice through the free Edge-TTS Hugging Face Space (plain HTTPS, no key)
os.environ.setdefault('SSL_CERT_FILE', '/root/.ccr/ca-bundle.crt') if os.path.exists('/root/.ccr/ca-bundle.crt') else None
from gradio_client import Client
CLIENT = Client('innoai/Edge-TTS-Text-to-Speech', verbose=False)

# key -> spoken line. Written for the ear: short, conversational, contractions.
LINES = [
    ('hook1', "Your car wasn't built to a price."),
    ('hook2', "We don't maintain it to one."),
    ('title', "Welcome to the VOM Standard."),
    ('s1', "First, we listen."),
    ('s2', "We diagnose it the way the factory would."),
    ('s3', "We show you everything. Even what your car doesn't need."),
    ('s4', "Nothing begins until you say yes."),
    ('s5', "One technician. Factory procedure. Genuine parts."),
    ('s6', "Every car is road tested, and scanned again."),
    ('s7', "Your car comes back to you, exactly as engineered."),
    ('brand', "This is VOM. Velocity Optimized Motorsport."),
    ('cta', "Message us Keys to begin."),
]
FX = ('highpass=f=55,lowshelf=f=130:g=4.5,equalizer=f=300:t=q:w=1.2:g=-1.2,'      # chest/bass, less boxiness
      'equalizer=f=4000:t=q:w=1.5:g=1.0,deesser=i=0.3,'                            # clarity without hiss
      'acompressor=threshold=-20dB:ratio=2.2:attack=10:release=160:makeup=2')

meta = {}
for key, text in LINES:
    mp3 = os.path.join(OUT, key + '.mp3'); wav = os.path.join(OUT, key + '.wav')
    spoken = text.replace('“', '').replace('”', '').replace('VOM', 'V-O-M')   # spelled out, like BMW
    a = None
    for _ in range(4):
        a, _ = CLIENT.predict(text=spoken, voice=f'{VOICE} - en-US (Male)', rate=RATE, pitch=PITCH, api_name='/tts_interface')
        if a: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a, '-af', FX, '-ac', '1', '-ar', '48000', wav], check=True)
    x, sr = sf.read(wav)
    env = np.abs(x); idx = np.where(env > 0.004 * env.max())[0]
    x = x[max(0, idx[0] - int(.09 * sr)):min(len(x), idx[-1] + int(.12 * sr))]
    x *= np.minimum(1, np.arange(len(x))[::-1] / (0.04 * sr))      # click-free tail
    sf.write(wav, x, sr)
    meta[key] = {'text': text, 'dur': round(len(x) / sr, 3)}
    print(key, meta[key]['dur'], text)
json.dump(meta, open(os.path.join(OUT, 'lines.json'), 'w'), indent=1)
