"""Peer AI-lab corpus: Google DeepMind blog posts from the study year, as prose-only text for MAT.

Selection (from deepmind/raw/manifest.csv, the pages' own metadata):
  published 27 Nov 2025 - 27 Nov 2026 (the Anthropic corpus window), and
  section Research, Science, or Responsibility & Safety (the blog's research areas).
  Excluded: section Models (model and product launches, which Anthropic publishes under /news, not
  /research) and Company. Flagged in the log for sensitivity checks, but kept: partnership/funding
  announcements (title mentions partner/partnership/funding) and the same-day Co-Scientist series.
Extraction uses the page's own markup, matching the Anthropic articles (to_txt.py):
  kept: title (h1), lead paragraph, body paragraphs (rich-text), headings, list items, quotations,
        figure captions
  removed: date/section/author line, names under pull quotes, share and link buttons and short
        calls to action ("Read our technical report", "Learn more about X"), the
        "Related posts" cards, images, video, code blocks, tables, Acknowledgements/References/Authors sections
Then the to_txt.py line pipeline: plain ASCII, lines without letters dropped, runs of 3+ short fragments
dropped. Output: deepmind/txt/<date> <slug>.txt (MAT is run on this folder) and deepmind/selection_log.csv.
Run:  python extract_deepmind.py
"""
import csv, os, re, unicodedata
from collections import Counter
from bs4 import BeautifulSoup, NavigableString

stats = Counter()
HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.DEEPMIND, 'raw')
TXT = os.path.join(paths.DEEPMIND, 'txt')
src = open(paths.TO_TXT, encoding='utf-8').read()
exec(src[src.index('ASCII = {'):src.index('def prose_like')])        # same ASCII table as the articles
exec(src[src.index('def to_ascii'):src.index('def convert')])
START, END = '2025-11-27', '2026-11-27'
SECTIONS = {'Research', 'Science', 'Responsibility & Safety'}
BLOCK = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote', 'figcaption', 'div', 'section', 'br', 'tr', 'dt', 'dd']
BACK = re.compile(r'\s*(Acknowledge?ments?|References|Bibliography|Related posts|Footnotes?|Notes|(Research )?Authors?|Contributors)\s*$', re.I)
CTA = re.compile(r'(Learn more|Try|Read|Explore|Visit|Watch|Download|Sign up|Get started|Find out)\b[^.!?]{0,70}$', re.I)
END_PUNCT = re.compile(r'[.!?:]["\')]?$')               # a line that ends like a sentence


def convert(path):
    s = BeautifulSoup(open(path, encoding='utf-8', errors='replace').read(), 'lxml')
    main = s.find('main')
    title = ' '.join(main.find('h1').get_text(' ', strip=True).split())
    for el in main.select('script, style, noscript, svg, img, picture, video, iframe, audio, canvas, pre, table, '
                          'button, .cover__text--eyebrow__container, .cover__text--authors, .cover__button-group, '
                          '.share-list, .button-group, figcaption.quote__author, h1'):
        el.decompose()
    # back matter: from an Acknowledgements/References/Related posts heading to the end of the article
    for h in main.find_all(['h2', 'h3', 'h4']):
        if h.parent is not None and BACK.match(h.get_text(' ', strip=True)):
            for el in list(h.find_all_next()):
                if el.parent is not None:
                    el.extract()
            h.extract()
            break
    for el in main.find_all(BLOCK):
        el.insert_before(NavigableString('\n'))
        el.append(NavigableString('\n'))
    lines = []
    for line in [title] + to_ascii(main.get_text('')).split('\n'):
        line = to_ascii(line)
        line = re.sub(r'[ \t]+', ' ', line).strip()
        line = re.sub(r'\s+([,.;:!?])', r'\1', line)
        if re.search(r'[A-Za-z]', line) and not (len(line.split()) <= 10 and CTA.fullmatch(line)):
            lines.append(line)                       # (CTA: link-button lines such as "Learn more about X")
    lines = [l for i, l in enumerate(lines) if i == 0 or l != lines[i - 1]]
    # name/affiliation lines placed right after a quotation (pull-quote credits typed into the body text)
    lines = [l for i, l in enumerate(lines) if not (i > 0 and lines[i - 1].endswith('"') and len(l.split()) <= 12
                                                    and not END_PUNCT.search(l))]
    short = [len(l.split()) <= 4 and not END_PUNCT.search(l) for l in lines]
    keep, i = [True] * len(lines), 1                 # line 0 is the title
    while i < len(lines):
        j = i
        while j < len(lines) and short[j]:
            j += 1
        if j - i >= 3:
            keep[i:j] = [False] * (j - i)
        i = max(j, i + 1)
    return '\n\n'.join(l for l, k in zip(lines, keep) if k) + '\n'


os.makedirs(TXT, exist_ok=True)
log = []
for r in csv.DictReader(open(os.path.join(RAW, 'manifest.csv'), encoding='utf-8-sig')):
    if not (START <= (r['date'] or '') <= END):
        continue
    chosen = r['section'] in SECTIONS
    flag = ('partnership/funding announcement' if re.search(r'partner|funding', r['title'], re.I) else
            'Co-Scientist series' if r['title'].startswith('Co-Scientist') else '')
    rec = {'file': '', 'date': r['date'], 'section': r['section'], 'title': r['title'], 'url': r['url'],
           'selected': chosen, 'reason': 'research area' if chosen else f'section {r["section"]} (launch/company post)',
           'sensitivity flag': flag, 'words': ''}
    if chosen:
        txt = convert(os.path.join(RAW, r['slug'] + '.html'))
        name = f'{r["date"]} {r["slug"]}'[:120] + '.txt'
        open(os.path.join(TXT, name), 'w', encoding='ascii', newline='\r\n').write(txt)
        rec.update(file=name, words=len(txt.split()))
    log.append(rec)
log.sort(key=lambda x: x['date'])
with open(os.path.join(paths.DEEPMIND, 'selection_log.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=list(log[0]))
    w.writeheader()
    w.writerows(log)
sel = [x for x in log if x['selected']]
print(f'{len(log)} posts in the study year; {len(sel)} selected, {len(log) - len(sel)} excluded')
print('flags:', Counter(x['sensitivity flag'] for x in sel if x['sensitivity flag']))
w_ = sorted(x['words'] for x in sel)
print(f'words: total {sum(w_):,}, median {w_[len(w_)//2]}, min {w_[0]}, max {w_[-1]}')
