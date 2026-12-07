"""The two pre-specified checks (key feature results/prespecified checks.md), with MFTE 1.6.0.2.

A. Text preparation: every theme feature MFTE counts, Anthropic against the press releases and against the student
   reports, original texts vs texts without titles, headings, captions and short unpunctuated lines
   (comparison/build_body_only.py). Student reports unchanged. A feature whose key status (|d| > 0.5, same
   direction) changes is "sensitive to text preparation"; a theme holds if all its key features keep their status.
   Also the chapter replication (press releases vs student reports) for both versions of the press releases.
B. Peer labs: every theme feature, Anthropic against DeepMind (48 posts) and OpenAI (62 posts). Direction = the
   theme's (Anthropic's d against the corpus the feature is key against; press releases first). "Distinct from both
   peer labs" (pre-specified label: "Anthropic's own")
   = key against both peers in that direction; "not distinct from the peers" (pre-specified: "AI-lab trait") = key
   against neither; "distinct from one peer only" (pre-specified: "mixed") = one. Labels revised 2026-12-01; rule unchanged.
d = the chapter's Cohen's d (unweighted pooled SD). Lexical diversity (MATTR400) is computed from the texts, as in
the main analysis; "the" is counted in MFTE's tagged text.
Output: key feature results/prespecified_checks.txt and .csv
"""
import glob, os, re
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
MK = os.path.join(HERE, 'proposals', 'mfte', 'mfte_key_features.py')
src = open(MK, encoding='utf-8').read()
mk = {'__file__': MK}
exec(src[:src.index('anth_team = {')], mk)                      # MFTE load() and tagged_counts(), unchanged
ks = open(os.path.join(HERE, 'key_features.py'), encoding='utf-8').read()
kns = {'__file__': os.path.join(HERE, 'key_features.py')}
cwd = os.getcwd(); os.chdir(HERE)
exec(ks[:ks.index('corpora = {')], kns)                          # lexdiv() of the main analysis
tt = open(os.path.join(HERE, 'theme_tables.py'), encoding='utf-8').read()
tns = {}
exec(tt[tt.index('THEMES = ['):tt.index('def mat_cell')], tns)
os.chdir(cwd)
import mfte_tags
MODALS = ['MDCA', 'MDCO', 'MDMM', 'MDNE', 'MDWO', 'MDWS']


def prep(name, dirs):
    if not os.path.exists(os.path.join(mfte_tags.OUTPUT, name, 'Statistics', 'counts_word-based_normed.csv')):
        return None
    v = mk['load'](name).set_index('Filename')
    need = ['VPRT', 'VBD', 'VIMP', 'ACT', 'COMM', 'MENTAL', 'CAUSE', 'OCCUR', 'EXIST', 'ASPECT', 'QUAN', 'NNP', 'NN',
            'PASS', 'PGET'] + MODALS
    v = v.reindex(columns=list(v.columns) + [c for c in need if c not in v.columns], fill_value=0.0).copy()
    v['MD_all'] = v[MODALS].sum(axis=1)
    v['NNcommon'] = v['NN'] - v['NNP']
    v['VBfinite'] = v[['VPRT', 'VBD', 'VIMP'] + MODALS].sum(axis=1)
    v['VBclass'] = v[['ACT', 'COMM', 'MENTAL', 'CAUSE', 'OCCUR', 'EXIST', 'ASPECT']].sum(axis=1)
    v['ACTshare'] = 100 * v['ACT'] / v['VBclass'].replace(0, np.nan)
    nw = mfte_tags.words(name)
    v['the'] = pd.Series({t: 1000 * sum(w.lower() == 'the' for w, _ in toks) / (nw[t] or 1) for t, toks in mfte_tags.tagged_texts(name)})
    lx = pd.concat([kns['lexdiv'](d) for d in dirs]).set_index('Filename')
    v['MATTR400'] = lx['MATTR400']
    return v


def d(ref, comp):
    ref, comp = pd.Series(ref).dropna().astype(float), pd.Series(comp).dropna().astype(float)
    p = np.sqrt((ref.std(ddof=1) ** 2 + comp.std(ddof=1) ** 2) / 2)
    return (comp.mean() - ref.mean()) / p if p > 0 else np.nan


key = lambda x, s: bool(abs(x) > 0.5 and np.sign(x) == s)   # plain bool: numpy bools add as "or"
TXT = os.path.join(HERE, 'txt'); CMP = os.path.join(HERE, 'comparison')
C = {'Anthropic': prep('anthropic', [os.path.join(TXT, t) for t in TEAMS]),
     'Anthropic (re-prepared)': prep('anthropic_body', [os.path.join(CMP, 'body_only', 'anthropic')]),
     'SPR': prep('spr', [os.path.join(CMP, 'eurekalert')]),
     'SPR (re-prepared)': prep('spr_body', [os.path.join(CMP, 'body_only', 'spr')]),
     'MICUSP': prep('micusp', [os.path.join(CMP, 'micusp')]),
     'DeepMind': prep('deepmind', [os.path.join(CMP, 'deepmind', 'txt')]),
     'OpenAI': prep('openai', [os.path.join(CMP, 'openai', 'txt')])}
# theme features with MFTE counts (theme_tables.py), plus the two counted from text as in the main analysis
FEATS = []
for theme, rows in tns['THEMES'][:7]:
    for label, mat, mf, _ in rows:
        # check A was pre-specified and run with MATTR400 for lexical diversity (MAT was not run on the body-only
        # texts); the main analysis switched to MAT's TTR on 2026-12-02, so this check keeps its own measure
        f = mf if mf else ('MATTR400' if mat in ('MATTR400', 'TTR') else 'the' if mat == 'all_def_art' else None)
        label = 'lexical diversity (MATTR400)' if f == 'MATTR400' else label
        if f and (theme, label, f) not in FEATS:
            FEATS.append((theme.split('.')[0], label, f))
L = [__doc__.split('Output:')[0].strip(), '']
rows = []
A0, S0, M = C['Anthropic'], C['SPR'], C['MICUSP']

if C['Anthropic (re-prepared)'] is not None and C['SPR (re-prepared)'] is not None:
    A1, S1 = C['Anthropic (re-prepared)'], C['SPR (re-prepared)']
    L += ['A. TEXT PREPARATION (original -> re-prepared; MICUSP unchanged)',
          f'  {"theme":5} {"feature":32} {"vs SPR":>18} {"vs MICUSP":>18}   verdict']
    verdict_by_theme = {}
    for th, lab, f in FEATS:
        if f not in A0 or f not in A1:
            continue
        a, b = d(S0[f], A0[f]), d(S1[f], A1[f]); c, e = d(M[f], A0[f]), d(M[f], A1[f])
        changed = [nm for nm, x, y in (('SPR', a, b), ('MICUSP', c, e)) if (abs(x) > 0.5) != key(y, np.sign(x))]
        was_key = abs(a) > 0.5 or abs(c) > 0.5
        v = ('sensitive to text preparation (' + ', '.join(changed) + ')') if changed else ('holds' if was_key else 'not key')
        if was_key or changed:
            verdict_by_theme.setdefault(th, []).append(not changed)
        rows.append({'check': 'A', 'theme': th, 'feature': lab, 'MFTE': f, 'd vs SPR original': a, 'd vs SPR re-prepared': b,
                     'd vs MICUSP original': c, 'd vs MICUSP re-prepared': e, 'verdict': v})
        L.append(f'  {th:5} {lab:32} {a:+.2f} -> {b:+.2f}     {c:+.2f} -> {e:+.2f}    {v}')
    L.append('  Themes: ' + '; '.join(f'{th} {"holds" if all(v) else "partly sensitive"} ({sum(v)}/{len(v)})'
                                   for th, v in verdict_by_theme.items()))
    CH = [('communication verbs', 0.76, 'COMM'), ('proper nouns', 0.80, 'NNP'), ('common nouns', 0.62, 'NNcommon'),
          ('all nouns', 1.04, 'NN'), ('word length', 0.79, 'AWL'), ('past tense', 0.54, 'VBD'), ('MATTR400', 0.53, 'MATTR400'),
          ('time adjectives', 0.52, 'JJTIME'), ('conditionals', -0.53, 'COND'), ('predicative adjectives', -0.58, 'JJPR'),
          ('be', -0.59, 'BEMA'), ('the', -0.61, 'the'), ('present tense', -0.72, 'VPRT'), ('all passives', -0.75, 'PASSall'),
          ('place nouns', -0.76, 'NNPLACE'), ('all modals', -0.90, 'MD_all'), ('short passives', -1.04, 'PASS'),
          ('necessity modals', -1.09, 'MDNE'), ('prediction modals', -1.28, 'MDPREDall')]
    th_, o, r = [], [], []
    for lab, theirs, f in CH:
        if f in S0 and f in S1:
            th_.append(theirs); o.append(d(M[f], S0[f])); r.append(d(M[f], S1[f]))
    th_, o, r = map(np.array, (th_, o, r))
    for nm, x in (('original', o), ('re-prepared', r)):
        L.append(f'  Chapter replication, press releases {nm}: r {np.corrcoef(th_, x)[0, 1]:.2f}; key with the chapter\'s sign '
                 f'{int(((np.abs(x) > 0.5) & (np.sign(x) == np.sign(th_))).sum())} of {len(th_)}; mean |d - chapter| {np.mean(np.abs(x - th_)):.2f}')
    L.append('')
else:
    L += ['A. TEXT PREPARATION: MFTE output for anthropic_body / spr_body not available yet.', '']

if C['OpenAI'] is not None and C['DeepMind'] is not None:
    DM, OA = C['DeepMind'], C['OpenAI']
    L += ['B. PEER LABS (direction = the theme\'s: Anthropic vs SPR if key there, else vs MICUSP)',
          f'  {"theme":5} {"feature":32} {"theme d":>8} {"vs DeepMind":>12} {"vs OpenAI":>10}   verdict']
    by_theme = {}
    for th, lab, f in FEATS:
        if f not in A0 or f not in OA or f not in DM:
            continue
        a, c = d(S0[f], A0[f]), d(M[f], A0[f])
        base = a if abs(a) > 0.5 else c if abs(c) > 0.5 else None
        if base is None:
            continue
        s = np.sign(base); x, y = d(DM[f], A0[f]), d(OA[f], A0[f])
        n = key(x, s) + key(y, s)
        # labels revised 2026-12-01 (review points 1 and 10); the rule itself is unchanged. "Not distinct" means only
        # that Anthropic is not key against the peers - whether the peers share the trait is tested directly in
        # peer_lab_checks.R.
        v = {2: 'distinct from both peer labs', 0: 'not distinct from the peers',
             1: 'distinct from ' + ('DeepMind' if key(x, s) else 'OpenAI') + ' only'}[n]
        further = [nm for nm, z in (('DeepMind', x), ('OpenAI', y)) if key(z, -s)]
        if further:
            v += '; peers go further (' + ', '.join(further) + ')'
        by_theme.setdefault(th, []).append((lab, n == 2))
        rows.append({'check': 'B', 'theme': th, 'feature': lab, 'MFTE': f, 'theme d': base, 'd vs DeepMind': x, 'd vs OpenAI': y, 'verdict': v})
        L.append(f'  {th:5} {lab:32} {base:+8.2f} {x:+12.2f} {y:+10.2f}   {v}')
    # theme verdicts two ways (review point 2): per feature as pre-specified, and with each construct counted once
    # (theme 3's three verb measures are one construct; lexical density, computed from the other word classes, is left
    # out; passives and agentless passives are one construct)
    CON = {'finite verbs': 'verbs', 'lexical verbs (Biber 2006 classes)': 'verbs', 'activity verbs': 'verbs',
           'all passives': 'passives', 'agentless passives': 'passives', 'lexical density': None}
    parts = []
    for th, v in by_theme.items():
        per = sum(o for _, o in v)
        con = {}
        for lab, o in v:
            c = CON.get(lab, lab)
            if c is not None:
                con[c] = con.get(c, False) or o
        majority = lambda k, n: ' (most)' if k > n / 2 else ''
        parts.append(f'{th}: per feature {per}/{len(v)}{majority(per, len(v))}, per construct {sum(con.values())}/{len(con)}'
                     f'{majority(sum(con.values()), len(con))}')
    L.append('  Themes distinct from both peer labs ("Anthropic\'s own" in the pre-specified rule if most are):')
    L += ['    ' + p for p in parts]
    L.append('  MFTE features only; theme features only MAT counts are tested in peer_lab_checks.R.')
    L.append(f'  OpenAI: {len(OA)} posts, mean {OA["Words"].mean():.0f} words (MFTE); DeepMind: {len(DM)} posts.')
else:
    L += ['B. PEER LABS: MFTE output for openai not available yet.']
pd.DataFrame(rows).round(3).to_csv(os.path.join(OUT, 'prespecified_checks.csv'), index=False, encoding='utf-8-sig')
open(os.path.join(OUT, 'prespecified_checks.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
