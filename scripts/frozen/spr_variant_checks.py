"""Two validity checks on the press-release comparison corpus, with MFTE 1.6.0.2 (built by
comparison/build_spr_variants.py; tagged with proposals/mfte/run_batches.sh). Writes key feature results/spr_variant_checks.txt.

A. BOILERPLATE: does the chapter's (probably uncleaned) text preparation explain the two chapter features that do
   not replicate? The same 2,943 press releases, cleaned (the main corpus) and uncleaned, each against the student
   reports, on the chapter's features that MFTE measures, with the chapter's d.
B. TOPIC: are the themes Anthropic's register, or what writing about AI looks like? Anthropic against 460 press
   releases about AI (same dates, length limits and cleaning as the main sample), next to Anthropic against the main
   press-release sample, on every theme feature MFTE measures.
d = the chapter's Cohen's d; 95% bootstrap intervals (1,000 resamples; Anthropic resampled by team, then article).
"""
import glob, os, re
import numpy as np
import pandas as pd
import mfte_tags

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
src = open(os.path.join(HERE, 'key_features.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(HERE, 'key_features.py')}
exec(src[:src.index('corpora = {')], ns)                  # lexdiv (MATTR400), the main analysis's definition
rng = np.random.default_rng(2022)
MODALS = ['MDCA', 'MDCO', 'MDMM', 'MDNE', 'MDWO', 'MDWS']


def load(name, text_dirs):
    df = pd.read_csv(os.path.join(mfte_tags.OUTPUT, name, 'Statistics', 'counts_word-based_normed.csv'))
    df['Filename'] = df['Filename'].astype(str).str.replace(r'\.txt$', '', regex=True)
    df = df.set_index('Filename')
    rates = [c for c in df.columns if c not in ('Words', 'AWL', 'TTR', 'LDE')]
    df[rates] = df[rates] * 10                                    # per 1,000 words
    df['NNcommon'] = df['NN'] - df['NNP']
    df['MD_all'] = df[[m for m in MODALS if m in df]].sum(axis=1)
    nw = mfte_tags.words(name)
    the = {t: 1000 * sum(w.lower() == 'the' for w, _ in toks) / (nw[t] or 1) for t, toks in mfte_tags.tagged_texts(name)}
    df['the'] = pd.Series(the)
    lx = pd.concat([ns['lexdiv'](d) for d in text_dirs]).set_index('Filename')
    df['MATTR400'] = lx['MATTR400']
    return df.copy()


def team_index(df):
    t = {os.path.basename(p)[:-4]: tm for tm in TEAMS for p in glob.glob(os.path.join(HERE, 'txt', tm, '*.txt'))}
    return pd.Series(t).reindex(df.index)


def d(r, c):
    r, c = np.asarray(r, float), np.asarray(c, float); r, c = r[~np.isnan(r)], c[~np.isnan(c)]
    return (c.mean() - r.mean()) / np.sqrt((r.var(ddof=1) + c.var(ddof=1)) / 2)


def boot(r, c, teams=None, B=1000):
    r, c = np.asarray(r, float), np.asarray(c, float)
    out = []
    groups = [np.flatnonzero(teams.values == g) for g in teams.unique()] if teams is not None else None
    for _ in range(B):
        ir = rng.integers(0, len(r), len(r))
        ic = (np.concatenate([rng.choice(groups[g], len(groups[g])) for g in rng.integers(0, len(groups), len(groups))])
              if groups else rng.integers(0, len(c), len(c)))
        out.append(d(r[ir], c[ic]))
    return np.nanpercentile(out, [2.5, 97.5])


C = {'MICUSP': load('micusp', [os.path.join(HERE, 'comparison', 'micusp')]),
     'SPR': load('spr', [os.path.join(HERE, 'comparison', 'eurekalert')]),
     'SPR uncleaned': load('spr_raw', [os.path.join(HERE, 'comparison', 'eurekalert_raw')]),
     'SPR about AI': load('spr_ai', [os.path.join(HERE, 'comparison', 'eurekalert_ai')]),
     'Anthropic': load('anthropic', [os.path.join(HERE, 'txt', t) for t in TEAMS])}
# MFTE omits a tag that never occurs in a corpus: give every corpus every column, missing = 0
ALLCOLS = sorted(set().union(*(v.columns for v in C.values())))
C = {k: v.reindex(columns=ALLCOLS, fill_value=0) for k, v in C.items()}
teams = team_index(C['Anthropic'])
L = [__doc__.split('d = the chapter')[0].strip(), '']
w = L.append

# ---------------------------------------------------------------- A. boilerplate
CHAPTER = [('vb_comm', 0.76, 'COMM'), ('nn_proper', 0.80, 'NNP'), ('nn_common', 0.62, 'NNcommon'), ('nn_all', 1.04, 'NN'),
           ('word_length', 0.79, 'AWL'), ('vb_past', 0.54, 'VBD'), ('tt_ratio', 0.53, 'MATTR400'), ('jj_time', 0.52, 'JJTIME'),
           ('sub_conj_cond', -0.53, 'COND'), ('jj_pred', -0.58, 'JJPR'), ('vb_be', -0.59, 'BEMA'), ('all_def_art', -0.61, 'the'),
           ('vb_present', -0.72, 'VPRT'), ('passive_all', -0.75, 'PASSall'), ('nn_place', -0.76, 'NNPLACE'),
           ('mod_all', -0.90, 'MD_all'), ('passive_short', -1.04, 'PASS'), ('mod_necess', -1.09, 'MDNE'), ('mod_pred', -1.28, 'MDPREDall')]
words_mean = {k: C[k]['Words'].mean() for k in ('SPR', 'SPR uncleaned')}
w(f'A. BOILERPLATE (press releases vs student reports; MFTE). Mean words per release: cleaned {words_mean["SPR"]:.0f}, '
  f'uncleaned {words_mean["SPR uncleaned"]:.0f} (MFTE word count; the chapter reports 700).')
w(f'  {"chapter feature":15} {"chapter":>8} {"cleaned":>8} {"uncleaned":>10} {"95% CI (uncleaned)":>20}  moves toward the chapter?')
rows = []
for name, theirs, f in CHAPTER:
    a, b = d(C['MICUSP'][f], C['SPR'][f]), d(C['MICUSP'][f], C['SPR uncleaned'][f])
    lo, hi = boot(C['MICUSP'][f], C['SPR uncleaned'][f])
    toward = abs(b - theirs) < abs(a - theirs) - 0.02
    rows.append((theirs, a, b))
    w(f'  {name:15} {theirs:+8.2f} {a:+8.2f} {b:+10.2f}   [{lo:+.2f}, {hi:+.2f}]   {"yes" if toward else ("no change" if abs(a - b) <= 0.02 else "no")}')
th, cl, un = (np.array(x) for x in zip(*rows))
for lab, x in (('cleaned', cl), ('uncleaned', un)):
    w(f'  {lab:10} r with the chapter {np.corrcoef(th, x)[0, 1]:.2f}; key with the chapter\'s sign {int(((np.abs(x) > 0.5) & (np.sign(x) == np.sign(th))).sum())} '
      f'of {len(th)}; mean |d - chapter| {np.mean(np.abs(x - th)):.2f}')
big = []
feats = [c for c in C['SPR'].columns if c in C['SPR uncleaned'].columns and c not in ('Words', 'TTR', 'LDE')]
for f in feats:
    a, b = d(C['MICUSP'][f], C['SPR'][f]), d(C['MICUSP'][f], C['SPR uncleaned'][f])
    if abs(a - b) >= 0.15:
        big.append((f, a, b))
w('  all MFTE features whose d (SPR vs students) changes by 0.15 or more when uncleaned: ' +
  ('; '.join(f'{f} {a:+.2f} -> {b:+.2f}' for f, a, b in sorted(big, key=lambda x: -abs(x[1] - x[2]))) or 'none'))

# ---------------------------------------------------------------- B. topic
THEME = [('1', 'first person', 'PP1all'), ('1', 'proper nouns', 'NNP'), ('1', 'activity verbs, % of verbs', 'ACTshare'),
         ('1', 'communication verbs', 'COMM'),
         ('2', 'contractions', 'CONT'), ('2', 'adverbs', 'RB'), ('2', 'pronoun it', 'PIT'), ('2', 'stranded prepositions', 'STPR'),
         ('2', 'wh-clauses', 'WHSC'), ('2', 'omitted that', 'THATD'), ('2', 'imperatives', 'VIMP'),
         ('3', 'all nouns', 'NN'), ('3', 'prepositions', 'IN'), ('3', 'attributive adjectives', 'JJAT'), ('3', 'finite verbs', 'VBfinite'),
         ('3', 'lexical density', 'LDE'), ('4', 'lexical diversity (MATTR400)', 'MATTR400'), ('4', 'word length', 'AWL'),
         ('5', 'all passives', 'PASSall'), ('5', 'agentless passives', 'PASS'), ('5', 'the', 'the'),
         ('6', 'prediction modals', 'MDPREDall'), ('6', 'negation', 'XX0'), ('6', 'present tense', 'VPRT'),
         ('6', 'necessity modals', 'MDNE'), ('6', 'be as main verb', 'BEMA'), ('-', 'quantifiers', 'QUAN'),
         ('-', 'place nouns', 'NNPLACE'), ('-', 'time adjectives', 'JJTIME')]
for k in ('SPR', 'SPR about AI', 'Anthropic', 'MICUSP'):
    v = C[k]
    v['VBfinite'] = v[[c for c in ['VPRT', 'VBD', 'VIMP'] + MODALS if c in v]].sum(axis=1)
    cls = [c for c in ['ACT', 'COMM', 'MENTAL', 'CAUSE', 'OCCUR', 'EXIST', 'ASPECT'] if c in v]
    v['ACTshare'] = 100 * v['ACT'] / v[cls].sum(axis=1).replace(0, np.nan)
w('\nB. TOPIC: Anthropic against press releases about AI (n = %d) and against the main press-release sample (n = %d); MFTE.'
  % (len(C['SPR about AI']), len(C['SPR'])))
w('  A theme feature that reflects writing about AI would shrink against the AI releases; one that reflects Anthropic\'s')
w('  register would hold. Last column: the AI releases against the main sample (positive = more in AI releases).')
w(f'  {"theme":5} {"feature":30} {"vs SPR":>7} {"vs SPR about AI [95% CI]":>26} {"AI vs SPR":>10}')
held = shrank = 0
for th_, lab, f in THEME:
    if f not in C['Anthropic'] or f not in C['SPR about AI']:
        continue
    a = d(C['SPR'][f], C['Anthropic'][f]); b = d(C['SPR about AI'][f], C['Anthropic'][f])
    lo, hi = boot(C['SPR about AI'][f], C['Anthropic'][f], teams)
    c = d(C['SPR'][f], C['SPR about AI'][f])
    flag = ''
    if abs(a) > 0.5:
        if abs(b) > 0.5 and np.sign(a) == np.sign(b):
            held += 1; flag = 'holds'
        else:
            shrank += 1; flag = 'NOT KEY against AI releases'
    w(f'  {th_:5} {lab:30} {a:+7.2f} {b:+12.2f} [{lo:+.2f}, {hi:+.2f}] {c:+10.2f}   {flag}')
w(f'  Of the features key against the main sample, {held} stay key against the AI releases and {shrank} do not.')
open(os.path.join(OUT, 'spr_variant_checks.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
