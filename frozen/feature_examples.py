"""Qualitative review and cut-off check for the key feature analysis (run after key_features.py).

Writes to "key feature results/":
  feature_examples.txt   for each key feature: the words that realise it most often in each corpus, and
                         example sentences (Anthropic and the comparison corpora), to check by reading
                         that each feature measures what its name says
  cutoff_sensitivity.txt how many key features there are at |d| > 0.3, 0.5 and 0.8 (the cut-offs the
                         chapter cites), and which findings depend on the choice
  chapter_checks.txt     the chapter's own descriptive numbers (Tables 8.5 and 8.6, modal and "new"
                         figures, word length) recomputed for all three corpora

Run:  python feature_examples.py
"""
import glob, os, random, re
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
# communication verbs, place nouns and time adjectives come from MFTE's tagged files (same source as key_features.py)
import mfte_tags
MFTE_FEATS = {feat: tag for tag, feat in mfte_tags.MAIN_TAGS.items()}       # e.g. 'vb_comm' -> 'COMM'
MFTE_NAME = {'Anthropic': 'anthropic', 'SPR': 'spr', 'MICUSP': 'micusp'}
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
DIRS = {'Anthropic': [os.path.join(HERE, 'txt', t) for t in TEAMS],
        'SPR': [os.path.join(HERE, 'comparison', 'eurekalert')],
        'MICUSP': [os.path.join(HERE, 'comparison', 'micusp')]}
PAIRS = ['SPR vs MICUSP', 'Anthropic vs SPR', 'Anthropic vs MICUSP']
N_EX = {'Anthropic': 4, 'SPR': 2, 'MICUSP': 2}   # example sentences shown per feature
POOL = 300                                         # candidate examples kept per feature and corpus
rng = random.Random(2022)

allf = pd.read_csv(os.path.join(OUT, 'all_features.csv')).set_index('feature')
chap = pd.read_csv(os.path.join(OUT, 'chapter_features.csv'))

# ---------------------------------------------------------------- 1. cut-off sensitivity
CUTS = [0.3, 0.5, 0.8]
with open(os.path.join(OUT, 'cutoff_sensitivity.txt'), 'w', encoding='utf-8') as fh:
    fh.write('How much the key features depend on the cut-off\n')
    fh.write('The chapter uses |d| > 0.5 and cites Biber & Egbert (2018: 0.3) and Egbert & Biber (2020: 0.8).\n')
    fh.write('"robust" = the whole 95% bootstrap interval is beyond the cut-off.\n\n')
    fh.write(f'{"comparison":22}' + ''.join(f'  |d|>{c:<4} (robust)' for c in CUTS) + '\n')
    for p in PAIRS:
        d, lo, hi = allf[f'd {p}'], allf[f'd {p} CI low'], allf[f'd {p} CI high']
        fh.write(f'{p:22}' + ''.join(f'  {int((d.abs() > c).sum()):9} ({int(((lo > c) | (hi < -c)).sum()):3})   ' for c in CUTS) + '\n')
    th = chap.set_index('their feature')
    rep = th['MAT d (SPR vs MICUSP)']
    fh.write('\nReplication of the chapter\'s 22 features (SPR vs MICUSP, same direction as the chapter):\n')
    for c in CUTS:
        ok = ((rep.abs() > c) & (np.sign(rep) == np.sign(th['their d (SPR vs MICUSP)'])))
        fh.write(f'  |d| > {c}: {int(ok.sum())} of 22' + (f'   not reached: {", ".join(th.index[~ok])}' if (~ok).sum() <= 10 else '') + '\n')
    for p in PAIRS[1:]:
        d = allf[f'd {p}']
        fh.write(f'\n=== {p} ===\n')
        large = d[d.abs() > 0.8].sort_values(ascending=False)
        fh.write(f'Large effects (|d| > 0.8), the findings that hold under every cut-off ({len(large)}):\n')
        fh.write('  ' + ', '.join(f'{f} {v:+.2f}' for f, v in large.items()) + '\n')
        mid = d[(d.abs() > 0.5) & (d.abs() <= 0.8)].sort_values(ascending=False)
        fh.write(f'Medium effects (0.5 < |d| <= 0.8), key under the chapter\'s cut-off only ({len(mid)}):\n')
        fh.write('  ' + ', '.join(f'{f} {v:+.2f}' for f, v in mid.items()) + '\n')
        small = d[(d.abs() > 0.3) & (d.abs() <= 0.5)].sort_values(ascending=False)
        fh.write(f'Added if the cut-off were 0.3 ({len(small)}):\n')
        fh.write('  ' + ', '.join(f'{f} {v:+.2f}' for f, v in small.items()) + '\n')

# ---------------------------------------------------------------- 2. which features to illustrate
key = set()
for p in PAIRS:
    key |= set(allf.index[allf[f'd {p}'].abs() > 0.5])
key |= set(chap['MAT feature'].dropna())
key -= {'AWL', 'TTR', 'MATTR400', 'MATTR100', 'MTLD', 'Tokens'}   # measured per text, not per word: nothing to show
ST_FEATS = {'nn_proper', 'nn_common', 'nn_all_st', 'all_def_art'}
parts = {f: f.split('+') for f in key if f not in ST_FEATS and f not in MFTE_FEATS}   # MAT features; "+" combinations


def st_hits(w, tag):
    lw = w.lower()
    out = []
    if tag in ('NNP', 'NNPS'):
        out += ['nn_proper', 'nn_all_st']
    if tag in ('NN', 'NNS'):
        out += ['nn_common', 'nn_all_st']
    if lw == 'the':
        out.append('all_def_art')
    return [f for f in out if f in key]


def sentences(tokens):
    """tokens: list of (word, labels). Yields lists of token indices, split at sentence-final punctuation."""
    cur = []
    for i, (w, _) in enumerate(tokens):
        cur.append(i)
        if w in ('.', '!', '?') or len(cur) > 80:
            yield cur
            cur = []
    if cur:
        yield cur


def detok(words):
    s = ' '.join(words)
    s = re.sub(r' ([.,;:!?%)\]}])', r'\1', s)
    s = re.sub(r'([(\[{$]) ', r'\1', s)
    s = re.sub(r" (n't|'s|'re|'ve|'ll|'d|'m)\b", r'\1', s)
    return s.replace('-LRB-', '(').replace('-RRB-', ')').replace('``', '"').replace("''", '"')


counts = {c: defaultdict(Counter) for c in DIRS}       # corpus -> feature -> word form counts
pool = {c: defaultdict(list) for c in DIRS}           # corpus -> feature -> [(text, sentence)]
seen = {c: Counter() for c in DIRS}
words_total = Counter()
extra = {c: Counter() for c in DIRS}                  # for the chapter checks
new_texts = Counter()
n_texts = Counter()


def offer(corpus, f, text, sent):
    """Reservoir sampling, so every occurrence has the same chance of being shown."""
    seen[corpus][f] += 1
    k = seen[corpus][f]
    if len(pool[corpus][f]) < POOL:
        pool[corpus][f].append((text, sent))
    elif rng.random() < POOL / k:
        pool[corpus][f][rng.randrange(POOL)] = (text, sent)


for corpus, dirs in DIRS.items():
    for d in dirs:
        # MAT-tagged files: MAT features
        for f in sorted(glob.glob(os.path.join(d, 'MAT_*', '*_MAT.txt'))):
            text = os.path.basename(f)[:-8]
            toks = []
            for line in open(f, encoding='utf-8', errors='replace').read().split('\n'):
                if not line.strip():
                    continue
                bits = line.split(' ')
                w, _, tag = bits[0].rpartition('_')
                toks.append((w, {tag, *bits[1:]}))
            words = [w.lower() for w, _ in toks if any(ch.isalnum() for ch in w)]
            words_total[corpus] += len(words)
            n_texts[corpus] += 1
            new_texts[corpus] += 'new' in words
            for idx in sentences(toks):
                sent_words = [toks[i][0] for i in idx]
                for j, i in enumerate(idx):
                    w, labels = toks[i]
                    for lab in ('[PASS]', '[BYPA]', '[WZPAST]', 'PRED'):
                        if lab in labels:
                            extra[corpus][lab] += 1
                            if lab == 'PRED':
                                extra[corpus]['PRED ' + w.lower()] += 1
                    for feat, ps in parts.items():
                        if labels & set(ps):
                            # passives are tagged on the auxiliary: report the participle that follows
                            form = w.lower()
                            if labels & {'[PASS]', '[BYPA]'} and feat in ('[PASS]', '[BYPA]', '[PASS]+[BYPA]'):
                                nxt = [toks[k][0].lower() for k in idx[j + 1:j + 4] if 'VBN' in toks[k][1]]
                                form = f'be {nxt[0]}' if nxt else form    # "be used" = is/are/was used
                            counts[corpus][feat][form] += 1
                            marked = sent_words[:j] + [f'[[{w}]]'] + sent_words[j + 1:]
                            offer(corpus, feat, text, detok(marked))
        # Stanford-tagged files: the features counted outside MAT
        if not ST_FEATS & key:
            continue
        for f in sorted(glob.glob(os.path.join(d, 'ST_*', 'ST_*.txt'))):
            text = os.path.basename(f)[3:-4]
            toks = [(w, {tag}) for w, _, tag in (t.rpartition('_') for t in
                    open(f, encoding='utf-8', errors='replace').read().split()) if w]
            for idx in sentences(toks):
                sent_words = [toks[i][0] for i in idx]
                for j, i in enumerate(idx):
                    w, labels = toks[i]
                    for feat in st_hits(w, next(iter(labels))):
                        counts[corpus][feat][w.lower()] += 1
                        marked = sent_words[:j] + [f'[[{w}]]'] + sent_words[j + 1:]
                        offer(corpus, feat, text, detok(marked))
    # MFTE-tagged files: communication verbs, place nouns, time adjectives
    want = {f: t for f, t in MFTE_FEATS.items() if f in key}
    if want:
        for text, toks in mfte_tags.tagged_texts(MFTE_NAME[corpus]):
            for idx in sentences(toks):
                sent_words = [toks[i][0] for i in idx]
                for j, i in enumerate(idx):
                    w, labels = toks[i]
                    for feat, tag in want.items():
                        if tag in labels:
                            counts[corpus][feat][w.lower()] += 1
                            marked = sent_words[:j] + [f'[[{w}]]'] + sent_words[j + 1:]
                            offer(corpus, feat, text, detok(marked))


def pick(corpus, feat, n):
    """n examples from different texts, preferring sentences of readable length."""
    cands = [c for c in pool[corpus][feat] if 8 <= len(c[1].split()) <= 45] or pool[corpus][feat]
    rng.shuffle(cands)
    out, used = [], set()
    for t, s in cands:
        if t not in used:
            out.append((t, s))
            used.add(t)
        if len(out) == n:
            break
    return out


# ---------------------------------------------------------------- 3. examples file
names = dict(zip(chap['MAT feature'], chap['their feature']))
order = sorted(key, key=lambda f: -abs(allf.loc[f, 'd Anthropic vs SPR']) if f in allf.index else 0)
with open(os.path.join(OUT, 'feature_examples.txt'), 'w', encoding='utf-8') as fh:
    fh.write('Key features: how each is realised, with example sentences ([[ ]] marks the counted word).\n')
    fh.write('Top forms are per 1,000 words. Passives are shown as "be" + participle.\n')
    fh.write('Examples are random (seed 2022), one per text. Features ordered by |d| Anthropic vs SPR.\n')
    for f in order:
        if f not in allf.index:
            continue
        a = allf.loc[f]
        fh.write('\n' + '=' * 100 + '\n')
        fh.write(f'{f}' + (f'  (chapter: {names[f]})' if f in names else '') + '\n')
        fh.write('  d: ' + ' | '.join(f'{p} {a[f"d {p}"]:+.2f}' for p in PAIRS) + '\n')
        for c in DIRS:
            k = 1000 / words_total[c]
            top = counts[c][f].most_common(12)
            total = sum(counts[c][f].values())
            share = sum(v for _, v in top) / total if total else 0
            fh.write(f'  {c:9} top forms ({share:.0%} of hits): ' + ', '.join(f'{w} {v * k:.2f}' for w, v in top) + '\n')
        for c in DIRS:
            for t, s in pick(c, f, N_EX[c]):
                fh.write(f'    [{c} | {t[:45]}] {s}\n')

# ---------------------------------------------------------------- 4. the chapter's own descriptive figures
with open(os.path.join(OUT, 'chapter_checks.txt'), 'w', encoding='utf-8') as fh:
    fh.write("The chapter's descriptive figures, recomputed with MAT for all three corpora (per 1,000 words)\n\n")
    fh.write(f'{"":36}{"chapter MICUSP":>16}{"chapter SPR":>14}' + ''.join(f'{c:>14}' for c in DIRS) + '\n')

    def row(label, ch_m, ch_s, vals):
        fh.write(f'{label:36}{ch_m:>16}{ch_s:>14}' + ''.join(f'{v:>14}' for v in vals) + '\n')

    k = {c: 1000 / words_total[c] for c in DIRS}
    row('Word length, letters (mean)', '5.19', '5.41', [f'{allf.loc["AWL", c + " mean"]:.2f}' for c in DIRS])
    row('Necessity + prediction modals', '8.30', '3.09',
        [f'{10 * (allf.loc["NEMD", c + " mean"] + allf.loc["PRMD", c + " mean"]):.2f}' for c in DIRS])
    for lab, tag, cm, cs in [('Table 8.6  long passive', '[BYPA]', '1.99', '1.95'),
                             ('Table 8.6  short passive', '[PASS]', '14.10', '8.91'),
                             ('Table 8.6  postnominal passive', '[WZPAST]', '3.43', '3.87')]:
        row(lab, cm, cs, [f'{extra[c][tag] * k[c]:.2f}' for c in DIRS])
    row('Table 8.6  total', '19.50', '14.70',
        [f'{sum(extra[c][t] for t in ("[BYPA]", "[PASS]", "[WZPAST]")) * k[c]:.2f}' for c in DIRS])
    row('Texts containing "new"', '-', '71% (2,098)',
        [f'{new_texts[c] / n_texts[c]:.0%} ({new_texts[c]:,})' for c in DIRS])
    fh.write('\nTable 8.5: top ten predicative adjectives (chapter, MICUSP): important .35, likely .20, difficult .18,\n'
             'necessary .15, possible .13, present .10, available .10, able .09, responsible .07, similar .07\n')
    for c in DIRS:
        top = Counter({w[5:]: v for w, v in extra[c].items() if w.startswith('PRED ')}).most_common(10)
        fh.write(f'  {c:9} ' + ', '.join(f'{w} {v * k[c]:.2f}' for w, v in top) + '\n')
    fh.write('\nMost frequent passive verbs (chapter: MICUSP "be used", SPR "be published"):\n')
    for c in DIRS:
        fh.write(f'  {c:9} ' + ', '.join(f'{w} {v * k[c]:.2f}' for w, v in counts[c]['[PASS]+[BYPA]'].most_common(8)) + '\n')
    fh.write('\nType-token ratio: the chapter reports SPR 32.2 (SD 2.16), MICUSP 31 (SD 2.42), a measure that could not be\n'
             "identified. The main analysis uses MAT's TTR, the types in the first 400 tokens (texts of 400+ tokens: " +
             ', '.join(f'{c} {allf.loc["TTR", c + " mean"] / 4:.1f}%' for c in DIRS) +
             f'); press releases vs student reports d = {allf.loc["TTR", "d SPR vs MICUSP"]:+.2f} (chapter +0.53).\n'
             'Check, not tagger output: the length-independent moving-average TTR (MATTR, 400-word window) gives ' +
             ', '.join(f'{c} {allf.loc["MATTR400", c + " mean"]:.1f}%' for c in DIRS) +
             f'; press releases vs student reports d = {allf.loc["MATTR400", "d SPR vs MICUSP"]:+.2f}.\n')
print('wrote cutoff_sensitivity.txt, feature_examples.txt, chapter_checks.txt')
