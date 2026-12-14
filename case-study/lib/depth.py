"""2.5D depth layers for cinematic photo moves (CPU, free).
For each photo: rembg cuts out the subject (fg.png, faint smoke/edges removed), OpenCV inpaints the hole in the
background (bg.jpg), so the template can move the two layers at different speeds like a dolly shot.
Usage: python depth.py <workdir>      -> assets/photos/<name>_fg.png + <name>_bg.jpg, and assets/depth.json
"""
import json, os, subprocess, sys
import numpy as np, cv2
from PIL import Image

W = sys.argv[1]; A = f'{W}/assets'; prep = json.load(open(f'{A}/prep.json'))
REMBG = os.path.join(os.path.dirname(sys.executable), 'rembg')
out = {}
for i, p in enumerate(prep.get('photos', [])):
    src = f'{A}/{p}'; base = os.path.splitext(src)[0]; fg, bg = base + '_fg.png', base + '_bg.jpg'
    if not os.path.exists(fg):
        subprocess.run([REMBG, 'i', '-m', 'isnet-general-use', src, fg], check=True, capture_output=True)
    im = np.array(Image.open(fg).convert('RGBA'))
    a = im[..., 3].astype(float)
    a = np.clip((a - 110) * 1.9, 0, 255)                       # drop faint smoke / halo so only the solid subject moves
    cover = (a > 20).mean()
    if cover < 0.04 or cover > 0.8: print('skip depth (subject too small/large):', p, round(cover, 2)); continue
    im[..., 3] = a.astype(np.uint8); Image.fromarray(im).save(fg)
    if not os.path.exists(bg):
        img = cv2.imread(src); m = (a > 20).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((25, 25), np.uint8))
        small = cv2.resize(img, None, fx=.5, fy=.5); ms = cv2.resize(m, None, fx=.5, fy=.5)
        fill = cv2.resize(cv2.inpaint(small, ms, 9, cv2.INPAINT_TELEA), (img.shape[1], img.shape[0]))
        fill = cv2.GaussianBlur(fill, (0, 0), 6)
        mm = cv2.GaussianBlur(m, (0, 0), 8)[..., None] / 255.0
        cv2.imwrite(bg, (img * (1 - mm) + fill * mm).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    out[i] = {'fg': os.path.relpath(fg, A), 'bg': os.path.relpath(bg, A)}
    print('depth', p, 'subject', round(cover * 100), '%')
json.dump(out, open(f'{A}/depth.json', 'w'), indent=1)
