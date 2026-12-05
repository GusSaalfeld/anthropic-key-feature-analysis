"""Check D (key feature results/prespecified checks.md D, rule written before extraction): do the results depend on
this study's own extraction? The three AI-lab corpora re-extracted with Trafilatura (comparison/extract_trafilatura.py)
and tagged with MAT (same settings), compared with the current results.

Uses key_features.py's own loading code and the chapter's d (unweighted pooled SD). MFTE-only theme features
(e.g. lexical density, imperatives, the verb measures) are tested with MFTE run on the Trafilatura texts too
(proposals/mfte/run_trafilatura.sh); they have no intervals here, so the test for them is: still key, same direction.
Reading rule (fixed before extraction):
  - independent of extraction if every robust (*) theme feature against the press releases or the student reports
    stays key in the same direction, and the three "distinct from both peer labs (secure)" features stay key
    against both labs in the same direction;
  - borderline (~) features that cross the cut-off are listed as sensitive to extraction;
  - a robust theme feature that falls below 0.5 or changes direction is dependent on extraction.
Output: key feature results/trafilatura_check.txt and .csv
"""
import glob, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
cwd = os.getcwd(); os.chdir(HERE)
src = open('key_features.py', encoding='utf-8').read()
ns = {'__file__': os.path.join(HERE, 'key_features.py')}
exec(src[:src.index('def pooled_sd(')], ns)                       # current corpora, loader, feature list
tt = open('theme_tables.py', encoding='utf-8').read()
tns = {}
exec(tt[tt.index('THEMES = ['):tt.index('def mat_cell')], tns)

# MFTE was run on the Trafilatura texts too (proposals/mfte/run_trafilatura.sh -> output/traf_<lab>); mfte_tags
# maps comparison/trafilatura/<lab> to that output by its whole path.
ps = open('prespecified_checks.py', encoding='utf-8').read()
pns = {'__file__': os.path.join(HERE, 'prespecified_checks.py')}
exec(ps[:ps.index("TXT = os.path.join(HERE, 'txt')")], pns)            # MFTE feature tables (prespecified_checks.prep)
J = os.path.join
TEAMS = pns['TEAMS']
MF = {'Anthropic': pns['prep']('anthropic', [J(HERE, 'txt', t) for t in TEAMS]),
      'SPR': pns['prep']('spr', [J(HERE, 'comparison', 'eurekalert')]),
      'MICUSP': pns['prep']('micusp', [J(HERE, 'comparison', 'micusp')]),
      'DeepMind': pns['prep']('deepmind', [J(HERE, 'comparison', 'deepmind', 'txt')]),
      'OpenAI': pns['prep']('openai', [J(HERE, 'comparison', 'openai', 'txt')])}
MFT = {lab: pns['prep']('traf_' + lab.lower(), [J(HERE, 'comparison', 'trafilatura', lab.lower())])
       for lab in ('Anthropic', 'DeepMind', 'OpenAI')}
for k, v in {**MF, **{'T ' + k: v for k, v in MFT.items()}}.items():
    if v is None:
        raise SystemExit(f'no MFTE output for {k}')

cur = ns['corpora']
T = {lab: ns['load'](f'comparison/trafilatura/{lab.lower()}/MAT_*/Statistics/Statistics_*.csv')
     for lab in ('Anthropic', 'DeepMind', 'OpenAI')}
os.chdir(cwd)
for lab, df in T.items():
    df.drop(df.index[~df['Filename'].isin(cur[lab]['Filename'])], inplace=True)   # drops MAT's average row
    assert len(df) == len(cur[lab]), (lab, len(df), len(cur[lab]))
    df['[PASS]+[BYPA]'] = df['[PASS]'] + df['[BYPA]']                  # combined features, as in key_features.py
    df['POMD+NEMD+PRMD'] = df['POMD'] + df['NEMD'] + df['PRMD']


def d(ref, comp):
    ref, comp = pd.Series(ref, dtype=float).dropna(), pd.Series(comp, dtype=float).dropna()
    p = np.sqrt((ref.var(ddof=1) + comp.var(ddof=1)) / 2)
    return (comp.mean() - ref.mean()) / p if p > 0 else np.nan


af = pd.read_csv(os.path.join(OUT, 'all_features.csv'), encoding='utf-8-sig').set_index('feature')
KEY = ns['KEY']


def mark(ref, f):
    """Current status of Anthropic vs ref: '*' robust, '~' key, '' not key (as in key_features.txt)."""
    c = f'd Anthropic vs {ref}'
    x, lo, hi, dl = af.loc[f, c], af.loc[f, c + ' CI low'], af.loc[f, c + ' CI high'], af.loc[f, f'delta Anthropic vs {ref}']
    if abs(x) <= KEY:
        return ''
    return '*' if (lo > KEY or hi < -KEY) and abs(dl) >= 0.33 and np.sign(dl) == np.sign(x) else '~'


rows, untested = [], []
for theme, feats in tns['THEMES'][:7]:
    th = theme.split('.')[0]
    for label, mat, mf, _ in feats:
        if not mat or mat not in ns['features'] or T['Anthropic'][mat].isna().all():
            if mf and mf in MF['Anthropic'].columns:                  # MFTE-only feature: MFTE on both extractions
                for ref in ('SPR', 'MICUSP'):
                    old = d(MF[ref][mf], MF['Anthropic'][mf])
                    if abs(old) <= KEY:
                        continue
                    new = d(MF[ref][mf], MFT['Anthropic'][mf])
                    same = abs(new) > KEY and np.sign(new) == np.sign(old)
                    rows.append({'theme': th, 'feature': label, 'MAT': 'MFTE ' + mf, 'reference': ref, 'mark': 'm',
                                 'd current': old, 'd Trafilatura': new,
                                 'verdict': 'holds' if same else 'DEPENDS ON EXTRACTION'})
            else:
                untested.append(f'{th} {label}')
            continue
        for ref in ('SPR', 'MICUSP'):
            m = mark(ref, mat)
            if not m:
                continue
            new = d(cur[ref][mat], T['Anthropic'][mat])
            old = af.loc[mat, f'd Anthropic vs {ref}']
            same = abs(new) > KEY and np.sign(new) == np.sign(old)
            verdict = ('holds' if same else
                       'DEPENDS ON EXTRACTION' if m == '*' else 'sensitive to extraction (borderline)')
            rows.append({'theme': th, 'feature': label, 'MAT': mat, 'reference': ref, 'mark': m,
                         'd current': old, 'd Trafilatura': new, 'verdict': verdict})
R = pd.DataFrame(rows).drop_duplicates(['feature', 'reference'])

PEER = [('attributive adjectives', 'JJ', 'secure'), ('word length', 'AWL', 'secure'),
        ('lexical density', 'MFTE:LDE', 'secure'),
        ('pronoun it', 'PIT', ''), ('pro-verb do', '[PROD]', ''), ('indefinite pronouns', 'INPR', ''),
        ('demonstrative pronouns', 'DEMP', ''), ('phrasal coordination', 'PHC', ''), ('all nouns', 'nn_all_st', ''),
        ('adverbs', 'RB', '')]
P = []
for label, f, tier in PEER:
    r = {'feature': label, 'tier': tier}
    if f.startswith('MFTE:'):                                       # MFTE feature: MFTE on both extractions
        g = f[5:]
        for peer in ('DeepMind', 'OpenAI'):
            r[f'vs {peer} current'] = d(MF[peer][g], MF['Anthropic'][g])
            r[f'vs {peer} Trafilatura'] = d(MFT[peer][g], MFT['Anthropic'][g])
    else:
        for peer in ('DeepMind', 'OpenAI'):
            r[f'vs {peer} current'] = d(cur[peer][f], cur['Anthropic'][f])
            r[f'vs {peer} Trafilatura'] = d(T[peer][f], T['Anthropic'][f])
    s = np.sign(r['vs DeepMind current'])
    r['still key against both'] = all(abs(r[f'vs {p} Trafilatura']) > KEY and np.sign(r[f'vs {p} Trafilatura']) == s
                                      for p in ('DeepMind', 'OpenAI'))
    P.append(r)
P = pd.DataFrame(P)


def dims(base, lab_glob):
    parts = [pd.read_csv(f) for f in glob.glob(os.path.join(base, lab_glob))]
    return pd.concat(parts, ignore_index=True)       # fresh row numbers, so dropping average rows drops only them


D_cur = {'Anthropic': dims(HERE, 'txt/*/MAT_*/Statistics/Dimensions_*.csv'),
         'SPR': dims(HERE, 'comparison/eurekalert/MAT_*/Statistics/Dimensions_*.csv'),
         'MICUSP': dims(HERE, 'comparison/micusp/MAT_*/Statistics/Dimensions_*.csv'),
         'DeepMind': dims(HERE, 'comparison/deepmind/txt/MAT_*/Statistics/Dimensions_*.csv'),
         'OpenAI': dims(HERE, 'comparison/openai/txt/MAT_*/Statistics/Dimensions_*.csv')}
D_tra = {lab: dims(HERE, f'comparison/trafilatura/{lab.lower()}/MAT_*/Statistics/Dimensions_*.csv')
         for lab in ('Anthropic', 'DeepMind', 'OpenAI')}
for k, v in list(D_cur.items()) + [('T ' + k, v) for k, v in D_tra.items()]:
    keep = cur[k.replace('T ', '')]['Filename']
    v.drop(v.index[~v['Filename'].isin(keep)], inplace=True)
    assert len(v) == len(keep), (k, len(v), len(keep))
dim_rows = []
for ref in ('SPR', 'MICUSP', 'DeepMind', 'OpenAI'):
    ref_t = D_tra.get(ref, D_cur[ref])
    dim_rows.append((ref, d(D_cur[ref]['Dimension1'], D_cur['Anthropic']['Dimension1']),
                     d(ref_t['Dimension1'], D_tra['Anthropic']['Dimension1'])))

L = [__doc__.split('Output:')[0].strip(), '']
for lab in T:
    L.append(f'{lab}: {len(T[lab])} texts; mean words per text current {cur[lab]["Tokens"].mean():.0f}, '
             f'Trafilatura {T[lab]["Tokens"].mean():.0f}')
rob = R[R['mark'] == '*']
L += ['', f'1. THEME FEATURES, Anthropic (Trafilatura) vs press releases / student reports (unchanged): '
          f'{len(R)} key feature-comparisons tested, {len(rob)} of them robust (*)',
      f'   robust (*) that stay key in the same direction: {int((rob["verdict"] == "holds").sum())} of {len(rob)}',
      f'   borderline (~) that cross the cut-off: {int((R["verdict"] == "sensitive to extraction (borderline)").sum())} of '
      f'{int((R["mark"] == "~").sum())}',
      f'   MFTE-only (m) that stay key in the same direction: {int(((R["mark"] == "m") & (R["verdict"] == "holds")).sum())} '
      f'of {int((R["mark"] == "m").sum())}']
for _, r in R.iterrows():
    L.append(f'   {r["theme"]:2} {r["feature"][:30]:30} vs {r["reference"]:6} {r["mark"]:1}  d {r["d current"]:+.2f} -> '
             f'{r["d Trafilatura"]:+.2f}  {r["verdict"]}')
L.append('   (mark m = MFTE-only feature, tested with MFTE on both extractions; key in the same direction = holds)')
if untested:
    L.append('   not tested: ' + ', '.join(untested))
L += ['', '2. DISTINCT FROM BOTH PEER LABS (both labs re-extracted with Trafilatura)']
for _, r in P.iterrows():
    L.append(f'   {r["feature"]:24} {r["tier"]:8} DeepMind {r["vs DeepMind current"]:+.2f} -> {r["vs DeepMind Trafilatura"]:+.2f}; '
             f'OpenAI {r["vs OpenAI current"]:+.2f} -> {r["vs OpenAI Trafilatura"]:+.2f}   '
             f'{"still key against both" if r["still key against both"] else "NOT key against both"}')
L += ['', '3. DIMENSION 1 (MAT), Anthropic vs ...: current -> Trafilatura']
L += [f'   {ref:8} {a:+.2f} -> {b:+.2f}' for ref, a, b in dim_rows]
secure_ok = bool(P[P['tier'] == 'secure']['still key against both'].all())
mft = R[R['mark'] == 'm']
ok = bool((rob['verdict'] == 'holds').all()) and secure_ok and bool((mft['verdict'] == 'holds').all())
L += ['', 'READING (rule D): ' + ('the tested results do NOT depend on this study\'s extraction.' if ok else
                                  'some results depend on the extraction (see above).') +
      (' Not tested: ' + ', '.join(untested) + '.' if untested else ' Every theme feature was tested.')]
open(os.path.join(OUT, 'trafilatura_check.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
R.to_csv(os.path.join(OUT, 'trafilatura_check.csv'), index=False, encoding='utf-8-sig')
print('\n'.join(L))
