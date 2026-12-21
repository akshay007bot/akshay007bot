"""Gate 1: draft reel.json (concept + script + caption) from the research, for the owner to approve or edit.
Usage: python draft.py <workdir> [--no-llm]

Writes <workdir>/reel.json and prints the script table. Uses the local Ollama model (free) when it is running;
otherwise writes a structural draft from the case-study sections. Either way a human (or Claude in chat) should
read and sharpen the lines before `case-study make`. Facts come ONLY from research/cs.txt and the client's site.
"""
import json, os, re, sys, urllib.request, random

WORK = sys.argv[1]; NO_LLM = '--no-llm' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
info = json.load(open(f'{WORK}/research/research.json'))
prep = json.load(open(f'{WORK}/assets/prep.json')) if os.path.exists(f'{WORK}/assets/prep.json') else {}
reg = json.load(open(f'{ROOT}/registry.json'))
cs = open(f'{WORK}/research/cs.txt').read()
client_txt = open(f'{WORK}/research/client.txt').read() if os.path.exists(f'{WORK}/research/client.txt') else ''

name = re.sub(r'\s*(\bx\b|×)\s*iOceane.*$', '', info.get('title') or '', flags=re.I)
name = re.sub(r'\s*[|\-–—:].*$', '', name).strip() or info['slug'].replace('-', ' ').title()
used_kw = {r['keyword'] for r in reg['reels'] if r.get('keyword')} | set(reg.get('reserved_keywords', {})); used_lay = [r['layout'] for r in reg['reels'] if r.get('layout')]
layouts = ['diagonal', 'split', 'alternate', 'slash', 'wave']
layout = min(layouts, key=lambda l: (used_lay[-2:].count(l), used_lay.count(l)))  # least recently/often used
NOUNS = r'year|client|patient|project|expedition|device|model|customer|award|brand|product|store|outlet|member|student|location|city|countr|team|employee|order|review'
def fact_score(f): return (f['suffix'] == '+') * 2 + bool(re.search(NOUNS, f['label'], re.I)) * 3 + (len(f['label'].split()) == 1)
facts, seen_n = [], set()
for f in sorted([f for f in info.get('client_numbers', []) if f['label'] != 'since' and f['n'] >= 5], key=fact_score, reverse=True):
    if f['n'] in seen_n: continue
    seen_n.add(f['n']); facts.append(f)
facts = facts[:3]
since = next((f for f in info.get('client_numbers', []) + info.get('cs_numbers', []) if f['label'] == 'since'), None)
results = [f for f in info.get('cs_numbers', []) if f['suffix'] in ('%', 'X')][:3]
services = [s for s in info['sections'].get('solution', []) if 3 < len(s) < 140][:4]


def ollama(prompt):
    try:
        tags = json.load(urllib.request.urlopen('http://127.0.0.1:11434/api/tags', timeout=15))
        models = [m['name'] for m in tags.get('models', [])]
        if not models: return None
        model = next((m for m in models if 'llama3' in m or 'qwen' in m), models[0])
        req = urllib.request.Request('http://127.0.0.1:11434/api/generate', data=json.dumps(
            {'model': model, 'prompt': prompt, 'stream': False, 'format': 'json', 'options': {'temperature': 0.8}}).encode(),
            headers={'Content-Type': 'application/json'})
        return json.loads(json.load(urllib.request.urlopen(req, timeout=600))['response'])
    except Exception as e:
        print('(ollama unavailable:', e, ')'); return None


rules = open(f'{ROOT}/rules/house-style.md').read() + '\n' + open(f'{ROOT}/rules/brand-and-rules.md').read()
prompt = f"""You are iOceane Studio's senior creative director. Write a 30-38 second 9:16 case-study reel script about our client.
Follow these house rules exactly:
{rules}

CASE STUDY PAGE (the only facts about our work):
{cs[:5000]}

CLIENT'S OWN SITE (client facts allowed):
{client_txt[:2500]}

Already-used keywords (do not reuse): {', '.join(sorted(used_kw))}
Return JSON only with these keys:
{{"concept": "one-line concept", "keyword": "ONE OR TWO WORD COMMENT KEYWORD",
 "hook": ["first line, curiosity, max 8 words", "second line, the twist, max 8 words"],
 "intro": "one short line introducing the client with a real fact, max 12 words",
 "challenge": "the problem in one line, max 12 words",
 "chapters": [{{"label": "service name from the case study", "vo": "what WE did, max 14 words"}}],
 "proof": "payoff line, max 14 words, only real facts",
 "cta": "question to the viewer, max 10 words",
 "caption_hook": "", "caption_payoff": "", "tags": ["#..."]}}
Use 3 or 4 chapters, only for services listed in the case study. Narrate as "we". Write the brand as Eye-Ocean in voice lines.
Total voice lines about 95 words."""

d = None if NO_LLM else ollama(prompt)
if not d:
    # structural fallback: real facts in place, wording marked for a human pass
    def short(s, n=12):  # first clause, max n words
        s = re.split(r'[,;.]| with | so ', s)[0].strip(); w = s.split(); return ' '.join(w[:n]) + '.'
    secs = info['sections'].get('chapters') or []
    ch = [{'label': c['title'][:28], 'vo': 'We ' + short(c['approach'][0])[0].lower() + short(c['approach'][0])[1:] if c.get('approach') else c['title']} for c in secs[:4]]
    ch = ch or [{'label': re.sub(r'[:.].*$', '', s)[:28], 'vo': s[:110]} for s in services] or [
        {'label': 'Brand', 'vo': 'We sharpened the brand around one clear promise.'},
        {'label': 'Website', 'vo': 'We rebuilt the website for the people who actually decide.'},
        {'label': 'Search', 'vo': 'We made them findable on Google and in AI answers.'}]
    chal = (info['sections'].get('challenge') or ['Great work, but online nobody could tell.'])[0]
    d = {'concept': f'DRAFT — {name}: what changed when the outside finally matched the inside',
         'keyword': random.choice([k for k in ['PROOF', 'SIGNAL', 'FIRST LOOK', 'UPGRADE', 'CLARITY', 'SPOTLIGHT'] if k not in used_kw]),
         'hook': [f'Everyone who knows {name} trusts them.', 'Everyone else had to guess.'],
         'intro': f'{name}' + (f', since {since["n"]}.' if since else '.'),
         'challenge': chal[:120], 'chapters': ch[:4],
         'proof': 'Same company. Now it finally looks like it.', 'cta': 'Does your website show how good you are?',
         'caption_hook': '', 'caption_payoff': '', 'tags': []}
    print('!! LLM draft unavailable: wrote a structural draft. Sharpen the lines before `make` (or ask Claude to).')

kw = re.sub(r'[^A-Z ]', '', str(d.get('keyword', 'PROOF')).upper()).strip()[:16] or 'PROOF'
if kw in used_kw: kw = kw + ' 2'
chapters = d.get('chapters', [])[:4]
lines = [
    {'type': 'hook', 'world': 'client', 'vo': d['hook'][0], 'accent': [], 'pause': 0.25},
    {'type': 'line', 'world': 'client', 'vo': d['hook'][1] if len(d['hook']) > 1 else '', 'accent': [], 'pause': 0.35},
    {'type': 'intro', 'world': 'both', 'vo': d['intro'], 'sub': ' · '.join(filter(None, [f'since {since["n"]}' if since else None])) or None,
     'facts': [{'n': f['n'], 'suffix': f['suffix'] or '+', 'label': f['label'].split()[0].title()} for f in facts], 'pause': 0.3},
    {'type': 'challenge', 'world': 'client', 'label': 'The challenge', 'vo': d['challenge'], 'accent': [], 'pause': 0.45},
]
for i, c in enumerate(chapters):
    lines.append({'type': 'chapter', 'world': 'both', 'label': f'{i + 1:02d} · {c["label"]}', 'vo': c['vo'], 'device': 'laptop' if i % 2 == 0 else 'phone', 'scroll': round(0.15 * i, 2), 'pause': 0.25})
lines.append({'type': 'proof', 'world': 'io', 'label': 'The result', 'vo': d['proof'], 'pause': 0.4,
              'facts': [{'n': f['n'], 'suffix': f['suffix'], 'label': f['label'].split()[0].title()} for f in results]})
lines.append({'type': 'cta', 'world': 'both', 'vo': d['cta'], 'pause': 0.2})
lines = [l for l in lines if l['vo']]

reel = {
    'slug': info['slug'], 'client': name, 'client_url': info.get('client_url'), 'case_study_url': info['case_study_url'],
    'status': 'draft — review the lines, then run: case-study make ' + info['slug'],
    'concept': d.get('concept', ''), 'keyword': kw, 'layout': layout,
    'voice': 'am_michael', 'speed': 1.1, 'whatsapp': '+91 90199 31101',
    'palette': prep.get('palette'), 'client_font': prep.get('client_font'),
    'lines': lines,
    'caption': {'hook': d.get('caption_hook') or d['hook'][0], 'client_facts': ', '.join(f"{f['n']}{f['suffix']} {f['label']}" for f in facts),
                'problem': d['challenge'], 'steps': [c['label'] + ': ' + c['vo'].replace('Eye-Ocean', 'iOceane') for c in chapters],
                'payoff': d.get('caption_payoff') or d['proof'], 'question': d['cta'],
                'tags': (d.get('tags') or [])[:10]},
    'confirm': ['The client has approved being featured (logo, website and images).', 'WhatsApp +91 90199 31101 is correct.',
                f'Someone replies to every "{kw}" comment.'] + (['Double-check the result numbers against the case study before posting.'] if results else []),
}
json.dump(reel, open(f'{WORK}/reel.json', 'w'), indent=1, ensure_ascii=False)
words = sum(len(l['vo'].split()) for l in lines)
print(f"\nCONCEPT: {reel['concept']}\nKEYWORD: {kw}   LAYOUT: {layout}   WORDS: {words} (aim 90–105)\n")
for l in lines: print(f"{l['type']:<10}{l['world']:<7}{l['vo']}")
print(f'\nGate 1 → edit {WORK}/reel.json, then: case-study make {info["slug"]}')
