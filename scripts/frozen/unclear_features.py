"""Close reading of the "unclear function" features: present-participle clauses, to-infinitives,
that-clauses after verbs (with omitted that), that-relatives and wh-questions. Run from the corpus root.
Output: key feature results/unclear_features.txt"""
import glob, os, re, numpy as np, pandas as pd
from collections import Counter
f = pd.read_csv('key feature results/all_features.csv').set_index('feature')
p = pd.read_csv('key feature results/paired_article_vs_paper.csv').set_index('feature')
print('d across comparisons (SPR, students, papers, paired, DeepMind, years):')
for x in ['[PRESP]', 'TO', 'THVC', '[THATD]', 'TOBJ', 'TSUB', '[WHQU]']:
    cols = ['Anthropic vs SPR', 'Anthropic vs MICUSP', 'Anthropic vs Papers', 'Anthropic vs DeepMind', 'Anthropic vs Anthropic 2024-25']
    v = [f.loc[x, 'd ' + c] for c in cols]
    print(f'  {x:9} SPR {v[0]:+.2f} | students {v[1]:+.2f} | papers {v[2]:+.2f} | paired {p.loc[x, "d_av"]:+.2f} ({int(p.loc[x, "pairs article higher"])}/20) | DeepMind {v[3]:+.2f} | years {v[4]:+.2f}')
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
dirs = {'Anthropic': [f'txt/{t}' for t in TEAMS], 'SPR': ['comparison/eurekalert'], 'MICUSP': ['comparison/micusp'], 'Papers': ['comparison/papers/txt']}
def d(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return (y.mean() - x.mean()) / np.sqrt((x.std(ddof=1)**2 + y.std(ddof=1)**2) / 2)
per_text = {c: [] for c in dirs}
bigr = {c: {'TO': Counter(), 'THVC': Counter()} for c in dirs}
words = Counter(); whq = {c: Counter() for c in dirs}
for c, ds in dirs.items():
    for dd in ds:
        for fn in glob.glob(f'{dd}/MAT_*/*_MAT.txt'):
            toks = [l.split(' ') for l in open(fn, encoding='utf-8', errors='replace').read().split('\n') if l.strip()]
            W = [(t[0].rpartition('_')[0], t[0].rpartition('_')[2], set(t[1:])) for t in toks]
            n = sum(bool(re.search('[A-Za-z0-9]', w)) for w, _, _ in W) or 1
            words[c] += n
            presp = presp_noacc = presp_init = thvc = thatd = 0
            for i, (w, tag, ex) in enumerate(W):
                prev = W[i - 1][0].lower() if i else ''
                if '[PRESP]' in ex or tag == 'PRESP':
                    presp += 1
                    if w.lower() != 'according':
                        presp_noacc += 1
                        if prev in ('', '.', '!', '?', '"', "''", '``') or (i and W[i-1][1] in ('.',)):
                            presp_init += 1
                if tag == 'TO' and w.lower() == 'to':
                    bigr[c]['TO'][prev] += 1
                if tag == 'THVC':
                    thvc += 1; bigr[c]['THVC'][prev] += 1
                if '[THATD]' in ex:
                    thatd += 1
                if '[WHQU]' in ex or tag == 'WHQU':
                    # where does the question sit: start of a line (heading/opening) or inside a sentence
                    whq[c]['line-initial' if (i == 0 or W[i-1][0] in ('.', '?', '!', ':')) else 'inside sentence'] += 1
            per_text[c].append({'presp': 100 * presp / n, 'presp_noacc': 100 * presp_noacc / n, 'presp_mid': 100 * (presp_noacc - presp_init) / n,
                                'thvc': 100 * thvc / n, 'thatd': 100 * thatd / n, 'comp': 100 * (thvc + thatd) / n})
P = {c: pd.DataFrame(v) for c, v in per_text.items()}
print('\nPresent-participle clauses: all -> without "according (to)" -> also without sentence-initial -ing (often gerund subjects)')
for ref in ['SPR', 'MICUSP', 'Papers']:
    print(f'  Anthropic vs {ref:7} d {d(P[ref].presp, P["Anthropic"].presp):+.2f} -> {d(P[ref].presp_noacc, P["Anthropic"].presp_noacc):+.2f} -> {d(P[ref].presp_mid, P["Anthropic"].presp_mid):+.2f}')
print('\nThat-complements: that-clause after verb | omitted that | both together')
for ref in ['SPR', 'MICUSP', 'Papers']:
    print(f'  Anthropic vs {ref:7} {d(P[ref].thvc, P["Anthropic"].thvc):+.2f} | {d(P[ref].thatd, P["Anthropic"].thatd):+.2f} | {d(P[ref].comp, P["Anthropic"].comp):+.2f}')
for k, label in [('THVC', 'verbs before "that"-clauses'), ('TO', 'words before infinitive "to"')]:
    print(f'\nMost common {label} (per 1,000 words):')
    for c in dirs:
        print(f'  {c:9} ' + ', '.join(f'{w} {1000 * v / words[c]:.2f}' for w, v in bigr[c][k].most_common(10)))
print('\nWh-questions: position')
for c in dirs:
    tot = sum(whq[c].values()); print(f'  {c:9} ' + ', '.join(f'{k} {v / tot:.0%}' for k, v in whq[c].items()) + f'  (n = {tot})')

import glob, re, numpy as np, pandas as pd
from collections import Counter
f = pd.read_csv('key feature results/all_features.csv').set_index('feature')
print('Context features (d vs SPR | vs MICUSP | SPR vs MICUSP):')
for x in ['WHSUB', 'WHOBJ', '[WZPRES]', '[WZPAST]', '[PUBV]', '[SUAV]', '[PRIV]', 'FPP1', 'NOMZ', 'ANDC']:
    if x in f.index:
        print(f'  {x:9} {f.loc[x, "d Anthropic vs SPR"]:+.2f} | {f.loc[x, "d Anthropic vs MICUSP"]:+.2f} | {f.loc[x, "d SPR vs MICUSP"]:+.2f}')
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
dirs = {'Anthropic': [f'txt/{t}' for t in TEAMS], 'SPR': ['comparison/eurekalert'], 'MICUSP': ['comparison/micusp'], 'Papers': ['comparison/papers/txt'], 'DeepMind': ['comparison/deepmind/txt']}
PRON = {'we', 'you', 'they', 'i', 'it', 'he', 'she', 'people', 'one'}
for c, ds in dirs.items():
    tobj_next = Counter(); wh_real = Counter(); qmarks = words = 0; headq = paraq = 0
    for dd in ds:
        for fn in glob.glob(f'{dd}/MAT_*/*_MAT.txt'):
            W = [(l.split(' ')[0].rpartition('_')[0], l.split(' ')[0].rpartition('_')[2], set(l.split(' ')[1:])) for l in open(fn, encoding='utf-8', errors='replace').read().split('\n') if l.strip()]
            words += sum(bool(re.search('[A-Za-z0-9]', w)) for w, _, _ in W)
            for i, (w, tag, ex) in enumerate(W):
                if tag == 'TOBJ' or 'TOBJ' in ex:
                    nxt = W[i + 1][0].lower() if i + 1 < len(W) else ''
                    tobj_next['pronoun' if nxt in PRON else ('determiner' if W[i+1][1] in ('DT', 'DEMO') else 'other')] += 1
                if tag == 'WHQU' or '[WHQU]' in ex:
                    end = next((W[j][0] for j in range(i + 1, min(i + 60, len(W))) if W[j][0] in ('.', '?', '!')), '')
                    wh_real['ends in ?' if end == '?' else 'no ?'] += 1
        for fn in glob.glob(f'{dd}/*.txt'):
            for line in open(fn, encoding='utf-8', errors='replace'):
                line = line.strip()
                for s in re.findall(r'[^.!?]*\?', line):
                    qmarks += 1
                    if line.endswith('?') and len(line.split()) <= 15 and line.count('?') == 1 and not re.search(r'[.!]', line[:-1]):
                        headq += 1
    t = sum(tobj_next.values()) or 1; q = sum(wh_real.values()) or 1
    print(f'\n{c}: object that-relatives followed by a pronoun {tobj_next["pronoun"] / t:.0%} (n = {t}); '
          f'MAT wh-questions that end in "?" {wh_real["ends in ?"] / q:.0%} (n = {q}); '
          f'question marks per 1,000 words {1000 * qmarks / words:.2f}, of which standalone short lines (likely headings) {headq / max(qmarks, 1):.0%}')
