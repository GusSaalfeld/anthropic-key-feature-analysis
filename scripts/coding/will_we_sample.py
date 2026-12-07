"""Coded samples for two features whose function the themes assume (critique: themes 1 and 6).

  will  MAT's prediction modals (PRMD: will, would, shall, 'll, 'd): does *will* express the authors' predictive
        stance (theme 6), or describe what a model or tool does? 100 from Anthropic and, for comparison, 50 from
        the press releases.
  we    MAT's first-person pronouns (FPP1): who is "we" in Anthropic's articles - the authors, Anthropic as an
        organisation, or writer and reader together (theme 1, "first-hand reporting")? 100 from Anthropic and, for
        comparison, 50 from the press releases (added 2026-12-01).
Random samples of tokens (seed 2022) from MAT's tagged files, each with 25 tokens of context either side.
Writes will_we_sample.csv (with source) and will_we_coding_sheet.csv (blind: id, line, empty code column, in
random order) for a second coder; will_codebook.md and we_codebook.md have the codes.
"""
import glob, os, random
import pandas as pd

import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
HERE = os.path.join(paths.CODING, 'will-we')
ROOT = paths.ROOT
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
rng = random.Random(2022)


def hits(files, tag):
    out = []
    for f in files:
        toks = [l.split(' ')[0] for l in open(f, encoding='utf-8', errors='replace').read().split('\n') if l.strip()]
        words = [t.rsplit('_', 1)[0] for t in toks]
        tags = [t.rsplit('_', 1)[1] if '_' in t else '' for t in toks]
        for i, tg in enumerate(tags):
            if tg == tag:
                line = ' '.join(words[max(0, i - 25):i]) + ' [[' + words[i] + ']] ' + ' '.join(words[i + 1:i + 26])
                out.append({'article': os.path.basename(f).replace('_MAT.txt', ''), 'token': words[i], 'line': line})
    return out


anth = [f for t in TEAMS for f in glob.glob(os.path.join(paths.ANTHROPIC_TXT, t, 'MAT_*', '*_MAT.txt'))]
spr = glob.glob(os.path.join(paths.SPR, 'MAT_*', '*_MAT.txt'))
rows = []
for feature, corpus, files, tag, n in [('will', 'Anthropic', anth, 'PRMD', 100), ('will', 'SPR', spr, 'PRMD', 50),
                                       ('we', 'Anthropic', anth, 'FPP1', 100),
                                       ('we', 'SPR', spr, 'FPP1', 50)]:      # added 2026-12-01 (review point 8d); drawn last, so ids 1-250 are unchanged
    h = hits(files, tag)
    for x in rng.sample(h, n):
        rows.append({'feature': feature, 'corpus': corpus, **x, 'population': len(h)})
S = pd.DataFrame(rows)
S.insert(0, 'id', range(1, len(S) + 1))
S.to_csv(os.path.join(HERE, 'will_we_sample.csv'), index=False, encoding='utf-8-sig')
blind = S[['id', 'feature', 'line']].sample(frac=1, random_state=2022).assign(code='')
blind.to_csv(os.path.join(HERE, 'will_we_coding_sheet.csv'), index=False, encoding='utf-8-sig')
print(S.groupby(['feature', 'corpus']).agg(n=('id', 'size'), population=('population', 'first')))
print(S.groupby(['feature', 'corpus'])['token'].apply(lambda s: s.str.lower().value_counts().to_dict()))
