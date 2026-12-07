"""Claude's codes (codes_claude.txt) -> merged into imperatives_sample.csv, and imperatives_summary.txt: the share
of each function with a 95% Wilson interval, and how many articles each function comes from."""
import csv, math, os
from collections import Counter, defaultdict

import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
HERE = os.path.join(paths.CODING, 'imperatives')
NAMES = {'T': 'textual act (see Figure/Appendix, read more)', 'P': 'physical act (advice, recommendations)',
         'C': 'cognitive act (note, consider, recall)', 'Q': 'quoted (prompts, instructions to a model, others)',
         'X': 'not an imperative (tagging error)'}
codes = {}
for line in open(os.path.join(HERE, 'codes_claude.txt'), encoding='utf-8'):
    if line.strip():
        i, c, note = line.rstrip('\n').split('\t')
        codes[i] = (c, note)
path = os.path.join(HERE, 'imperatives_sample.csv')
rows = list(csv.DictReader(open(path, encoding='utf-8-sig')))
for r in rows:
    r['Claude code'], r['note'] = codes[r['id']]
with open(path, 'w', newline='', encoding='utf-8-sig') as fh:
    wr = csv.DictWriter(fh, list(rows[0])); wr.writeheader(); wr.writerows(rows)


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


n = len(rows); cnt = Counter(r['Claude code'] for r in rows)
arts = defaultdict(set)
for r in rows:
    arts[r['Claude code']].add(r['article'])
L = [f'Imperatives in the Anthropic articles: {n} coded (random sample of the 576 tokens MFTE tagged VIMP; seed 2022).',
     'One coder (Claude); the blind sheet coding-sheet.csv is for a second coder. Codebook: codebook.md (version 1: codebook-v1.txt).', '']
for c in 'TPCQX':
    lo, hi = wilson(cnt[c], n)
    L.append(f'  {c}  {NAMES[c]:50} {cnt[c]:3}  {cnt[c] / n:4.0%}  [{lo:.0%}-{hi:.0%}]   from {len(arts[c])} articles')
k = cnt['T'] + cnt['P'] + cnt['C']; lo, hi = wilson(k, n)
L.append(f'\n  addressed to the reader (T + P + C): {k}/{n} = {k / n:.0%} [{lo:.0%}-{hi:.0%}]')
top = Counter(r['article'] for r in rows if r['Claude code'] == 'P').most_common(3)
L.append(f'  physical acts come mostly from advice articles: ' + ', '.join(f'{a} ({m})' for a, m in top))

# Bound: how large is Anthropic's rate of directives to the reader against the comparison corpora, taking the LOWER
# end of the interval for Anthropic and assuming EVERY imperative in the comparison corpora addresses the reader?
import pandas as pd
MF = paths.MFTE
rate = {c: 10 * pd.read_csv(os.path.join(MF, c, 'Statistics', 'counts_word-based_normed.csv'))['VIMP'].mean()
        for c in ('anthropic', 'spr', 'micusp')}
share, (s_lo, s_hi) = k / n, wilson(k, n)
L.append(f'\nImperatives tagged by MFTE, mean per 1,000 words: Anthropic {rate["anthropic"]:.2f}, press releases '
         f'{rate["spr"]:.2f}, student reports {rate["micusp"]:.2f}.')
L.append(f'Directives to the reader in Anthropic: {share:.0%} of {rate["anthropic"]:.2f} = {share * rate["anthropic"]:.2f} per 1,000 '
         f'(lower bound {s_lo * rate["anthropic"]:.2f}).')
L.append(f'Even at that lower bound, and counting every comparison-corpus imperative as a directive to the reader, Anthropic '
         f'has {s_lo * rate["anthropic"] / rate["spr"]:.1f} times the press releases\' rate and '
         f'{s_lo * rate["anthropic"] / rate["micusp"]:.1f} times the student reports\'.')
L.append(f'\nReading: MFTE\'s imperative count (+0.99 vs SPR, +0.71 vs students) is {share:.0%} directives to the reader; the rest')
L.append('are quoted prompts and instructions to a model (a model-related use, as with communication verbs) and tagging')
L.append('errors (figure captions, labels, code, list items). Textual acts are the most widespread function (cross-references')
L.append('to figures, appendices, sections, papers); cognitive acts ("imagine", "consider") are spread almost as widely;')
L.append('advice is as frequent but clusters in a few how-to articles.')
open(os.path.join(HERE, 'imperatives_summary.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
