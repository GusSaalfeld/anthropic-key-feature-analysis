"""Multidimensional analysis (Biber 1988) from MAT's Dimensions files, for all corpora.

MAT scores every text on Biber's six dimensions and names its closest text type (Biber 1989):
  Dimension 1  Involved (+) vs informational (-) production
  Dimension 2  Narrative (+) vs non-narrative concerns
  Dimension 3  Context-independent / explicit (+) vs situation-dependent reference (MAT's manual warns that
               its Dimension 3 scores are less reliable than the others)
  Dimension 4  Overt expression of persuasion
  Dimension 5  Abstract (+) vs non-abstract information
  Dimension 6  On-line informational elaboration
Corpora: Anthropic, SPR, MICUSP, Papers, DeepMind, OpenAI and Anthropic 2024-25 (any without MAT output is skipped).
Writes "key feature results/dimensions.csv" (mean, SD and Cohen's d with 95% bootstrap CIs for each
comparison - Anthropic corpora resampled by team, then article - plus the paired article-vs-paper
comparison) and "key feature results/dimensions.txt" (the same, readable, with each corpus's closest text
types). d uses the same formula as key_features.py.
Run:  python dimensions.py
"""
import glob, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
DIMS = [f'Dimension{i}' for i in range(1, 7)]
LABELS = {'Dimension1': 'Involved vs informational', 'Dimension2': 'Narrative', 'Dimension3': 'Explicit reference',
          'Dimension4': 'Overt persuasion', 'Dimension5': 'Abstract information', 'Dimension6': 'On-line elaboration'}
BOOT, rng = 2000, np.random.default_rng(2022)


def load(pattern):
    """Dimensions files, without MAT's corpus-average row (named after the folder, like the Statistics file)."""
    parts = []
    for f in glob.glob(os.path.join(HERE, pattern)):
        df = pd.read_csv(f)
        parts.append(df[df['Filename'] != os.path.basename(f)[len('Dimensions_'):-4]])
    return pd.concat(parts, ignore_index=True) if parts else None


EARLIER = os.path.join(os.path.dirname(HERE), 'Anthropic corpus 2024-25')
corpora = {'Anthropic': pd.concat([d.assign(team=t) for t in TEAMS if (d := load(f'txt/{t}/MAT_*/Statistics/Dimensions_*.csv')) is not None]),
           'SPR': load('comparison/eurekalert/MAT_*/Statistics/Dimensions_*.csv'),
           'MICUSP': load('comparison/micusp/MAT_*/Statistics/Dimensions_*.csv'),
           'Papers': load('comparison/papers/txt/MAT_*/Statistics/Dimensions_*.csv'),
           'DeepMind': load('comparison/deepmind/txt/MAT_*/Statistics/Dimensions_*.csv'),
           'OpenAI': load('comparison/openai/txt/MAT_*/Statistics/Dimensions_*.csv'),
           'Anthropic 2024-25': load(os.path.join(EARLIER, 'txt', 'MAT_*', 'Statistics', 'Dimensions_*.csv'))}
corpora = {k: v for k, v in corpora.items() if v is not None}
if 'Anthropic 2024-25' in corpora:                       # team of each earlier-year article, for clustering
    man = pd.read_csv(os.path.join(EARLIER, 'reference html', 'manifest.csv'))
    team_of = {f[:-5]: str(t).lower() for f, t in zip(man['file'].fillna(''), man['team'])}
    corpora['Anthropic 2024-25']['team'] = corpora['Anthropic 2024-25']['Filename'].map(team_of)
pairs = [p for p in [('MICUSP', 'SPR'), ('SPR', 'Anthropic'), ('MICUSP', 'Anthropic'), ('Papers', 'Anthropic'),
                     ('MICUSP', 'Papers'), ('SPR', 'Papers'), ('DeepMind', 'Anthropic'), ('SPR', 'DeepMind'),
                     ('MICUSP', 'DeepMind'), ('OpenAI', 'Anthropic'), ('SPR', 'OpenAI'), ('MICUSP', 'OpenAI'),
                     ('Anthropic 2024-25', 'Anthropic')] if p[0] in corpora and p[1] in corpora]


def d(x, y):
    return (y.mean() - x.mean()) / np.sqrt((x.std(ddof=1) ** 2 + y.std(ddof=1) ** 2) / 2)


def draw(df, dim):
    """One bootstrap resample of a corpus: Anthropic corpora by team, then article (cluster bootstrap)."""
    if 'team' in df.columns and df['team'].notna().all():
        groups = [g[dim].to_numpy(float) for _, g in df.groupby('team')]
        pick = [groups[i] for i in rng.integers(0, len(groups), len(groups))]
        return np.concatenate([g[rng.integers(0, len(g), len(g))] for g in pick])
    v = df[dim].to_numpy(float)
    return v[rng.integers(0, len(v), len(v))]


def boot(x, y, paired=False):
    x, y = np.asarray(x, float), np.asarray(y, float)
    out = []
    for _ in range(BOOT):
        i = rng.integers(0, len(x), len(x))
        out.append(d(x[i], y[i]))
    return np.percentile(out, [2.5, 97.5])


def boot_corpora(ref_df, comp_df, dim):
    return np.percentile([d(draw(ref_df, dim), draw(comp_df, dim)) for _ in range(BOOT)], [2.5, 97.5])


rows = []
for dim in DIMS:
    r = {'dimension': dim, 'label': LABELS[dim]}
    for c, df in corpora.items():
        r[f'{c} mean'], r[f'{c} sd'] = round(df[dim].mean(), 2), round(df[dim].std(ddof=1), 2)
    for ref, comp in pairs:
        x, y = corpora[ref][dim], corpora[comp][dim]
        lo, hi = boot_corpora(corpora[ref], corpora[comp], dim)
        r[f'd {comp} vs {ref}'], r[f'd {comp} vs {ref} CI'] = round(d(x, y), 2), f'[{lo:+.2f}, {hi:+.2f}]'
    if {'Anthropic', 'Papers'} <= set(corpora):     # each article vs its own paper
        A, P = corpora['Anthropic'].set_index('Filename'), corpora['Papers'].set_index('Filename')
        common = sorted(set(A.index) & set(P.index))
        a, p = A.loc[common, dim].to_numpy(float), P.loc[common, dim].to_numpy(float)
        lo, hi = boot(p, a, paired=True)
        r['paired d_av article vs paper'], r['paired CI'] = round(d(p, a), 2), f'[{lo:+.2f}, {hi:+.2f}]'
        r['pairs article higher'] = f'{int((a > p).sum())}/{len(common)}'
    rows.append(r)
res = pd.DataFrame(rows)
os.makedirs(OUT, exist_ok=True)
res.to_csv(os.path.join(OUT, 'dimensions.csv'), index=False, encoding='utf-8-sig')

with open(os.path.join(OUT, 'dimensions.txt'), 'w', encoding='utf-8') as fh:
    fh.write("Biber's (1988) dimensions, scored by MAT. Positive d = higher score in the first-named corpus.\n")
    fh.write('Corpora: ' + ', '.join(f'{c} ({len(df)} texts)' for c, df in corpora.items()) + '\n')
    for _, r in res.iterrows():
        fh.write(f'\n{r["dimension"]}: {r["label"]}\n  means: ' +
                 ', '.join(f'{c} {r[f"{c} mean"]:+.2f} (SD {r[f"{c} sd"]:.2f})' for c in corpora) + '\n')
        for ref, comp in pairs:
            fh.write(f'  {comp + " vs " + ref:22} d = {r[f"d {comp} vs {ref}"]:+.2f} {r[f"d {comp} vs {ref} CI"]}\n')
        if 'paired d_av article vs paper' in r:
            fh.write(f'  {"article vs own paper":22} d = {r["paired d_av article vs paper"]:+.2f} {r["paired CI"]}'
                     f'  (article higher in {r["pairs article higher"]} pairs)\n')
    fh.write('\nClosest text type (Biber 1989), share of texts:\n')
    for c, df in corpora.items():
        vc = df['Closest Text Type'].value_counts(normalize=True)
        fh.write(f'  {c:9} ' + ', '.join(f'{k} {v:.0%}' for k, v in vc.items()) + '\n')
print(open(os.path.join(OUT, 'dimensions.txt'), encoding='utf-8').read())
