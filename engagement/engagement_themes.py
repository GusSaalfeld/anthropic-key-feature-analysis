"""Exploratory: does Hacker News engagement relate to the draft themes, or to measurable traces of the genre moves?

Theme scores (per article): the mean z-score (within the 110 articles) of the theme's key features, each signed in
the direction the theme describes (draft themes.md; MAT features, plus MFTE where the main analysis uses it):
  T1 first-hand reporting      + first person, - proper nouns, - public verbs
  T2 conversational            + contractions, adverbs, clausal and, pro-verb do, it, stranded prepositions,
                                 indefinite pronouns, wh-clauses, omitted that, private verbs, demonstrative pronouns
  T3 less nominal              - all nouns, prepositions, attributive adjectives, phrasal coordination, nominalisations
  T4 varied, short words       + MATTR400, - word length
  T5 no scientific style       - all passives, agentless passives, the, by-passives
  T6 predictive stance         + prediction modals, negation, suasive verbs, present tense; - necessity modals, be
  T7 not argued like students  - necessity modals, linking adverbials, concessives, existential there,
                                 nominalisations, be, by-passives
  each/every (MFTE quantifiers), imperatives (MFTE; 62% address the reader)
Genre-move traces: links per 1,000 words, of which supporting a claim (S) and simplifying (X) (Claude's link codes,
coding/links); median words per paragraph and per sentence; in-text citations per 1,000 words (genre_checks.py).
Outcome log(1 + total HN points); controls publication date, log words and team; Spearman's rho and the standardised
coefficient with controls (95% bootstrap intervals, 1,000 resamples). With this many tests, q = Benjamini-Hochberg
adjusted p-value of the controlled coefficient across all of them. Output: key feature results/engagement_themes.txt
"""
import glob, os, re, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, t as tdist

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import mfte_tags
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
rng = np.random.default_rng(2022)

# per-article features: the main analysis's loader (MAT + Stanford counts + MFTE classes + MATTR)
src = open(os.path.join(ROOT, 'key_features.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(ROOT, 'key_features.py')}
cwd = os.getcwd(); os.chdir(ROOT)
exec(src[:src.index('corpora = {')], ns)
F = pd.concat([ns['load'](f'txt/{t}/MAT_*/Statistics/Statistics_*.csv') for t in TEAMS]).set_index('Filename')
F['[PASS]+[BYPA]'] = F['[PASS]'] + F['[BYPA]']
M = pd.read_csv(os.path.join(mfte_tags.OUTPUT, 'anthropic', 'Statistics', 'counts_word-based_normed.csv'))
M = M.set_index(M['Filename'].astype(str).str.replace(r'\.txt$', '', regex=True))
F['VIMP'] = 10 * M['VIMP']
nw = mfte_tags.words('anthropic')
F['QUANeach'] = pd.Series({t: 1000 * sum(1 for w, tags in toks if 'QUAN' in tags and w.lower() in ('each', 'every')) / (nw[t] or 1)
                           for t, toks in mfte_tags.tagged_texts('anthropic')})
# genre-move traces
g_src = open(os.path.join(ROOT, 'coding', 'genre_checks.py'), encoding='utf-8').read()
gns = {'re': re, 'np': np, 'os': os, 'glob': glob}
exec(g_src[g_src.index('WORD = '):g_src.index('S = {c:')], gns)
G = pd.DataFrame({os.path.basename(p)[:-4]: gns['text_stats'](p) for t in TEAMS for p in glob.glob(os.path.join('txt', t, '*.txt'))}).T
links = pd.read_csv(os.path.join(ROOT, 'coding', 'links', 'links_coded_by_claude.csv'))
links = links[links['Claude code'] != 'B']
for code, name in [(None, 'links'), ('S', 'links S'), ('X', 'links X')]:
    n = (links if code is None else links[links['Claude code'] == code]).groupby('article').size()
    G[name] = 1000 * n.reindex(G.index).fillna(0) / G['words'].astype(float)
os.chdir(cwd)

THEMES = {'T1 first-hand reporting': {'FPP1': 1, 'nn_proper': -1, '[PUBV]': -1},
          'T2 conversational': {f: 1 for f in ['[CONT]', 'RB', 'ANDC', '[PROD]', 'PIT', '[STPR]', 'INPR', '[WHCL]', '[THATD]', '[PRIV]', 'DEMP']},
          'T3 less nominal': {f: -1 for f in ['nn_all_st', 'PIN', 'JJ', 'PHC', 'NOMZ']},
          'T4 varied, short words': {'MATTR400': 1, 'AWL': -1},
          # all passives once (agentless and by-passives are its parts, so not added again), and the
          'T5 no scientific style': {f: -1 for f in ['[PASS]+[BYPA]', 'all_def_art']},
          'T6 predictive stance': {'PRMD': 1, 'XX0': 1, '[SUAV]': 1, 'VPRT': 1, 'NEMD': -1, '[BEMA]': -1},
          'T7 not argued like students': {f: -1 for f in ['NEMD', 'CONJ', 'CONC', 'EX', 'NOMZ', '[BEMA]', '[BYPA]']},
          'each/every': {'QUANeach': 1}, 'imperatives': {'VIMP': 1}}
z = lambda s: (s - s.mean()) / s.std()
X = pd.DataFrame({name: sum(sign * z(F[f].astype(float)) for f, sign in fs.items()) / len(fs) for name, fs in THEMES.items()})
for c, lab in [('links', 'links per 1,000 words'), ('links S', 'claim-supporting links per 1,000'), ('links X', 'simplifying links per 1,000'),
               ('para', 'words per paragraph'), ('sent', 'words per sentence'), ('cites_per_1000', 'citations per 1,000 words')]:
    X[lab] = G[c].astype(float)

A = pd.read_csv(os.path.join(HERE, 'hn_by_article.csv')).set_index('article')
df = A.join(X)
df['days'] = (pd.to_datetime(df['date']) - pd.Timestamp('2025-11-27')).dt.days
df['log_words'] = np.log(pd.Series(nw).reindex(df.index).astype(float))
df['y'] = np.log1p(df['points_total'])
C = pd.get_dummies(df[['days', 'log_words', 'team']], columns=['team'], drop_first=True, dtype=float)
C.insert(0, 'const', 1.0)
Cn = C.to_numpy(float)
# without the team control: team explains much of the language variation itself (eta squared up to 0.40), so
# controlling for it removes part of what is being tested; both versions are reported
Cn_noteam = np.column_stack([np.ones(len(df)), df['days'].to_numpy(float), df['log_words'].to_numpy(float)])


def ols(idx, x, controls=None):
    controls = Cn if controls is None else controls
    xs = df[x].to_numpy(float)[idx]; ys = df['y'].to_numpy(float)[idx]
    ok = ~np.isnan(xs)
    Xd = np.column_stack([(xs[ok] - xs[ok].mean()) / xs[ok].std(), controls[idx][ok]])
    yz = (ys[ok] - ys[ok].mean()) / ys[ok].std()
    b, *_ = np.linalg.lstsq(Xd, yz, rcond=None)
    resid = yz - Xd @ b; dof = len(yz) - Xd.shape[1]
    se = np.sqrt(resid @ resid / dof * np.linalg.pinv(Xd.T @ Xd)[0, 0])
    return b[0], 2 * tdist.sf(abs(b[0] / se), dof)


rows = []
all_idx = np.arange(len(df))
for x in X.columns:
    rho = spearmanr(df[x], df['y'], nan_policy='omit').statistic
    b, p = ols(all_idx, x)
    bs = [ols(rng.integers(0, len(df), len(df)), x)[0] for _ in range(1000)]
    rs = []
    for _ in range(1000):
        i = rng.integers(0, len(df), len(df)); rs.append(spearmanr(df[x].iloc[i], df['y'].iloc[i], nan_policy='omit').statistic)
    b2, p2 = ols(all_idx, x, Cn_noteam)
    bs2 = [ols(rng.integers(0, len(df), len(df)), x, Cn_noteam)[0] for _ in range(1000)]
    rows.append({'predictor': x, 'rho': rho, 'rho lo': np.nanpercentile(rs, 2.5), 'rho hi': np.nanpercentile(rs, 97.5),
                 'beta': b, 'beta lo': np.nanpercentile(bs, 2.5), 'beta hi': np.nanpercentile(bs, 97.5), 'p': p,
                 'beta no team': b2, 'beta no team lo': np.nanpercentile(bs2, 2.5), 'beta no team hi': np.nanpercentile(bs2, 97.5),
                 'p no team': p2})
R = pd.DataFrame(rows)


def bh(p):
    p = np.asarray(p, float); m = len(p); o = np.argsort(p)
    q = p[o] * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    out = np.empty(m); out[o] = np.minimum(q, 1)
    return out


R['q'] = bh(R['p']); R['q no team'] = bh(R['p no team'])
L = [__doc__.split('Output:')[0].strip(), '', f'n = {len(df)} articles ({(df["submissions"] > 0).sum()} posted).',
     'Two controlled versions: with team (date, length, team) and without team (date, length only). Team is partly',
     'topic and partly the language itself, so the first may remove real language effects and the second may keep',
     'topic effects; a language effect would need to show in the second at least.',
     f'  {"predictor":36} {"rho [95% CI]":>22} {"beta, with team [95% CI]":>28} {"q":>5} {"beta, without team [95% CI]":>30} {"q":>5}']
for _, r in R.iterrows():
    L.append(f'  {r["predictor"]:36} {r["rho"]:+.2f} [{r["rho lo"]:+.2f}, {r["rho hi"]:+.2f}]   {r["beta"]:+.2f} [{r["beta lo"]:+.2f}, {r["beta hi"]:+.2f}]   '
             f'{r["q"]:.2f}   {r["beta no team"]:+.2f} [{r["beta no team lo"]:+.2f}, {r["beta no team hi"]:+.2f}]   {r["q no team"]:.2f}')
L.append('\nReading: q < 0.05 would be a result that survives the number of tests; intervals crossing zero mean no detectable')
L.append('relation at n = 110. Exploratory throughout: HN engagement reflects topic, news value and timing above all.')
R.to_csv(os.path.join(ROOT, 'key feature results', 'engagement_themes.csv'), index=False, encoding='utf-8-sig')
open(os.path.join(ROOT, 'key feature results', 'engagement_themes.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
