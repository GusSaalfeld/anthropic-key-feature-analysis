"""Co-occurrence of the major key features across the 110 Anthropic articles (an aid for grouping them into
themes; it does not name or define themes).

For every pair of features: Spearman's rank correlation across the articles (rho > 0: the features rise and
fall together in the same texts; rho < 0: where one is frequent the other is rare - possibly alternatives
doing the same job). Two versions:
  all texts         differences between teams count as co-occurrence too (e.g. the Economics team's style)
  within teams      each feature's ranks centred on its team mean first, so only co-occurrence inside teams
                    remains (removes correlations that exist only because teams differ)
With 110 texts, |rho| >= 0.19 is significant at p < .05 and |rho| >= 0.31 at p < .001; with ~700 pairs some
weak correlations will be chance, so |rho| >= 0.30 is used as "notable".
Features are ordered by hierarchical clustering (average linkage on 1 - rho), and the clusters at a cut of
average rho >= 0.25 are listed as unnamed groups.

Writes "key feature results/cooccurrence/": cooccurrence_all_texts.csv, cooccurrence_within_teams.csv,
cooccurrence_summary.txt, cooccurrence_heatmap.png/.svg.   Run:  python cooccurrence.py
"""
import glob, os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from scipy.cluster.hierarchy import linkage, leaves_list, fcluster
from scipy.spatial.distance import squareform
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'key feature results', 'cooccurrence')
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(HERE, 'key_features.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(HERE, 'key_features.py')}
exec(src[:src.index('corpora = {')], ns)                     # same feature definitions and loaders as key_features.py
TEAMS = ns['TEAMS']

# the major (robust) key features of the Anthropic comparisons; "!" = partly technical word senses
FEATS = [('FPP1', 'first-person pronouns'), ('[CONT]', 'contractions'), ('RB', 'adverbs'), ('PIT', 'pronoun it'),
         ('ANDC', 'clausal and'), ('[PROD]', 'pro-verb do'), ('PRMD', 'prediction modals'), ('POMD', 'possibility modals'),
         ('NEMD', 'necessity modals'), ('COND', 'conditional clauses'), ('EMPH', 'emphatics'), ('DEMP', 'demonstrative pronouns'),
         ('TPP3', 'third-person pronouns'), ('[WHCL]', 'wh-clauses'), ('[THATD]', 'omitted that'), ('[STPR]', 'stranded prepositions'),
         ('TO', 'to-infinitives'), ('[SPAU]', 'split auxiliaries'), ('[PEAS]', 'perfect aspect'), ('VBD', 'past tense'),
         ('TIME', 'time adverbials'), ('[BEMA]', 'be as main verb'), ('PRED', 'predicative adjectives'), ('XX0', 'negation'),
         ('[SMP]', 'seem/appear'), ('THVC', 'that-clauses after verbs'), ('[PIRE]', 'pied-piping relatives'),
         ('[PRESP]', 'present-participle clauses'), ('PIN', 'prepositions'), ('nn_all_st', 'all nouns'), ('PHC', 'phrasal coordination'),
         ('AWL', 'word length'), ('JJ', 'attributive adjectives'), ('all_def_art', 'the'), ('[PASS]+[BYPA]', 'passives'),
         ('nn_proper', 'proper nouns !'), ('[PUBV]', 'public verbs !'), ('PLACE', 'place adverbials !'), ('nn_place', 'place nouns !')]

parts = []
for t in TEAMS:
    for f in glob.glob(os.path.join(HERE, 'txt', t, 'MAT_*', 'Statistics', 'Statistics_*.csv')):
        df = ns['read_stats'](f)
        st = glob.glob(os.path.join(HERE, 'txt', t, 'ST_*'))[0]
        df = df.merge(ns['st_features'](st), on='Filename', how='left')
        df = df.merge(ns['mfte_tags'].rates(os.path.join(HERE, 'txt', t)), on='Filename', how='left')   # MFTE classes
        df['team'] = t
        parts.append(df)
A = pd.concat(parts, ignore_index=True)
A['[PASS]+[BYPA]'] = A['[PASS]'] + A['[BYPA]']
codes = [c for c, _ in FEATS]
names = dict(FEATS)
X = A[codes].astype(float)

rho_all = pd.DataFrame(spearmanr(X).statistic, index=codes, columns=codes)
ranks = X.rank()
centred = ranks - ranks.groupby(A['team']).transform('mean')
rho_team = centred.corr()

dist = squareform(1 - rho_all.values, checks=False)
Z = linkage(dist, 'average')
order = [codes[i] for i in leaves_list(Z)]
groups = fcluster(Z, t=0.75, criterion='distance')            # average rho >= 0.25 within a group
grp = dict(zip(codes, groups))

for rho, fn in [(rho_all, 'cooccurrence_all_texts.csv'), (rho_team, 'cooccurrence_within_teams.csv')]:
    r = rho.loc[order, order].round(2)
    r.index = [names[c] for c in order]
    r.columns = [names[c] for c in order]
    r.to_csv(os.path.join(OUT, fn), encoding='utf-8-sig')

lines = ['Co-occurrence of the major key features across the 110 Anthropic articles (Spearman rho).',
         'rho > 0: rise and fall together; rho < 0: one is frequent where the other is rare. Notable: |rho| >= 0.30.',
         '"within teams" = after removing team differences. "!" = partly technical word senses (read examples first).', '',
         'Groups found by clustering (average rho >= 0.25 within a group; unnamed - naming them is the analyst\'s job):']
seen = {}
for c in order:
    seen.setdefault(grp[c], []).append(c)
letter = iter('ABCDEFGHIJKLMNOPQRSTUVWXYZ')
for g, members in seen.items():
    if len(members) > 1:
        sub = rho_all.loc[members, members].values
        mean = sub[np.triu_indices(len(members), 1)].mean()
        lines.append(f'  Group {next(letter)} (mean rho {mean:+.2f}): ' + ', '.join(names[m] for m in members))
singles = [names[m] for g, ms in seen.items() if len(ms) == 1 for m in ms]
lines.append('  Not grouped (no partner at that level): ' + ', '.join(singles))
lines += ['', 'Each feature\'s strongest partners (all texts; within-teams value in brackets):']
for c in order:
    s = rho_all[c].drop(c).sort_values()
    pos = [f'{names[k]} {v:+.2f} ({rho_team.loc[c, k]:+.2f})' for k, v in s[::-1].items() if v >= 0.30][:4]
    neg = [f'{names[k]} {v:+.2f} ({rho_team.loc[c, k]:+.2f})' for k, v in s.items() if v <= -0.30][:3]
    lines.append(f'  {names[c]:28} with: ' + ('; '.join(pos) or '-') + ('   | against: ' + '; '.join(neg) if neg else ''))
d = (rho_all - rho_team).abs().values[np.triu_indices(len(codes), 1)]
lines += ['', f'Team differences: mean |change| when team differences are removed = {d.mean():.2f}; '
              f'pairs changing by 0.20 or more: {int((d >= 0.20).sum())} of {len(d)}.']
open(os.path.join(OUT, 'cooccurrence_summary.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('\n'.join(lines))

# heatmap: diverging blue (one replaces the other) - neutral grey - red (rise together); clustered order
cmap = LinearSegmentedColormap.from_list('div', ['#1757ac', '#84b9f3', '#efefef', '#f5a3a3', '#c0292b'])
fig, ax = plt.subplots(figsize=(11, 10))
M = rho_all.loc[order, order].values
im = ax.imshow(M, cmap=cmap, vmin=-0.8, vmax=0.8)
ax.set_xticks(range(len(order)), [names[c] for c in order], rotation=90, fontsize=7.5)
ax.set_yticks(range(len(order)), [names[c] for c in order], fontsize=7.5)
for i in range(len(order)):
    for j in range(len(order)):
        if i != j and abs(M[i, j]) >= 0.30:
            ax.text(j, i, f'{M[i, j]:.2f}'.replace('0.', '.'), ha='center', va='center', fontsize=5.2,
                    color='#ffffff' if abs(M[i, j]) >= 0.6 else '#1f1f1f')
for s in ax.spines.values():
    s.set_visible(False)
ax.tick_params(length=0)
cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
cb.set_label("Spearman rho  (red: rise together; blue: one replaces the other)", fontsize=8)
cb.outline.set_visible(False)
ax.set_title('Which major features co-occur across the 110 Anthropic articles', loc='left', fontsize=11, fontweight='bold', pad=10)
fig.text(0.01, -0.03, 'Values shown where |rho| >= 0.30. Order from hierarchical clustering. "!" = partly technical word senses.',
         fontsize=7.5, color='#6b6b6b')
fig.tight_layout()
for ext in ('png', 'svg'):
    fig.savefig(os.path.join(OUT, f'cooccurrence_heatmap.{ext}'), dpi=300, bbox_inches='tight')
