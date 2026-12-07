"""Sensitivity of five key features to word senses found in the qualitative review (feature_examples.txt).
Each feature is recomputed without the forms that, in the Anthropic texts, mostly carry a different sense:
  [PUBV], vb_comm  "write, writes, writing, wrote, written" (mostly writing code, firmware or memory) and,
                   for vb_comm, "ask" forms too (mostly prompting a model, or survey questions)
  PLACE            "across" (mostly non-spatial: "across runs", "across tasks")
  nn_proper        "AI" (the tagger tags it NNP, as it does other acronyms such as HIV)
  nn_place         "environment(s), state(s), field(s)" (software environments, model states, fields of study)
The main analysis is NOT changed (the taggers' behaviour is part of the method); this shows which findings
depend on these senses. Writes "key feature results/review_sensitivity.txt".  Run:  python review_sensitivity.py
"""
import glob, os
import numpy as np

R = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(R, 'key_features.py'), encoding='utf-8').read()
exec(src[src.index('PUNCT = {'):src.index('def st_features')])         # same punctuation tags as key_features.py
import mfte_tags                                  # communication verbs and place nouns: MFTE (as key_features.py)
MFTE_NAME = {'Anthropic': 'anthropic', 'SPR': 'spr', 'MICUSP': 'micusp'}
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
DIRS = {'Anthropic': [os.path.join(R, 'txt', t) for t in TEAMS],
        'SPR': [os.path.join(R, 'comparison', 'eurekalert')], 'MICUSP': [os.path.join(R, 'comparison', 'micusp')]}
WRITE = {'write', 'writes', 'writing', 'wrote', 'written'}
ENV = {'environment', 'environments', 'state', 'states', 'field', 'fields'}
FEATS = ['[PUBV]', '[PUBV] without write', 'vb_comm', 'vb_comm without write/ask', 'PLACE', 'PLACE without across',
         'nn_proper', 'nn_proper without AI', 'nn_place', 'nn_place without environment/state/field']

rates = {}
for c, ds in DIRS.items():
    r = {k: [] for k in FEATS}
    for d in ds:
        for f in sorted(glob.glob(os.path.join(d, 'MAT_*', '*_MAT.txt'))):        # MAT features, per 100 words
            toks = [l.split(' ') for l in open(f, encoding='utf-8', errors='replace').read().split('\n') if l.strip()]
            n = sum(any(ch.isalnum() for ch in t[0].rpartition('_')[0]) for t in toks)
            pub = [t[0].rpartition('_')[0].lower() for t in toks if '[PUBV]' in t[1:]]
            pl = [t[0].rpartition('_')[0].lower() for t in toks if t[0].endswith('_PLACE')]
            r['[PUBV]'].append(100 * len(pub) / n)
            r['[PUBV] without write'].append(100 * sum(w not in WRITE for w in pub) / n)
            r['PLACE'].append(100 * len(pl) / n)
            r['PLACE without across'].append(100 * sum(w != 'across' for w in pl) / n)
        for f in sorted(glob.glob(os.path.join(d, 'ST_*', 'ST_*.txt'))):           # Stanford-tag features, per 1,000
            ws = [(w.lower(), tag) for w, _, tag in (t.rpartition('_') for t in
                  open(f, encoding='utf-8', errors='replace').read().split())
                  if w and tag not in PUNCT and any(ch.isalnum() for ch in w)]
            n = len(ws)
            prop = [w for w, t in ws if t in ('NNP', 'NNPS')]
            r['nn_proper'].append(1000 * len(prop) / n)
            r['nn_proper without AI'].append(1000 * sum(w != 'ai' for w in prop) / n)
    nw = mfte_tags.words(MFTE_NAME[c])                                           # MFTE tags, per 1,000 words
    for text, toks in mfte_tags.tagged_texts(MFTE_NAME[c]):
        n = nw[text] or 1
        place = [w.lower() for w, tags in toks if 'NNPLACE' in tags]
        comm = [w.lower() for w, tags in toks if 'COMM' in tags]
        r['nn_place'].append(1000 * len(place) / n)
        r['nn_place without environment/state/field'].append(1000 * sum(w not in ENV for w in place) / n)
        r['vb_comm'].append(1000 * len(comm) / n)
        r['vb_comm without write/ask'].append(1000 * sum(w not in WRITE and not w.startswith('ask') for w in comm) / n)
    rates[c] = {k: np.array(v) for k, v in r.items()}


def d(x, y):
    return (y.mean() - x.mean()) / np.sqrt((x.std(ddof=1) ** 2 + y.std(ddof=1) ** 2) / 2)


lines = [__doc__.split('The main analysis')[0].rstrip(), '', "Cohen's d (chapter's formula), with and without those forms:",
         f'{"feature":42} {"SPR vs MICUSP":>14} {"Anthropic vs SPR":>17} {"Anthropic vs MICUSP":>20}']
for k in FEATS:
    lines.append(f'{k:42} {d(rates["MICUSP"][k], rates["SPR"][k]):+14.2f} {d(rates["SPR"][k], rates["Anthropic"][k]):+17.2f}'
                 f' {d(rates["MICUSP"][k], rates["Anthropic"][k]):+20.2f}')
open(os.path.join(R, 'key feature results', 'review_sensitivity.txt'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
