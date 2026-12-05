"""Summary of the will/we coding (codes_claude.txt; a second coder's codes can be compared the same way).

Shares with 95% intervals from a bootstrap that resamples ARTICLES (all of an article's sampled tokens together),
because the Anthropic tokens are clustered: up to 7 of the 100 come from one article. The press-release tokens
come from (almost) one release each, so for them this equals resampling tokens. 4,000 resamples.
For will: the implied corpus-wide rate of each function per 1,000 words (MAT's PRMD rate x the share in the
sample), and the ratio of stance uses, Anthropic to press releases, with its interval.
Coded by Claude only: unverified until a human second coder has coded will_we_coding_sheet.csv (in
coding/second coder/). The planned second coder is the author, who also drafted the themes these codes test.
Output: will_we_summary.txt
"""
import glob, os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
S = pd.read_csv(os.path.join(HERE, 'will_we_sample.csv'))
codes = dict(l.split()[:2] for l in open(os.path.join(HERE, 'codes_claude.txt'), encoding='utf-8') if l[:1].isdigit())
S['code'] = S['id'].astype(str).map(codes)
assert S['code'].notna().all()
NAMES = {'P': 'authorial prediction', 'I': 'intention/commitment', 'H': 'hypothetical reasoning', 'D': 'description',
         'R': 'reported/quoted', 'X': 'tagging error', 'A': 'authors/researchers (own voice)',
         'O': 'the organisation (Anthropic / issuing institution)', 'N': 'inclusive/generic', 'Q': 'quoted'}
rng = np.random.default_rng(2022)
B = 4000


def boot_share(g, codeset):
    """Share of tokens with a code in codeset, and its article-clustered 95% interval."""
    arts = g.groupby('article')['code'].apply(list)
    k = np.array([sum(c in codeset for c in v) for v in arts]); n = np.array([len(v) for v in arts])
    idx = rng.integers(0, len(arts), (B, len(arts)))
    sh = k[idx].sum(1) / n[idx].sum(1)
    return 100 * k.sum() / n.sum(), *np.percentile(100 * sh, [2.5, 97.5]), sh


def prmd_rate(pattern):
    """MAT's PRMD per 1,000 tokens over the whole corpus (sum of counts / sum of tokens)."""
    st = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(ROOT, pattern))])
    return 1000 * (st['PRMD'] / 100 * st['Tokens']).sum() / st['Tokens'].sum()


rate = {'Anthropic': prmd_rate('txt/*/MAT_*/Statistics/Statistics_*.csv'),
        'SPR': prmd_rate('comparison/eurekalert/MAT_*/Statistics/Statistics_*.csv')}
L = [__doc__.split('Output:')[0].strip(), '']
draws = {}
for (feat, corp), g in S.groupby(['feature', 'corpus'], sort=False):
    n = len(g)
    L.append(f'{feat.upper()} - {corp} (n = {n} tokens from {g["article"].nunique()} texts, at most '
             f'{g["article"].value_counts().max()} from one; population {g["population"].iloc[0]:,} tokens)')
    for c, k in g['code'].value_counts().items():
        p, lo, hi, _ = boot_share(g, {c})
        extra = f'   ~ {rate[corp] * k / n:.2f} per 1,000 words' if feat == 'will' else ''
        L.append(f'  {c} {NAMES[c]:48} {k:3}  {p:3.0f}% [{lo:.0f}-{hi:.0f}%]{extra}')
    if feat == 'will':
        p, lo, hi, d = boot_share(g, {'P', 'I', 'H'}); draws[corp] = d
        k = g['code'].isin(['P', 'I', 'H']).sum()
        L.append(f'  writer\'s stance (P+I+H)                            {k:3}  {p:3.0f}% [{lo:.0f}-{hi:.0f}%]   ~ {rate[corp] * k / n:.2f} '
                 f'per 1,000 words (all PRMD {rate[corp]:.2f})')
        h = (g['code'] == 'H').sum()
        L.append(f'    of the stance uses, hypothetical (H): {h} of {k} ({100 * h / k:.0f}%); description (D) is '
                 f'{(g["code"] == "D").sum()} of {n}')
    else:
        p, lo, hi, _ = boot_share(g, {'A', 'O'})
        L.append(f'  own voice (A+O)                                    {g["code"].isin(["A", "O"]).sum():3}  {p:3.0f}% [{lo:.0f}-{hi:.0f}%]')
        p, lo, hi, _ = boot_share(g, {'Q'})
        L.append(f'  quoted (Q)                                         {(g["code"] == "Q").sum():3}  {p:3.0f}% [{lo:.0f}-{hi:.0f}%]')
    L.append('')
ratio = (rate['Anthropic'] * draws['Anthropic']) / (rate['SPR'] * draws['SPR'])
a, s = S[(S.feature == 'will') & (S.corpus == 'Anthropic')], S[(S.feature == 'will') & (S.corpus == 'SPR')]
st = lambda g: g['code'].isin(['P', 'I', 'H']).mean()
L.append(f'Stance uses of prediction modals per 1,000 words: Anthropic ~{rate["Anthropic"] * st(a):.2f}, press releases '
         f'~{rate["SPR"] * st(s):.2f}; ratio {rate["Anthropic"] * st(a) / (rate["SPR"] * st(s)):.1f}x '
         f'[{np.percentile(ratio, 2.5):.1f}-{np.percentile(ratio, 97.5):.1f}x] (interval from the sample shares only; the PRMD '
         f'rates are treated as fixed).')
w_a, w_s = S[(S.feature == 'we') & (S.corpus == 'Anthropic')], S[(S.feature == 'we') & (S.corpus == 'SPR')]
L.append(f'First person: own voice (A+O) Anthropic {100 * w_a.code.isin(["A", "O"]).mean():.0f}% vs press releases '
         f'{100 * w_s.code.isin(["A", "O"]).mean():.0f}%; quoted Anthropic {100 * (w_a.code == "Q").mean():.0f}% vs press releases '
         f'{100 * (w_s.code == "Q").mean():.0f}%.')
L.append('Coded by Claude only; unverified. Blind sheet: coding/second coder/will_we_coding_sheet.csv.')
open(os.path.join(HERE, 'will_we_summary.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
