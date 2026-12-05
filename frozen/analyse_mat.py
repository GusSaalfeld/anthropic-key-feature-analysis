"""Combine MAT output for every team folder and compare the teams.

Run after MAT's "Tag and Analyse" has been run on each folder in txt/:
    python analyse_mat.py
Results go to "MAT results/" next to this script.

What it does
1. Finds txt/<team>/MAT_<team>/Statistics/{Dimensions,Statistics,Zscores}_<team>.csv
2. Joins them with reference html/manifest.csv (title, date, address) into one table
3. Flags short texts (MAT's per-100-token rates are unstable in short texts; the
   type-token ratio uses the first 400 tokens)
4. Compares teams on each Dimension (Kruskal-Wallis, all texts and long texts only),
   draws box plots, and breaks each Dimension down into the features that make it up
"""
import csv, glob, os, re
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
TXT = os.path.join(HERE, 'txt')
OUT = os.path.join(HERE, 'MAT results')
SHORT = 1000          # tokens; texts below this are flagged and left out of the "long texts" test
NO_TEAM = {'anthropic institute', 'constitution', 'misc'}

# Features in each Dimension, as computed by MAT 1.3.3 (calc_dimensions.pl):
# Dimension = sum(z of positive features) - sum(z of negative features)
DIMS = {
    1: (['[PRIV]', '[THATD]', '[CONT]', 'VPRT', 'SPP2', '[PROD]', 'XX0', 'DEMP', 'EMPH', 'FPP1', 'PIT', '[BEMA]',
         'CAUS', 'DPAR', 'INPR', 'AMP', 'POMD', 'ANDC', '[STPR]'], ['NN', 'AWL', 'PIN', 'TTR', 'JJ']),
    2: (['VBD', 'TPP3', '[PEAS]', '[PUBV]', 'SYNE', '[PRESP]'], []),
    3: (['[WHOBJ]', '[WHSUB]', 'PHC', 'NOMZ'], ['TIME', 'PLACE', 'RB']),
    4: (['TO', 'PRMD', '[SUAV]', 'COND', 'NEMD', '[SPAU]'], []),
    5: (['CONJ', '[PASS]', '[WZPAST]', 'OSUB'], []),
    6: (['THVC', 'DEMO'], []),
}
DIM_NAMES = {1: 'Involved vs. informational production', 2: 'Narrative vs. non-narrative concerns',
             3: 'Explicit vs. situation-dependent reference (treat with caution in MAT)',
             4: 'Overt expression of persuasion', 5: 'Abstract vs. non-abstract information',
             6: 'On-line informational elaboration'}


def read_mat_csv(path):
    """MAT's CSVs can have extra trailing cells (the 'interesting variables' lists): keep the named columns."""
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    head = [h for h in rows[0] if h]
    recs = []
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        recs.append({h: (r[i] if i < len(r) else '') for i, h in enumerate(head)})
    return pd.DataFrame(recs)


frames, missing = [], []
for team_dir in sorted(glob.glob(os.path.join(TXT, '*'))):
    team = os.path.basename(team_dir)
    stat = glob.glob(os.path.join(team_dir, 'MAT_*', 'Statistics'))
    if not os.path.isdir(team_dir) or not stat:
        missing.append(team)
        continue
    sd = stat[0]
    d = read_mat_csv(glob.glob(os.path.join(sd, 'Dimensions_*.csv'))[0])
    s = read_mat_csv(glob.glob(os.path.join(sd, 'Statistics_*.csv'))[0])[['Filename', 'Tokens']]
    z = read_mat_csv(glob.glob(os.path.join(sd, 'Zscores_*.csv'))[0])
    z = z.rename(columns={c: 'z_' + c for c in z.columns if c != 'Filename'})
    df = d.merge(s, on='Filename').merge(z, on='Filename')
    df = df[df['Filename'] != os.path.basename(os.path.dirname(sd)).replace('MAT_', '', 1)]   # drop corpus-average row
    df = df[~df['Filename'].isin([team])]
    df.insert(1, 'team', team)
    frames.append(df)

if not frames:
    raise SystemExit('No MAT output found under ' + TXT)
data = pd.concat(frames, ignore_index=True)
num = [c for c in data.columns if c.startswith(('Dimension', 'z_')) or c == 'Tokens']
data[num] = data[num].apply(pd.to_numeric, errors='coerce')

man = pd.read_csv(os.path.join(HERE, 'reference html', 'manifest.csv'), encoding='utf-8-sig')
man['Filename'] = man['file'].str.replace(r'\.html$', '', regex=True)
data = data.merge(man[['Filename', 'date', 'title', 'url']], on='Filename', how='left')
data['short'] = data['Tokens'] < SHORT
data['group'] = data['team'].where(~data['team'].isin(NO_TEAM), 'no team')

os.makedirs(OUT, exist_ok=True)
dcols = [f'Dimension{i}' for i in range(1, 7)]
lead = ['team', 'group', 'Filename', 'title', 'date', 'Tokens', 'short'] + dcols + ['Closest Text Type', 'url']
data[lead + [c for c in data.columns if c.startswith('z_')]].to_csv(os.path.join(OUT, 'all_texts.csv'), index=False, encoding='utf-8-sig')

# 1) summary per team
summ = data.groupby('team').agg(texts=('Filename', 'count'), short_texts=('short', 'sum'), median_tokens=('Tokens', 'median'),
                                **{f'D{i}_mean': (f'Dimension{i}', 'mean') for i in range(1, 7)},
                                **{f'D{i}_median': (f'Dimension{i}', 'median') for i in range(1, 7)},
                                **{f'D{i}_sd': (f'Dimension{i}', 'std') for i in range(1, 7)}).round(2)
summ.to_csv(os.path.join(OUT, 'team_summary.csv'), encoding='utf-8-sig')
types = pd.crosstab(data['team'], data['Closest Text Type'])
types.to_csv(os.path.join(OUT, 'closest_text_types.csv'), encoding='utf-8-sig')

# 2) team comparison: Kruskal-Wallis across the five research teams (groups with 3+ texts)
tests = []
for subset_name, sub in [('all texts', data), (f'texts with {SHORT}+ tokens', data[~data['short']])]:
    sub = sub[~sub['team'].isin(NO_TEAM)]
    groups = {t: g for t, g in sub.groupby('team') if len(g) >= 3}
    for i in range(1, 7):
        if len(groups) < 2:
            tests.append({'texts': subset_name, 'dimension': i, 'teams': len(groups), 'H': None, 'p': None, 'epsilon_sq': None})
            continue
        samples = [g[f'Dimension{i}'].dropna() for g in groups.values()]
        H, p = stats.kruskal(*samples)
        n = sum(len(x) for x in samples)
        tests.append({'texts': subset_name, 'dimension': i, 'name': DIM_NAMES[i], 'teams': len(groups),
                      'n': n, 'H': round(H, 2), 'p': round(p, 4), 'epsilon_sq': round(H / (n - 1), 3)})
pd.DataFrame(tests).to_csv(os.path.join(OUT, 'team_tests.csv'), index=False, encoding='utf-8-sig')

# 3) which features drive each Dimension, per team (mean z; negative-side features sign-flipped
#    so every number is its contribution to the Dimension score)
rows = []
for team, g in data.groupby('team'):
    for i, (pos, neg) in DIMS.items():
        for f in pos + neg:
            col = 'z_' + f
            if col not in g:
                continue
            sign = 1 if f in pos else -1
            rows.append({'team': team, 'dimension': i, 'feature': f, 'side': '+' if sign > 0 else '-',
                         'mean_z': round(g[col].mean(), 2), 'contribution': round(sign * g[col].mean(), 2)})
drivers = pd.DataFrame(rows)
drivers.to_csv(os.path.join(OUT, 'dimension_drivers.csv'), index=False, encoding='utf-8-sig')

# 4) box plots
teams = list(summ.index)
fig, axes = plt.subplots(2, 3, figsize=(16, 9))
for ax, i in zip(axes.flat, range(1, 7)):
    vals = [data.loc[data['team'] == t, f'Dimension{i}'].dropna() for t in teams]
    ax.boxplot(vals, showfliers=False, medianprops={'color': 'black', 'linewidth': 1.5})
    for k, (t, v) in enumerate(zip(teams, vals), start=1):
        sh = data.loc[(data['team'] == t), 'short'].values
        ax.scatter([k] * len(v), v, s=14, c=['#d55e00' if s else '#0072b2' for s in sh], zorder=3)
    ax.axhline(0, color='#999', lw=0.8)
    ax.set_xticks(range(1, len(teams) + 1), [t.replace(' ', '\n') for t in teams], fontsize=8)
    ax.set_title(f'Dimension {i}: {DIM_NAMES[i]}', fontsize=9)
fig.suptitle(f'MAT Dimension scores by team (blue = text, orange = under {SHORT} tokens)')
fig.tight_layout()
fig.savefig(os.path.join(OUT, 'dimensions_by_team.png'), dpi=130)

print('Teams with MAT output:', ', '.join(teams))
print('Teams still to run in MAT:', ', '.join(missing) or 'none')
print(f'Texts: {len(data)}  (short, under {SHORT} tokens: {int(data["short"].sum())})')
print(summ[['texts', 'short_texts', 'median_tokens'] + [f'D{i}_mean' for i in range(1, 7)]].to_string())
print()
print(pd.DataFrame(tests).to_string(index=False))
