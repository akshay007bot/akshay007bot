"""Cinematic 9:16 reel renderer (local, free tools).
A film = shots on a timeline + HTML text overlays + Edge-TTS voice + synthesised score/SFX.

    from cine import Film
    f = Film('VOM_Tolerance', grade='mono')
    f.shot('clip.mp4', 3.0, ss=2, x=.5, move='push', speed=.5)      # video
    f.shot('photo.jpg', 2.5, move='pull')                             # still
    f.shot(None, 1.0, color='#000')                                   # black
    f.text(0.4, 2.8, '<div ...>HTML</div>')                           # overlay (brand fonts available)
    f.vo(3.2, 'Line of voice-over.')                                  # placed at a time
    f.sfx(5.0, 'click');  f.score(root=55, mood='tension', ...)
    f.render()
"""
import json, os, subprocess, shutil, tempfile, math
import numpy as np, soundfile as sf
from audio import score as _score, sfx as _sfx, SR, _add
HERE = os.path.dirname(os.path.abspath(__file__))
VPY = '/opt/creator/venv/bin/python'
W, H = 1080, 1920
GRADES = {
    'mono':  "hue=s=0,eq=contrast=1.16:brightness=-0.03:gamma=0.94,curves=all='0/0.02 0.25/0.18 0.6/0.6 1/0.96'",
    'night_amber': "eq=contrast=1.12:saturation=0.75:brightness=-0.05:gamma=0.92,colorbalance=rs=-.06:gs=-.02:bs=.08:rh=.10:gh=.04:bh=-.08,curves=all='0/0.02 0.5/0.45 1/0.95'",
    'navy_teal': "eq=contrast=1.08:saturation=0.85:brightness=-0.03,colorbalance=rs=-.08:gs=.02:bs=.10:rm=-.04:gm=.02:bm=.04:rh=.04:gh=.02:bh=-.02,curves=all='0/0.02 0.5/0.47 1/0.97'",
    'warm_gold': "eq=contrast=1.1:saturation=0.9:gamma=0.96,colorbalance=rs=.02:gs=0:bs=-.05:rm=.06:gm=.02:bm=-.06:rh=.06:gh=.03:bh=-.05,curves=all='0/0.02 0.5/0.48 1/0.97'",
    'cyan_night': "eq=contrast=1.12:saturation=0.8:brightness=-0.04,colorbalance=rs=-.08:gs=.02:bs=.12:rm=-.05:gm=.02:bm=.06:rh=-.02:gh=.02:bh=.04,curves=all='0/0.02 0.5/0.46 1/0.97'",
    'cold_blue': "eq=contrast=1.1:saturation=0.55:brightness=-0.04,colorbalance=rs=-.06:gs=0:bs=.12:rh=-.03:bh=.08",
    'yellow_dark': "eq=contrast=1.14:saturation=0.8:brightness=-0.04:gamma=0.95,colorbalance=rs=.02:gs=.01:bs=-.06:rm=.06:gm=.04:bm=-.08:rh=.08:gh=.06:bh=-.06,curves=all='0/0.02 0.5/0.46 1/0.96'",
    'golden_hour': "eq=contrast=1.05:saturation=1.0:gamma=0.98,colorbalance=rs=.02:gs=0:bs=-.02:rm=.05:gm=.02:bm=-.05:rh=.05:gh=.03:bh=-.06",
    'none': "null",
}

class Film:
    def __init__(self, name, outdir=None, fps=24, grade='none', voice=('en-US-ChristopherNeural', '-6%', '-4Hz'), vignette=True,
                 max_mb=28.5, vo_bass=2.5, grain=0):
        self.name = name; self.fps = fps; self.grade = grade; self.voice = voice; self.vig = vignette; self.max_mb = max_mb
        self.dir = outdir or os.path.join(os.getcwd(), name); os.makedirs(self.dir + '/seg', exist_ok=True); os.makedirs(self.dir + '/ov', exist_ok=True)
        os.makedirs(self.dir + '/audio', exist_ok=True)
        self.shots, self.texts, self.vos, self.sfxs = [], [], [], []; self.score_opts = None; self.vo_bass = vo_bass
        self.markers = {}; self.grain = grain

    # ---------- timeline ----------
    def shot(self, src, dur, ss=0, x=.5, y=.5, move=None, speed=1.0, grade=None, freeze=False, reverse=False, tin='cut', td=.5,
             fade_in=0, fade_out=0, zoom=1.0, amt=.07, color=None, hflip=False, mark=None, extra='', fx=.5, fy=.5):
        dur = round(dur * self.fps) / self.fps
        self.shots.append(dict(src=src, dur=dur, ss=ss, x=x, y=y, move=move, speed=speed, grade=grade, freeze=freeze, reverse=reverse,
                               tin=tin, td=td, fade_in=fade_in, fade_out=fade_out, zoom=zoom, amt=amt, color=color, hflip=hflip, extra=extra, fx=fx, fy=fy))
        if mark: self.markers[mark] = len(self.shots) - 1
        return self

    def starts(self):
        t, out = 0, []
        for s in self.shots:
            if s['tin'] == 'dissolve' and out: t -= s['td']
            out.append(t); t += s['dur']
        return out, t

    def at(self, mark, off=0):
        st, _ = self.starts(); return st[self.markers[mark]] + off

    def text(self, t0, t1, html, fin=.35, fout=.35):
        self.texts.append(dict(t0=t0, t1=t1, html=html, fin=fin, fout=fout)); return self

    def vo(self, t, text, voice=None, rate=None, pitch=None, gain=1.0):
        v = voice or self.voice[0]; self.vos.append(dict(t=t, text=text, voice=v, rate=rate or self.voice[1], pitch=pitch or self.voice[2], gain=gain)); return self

    def vofile(self, t, path, gain=1.0, af='', text=''):
        """Place a pre-made voice-over file (e.g. a vidIQ/ElevenLabs line). af: extra ffmpeg filters (radio band-pass etc)."""
        self.vos.append(dict(t=t, file=path, af=af, text=text or os.path.basename(path), gain=gain)); return self

    def music(self, path, t0=0, t1=None, ss=0, gain=1.0, fin=.6, fout=1.5):
        """Licensed music bed from file, placed at t0..t1 (track position ss), ducked under VO."""
        self.beds = getattr(self, 'beds', []); self.beds.append(dict(path=path, t0=t0, t1=t1, ss=ss, gain=gain, fin=fin, fout=fout)); return self

    def sfx(self, t, name, gain=1.0, dur=1.0):
        self.sfxs.append(dict(t=t, name=name, gain=gain, dur=dur)); return self

    def score(self, **kw):
        self.score_opts = kw; return self

    # ---------- video ----------
    def _seg(self, i, s):
        n = int(round(s['dur'] * self.fps)); out = f"{self.dir}/seg/{i:02d}.mp4"
        src_m = os.path.getmtime(s['src']) if s['src'] and os.path.exists(s['src']) else 0
        key = __import__('hashlib').md5(json.dumps([s, n, self.fps, GRADES[s['grade'] or self.grade], src_m], default=str).encode()).hexdigest()
        if os.path.exists(out) and os.path.exists(out + '.key') and open(out + '.key').read() == key: return out
        r = self._seg_render(i, s, n, out); open(out + '.key', 'w').write(key); return r

    def _seg_render(self, i, s, n, out):
        g = GRADES[s['grade'] or self.grade]
        if self.grain: g += f",noise=alls={self.grain}:allf=t"
        base = ['ffmpeg', '-v', 'error', '-y']
        enc = ['-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-r', str(self.fps)]
        fades = ''
        if s['fade_in']: fades += f",fade=t=in:st=0:d={s['fade_in']}"
        if s['fade_out']: fades += f",fade=t=out:st={s['dur'] - s['fade_out']:.3f}:d={s['fade_out']}"
        S = 2  # work at 2x for smooth sub-pixel moves
        if s['move'] == 'push': z = f"{s['zoom']}+{s['amt']}*on/{n}"
        elif s['move'] == 'pull': z = f"{s['zoom'] + s['amt']}-{s['amt']}*on/{n}"
        else: z = f"{s['zoom']}"
        if s['move'] == 'panl': xx = f"(iw-iw/zoom)*(1-on/{n})"
        elif s['move'] == 'panr': xx = f"(iw-iw/zoom)*(on/{n})"
        else: xx = f"(iw-iw/zoom)*{s['fx']}"
        yy = f"(ih-ih/zoom)*(1-on/{n})" if s['move'] == 'tiltup' else (f"(ih-ih/zoom)*(on/{n})" if s['move'] == 'tiltdown' else f"(ih-ih/zoom)*{s['fy']}")
        if s['move'] in ('panl', 'panr', 'tiltup', 'tiltdown') and s['zoom'] == 1.0: z = f"{1 + s['amt']}"
        zp = f"zoompan=z='{z}':x='{xx}':y='{yy}':d=1:s={W}x{H}:fps={self.fps}"
        if s['color'] or not s['src']:
            subprocess.run(base + ['-f', 'lavfi', '-i', f"color=c={s['color'] or 'black'}:s={W}x{H}:r={self.fps}", '-frames:v', str(n), '-vf', 'setsar=1,format=yuv420p' + fades] + enc + [out], check=True)
            return out
        ext = os.path.splitext(s['src'])[1].lower()
        crop = (f"scale=-2:{H * S}:flags=lanczos,crop=min(iw\\,{W * S}):{H * S}:'(iw-min(iw\\,{W * S}))*{s['x']}':0,"
                f"scale={W * S}:{H * S}:force_original_aspect_ratio=increase:flags=lanczos,crop={W * S}:{H * S}:(iw-{W * S})/2:'(ih-{H * S})*{s['y']}'")
        flip = ',hflip' if s['hflip'] else ''
        if os.path.isdir(s['src']):   # PNG frame sequence (generated animation) at film fps
            vf = f"{crop}{flip},{zp},{g}{fades},setsar=1,format=yuv420p"
            subprocess.run(base + ['-framerate', str(self.fps), '-i', s['src'] + '/%04d.png', '-vf', vf, '-frames:v', str(n)] + enc + [out], check=True)
            return out
        if ext in ('.jpg', '.jpeg', '.png', '.webp'):
            vf = f"{crop}{flip},{zp},{g},unsharp=5:5:0.4{s['extra']}{fades},setsar=1,format=yuv420p"
            subprocess.run(base + ['-loop', '1', '-i', s['src'], '-vf', vf, '-frames:v', str(n)] + enc + [out], check=True)
            return out
        sp = s['speed']; need = s['dur'] * sp + .6
        pre = f"setpts=PTS/{sp}," + ("minterpolate=fps=%d:mi_mode=blend," % self.fps if sp < .99 else '') if sp != 1 else ''
        rev = 'reverse,' if s['reverse'] else ''
        frz = ''
        if s['freeze']:  # hold the first frame of the clip (a freeze frame) with a slow push
            vf = f"{crop}{flip},trim=end_frame=1,loop=loop={n}:size=1,setpts=N/{self.fps}/TB,{zp},{g},unsharp=5:5:0.4{fades},setsar=1,format=yuv420p"
        else:
            vf = f"fps={self.fps},{rev}{pre}{crop}{flip},{zp},{g},unsharp=5:5:0.4{s['extra']}{fades},setsar=1,format=yuv420p"
        subprocess.run(base + ['-ss', str(s['ss']), '-t', f"{need:.2f}", '-i', s['src'], '-an', '-vf', vf, '-frames:v', str(n)] + enc + [out], check=True)
        return out

    def _join(self, segs):
        st, total = self.starts()
        inp = []; [inp.extend(['-i', p]) for p in segs]
        fc = [f"[{i}:v]fps={self.fps},settb=1/{self.fps},setpts=PTS-STARTPTS,setsar=1[s{i}]" for i in range(len(segs))]
        cur = '[s0]'; length = self.shots[0]['dur']
        for i in range(1, len(segs)):
            s = self.shots[i]
            if s['tin'] == 'dissolve':
                fc.append(f"{cur}[s{i}]xfade=transition=fade:duration={s['td']}:offset={length - s['td']:.3f},settb=1/{self.fps}[j{i}]"); length += s['dur'] - s['td']
            elif s['tin'] in ('fadeblack', 'fadewhite'):
                tr = 'fadeblack' if s['tin'] == 'fadeblack' else 'fadewhite'
                fc.append(f"{cur}[s{i}]xfade=transition={tr}:duration={s['td']}:offset={length - s['td']:.3f},settb=1/{self.fps}[j{i}]"); length += s['dur'] - s['td']
            else:
                fc.append(f"{cur}[s{i}]concat=n=2:v=1:a=0,settb=1/{self.fps}[j{i}]"); length += s['dur']
            cur = f'[j{i}]'
        out = f"{self.dir}/base.mp4"
        if len(segs) == 1: shutil.copy(segs[0], out); return out, total
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', cur, '-c:v', 'libx264', '-crf', '12', '-preset', 'fast',
                        '-pix_fmt', 'yuv420p', '-r', str(self.fps), out], check=True)
        return out, total

    def frames(self, name, n, html_fn, opaque=True):
        """Render an HTML animation to a PNG sequence: html_fn(k, n) -> html for frame k. Cached by content."""
        d = f"{self.dir}/anim/{name}"; os.makedirs(d, exist_ok=True)
        jobs = [dict(out=f"{d}/{k:04d}.png", html=html_fn(k, n), opaque=opaque) for k in range(n)]
        key = __import__("hashlib").md5(json.dumps(jobs).encode()).hexdigest()
        if not (os.path.exists(d + '/.key') and open(d + '/.key').read() == key):
            jf = f"{d}/jobs.json"; json.dump(jobs, open(jf, 'w'))
            env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
            subprocess.run(['node', f'{HERE}/ovl.js', jf], check=True, env=env); open(d + '/.key', 'w').write(key)
        return d

    def _overlays(self):
        jobs = [dict(out=f"{self.dir}/ov/t{i:02d}.png", html=t['html']) for i, t in enumerate(self.texts)]
        if not jobs: return
        jf = f"{self.dir}/ov/jobs.json"; json.dump(jobs, open(jf, 'w'))
        env = dict(os.environ, NODE_PATH=subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip())
        subprocess.run(['node', f'{HERE}/ovl.js', jf], check=True, env=env)

    # ---------- audio ----------
    def _tts(self, i, v):
        mp3 = f"{self.dir}/audio/vo{i:02d}.mp3"; wav = f"{self.dir}/audio/vo{i:02d}.wav"
        if 'file' in v:
            key = json.dumps([v['file'], os.path.getmtime(v['file']), v['af']])
            if not (os.path.exists(wav) and os.path.exists(wav + '.key') and open(wav + '.key').read() == key):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v['file'], '-af',
                    'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,'
                    f'highpass=f=70,lowshelf=f=150:g={self.vo_bass},equalizer=f=3200:t=q:w=1.5:g=1,'
                    'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2' + (',' + v['af'] if v['af'] else ''),
                    '-ar', str(SR), '-ac', '1', wav], check=True)
                open(wav + '.key', 'w').write(key)
            x, _ = sf.read(wav); return x
        key = json.dumps([v['text'], v['voice'], v['rate'], v['pitch']])
        if not (os.path.exists(wav) and os.path.exists(wav + '.key') and open(wav + '.key').read() == key):
            for a in range(4):
                r = subprocess.run([VPY, f'{HERE}/etts.py', v['voice'], v['rate'], v['pitch'], mp3, v['text']], capture_output=True)
                if r.returncode == 0 and os.path.getsize(mp3) > 1000: break
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af',
                'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,'
                f'highpass=f=70,lowshelf=f=150:g={self.vo_bass},equalizer=f=250:t=q:w=1:g=-1,equalizer=f=3200:t=q:w=1.5:g=1.5,'
                'acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2', '-ar', str(SR), '-ac', '1', wav], check=True)
            open(wav + '.key', 'w').write(key)
        x, _ = sf.read(wav); return x

    def _audio(self, total):
        N = int((total + .2) * SR); vo = np.zeros(N); fx = np.zeros(N); self.vo_spans = []
        for i, v in enumerate(self.vos):
            x = self._tts(i, v) * v['gain']; _add(vo, x, v['t']); self.vo_spans.append((v['t'], v['t'] + len(x) / SR, v['text']))
        for s in self.sfxs:
            _add(fx, _sfx(s['name'], dur=s['dur']) * s['gain'], s['t'])
        mus = _score(total + .2, **self.score_opts) if self.score_opts else np.zeros((N, 2))
        mus = mus[:N]
        if mus.shape[0] < N: mus = np.vstack([mus, np.zeros((N - mus.shape[0], 2))])
        for b in getattr(self, 'beds', []):
            t1 = b['t1'] if b['t1'] is not None else total; d = t1 - b['t0']
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(b['ss']), '-t', f'{d:.3f}', '-i', b['path'], '-ac', '2', '-ar', str(SR),
                                '-af', f"afade=t=in:d={b['fin']},afade=t=out:st={max(0, d - b['fout']):.3f}:d={b['fout']}", '-f', 'f32le', '-'],
                               capture_output=True, check=True)
            x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)
            x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * .12 * b['gain']   # normalise bed to a fixed RMS
            a = int(b['t0'] * SR); x = x[:N - a]; mus[a:a + len(x)] += x
        # duck score under VO
        env = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); duck = 1 - getattr(self, 'duck_amt', .45) * np.clip(env / (env.max() + 1e-9) * 6, 0, 1)
        duck = np.convolve(duck, np.ones(9600) / 9600, 'same')
        mix = mus * duck[:, None] + (vo * 1.0 + fx)[:, None] * np.array([1, 1])
        raw = f"{self.dir}/audio/mix_raw.wav"; sf.write(raw, mix.astype(np.float32), SR)
        out = f"{self.dir}/audio/mix.wav"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out], check=True)
        return out

    # ---------- render ----------
    def render(self, only_audio=False):
        st, total = self.starts()
        aud = self._audio(total)
        if only_audio: return aud
        segs = [self._seg(i, s) for i, s in enumerate(self.shots)]
        base, total = self._join(segs)
        self._overlays()
        inp = ['-i', base]; fc = []; cur = '[0:v]'
        if self.vig: fc.append(f"{cur}vignette=angle=PI/5.5[vg]"); cur = '[vg]'
        for i, t in enumerate(self.texts):
            inp += ['-loop', '1', '-t', f'{total:.2f}', '-i', f"{self.dir}/ov/t{i:02d}.png"]; k = i + 1
            fo = t['t1'] - t['fout']
            fc.append(f"[{k}:v]format=rgba,fade=t=in:st={t['t0']:.2f}:d={t['fin']}:alpha=1,fade=t=out:st={fo:.2f}:d={t['fout']}:alpha=1[o{i}]")
            fc.append(f"{cur}[o{i}]overlay=0:0:enable='between(t,{t['t0']:.2f},{t['t1']:.2f})'[v{i}]"); cur = f'[v{i}]'
        fc.append(f"{cur}format=yuv420p[vout]")
        vid = f"{self.dir}/video.mp4"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-t', f'{total:.2f}',
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', str(self.fps), vid], check=True)
        kbps = int(min(9000, (self.max_mb * 8 * 1024 * 1024 / total - 200_000) / 1000))
        final = f"{self.dir}/{self.name}.mp4"; log = f"{self.dir}/x264"
        for p in (1, 2):
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-b:v', f'{kbps}k',
                            '-maxrate', f'{int(kbps * 1.6)}k', '-bufsize', f'{kbps * 2}k', '-preset', 'medium', '-pass', str(p), '-passlogfile', log,
                            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-r', str(self.fps),
                            *(['-f', 'mp4', '/dev/null'] if p == 1 else [final])], check=True)
        for f in os.listdir(self.dir):
            if f.startswith('x264'): os.remove(os.path.join(self.dir, f))
        mb = os.path.getsize(final) / 1048576
        self.qc_sheet(final, total)
        json.dump(dict(duration=round(total, 2), size_mb=round(mb, 2), vo=self.vo_spans, shots=[(round(a, 2), s['src']) for a, s in zip(st, self.shots)]),
                  open(f"{self.dir}/render.json", 'w'), indent=1)
        print(f"{self.name}: {total:.1f}s {mb:.1f} MB")
        return final

    def qc_sheet(self, final, total, n=12):
        from PIL import Image
        tmp = tempfile.mkdtemp(); ims = []
        for k in range(n):
            t = (k + .5) * total / n; p = f"{tmp}/{k}.jpg"
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', final, '-frames:v', '1', '-vf', 'scale=270:480', p], check=True)
            ims.append(Image.open(p))
        sh = Image.new('RGB', (270 * 6, 480 * 2))
        for k, im in enumerate(ims): sh.paste(im, (k % 6 * 270, k // 6 * 480))
        sh.save(f"{self.dir}/{self.name}_qc.jpg", quality=85); shutil.rmtree(tmp)


def fontcss(*names):
    """Inline the client pack's @font-face css (absolute file:// urls) for overlays."""
    d = '/home/user/akshay007bot/ioceane-studio/pack/_fonts/'
    return '<style>' + ''.join(open(d + n + '.css').read() for n in names) + '</style>'
