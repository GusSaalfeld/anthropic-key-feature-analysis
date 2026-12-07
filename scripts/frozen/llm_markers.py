"""Language-model markers: Reinhart et al. (2025) grammatical markers, Kobak et al. (2025) excess vocabulary,
the change between the two Anthropic years, and mentions of Claude helping to write an article. Run from the corpus root.
Output: key feature results/llm_markers.txt. Em dashes cannot be tested: the cleaning step turned them into hyphens."""
import glob, re, numpy as np, pandas as pd
f = pd.read_csv('key feature results/all_features.csv').set_index('feature')
print('Reinhart et al. (2025) grammatical markers: d for Anthropic against each corpus (positive = Anthropic more)')
cols = ['Anthropic vs SPR', 'Anthropic vs MICUSP', 'Anthropic vs Papers', 'Anthropic vs DeepMind', 'Anthropic vs Anthropic 2024-25']
print('  feature   ' + ' | '.join(c.replace('Anthropic vs ', '') for c in cols))
for x in ['[PRESP]', 'NOMZ', 'PHC', '[PASS]', '[BYPA]', '[WZPRES]']:
    if x in f.index:
        print(f'  {x:9} ' + ' | '.join(f'{f.loc[x, "d " + c]:+.2f}' for c in cols))
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
corp = {'Anthropic 25-26': sum([glob.glob(f'txt/{t}/*.txt') for t in TEAMS], []),
        'Anthropic 24-25': glob.glob('../Anthropic corpus 2024-25/txt/*.txt'),
        'DeepMind': glob.glob('comparison/deepmind/txt/*.txt'), 'Papers': glob.glob('comparison/papers/txt/*.txt'),
        'SPR': glob.glob('comparison/eurekalert/*.txt'), 'MICUSP': glob.glob('comparison/micusp/*.txt')}
STYLE = r"delv(?:e|es|ed|ing)|underscor(?:e|es|ed|ing)|showcas(?:e|es|ed|ing)|intricate|intricacies|pivotal|realms?|meticulous(?:ly)?|commendable|invaluable|noteworthy|garner(?:s|ed|ing)?|unravel(?:s|ed|ing)?|tapestry|multifaceted|testament|groundbreaking|seamless(?:ly)?"
BROAD = r"notably|crucial(?:ly)?|comprehensive|nuanced|foster(?:s|ed|ing)?|leverag(?:e|es|ed|ing)|transformative|additionally|landscape|robust(?:ly|ness)?|enhanc(?:e|es|ed|ing)"
EMDASH = '—'
rows = []
for c, files in corp.items():
    W = S = B = E = 0; any_style = 0; hits = {}
    for p in files:
        t = open(p, encoding='utf-8', errors='replace').read(); low = t.lower()
        n = len(re.findall(r"[a-z]+(?:'[a-z]+)?", low)); W += n
        s = re.findall(rf"\b(?:{STYLE})\b", low); b = re.findall(rf"\b(?:{BROAD})\b", low)
        S += len(s); B += len(b); E += t.count(EMDASH) + t.count(' -- '); any_style += bool(s)
        for w in s + b: hits[w] = hits.get(w, 0) + 1
    top = ', '.join(f'{w} {1e6 * v / W:.0f}' for w, v in sorted(hits.items(), key=lambda kv: -kv[1])[:8])
    print(f'\n{c}: {len(files)} texts, {W:,} words | distinctive "LLM words" {1e6 * S / W:.0f} per million '
          f'(in {any_style / len(files):.0%} of texts) | broader list {1e6 * B / W:.0f} per million | em dashes {1000 * E / W:.2f} per 1,000 words\n   top: {top}')
print('\nArticles that mention Claude helping to write, draft or edit them:')
pat = re.compile(r"[^.\n]*(?:(?:written|drafted|edited|co-?written|authored|wrote)[^.\n]{0,40}\b(?:with|by|using)\b[^.\n]{0,30}\bclaude\b|\bclaude\b[^.\n]{0,40}\b(?:wrote|drafted|edited|helped (?:us )?(?:write|draft|edit))\b(?:[^.\n]{0,40}\b(?:this|post|article|blog|report|piece)\b)?)[^.\n]*", re.I)
for c in ['Anthropic 25-26', 'Anthropic 24-25']:
    for p in corp[c]:
        for m in pat.finditer(open(p, encoding='utf-8', errors='replace').read()):
            s = m.group(0).strip()
            if re.search(r'\b(this|post|article|blog|piece|report|essay)\b', s, re.I):
                print(f'  [{c}] {p.split(chr(92))[-1].split("/")[-1][:60]}: {s[:220]}')

import glob, re, os, numpy as np
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
STYLE = r"delv(?:e|es|ed|ing)|underscor(?:e|es|ed|ing)|showcas(?:e|es|ed|ing)|intricate|intricacies|pivotal|realms?|meticulous(?:ly)?|commendable|invaluable|noteworthy|garner(?:s|ed|ing)?|unravel(?:s|ed|ing)?|tapestry|multifaceted|testament|groundbreaking|seamless(?:ly)?"
BROAD = STYLE + r"|notably|crucial(?:ly)?|comprehensive|nuanced|foster(?:s|ed|ing)?|leverag(?:e|es|ed|ing)|transformative|additionally|landscape|robust(?:ly|ness)?|enhanc(?:e|es|ed|ing)"
def per_text(files):
    out = []
    for p in files:
        low = open(p, encoding='utf-8', errors='replace').read().lower()
        n = len(re.findall(r"[a-z]+(?:'[a-z]+)?", low)) or 1
        s = re.findall(rf"\b(?:{STYLE})\b", low); b = re.findall(rf"\b(?:{BROAD})\b", low)
        out.append((os.path.basename(p), 1e3 * len(s) / n, 1e3 * len(b) / n, s))
    return out
now = per_text(sum([glob.glob(f'txt/{t}/*.txt') for t in TEAMS], []))
old = per_text(glob.glob('../Anthropic corpus 2024-25/txt/*.txt'))
def d(x, y): x, y = np.array(x), np.array(y); return (y.mean() - x.mean()) / np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2)
rng = np.random.default_rng(2022)
for k, name in [(1, 'distinctive list'), (2, 'broad list')]:
    a, b = [r[k] for r in old], [r[k] for r in now]
    boots = [d(rng.choice(a, len(a)), rng.choice(b, len(b))) for _ in range(2000)]
    print(f'{name}: per 1,000 words {np.mean(a):.3f} -> {np.mean(b):.3f}; d {d(a, b):+.2f} [{np.percentile(boots, 2.5):+.2f}, {np.percentile(boots, 97.5):+.2f}]; '
          f'top 5 articles hold {sum(sorted([r[k] for r in now])[-5:]) / max(sum(b), 1e-9):.0%} of the 2025-26 rate')
print('\n2025-26 articles with distinctive words:')
for r in sorted(now, key=lambda r: -len(r[3])):
    if r[3]: print(f'  {r[0][:55]:55} {", ".join(r[3])}')
