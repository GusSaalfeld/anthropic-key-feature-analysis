"""MFTE trial (proposal, not part of the main analysis): key feature analysis on MFTE 1.6.0.2's features, with
the same method as key_features.py (the chapter's Cohen's d, |d| > 0.5, bootstrap 95% CIs clustered by team for
Anthropic corpora, Cliff's delta). Reads proposals/mfte/output/<corpus>/Statistics/counts_word-based_normed.csv
(MFTE's per-100-words table, converted to per 1,000 words as in the chapter; d and Cliff's delta do not depend on
the base). MFTE's default "mixed" table is not used: it normalises noun classes per 100 nouns, verb classes per
100 verbs and so on, a different denominator from the chapter's. Writes mfte_all_features.csv and mfte_report.txt.

Sections of the report:
  A. Tagger cross-check: MFTE's versions of features MAT also counts, against MAT's d.
  B. The chapter's key features measured with MFTE (where MFTE has them).
  C. Consistency with the chapter: MFTE features key for press releases vs students that the chapter did not report.
  D. MFTE features MAT does not have that are key for Anthropic against press releases and/or student reports,
     with the same tests as the main analysis (DeepMind, the earlier year, the paired papers).
"""
import glob, os, re
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
EARLIER = os.path.join(os.path.dirname(ROOT), 'Anthropic corpus 2024-25')
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
KEY, B, SEED = 0.5, 2000, 2022

LABEL = {
    # simple tagset
    'AWL': 'word length', 'TTR': 'type-token ratio (first 400 words)', 'LDE': 'lexical density', 'ABLE': 'able to',
    'AMP': 'amplifiers', 'ASPECT': 'aspectual verbs', 'BEMA': 'be as main verb', 'CC': 'coordinating conjunctions',
    'CD': 'numbers', 'CONC': 'concessive subordinators', 'COND': 'conditional subordinators', 'CONT': 'contractions',
    'CUZ': 'causal subordinators (because)', 'DEMO': 'demonstratives', 'DOAUX': 'do as auxiliary', 'DT': 'determiners',
    'DWNT': 'downtoners', 'ELAB': 'elaborating conjunctions', 'EMPH': 'emphatics', 'EX': 'existential there',
    'FREQ': 'frequency adverbs', 'HDG': 'hedges', 'IN': 'prepositions', 'JJAT': 'attributive adjectives',
    'JJPR': 'predicative adjectives', 'MDCA': 'can', 'MDCO': 'could', 'MDMM': 'may/might', 'MDNE': 'necessity modals',
    'MDWO': 'would', 'MDWS': 'will/shall', 'NCOMP': 'noun compounds', 'NN': 'all nouns (common + proper)',
    'NNcommon': 'common nouns (all nouns minus proper)', 'PASS': 'passives (short)',
    'PEAS': 'perfect aspect', 'PGET': 'get-passives', 'PIT': 'pronoun it', 'PLACE': 'place adverbials',
    'POS': 'possessive s', 'PP1P': 'we/us/our', 'PP1S': 'I/me/my', 'PP2': 'you/your', 'PP3t': 'third-person pronouns',
    'PROG': 'progressive aspect', 'QUAN': 'quantifiers', 'QUPR': 'quantifier pronouns', 'RB': 'adverbs',
    'RP': 'particles', 'SPLIT': 'split infinitives/auxiliaries', 'STPR': 'stranded prepositions',
    'THATD': 'omitted that', 'THRC': 'that-relatives', 'THSC': 'that-clauses', 'TIME': 'time adverbials', 'URL': 'URLs',
    'VBD': 'past tense', 'VBG': '-ing forms', 'VBN': 'past participles', 'VIMP': 'imperatives', 'VPRT': 'present tense',
    'WHQU': 'wh-questions', 'WHSC': 'wh-clauses', 'XX0': 'negation', 'YNQU': 'yes/no questions',
    # extended tagset (Biber 2006 semantic classes and stance constructions)
    'ACT': 'activity verbs', 'CAUSE': 'causative verbs', 'COMM': 'communication verbs', 'EXIST': 'existence verbs',
    'MENTAL': 'mental verbs', 'OCCUR': 'occurrence verbs', 'COMPAR': 'comparatives', 'SUPER': 'superlatives',
    'INother': 'other prepositions', 'JJATother': 'other attributive adjectives', 'JJCOLR': 'colour adjectives',
    'JJEPSTother': 'epistemic adjectives', 'JJEVAL': 'evaluative adjectives', 'JJPRother': 'other predicative adjectives',
    'JJREL': 'relational adjectives', 'JJSIZE': 'size adjectives', 'JJTIME': 'time adjectives',
    'JJTOPIC': 'topical adjectives', 'MDPOSSCall': 'possibility modals (all)', 'MDPREDall': 'prediction modals (all)',
    'NNABSPROC': 'abstract/process nouns', 'NNCOG': 'cognitive nouns', 'NNCONC': 'concrete nouns',
    'NNGRP': 'group/institution nouns', 'NNHUMAN': 'human nouns', 'NNP': 'proper nouns', 'NNPLACE': 'place nouns',
    'NNQUANT': 'quantity nouns', 'NNTECH': 'technical nouns', 'NNother': 'other nouns',
    'NOMZ': 'nominalisations outside noun classes (MFTE NOMZ)', 'NOMZall': 'nominalisations (all -tion/-ment/-ness/-ity)',
    'NSTNCother': 'other stance nouns', 'PASSall': 'all passives', 'PP1all': 'first person (all)',
    'PP3all': 'third person (all)', 'PrepNSTNC': 'stance noun + preposition', 'RATT': 'attitude adverbs',
    'RBother': 'other adverbs', 'RFACT': 'factive (certainty) adverbs', 'RNONFACT': 'non-factive adverbs',
    'RLIKELY': 'likelihood adverbs', 'RSTNCall': 'stance adverbs (all)', 'THRCother': 'other that-relatives',
    'THSCother': 'other that-clauses', 'ThJFCT': 'that-clause after factive adjective',
    'ThJSTNCall': 'that-clause after stance adjective (all)', 'ThSTNCall': 'stance that-clauses (all)',
    'ThVATT': 'that-clause after attitude verb', 'ThVCOMM': 'that-clause after communication verb',
    'ThVFCT': 'that-clause after factive verb', 'ThVLIK': 'that-clause after likelihood verb',
    'ThVSTNCall': 'that-clause after stance verb (all)', 'ToJABL': 'to-clause after ability adjective',
    'ToJCRTN': 'to-clause after certainty adjective', 'ToJEVAL': 'to-clause after evaluative adjective',
    'ToJSTNCall': 'to-clause after stance adjective (all)', 'ToNSTNC': 'to-clause after stance noun',
    'ToSTNCall': 'stance to-clauses (all)', 'ToVDSR': 'to-clause after desire verb', 'ToVEFRT': 'to-clause after effort verb',
    'ToVMNTL': 'to-clause after mental verb', 'ToVPROB': 'to-clause after probability verb',
    'ToVSTNCall': 'to-clause after stance verb (all)', 'WHSCother': 'other wh-clauses',
    'WhVCOM': 'wh-clause after communication verb', 'WhVFCT': 'wh-clause after factive verb',
    'WhVLIK': 'wh-clause after likelihood verb', 'WhVSTNCall': 'wh-clause after stance verb (all)',
}
# MFTE features with a counterpart in the main analysis (MAT tag or extra feature in key_features.py)
MAT_TWIN = {'AWL': 'AWL', 'BEMA': '[BEMA]', 'CONT': '[CONT]', 'THATD': '[THATD]', 'XX0': 'XX0', 'EMPH': 'EMPH', 'AMP': 'AMP',
            'HDG': 'HDG', 'DWNT': 'DWNT', 'CONC': 'CONC', 'COND': 'COND', 'DEMO': 'DEMO', 'EX': 'EX', 'PIT': 'PIT',
            'PLACE': 'PLACE', 'TIME': 'TIME', 'RB': 'RB', 'STPR': '[STPR]', 'WHQU': '[WHQU]', 'PEAS': '[PEAS]',
            'JJAT': 'JJ', 'JJPR': 'PRED', 'NOMZall': 'NOMZ', 'PP2': 'SPP2', 'PP1all': 'FPP1', 'PP3all': 'TPP3', 'VBD': 'VBD',
            'VPRT': 'VPRT', 'PASS': '[PASS]', 'MDNE': 'NEMD', 'MDPREDall': 'PRMD', 'MDPOSSCall': 'POMD',
            'NN': 'nn_all_st', 'NNcommon': 'nn_common',   # MFTE's NN tags every noun, proper nouns too (Yersinia_NN NNP)
            'NNP': 'nn_proper', 'COMM': 'vb_comm', 'NNPLACE': 'nn_place', 'JJTIME': 'jj_time', 'IN': 'PIN',
            'WHSC': '[WHCL]', 'SPLIT': '[SPAU]', 'CUZ': 'CAUS', 'TTR': 'TTR',   # both TTRs: first 400 words
            'QUPR': 'INPR', 'PASSall': '[PASS]+[BYPA]', 'MD_all': 'POMD+NEMD+PRMD'}
# since 2026-11-29 the main analysis takes these three from MFTE itself, so they are not a cross-check
SAME_SOURCE = {'COMM', 'NNPLACE', 'JJTIME'}
# MFTE features that overlap a feature of the main analysis without being the same count (part of it, or a sum
# of several): reported in section D, but flagged, because they are not new information in the same way
OVERLAP = {'NOMZ': 'residual part of NOMZ (only nominalisations outside MFTE noun classes)', 'PP1P': 'part of FPP1',
           'VBfinite': 'sum of VPRT, VBD and modals (+ imperatives)', 'CC': 'PHC + ANDC', 'THSC': 'THVC + THAC', 'THRC': 'TSUB + TOBJ',
           'THRCother': 'TSUB + TOBJ', 'MDWO': 'part of PRMD', 'MDWS': 'part of PRMD', 'MDCA': 'part of POMD',
           'MDCO': 'part of POMD', 'MDMM': 'part of POMD', 'VBN': 'includes [PASTP], [WZPAST]',
           'VBG': 'includes GER, [PRESP], [WZPRES]', 'MENTAL': 'overlaps [PRIV]', 'DT': 'includes all_def_art',
           'PP1S': 'part of FPP1', 'ThVSTNCall': 'part of THVC', 'ThVFCT': 'part of THVC', 'ThVCOMM': 'part of THVC',
           'ThVLIK': 'part of THVC', 'ThVATT': 'part of THVC', 'THSCother': 'part of THVC + THAC',
           # MFTE's "other" tags are residuals: what is left of a class once its semantic sub-classes are tagged
           'JJATother': 'residual part of JJ', 'JJPRother': 'residual part of PRED', 'RBother': 'residual part of RB',
           'INother': 'residual part of PIN', 'NNother': 'residual part of nn_all_st', 'WHSCother': 'residual part of [WHCL]',
           'WhVSTNCall': 'part of [WHCL]', 'WhVFCT': 'part of [WHCL]', 'WhVCOM': 'part of [WHCL]', 'WhVLIK': 'part of [WHCL]',
           'WhVATT': 'part of [WHCL]'}
# MFTE features that the chapter reports only inside a broader feature
SUBSUMED = {'MDWS': 'mod_pred', 'MDWO': 'mod_pred'}
# the chapter's key features (SPR vs MICUSP, Figure 8.1) that MFTE measures
CHAPTER = [('vb_comm', 0.76, 'COMM'), ('nn_proper', 0.80, 'NNP'), ('nn_common', 0.62, 'NNcommon'), ('word_length', 0.79, 'AWL'),
           ('vb_past', 0.54, 'VBD'), ('tt_ratio', 0.53, 'TTR'), ('jj_time', 0.52, 'JJTIME'), ('sub_conj_cond', -0.53, 'COND'),
           ('jj_pred', -0.58, 'JJPR'), ('vb_be', -0.59, 'BEMA'), ('vb_present', -0.72, 'VPRT'), ('passive_all', -0.75, 'PASSall'),
           ('nn_place', -0.76, 'NNPLACE'), ('passive_short', -1.04, 'PASS'), ('mod_necess', -1.09, 'MDNE'),
           ('mod_pred', -1.28, 'MDPREDall'), ('mod_all', -0.90, 'MD_all')]


SUFFIX = re.compile(r'^[A-Za-z-]{5,}(tions?|ments?|ness|nesses|ity|ities)$', re.I)


def tagged_counts(name):
    """Counts per text that need the tagged files (summed over a text's parts):
    NOMZall - all -tion/-ment/-ness/-ity nouns (5+ letters). MFTE's own NOMZ is only added to nouns without
              another tag, so the many nominalisations in its noun classes (information, development,
              condition ...) are not NOMZ; this count matches MAT's NOMZ (Biber 1988).
    QUANeach - quantifiers each and every (distributive), the main source of Anthropic's quantifiers."""
    n = {}
    for f in glob.glob(os.path.join(HERE, 'output', name, 'MFTE_Tagged', '*.txt')):
        stem = re.sub(r'(__part\d+)?\.txt$', '', os.path.basename(f))
        k = n.setdefault(stem, {'NOMZall': 0, 'QUANeach': 0})
        for line in open(f, encoding='utf-8').read().split('\n'):
            bits = line.split(' ')
            if '_' in bits[0]:
                word, tag = bits[0].rsplit('_', 1)
                k['NOMZall'] += tag == 'NN' and bool(SUFFIX.match(word))
                k['QUANeach'] += ('QUAN' in bits[1:] or tag == 'QUAN') and word.lower() in ('each', 'every')
    return n


def load(name, team_of=None):
    f = os.path.join(HERE, 'output', name, 'Statistics', 'counts_word-based_normed.csv')
    if not os.path.exists(f):
        return None
    df = pd.read_csv(f).copy()
    df['Filename'] = df['Filename'].astype(str).str.replace(r'\.txt$', '', regex=True)
    rates = [c for c in df.columns if c not in ('Filename', 'Words', 'AWL', 'TTR', 'LDE')]
    df[rates] = df[rates] * 10          # per 100 words -> per 1,000 words, as in the chapter (d is unchanged)
    tc = tagged_counts(name)
    df = df.assign(**{c: [1000 * tc.get(s, {}).get(c, 0) / w for s, w in zip(df['Filename'], df['Words'])]
                      for c in ('NOMZall', 'QUANeach')}).copy()
    if team_of is not None:
        df['team'] = df['Filename'].map(team_of)
    return df


anth_team = {os.path.basename(p)[:-4]: t for t in TEAMS for p in glob.glob(os.path.join(ROOT, 'txt', t, '*.txt'))}
man = pd.read_csv(os.path.join(EARLIER, 'reference html', 'manifest.csv'))
early_team = {str(f)[:-5]: str(t).lower() for f, t in zip(man['file'].fillna(''), man['team'])}
C = {'Anthropic': load('anthropic', anth_team), 'SPR': load('spr'), 'MICUSP': load('micusp'), 'Papers': load('papers'),
     'DeepMind': load('deepmind'), 'Anthropic 2024-25': load('anthropic_2024_25', early_team)}
missing = [k for k, v in C.items() if v is None]
C = {k: v for k, v in C.items() if v is not None}
FEATS = sorted(set().union(*[set(v.columns) for v in C.values()]) - {'Filename', 'Words', 'team'})
for k in list(C):                                        # a tag absent from a corpus's table never occurred there
    v = C[k] = C[k].reindex(columns=list(C[k].columns) + [f for f in FEATS if f not in C[k].columns], fill_value=0.0).copy()
    v['MD_all'] = v[['MDCA', 'MDCO', 'MDMM', 'MDNE', 'MDWO', 'MDWS']].sum(axis=1)
    v['NNcommon'] = v['NN'] - v['NNP']
    v['QUANother'] = v['QUAN'] - v['QUANeach']
    v['VBfinite'] = v[['VPRT', 'VBD', 'VIMP', 'MDCA', 'MDCO', 'MDMM', 'MDNE', 'MDWO', 'MDWS']].sum(axis=1)
    v['VBclass'] = v[['ACT', 'COMM', 'MENTAL', 'CAUSE', 'OCCUR', 'EXIST', 'ASPECT']].sum(axis=1)
    v['ACTshare'] = (v['ACT'] / v['VBclass'].replace(0, np.nan)) * 100   # % of classified verbs (not per 1,000)
FEATS += ['MD_all', 'NNcommon', 'QUANother', 'VBfinite', 'VBclass', 'ACTshare']
LABEL.update({'MD_all': 'all modals', 'QUANeach': 'quantifiers each/every', 'QUANother': 'quantifiers other than each/every',
              'VBfinite': 'finite verbs (tenses, imperatives, modals)', 'VBclass': "lexical verbs in Biber's 2006 classes",
              'ACTshare': 'activity verbs as % of classified verbs'})


def d_vec(r, c):           # chapter's formula; r, c: 2-D arrays (texts x features); positive = more in c
    sd = np.sqrt((np.nanvar(r, axis=0, ddof=1) + np.nanvar(c, axis=0, ddof=1)) / 2)
    with np.errstate(divide='ignore', invalid='ignore'):
        return (np.nanmean(c, axis=0) - np.nanmean(r, axis=0)) / sd


def idx(df, rng):          # cluster bootstrap by team where teams are known, otherwise by text
    if 'team' in df and df['team'].notna().all():
        groups = [np.flatnonzero(df['team'].values == t) for t in df['team'].unique()]
        pick = rng.integers(0, len(groups), len(groups))
        return np.concatenate([rng.choice(groups[g], len(groups[g])) for g in pick])
    return rng.integers(0, len(df), len(df))


def cliffs(r, c):
    out = []
    for j in range(r.shape[1]):
        x, y = r[:, j], c[:, j]
        x, y = np.sort(x[~np.isnan(x)]), y[~np.isnan(y)]
        gt = np.searchsorted(x, y, side='left').sum(); lt = (len(x) - np.searchsorted(x, y, side='right')).sum()
        out.append((gt - lt) / (len(x) * len(y)) if len(x) and len(y) else np.nan)
    return np.array(out)


PAIRS = [('MICUSP', 'SPR'), ('SPR', 'Anthropic'), ('MICUSP', 'Anthropic'), ('Papers', 'Anthropic'),
         ('DeepMind', 'Anthropic'), ('Anthropic 2024-25', 'Anthropic')]
rng = np.random.default_rng(SEED)
res = pd.DataFrame({'feature': FEATS, 'label': [LABEL.get(f, f) for f in FEATS],
                    'in main analysis as': [MAT_TWIN.get(f, '') for f in FEATS],
                    'overlaps main analysis': [OVERLAP.get(f, '') for f in FEATS]})
for ref, comp in PAIRS:
    if ref not in C or comp not in C:
        continue
    R, Cc = C[ref][FEATS].to_numpy(float), C[comp][FEATS].to_numpy(float)
    d = d_vec(R, Cc)
    boots = np.array([d_vec(R[idx(C[ref], rng)], Cc[idx(C[comp], rng)]) for _ in range(B)])
    lo, hi = np.nanpercentile(boots, 2.5, axis=0), np.nanpercentile(boots, 97.5, axis=0)
    delta = cliffs(R, Cc)
    tag = f'{comp} vs {ref}'
    res[f'd {tag}'], res[f'lo {tag}'], res[f'hi {tag}'], res[f'delta {tag}'] = d, lo, hi, delta
    res[f'key {tag}'] = np.where(np.abs(d) > KEY, np.where(((lo > KEY) | (hi < -KEY)) & (np.abs(delta) >= 0.33), '*', '~'), '')
if 'Papers' in C:                                         # paired: each article against its own paper
    a = C['Anthropic'].set_index('Filename'); p = C['Papers'].set_index('Filename'); common = sorted(set(a.index) & set(p.index))
    A, P_ = a.loc[common, FEATS].to_numpy(float), p.loc[common, FEATS].to_numpy(float)
    res['paired d (article vs paper)'] = d_vec(P_, A)
    res['pairs article higher'] = [f'{int((A[:, j] > P_[:, j]).sum())}/{len(common)}' for j in range(len(FEATS))]
res.to_csv(os.path.join(HERE, 'mfte_all_features.csv'), index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------------------------------------------------
mat = pd.read_csv(os.path.join(ROOT, 'key feature results', 'all_features.csv')).set_index('feature')
r_ = res.set_index('feature')
L = []; w = L.append
w('MFTE 1.6.0.2 trial (extended tagset; Stanza POS tagging). PROPOSAL ONLY - nothing here is in the main analysis.')
w('Corpora: ' + ', '.join(f'{k} {len(v)}' for k, v in C.items()) + (f'; missing: {missing}' if missing else ''))
w("d = the chapter's Cohen's d, positive = more in the first-named corpus; * robust (95% CI beyond 0.5 and |Cliff's delta| >= 0.33), ~ key but borderline.\n")

w('A. TAGGER CROSS-CHECK: MFTE and the main analysis (MAT + word lists) on the same features')
for tag in ['SPR vs MICUSP', 'Anthropic vs SPR', 'Anthropic vs MICUSP']:
    rows = [(f, r_.loc[f, f'd {tag}'], mat.loc[m, f'd {tag}']) for f, m in MAT_TWIN.items()
            if f in r_.index and m in mat.index and f not in SAME_SOURCE]
    x, y = np.array([v[1] for v in rows]), np.array([v[2] for v in rows])
    ok = ~np.isnan(x) & ~np.isnan(y)
    same = lambda a, b: (abs(a) <= KEY and abs(b) <= KEY) or (abs(a) > KEY and abs(b) > KEY and np.sign(a) == np.sign(b))
    agree = sum(same(a, b) for a, b in zip(x[ok], y[ok]))
    w(f'  {tag:20} r = {np.corrcoef(x[ok], y[ok])[0, 1]:.2f} over {ok.sum()} features; same key/not-key verdict in {agree} of {ok.sum()}')
    split = [v for v in rows if not np.isnan(v[1]) and not np.isnan(v[2]) and not same(v[1], v[2])]
    if split:
        w('    different verdict: ' + '; '.join(f'{LABEL[f]} MFTE {a:+.2f} vs main {b:+.2f}' for f, a, b in split))
    big = sorted([v for v in rows if abs(v[1] - v[2]) >= 0.4 and v not in split], key=lambda v: -abs(v[1] - v[2]))
    if big:
        w('    same verdict, d differs by 0.4 or more: ' + '; '.join(f'{LABEL[f]} MFTE {a:+.2f} vs main {b:+.2f}' for f, a, b in big))

w("\nB. THE CHAPTER'S KEY FEATURES MEASURED WITH MFTE (SPR vs MICUSP)")
w(f'  {"feature":16} {"chapter":>8} {"MFTE":>7}   (main analysis)')
for name, theirs, f in CHAPTER:
    main = next((mat.loc[m, 'd SPR vs MICUSP'] for k, m in MAT_TWIN.items() if k == f and m in mat.index), np.nan)
    w(f'  {name:16} {theirs:+8.2f} {r_.loc[f, "d SPR vs MICUSP"]:+7.2f}   ' + (f'({main:+.2f})' if not np.isnan(main) else ''))
ch = [v[1] for v in CHAPTER]; mf = [r_.loc[v[2], 'd SPR vs MICUSP'] for v in CHAPTER]
w(f'  correlation with the chapter: r = {np.corrcoef(ch, mf)[0, 1]:.2f}; key in MFTE (|d| > 0.5, same sign): {sum(abs(m) > KEY and np.sign(m) == np.sign(c) for c, m in zip(ch, mf))} of {len(ch)}')

w('\nC. CONSISTENCY WITH THE CHAPTER: MFTE features key for press releases vs students that are not among the')
w("   chapter's 22 key features (if the Biber Tagger counts the same feature, the chapter should have reported it)")
chapter_feats = {v[2] for v in CHAPTER}
extra = r_[(r_['d SPR vs MICUSP'].abs() > KEY) & ~r_.index.isin(chapter_feats)].sort_values('d SPR vs MICUSP')
w(f'  {len(extra)} of {len(r_)} features: ' + '; '.join(f'{LABEL.get(f, f)} {v:+.2f}{r_.loc[f, "key SPR vs MICUSP"]}'
  + (f' (inside the chapter\'s {SUBSUMED[f]})' if f in SUBSUMED else '') for f, v in extra['d SPR vs MICUSP'].items()))

w('\nD. FEATURES NOT IN THE MAIN ANALYSIS, KEY FOR ANTHROPIC AGAINST PRESS RELEASES AND/OR STUDENT REPORTS')
w('   columns: vs SPR | vs students | SPR vs students | vs DeepMind | vs 2024-25 | paired vs papers (pairs article higher)')
new = r_[(r_['in main analysis as'] == '') & ((r_['d Anthropic vs SPR'].abs() > KEY) | (r_['d Anthropic vs MICUSP'].abs() > KEY))]
new = new.reindex(new[['d Anthropic vs SPR', 'd Anthropic vs MICUSP']].abs().max(axis=1).sort_values(ascending=False).index)
for f, r in new.iterrows():
    cell = lambda t: f'{r[f"d {t}"]:+.2f}{r.get(f"key {t}", "")}' if f'd {t}' in r else '  -  '
    w(f'  {LABEL.get(f, f)[:42]:42} {cell("Anthropic vs SPR"):>7} | {cell("Anthropic vs MICUSP"):>7} | {cell("SPR vs MICUSP"):>7} | '
      f'{cell("Anthropic vs DeepMind"):>7} | {cell("Anthropic vs Anthropic 2024-25"):>7} | '
      + (f'{r["paired d (article vs paper)"]:+.2f} ({r["pairs article higher"]})' if 'paired d (article vs paper)' in r else '-')
      + (f'   [overlap: {r["overlaps main analysis"]}]' if r['overlaps main analysis'] else ''))
n_over = (new['overlaps main analysis'] != '').sum()
w(f'\n  {len(new)} features ({len(new) - n_over} new, {n_over} overlapping a main-analysis feature). Chance: with {len(FEATS)} '
  'features, a few key results are expected from noise alone; the * ones are the robust ones.')

# the draft themes' features (key feature results/draft themes.md, 2026-11-29) that MFTE also measures
THEMES = [('1 First-hand reporting', ['FPP1', 'nn_proper']),
          ('2 Conversational involvement', ['[CONT]', 'RB', 'PIT', '[STPR]', 'EMPH', 'INPR', '[WHCL]', '[THATD]']),
          ('3 Less nominal, more clausal', ['nn_all_st', 'PIN', 'JJ', 'NOMZ']),
          ('4 Varied vocabulary, short words', ['AWL']),
          ('5 No scientific style', ['[PASS]+[BYPA]', '[PASS]']),
          ('6 Predictive stance', ['PRMD', 'XX0', 'VPRT', 'NEMD', '[BEMA]']),
          ('7 Not argued like a student report', ['NEMD', 'CONC', 'EX', 'NOMZ', '[BEMA]']),
          ('ungrouped', ['nn_common', 'nn_place', 'PLACE', 'TIME', 'vb_comm', 'jj_time', 'HDG', 'CAUS'])]
twin_of = {m: f for f, m in MAT_TWIN.items()}
w('\nE. THE DRAFT THEMES\' FEATURES MEASURED WITH MFTE (Anthropic vs SPR | Anthropic vs students; main analysis -> MFTE)')
w('   ! = the two taggers give a different key/not-key verdict (|d| > 0.5, same sign)')
n_same = n_all = 0
for theme, feats in THEMES:
    w(f'  {theme}')
    for m in feats:
        f = twin_of[m]; cells = []
        if f in SAME_SOURCE:
            w(f'    {LABEL.get(f, f)[:38]:38} (the main analysis takes this from MFTE: not a cross-check)')
            continue
        for t in ['Anthropic vs SPR', 'Anthropic vs MICUSP']:
            a, b = mat.loc[m, f'd {t}'], r_.loc[f, f'd {t}']
            ok = (abs(a) <= KEY and abs(b) <= KEY) or (abs(a) > KEY and abs(b) > KEY and np.sign(a) == np.sign(b))
            n_same += ok; n_all += 1
            cells.append(f'{a:+.2f} -> {b:+.2f}{r_.loc[f, "key " + t]:1}{"" if ok else " !"}')
        w(f'    {LABEL.get(f, f)[:38]:38} {cells[0]:22} | {cells[1]}')
w(f'  same verdict in {n_same} of {n_all} comparisons')
open(os.path.join(HERE, 'mfte_report.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
