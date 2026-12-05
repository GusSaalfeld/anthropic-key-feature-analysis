"""Where every feature comes from, and checks on the chapter features that are not measured exactly as the
chapter's Biber Tagger measures them. Run from the corpus root. Output: key feature results/approximation_checks.txt

1. Source audit: every feature in all_features.csv, by source - a MAT feature, a sum of MAT features, a count of
   POS tags or of one word in MAT's own Stanford-tagged output, an MFTE feature, or computed from the text.
2. The three semantic classes (communication verbs, place nouns, time adjectives): since 2026-11-29 MFTE's tags,
   i.e. Biber's (2006) published lists (before: word lists built for this study). The words behind each count,
   and the result without word senses that may be topic- or technology-specific.
3. The close matches: be as main verb, all passives (MAT and MFTE versions), lexical diversity (MAT's TTR since
   2026-12-02; MATTR400, MATTR100 and MTLD are a check computed from the text, not tagger output)."""
import glob, os, re, numpy as np, pandas as pd
from collections import Counter, defaultdict
src = open('key_features.py', encoding='utf-8').read()
HERE = os.getcwd()
exec(src[:src.index('EARLIER = ')].replace("HERE = ", "_unused = "), globals())   # read_stats, PUNCT, mfte_tags
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
C = {'Anthropic': [f'txt/{t}' for t in TEAMS], 'SPR': ['comparison/eurekalert'], 'MICUSP': ['comparison/micusp']}
MFTE_NAME = {'Anthropic': 'anthropic', 'SPR': 'spr', 'MICUSP': 'micusp'}
L = []; out = L.append
def d(ref, comp):
    x, y = np.asarray(ref, float), np.asarray(comp, float); x, y = x[~np.isnan(x)], y[~np.isnan(y)]
    return (y.mean() - x.mean()) / np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2)
def report(name, per):   # per: corpus -> list of per-text values
    out(f'  {name:48} SPR vs students {d(per["MICUSP"], per["SPR"]):+.2f} | Anthropic vs SPR {d(per["SPR"], per["Anthropic"]):+.2f} | vs students {d(per["MICUSP"], per["Anthropic"]):+.2f}')

# ---------------------------------------------------------------- 1. source audit
f = pd.read_csv('key feature results/all_features.csv').set_index('feature')
mat_cols = set(read_stats(glob.glob('comparison/micusp/MAT_*/Statistics/Statistics_*.csv')[0]).columns)
def source(x):
    if x in mfte_tags.MAIN_TAGS.values():
        return 'MFTE feature (Biber 2006 class: ' + {v: k for k, v in mfte_tags.MAIN_TAGS.items()}[x] + ')'
    if x in ('nn_proper', 'nn_common', 'nn_all_st'):
        return "POS tags in MAT's Stanford-tagged output (Penn NN/NNS, NNP/NNPS), counted"
    if x == 'all_def_art':
        return "the word 'the' in MAT's Stanford-tagged output, counted"
    if x in ('MATTR400', 'MATTR100', 'MTLD'):
        return 'computed from the text (lexical-diversity check; not tagger output, not a key feature)'
    if '+' in x and all(p in mat_cols for p in x.split('+')):
        return 'sum of MAT features'
    if x in mat_cols:
        return 'MAT feature'
    return 'UNKNOWN'
src_of = {x: source(x) for x in f.index}
out('1. SOURCE OF EVERY FEATURE IN all_features.csv')
for s, n in Counter(src_of.values()).most_common():
    out(f'  {n:3}  {s}' + (':  ' + ', '.join(x for x in f.index if src_of[x] == s) if n <= 8 else ''))
out('  No feature is counted with a word list built for this study, and every key feature is tagger output. The only')
out("  measures not produced by a tagger are the lexical-diversity check (MATTR, MTLD), which is not a key feature;")
out("  lexical diversity is MAT's own TTR, compared over texts of 400+ words (it depends on length; validation T4).")

# ---------------------------------------------------------------- 2. MFTE semantic classes; be and passives
BE = {'be', 'is', 'are', 'was', 'were', 'been', 'being', 'am', "'re", "'m"}
AMBIG = {'vb_comm': ['add', 'call', 'maintain', 'express', 'state', 'report', 'note', 'point', 'reveal', 'stress', 'write', 'ask', 'answer', 'respond', 'predict', 'conclude', 'mean'],
         'nn_place': ['environment', 'state', 'field', 'space', 'world', 'area', 'ground', 'place', 'community', 'site', 'home', 'office', 'school', 'room', 'landscape', 'nation', 'market', 'property', 'bottom'],
         'jj_time': ['new', 'present', 'current', 'rare', 'regular', 'constant', 'frequent', 'increasing']}
per = defaultdict(lambda: defaultdict(list)); words = defaultdict(lambda: defaultdict(Counter)); W = Counter()
for c, ds in C.items():
    for dd in ds:
        stats = read_stats(glob.glob(f'{dd}/MAT_*/Statistics/Statistics_*.csv')[0]).set_index('Filename')
        for fn in sorted(glob.glob(f'{dd}/ST_*/ST_*.txt')):
            name = os.path.basename(fn)[3:-4]
            toks = [t.rsplit('_', 1) for t in open(fn, encoding='utf-8', errors='replace').read().split() if '_' in t]
            ws = [(w.lower(), tag) for w, tag in toks if tag not in PUNCT and any(ch.isalnum() for ch in w)]
            n = len(ws) or 1
            per[c]['all forms of be'].append(1000 * sum(t.startswith('VB') and w in BE for w, t in ws) / n)
            if name in stats.index:
                r = stats.loc[name]
                per[c]['be as main verb (MAT, used)'].append(10 * r['[BEMA]'])
                per[c]['passives: short + by (MAT, used)'].append(r['[PASS]'] + r['[BYPA]'])
                per[c]['passives: + postnominal (Table 8.6 total)'].append(r['[PASS]'] + r['[BYPA]'] + r['[WZPAST]'])
    nw = mfte_tags.words(MFTE_NAME[c])
    mf = pd.read_csv(f'proposals/mfte/output/{MFTE_NAME[c]}/Statistics/counts_word-based_normed.csv')
    per[c]['passives: all (MFTE PASSall)'] = list(10 * mf['PASSall'])
    for text, toks in mfte_tags.tagged_texts(MFTE_NAME[c]):
        n = nw[text] or 1; W[c] += n
        for tag, k in mfte_tags.MAIN_TAGS.items():
            h = [w.lower() for w, tags in toks if tag in tags]
            per[c][k].append(1000 * len(h) / n); words[c][k].update(h)
            base = lambda w: next((a for a in AMBIG[k] if w == a or (w.startswith(a) and len(w) - len(a) <= 3)), None)
            per[c][k + ' without ambiguous'].append(1000 * sum(base(w) is None for w in h) / n)
out('\n2. ALTERNATIVES (d; the chapter: vb_comm +0.76, nn_place -0.76, jj_time +0.52, vb_be -0.59, passive_all -0.75)')
for k in ['vb_comm', 'vb_comm without ambiguous', 'nn_place', 'nn_place without ambiguous', 'jj_time', 'jj_time without ambiguous',
          'be as main verb (MAT, used)', 'all forms of be', 'passives: short + by (MAT, used)', 'passives: all (MFTE PASSall)',
          'passives: + postnominal (Table 8.6 total)']:
    report(k, {c: per[c][k] for c in C})
out('  "ambiguous" = words that may carry a non-place, non-time or non-speech sense in these texts: ' +
    '; '.join(f'{k}: {", ".join(v)}' for k, v in AMBIG.items()))
for k in ['vb_comm', 'nn_place', 'jj_time']:
    out(f'\n{k} (MFTE): most frequent words per 1,000 (share of the feature)')
    for c in C:
        tot = sum(words[c][k].values())
        out(f'  {c:9} ' + ', '.join(f'{w} {1000 * v / W[c]:.2f} ({v / tot:.0%})' for w, v in words[c][k].most_common(9)))

# ---------------------------------------------------------------- 3. lexical diversity
out("\n3. Lexical diversity: MAT's TTR (the feature) and MATTR400 (check) both leave out texts under 400 words")
for c, ds in C.items():
    lens = [len(re.findall(r"[a-z]+(?:'[a-z]+)?", open(p, encoding='utf-8', errors='replace').read().lower())) for dd in ds for p in glob.glob(f'{dd}/*.txt')]
    out(f'  {c:9} {sum(l < 400 for l in lens)} of {len(lens)} excluded ({sum(l < 400 for l in lens) / len(lens):.0%}); median length {int(np.median(lens))}')
out('  lexical diversity by measure:')
for x in ['MATTR400', 'MATTR100', 'MTLD', 'TTR']:
    out(f'  {x:9} SPR vs students {f.loc[x, "d SPR vs MICUSP"]:+.2f} | Anthropic vs SPR {f.loc[x, "d Anthropic vs SPR"]:+.2f} | vs students {f.loc[x, "d Anthropic vs MICUSP"]:+.2f}')
open('key feature results/approximation_checks.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n'.join(L))
