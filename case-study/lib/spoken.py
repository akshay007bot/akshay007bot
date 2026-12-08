"""Turn script text into what the voice should actually say.
TTS reads digits and acronyms badly ("nineteen hundred and ninety-five", "seo" as a word), so every VO line goes
through speak() before Kokoro. The on-screen text keeps the original spelling.

  1995 -> nineteen ninety-five      2014 -> twenty fourteen     2005 -> two thousand five
  750+ -> seven hundred and fifty plus     25,000+ -> twenty-five thousand plus     40% -> forty percent
  5X -> five X    SEO -> S-E-O    AI -> A-I    B2B -> B-to-B    iOceane -> Eye-Ocean    & -> and
Per-reel extras: reel.json "pronounce": {"Annova": "Ah-nova"}  (whole-word, case-sensitive).
"""
import re

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = ' ten twenty thirty forty fifty sixty seventy eighty ninety'.split(' ')


def words(n):
    n = int(n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else '-' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' and ' + words(n % 100))
    for div, name in ((10**9, 'billion'), (10**6, 'million'), (1000, 'thousand')):
        if n >= div:
            r = n % div
            return words(n // div) + ' ' + name + ('' if r == 0 else (' and ' if r < 100 else ' ') + words(r))


def year(n):
    n = int(n)
    if 2000 <= n <= 2009: return 'two thousand' + ('' if n == 2000 else ' ' + ONES[n % 10])
    hi, lo = divmod(n, 100)
    return words(hi) + ' ' + ('hundred' if lo == 0 else ('oh-' + ONES[lo] if lo < 10 else words(lo)))


ACRONYMS = {'SEO': 'S-E-O', 'AEO': 'A-E-O', 'GEO': 'G-E-O', 'AI': 'A-I', 'CAC': 'C-A-C', 'ROI': 'R-O-I', 'ROAS': 'row-as',
            'UI': 'U-I', 'UX': 'U-X', 'B2B': 'B-to-B', 'B2C': 'B-to-C', 'D2C': 'D-to-C', 'CRM': 'C-R-M', 'CTA': 'C-T-A',
            'SaaS': 'sass', 'HVAC': 'H-vac', 'QR': 'Q-R', 'GST': 'G-S-T', 'MRI': 'M-R-I', 'IT': 'I-T', 'PR': 'P-R'}


# Names Kokoro gets wrong (checked against its phonemes). Respelled so they sound the way people say them in India.
SAY = {'Rishikesh': 'Rishi-kesh', 'Nepal': 'Nay-paal', 'Bengaluru': 'Benga-loo-roo', 'Bangalore': 'Banga-lore',
       'Indiranagar': 'Indira-nagar', 'Ayurveda': 'Aa-yur-vay-da', 'Ayurvedic': 'Aa-yur-vay-dic', 'Ayur': 'Aa-yur',
       'lakh': 'laakh', 'lakhs': 'laakhs', 'travellers': 'travelers', 'traveller': 'traveler', 'travelling': 'traveling',
       'WhatsApp': 'Whats-app'}


def speak(text, extra=None):
    t = text
    extra = {**SAY, **(extra or {})}
    for k, v in extra.items(): t = re.sub(r'(?<![\w-])' + re.escape(k) + r'(?![\w-])', v, t)
    t = re.sub(r'\biOceane\b|\bIOCEANE\b|\bioceane\b', 'Eye-Ocean', t)
    t = re.sub(r'\bDr\.\s*', 'Doctor ', t)
    t = t.replace('&', ' and ').replace('·', ',').replace('×', ' by ').replace('→', ' to ').replace('—', ', ').replace('–', ' to ')
    t = re.sub(r'\b(\d+)\s*[xX]\b', lambda m: words(m.group(1)) + ' X', t)
    t = re.sub(r'(\d[\d,]*(?:\.\d+)?)\s*%', lambda m: num(m.group(1)) + ' percent', t)
    t = re.sub(r'(\d[\d,]*)\s*\+', lambda m: num(m.group(1)) + ' plus', t)
    t = re.sub(r'\b(\d+)\s*(st|nd|rd|th)\b', lambda m: ordinal(int(m.group(1))), t)
    t = re.sub(r'\b(1[2-9]\d\d|20\d\d)s\b', lambda m: year(m.group(1)).rsplit(' ', 1)[0] + ' ' + plural(year(m.group(1)).rsplit(' ', 1)[-1]), t)
    t = re.sub(r'\b(1[2-9]\d\d|20\d\d)\b', lambda m: year(m.group(1)), t)                 # years, said like people say them
    t = re.sub(r'\b\d[\d,]*(?:\.\d+)?\b', lambda m: num(m.group(0)), t)
    t = re.sub(r'(?<![\w-])(' + '|'.join(map(re.escape, ACRONYMS)) + r')(?![\w-])', lambda m: ACRONYMS[m.group(1)], t)
    return re.sub(r'\s+', ' ', t).replace(' ,', ',').strip()


def num(s):
    s = s.replace(',', '')
    if '.' in s:
        a, b = s.split('.'); return words(a) + ' point ' + ' '.join(ONES[int(d)] for d in b)
    return words(s)


def ordinal(n):
    w = words(n); last = re.split(r'[ -]', w)[-1]
    irr = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}
    new = irr.get(last) or (last[:-1] + 'ieth' if last.endswith('y') else last + 'th')
    return w[: len(w) - len(last)] + new


def plural(w): return w[:-1] + 'ies' if w.endswith('y') else w + 's'


if __name__ == '__main__':
    import sys
    for s in sys.argv[1:] or ['Since 1995, 750+ expeditions.', 'SEO, AEO & GEO in AI search', 'In 2014 and 2005 and 1900', '25,000+ patients, 40% more, 5X', "Dr. Lohit's 18+ years, 1000+ devices, 3.5 stars, 2nd"]:
        print(s, '->', speak(s))
