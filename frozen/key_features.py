"""Key feature analysis (Egbert & Biber 2023; Biber & Egbert 2018), following Batchelor & Smith (2026),
with MAT features, plus three of Biber's (2006) semantic classes from MFTE 1.6.0.2 (see mfte_tags.py).

Corpora (each must have been run through MAT's "Tag and Analyse"; a corpus without MAT output is skipped):
  Anthropic          txt/<team>/MAT_<team>/Statistics/Statistics_<team>.csv for the 7 research teams
  SPR                comparison/eurekalert/MAT_eurekalert/Statistics/Statistics_eurekalert.csv
  MICUSP             comparison/micusp/MAT_micusp/Statistics/Statistics_micusp.csv
  Papers             comparison/papers/txt/MAT_txt/Statistics/Statistics_txt.csv (20 paired papers)
  DeepMind           comparison/deepmind/txt/MAT_txt/Statistics/Statistics_txt.csv (peer AI lab)
  OpenAI             comparison/openai/txt/MAT_txt/Statistics/Statistics_txt.csv (second peer AI lab, added 2026-12-01)
  Anthropic 2024-25  ../Anthropic corpus 2024-25/txt/MAT_txt/Statistics/Statistics_txt.csv (earlier year)

Run:  python key_features.py      Results: "key feature results/" (all_features.csv, key_features.txt,
chapter_features.csv, paired_article_vs_paper.csv)

Cohen's d as written in the chapter: d = (M2 - M1) / sqrt((SD1^2 + SD2^2) / 2), where 1 = reference corpus and
2 = comparison corpus, so a positive d means "more frequent in the comparison corpus". Key = |d| > 0.5.
Also reported: the size-weighted-SD d (lsr::cohensD's default), Cliff's delta, and 95% bootstrap intervals
(teams resampled, then articles, for Anthropic corpora). The chapter's type-token ratio is matched with MAT's TTR
(different words in the first 400), compared over texts of 400+ tokens only. Length-independent lexical diversity
(MATTR400, MATTR100, MTLD), computed here from the text files, is reported as a check only, not as a key feature
(since 2026-12-02; before that MATTR400 was the main measure).
MAT reports rates per 100 tokens (= words: punctuation is not counted); the chapter (Biber Tagger) reports per
1,000 words. Cohen's d does not depend on the unit, so d values are comparable in scale - but the two
taggers identify features differently. Validation: validation.py and key feature results/validation/.
"""
import csv, glob, os, re
from collections import Counter
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
KEY = 0.5

# ---- Features MAT does not measure ------------------------------------------------------------------------
# Counted from MAT's own Stanford-tagged files (ST_*.txt), per 1,000 words (punctuation excluded), like the Biber
# Tagger: proper, common and all nouns from the Penn tags, and the definite article "the" (exact counts).
# The chapter's three semantic classes - communication verbs, place nouns, time adjectives - come from MFTE 1.6.0.2
# (Le Foll & Shakir 2025), which implements Biber's (2006) published word lists: tags COMM, NNPLACE and JJTIME,
# read by mfte_tags.py (since 2026-11-29; before that they were word lists built for this study).
import mfte_tags
PUNCT = {',', '.', ':', '``', "''", '-LRB-', '-RRB-', '$', '#', 'SYM', 'LS', 'POS'}


def st_features(st_dir):
    """Per-text rates (per 1,000 words) of the extra features from one corpus's ST_ folder."""
    rows = []
    for f in sorted(glob.glob(os.path.join(st_dir, 'ST_*.txt'))):
        toks = [t.rsplit('_', 1) for t in open(f, encoding='utf-8', errors='replace').read().split() if '_' in t]
        words = [(w.lower(), tag) for w, tag in toks if tag not in PUNCT and any(ch.isalnum() for ch in w)]
        n = len(words) or 1
        c = {'nn_proper': sum(tag in ('NNP', 'NNPS') for _, tag in words),
             'nn_common': sum(tag in ('NN', 'NNS') for _, tag in words),
             'all_def_art': sum(w == 'the' for w, tag in words)}
        c['nn_all_st'] = c['nn_proper'] + c['nn_common']
        r = {k: 1000 * v / n for k, v in c.items()}
        r['Filename'] = os.path.basename(f)[3:-4]
        rows.append(r)
    return pd.DataFrame(rows)


# ---- Lexical diversity that does not depend on text length (a check, not tagger output) ----------------
# MAT's TTR counts the types in a text's first 400 tokens, so shorter texts score low from their length
# alone (validation T4); it is therefore compared over texts of 400+ tokens only. The chapter's own TTR measure
# (SPR mean 32.2) could not be identified. These checks were fixed before looking at their results:
#   MATTR400  moving-average type-token ratio (Covington & McFall 2010): the TTR of every 400-word stretch,
#             averaged; Biber's and MAT's 400-word window, on TTR's scale (% of words that are different).
#             Texts under 400 words have no value. Main measure until 2026-12-02; now a check only, because it is
#             not tagger output (MAT's TTR is the feature).
#   MATTR100  the same with a 100-word window (robustness check)
#   MTLD      measure of textual lexical diversity (McCarthy & Jarvis 2010) (robustness check, a different method)
# Since 2026-12-02 all three are computed with established packages by lexical_diversity.R (quanteda.textstats
# for MATTR, koRpus for MTLD; before, by this script's own code) and read here.
LEXDIV_R = os.path.join(HERE, 'key feature results', 'lexical_diversity_R.csv')


def lexdiv(folder):
    """MATTR400, MATTR100 and MTLD for every text in folder, from lexical_diversity.R's output. Stops if the folder
    or any of its texts is missing there (rerun: Rscript lexical_diversity.R)."""
    lx = pd.read_csv(LEXDIV_R, encoding='utf-8')
    rel = os.path.relpath(os.path.abspath(folder), HERE).replace('\\', '/')
    sub = lx[lx['folder'] == rel]
    names = {os.path.basename(f)[:-4] for f in glob.glob(os.path.join(folder, '*.txt'))}
    missing = names - set(sub['Filename'])
    if sub.empty or missing:
        raise SystemExit(f'lexical_diversity_R.csv lacks {rel} ({len(missing)} texts): run Rscript lexical_diversity.R')
    return sub[['Filename', 'MATTR400', 'MATTR100', 'MTLD']].reset_index(drop=True)


# Batchelor & Smith's 22 key features (SPR vs MICUSP; positive = more in press releases), read from their
# Figure 8.1 (a low-resolution image: some labels overlap their dots, so values may be off by about 0.01),
# mapped to MAT features. None = no MAT equivalent.
THEIRS = [  # (their tag, their d, MAT feature or combination, match quality, note)
    ('vb_public', 1.20, '[PUBV]', 'same', ''),
    ('nn_all', 1.04, 'nn_all_st', 'same', 'all Penn noun tags (NN, NNS, NNP, NNPS) from ST_ files'),
    ('nn_proper', 0.80, 'nn_proper', 'same', 'Penn NNP + NNPS from ST_ files'),
    ('word_length', 0.79, 'AWL', 'same', ''),
    ('vb_comm', 0.76, 'vb_comm', 'close', "MFTE COMM: Biber's (2006) communication verbs (published list); the Biber "
     "Tagger's current list is unpublished"),
    ('nn_common', 0.62, 'nn_common', 'same', 'Penn NN + NNS from ST_ files'),
    ('vb_past', 0.54, 'VBD', 'same', ''),
    ('tt_ratio', 0.53, 'TTR', 'close', "MAT's TTR (Biber 1988: different words in the first 400; texts of 400+ words "
     'only). The chapter reports SPR 32.2 vs MICUSP 31, a measure that could not be identified. Length-independent '
     'checks (not tagger output) in all_features.csv: MATTR400, MATTR100, MTLD'),
    ('jj_time', 0.52, 'jj_time', 'close', "MFTE JJTIME: Biber's (2006) time adjectives (published list; 10 words, "
     "mostly 'new')"),
    ('sub_conj_cond', -0.53, 'COND', 'same', ''),
    ('jj_pred', -0.58, 'PRED', 'same', ''),
    ('vb_be', -0.59, '[BEMA]', 'close', 'MAT counts be as main verb only'),
    ('all_def_art', -0.61, 'all_def_art', 'same', 'the, from ST_ files'),
    ('sub_conj_othr', -0.65, 'OSUB', 'same', ''),
    ('vb_present', -0.72, 'VPRT', 'same', ''),
    ('passive_all', -0.75, '[PASS]+[BYPA]', 'close', 'finite passives (Biber 1988 features 17 + 18). Table 8.6\'s "Total" '
     'also adds postnominal passives ([WZPAST]); with them the replication d is -0.52 instead of -0.74'),
    ('nn_place', -0.76, 'nn_place', 'close', "MFTE NNPLACE: Biber's (2006) place nouns (published list); not MAT's "
     "PLACE, which is place adverbs"),
    ('mod_all', -0.90, 'POMD+NEMD+PRMD', 'same', ''),
    ('conj_advl', -0.93, 'CONJ', 'same', ''),
    ('passive_short', -1.04, '[PASS]', 'same', ''),
    ('mod_necess', -1.09, 'NEMD', 'same', ''),
    ('mod_pred', -1.28, 'PRMD', 'same', ''),
]


def read_stats(path):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    head = [h for h in rows[0] if h]
    recs = [{h: (r[i] if i < len(r) else '') for i, h in enumerate(head)} for r in rows[1:] if r and r[0]]
    df = pd.DataFrame(recs)
    corpus_row = os.path.basename(path)[len('Statistics_'):-4]
    df = df[df['Filename'] != corpus_row]                      # drop MAT's corpus-average row
    for c in df.columns:
        if c != 'Filename':
            df[c] = pd.to_numeric(df[c], errors='coerce')
    return df


def load(globpat):
    """MAT statistics for every matching Statistics file, joined with the extra ST-based features."""
    files = glob.glob(os.path.join(HERE, globpat))
    if not files:
        return None
    parts = []
    for f in files:
        stats = read_stats(f)
        folder = os.path.dirname(os.path.dirname(os.path.dirname(f)))            # .../<corpus folder>
        st_dirs = glob.glob(os.path.join(folder, 'ST_*'))
        if st_dirs:
            extra = st_features(st_dirs[0])
            missing_st = set(stats['Filename']) - set(extra['Filename'])
            if missing_st:
                print(f'  warning: {len(missing_st)} texts in {folder} have no ST_ file')
            stats = stats.merge(extra, on='Filename', how='left')
        mf = mfte_tags.rates(folder)                         # communication verbs, place nouns, time adjectives
        missing_mf = set(stats['Filename']) - set(mf['Filename'])
        if missing_mf:
            print(f'  warning: {len(missing_mf)} texts in {folder} have no MFTE counts')
        stats = stats.merge(mf, on='Filename', how='left')
        # MAT's TTR counts the types in a text's first 400 tokens, so a text shorter than 400 tokens gets a
        # lower count purely from its length (validation T4: press releases under 400 tokens average 189
        # against 210). TTR is therefore only compared over texts with at least 400 tokens.
        stats.loc[stats['Tokens'] < 400, 'TTR'] = np.nan
        stats = stats.merge(lexdiv(folder), on='Filename', how='left')   # length-independent lexical diversity
        parts.append(stats)
    return pd.concat(parts, ignore_index=True)


def with_team(df, team):
    if df is not None:
        df['team'] = team
    return df


EARLIER = os.path.join(os.path.dirname(HERE), 'Anthropic corpus 2024-25')
corpora = {
    'Anthropic': pd.concat([with_team(d, t) for t in TEAMS if (d := load(f'txt/{t}/MAT_*/Statistics/Statistics_*.csv')) is not None],
                           ignore_index=True)
    if any(glob.glob(os.path.join(HERE, f'txt/{t}/MAT_*/Statistics/Statistics_*.csv')) for t in TEAMS) else None,
    'SPR': load('comparison/eurekalert/MAT_*/Statistics/Statistics_*.csv'),
    'MICUSP': load('comparison/micusp/MAT_*/Statistics/Statistics_*.csv'),
    # the research papers that 20 of the articles accompany (same file names as their articles)
    'Papers': load('comparison/papers/txt/MAT_*/Statistics/Statistics_*.csv'),
    # peer AI lab: Google DeepMind research-area blog posts, same year
    'DeepMind': load('comparison/deepmind/txt/MAT_*/Statistics/Statistics_*.csv'),
    # second peer AI lab: OpenAI research posts, same year (comparison/extract_openai.py)
    'OpenAI': load('comparison/openai/txt/MAT_*/Statistics/Statistics_*.csv'),
    # Anthropic's previous year (27 Nov 2024 - 26 Nov 2025), kept in its own folder
    'Anthropic 2024-25': load(os.path.join(EARLIER, 'txt', 'MAT_*', 'Statistics', 'Statistics_*.csv')),
}
if corpora['Anthropic 2024-25'] is not None:                      # team of each earlier-year article
    man = pd.read_csv(os.path.join(EARLIER, 'reference html', 'manifest.csv'))
    team_of = {f[:-5]: str(t).lower() for f, t in zip(man['file'].fillna(''), man['team'])}
    corpora['Anthropic 2024-25']['team'] = corpora['Anthropic 2024-25']['Filename'].map(team_of)
missing = [k for k, v in corpora.items() if v is None]
corpora = {k: v for k, v in corpora.items() if v is not None}
if len(corpora) < 2:
    raise SystemExit(f'Need MAT output for at least two corpora; missing: {missing}')

# combined features used by the chapter
for df in corpora.values():
    df['[PASS]+[BYPA]'] = df['[PASS]'] + df['[BYPA]']
    df['POMD+NEMD+PRMD'] = df['POMD'] + df['NEMD'] + df['PRMD']
measures = [c for c in next(iter(corpora.values())).columns if c not in ('Filename', 'Tokens', 'team')]
# Lexical diversity computed from the text files is not tagger output (2026-12-02, the author's decision): it is
# reported in all_features.csv and as a one-line check under each comparison, but it is not a key feature and is
# not counted. The lexical-diversity feature is MAT's own TTR (Biber 1988: different words in the first 400).
CHECK_ONLY = ['MATTR400', 'MATTR100', 'MTLD']
features = [c for c in measures if c not in CHECK_ONLY]      # tagger features (and counts from tagged text)


def pooled_sd(n1, s1, n2, s2, weighted=False):
    """Main analysis: the chapter's written formula and worked example (Methods > Statistical Analysis),
    sqrt((SD1^2 + SD2^2) / 2) - the same as lsr::cohensD(method = "unequal").
    weighted=True: lsr::cohensD's default "pooled" SD, sqrt(((n1-1)SD1^2 + (n2-1)SD2^2) / (n1+n2-2)). The
    chapter names the lsr package but not the method, so this is reported as a sensitivity check."""
    if weighted:
        return np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2))
    return np.sqrt((s1 ** 2 + s2 ** 2) / 2)


def cohens_d(ref, comp, weighted=False):
    ref, comp = ref.dropna(), comp.dropna()                    # TTR is missing for texts under 400 tokens
    pooled = pooled_sd(len(ref), ref.std(ddof=1), len(comp), comp.std(ddof=1), weighted)
    return (comp.mean() - ref.mean()) / pooled if pooled > 0 else np.nan


def cliffs_delta(ref, comp):
    """Non-parametric effect size: P(comparison text > reference text) - P(<), over all pairs of texts.
    |delta| >= 0.33 is conventionally 'medium', the counterpart of d = 0.5 (Romano et al. 2006)."""
    x, y = np.sort(ref.dropna().to_numpy(float)), comp.dropna().to_numpy(float)
    lo, hi = np.searchsorted(x, y, 'left'), np.searchsorted(x, y, 'right')
    return (lo.sum() - (len(x) - hi).sum()) / (len(x) * len(y))


pairs = [('MICUSP', 'SPR'), ('SPR', 'Anthropic'), ('MICUSP', 'Anthropic'),      # (reference, comparison)
         ('Papers', 'Anthropic'), ('MICUSP', 'Papers'), ('SPR', 'Papers'),
         ('DeepMind', 'Anthropic'), ('SPR', 'DeepMind'), ('MICUSP', 'DeepMind'),
         ('OpenAI', 'Anthropic'), ('SPR', 'OpenAI'), ('MICUSP', 'OpenAI'), ('DeepMind', 'OpenAI'),
         ('Anthropic 2024-25', 'Anthropic')]
pairs = [p for p in pairs if p[0] in corpora and p[1] in corpora]

# 95% confidence intervals for d: percentile bootstrap, 2,000 resamples. Bootstrap rather than the
# textbook formula, because the corpora differ greatly in size and the per-text rates are skewed.
# Anthropic's articles come from 7 teams, and articles from the same team resemble each other, so they are
# not independent: for Anthropic corpora the bootstrap resamples teams first, then articles within the
# chosen teams (a cluster bootstrap; validation T7). Other corpora resample texts.
BOOT, rng = 2000, np.random.default_rng(2022)


def resample(df):
    if 'team' in df.columns and df['team'].notna().all():
        groups = [g for _, g in df.groupby('team')]
        pick = [groups[i] for i in rng.integers(0, len(groups), len(groups))]
        return np.concatenate([g[measures].to_numpy(float)[rng.integers(0, len(g), len(g))] for g in pick])
    X = df[measures].to_numpy(float)
    return X[rng.integers(0, len(X), len(X))]


def boot_ci(ref_df, comp_df):
    ds = np.empty((BOOT, len(measures)))
    for b in range(BOOT):
        x, y = resample(ref_df), resample(comp_df)
        pooled = pooled_sd(None, np.nanstd(x, 0, ddof=1), None, np.nanstd(y, 0, ddof=1))
        with np.errstate(divide='ignore', invalid='ignore'):
            ds[b] = np.where(pooled > 0, (np.nanmean(y, 0) - np.nanmean(x, 0)) / pooled, np.nan)
    lo, hi = np.nanpercentile(ds, [2.5, 97.5], axis=0)
    return dict(zip(measures, lo)), dict(zip(measures, hi))


ci = {p: boot_ci(corpora[p[0]], corpora[p[1]]) for p in pairs}

# constructs measured more than once (counted once in the key-feature totals)
CONSTRUCT = {'TTR': 'lexical diversity', 'MATTR400': 'lexical diversity', 'MATTR100': 'lexical diversity',
             'MTLD': 'lexical diversity', 'NN': 'nouns', 'nn_all_st': 'nouns', 'nn_common': 'nouns',
             '[PASS]': 'passives', '[PASS]+[BYPA]': 'passives'}


def eff_n(df):
    """Per-feature effective sample size: n / design effect, design effect = 1 + (m - 1) x ICC(1), where m is the
    size-weighted mean team size and ICC(1) the one-way ANOVA intraclass correlation of the feature across teams.
    Corpora without teams: n."""
    n = len(df)
    if 'team' not in df.columns or df['team'].isna().any():
        return np.full(len(features), float(n))
    g = df.groupby('team'); sizes = g.size().to_numpy(float); k = len(sizes)
    m = (sizes ** 2).sum() / n
    k0 = (n - (sizes ** 2).sum() / n) / (k - 1)
    out = []
    for f in features:
        x = df[f].astype(float)
        msb = (sizes * (g[f].mean() - x.mean()) ** 2).sum() / (k - 1)
        msw = ((x - g[f].transform('mean')) ** 2).sum() / (n - k)
        icc = max(0.0, (msb - msw) / (msb + (k0 - 1) * msw)) if msb + (k0 - 1) * msw > 0 else 0.0
        out.append(n / (1 + (m - 1) * icc))
    return np.array(out)
rows = []
for f in measures:
    r = {'feature': f}
    # values are kept unrounded (since 2026-12-02): every key/robust decision is made on exact values, and
    # rounding happens only where numbers are printed
    for name, df in corpora.items():
        r[f'{name} mean'] = df[f].mean()
        r[f'{name} sd'] = df[f].std(ddof=1)
    for ref, comp in pairs:
        r[f'd {comp} vs {ref}'] = cohens_d(corpora[ref][f], corpora[comp][f])
        r[f'd {comp} vs {ref} CI low (own bootstrap)'] = ci[(ref, comp)][0][f]
        r[f'd {comp} vs {ref} CI high (own bootstrap)'] = ci[(ref, comp)][1][f]
        r[f'd {comp} vs {ref} (size-weighted SD)'] = cohens_d(corpora[ref][f], corpora[comp][f], True)
        r[f'delta {comp} vs {ref}'] = cliffs_delta(corpora[ref][f], corpora[comp][f])
    rows.append(r)
allf = pd.DataFrame(rows)

# Main 95% intervals from R (check E, approved 2026-12-02; effect_sizes.R): boot percentile intervals for
# comparisons without research teams, clubSandwich (CR2, Satterthwaite) for comparisons with an Anthropic corpus.
# This script's own bootstrap is kept beside them ("own bootstrap") as a sensitivity check. Where clubSandwich
# failed for a feature, the own (team) bootstrap is used and the method column says so.
ES = os.path.join(OUT, 'effect_sizes_R.csv')
if not os.path.exists(ES):
    raise SystemExit('effect_sizes_R.csv is missing: run export_per_text.py and Rscript effect_sizes.R first')
es = pd.read_csv(ES)
for ref, comp in pairs:
    lab = f'{comp} vs {ref}'; col = f'd {lab}'
    sub = es[es['comparison'] == lab].set_index('feature')
    if sub.empty:
        raise SystemExit(f'effect_sizes_R.csv has no rows for {lab}: rerun Rscript effect_sizes.R')
    rd = allf['feature'].map(sub['d'])
    gap = (rd - allf[col]).abs().max()
    if gap > 1e-6:                                    # R and Python must compute the same d from the same data
        raise SystemExit(f'{lab}: R and Python d differ by {gap:.2g}; effect_sizes_R.csv is out of date')
    lo, hi, method = allf['feature'].map(sub['lo']), allf['feature'].map(sub['hi']), allf['feature'].map(sub['method'])
    fallback = lo.isna() & allf[col].notna()
    allf[col + ' CI low'] = lo.where(~fallback, allf[col + ' CI low (own bootstrap)'])
    allf[col + ' CI high'] = hi.where(~fallback, allf[col + ' CI high (own bootstrap)'])
    allf[col + ' CI method'] = method.where(~fallback, 'own team bootstrap (R failed)')
os.makedirs(OUT, exist_ok=True)
allf.to_csv(os.path.join(OUT, 'all_features.csv'), index=False, encoding='utf-8-sig')


def robust_mark(d, lo, hi, dl):
    return abs(d) > KEY and (lo > KEY or hi < -KEY) and abs(dl) >= 0.33 and np.sign(dl) == np.sign(d)


# check E report: which marks change between the team bootstrap and clubSandwich (comparisons with Anthropic)
E = ['Check E (prespecified checks.md E, approved 2026-12-02 before these results were read): main intervals for',
     'comparisons with an Anthropic corpus are clubSandwich (CR2, Satterthwaite); the team bootstrap is the',
     'sensitivity check. Key tagger features only; * = robust (interval beyond 0.5 and |delta| >= 0.33).', '']
for ref, comp in pairs:
    if 'Anthropic' not in (ref, comp) and 'Anthropic 2024-25' not in (ref, comp):
        continue
    col = f'd {comp} vs {ref}'
    k = allf[(allf[col].abs() > KEY) & allf['feature'].isin(features)]
    rb = [robust_mark(r[col], r[col + ' CI low (own bootstrap)'], r[col + ' CI high (own bootstrap)'], r[f'delta {comp} vs {ref}'])
          for _, r in k.iterrows()]
    rc = [robust_mark(r[col], r[col + ' CI low'], r[col + ' CI high'], r[f'delta {comp} vs {ref}']) for _, r in k.iterrows()]
    width = ((k[col + ' CI high'] - k[col + ' CI low']) / (k[col + ' CI high (own bootstrap)'] - k[col + ' CI low (own bootstrap)'])).median()
    E.append(f'{comp} vs {ref}: {len(k)} key features; robust with team bootstrap {sum(rb)}, with clubSandwich {sum(rc)}; '
             f'clubSandwich intervals {width:.2f} times as wide (median)')
    for (_, r), b, c in zip(k.iterrows(), rb, rc):
        if b != c:
            E.append(f'    {r["feature"]:16} d {r[col]:+.2f}  team bootstrap [{r[col + " CI low (own bootstrap)"]:+.2f}, '
                     f'{r[col + " CI high (own bootstrap)"]:+.2f}] {"*" if b else "~"} -> clubSandwich [{r[col + " CI low"]:+.2f}, '
                     f'{r[col + " CI high"]:+.2f}] {"*" if c else "~"}')
    failed = allf.loc[allf['feature'].isin(features) & (allf[col + ' CI method'] != 'clubSandwich CR2') & allf[col].notna(), 'feature']
    if len(failed):
        E.append('    clubSandwich failed, team bootstrap kept: ' + ', '.join(failed))
open(os.path.join(OUT, 'check_E.txt'), 'w', encoding='utf-8').write('\n'.join(E) + '\n')

# key features of each comparison
with open(os.path.join(OUT, 'key_features.txt'), 'w', encoding='utf-8') as fh:
    fh.write(f'Corpora: ' + ', '.join(f'{k} ({len(v)} texts)' for k, v in corpora.items()) + '\n')
    fh.write(f'Key features: |d| > {KEY}. Positive d = more frequent in the first-named corpus.\n')
    fh.write(f'[95% CI] = from R (effect_sizes.R; check E): for comparisons with an Anthropic corpus, a cluster-robust '
             f'interval with the CR2 correction for few clusters (clubSandwich; 7 teams); otherwise a percentile bootstrap '
             f'(boot, 2,000 resamples). The team bootstrap is kept as a sensitivity check (check_E.txt, all_features.csv).\n'
             f'All decisions are made on unrounded values; numbers are rounded only for printing.\n'
             f'"*" = robust: the whole interval is beyond {KEY} and |Cliff\'s delta| >= 0.33 in the same direction; '
             f'"~" = key (|d| > {KEY}) but not robust. The same marks are used in draft themes.md.\n'
             f'delta = Cliff\'s delta (non-parametric); "(weak)" = |delta| < 0.33, i.e. the d depends on skew or '
             f'outliers. TTR (MAT: different words in the first 400) is compared over texts of 400+ tokens only.\n'
             f'Lexical diversity computed from the text files (MATTR400, MATTR100, MTLD) is not tagger output: it is not a '
             f'key feature and not counted, and is shown as a one-line check under each comparison.\n'
             f'Counts: "constructs" counts each construct once (nouns: NN, nn_all_st, nn_common; passives: [PASS], '
             f'[PASS]+[BYPA]).\n'
             f'Chance: expected number of features passing |d| > {KEY} if no feature truly differed, with each corpus\'s '
             f'size reduced by its team clustering (design effect 1 + (m - 1) x ICC per feature, Anthropic corpora only). '
             f'Correlated features do not change this expected number, only its spread.\n')
    for ref, comp in pairs:
        col = f'd {comp} vs {ref}'
        k = allf[(allf[col].abs() > KEY) & allf['feature'].isin(features)].sort_values(col, ascending=False)
        n_ref, n_comp = len(corpora[ref]), len(corpora[comp])
        se2 = (1 / eff_n(corpora[ref])) + (1 / eff_n(corpora[comp]))
        chance = float((2 * (1 - __import__('scipy.stats', fromlist=['norm']).norm.cdf(KEY / np.sqrt(se2)))).sum())
        naive = len(features) * 2 * (1 - __import__('scipy.stats', fromlist=['norm']).norm.cdf(KEY / np.sqrt(1 / n_ref + 1 / n_comp)))
        n_con = len({CONSTRUCT.get(f, f) for f in k['feature']})
        fh.write(f'\n=== {comp} vs {ref}: {len(k)} key features, {n_con} constructs  (n = {n_comp} vs {n_ref}; about '
                 f'{chance:.1f} would pass |d| > {KEY} by chance with team clustering, {naive:.1f} without) ===\n')
        st_feats = {'nn_proper', 'nn_common', 'all_def_art', 'vb_comm', 'jj_time', 'nn_place', 'nn_all_st'}
        for _, r in k.iterrows():
            unit = ('per 1,000 words' if r['feature'] in st_feats else 'letters' if r['feature'] == 'AWL' else
                    'types in first 400 tokens' if r['feature'] == 'TTR' else
                    '% of words unique, window mean' if r['feature'].startswith('MATTR') else
                    'mean words per segment' if r['feature'] == 'MTLD' else 'per 100 tokens')
            lo, hi = r[col + ' CI low'], r[col + ' CI high']
            dl = r[f'delta {comp} vs {ref}']
            sure = '*' if robust_mark(r[col], lo, hi, dl) else '~'
            weak = ' (weak)' if abs(dl) < 0.33 or np.sign(dl) != np.sign(r[col]) else ''
            fh.write(f'  {r["feature"]:16} d = {r[col]:+.2f} [{lo:+.2f}, {hi:+.2f}] {sure}  delta {dl:+.2f}{weak:7}  '
                     f'({comp} {r[f"{comp} mean"]:.2f} vs {ref} {r[f"{ref} mean"]:.2f} {unit})\n')
        chk = allf.set_index('feature').loc[CHECK_ONLY]
        fh.write('  check, not tagger output (length-independent lexical diversity): '
                 + '; '.join(f'{f} {chk.loc[f, col]:+.2f} [{chk.loc[f, col + " CI low"]:+.2f}, {chk.loc[f, col + " CI high"]:+.2f}]'
                             for f in CHECK_ONLY) + '\n')

# the chapter's 22 features: replication check and where Anthropic sits between the two registers
th = []
for tag, their_d, mat, quality, note in THEIRS:
    r = {'their feature': tag, 'their d (SPR vs MICUSP)': their_d, 'MAT feature': mat or '', 'match': quality, 'note': note}
    if mat and mat in allf['feature'].values:
        a = allf.set_index('feature').loc[mat]
        for src, dst in [('d SPR vs MICUSP', 'MAT d (SPR vs MICUSP)'), ('d Anthropic vs SPR', 'd Anthropic vs SPR'),
                         ('d Anthropic vs MICUSP', 'd Anthropic vs MICUSP'), ('d Anthropic vs Papers', 'd Anthropic vs Papers'),
                         ('d Papers vs MICUSP', 'd Papers vs MICUSP')]:
            if src in a:
                r[dst] = a[src]
                r[dst + ' 95% CI'] = f'[{a[src + " CI low"]:+.2f}, {a[src + " CI high"]:+.2f}]'
                r[dst + ' (size-weighted SD)'] = a[src + ' (size-weighted SD)']
        if {'Anthropic', 'SPR', 'MICUSP'} <= set(corpora):
            ms, mm, ma = a['SPR mean'], a['MICUSP mean'], a['Anthropic mean']
            # 0 = at the student-report mean, 1 = at the press-release mean. Only meaningful when the two
            # registers really differ here, so it is left blank when the replication d is under 0.3.
            rep = r.get('MAT d (SPR vs MICUSP)', np.nan)
            r['Anthropic position (0 = MICUSP, 1 = SPR)'] = round((ma - mm) / (ms - mm), 2) if abs(rep) >= 0.3 else np.nan
            # plain-language reading from the two effect sizes (|d| <= 0.2 counts as "no real difference")
            ds, dm = r['d Anthropic vs SPR'], r['d Anthropic vs MICUSP']
            if abs(rep) < 0.3:
                where = 'SPR and MICUSP do not differ (MAT)'
            elif abs(ds) <= 0.2 and abs(dm) <= 0.2:
                where = 'like both'
            elif abs(ds) <= 0.2:
                where = 'like SPR'
            elif abs(dm) <= 0.2:
                where = 'like MICUSP'
            elif np.sign(ds) != np.sign(dm):
                where = 'between, nearer SPR' if abs(ds) < abs(dm) else 'between, nearer MICUSP'
            else:
                where = ('beyond SPR' if abs(ds) < abs(dm) else 'beyond MICUSP') + (' (higher)' if ds > 0 else ' (lower)')
            r['Anthropic reading'] = where
    th.append(r)
theirs = pd.DataFrame(th)
theirs.to_csv(os.path.join(OUT, 'chapter_features.csv'), index=False, encoding='utf-8-sig')

# plot: chapter's d vs MAT's d (replication), and Anthropic's d against each register
mapped = theirs[theirs['MAT feature'] != ''].copy()
cols = [c for c in ['their d (SPR vs MICUSP)', 'MAT d (SPR vs MICUSP)', 'd Anthropic vs MICUSP', 'd Anthropic vs SPR'] if c in mapped]
fig, ax = plt.subplots(figsize=(9, 0.42 * len(mapped) + 1.5))
y = np.arange(len(mapped))[::-1]
style = {'their d (SPR vs MICUSP)': ('Chapter: SPR vs MICUSP (Biber Tagger)', '#999999', 'o'),
         'MAT d (SPR vs MICUSP)': ('Replication: SPR vs MICUSP (MAT)', '#000000', 'x'),
         'd Anthropic vs MICUSP': ('Anthropic vs MICUSP (MAT)', '#0072b2', 's'),
         'd Anthropic vs SPR': ('Anthropic vs SPR (MAT)', '#d55e00', 'D')}
ci_src = {'MAT d (SPR vs MICUSP)': 'd SPR vs MICUSP', 'd Anthropic vs MICUSP': 'd Anthropic vs MICUSP',
          'd Anthropic vs SPR': 'd Anthropic vs SPR'}
offset = {'their d (SPR vs MICUSP)': 0.21, 'MAT d (SPR vs MICUSP)': 0.07, 'd Anthropic vs MICUSP': -0.07, 'd Anthropic vs SPR': -0.21}
af = allf.set_index('feature')
for c in cols:
    lab, colr, mk = style[c]
    yy = y + offset[c]
    x = mapped[c].astype(float).to_numpy()
    if c in ci_src:   # 95% bootstrap confidence interval as a horizontal bar
        lo = af.loc[mapped['MAT feature'], ci_src[c] + ' CI low'].to_numpy()
        hi = af.loc[mapped['MAT feature'], ci_src[c] + ' CI high'].to_numpy()
        ax.errorbar(x, yy, xerr=[x - lo, hi - x], fmt='none', ecolor=colr, elinewidth=1, capsize=2, zorder=2)
    ax.scatter(x, yy, label=lab, color=colr, marker=mk, s=30, zorder=3)
ax.set_yticks(y, [f'{t}  ({m})' for t, m in zip(mapped['their feature'], mapped['MAT feature'])], fontsize=8)
ax.axvline(0, color='#888', lw=0.8)
for v in (-KEY, KEY):
    ax.axvline(v, color='#bbb', lw=0.8, ls='--')
ax.set_xlabel("Cohen's d (positive = more frequent in the first-named corpus); bars = 95% bootstrap CI")
ax.legend(fontsize=8, loc='upper center', bbox_to_anchor=(0.5, -0.06), ncol=2, frameon=False)
ax.set_title("Batchelor & Smith's key features: chapter, MAT replication, and the Anthropic corpus", fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'chapter_features.png'), dpi=130)

# paired comparison: each article against the research paper it accompanies (same research, same authors'
# organisation, different audience). Positive = more frequent in the article. Reported per feature:
#   mean difference, d_av (difference / average of the two SDs - comparable with the corpus-level d),
#   d_z (difference / SD of the differences - the paired effect size), a 95% bootstrap CI for d_av over
#   pairs, and in how many pairs the article has the higher rate.
if {'Anthropic', 'Papers'} <= set(corpora):
    A = corpora['Anthropic'].set_index('Filename')
    P = corpora['Papers'].set_index('Filename')
    common = sorted(set(A.index) & set(P.index))
    A, P = A.loc[common, features].astype(float), P.loc[common, features].astype(float)
    diff = A - P
    sd_av = np.sqrt((A.std(ddof=1) ** 2 + P.std(ddof=1) ** 2) / 2)
    boots = np.empty((BOOT, len(features)))
    Av, Pv = A.to_numpy(), P.to_numpy()
    for b in range(BOOT):
        idx = rng.integers(0, len(common), len(common))
        a, p = Av[idx], Pv[idx]
        with np.errstate(divide='ignore', invalid='ignore'):
            boots[b] = (a - p).mean(0) / np.sqrt((a.std(0, ddof=1) ** 2 + p.std(0, ddof=1) ** 2) / 2)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5], axis=0)
    paired = pd.DataFrame({'feature': features, 'article mean': A.mean().round(3).values, 'paper mean': P.mean().round(3).values,
                           'mean difference': diff.mean().round(3).values,
                           'd_av': (diff.mean() / sd_av).round(2).values, 'd_av CI low': np.round(lo, 2), 'd_av CI high': np.round(hi, 2),
                           'd_z': (diff.mean() / diff.std(ddof=1)).round(2).values,
                           'pairs article higher': (diff > 0).sum().values, 'pairs': len(common)})
    paired.to_csv(os.path.join(OUT, 'paired_article_vs_paper.csv'), index=False, encoding='utf-8-sig')
    with open(os.path.join(OUT, 'key_features.txt'), 'a', encoding='utf-8') as fh:
        k = paired[paired['d_av'].abs() > KEY].sort_values('d_av', ascending=False)
        fh.write(f'\n=== Paired: each article vs its own paper ({len(common)} pairs): {len(k)} key features (|d_av| > {KEY}) ===\n')
        fh.write('    d_av [95% CI over pairs]  d_z  pairs where the article is higher\n')
        for _, r in k.iterrows():
            sure = '*' if (r['d_av CI low'] > KEY or r['d_av CI high'] < -KEY) else '?'
            fh.write(f'  {r["feature"]:16} d_av = {r["d_av"]:+.2f} [{r["d_av CI low"]:+.2f}, {r["d_av CI high"]:+.2f}] {sure}'
                     f'  d_z = {r["d_z"]:+.2f}  {r["pairs article higher"]}/{r["pairs"]}'
                     f'  (article {r["article mean"]:.2f} vs paper {r["paper mean"]:.2f})\n')
    print(f'Paired analysis: {len(common)} article-paper pairs')

print('Corpora:', ', '.join(f'{k} {len(v)} texts' for k, v in corpora.items()), '| missing:', ', '.join(missing) or 'none')
print(theirs.to_string(index=False))
