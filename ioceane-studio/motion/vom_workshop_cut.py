import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
U = '/root/.claude/uploads/d8c5363c-1e02-5929-809c-f15dce6b48fb/'
SRC = {x[:8]: U + x for x in os.listdir(U) if 'WhatsApp' in x}
SH = json.load(open('/tmp/claude-0/s/777287284986/scratchpad/ref/shots.json'))
BA = '/home/user/akshay007bot/ioceane-studio/pack/iOceane_Client_Pack/03_Brand_Assets/VOM/'
FONT, MONO = BA + 'Michroma-Regular.ttf', BA + 'JetBrainsMono-Variable.ttf'
OFF = 0.6
marks = json.load(open('audio/marks.json'))
MAP = [[0, 6], [4, 13], [15, 36], [33, 41], [16, 39], [14], [9, 10], [25], [5, 3, 28]]
TXT = [["SOME CARS", "AREN'T SERVICED."], ["THEY'RE RESTORED,", "TO SPEC."], ["EVERY PART,", "INSPECTED."], ["EVERY BOLT, TORQUED", "TO FACTORY VALUE."],
       ["EVERY COMPONENT,", "REFITTED BY HAND."], ["ONE TECHNICIAN."], ["FACTORY PROCEDURE."], ["GENUINE PARTS."], ["PORSCHE · BMW", "MERCEDES-BENZ · AUDI", "RANGE ROVER"]]
starts = [0] + [m['start'] + OFF - .1 for m in marks[1:]]
END0 = starts[9]; DUR = round(marks[-1]['end'] + OFF + 1.6, 2)
os.makedirs('seg', exist_ok=True); os.makedirs('ov', exist_ok=True)
GRADE = "eq=contrast=1.06:saturation=0.82:brightness=-0.02,curves=preset=medium_contrast,colorbalance=bs=.04:bm=.02"
segs = []
for li, shots in enumerate(MAP):
    win = starts[li + 1] - starts[li]; d = win / len(shots)
    for si in shots:
        n, a, b = SH[si]; L = b - a - .15; sp = max(1.0, (d + .02) / L)   # slow-mo if the shot is short
        out = f'seg/{len(segs):02d}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a + .08), '-t', str(min(L, d / sp + .1)), '-i', SRC[n], '-an', '-vf',
            f"setpts={sp:.3f}*PTS,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,{GRADE},fps=30,trim=duration={d:.3f},setpts=PTS-STARTPTS",
            '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)
        segs.append(out)
# end card: white, black logo (their end-card style) + CTA
W, H = 1080, 1920
im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
lg = Image.open(BA + '01_Logo/VOM_logo_stacked_black.png').convert('RGBA'); s = 360 / lg.width; lg = lg.resize((360, int(lg.height * s)))
im.paste(lg, ((W - 360) // 2, 560), lg)
def ctext(y, t, f, fill):
    w = dr.textlength(t, font=f); dr.text(((W - w) / 2, y), t, font=f, fill=fill)
f1 = ImageFont.truetype(FONT, 52); f2 = ImageFont.truetype(MONO, 40); f3 = ImageFont.truetype(FONT, 24)
y0 = 600 + lg.height + 110
ctext(y0, 'REQUEST A', f1, '#111'); ctext(y0 + 72, 'CONSULTATION.', f1, '#111')
ctext(y0 + 190, '+91 91759 18911', f2, '#111'); ctext(y0 + 300, 'EXACTLY AS ENGINEERED.', f3, '#B07A00')
im.save('ov/end.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(DUR - END0), '-i', 'ov/end.png', '-vf',
    "scale=1188:2112,zoompan=z='1+0.03*on/(30*6)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p",
    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', f'seg/{len(segs):02d}.mp4'], check=True)
segs.append(f'seg/{len(segs):02d}.mp4')
open('seg/list.txt', 'w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in segs))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'seg/list.txt', '-c', 'copy', 'base.mp4'], check=True)
# text overlays (transparent PNGs), lower third, Michroma, soft shadow
for li, lines in enumerate(TXT):
    o = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(o)
    sz = 62 if max(len(l) for l in lines) <= 18 else 52
    f = ImageFont.truetype(FONT, sz); y = 1380 - (len(lines) - 1) * (sz + 22)
    sh = Image.new('RGBA', (W, H)); ds = ImageDraw.Draw(sh)
    for k, l in enumerate(lines):
        ds.text((72, y + k * (sz + 22)), l, font=f, fill=(0, 0, 0, 200)); d.text((72, y + k * (sz + 22)), l, font=f, fill=(255, 255, 255, 255))
    d.rectangle([72, y - 44, 72 + 70, y - 40], fill=(242, 169, 0, 255))
    o = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), o); o.save(f'ov/t{li}.png')
# watermark: small white VOM icon top-right, like their videos
wm = Image.open(BA + '01_Logo/VOM_icon_white.png').convert('RGBA'); wm = wm.resize((64, int(wm.height * 64 / wm.width))); wm.save('ov/wm.png')
inp = ['-i', 'base.mp4', '-i', 'ov/wm.png']; fc = []; last = '[0:v]'
fc.append(f"{last}null[v0]"); last = '[v0]'
for li in range(len(TXT)):
    a = marks[li]['start'] + OFF - .05 if li else 0.35; b = starts[li + 1] - .12
    inp += ['-loop', '1', '-t', f'{DUR:.2f}', '-i', f'ov/t{li}.png']; k = li + 2
    fc.append(f"[{k}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.35:alpha=1,fade=t=out:st={b - .3:.2f}:d=0.3:alpha=1[t{li}]")
    fc.append(f"{last}[t{li}]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{li + 1}]"); last = f'[v{li + 1}]'
fc.append(f"{last}vignette=angle=PI/5:mode=forward:enable='lt(t,{END0:.2f})',noise=alls=4:allf=t:enable='lt(t,{END0:.2f})',format=yuv420p[vout]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inp, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-t', f'{DUR:.2f}', '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', 'video.mp4'], check=True)
json.dump({'DUR': DUR, 'OFF': OFF, 'starts': starts, 'END0': END0}, open('timing.json', 'w'))
print('video ok', DUR)
