"""Convert the cleaned corpus HTML files into plain-text files for MAT.
Reads corpus/anthropic-2025-26/html/<folder>/*.html and writes corpus/anthropic-2025-26/txt/<folder>/<same name>.txt;
the HTML files are not changed."""
import glob, os, re, unicodedata
from collections import Counter
from bs4 import BeautifulSoup, NavigableString

# the project folder (this script's own). Other scripts reuse this file's functions by running its first part, where
# __file__ is not defined; they never use ROOT, so the current folder stands in.
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) if '__file__' in globals() else os.getcwd()   # the repository root (this script is in scripts/collect/)
OUT = os.path.join(ROOT, 'corpus', 'anthropic-2025-26', 'txt')
BLOCK = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote', 'pre', 'figcaption', 'dt', 'dd', 'tr', 'div', 'section', 'br']
ASCII = {'‘': "'", '’': "'", '‚': "'", '‛': "'", '′': "'", '“': '"', '”': '"', '„': '"',
         '″': '"', '–': '-', '—': ' - ', '―': ' - ', '−': '-', '‐': '-', '‑': '-', '…': '...',
         ' ': ' ', ' ': ' ', ' ': ' ', ' ': ' ', '​': '', '﻿': '', '•': '-', '·': '-',
         '≤': '<=', '≥': '>=', '≈': '~', '×': 'x', '→': '->', '←': '<-', '↔': '<->',
         '±': '+/-', '°': ' degrees', '≠': '!=', '∞': 'infinity', '½': '1/2', '¼': '1/4', '¾': '3/4'}
stats = Counter()


def prose_like(text):
    """True for prompts and transcripts written in sentences; False for code, logs and tables."""
    t = text.strip()
    if not t:
        return False
    letters = sum(c.isalpha() or c.isspace() for c in t) / len(t)
    code = len(re.findall(r'[{};=<>\[\]()$#/\\|_]', t)) / len(t)
    sentences = len(re.findall(r'[a-z][.!?]["”)]?(\s|$)', t))
    return letters > 0.85 and code < 0.02 and len(t.split()) >= 25 and sentences >= 2


def to_ascii(text):
    for k, v in ASCII.items():
        text = text.replace(k, v)
    out = []
    for ch in text:
        if ord(ch) < 128:
            out.append(ch)
            continue
        base = ''.join(c for c in unicodedata.normalize('NFKD', ch) if not unicodedata.combining(c))
        if base and all(ord(c) < 128 for c in base):
            out.append(base)
        else:
            stats['non-ASCII characters dropped'] += 1   # emoji, CJK, Greek letters, math symbols
    return ''.join(out)


def convert(path):
    s = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
    body = s.body
    # header metadata, buttons/links to papers, cover images
    for el in body.select('.VYxBBq_MetalistContainer, .VYxBBq_Cover, .yAH-gG_Actions, dl'):
        el.decompose()
    # media and interactive parts
    for el in body.find_all(['svg', 'img', 'iframe', 'video', 'audio', 'canvas', 'picture', 'source', 'math', 'noscript']):
        el.decompose()
    # figures: keep only the caption
    for fig in body.find_all('figure'):
        caps = fig.find_all('figcaption')
        if caps:
            new = s.new_tag('div')
            for c in caps:
                p = s.new_tag('p')
                p.string = c.get_text(' ', strip=True)
                new.append(p)
            fig.replace_with(new)
            stats['figures (caption kept)'] += 1
        else:
            fig.decompose()
            stats['figures without caption (dropped)'] += 1
    # footnote markers in the text, and back-links in the footnote list
    for el in body.select('sup.PA4F1q_footnote-marker, sup:has(a[href^="#footnote"]), sup:has(a[href^="#fn"]), a[href^="#footnote-ref"], a[role="doc-backlink"]'):
        el.decompose()
        stats['footnote markers dropped'] += 1
    # code/pre blocks: drop all. In this corpus they hold code, logs, prompts and model outputs -
    # quoted machine input and output, not the authors' own prose. (Quotations inside paragraphs stay.)
    for pre in body.find_all('pre'):
        pre.decompose()
        stats['pre blocks dropped'] += 1
    # reference lists and citation blocks: drop the heading and everything up to the next heading
    HEADS = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']
    for h in body.find_all(HEADS):
        if h.parent is None or not re.fullmatch(r'\s*(References|Works cited|Suggested citation|Bibliography|Citation|Cite this( work| article)?)\s*', h.get_text()):
            continue
        level = int(h.name[1])
        node = h.find_next_sibling()
        while node is not None and not (node.name in HEADS and int(node.name[1]) <= level) and not node.find(HEADS):
            nxt = node.find_next_sibling()
            stats['reference-section words dropped'] += len(node.get_text(' ', strip=True).split())
            node.decompose()
            node = nxt
        h.decompose()
        stats['reference sections dropped'] += 1
    # titles: one line each (some pages split the title into one element per word)
    for h in body.find_all('h1'):
        h.string = ' '.join(h.get_text(' ', strip=True).split())
    # line breaks around block elements, so paragraphs and list items stay separate
    for el in body.find_all(BLOCK):
        el.insert_before(NavigableString('\n'))
        el.append(NavigableString('\n'))
    text = to_ascii(body.get_text(''))
    lines = []
    for line in text.split('\n'):
        line = re.sub(r'[ \t]+', ' ', line).strip()
        line = re.sub(r'\s+([,.;:!?])', r'\1', line)
        if not re.search(r'[A-Za-z]', line):
            if line:
                stats['lines without words dropped'] += 1
            continue
        lines.append(line)
    # drop lines repeated back to back (e.g. a caption duplicated by a figure title)
    lines = [l for i, l in enumerate(lines) if i == 0 or l != lines[i - 1]]
    # tables and chart labels: runs of 3+ short fragments without sentence punctuation
    short = [len(l.split()) <= 4 and not re.search(r'[.!?:]["\')]?$', l) for l in lines]
    keep = [True] * len(lines)
    i = 0
    while i < len(lines):
        j = i
        while j < len(lines) and short[j]:
            j += 1
        if j - i >= 3:
            for k in range(i, j):
                keep[k] = False
            stats['table/label fragments dropped'] += j - i
        i = max(j, i + 1)
    lines = [l for l, k in zip(lines, keep) if k]
    # header leftovers: links to the paper/report, and the author byline right under the title
    lines = [l for l in lines if not re.fullmatch(r'(Read|View|Download)( the)?( full)? (paper|report|technical report|research|post|PDF)', l, re.I)]
    def byline(l):
        if l.startswith('*'):
            return True                                   # "*indicates equal contribution", "*Lead authors"
        chunks = [c.strip() for c in re.split(r'[,;]| and ', re.sub(r'\([^)]*\)?', '', l)) if c.strip()]
        return (len(chunks) >= 2 and not re.search(r'[.!?]$', l)
                and all(len(c.split()) <= 4 and all(w[0].isupper() for w in c.split()) for c in chunks))
    i = 1
    while i < min(len(lines), 5):
        single = i == 1 and 2 <= len(lines[i].split()) <= 3 and all(w[0].isupper() for w in lines[i].split()) \
            and not re.search(r'[.!?:]$', lines[i]) and lines[i] not in ('Executive Summary', 'Key Findings')
        if byline(lines[i]) or single:
            stats['bylines dropped'] += 1
            del lines[i]
        else:
            i += 1
    # a title split over two lines ("What 81,000 people" / "want from AI")
    if len(lines) > 1 and len(lines[1].split()) <= 4 and lines[1][:1].islower():
        lines[0:2] = [lines[0] + ' ' + lines[1]]
    lines = [l for l in lines if not re.fullmatch(r'(Originally published|Le francais suit)[^.]*\.', l)]
    # bilingual article: keep the English part only (MAT tags English)
    for i, l in enumerate(lines):
        if i > 0 and l.startswith('Utilisation de Claude au Canada'):
            stats['French translation words dropped'] += sum(len(x.split()) for x in lines[i:])
            lines = lines[:i]
            break
    return '\n\n'.join(lines) + '\n'


for path in sorted(glob.glob(os.path.join(ROOT, 'corpus', 'anthropic-2025-26', 'html', '*', '*.html'))):
    folder = os.path.basename(os.path.dirname(path))     # html/ holds only the cleaned folders, one per team
    txt = convert(path)
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    out = os.path.join(OUT, folder, os.path.basename(path)[:-5] + '.txt')
    open(out, 'w', encoding='ascii', newline='\r\n').write(txt)
    stats['files'] += 1
    print(f'{folder[:18]:18} {os.path.basename(out)[:60]:60} {len(txt.split()):6} words')
for k, v in stats.most_common():
    print(v, k)
