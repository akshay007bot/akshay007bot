"""mkdl.py <id> [<id>...]  Download Mixkit clips ONLY if their licence is "Free" (commercial use OK).
Best of 2160/1080/720 -> $STOCK/<id>.mp4 ; records licence + source page in $STOCK/sources.json"""
import sys, re, os, json, urllib.request, time
UA = {'User-Agent': 'Mozilla/5.0'}
STOCK = os.environ.get('STOCK', '/tmp/claude-0/s/777287284986/scratchpad/stock/mk')
os.makedirs(STOCK, exist_ok=True); db_f = f'{STOCK}/sources.json'
db = json.load(open(db_f)) if os.path.exists(db_f) else {}
def get(u, n=3):
    for a in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
        except Exception as e: err = e; time.sleep(2 + 3 * a)
    raise err
for i in sys.argv[1:]:
    if i in db and os.path.exists(f'{STOCK}/{i}.mp4'): print(i, 'have', db[i]['lic']); continue
    pre = json.load(open(os.environ['LICDB'])) if os.environ.get('LICDB') else {}
    if pre.get(i) == 'Free':   # licence already read from the clip's own Mixkit page
        lic, page = 'Free', f'https://mixkit.co/free-stock-video/x-{i}/'
    else:
        page = get(f'https://mixkit.co/free-stock-video/x-{i}/').geturl()
        s = get(page).read().decode('utf8', 'ignore')
        m = re.search(r'"copyrightNotice":"([^"]+)"', s); lic = m.group(1) if m else '?'
    if lic != 'Free': print(i, 'SKIP licence:', lic); db[i] = dict(lic=lic, page=page); continue
    for q in (2160, 1080, 720):
        try:
            r = get(f'https://assets.mixkit.co/videos/{i}/{i}-{q}.mp4', 1); open(f'{STOCK}/{i}.mp4', 'wb').write(r.read()); break
        except Exception: continue
    else: print(i, 'no file'); continue
    db[i] = dict(lic=lic, page=page, q=q); print(i, 'ok', q, page)
json.dump(db, open(db_f, 'w'), indent=1)
