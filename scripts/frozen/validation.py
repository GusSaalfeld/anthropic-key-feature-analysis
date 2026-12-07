"""Validation of the key feature analysis: tests each assumption in order, from corpus units to tagging
to statistics. Writes "key feature results/validation/validation_report.txt" and supporting CSVs.

  T1  Rate basis: MAT's Tokens are words (not punctuation), checked per corpus.
  T2  Lexical tagging errors in headline features: "US" (country) counted as first-person "us",
      Roman numeral "I" (Phase I, Type I...) as first person, "IT" as pronoun "it", "%" as a noun,
      month "May" as a modal; d recomputed without them.
  T3  Text length: every text recounted in one random 400-word window (MAT's own tags), so all corpora
      have equal-length units; d compared with the full-text d.
  T4  Type-token ratio: MAT's TTR uses the first 400 tokens; texts shorter than that get inflated TTR.
  T5  Distribution assumptions: zero-inflation per feature; robust effect sizes (Cliff's delta, d on
      log rates, 5%-winsorised d) for every key feature.
  T6  Independent tagger: headline features recounted with NLTK's averaged-perceptron tagger (not the
      Stanford tagger MAT uses); d compared with the MAT-based d.
  T7  Clustering: cluster bootstrap over Anthropic's 7 teams (resample teams, then texts) for headline
      features; the plain bootstrap treats texts as independent.
  T8  Near-duplicates in the press-release sample (8-word shingle overlap).
  T9  Chance key features: expected number of |d| > 0.5 by chance for each comparison's sample sizes.
Run:  python validation.py      (about 10 minutes: T6 tags 2.8 million words)
"""
import glob, os, re, sys
from collections import Counter, defaultdict
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results', 'validation')
os.makedirs(OUT, exist_ok=True)
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
CORPORA = {'Anthropic': [os.path.join(HERE, 'txt', t) for t in TEAMS],
           'SPR': [os.path.join(HERE, 'comparison', 'eurekalert')],
           'MICUSP': [os.path.join(HERE, 'comparison', 'micusp')],
           'Papers': [os.path.join(HERE, 'comparison', 'papers', 'txt')]}
PAIRS = [('MICUSP', 'SPR'), ('SPR', 'Anthropic'), ('MICUSP', 'Anthropic'), ('Papers', 'Anthropic')]
HEADLINE = ['FPP1', '[CONT]', 'RB', 'PIT', 'NN', 'PIN', 'PHC', 'ANDC', 'AWL', '[PASS]+[BYPA]', 'POMD+NEMD+PRMD', 'VBD',
            'PRMD', 'NEMD', 'COND', 'PRED', '[BEMA]', 'JJ', 'TTR']
KEY = 0.5
rng = np.random.default_rng(2022)
report = []


def say(*a):
    line = ' '.join(str(x) for x in a)
    print(line, flush=True)
    report.append(line)


def d(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    sd = np.sqrt((x.std(ddof=1) ** 2 + y.std(ddof=1) ** 2) / 2)
    return (y.mean() - x.mean()) / sd if sd > 0 else np.nan


def cliffs(x, y):
    """P(y > x) - P(y < x) over all pairs (via ranks)."""
    x, y = np.sort(np.asarray(x, float)), np.asarray(y, float)
    lo = np.searchsorted(x, y, 'left')
    hi = np.searchsorted(x, y, 'right')
    return (lo.sum() - (len(x) - hi).sum()) / (len(x) * len(y))


def winsor(v, p=0.05):
    lo, hi = np.percentile(v, [100 * p, 100 * (1 - p)])
    return np.clip(v, lo, hi)


# ---------------------------------------------------------------- load MAT-tagged texts
def load_mat(dirs):
    texts = {}
    for dd in dirs:
        for f in sorted(glob.glob(os.path.join(dd, 'MAT_*', '*_MAT.txt'))):
            toks = []
            for line in open(f, encoding='utf-8', errors='replace').read().split('\n'):
                if not line.strip():
                    continue
                bits = line.split(' ')
                w, _, tag = bits[0].rpartition('_')
                toks.append((w, tag, frozenset(bits[1:])))
            texts[os.path.basename(f)[:-8]] = (toks, os.path.basename(dd))
    return texts


MATFEATS = ['FPP1', 'SPP2', 'TPP3', 'PIT', '[CONT]', 'RB', 'NN', 'PIN', 'PHC', 'ANDC', 'VBD', 'VPRT', 'PRMD', 'POMD', 'NEMD',
            'COND', 'PRED', '[BEMA]', 'JJ', '[PASS]', '[BYPA]', 'NOMZ', 'XX0', 'EMPH', 'CONJ', 'OSUB', 'TIME', 'PLACE', '[PUBV]',
            '[PRIV]', '[SUAV]', '[PRESP]', '[WZPAST]', 'DEMP', 'TO', 'THVC', '[THATD]', 'EX', 'CONC', 'NOMZ']


def is_word(w):
    return bool(re.search(r'[A-Za-z0-9]', w))


def rates(toks, exclude=None):
    """Per-100-word rates of MAT features from MAT's own tags; exclude(word, tag) drops tagging errors."""
    words = [t for t in toks if is_word(t[0])]
    n = len(words) or 1
    c = Counter()
    for w, tag, ex in words:
        if exclude and exclude(w, tag):
            continue
        for f in MATFEATS:
            if tag == f or f in ex:
                c[f] += 1
    r = {f: 100 * c[f] / n for f in MATFEATS}
    r['[PASS]+[BYPA]'] = r['[PASS]'] + r['[BYPA]']
    r['POMD+NEMD+PRMD'] = r['POMD'] + r['NEMD'] + r['PRMD']
    letters = [len(re.sub(r'[^A-Za-z]', '', w)) for w, _, _ in words if re.search('[A-Za-z]', w)]
    r['AWL'] = np.mean(letters) if letters else np.nan
    low = [w.lower() for w, _, _ in words]
    r['TTR'] = len(set(low[:400]))
    r['words'] = len(words)
    return r


say('VALIDATION OF THE KEY FEATURE ANALYSIS')
say('=' * 70)
mat = {c: load_mat(dirs) for c, dirs in CORPORA.items()}
say('texts loaded:', {c: len(v) for c, v in mat.items()})
full = {c: pd.DataFrame({k: rates(t) for k, (t, _) in v.items()}).T for c, v in mat.items()}

# ---------------------------------------------------------------- T1 rate basis
say('\nT1  RATE BASIS (MAT normalises per 100 "Tokens"; are those words?)')
for c, dirs in CORPORA.items():
    st = pd.concat([pd.read_csv(f) for dd in dirs for f in glob.glob(os.path.join(dd, 'MAT_*', 'Statistics', 'Statistics_*.csv'))])
    st = st.set_index('Filename')
    common = [k for k in full[c].index if k in st.index]
    ratio = (st.loc[common, 'Tokens'] / full[c].loc[common, 'words']).median()
    say(f'  {c:9} MAT Tokens / word tokens = {ratio:.3f}  (punctuation is not counted, so it cannot bias rates)')

# ---------------------------------------------------------------- T2 lexical tagging errors
say('\nT2  LEXICAL TAGGING ERRORS IN HEADLINE FEATURES')
ROMAN_CTX = re.compile(r'^(phase|type|class|stage|part|grade|figure|table|world|war|level|appendix|section|chapter|title|step|study)$', re.I)


def errors(toks):
    e = Counter()
    for i, (w, tag, ex) in enumerate(toks):
        prev = toks[i - 1][0] if i else ''
        if tag == 'FPP1' and w == 'US':
            e['FPP1: "US" (country)'] += 1
        if tag == 'FPP1' and w == 'I' and ROMAN_CTX.match(prev):
            e['FPP1: Roman numeral I'] += 1
        if tag == 'PIT' and w == 'IT':
            e['PIT: "IT" (information technology)'] += 1
        if tag == 'NN' and w == '%':
            e['NN: "%"'] += 1
        if tag in ('POMD', 'PRMD', 'NEMD') and w == 'May' and i and toks[i - 1][0] not in ('.', '"', '?', '!'):
            e['POMD: month "May"'] += 1
    return e


for c, v in mat.items():
    tot = Counter()
    for k, (t, _) in v.items():
        tot += errors(t)
    feat_tot = {'FPP1': full[c]['FPP1'].mul(full[c]['words']).sum() / 100, 'PIT': full[c]['PIT'].mul(full[c]['words']).sum() / 100,
                'NN': full[c]['NN'].mul(full[c]['words']).sum() / 100, 'POMD': full[c]['POMD'].mul(full[c]['words']).sum() / 100}
    say(f'  {c:9} ' + '; '.join(f'{k} {n:,} ({n / feat_tot[k.split(":")[0]]:.1%} of {k.split(":")[0]})' for k, n in tot.most_common()))


def excl(w, tag):
    return (tag == 'FPP1' and w == 'US') or (tag == 'PIT' and w == 'IT') or (tag == 'NN' and w == '%')


fixed = {c: pd.DataFrame({k: rates(t, excl) for k, (t, _) in v.items()}).T for c, v in mat.items()}
say('  d with and without the errors (US, IT, %):')
for f in ['FPP1', 'PIT', 'NN']:
    say(f'    {f:5} ' + ' | '.join(f'{b} vs {a}: {d(full[a][f], full[b][f]):+.2f} -> {d(fixed[a][f], fixed[b][f]):+.2f}' for a, b in PAIRS))

# ---------------------------------------------------------------- T3 text length
say('\nT3  TEXT LENGTH: one random 400-word window per text (equal-length units in every corpus)')
say('  words per text: ' + ', '.join(f'{c} median {int(full[c]["words"].median()):,} (min {int(full[c]["words"].min()):,})' for c in full))


def window(toks, n=400):
    idx = [i for i, t in enumerate(toks) if is_word(t[0])]
    if len(idx) < n:
        return None
    s = rng.integers(0, len(idx) - n + 1)
    return toks[idx[s]: idx[s + n - 1] + 1]


win = {}
for c, v in mat.items():
    rows = {}
    for k, (t, _) in v.items():
        w = window(t)
        if w is not None:
            rows[k] = rates(w, excl)
    win[c] = pd.DataFrame(rows).T
say('  texts with >= 400 words (kept): ' + ', '.join(f'{c} {len(win[c])}/{len(full[c])}' for c in win))
rows = []
for f in HEADLINE:
    r = {'feature': f}
    for a, b in PAIRS:
        r[f'{b} vs {a} full'] = round(d(fixed[a][f], fixed[b][f]), 2)
        r[f'{b} vs {a} window'] = round(d(win[a][f], win[b][f]), 2)
    rows.append(r)
t3 = pd.DataFrame(rows)
t3.to_csv(os.path.join(OUT, 'T3_length_windows.csv'), index=False)
for a, b in PAIRS:
    fu, wi = t3[f'{b} vs {a} full'], t3[f'{b} vs {a} window']
    agree = ((fu.abs() > KEY) == (wi.abs() > KEY)).sum()
    say(f'  {b} vs {a}: r(full, window) = {np.corrcoef(fu, wi)[0, 1]:.2f}; same sign {int((np.sign(fu) == np.sign(wi)).sum())}/{len(fu)};'
        f' same key/not-key call {agree}/{len(fu)}; mean |change| {np.abs(fu - wi).mean():.2f}')
say('  headline features, full text -> 400-word window:')
for _, r in t3.iterrows():
    say(f'    {r["feature"]:15} ' + ' | '.join(f'{b} vs {a} {r[f"{b} vs {a} full"]:+.2f} -> {r[f"{b} vs {a} window"]:+.2f}' for a, b in PAIRS))

# ---------------------------------------------------------------- T4 TTR
say('\nT4  TYPE-TOKEN RATIO AND SHORT TEXTS')
for c in full:
    short = full[c][full[c]['words'] < 400]
    say(f'  {c:9} texts under 400 words: {len(short)} ({len(short) / len(full[c]):.0%}); their TTR is computed on fewer words')
say('  TTR d on 400-word windows (equal length): ' + ' | '.join(f'{b} vs {a} {d(win[a]["TTR"], win[b]["TTR"]):+.2f}' for a, b in PAIRS))

# ---------------------------------------------------------------- T5 distributions and robust effect sizes
say('\nT5  DISTRIBUTIONS: zero-inflation and robust effect sizes for every key feature (|d| > 0.5)')
allf = pd.read_csv(os.path.join(HERE, 'key feature results', 'all_features.csv')).set_index('feature')
t5 = []
for a, b in PAIRS:
    col = f'd {b} vs {a}'
    keys = [f for f in allf.index[allf[col].abs() > KEY] if f in fixed[a].columns]
    for f in keys:
        x, y = fixed[a][f].astype(float).values, fixed[b][f].astype(float).values
        t5.append({'comparison': f'{b} vs {a}', 'feature': f, 'd': d(x, y), 'cliffs_delta': cliffs(x, y),
                   'd_log': d(np.log1p(x), np.log1p(y)), 'd_winsor': d(winsor(x), winsor(y)),
                   f'zeros {a}': (x == 0).mean(), f'zeros {b}': (y == 0).mean()})
t5 = pd.DataFrame(t5)
t5.to_csv(os.path.join(OUT, 'T5_robust_effect_sizes.csv'), index=False)
for comp, g in t5.groupby('comparison', sort=False):
    held = ((g['cliffs_delta'].abs() >= 0.33) & (np.sign(g['cliffs_delta']) == np.sign(g['d']))).sum()
    held_log = ((g['d_log'].abs() > KEY) & (np.sign(g['d_log']) == np.sign(g['d']))).sum()
    zi = g[(g.filter(like='zeros').max(axis=1) > 0.4)]
    say(f'  {comp:22} {len(g)} key features: Cliff\'s delta >= 0.33 (medium) for {held}; d on log rates > 0.5 for {held_log};'
        f' >40% zero texts in one corpus: {", ".join(zi["feature"]) or "none"}')
    weak = g[(g['cliffs_delta'].abs() < 0.33) | (np.sign(g['cliffs_delta']) != np.sign(g['d']))]
    if len(weak):
        say('      not robust: ' + ', '.join(f'{r.feature} (d {r.d:+.2f}, delta {r.cliffs_delta:+.2f})' for r in weak.itertuples()))

# ---------------------------------------------------------------- T7 clustering by team
say('\nT7  CLUSTERING: Anthropic texts are grouped in 7 teams; cluster bootstrap (teams, then texts)')
team_of = {k: grp for k, (_, grp) in mat['Anthropic'].items()}
A = fixed['Anthropic'].copy()
A['team'] = [team_of[k] for k in A.index]
groups = [g for _, g in A.groupby('team')]
for ref in ['SPR', 'MICUSP']:
    for f in ['FPP1', '[CONT]', 'RB', 'PIT', 'NN', 'PIN', 'PHC', '[PASS]+[BYPA]', 'AWL']:
        X = fixed[ref][f].astype(float).values
        plain, clus = [], []
        for _ in range(1000):
            plain.append(d(X[rng.integers(0, len(X), len(X))], A[f].values[rng.integers(0, len(A), len(A))]))
            pick = [groups[i] for i in rng.integers(0, len(groups), len(groups))]
            ys = np.concatenate([g[f].values[rng.integers(0, len(g), len(g))] for g in pick])
            clus.append(d(X[rng.integers(0, len(X), len(X))], ys))
        pl, cl = np.percentile(plain, [2.5, 97.5]), np.percentile(clus, [2.5, 97.5])
        say(f'  Anthropic vs {ref:6} {f:15} d {d(X, A[f].values):+.2f}  plain CI [{pl[0]:+.2f}, {pl[1]:+.2f}]  team-cluster CI [{cl[0]:+.2f}, {cl[1]:+.2f}]')

# ---------------------------------------------------------------- T8 near-duplicates in SPR
say('\nT8  NEAR-DUPLICATES IN THE PRESS-RELEASE SAMPLE (8-word shingles)')
shingles = {}
for f in glob.glob(os.path.join(HERE, 'comparison', 'eurekalert', '*.txt')):
    w = re.findall(r'[a-z0-9]+', open(f, encoding='utf-8', errors='replace').read().lower())
    shingles[os.path.basename(f)] = {hash(' '.join(w[i:i + 8])) for i in range(max(0, len(w) - 7))}
index = defaultdict(list)
for k, s in shingles.items():
    for h in list(s)[:400]:
        index[h].append(k)
cand = Counter()
for h, ks in index.items():
    if 1 < len(ks) < 30:
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                cand[(ks[i], ks[j])] += 1
dups = []
for (p, q), n in cand.items():
    if n >= 5:
        a, b = shingles[p], shingles[q]
        jac = len(a & b) / len(a | b)
        cont = len(a & b) / min(len(a), len(b))
        if cont >= 0.5:
            dups.append((p, q, round(jac, 2), round(cont, 2)))
say(f'  pairs sharing >= 50% of the shorter text: {len(dups)}; texts involved: {len({x for p in dups for x in p[:2]})} of {len(shingles)}')
pd.DataFrame(dups, columns=['text 1', 'text 2', 'jaccard', 'containment']).to_csv(os.path.join(OUT, 'T8_spr_near_duplicates.csv'), index=False)

# ---------------------------------------------------------------- T9 chance key features
say('\nT9  CHANCE KEY FEATURES: expected number of |d| > 0.5 if two corpora did not differ at all')
from scipy.stats import norm
nf = len([f for f in allf.index if not f.startswith(('Tokens',))])
for a, b in PAIRS + [('Papers', 'MICUSP'), ('Papers', 'SPR')]:
    n1, n2 = len(full[a]), len(full[b])
    se = np.sqrt(1 / n1 + 1 / n2)
    p = 2 * (1 - norm.cdf(KEY / se))
    say(f'  {b} vs {a}: n = {n2} vs {n1}, SE(d) ~ {se:.3f}; P(|d| > 0.5 by chance) = {p:.4f}; expected chance key features out of {nf}: {nf * p:.2f}')

open(os.path.join(OUT, 'validation_report.txt'), 'w', encoding='utf-8').write('\n'.join(report) + '\n')

# ---------------------------------------------------------------- T6 independent tagger (slow, last)
say('\nT6  INDEPENDENT TAGGER (NLTK averaged perceptron, Penn tags) vs MAT (Stanford tagger)')
import nltk
from nltk import pos_tag, word_tokenize
BE = {'be', 'is', 'are', 'was', 'were', 'been', 'being', 'am', "'s", "'re", "'m"}
PRED_M, POSS_M, NEC_M = {'will', 'would', 'shall', "'ll", "'d", 'wo'}, {'can', 'could', 'may', 'might', 'ca'}, {'must', 'should', 'ought'}
FIRST = {'i', 'me', 'my', 'mine', 'myself', 'we', 'us', 'our', 'ours', 'ourselves'}
CONTR = {"n't", "'s", "'re", "'ve", "'ll", "'d", "'m"}
PREPS = set('about above across after against along amid among around as at before behind below beneath beside besides between beyond '
            'by despite down during except for from in inside into like near of off on onto out outside over past per since through '
            'throughout till to toward towards under underneath until up upon via with within without'.split())


def nltk_rates(text):
    toks = pos_tag(word_tokenize(text))
    words = [(w, t) for w, t in toks if re.search(r'[A-Za-z0-9]', w)]
    n = len(words) or 1
    c = Counter()
    for i, (w, t) in enumerate(words):
        lw = w.lower()
        if t in ('NN', 'NNS', 'NNP', 'NNPS') and w != '%':
            c['nouns'] += 1
        if t.startswith('JJ'):
            c['adjectives'] += 1
        if t.startswith('RB') and lw not in ("n't", 'not'):
            c['adverbs'] += 1
        if t == 'VBD':
            c['past tense'] += 1
        if t == 'MD':
            c['modals'] += 1
            if lw in PRED_M: c['prediction modals'] += 1
            if lw in NEC_M: c['necessity modals'] += 1
        if lw in FIRST and w != 'US':
            c['first person'] += 1
        if lw in ('it', 'its', 'itself') and w != 'IT':
            c['it'] += 1
        if lw in CONTR and t != 'POS':
            c['contractions'] += 1
        if t == 'IN' and lw in PREPS:
            c['prepositions'] += 1
        if lw == 'the':
            c['the'] += 1
        if lw in ('if', 'unless'):
            c['conditionals'] += 1
        if t == 'VBN':                                # passive: form of BE, up to 2 adverbs/not between
            j = i - 1
            while j >= 0 and j >= i - 3 and (words[j][1].startswith('RB') or words[j][0].lower() in ('not', "n't")):
                j -= 1
            if j >= 0 and words[j][0].lower() in BE:
                c['passives'] += 1
    return {k: 100 * v / n for k, v in c.items()}


MAP = {'nouns': 'NN', 'adjectives': 'JJ', 'adverbs': 'RB', 'past tense': 'VBD', 'modals': 'POMD+NEMD+PRMD',
       'prediction modals': 'PRMD', 'necessity modals': 'NEMD', 'first person': 'FPP1', 'it': 'PIT', 'contractions': '[CONT]',
       'prepositions': 'PIN', 'conditionals': 'COND', 'passives': '[PASS]+[BYPA]'}
TXTS = {'Anthropic': [f for t in TEAMS for f in glob.glob(os.path.join(HERE, 'txt', t, '*.txt'))],
        'SPR': glob.glob(os.path.join(HERE, 'comparison', 'eurekalert', '*.txt')),
        'MICUSP': glob.glob(os.path.join(HERE, 'comparison', 'micusp', '*.txt')),
        'Papers': glob.glob(os.path.join(HERE, 'comparison', 'papers', 'txt', '*.txt'))}
nl = {}
for c, files in TXTS.items():
    nl[c] = pd.DataFrame([nltk_rates(open(f, encoding='utf-8', errors='replace').read()) for f in files]).fillna(0)
    print('  tagged', c, len(files), flush=True)
rows = []
for k, m in MAP.items():
    r = {'NLTK feature': k, 'MAT feature': m}
    for a, b in PAIRS:
        r[f'{b} vs {a} MAT'] = round(d(fixed[a][m], fixed[b][m]), 2)
        r[f'{b} vs {a} NLTK'] = round(d(nl[a][k], nl[b][k]), 2)
    rows.append(r)
t6 = pd.DataFrame(rows)
t6.to_csv(os.path.join(OUT, 'T6_independent_tagger.csv'), index=False)
for a, b in PAIRS:
    m, n = t6[f'{b} vs {a} MAT'], t6[f'{b} vs {a} NLTK']
    say(f'  {b} vs {a}: r = {np.corrcoef(m, n)[0, 1]:.2f}; same sign {int((np.sign(m) == np.sign(n)).sum())}/{len(m)};'
        f' same key/not-key call {int(((m.abs() > KEY) == (n.abs() > KEY)).sum())}/{len(m)}')
for _, r in t6.iterrows():
    say(f'    {r["NLTK feature"]:18} ' + ' | '.join(f'{b} vs {a} MAT {r[f"{b} vs {a} MAT"]:+.2f} / NLTK {r[f"{b} vs {a} NLTK"]:+.2f}' for a, b in PAIRS))
open(os.path.join(OUT, 'validation_report.txt'), 'w', encoding='utf-8').write('\n'.join(report) + '\n')
say('\ndone')
