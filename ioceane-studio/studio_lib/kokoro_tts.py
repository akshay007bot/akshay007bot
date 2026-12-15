"""Offline TTS fallback (run with /opt/creator/venv/bin/python): kokoro_tts.py <voice> <speed> <out1.wav> <text1> [<out2.wav> <text2> ...]"""
import sys

import numpy as np
import soundfile as sf
from kokoro import KPipeline

voice, speed, pairs = sys.argv[1], float(sys.argv[2]), sys.argv[3:]
pipe = KPipeline(lang_code=voice[0])
for out, text in zip(pairs[::2], pairs[1::2]):
    audio = np.concatenate([c[2] for c in pipe(text, voice=voice, speed=speed)])
    sf.write(out, audio, 24000)
    print(out)
