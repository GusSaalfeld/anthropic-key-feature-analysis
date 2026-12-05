"""Exploratory: do the articles' linguistic profiles relate to their Hacker News engagement?

Specified before looking at the results:
  outcome     log(1 + total HN points over all submissions of the article); secondary: log(1 + total comments)
  predictor   Dimension 1 (involved vs informational; MAT score, and the two-tagger "combined" score as a check).
              Dimensions 2-6 are reported for completeness, not searched for a signal.
  controls    publication date (days since 27 Nov 2025), length (log words) and research team; also without
              team, because team is partly the language itself (it explains up to 40% of some features)
  statistics  Spearman's rho (zero-order) and the standardised regression coefficient of the dimension with the
              controls, each with a 95% bootstrap interval (2,000 resamples of articles); n = 110 (articles never
              posted count as 0 points)
  check       without articles published in the 7 days before the HN data were retrieved (still accumulating)
Inputs: hn_by_article.csv (collect_hn.py), key feature results/dimensions_anthropic_articles.csv
(dimensions_two_taggers.py), MFTE word counts. Output: key feature results/engagement_check.txt
"""
import os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import sys; sys.path.insert(0, ROOT)
import mfte_tags

rng = np.random.default_rng(2022)
A = pd.read_csv(os.path.join(HERE, 'hn_by_article.csv')).set_index('article')
D = pd.read_csv(os.path.join(ROOT, 'key feature results', 'dimensions_anthropic_articles.csv')).set_index('article')
df = A.join(D.drop(columns='team'))
df['words'] = pd.Series(mfte_tags.words('anthropic'))
df['date'] = pd.to_datetime(df['date'])
df['days'] = (df['date'] - pd.Timestamp('2025-11-27')).dt.days
df['log_words'] = np.log(df['words'])
df['log_points'] = np.log1p(df['points_total'])
df['log_comments'] = np.log1p(df['comments_total'])
retrieved = pd.to_datetime(df['retrieved'].iloc[0].replace(' UTC', ''))


def coef(d, x, y, team=True):
    """Standardised coefficient of x on y, controlling for date, log words and (team=True) research team (OLS)."""
    X = pd.get_dummies(d[['days', 'log_words', 'team']], columns=['team'], drop_first=True, dtype=float) if team         else d[['days', 'log_words']].astype(float)
    X.insert(0, 'x', (d[x] - d[x].mean()) / d[x].std())
    X.insert(0, 'const', 1.0)
    b, *_ = np.linalg.lstsq(X.to_numpy(float), ((d[y] - d[y].mean()) / d[y].std()).to_numpy(float), rcond=None)
    return b[1]


def boot(d, f):
    vals = []
    for _ in range(2000):
        s = d.iloc[rng.integers(0, len(d), len(d))]
        try:
            vals.append(f(s))
        except Exception:
            pass
    return np.nanpercentile(vals, [2.5, 97.5])


L = [__doc__.split('Inputs:')[0].strip(), '']
w = L.append
w(f'Articles: {len(df)}; posted to HN: {(df["submissions"] > 0).sum()}; total points: median {df["points_total"].median():.0f}, '
  f'mean {df["points_total"].mean():.0f}, max {df["points_total"].max():.0f}. HN data retrieved {df["retrieved"].iloc[0]}.')
w('Mean log points by team (engagement differs by topic, hence the team control): ' +
  ', '.join(f'{t} {v:.1f}' for t, v in df.groupby('team')['log_points'].mean().sort_values(ascending=False).items()))
for label, d in [('all articles', df), ('without the last 7 days', df[df['date'] < retrieved - pd.Timedelta(days=7)])]:
    w(f'\n{label.upper()} (n = {len(d)})')
    w(f'  {"predictor":18} {"outcome":9} {"rho [95% CI]":>24} {"beta with team [95% CI]":>30} {"beta without team [95% CI]":>30}')
    for x in ['D1 MAT', 'D1 combined', 'D2 MAT', 'D3 MAT', 'D4 MAT', 'D5 MAT', 'D6 MAT']:
        for y in (['log_points', 'log_comments'] if x.startswith('D1') else ['log_points']):
            r = spearmanr(d[x], d[y]).statistic
            rl, rh = boot(d, lambda s: spearmanr(s[x], s[y]).statistic)
            b = coef(d, x, y); bl, bh = boot(d, lambda s: coef(s, x, y))
            b2 = coef(d, x, y, False); bl2, bh2 = boot(d, lambda s: coef(s, x, y, False))
            w(f'  {x:18} {y[4:]:9} {r:+.2f} [{rl:+.2f}, {rh:+.2f}]        {b:+.2f} [{bl:+.2f}, {bh:+.2f}]'
              f'        {b2:+.2f} [{bl2:+.2f}, {bh2:+.2f}]')
w('\nReading: an interval that crosses zero means no detectable relation at this sample size. Dimension 1 is the one')
w('pre-specified test; the other dimensions are descriptive (with six of them, one "significant" result is not')
w('unlikely by chance). HN engagement mostly reflects topic, news value and timing, which the controls only partly capture.')
open(os.path.join(ROOT, 'key feature results', 'engagement_check.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
