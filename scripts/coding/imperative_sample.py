"""Imperatives in the Anthropic articles: a random sample of 50 for coding by function (codebook-v1.txt).
MFTE tags imperatives (VIMP) at +0.99 against press releases and +0.71 against students (MFTE), but
reading them shows several functions and some tagging errors, so the count can't be interpreted without coding.

Population: every token MFTE 1.6.0.2 tagged VIMP in the 110 articles (corpus/tagger-output/mfte/anthropic/MFTE_Tagged).
Sample: 50, simple random, seed 2022 (as the other samples). For each, the original line of the article (a
heading or list item shows up as a short line) and the line before it are taken from txt/<team>/<article>.txt.
Writes:
  imperatives_sample.csv          id, article, team, imperative, previous line, line, MFTE sentence, Claude code, note
  imperatives_coding_sheet.csv    the same 50, BLIND (no codes), with empty columns for the analyst
"""
import csv, glob, os, random, re
from collections import defaultdict

import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
HERE = os.path.join(paths.CODING, 'imperatives')
ROOT = paths.ROOT
TAGGED = os.path.join(paths.MFTE, 'anthropic', 'MFTE_Tagged')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
team_of = {os.path.basename(p)[:-4]: t for t in TEAMS for p in glob.glob(os.path.join(paths.ANTHROPIC_TXT, t, '*.txt'))}
N, N_MORE, SEED = 50, 50, 2022      # first sample of 50 (ids 1-50), then 50 more from the rest (ids 51-100)

hits = []                                         # (article, part file, token index)
toks_of = {}
for f in sorted(glob.glob(os.path.join(TAGGED, '*.txt'))):
    toks = [line.split(' ') for line in open(f, encoding='utf-8').read().split('\n') if line.strip()]
    toks_of[f] = toks
    art = re.sub(r'(__part\d+)?\.txt$', '', os.path.basename(f))
    hits += [(art, f, i) for i, t in enumerate(toks) if t[0].endswith('_VIMP') or 'VIMP' in t[1:]]
rng = random.Random(SEED)
first = sorted(rng.sample(hits, N), key=lambda h: (h[0], h[1], h[2]))          # unchanged from the first sample
taken = set(first)
more = sorted(rng.sample([h for h in hits if h not in taken], N_MORE), key=lambda h: (h[0], h[1], h[2]))
sample = first + more

word = lambda t: t[0].rsplit('_', 1)[0]
is_end = lambda t: t[0].endswith('_.')


def mfte_sentence(toks, i):
    a = i
    while a > 0 and not is_end(toks[a - 1]):
        a -= 1
    b = i
    while b < len(toks) - 1 and not is_end(toks[b]):
        b += 1
    out = [word(t) if k != i else f'[[{word(t)}]]' for k, t in enumerate(toks[a:b + 1], a)]
    return re.sub(r' ([.,;:?!)])', r'\1', ' '.join(out))


used = defaultdict(int)


def source_lines(art, toks, i):
    """The line of the original article holding this imperative, and the line before it."""
    lines = open(os.path.join(paths.ANTHROPIC_TXT, team_of[art], art + '.txt'), encoding='utf-8').read().split('\n')
    alnum = lambda k: re.fullmatch(r'[A-Za-z0-9]+', word(toks[k])) is not None
    nxt = [word(toks[k]) for k in range(i + 1, min(i + 8, len(toks))) if alnum(k)][:2]
    prv = [word(toks[k]) for k in range(max(0, i - 8), i) if alnum(k)][-2:]
    for words in (prv + [word(toks[i])] + nxt, [word(toks[i])] + nxt, [word(toks[i])]):
        pat = re.compile(r'[^\n]{0,15}?'.join(r'\b' + re.escape(w) + r'\b' for w in words))
        found = [n for n, line in enumerate(lines) if pat.search(line)]
        if found:
            key = (art, tuple(words))
            n = found[min(used[key], len(found) - 1)]; used[key] += 1
            prev = next((lines[m] for m in range(n - 1, -1, -1) if lines[m].strip()), '')
            return prev, lines[n]
    return '', ''


def trim(s, around=None, width=420):
    s = s.strip()
    if len(s) <= width:
        return s
    k = s.find(around) if around else 0
    a = max(0, k - width // 2)
    return ('...' if a else '') + s[a:a + width] + ('...' if a + width < len(s) else '')


rows = []
for n, (art, f, i) in enumerate(sample, 1):
    toks = toks_of[f]
    prev, line = source_lines(art, toks, i)
    w = word(toks[i])
    rows.append({'id': n, 'article': art, 'team': team_of[art], 'imperative': w,
                 'previous line': trim(prev, width=240), 'line': trim(line, w), 'line words': len(line.split()),
                 'MFTE sentence': mfte_sentence(toks, i)})

with open(os.path.join(HERE, 'imperatives_sample.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    wr = csv.DictWriter(fh, list(rows[0]) + ['Claude code', 'note']); wr.writeheader(); wr.writerows(rows)
with open(os.path.join(HERE, 'imperatives_coding_sheet.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    cols = ['id', 'article', 'imperative', 'previous line', 'line', 'MFTE sentence']
    wr = csv.DictWriter(fh, cols + ['your code (T/P/C/Q/X)', 'notes'], extrasaction='ignore'); wr.writeheader(); wr.writerows(rows)
print(f'{len(hits)} imperatives tagged in {len(set(h[0] for h in hits))} articles; sampled {len(sample)} (seed {SEED})')
print(f'source line found for {sum(1 for r in rows if r["line"])} of {len(sample)}')
