"""Tables for the draft themes: every theme feature as measured by both taggers (MAT and MFTE), side by side.
Reads key feature results/all_features.csv and paired_article_vs_paper.csv (MAT; plus the three semantic classes
the main analysis takes from MFTE) and proposals/mfte/mfte_all_features.csv (MFTE). Writes
key feature results/theme tables.md.   Run after key_features.py and proposals/mfte/mfte_key_features.py.

d = Cohen's d, positive = more in Anthropic. * = robust (95% interval beyond 0.5 and |Cliff's delta| >= 0.33);
~ = key (|d| > 0.5) but borderline or weak; no mark = not key. "-" = the tagger does not count this feature.
Tests (DeepMind, OpenAI, 2024-25, own paper) are MAT's where MAT counts the feature, otherwise MFTE's (marked m).
Checks (MAT features key against that corpus; "ok" = passes all three that apply):
  L = falls below 0.5 when every text is cut to one random 400-word window (validation T3; 19 headline features only)
  T = falls below 0.5 when one research team is left out (team_robustness.csv)
  J = the team-jackknife 95% interval is not wholly beyond 0.5 (team_robustness.csv; with 7 teams the jackknife is
      wider and more cautious than the bootstrap behind "*", so "*" without J is robust by both)
  H = near the cut-off in half-samples: key in both halves in fewer than 80% of 1,000 random half-samples
      (split_half.csv)
"""
import os
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'key feature results')
A = pd.read_csv(os.path.join(RES, 'all_features.csv')).set_index('feature')
P = pd.read_csv(os.path.join(RES, 'paired_article_vs_paper.csv')).set_index('feature')
M = pd.read_csv(os.path.join(HERE, 'proposals', 'mfte', 'mfte_all_features.csv')).set_index('feature')
MAIN_FROM_MFTE = {'vb_comm': 'COMM', 'nn_place': 'NNPLACE', 'jj_time': 'JJTIME'}
W = pd.read_csv(os.path.join(RES, 'validation', 'T3_length_windows.csv')).set_index('feature')
TR = pd.read_csv(os.path.join(RES, 'team_robustness.csv'))
SH = pd.read_csv(os.path.join(RES, 'split_half.csv'))


def checks(f, comp):
    """Flags for a MAT feature that is key against comp (SPR or MICUSP); '' if not key or not a MAT feature."""
    if f is None or f not in A.index or not abs(A.loc[f, f'd Anthropic vs {comp}']) > 0.5:
        return ''
    full = A.loc[f, f'd Anthropic vs {comp}']; flags = []
    if f in W.index and not (abs(W.loc[f, f'Anthropic vs {comp} window']) > 0.5 and W.loc[f, f'Anthropic vs {comp} window'] * full > 0):
        flags.append('L')
    t = TR[(TR['feature'] == f) & (TR['comparison'] == f'Anthropic vs {comp}')]
    if len(t) and t['verdict'].iloc[0] != 'holds':
        flags.append('T')
    if len(t) and not bool(t['jackknife beyond 0.5'].iloc[0]):
        flags.append('J')
    h = SH[(SH['MAT'] == f) & (SH['vs'] == comp)]
    if len(h) and h['% random splits both halves key'].iloc[0] < 80:
        flags.append('H')
    return ','.join(flags) or 'ok'


# (label, MAT feature, MFTE feature, note)
THEMES = [
    ('1. First-hand reporting', [
        ('first-person pronouns', 'FPP1', 'PP1all', ''), ('proper nouns', 'nn_proper', 'NNP', ''),
        ('public verbs', '[PUBV]', None, ''), ('activity verbs, % of verbs', None, 'ACTshare', 'doing rather than saying')]),
    ('2. Conversational involvement', [
        ('contractions', '[CONT]', 'CONT', ''), ('adverbs', 'RB', 'RB', ''), ('clausal and', 'ANDC', None, ''),
        ('pro-verb do', '[PROD]', None, ''), ('pronoun it', 'PIT', 'PIT', ''),
        ('stranded prepositions', '[STPR]', 'STPR', 'taggers count differently (per-text r 0.55)'),
        ('indefinite pronouns', 'INPR', 'QUPR', 'taggers count differently (r 0.24)'), ('wh-clauses', '[WHCL]', 'WHSC', ''),
        ('omitted that', '[THATD]', 'THATD', ''), ('private verbs', '[PRIV]', None, ''), ('demonstrative pronouns', 'DEMP', None, ''),
        ('imperatives', None, 'VIMP', '62% address the reader (100 coded)')]),
    ('3. Less nominal, more clausal wording', [
        ('all nouns', 'nn_all_st', 'NN', ''), ('prepositions', 'PIN', 'IN', ''), ('attributive adjectives', 'JJ', 'JJAT', ''),
        ('phrasal coordination', 'PHC', None, ''), ('nominalisations', 'NOMZ', 'NOMZall', "MFTE: Biber's rule on MFTE's nouns"),
        ('finite verbs', None, 'VBfinite', ''), ("lexical verbs (Biber 2006 classes)", None, 'VBclass', ''),
        ('activity verbs', None, 'ACT', 'mostly verb density'), ('lexical density', None, 'LDE', 'a summary measure')]),
    ('4. Varied vocabulary in short words', [
        ('lexical diversity (TTR)', 'TTR', None, "MAT's TTR: different words in the first 400 (texts of 400+ words); "
         'MATTR400 check, not tagger output, in key_features.txt'), ('word length', 'AWL', 'AWL', '')]),
    ('5. No "scientific style"', [
        ('all passives', '[PASS]+[BYPA]', 'PASSall', ''), ('agentless passives', '[PASS]', 'PASS', ''),
        ('definite article the', 'all_def_art', None, "counted in MAT's tagged text"), ('by-passives', '[BYPA]', None, ''),
        ('past-participle clauses', '[PASTP]', None, '')]),
    ('6. Predictive, not prescriptive, stance', [
        ('prediction modals', 'PRMD', 'MDPREDall', ''), ('negation', 'XX0', 'XX0', ''), ('suasive verbs', '[SUAV]', None, ''),
        ('present tense', 'VPRT', 'VPRT', ''), ('necessity modals', 'NEMD', 'MDNE', ''), ('be as main verb', '[BEMA]', 'BEMA', ''),
        ('private verbs', '[PRIV]', None, '')]),
    ('7. Not argued like a student report', [
        ('necessity modals', 'NEMD', 'MDNE', ''), ('linking adverbials', 'CONJ', None, ''), ('concessive subordinators', 'CONC', 'CONC', ''),
        ('existential there', 'EX', 'EX', ''), ('nominalisations', 'NOMZ', 'NOMZall', ''), ('be as main verb', '[BEMA]', 'BEMA', ''),
        ('by-passives', '[BYPA]', None, '')]),
    ('Ungrouped', [
        ('emphatics', 'EMPH', 'EMPH', '82% more/most in MAT'), ('common nouns', 'nn_common', 'NNcommon', ''),
        ('place nouns', None, 'nn_place', 'main analysis: MFTE'), ('place adverbials', 'PLACE', 'PLACE', 'taggers count differently (r 0.53)'),
        ('time adverbials', 'TIME', 'TIME', ''), ('communication verbs', None, 'vb_comm', 'main analysis: MFTE'),
        ('time adjectives', None, 'jj_time', 'main analysis: MFTE'), ('hedges', 'HDG', 'HDG', ''),
        ('because', 'CAUS', 'CUZ', 'taggers count differently (r 0.65)'), ('wh-questions', '[WHQU]', 'WHQU', ''),
        ('yes/no questions', None, 'YNQU', ''), ('to-infinitives', 'TO', None, ''), ('that-clauses after verbs', 'THVC', None, ''),
        ('present-participle clauses', '[PRESP]', None, ''), ('that-relatives', 'TOBJ', 'THRC', 'MAT: object position only')]),
    ('Features only MFTE counts', [
        ('quantifiers', None, 'QUAN', ''), ('  of which each/every', None, 'QUANeach', ''), ('  other quantifiers', None, 'QUANother', ''),
        ('progressive aspect', None, 'PROG', ''), ('aspectual verbs', None, 'ASPECT', ''), ('relational adjectives', None, 'JJREL', '')]),
]


def mat_cell(f, comp):
    if f is None or f not in A.index:
        return '-'
    col = f'd Anthropic vs {comp}'
    d, lo, hi, dl = A.loc[f, col], A.loc[f, col + ' CI low'], A.loc[f, col + ' CI high'], A.loc[f, f'delta Anthropic vs {comp}']
    mark = ('*' if ((lo > 0.5) or (hi < -0.5)) and abs(dl) >= 0.33 else '~') if abs(d) > 0.5 else ''
    return f'{d:+.2f}{mark}'


def mfte_cell(f, comp):
    if f in MAIN_FROM_MFTE:                                  # main analysis value (source: MFTE)
        return mat_cell(f, comp)
    if f is None or f not in M.index:
        return '-'
    k = M.loc[f, f'key Anthropic vs {comp}']
    return f'{M.loc[f, f"d Anthropic vs {comp}"]:+.2f}{k if isinstance(k, str) else ""}'


PB = pd.read_csv(os.path.join(RES, 'prespecified_checks.csv'))                  # MFTE d vs OpenAI (check B)
PB = PB[PB['check'] == 'B'].drop_duplicates('MFTE').set_index('MFTE')['d vs OpenAI']


def test_cells(mat, mf):
    out = []
    for comp in ['DeepMind', 'OpenAI', 'Anthropic 2024-25']:
        col = f'd Anthropic vs {comp}'
        if col in A.columns and (mat in A.index or mat in MAIN_FROM_MFTE.values()):
            out.append(f'{A.loc[mat, col]:+.2f}')
        elif col in A.columns and mf in MAIN_FROM_MFTE:
            out.append(f'{A.loc[mf, col]:+.2f}')
        elif comp == 'OpenAI' and mf in PB.index:
            out.append(f'{PB[mf]:+.2f}m')
        elif mf in M.index and col in M.columns:
            out.append(f'{M.loc[mf, col]:+.2f}m')
        else:
            out.append('-')
    key = mat if mat in P.index else (mf if mf in MAIN_FROM_MFTE and mf in P.index else None)
    if key:
        out.append(f'{P.loc[key, "d_av"]:+.2f} ({int(P.loc[key, "pairs article higher"])}/{int(P.loc[key, "pairs"])})')
    elif mf in M.index:
        out.append(f'{M.loc[mf, "paired d (article vs paper)"]:+.2f} ({M.loc[mf, "pairs article higher"]})m')
    else:
        out.append('-')
    return out


L = ['# Theme tables: both taggers', '', __doc__.split('d = Cohen')[1].join(['d = Cohen', '']).strip(), '']
for theme, rows in THEMES:
    L += [f'## {theme}', '', '| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for label, mat, mf in ((r[0], r[1], r[2]) for r in rows):
        note = next(r[3] for r in rows if r[0] == label)
        t = test_cells(mat, mf)
        L.append(f'| {label} | {mat_cell(mat, "SPR")} | {mfte_cell(mf, "SPR")} | {mat_cell(mat, "MICUSP")} | '
                 f'{mfte_cell(mf, "MICUSP")} | {checks(mat, "SPR") or "-"} / {checks(mat, "MICUSP") or "-"} | {t[0]} | {t[1]} | {t[2]} | {t[3]} | {note} |')
    L.append('')
open(os.path.join(RES, 'theme tables.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
