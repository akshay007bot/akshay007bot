import numpy as np, soundfile as sf, subprocess, sys
S=sys.argv[1]; SR=48000; DUR=38.33; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def lp(x,a):  # one-pole lowpass
    from scipy.signal import lfilter; return lfilter([a],[1,a-1],x)
def env(n,att,rel):
    e=np.ones(n); a=int(att*SR); r=int(rel*SR)
    e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r); return e
def f(note): return 440*2**((note-69)/12)
# ---- music pad: Dm -> Bb -> Gm -> A -> Dm(logo) ----
chords=[(0,6.6,[38,50,57,62,65]),(6.6,12.6,[34,46,53,62,65]),(12.6,18.4,[31,43,50,58,62]),
        (18.4,25.0,[33,45,52,61,64]),(25.0,DUR,[38,50,57,62,69])]
pad=np.zeros(N)
for s,e,notes in chords:
    i0,i1=int(s*SR),min(N,int((e+1.2)*SR)); tt=t[i0:i1]; seg=np.zeros(i1-i0)
    for k,n in enumerate(notes):
        for d in (-0.07,0.0,0.06):
            ph=rng.uniform(0,6.28); fr=f(n+d)
            seg+= (0.55 if n<45 else 0.25)*(np.sin(2*np.pi*fr*tt+ph)+0.25*np.sin(4*np.pi*fr*tt+ph))
    seg*=env(i1-i0,1.2,1.2)*(1+0.15*np.sin(2*np.pi*0.18*tt))
    pad[i0:i1]+=seg
pad=lp(pad,0.08); pad/=np.abs(pad).max()
air=lp(rng.standard_normal(N),0.02); air/=np.abs(air).max()
music=0.8*pad+0.12*air
music*=np.clip(t/1.5,0,1)*np.clip((DUR-t)/2.5,0,1)
# ---- SFX ----
sfx=np.zeros(N)
def add(x,at,g):
    i=int(at*SR); x=x[:N-i]; sfx[i:i+len(x)]+=g*x
def boom(d=3.0):
    tt=np.arange(int(d*SR))/SR; fr=55*np.exp(-tt*1.2)+28
    x=np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-tt*1.6)
    x+=0.3*lp(rng.standard_normal(len(tt)),0.05)*np.exp(-tt*6); return x/np.abs(x).max()
def tick():
    n=int(0.04*SR); tt=np.arange(n)/SR
    x=(np.sin(2*np.pi*3200*tt)+0.6*np.sin(2*np.pi*5100*tt))*np.exp(-tt*180); return x
def riser(d):
    n=int(d*SR); x=rng.standard_normal(n)
    from scipy.signal import lfilter
    out=np.zeros(n); y=0
    a=np.linspace(0.01,0.35,n)
    for i in range(n): y+=a[i]*(x[i]-y); out[i]=y
    return out/np.abs(out).max()*np.linspace(0,1,n)**2
def shimmer(d=3.0):
    tt=np.arange(int(d*SR))/SR; x=sum(np.sin(2*np.pi*f(n)*tt) for n in (86,93,98))
    return x/3*np.exp(-tt*1.5)*np.clip(tt/0.02,0,1)
add(boom(),2.8,0.9)
for k in np.arange(6.6,18.4,1.0): add(tick(),k,0.18 if k<12.6 else 0.12)
add(riser(1.5),23.5,0.35); add(boom(3.5),25.0,1.0)
add(shimmer(),30.0,0.25); add(shimmer(3.5),34.3,0.3)
# ---- voice ----
vo=np.zeros(N)
place=[(0,0.25,1.107),(1,6.75,1.0),(2,12.8,1.066),(3,18.4,1.142),(4,25.2,1.0),(5,34.45,1.0)]
for i,at,tempo in place:
    out=f"{S}/vo3/p{i}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"{S}/vo3/g_{i}.wav","-af",
      f"silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,atempo={tempo},highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,aresample={SR}",out],check=True)
    x,_=sf.read(out); x=x/np.abs(x).max()*0.9
    j=int(at*SR); x=x[:N-j]; vo[j:j+len(x)]+=x; print(i,"ends",round(at+len(x)/SR,2))
# ducking: music lower under voice
from scipy.ndimage import uniform_filter1d
vel=uniform_filter1d(np.abs(vo),int(0.3*SR)); duck=1-0.45*np.clip(vel/0.08,0,1)
mix=0.30*music*duck+0.55*sfx+0.95*vo
sf.write(f"{S}/vo_only.wav",vo*0.95,SR); sf.write(f"{S}/mix_raw.wav",mix/np.abs(mix).max()*0.9,SR)
