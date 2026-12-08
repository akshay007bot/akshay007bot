# VOM reel in the client's WhatsApp style, NEW content: free stock (Mixkit/Coverr) + client album photos.
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = '/tmp/claude-0/s/777287284986/scratchpad/'
C, FR = SP + 'stock/clips/', 'fr/'
OLD = '../VOM_Workshop_Cut/'
BA = '/home/user/akshay007bot/ioceane-studio/pack/iOceane_Client_Pack/03_Brand_Assets/VOM/'
FONT, MONO = BA + 'Michroma-Regular.ttf', BA + 'JetBrainsMono-Variable.ttf'
T = json.load(open(OLD + 'timing.json')); starts, END0, DUR, OFF = T['starts'], T['END0'], T['DUR'], T['OFF']
marks = json.load(open('audio/marks.json'))
V = lambda f, ss, x=.5, sp=1.0: ('v', f, ss, x, sp)
P = lambda f, mode='push': ('p', FR + f, mode)
MAP = [
  [V(C + 'cv_garage-door-opening-8292.mp4', 22, .5), V(C + 'mk_65.mp4', 1.0, .45)],
  [V(C + 'mk_35577.mp4', 9.5, .55), P('938.jpg')],
  [P('000.jpg', 'up'), V(C + 'cv_checking-the-oil-level-of-a-car-6558.mp4', 5, .38), V(C + 'mk_13260.mp4', 4, .55)],
  [V(SP + 'vsl/v744.mov', 4, .5), V(C + 'mk_4716.mp4', 3, .5)],
  [P('679.jpg'), V(C + 'mk_47082.mp4', 8, .55), P('173.jpg', 'left')],
  [V(C + 'mk_13270.mp4', 3, .42)],
  [P('868.jpg', 'up'), P('739.jpg', 'pull')],
  [P('906.jpg'), P('308.jpg', 'pull')],
  [P('866.jpg', 'left'), V(C + 'mk_49.mp4', 4, .62), ('L', 2.3)],
]
TXT = [["SOME CARS", "AREN'T SERVICED."], ["THEY'RE RESTORED,", "TO SPEC."], ["EVERY PART,", "INSPECTED."], ["EVERY BOLT, TORQUED", "TO FACTORY VALUE."],
       ["EVERY COMPONENT,", "REFITTED BY HAND."], ["ONE TECHNICIAN."], ["FACTORY PROCEDURE."], ["GENUINE PARTS."], ["SPECIALISTS IN", "THESE MARQUES."]]
GRADE = "eq=contrast=1.08:saturation=0.8:brightness=-0.035,curves=preset=medium_contrast,colorbalance=bs=.04:bm=.02:rh=.02"
os.makedirs('seg', exist_ok=True); os.makedirs('ov', exist_ok=True)
segs = []
LG = SP + 'logos/'
def mono(f, w):
    im = Image.open(LG + f).convert('RGBA'); im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    a = im.split()[3]; out = Image.new('RGBA', im.size, (255, 255, 255, 0)); out.putalpha(a); return out
def keep(f, w):
    im = Image.open(LG + f).convert('RGBA'); return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def logo_wall(n, out):
    W, H = 1080, 1920
    bg = Image.open(FR + '868.jpg').convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(26))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (8, 8, 8)), .82)
    items = [(keep('BMW.png', 250), (W // 2 - 300, 330)), (keep('Mercedes-Logo.png', 250), (W // 2 + 50, 330)),
             (mono('Audi-Logo_2016.png', 470), None), (mono('Porsche_Wortmarke.png', 620), None), (mono('Range_Rover.png', 620), None)]
    ys = [None, None, 700, 930, 1080]
    for i, (im, pos) in enumerate(items):
        if pos is None: items[i] = (im, ((W - im.width) // 2, ys[i]))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-',
        '-vf', GRADE.replace('saturation=0.8', 'saturation=0.95') + ',format=yuv420p', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', out], stdin=subprocess.PIPE)
    for fi in range(n):
        fr = bg.copy().convert('RGBA'); t = fi / 30
        for i, (im, (x, y)) in enumerate(items):
            k = min(1, max(0, (t - .12 - i * .16) / .35))
            if k <= 0: continue
            e = 1 - (1 - k) ** 3; sc = .9 + .1 * e
            j = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
            j.putalpha(j.split()[3].point(lambda v: int(v * e)))
            fr.alpha_composite(j, (int(x + (im.width - j.width) / 2), int(y + (im.height - j.height) / 2 + (1 - e) * 24)))
        z = 1 + .04 * fi / n; fr = fr.resize((int(W * z), int(H * z)), Image.BICUBIC)
        ox, oy = (fr.width - W) // 2, (fr.height - H) // 2
        p.stdin.write(fr.crop((ox, oy, ox + W, oy + H)).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
for li, shots in enumerate(MAP):
    win = starts[li + 1] - starts[li]; wts = [s[1] if s[0] == 'L' else 1 for s in shots]
    for s, wt in zip(shots, wts):
        d = win * wt / sum(wts); n = int(round(d * 30))
        out = f'seg/{len(segs):02d}.mp4'
        if s[0] == 'L':
            logo_wall(n, out)
        elif s[0] == 'v':
            _, f, ss, x, sp = s
            vf = (f"setpts={sp}*PTS,scale=-2:1920:flags=lanczos,crop=1080:1920:'(iw-1080)*{x}':0,"
                  f"scale=1166:2074,crop=1080:1920:'(iw-1080)/2+sin(t*2.1)*6':'(ih-1920)/2+cos(t*1.7)*5',"
                  f"{GRADE},fps=30,trim=end_frame={n},setpts=PTS-STARTPTS")
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(d / sp + .5), '-i', f, '-an', '-vf', vf,
                '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)
        else:
            _, f, mode = s
            z = {'push': "1.0+0.10*on/%d" % n, 'pull': "1.10-0.10*on/%d" % n}.get(mode, "1.08")
            xx = {'left': "(iw-iw/zoom)*(1-on/%d)" % n}.get(mode, "iw/2-(iw/zoom/2)+sin(on/9)*4")
            yy = {'up': "(ih-ih/zoom)*(1-on/%d)" % n}.get(mode, "ih/2-(ih/zoom/2)+cos(on/7)*4")
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf',
                f"scale=2160:3840,zoompan=z='{z}':x='{xx}':y='{yy}':d={n}:s=1080x1920:fps=30,{GRADE},format=yuv420p",
                '-frames:v', str(n), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', out], check=True)
        segs.append(out)
W, H = 1080, 1920
im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
lg = Image.open(BA + '01_Logo/VOM_logo_stacked_black.png').convert('RGBA'); lg = lg.resize((360, int(lg.height * 360 / lg.width)))
im.paste(lg, ((W - 360) // 2, 560), lg)
def ctext(y, t, f, fill):
    dr.text(((W - dr.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)
f1 = ImageFont.truetype(FONT, 52); f2 = ImageFont.truetype(MONO, 40); f3 = ImageFont.truetype(FONT, 24)
y0 = 600 + lg.height + 110
ctext(y0, 'REQUEST A', f1, '#111'); ctext(y0 + 72, 'CONSULTATION.', f1, '#111')
ctext(y0 + 190, '+91 91759 18911', f2, '#111'); ctext(y0 + 300, 'EXACTLY AS ENGINEERED.', f3, '#B07A00')
im.save('ov/end.png')
nend = int(round((DUR - END0) * 30))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', 'ov/end.png', '-vf',
    f"scale=1188:2112,zoompan=z='1+0.03*on/{nend}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p",
    '-frames:v', str(nend), '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'seg/{len(segs):02d}.mp4'], check=True)
segs.append(f'seg/{len(segs):02d}.mp4')
open('seg/list.txt', 'w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in segs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'seg/list.txt', '-c', 'copy', 'base.mp4'], check=True)
for li, lines in enumerate(TXT):
    o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o); sh = Image.new('RGBA', (W, H)); ds = ImageDraw.Draw(sh)
    sz = 62 if max(len(l) for l in lines) <= 15 else 52
    f = ImageFont.truetype(FONT, sz); y = 1380 - (len(lines) - 1) * (sz + 22)
    for k, l in enumerate(lines):
        ds.text((72, y + k * (sz + 22)), l, font=f, fill=(0, 0, 0, 220)); d.text((72, y + k * (sz + 22)), l, font=f, fill=(255, 255, 255, 255))
    d.rectangle([72, y - 44, 142, y - 40], fill=(242, 169, 0, 255))
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), o).save(f'ov/t{li}.png')
wm = Image.open(BA + '01_Logo/VOM_icon_white.png').convert('RGBA'); wm = wm.resize((64, int(wm.height * 64 / wm.width)))
a = wm.split()[3].point(lambda v: int(v * .9)); wm.putalpha(a)
g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
for y in range(1000, H):
    k = min(1, (y - 1000) / 420); gd.line([(0, y), (W, y)], fill=(0, 0, 0, int(150 * k)))
g.alpha_composite(wm, (W - 64 - 46, 46)); g.save('ov/wm.png')
inp = ['-i', 'base.mp4', '-loop', '1', '-t', f'{DUR:.2f}', '-i', 'ov/wm.png']; fc = []
fc.append(f"[0:v][1:v]overlay=0:0:enable='lt(t,{END0:.2f})'[v0]"); last = '[v0]'
for li in range(len(TXT)):
    a = marks[li]['start'] + OFF - .05 if li else 0.35; b = starts[li + 1] - .12
    inp += ['-loop', '1', '-t', f'{DUR:.2f}', '-i', f'ov/t{li}.png']; k = li + 2
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.35:alpha=1,fade=t=out:st={b - .3:.2f}:d=0.3:alpha=1[t{li}]")
    fc.append(f"{last}[t{li}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{li + 1}]"); last = f'[v{li + 1}]'
fc.append(f"{last}vignette=angle=PI/5:mode=forward:enable='lt(t,{END0:.2f})',noise=alls=4:allf=t:enable='lt(t,{END0:.2f})',format=yuv420p[vout]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-t', f'{DUR:.2f}', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', 'video.mp4'], check=True)
mix = 'audio/mix.wav'
for p in (1, 2):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'video.mp4', '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-b:v', '6000k', '-preset', 'slow',
        '-pass', str(p), '-passlogfile', 'x264', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', '-shortest',
        *(['-f', 'mp4', '/dev/null'] if p == 1 else ['VOM_Workshop_New.mp4'])], check=True)
print('ok', len(segs), DUR)
