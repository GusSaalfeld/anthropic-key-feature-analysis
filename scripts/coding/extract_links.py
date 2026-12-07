"""Every hyperlinked word or phrase in the running text of the 110 Anthropic articles (footnote markers and bare
URLs excluded), with the sentence it sits in. Reads the read-only reference html. Writes links_all.csv (all
links, for coding by Claude) and links_coding_sheet.csv (a blind random 100, seed 2022, for the analyst)."""
import csv, glob, os, random, re
from bs4 import BeautifulSoup, NavigableString
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
HERE = os.path.join(paths.CODING, 'links'); ROOT = paths.ROOT
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
team_of = {os.path.basename(p)[:-4]: t for t in TEAMS for p in glob.glob(os.path.join(paths.ANTHROPIC_TXT, t, '*.txt'))}
WORDRE = re.compile(r"[A-Za-z]{2,}")
def kind(h):
    h = h.lower()
    if h.startswith('#'): return 'same page'
    if re.search(r'arxiv\.org|doi\.org|openreview|aclanthology|nature\.com|science\.org|pnas|ssrn|biorxiv|nber\.org|sciencedirect|academic\.oup|\.pdf($|\?)|assets\.anthropic\.com|assets\.claude\.com|cdn\.sanity|proceedings', h): return 'paper/report/PDF'
    if h.startswith('/') or re.search(r'transformer-circuits\.pub|anthropic\.com|claude\.(ai|com)', h): return 'Anthropic page/product'
    if 'wikipedia.org' in h: return 'Wikipedia'
    if re.search(r'github\.com|huggingface\.co', h): return 'code/data'
    return 'other site'
rows = []
for f in sorted(glob.glob(os.path.join(paths.REFERENCE_HTML, '*.html'))):
    stem = os.path.splitext(os.path.basename(f))[0]
    if stem not in team_of: continue
    soup = BeautifulSoup(open(f, encoding='utf-8', errors='replace').read(), 'html.parser')
    for el in soup.select('.VYxBBq_MetalistContainer, .VYxBBq_Cover, .yAH-gG_Actions, dl, nav, footer, header'):
        el.decompose()
    for block in soup.find_all(['p', 'li', 'figcaption', 'td']):
        if block.find_parent(['li', 'td', 'figcaption']) and block.name == 'p':
            continue                                  # avoid counting a link twice (p inside li etc.)
        for a in block.find_all('a'):
            h = a.get('href') or ''
            t = ' '.join(a.get_text(' ').split())
            if not h or h.startswith('/search') or a.find_parent('sup') or not WORDRE.search(t) or re.match(r'(https?://|www\.)', t, re.I):
                continue
            m1, m2 = NavigableString('⟦'), NavigableString('⟧')
            a.insert_before(m1); a.insert_after(m2)
            full = ' '.join(block.get_text(' ').split())
            m1.extract(); m2.extract()
            i, j = full.find('⟦'), full.find('⟧')
            start = max(full.rfind('. ', 0, i), full.rfind('? ', 0, i), full.rfind('! ', 0, i))
            start = 0 if start < 0 else start + 2
            ends = [k for k in (full.find('. ', j), full.find('? ', j), full.find('! ', j)) if k >= 0]
            end = min(ends) + 1 if ends else len(full)
            sent = full[start:end].replace('⟦ ', '[[').replace(' ⟧', ']]').replace('⟦', '[[').replace('⟧', ']]')
            words = sent.split()
            if len(words) > 70:                        # keep 30 words either side of the link
                k = next((n for n, w in enumerate(words) if '[[' in w), 0)
                sent = ('... ' if k > 30 else '') + ' '.join(words[max(0, k - 30):k + 40]) + (' ...' if k + 40 < len(words) else '')
            rows.append({'article': stem, 'team': team_of[stem], 'destination': kind(h), 'url': h, 'linked phrase': t, 'sentence': sent})
for n, r in enumerate(rows, 1): r['id'] = n
cols = ['id', 'article', 'team', 'destination', 'url', 'linked phrase', 'sentence']
with open(os.path.join(HERE, 'links_all.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
sample = sorted(random.Random(2022).sample(rows, 100), key=lambda r: r['id'])
with open(os.path.join(HERE, 'links_coding_sheet.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=cols + ['your code (S/X/D/P/O)', 'notes']); w.writeheader()
    for r in sample: w.writerow({**r, 'your code (S/X/D/P/O)': '', 'notes': ''})
with open(os.path.join(HERE, 'links_for_reading.txt'), 'w', encoding='utf-8') as fh:
    for r in rows: fh.write(f"{r['id']}|{r['destination']}|{r['article'][11:40]}|{r['linked phrase'][:60]}|{r['sentence']}\n")
print(len(rows), 'linked phrases in', len({r['article'] for r in rows}), 'articles; coding sheet: 100')
