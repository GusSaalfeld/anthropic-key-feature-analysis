"""Write the per-text data the R analysis scripts use (effect_sizes.R, peer_lab_checks.R, team_robustness.R,
split_half.R, verify_stats.R). No statistics are computed here.

  key feature results/per_text_features.csv  one row per text: corpus, team (Anthropic corpora), file name and every
                                             measure in all_features.csv, loaded exactly as key_features.py loads them
  key feature results/per_text_mfte.csv      one row per text (Anthropic, SPR, MICUSP, DeepMind, OpenAI): the MFTE
                                             measures the theme tables use, prepared as in prespecified_checks.py
  key feature results/theme_features.csv     the theme definitions of theme_tables.py: theme, label, MAT feature,
                                             MFTE feature, note
Run: python export_per_text.py
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'key feature results')
cwd = os.getcwd(); os.chdir(HERE)
src = open('key_features.py', encoding='utf-8').read()
ns = {'__file__': os.path.join(HERE, 'key_features.py')}
exec(src[:src.index('def pooled_sd(')], ns)
ps = open('prespecified_checks.py', encoding='utf-8').read()
pns = {'__file__': os.path.join(HERE, 'prespecified_checks.py')}
exec(ps[:ps.index("TXT = os.path.join(HERE, 'txt')")], pns)
tt = open('theme_tables.py', encoding='utf-8').read()
tns = {}
exec(tt[tt.index('THEMES = ['):tt.index('def mat_cell')], tns)
os.chdir(cwd)

# 1. MAT features and the rest of key_features.py's measures
cols = ['corpus', 'team', 'Filename'] + ns['measures']
parts = []
for name, df in ns['corpora'].items():
    d = df.copy(); d['corpus'] = name
    if 'team' not in d.columns:
        d['team'] = ''
    parts.append(d[cols])
out = pd.concat(parts, ignore_index=True)
out.to_csv(os.path.join(RES, 'per_text_features.csv'), index=False, encoding='utf-8')
print(f'{len(out)} texts, {len(ns["measures"])} measures -> per_text_features.csv')

# 2. theme definitions
th = [{'theme': theme.split('.')[0], 'theme name': theme, 'label': label, 'MAT': mat or '', 'MFTE': mf or '', 'note': note}
      for theme, rows in tns['THEMES'] for label, mat, mf, note in rows]
pd.DataFrame(th).to_csv(os.path.join(RES, 'theme_features.csv'), index=False, encoding='utf-8')
print(f'{len(th)} theme rows -> theme_features.csv')

# 3. MFTE measures used by the themes
J = os.path.join
TEAMS = pns['TEAMS']
MF = {'Anthropic': pns['prep']('anthropic', [J(HERE, 'txt', t) for t in TEAMS]),
      'SPR': pns['prep']('spr', [J(HERE, 'comparison', 'eurekalert')]),
      'MICUSP': pns['prep']('micusp', [J(HERE, 'comparison', 'micusp')]),
      'DeepMind': pns['prep']('deepmind', [J(HERE, 'comparison', 'deepmind', 'txt')]),
      'OpenAI': pns['prep']('openai', [J(HERE, 'comparison', 'openai', 'txt')])}
# vb_comm, nn_place and jj_time are MFTE's word classes, already in per_text_features.csv under those names
named = sorted({mf for _, rows in tns['THEMES'] for _, _, mf, _ in rows if mf} - {'vb_comm', 'nn_place', 'jj_time'})
for name, v in MF.items():
    if v is None:
        raise SystemExit(f'no MFTE output for {name}')
need = [c for c in named if all(c in v.columns for v in MF.values())]
skipped = sorted(set(named) - set(need))
parts = []
for name, v in MF.items():
    d = pd.concat([pd.Series(name, index=v.index, name='corpus'),
                   pd.Series(v.index.astype(str).str.replace(r'\.txt$', '', regex=True), index=v.index, name='Filename'),
                   v[need]], axis=1)
    parts.append(d)
m = pd.concat(parts, ignore_index=True)
m.to_csv(os.path.join(RES, 'per_text_mfte.csv'), index=False, encoding='utf-8')
print(f'{len(m)} texts, {len(need)} MFTE measures -> per_text_mfte.csv' + (f' (not in MFTE output: {skipped})' if skipped else ''))
print(m.groupby('corpus').size().to_string())
