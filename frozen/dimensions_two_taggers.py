"""Biber's (1988) dimensions with both taggers: are the dimension results the same when MFTE's counts replace MAT's?

MAT scores a dimension as a sum of z-scores: z = (rate - Biber's 1988 mean) / Biber's SD for each feature, added
(+) or subtracted (-) as the feature loads on the dimension (MAT 1.3.3 keeps only features with a Biber mean
above 1). Both parts are recovered exactly from MAT's own output, so nothing is assumed:
  - the formula: each MAT Dimension score regressed on the text's z-scores gives weights of exactly +1, -1 or 0
  - Biber's mean and SD for each feature: MAT's z-score regressed on MAT's rate (an exact linear fit)
MFTE's rates (per 100 words, the unit of MAT's rates) are then standardised with the same means and SDs.

Three versions of each dimension, for every text:
  MAT                the published score (dimensions.py)
  shared: MAT, MFTE  only the features both taggers count, from each tagger - the difference is the tagger alone
  combined           MFTE's count wherever MFTE has the feature, MAT's for the rest ("both tags")
A pairing is used only if the two taggers' per-text rates correlate at r >= 0.70 over all texts (listed below).
Writes key feature results/dimensions_two_taggers.txt and .csv.   Run: python dimensions_two_taggers.py
"""
import csv, glob, os, re
import numpy as np
import pandas as pd
import mfte_tags

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
EARLIER = os.path.join(os.path.dirname(HERE), 'Anthropic corpus 2024-25')
LABELS = {1: 'Involved vs informational', 2: 'Narrative', 3: 'Explicit reference', 4: 'Overt persuasion',
          5: 'Abstract information', 6: 'On-line elaboration'}
R_MIN, BOOT, rng = 0.70, 1000, np.random.default_rng(2022)
# MAT feature -> MFTE feature(s) (summed) that count the same thing; NOMZ_all = Biber's suffix rule on MFTE's nouns
PAIR = {'AMP': ['AMP'], 'AWL': ['AWL'], 'CAUS': ['CUZ'], 'CONC': ['CONC'], 'COND': ['COND'], 'DEMO': ['DEMO'],
        'DPAR': ['DMA'], 'DWNT': ['DWNT'], 'EMPH': ['EMPH'], 'EX': ['EX'], 'FPP1': ['PP1all'], 'HDG': ['HDG'],
        'INPR': ['QUPR'], 'JJ': ['JJAT'], 'NEMD': ['MDNE'], 'NN': ['NN'], 'NOMZ': ['NOMZ_all'], 'PIN': ['IN'],
        'PIT': ['PIT'], 'PLACE': ['PLACE'], 'POMD': ['MDCA', 'MDCO', 'MDMM'], 'PRED': ['JJPR'], 'PRMD': ['MDWO', 'MDWS'],
        'RB': ['RB'], 'SPP2': ['PP2'], 'TIME': ['TIME'], 'TPP3': ['PP3all'], 'VBD': ['VBD'],
        'VPRT': ['VPRT'], 'XX0': ['XX0'], '[BEMA]': ['BEMA'], '[CONT]': ['CONT'], '[PASS]': ['PASS'], '[PEAS]': ['PEAS'],
        '[SPAU]': ['SPLIT'], '[STPR]': ['STPR'], '[THATD]': ['THATD'], '[WHCL]': ['WHSC'], '[WHQU]': ['WHQU']}
SUFFIX = re.compile(r'^[A-Za-z-]{5,}(tions?|ments?|ness|nesses|ity|ities)$', re.I)


def read(path, kind):
    if kind == 'Statistics':
        rows = list(csv.reader(open(path, encoding='utf-8-sig')))
        head = [h for h in rows[0] if h]
        df = pd.DataFrame([{h: (r[i] if i < len(r) else '') for i, h in enumerate(head)} for r in rows[1:] if r and r[0]])
    else:
        df = pd.read_csv(path)
    df = df[df['Filename'] != os.path.basename(path)[len(kind) + 1:-4]].set_index('Filename')
    return df


SRC = {'Anthropic': ([f'txt/{t}/MAT_*/Statistics/' for t in TEAMS], 'anthropic'),
       'SPR': (['comparison/eurekalert/MAT_*/Statistics/'], 'spr'), 'MICUSP': (['comparison/micusp/MAT_*/Statistics/'], 'micusp'),
       'Papers': (['comparison/papers/txt/MAT_*/Statistics/'], 'papers'), 'DeepMind': (['comparison/deepmind/txt/MAT_*/Statistics/'], 'deepmind'),
       'OpenAI': (['comparison/openai/txt/MAT_*/Statistics/'], 'openai'),
       'Anthropic 2024-25': ([os.path.join(EARLIER, 'txt', 'MAT_*', 'Statistics') + os.sep], 'anthropic_2024_25')}
data = {}
for corpus, (globs, mname) in SRC.items():
    parts = {k: [] for k in ('Statistics', 'Zscores', 'Dimensions')}
    team = {}
    for g in globs:
        for d in glob.glob(os.path.join(HERE, g) if not os.path.isabs(g) else g):
            for k in parts:
                for f in glob.glob(os.path.join(d, f'{k}_*.csv')):
                    df = read(f, k); parts[k].append(df)
                    if corpus == 'Anthropic':
                        team.update({i: f.replace('\\', '/').split('/txt/')[1].split('/')[0] for i in df.index})
    if not all(parts.values()):                                 # no MAT output yet for this corpus (e.g. OpenAI)
        continue
    S, Z, D = (pd.concat(parts[k]) for k in ('Statistics', 'Zscores', 'Dimensions'))
    M = pd.read_csv(os.path.join(mfte_tags.OUTPUT, mname, 'Statistics', 'counts_word-based_normed.csv'))
    M['Filename'] = M['Filename'].astype(str).str.replace(r'\.txt$', '', regex=True)
    M = M.set_index('Filename').reindex(Z.index).fillna(0)
    nw = mfte_tags.words(mname)                                  # nominalisations by Biber's rule on MFTE's nouns
    nz = {t: 100 * sum(1 for w, tags in toks if 'NN' in tags and SUFFIX.match(w)) / (nw[t] or 1)
          for t, toks in mfte_tags.tagged_texts(mname)}
    M['NOMZ_all'] = [nz.get(t, 0) for t in M.index]
    if corpus == 'Anthropic 2024-25':
        man = pd.read_csv(os.path.join(EARLIER, 'reference html', 'manifest.csv'))
        team = {f[:-5]: str(t).lower() for f, t in zip(man['file'].fillna(''), man['team'])}
    data[corpus] = {'S': S.apply(pd.to_numeric, errors='coerce'), 'Z': Z.apply(pd.to_numeric, errors='coerce'),
                    'D': D, 'M': M, 'team': pd.Series(team).reindex(Z.index) if team else None}

feats = [c for c in data['MICUSP']['Z'].columns if c not in ('Underused_variables', 'Overused_variables') and not c.startswith('Unnamed')]
allZ = pd.concat([v['Z'][feats] for v in data.values()]).fillna(0)
allS = pd.concat([v['S'] for v in data.values()])
allD = pd.concat([v['D'] for v in data.values()])
allM = pd.concat([v['M'] for v in data.values()])
# MFTE's TTR is not paired with MAT's (removed 2026-12-02): long texts were tagged by MFTE in parts
# (proposals/mfte/split_and_aggregate.py), so its TTR is an average over the parts, not the first 400 words of
# the text. MAT's TTR is used in every version of Dimension 1. (MFTE's TTR is a proportion; MAT's a count.)
if 'TTR' in allM.columns and allM['TTR'].median() < 1:
    for v in data.values():
        v['M']['TTR'] = v['M']['TTR'] * 400
    allM['TTR'] = allM['TTR'] * 400

L = []; w = L.append
w(__doc__.split('Writes key')[0].rstrip())
# 1. the formula
weights = {}
for k in range(1, 7):
    y = pd.to_numeric(allD[f'Dimension{k}'], errors='coerce').to_numpy()
    coef, *_ = np.linalg.lstsq(allZ.to_numpy(), y, rcond=None)
    weights[k] = {feats[j]: int(round(coef[j])) for j in range(len(feats)) if abs(coef[j]) > 0.5}
    assert np.abs(allZ.to_numpy() @ coef - y).max() < 0.01, f'Dimension {k}: MAT formula not recovered'
# 2. Biber's norms and 3. the pairings
norm, valid = {}, {}
w(f'\n1. FEATURE PAIRINGS (per-text r between MAT\'s and MFTE\'s rates, {len(allZ)} texts; used if r >= {R_MIN})')
for f in sorted({x for wt in weights.values() for x in wt}):
    x = allS[f].reindex(allZ.index).to_numpy(); z = allZ[f].to_numpy(); ok = ~np.isnan(x)
    a, b = np.polyfit(x[ok], z[ok], 1); norm[f] = (-b / a, 1 / a)
    dims = ', '.join(str(k) for k in weights if f in weights[k])
    if f in PAIR:
        m = allM[PAIR[f]].sum(axis=1).reindex(allZ.index).to_numpy()
        r = np.corrcoef(x[ok], m[ok])[0, 1]; valid[f] = r >= R_MIN
        w(f'  D{dims:4} {f:9} <-> {"+".join(PAIR[f]):16} r = {r:.2f}  means {np.nanmean(x):6.2f} vs {np.nanmean(m):6.2f}'
          + ('' if valid[f] else '   NOT USED'))
    else:
        w(f'  D{dims:4} {f:9}     (no MFTE equivalent: MAT only)')


def scores(v, k):
    """Per-text: MAT published score, shared-feature score from MAT and from MFTE, combined score."""
    wt = weights[k]
    shared = [f for f in wt if valid.get(f)]
    zM = {f: (v['M'][PAIR[f]].sum(axis=1) - norm[f][0]) / norm[f][1] for f in shared}
    mat = pd.to_numeric(v['D'][f'Dimension{k}'], errors='coerce')
    s_mat = sum(wt[f] * v['Z'][f] for f in shared) if shared else mat * 0
    s_mfte = sum(wt[f] * zM[f] for f in shared) if shared else mat * 0
    return pd.DataFrame({'MAT': mat, 'shared MAT': s_mat, 'shared MFTE': s_mfte, 'combined': mat - s_mat + s_mfte})


def d(r, c):
    r, c = np.asarray(r, float), np.asarray(c, float)
    return (np.nanmean(c) - np.nanmean(r)) / np.sqrt((np.nanvar(r, ddof=1) + np.nanvar(c, ddof=1)) / 2)


def idx(v, n):
    t = v['team']
    if t is not None and t.notna().all():
        groups = [np.flatnonzero(t.values == g) for g in t.unique()]
        return np.concatenate([rng.choice(groups[g], len(groups[g])) for g in rng.integers(0, len(groups), len(groups))])
    return rng.integers(0, n, n)


PAIRS = [('MICUSP', 'SPR'), ('SPR', 'Anthropic'), ('MICUSP', 'Anthropic'), ('DeepMind', 'Anthropic'), ('Papers', 'Anthropic'),
         ('Anthropic 2024-25', 'Anthropic'), ('OpenAI', 'Anthropic'), ('SPR', 'OpenAI')]
PAIRS = [p for p in PAIRS if p[0] in data and p[1] in data]
rows = []
for k in range(1, 7):
    wt = weights[k]; shared = [f for f in wt if valid.get(f)]
    w(f'\n2.{k} DIMENSION {k}: {LABELS[k]}')
    w('   features: ' + ', '.join(f'{"+" if s > 0 else "-"}{f}' + ('' if f in shared else '*') for f, s in wt.items())
      + f'   (* = MAT only; MFTE has {len(shared)} of {len(wt)})')
    sc = {c: scores(data[c], k) for c in data}
    w('   means (MAT | combined): ' + ', '.join(f'{c} {sc[c]["MAT"].mean():+.1f} | {sc[c]["combined"].mean():+.1f}' for c in data))
    w(f'   {"comparison":32} {"MAT":>6} {"shared:MAT":>11} {"shared:MFTE":>12} {"combined [95% CI]":>26}')
    for ref, comp in PAIRS:
        vals = {c: d(sc[ref][c], sc[comp][c]) for c in ['MAT', 'shared MAT', 'shared MFTE', 'combined']}
        R, C = data[ref], data[comp]; a, b = sc[ref]['combined'].to_numpy(), sc[comp]['combined'].to_numpy()
        boots = [d(a[idx(R, len(a))], b[idx(C, len(b))]) for _ in range(BOOT)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        w(f'   {comp + " vs " + ref:32} {vals["MAT"]:+6.2f} {vals["shared MAT"]:+11.2f} {vals["shared MFTE"]:+12.2f} '
          f'{vals["combined"]:+12.2f} [{lo:+.2f}, {hi:+.2f}]' + ('' if len(shared) >= len(wt) / 2 else '   (MFTE has under half the features)'))
        rows.append({'dimension': k, 'comparison': f'{comp} vs {ref}', 'features': len(wt), 'MFTE has': len(shared),
                     **{f'd {c}': v for c, v in vals.items()}, 'combined CI low': lo, 'combined CI high': hi})
w('\n3. WHAT DRIVES EACH DIFFERENCE: contribution of each feature = its sign x (Anthropic mean z - comparison mean z);')
w('   the contributions add up to the difference in mean dimension score. MAT | MFTE (MFTE only where it has the feature)')
for k in range(1, 7):
    wt = weights[k]
    for ref in [r for r in ['SPR', 'MICUSP', 'DeepMind', 'OpenAI'] if r in data]:
        a, r = data['Anthropic'], data[ref]
        con = []
        for f, s in wt.items():
            cm = s * (a['Z'][f].mean() - r['Z'][f].mean())
            cf = (s * ((a['M'][PAIR[f]].sum(axis=1).mean() - r['M'][PAIR[f]].sum(axis=1).mean()) / norm[f][1])
                  if valid.get(f) else np.nan)
            con.append((f, cm, cf))
        con.sort(key=lambda x: -abs(x[1]))
        total = sum(c[1] for c in con)
        w(f'   D{k} Anthropic vs {ref} (mean difference {total:+.1f}): ' + '; '.join(
            f'{f} {cm:+.1f}' + (f' | {cf:+.1f}' if not np.isnan(cf) else '') for f, cm, cf in con if abs(cm) >= 0.3))
w('\nReading: "shared: MAT" and "shared: MFTE" use the same features, so their difference is the tagger; "combined"')
w('against "MAT" is the published score with MFTE substituted wherever it can be. Where MFTE has under half a')
w("dimension's features, the combined score is still mostly MAT's.")
pd.DataFrame(rows).to_csv(os.path.join(OUT, 'dimensions_two_taggers.csv'), index=False, encoding='utf-8-sig')
# per-article scores for the Anthropic articles (MAT and combined), e.g. to relate to reader engagement
per = pd.concat({f'D{k}': scores(data['Anthropic'], k)[['MAT', 'combined']] for k in range(1, 7)}, axis=1)
per.columns = [f'{d} {v}' for d, v in per.columns]
per.insert(0, 'team', data['Anthropic']['team'])
per.to_csv(os.path.join(OUT, 'dimensions_anthropic_articles.csv'), encoding='utf-8-sig', index_label='article')
open(os.path.join(OUT, 'dimensions_two_taggers.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
