"""Audit of to_txt.py's line rules (2026-12-02): what does each rule remove from the 110 analysed articles?
Replays convert() - its tree steps verbatim, its line rules with a log - and checks that the replay gives exactly the
analysed texts, so the log is complete. Also counts the hyperlinks (their words are kept as text).
Run from anywhere:  python scripts/collect/audit_to_txt.py > analysis/3-robustness/extraction_audit.txt """
import glob, os, re, sys, csv
from collections import Counter, defaultdict
from bs4 import BeautifulSoup, NavigableString
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # the repository root (this script is in scripts/collect/)
src = open(os.path.join(ROOT, 'scripts', 'collect', 'to_txt.py'), encoding='utf-8').read()
ns = {}
exec(src[:src.index('for path in sorted(')], ns)         # to_txt's own functions, unchanged
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
log = defaultdict(list)                                   # rule -> (article, line)

def lines_before_rules(path):
    """convert()'s tree part, verbatim from to_txt.py, stopping before the line rules."""
    body_src = src[src.index('def convert(path):'):src.index("    text = to_ascii(body.get_text(''))")]
    local = dict(ns)
    exec(body_src + "    return to_ascii(body.get_text(''))\n", local)
    return local['convert'](path)

def replay(path, name):
    text = lines_before_rules(path)
    lines = []
    for line in text.split('\n'):
        line = re.sub(r'[ \t]+', ' ', line).strip()
        line = re.sub(r'\s+([,.;:!?])', r'\1', line)
        if not re.search(r'[A-Za-z]', line):
            continue
        lines.append(line)
    out = []
    for i, l in enumerate(lines):
        if i > 0 and l == lines[i - 1]:
            log['repeated line'].append((name, l)); continue
        out.append(l)
    lines = out
    short = [len(l.split()) <= 4 and not re.search(r'[.!?:]["\')]?$', l) for l in lines]
    keep = [True] * len(lines); i = 0
    while i < len(lines):
        j = i
        while j < len(lines) and short[j]:
            j += 1
        if j - i >= 3:
            for k in range(i, j):
                keep[k] = False
            log['table/label run'].append((name, ' | '.join(lines[i:j])))
        i = max(j, i + 1)
    lines = [l for l, k in zip(lines, keep) if k]
    out = []
    for l in lines:
        if re.fullmatch(r'(Read|View|Download)( the)?( full)? (paper|report|technical report|research|post|PDF)', l, re.I):
            log['link line'].append((name, l))
        else:
            out.append(l)
    lines = out
    def byline(l):
        if l.startswith('*'):
            return True
        chunks = [c.strip() for c in re.split(r'[,;]| and ', re.sub(r'\([^)]*\)?', '', l)) if c.strip()]
        return (len(chunks) >= 2 and not re.search(r'[.!?]$', l)
                and all(len(c.split()) <= 4 and all(w[0].isupper() for w in c.split()) for c in chunks))
    i = 1
    while i < min(len(lines), 5):
        single = i == 1 and 2 <= len(lines[i].split()) <= 3 and all(w[0].isupper() for w in lines[i].split()) \
            and not re.search(r'[.!?:]$', lines[i]) and lines[i] not in ('Executive Summary', 'Key Findings')
        if byline(lines[i]) or single:
            log['byline'].append((name, lines[i])); del lines[i]
        else:
            i += 1
    if len(lines) > 1 and len(lines[1].split()) <= 4 and lines[1][:1].islower():
        lines[0:2] = [lines[0] + ' ' + lines[1]]
    out = []
    for l in lines:
        if re.fullmatch(r'(Originally published|Le francais suit)[^.]*\.', l):
            log['originally published'].append((name, l))
        else:
            out.append(l)
    lines = out
    for i, l in enumerate(lines):
        if i > 0 and l.startswith('Utilisation de Claude au Canada'):
            log['French translation'].append((name, f'{sum(len(x.split()) for x in lines[i:])} words from line {i}'))
            lines = lines[:i]; break
    return '\n\n'.join(lines) + '\n'

same = 0; n = 0
for team in TEAMS:
    for path in sorted(glob.glob(os.path.join(ROOT, 'corpus', 'anthropic-2025-26', 'html', team, '*.html'))):
        name = os.path.basename(path)[:-5]; n += 1
        new = replay(path, name)
        same += new == open(os.path.join(ROOT, 'corpus', 'anthropic-2025-26', 'txt', team, name + '.txt'), encoding='utf-8').read()
print(f'replay identical to the analysed text: {same} of {n}')
# inline hyperlinks: how many links sit inside body paragraphs (their words are kept as text)
inline = 0; para_links = 0
for team in TEAMS:
    for path in glob.glob(os.path.join(ROOT, 'corpus', 'anthropic-2025-26', 'html', team, '*.html')):
        s = BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')
        for a in s.find_all('a'):
            if a.find_parent('p'): para_links += 1
            inline += 1
print(f'hyperlinks in the 110 cleaned articles: {inline}, of which inside paragraphs: {para_links}')
for rule, items in log.items():
    words = sum(len(l.split()) for _, l in items)
    print(f'\n== {rule}: {len(items)} removals in {len(set(a for a, _ in items))} articles, {words} words')
    for a, l in items[:400] if rule in ('byline', 'link line', 'originally published', 'French translation') else items[:60]:
        print(f'   [{a[:38]}] {l[:170]}')
