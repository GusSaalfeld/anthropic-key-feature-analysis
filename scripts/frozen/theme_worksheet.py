"""One-page worksheet for grouping key features into themes: every feature that is key (|d| > 0.5) for Anthropic
against science press releases (SPR) and/or student reports (MICUSP) - the chapter's two corpora.

Columns: d against each corpus with its status (* robust = 95% interval beyond 0.5 and |Cliff's delta| >= 0.33;
~ key but borderline or weak; blank = not key), where Anthropic sits relative to the two corpora, the feature's
place in Biber's (1988) dimensions (as MAT computes them), the chapter's theme if it is one of its 22 features,
notes, and an empty column for the analyst's own theme.
Writes "key feature results/theme worksheet.md" and ".csv". Run after key_features.py.
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'key feature results')
f = pd.read_csv(os.path.join(RES, 'all_features.csv')).set_index('feature')

NAMES = {'FPP1': 'first-person pronouns', 'SPP2': 'second-person pronouns', 'TPP3': 'third-person pronouns', 'PIT': 'pronoun it',
         'DEMP': 'demonstrative pronouns', 'INPR': 'indefinite pronouns', '[CONT]': 'contractions', 'RB': 'adverbs', 'EMPH': 'emphatics',
         '[PROD]': 'pro-verb do', '[STPR]': 'stranded prepositions', '[WHCL]': 'wh-clauses', '[WHQU]': 'wh-questions', 'VBD': 'past tense',
         'VPRT': 'present tense', '[PEAS]': 'perfect aspect', 'TIME': 'time adverbials', 'PLACE': 'place adverbials',
         'COND': 'conditional clauses', 'CONC': 'concessive subordinators', 'OSUB': 'other subordinators', 'CAUS': 'causative subordinators',
         'POMD': 'possibility modals', 'PRMD': 'prediction modals', 'NEMD': 'necessity modals', '[BEMA]': 'be as main verb',
         'PRED': 'predicative adjectives', 'XX0': 'negation', '[SMP]': 'seem/appear', 'THVC': 'that-clauses after verbs',
         'THAC': 'that-clauses after adjectives', '[THATD]': 'omitted that', 'TOBJ': 'that-relatives (object)', 'TSUB': 'that-relatives (subject)',
         '[PRIV]': 'private verbs (think, find)', '[PUBV]': 'public verbs (say, report)', '[SUAV]': 'suasive verbs (ask, require)',
         'nn_all_st': 'all nouns', 'nn_common': 'common nouns', 'nn_proper': 'proper nouns', 'nn_place': 'place nouns', 'NOMZ': 'nominalisations',
         'GER': 'gerunds', 'PIN': 'prepositions', 'PHC': 'phrasal coordination', 'ANDC': 'clausal coordination', 'JJ': 'attributive adjectives',
         'AWL': 'word length', 'TTR': 'lexical diversity (TTR)', 'MATTR400': 'lexical diversity (MATTR)', '[PASS]+[BYPA]': 'passives (all)', '[BYPA]': 'by-passives',
         '[WZPAST]': 'past-participle clauses', '[WZPRES]': 'present-participle relatives', '[PRESP]': 'present-participle clauses',
         'all_def_art': 'definite article the', 'CONJ': 'linking adverbials', 'DWNT': 'downtoners', 'AMP': 'amplifiers', 'EX': 'existential there',
         'SYNE': 'synthetic negation (no, neither)', 'TO': 'to-infinitives', 'vb_comm': 'communication verbs', 'jj_time': 'time adjectives',
         '[PIRE]': 'pied-piping relatives', '[SPAU]': 'split auxiliaries', '[WHOBJ]': 'wh-relatives (object)', '[WHSUB]': 'wh-relatives (subject)',
         'DEMO': 'demonstratives', 'HDG': 'hedges', 'DPAR': 'discourse particles', 'QUAN': 'quantifiers'}
# duplicates of other rows (kept out so no feature is counted twice): MAT's nouns (= all nouns), short passives
# (= 90% of all passives), the combined modal count (the three modal types are listed separately)
SKIP = {'NN', '[PASS]', 'POMD+NEMD+PRMD', 'Tokens', 'MATTR400', 'MATTR100', 'MTLD'}   # lexical diversity: MAT's TTR only
# (since 2026-12-02; MATTR and MTLD are not tagger output and are reported as a check in key_features.txt)
# Biber (1988) dimension membership, as in MAT's calc_dimensions.pl (+ / - = side of the dimension)
DIM = {}
# exactly MAT 1.3.3's lists (analyse_mat.py, from calc_dimensions.pl). All nouns stands in for MAT's NN;
# passives (all) for MAT's [PASS], which is 90% of them.
for d, (pos, neg) in {1: (['[PRIV]', '[THATD]', '[CONT]', 'VPRT', 'SPP2', '[PROD]', 'XX0', 'DEMP', 'EMPH', 'FPP1', 'PIT', '[BEMA]',
                           'CAUS', 'DPAR', 'INPR', 'AMP', 'POMD', 'ANDC', '[STPR]'],
                          ['NN', 'AWL', 'PIN', 'TTR', 'MATTR400', 'JJ', 'nn_all_st']),
                      2: (['VBD', 'TPP3', '[PEAS]', '[PUBV]', 'SYNE', '[PRESP]'], []),
                      3: (['[WHOBJ]', '[WHSUB]', 'PHC', 'NOMZ'], ['TIME', 'PLACE', 'RB']),
                      4: (['TO', 'PRMD', '[SUAV]', 'COND', 'NEMD', '[SPAU]'], []),
                      5: (['CONJ', '[PASS]', '[PASS]+[BYPA]', '[WZPAST]', 'OSUB'], []),
                      6: (['THVC', 'DEMO'], [])}.items():
    for x in pos:
        DIM.setdefault(x, []).append(f'D{d}+')
    for x in neg:
        DIM.setdefault(x, []).append(f'D{d}-')
CHAPTER = {'[PUBV]': 'Reports of past events (SPR)', 'vb_comm': 'Reports of past events (SPR)', 'VBD': 'Reports of past events (SPR)',
           'nn_all_st': 'Reports of past events (SPR)', 'nn_proper': 'Reports of past events (SPR)', 'nn_common': 'Reports of past events (SPR)',
           'AWL': 'Information density (SPR)', 'TTR': 'Information density (SPR)', 'jj_time': 'Timeliness (SPR)',
           'PRMD': 'Expression of stance (students)', 'NEMD': 'Expression of stance (students)', 'POMD': 'Expression of stance (students)',
           '[BEMA]': 'Expression of stance (students)', 'PRED': 'Expression of stance (students)', 'VPRT': 'Expression of stance (students)',
           '[PASS]+[BYPA]': 'Scientific style (students)', 'all_def_art': 'Scientific style (students)',
           'CONJ': 'Coherence and arguments (students)', 'COND': 'Coherence and arguments (students)', 'OSUB': 'Coherence and arguments (students)',
           'nn_place': 'Writing prompt (students)'}
NOTES = {'nn_proper': '"AI" tagged as proper noun; names here are models, not people', '[PUBV]': '"write" mostly = writing code',
         'vb_comm': '"write" (code), "ask" (a model)', 'PLACE': '"across" mostly non-spatial (across runs/tasks)',
         'nn_place': '"environment" mostly software',
         'TTR': "MAT's TTR, texts of 400+ words; MATTR and MTLD (check, not tagger output) agree in direction",
         'nn_common': 'subset of all nouns', 'FPP1': 'shared with DeepMind (+0.11)', '[PRESP]': 'also a language-model marker (Reinhart et al.)',
         'all_def_art': 'partly follows from fewer nouns', 'PIT': 'often refers to Claude / the model'}


def status(comp, ref, x):
    c = f'd {comp} vs {ref}'
    d, lo, hi, dl = f.loc[x, c], f.loc[x, c + ' CI low'], f.loc[x, c + ' CI high'], f.loc[x, f'delta {comp} vs {ref}']
    if abs(d) <= 0.5:
        return d, ''
    robust = (lo > 0.5 or hi < -0.5) and abs(dl) >= 0.33 and np.sign(dl) == np.sign(d)
    return d, '*' if robust else '~'


rows = []
for x in f.index:
    if x in SKIP:
        continue
    ds, ss = status('Anthropic', 'SPR', x)
    dm, sm = status('Anthropic', 'MICUSP', x)
    if not (ss or sm):
        continue
    ks, km = bool(ss), bool(sm)
    if ks and km and np.sign(ds) == np.sign(dm):
        where = ('more' if ds > 0 else 'less') + ' than both'
    elif ks and km:
        where = 'between: ' + ('more than SPR, less than students' if ds > 0 else 'less than SPR, more than students')
    elif ks:
        where = ('more' if ds > 0 else 'less') + ' than SPR' + (' (students similar)' if abs(dm) <= 0.2 else '')
    else:
        where = ('more' if dm > 0 else 'less') + ' than students' + (' (SPR similar)' if abs(ds) <= 0.2 else '')
    rows.append({'feature': NAMES.get(x, x), 'code': x, 'vs SPR': f'{ds:+.2f}{ss}', 'vs students': f'{dm:+.2f}{sm}',
                 'Anthropic is': where, 'Biber dims': ' '.join(DIM.get(x, [])), 'chapter theme': CHAPTER.get(x, ''),
                 'notes': NOTES.get(x, ''), 'your theme': '', '_sort': (-(abs(ds) * ks + abs(dm) * km))})
w = pd.DataFrame(rows).sort_values(['Anthropic is', '_sort']).drop(columns='_sort')
w.to_csv(os.path.join(RES, 'theme worksheet.csv'), index=False, encoding='utf-8-sig')

md = ['# Theme worksheet: Anthropic\'s key features against the chapter\'s two corpora', '',
      f'{len(w)} features with |d| > 0.5 against science press releases (SPR) and/or student reports (MICUSP). '
      'Positive d = more frequent in Anthropic. `*` robust (95% interval beyond 0.5 and Cliff\'s delta >= 0.33); '
      '`~` key but borderline or weak. Biber dims: the feature\'s dimension in Biber (1988) and side (D1- = informational, '
      'D1+ = involved, D2 = narrative, D3+ = explicit reference, D4 = persuasion, D5 = abstract, D6 = elaboration). '
      'Co-occurrence across the articles: `key feature results/cooccurrence/`. Examples: `feature_examples.txt`.', '',
      '| Feature | vs SPR | vs students | Anthropic is | Biber | Chapter theme | Notes | Your theme |',
      '|---|---|---|---|---|---|---|---|']
for _, r in w.iterrows():
    md.append(f'| {r["feature"]} | {r["vs SPR"]} | {r["vs students"]} | {r["Anthropic is"]} | {r["Biber dims"]} | '
              f'{r["chapter theme"]} | {r["notes"]} | |')
md += ['', 'Left out to avoid double counting: MAT\'s noun count (= all nouns), short passives (= 90% of all passives), the '
       'combined modal count (the three modal types are listed).']
open(os.path.join(RES, 'theme worksheet.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
