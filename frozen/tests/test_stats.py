"""Tests of the analysis code (2026-12-02). Run from the corpus root:  python -m unittest discover -s tests -v

1. The statistics functions, checked against the chapter's worked example and against brute-force calculations.
   They are loaded from the scripts' source text (only the function definitions, no data), because the scripts
   run their whole analysis when imported; a shared module would remove the need for this (code review).
2. The input data: the numbers of texts and the MAT columns each corpus must have.
3. The outputs, when they exist: every text and measure present, and R's effect sizes equal to Python's.
"""
import glob, os, re, unittest
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'key feature results')
N = {'Anthropic': 110, 'SPR': 2943, 'MICUSP': 153, 'Papers': 20, 'DeepMind': 48, 'OpenAI': 62, 'Anthropic 2024-25': 55}


def load_functions(script, start, end):
    src = open(os.path.join(ROOT, script), encoding='utf-8').read()
    ns = {'np': np, 'pd': pd}
    exec(src[src.index(start):src.index(end)], ns)
    return ns


KF = load_functions('key_features.py', 'def pooled_sd(', 'pairs = [')
from scipy.stats import t as tdist


class Statistics(unittest.TestCase):
    def test_chapter_worked_example(self):
        # the chapter: M1 = 11.67, SD1 = 5; M2 = 7.5, SD2 = 3.5 -> d = 0.97 (sign: comparison minus reference)
        d = (7.5 - 11.67) / KF['pooled_sd'](None, 5, None, 3.5)
        self.assertAlmostEqual(abs(d), 0.97, places=2)

    def test_cohens_d_formulas(self):
        r = np.random.default_rng(0)
        x, y = pd.Series(r.normal(0, 1, 40)), pd.Series(r.normal(0.6, 2, 70))
        unweighted = (y.mean() - x.mean()) / np.sqrt((x.var() + y.var()) / 2)
        weighted = (y.mean() - x.mean()) / np.sqrt(((39) * x.var() + 69 * y.var()) / 108)
        self.assertAlmostEqual(KF['cohens_d'](x, y), unweighted, places=12)
        self.assertAlmostEqual(KF['cohens_d'](x, y, weighted=True), weighted, places=12)

    def test_cohens_d_ignores_missing(self):
        x = pd.Series([1.0, 2, 3, np.nan]); y = pd.Series([2.0, 3, 4, 5, np.nan])
        self.assertAlmostEqual(KF['cohens_d'](x, y), KF['cohens_d'](x.dropna(), y.dropna()), places=12)

    def test_cliffs_delta_brute_force(self):
        r = np.random.default_rng(1)
        x, y = pd.Series(r.integers(0, 6, 50).astype(float)), pd.Series(r.integers(1, 7, 60).astype(float))
        brute = np.mean([np.sign(b - a) for a in x for b in y])
        self.assertAlmostEqual(KF['cliffs_delta'](x, y), brute, places=12)

    def test_jackknife_formula(self):
        # the team jackknife used by team_robustness.R and peer_lab_checks.R: d +/- t(0.975, 6) x SE
        r = np.random.default_rng(3)
        ref = pd.Series(r.normal(0, 1, 60)); teams = np.repeat(list('abcdefg'), 10)
        comp = pd.Series(r.normal(0.8, 1, 70) + np.repeat(r.normal(0, 0.5, 7), 10))
        v = np.array([KF['cohens_d'](ref, comp[teams != t]) for t in 'abcdefg'])
        se = np.sqrt(6 / 7 * ((v - v.mean()) ** 2).sum())
        self.assertGreater(se, 0)
        self.assertAlmostEqual(tdist.ppf(0.975, 6), 2.446911851, places=6)


class InputData(unittest.TestCase):
    def test_mat_output_per_corpus(self):
        pats = {'Anthropic': 'txt/*/MAT_*/Statistics/Statistics_*.csv',
                'SPR': 'comparison/eurekalert/MAT_*/Statistics/Statistics_*.csv',
                'MICUSP': 'comparison/micusp/MAT_*/Statistics/Statistics_*.csv',
                'Papers': 'comparison/papers/txt/MAT_*/Statistics/Statistics_*.csv',
                'DeepMind': 'comparison/deepmind/txt/MAT_*/Statistics/Statistics_*.csv',
                'OpenAI': 'comparison/openai/txt/MAT_*/Statistics/Statistics_*.csv'}
        for corpus, pat in pats.items():
            files = glob.glob(os.path.join(ROOT, pat))
            dfs = [pd.read_csv(f) for f in files]
            # MAT adds one average row per folder, named after the folder
            texts = sum(len(d) - 1 for d in dfs)
            self.assertEqual(texts, N[corpus], corpus)
            for d in dfs:
                self.assertEqual(d.shape[1], 70, corpus)

    def test_announcements(self):
        a = pd.read_csv(os.path.join(RES, 'announcements.csv'), encoding='utf-8-sig')
        self.assertEqual(a.groupby('corpus').size().to_dict(), {'Anthropic': 110, 'DeepMind': 48, 'OpenAI': 62})
        self.assertTrue(a['announcement'].isin(['yes', 'no']).all())
        self.assertFalse(a.duplicated(['corpus', 'text']).any())


class Outputs(unittest.TestCase):
    def setUp(self):
        self.pt = os.path.join(RES, 'per_text_features.csv')
        if not os.path.exists(self.pt):
            self.skipTest('per_text_features.csv not made yet')

    def test_every_text_once(self):
        p = pd.read_csv(self.pt)
        self.assertEqual(p.groupby('corpus').size().to_dict(), N)
        self.assertFalse(p.duplicated(['corpus', 'Filename']).any())

    def test_ttr_only_for_400_words(self):
        # MAT's TTR is compared over texts of 400+ tokens only: shorter texts must have no TTR
        stats = pd.read_csv(glob.glob(os.path.join(ROOT, 'comparison/eurekalert/MAT_*/Statistics/Statistics_*.csv'))[0])
        short = set(stats.loc[stats['Tokens'] < 400, 'Filename'])
        p = pd.read_csv(self.pt)
        spr = p[p['corpus'] == 'SPR']
        self.assertTrue(spr.loc[spr['Filename'].isin(short), 'TTR'].isna().all())
        self.assertTrue(spr.loc[~spr['Filename'].isin(short), 'TTR'].notna().all())

    def test_all_features_not_rounded(self):
        # every d in all_features.csv must equal the exact d from the per-text data: nothing rounded between steps
        p = pd.read_csv(self.pt)
        a = pd.read_csv(os.path.join(RES, 'all_features.csv'), encoding='utf-8-sig').set_index('feature')
        cols = [c for c in a.columns if re.fullmatch(r'd .+ vs .+', c) and 'CI' not in c and 'size' not in c]
        worst = 0.0
        for c in cols:
            comp, ref = re.fullmatch(r'd (.+) vs (.+)', c).groups()
            for f in a.index:
                exact = KF['cohens_d'](p.loc[p.corpus == ref, f], p.loc[p.corpus == comp, f])
                if np.isfinite(exact):
                    worst = max(worst, abs(exact - a.loc[f, c]))
        self.assertLess(worst, 1e-9)

    def test_key_decisions_use_exact_values(self):
        # the key-feature lists in key_features.txt must be exactly the tagger features with |exact d| > 0.5,
        # and a feature is marked robust exactly when its unrounded interval and delta pass
        a = pd.read_csv(os.path.join(RES, 'all_features.csv'), encoding='utf-8-sig').set_index('feature')
        txt = open(os.path.join(RES, 'key_features.txt'), encoding='utf-8').read()
        checks = {'MATTR400', 'MATTR100', 'MTLD'}
        for block in re.split(r'\n(?====)', txt):
            m = re.match(r'=== (.+?) vs (.+?): (\d+) key features', block)
            if not m or m.group(1).startswith('Paired'):
                continue
            comp, ref = m.group(1), m.group(2).split(':')[0]
            col = f'd {comp} vs {ref}'
            exact = {f for f in a.index if f not in checks and abs(a.loc[f, col]) > 0.5}
            listed = {}
            for line in block.splitlines()[1:]:
                lm = re.match(r'\s+(\S+)\s+d = \S+ \[\S+, \S+\] ([*~])', line)
                if lm:
                    listed[lm.group(1)] = lm.group(2)
            self.assertEqual(set(listed), exact, col)
            for f, mark in listed.items():
                d, lo, hi, dl = a.loc[f, col], a.loc[f, col + ' CI low'], a.loc[f, col + ' CI high'], a.loc[f, f'delta {comp} vs {ref}']
                robust = (lo > 0.5 or hi < -0.5) and abs(dl) >= 0.33 and np.sign(dl) == np.sign(d)
                self.assertEqual(mark == '*', bool(robust), f'{col} {f}')

    def test_r_team_robustness(self):
        # team_robustness.R: recompute d and the jackknife for every row from the per-text data
        p = pd.read_csv(self.pt); tr = pd.read_csv(os.path.join(RES, 'team_robustness.csv'))
        A = p[p.corpus == 'Anthropic']; teams = sorted(A.team.unique())
        for _, row in tr.iterrows():
            ref = row['comparison'].split(' vs ')[1]; f = row['feature']; R_ = p.loc[p.corpus == ref, f]
            full = KF['cohens_d'](R_, A[f])
            v = np.array([KF['cohens_d'](R_, A.loc[A.team != t, f]) for t in teams])
            se = np.sqrt(6 / 7 * ((v - v.mean()) ** 2).sum())
            self.assertAlmostEqual(row['d'], full, places=9)
            self.assertAlmostEqual(row['jackknife lo'], full - tdist.ppf(0.975, 6) * se, places=9)

    def test_r_peer_lab_d(self):
        # peer_lab_checks.R: Anthropic vs each peer, MAT features, all posts
        p = pd.read_csv(self.pt); pl = pd.read_csv(os.path.join(RES, 'peer_lab_checks.csv'))
        pl = pl[(pl['tagger'] == 'MAT') & (~pl['without announcements'])]
        for _, row in pl.iterrows():
            for peer in ('DeepMind', 'OpenAI'):
                exact = KF['cohens_d'](p.loc[p.corpus == peer, row['variable']], p.loc[p.corpus == 'Anthropic', row['variable']])
                self.assertAlmostEqual(row[f'vs {peer}'], exact, places=9)

    def test_r_effect_sizes_equal_python(self):
        f = os.path.join(RES, 'effect_sizes_R.csv')
        if not os.path.exists(f):
            self.skipTest('effect_sizes_R.csv not made yet')
        e = pd.read_csv(f)
        a = pd.read_csv(os.path.join(RES, 'all_features.csv'), encoding='utf-8-sig').set_index('feature')
        py = [a.loc[r.feature, f'd {r.comparison}'] for r in e.itertuples()]
        diff = (e['d'] - pd.Series(py)).abs()
        self.assertLess(diff.max(), 1e-9)


if __name__ == '__main__':
    unittest.main()
