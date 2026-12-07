"""Without titles, headings, captions and short unpunctuated lines: one text-preparation rule for Anthropic and the
press releases (the student reports are body prose only already: one paragraph-free line per file, heading words in
1 of 153 files). Rule 2 also drops some short list items and fragments, so the check is not "body paragraphs only".

Rule, the same for Anthropic and the press releases (applied to the analysed texts, line by line):
  1. drop the first line (the title; MICUSP texts have none, see below)
  2. drop lines of 20 words or fewer that do not end in sentence punctuation (. ! ? or :, optionally followed by a
     quote or bracket; longer lines are body prose that lost its full stop):
     headings, subheadings, list labels, stray captions
  3. drop lines that begin like a caption: Figure/Fig./Table/Chart/Exhibit + number
  4. Anthropic only, because its HTML marks them: drop lines that are a heading (h1-h6) or a figure caption
     (figcaption) on the page, even when they end in a full stop
MICUSP files begin with body prose (no title line), so rule 1 is skipped there.
Writes corpus/extraction-check/body-only/<corpus>/ and body_only_removed.csv (every dropped line, with the rule).
"""
import csv, glob, os, re
from bs4 import BeautifulSoup

import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
ROOT = paths.ROOT
OUT = os.path.join(paths.EXTRACTION, 'body-only')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
src = open(paths.TO_TXT, encoding='utf-8').read()
ns = {}
exec(src[:src.index('def convert(')], ns)               # to_ascii(), as used to make the analysed texts
END = re.compile(r'[.!?:]["\')\]]*$')
CAPTION = re.compile(r'(Figure|Fig\.|Table|Chart|Exhibit)\s*\d', re.I)
norm = lambda t: re.sub(r'\s+([,.;:!?])', r'\1', re.sub(r'\s+', ' ', ns['to_ascii'](t))).strip()


def marked_lines(html):
    s = BeautifulSoup(open(html, encoding='utf-8').read(), 'lxml')
    return {norm(el.get_text(' ', strip=True)) for el in s.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'figcaption'])}


removed = []
for corpus, files, title in [
        ('anthropic', [p for t in TEAMS for p in glob.glob(os.path.join(paths.ANTHROPIC_TXT, t, '*.txt'))], True),
        ('spr', glob.glob(os.path.join(paths.SPR, '*.txt')), True),
        ('micusp', glob.glob(os.path.join(paths.MICUSP, '*.txt')), False)]:
    os.makedirs(os.path.join(OUT, corpus), exist_ok=True)
    before = after = 0
    for f in sorted(files):
        name = os.path.basename(f)
        marked = set()
        if corpus == 'anthropic':
            team = os.path.basename(os.path.dirname(f))
            marked = marked_lines(os.path.join(paths.ANTHROPIC_HTML, team, name[:-4] + '.html'))
        lines = [l.strip() for l in open(f, encoding='utf-8', errors='replace').read().split('\n') if l.strip()]
        keep = []
        for i, l in enumerate(lines):
            rule = ('1 title' if title and i == 0 else '4 heading/caption (HTML)' if l in marked or norm(l) in marked
                    else '3 caption' if CAPTION.match(l) else '2 no sentence punctuation' if not END.search(l) and len(l.split()) <= 20 else None)
            if rule:
                removed.append({'corpus': corpus, 'text': name, 'rule': rule, 'words': len(l.split()), 'line': l[:200]})
            else:
                keep.append(l)
        before += sum(len(l.split()) for l in lines); after += sum(len(l.split()) for l in keep)
        open(os.path.join(OUT, corpus, name), 'w', encoding='utf-8', newline='\n').write('\n\n'.join(keep) + '\n')
    print(f'{corpus:10} {len(files):5} texts: {before:,} -> {after:,} words ({100 * (before - after) / before:.1f}% removed)')
with open(os.path.join(paths.EXTRACTION, 'body_only_removed.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['corpus', 'text', 'rule', 'words', 'line'])
    w.writeheader(); w.writerows(removed)
