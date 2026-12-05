"""Cross-check of the text extraction against Trafilatura 2.4.0 (Barbaresi, 2021), run with plain-text output,
no tables, comments, images, links or formatting. Compares, line by line, what each method keeps.
Run:  python compare_trafilatura.py > "extraction check.txt"
"""
import csv, glob, os, re, warnings, unicodedata
warnings.filterwarnings('ignore')
from collections import Counter
import trafilatura
from bs4 import BeautifulSoup
R = os.path.dirname(os.path.abspath(__file__))
src = open(f'{R}/to_txt.py', encoding='utf-8').read(); stats = Counter()
exec(src[src.index('ASCII = {'):src.index('def prose_like')]); exec(src[src.index('def to_ascii'):src.index('def convert')])
def norm(t): return ' '.join(re.findall(r'[a-z0-9]+', to_ascii(t).lower()))
def ext(html): return trafilatura.extract(html, output_format='txt', include_tables=False, include_comments=False, include_images=False, include_links=False, include_formatting=False) or ''
TEAMS = {'alignment','economics','frontier red team','interpretability','societal impacts','science','engineering'}
rows = [r for r in csv.DictReader(open(f'{R}/reference html/manifest.csv', encoding='utf-8-sig')) if r['folder'] in TEAMS]
miss, extra = Counter(), Counter()
total_ours = total_traf = 0
for r in rows:
    raw = open(f'{R}/reference html/{r["file"]}', encoding='utf-8').read()
    t = ext(raw); tn = norm(t)
    ours = open(f'{R}/txt/{r["folder"]}/{r["file"][:-5]}.txt').read()
    total_ours += len(ours.split()); total_traf += len(t.split())
    s = BeautifulSoup(open(f'{R}/{r["folder"]}/{r["file"]}', encoding='utf-8').read(), 'lxml')
    cat = {}
    for el in s.find_all(['figcaption', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'p', 'blockquote']):
        k = norm(el.get_text(' '))
        if k and k not in cat:
            anc = el.find_parent(class_=re.compile('footnote', re.I))
            cat[k] = 'footnote' if anc else ('caption' if el.name == 'figcaption' or el.find_parent('figure') else
                     'title/heading' if el.name[0] == 'h' else 'list item' if el.name == 'li' else 'quote' if el.name == 'blockquote' else 'paragraph')
    for i, l in enumerate(ours.split('\n')):
        k = norm(l)
        if k and k not in tn:
            c = 'title/heading' if i == 0 else cat.get(k) or next((v for kk, v in cat.items() if k in kk), 'other')
            miss[c] += len(l.split())
    # extras: trafilatura lines not in ours; are they from <pre> blocks or the French section?
    on = norm(ours)
    pre = ' '.join(norm(p.get_text(' ')) for p in BeautifulSoup(raw, 'lxml').find_all(['pre', 'code']))
    for l in t.split('\n'):
        k = norm(l)
        if k and k not in on:
            extra['code/transcript (pre)' if k in pre else 'French' if re.search(r'\b(les|des|est|une|pour|dans)\b', l) and r['file'].startswith('2026-07-14') else 'other'] += len(l.split())
print(f'words: ours {total_ours:,}  trafilatura {total_traf:,}')
print('in ours, missing from trafilatura:', {k: f'{v:,}' for k, v in miss.most_common()}, f'total {sum(miss.values()):,}')
print('in trafilatura, not in ours:      ', {k: f'{v:,}' for k, v in extra.most_common()}, f'total {sum(extra.values()):,}')
# HTML papers
print('\nHTML papers (our extraction vs trafilatura):')
for f in sorted(glob.glob(f'{R}/comparison/papers/raw/*.html')):
    t = ext(open(f, encoding='utf-8', errors='replace').read())
    ours = open(f'{R}/comparison/papers/{os.path.basename(f)[:-5]}.txt').read()
    a, b = set(norm(ours).split('  ')), None
    on, tn = norm(ours), norm(t)
    ol = [norm(l) for l in ours.split('\n') if norm(l)]
    kept = sum(len(l.split()) for l in ol if l in tn) / max(sum(len(l.split()) for l in ol), 1)
    tl = [norm(l) for l in t.split('\n') if norm(l)]
    found = sum(len(l.split()) for l in tl if l in on) / max(sum(len(l.split()) for l in tl), 1)
    print(f'  {os.path.basename(f)[:50]:50} ours {len(ours.split()):6} traf {len(t.split()):6} | ours kept {kept:.0%} | traf in ours {found:.0%}')
