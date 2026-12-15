import sys, soundfile as sf, numpy as np
from kokoro import KPipeline
voice=sys.argv[1]; out=sys.argv[2]; speed=float(sys.argv[3])
lang='b' if voice.startswith('b') else 'a'
p=KPipeline(lang_code=lang)
lines=[l.strip() for l in sys.stdin if l.strip()]
for i,t in enumerate(lines):
    a=np.concatenate([np.asarray(x[2]) for x in p(t,voice=voice,speed=speed)])
    sf.write(f"{out}_{i}.wav",a,24000); print(i,round(len(a)/24000,2),t)
