"""Summary of Claude's coding of all 1,805 hyperlinked phrases (codes_claude.txt; codebook.txt), and the blind
coding sheet for the analyst (100 random links, banners excluded, seed 2022). Writes links_coded_by_claude.csv,
links_coding_sheet.csv and links_summary.txt."""
import csv, glob, os, random, re
from collections import Counter, defaultdict
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
HERE = os.path.join(paths.CODING, 'links'); ROOT = paths.ROOT
NAME = {'S': 'supports a claim', 'X': 'simplifies: explains a term or named thing', 'D': 'detail of this work (paper, appendix, code, data)',
        'P': "promotes or navigates (Anthropic's products, programmes, pages)", 'O': 'other (credits, contact, policies)', 'B': 'banner (excluded)'}
rows = list(csv.DictReader(open(os.path.join(HERE, 'links_all.csv'), encoding='utf-8-sig')))
code = dict(l.split() for l in open(os.path.join(HERE, 'codes_claude.txt')) if l.strip())
for r in rows: r['Claude code'] = code[r['id']]
with open(os.path.join(HERE, 'links_coded_by_claude.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
keep = [r for r in rows if r['Claude code'] != 'B']
cols = ['id', 'article', 'team', 'destination', 'url', 'linked phrase', 'sentence']
sample = sorted(random.Random(2022).sample(keep, 100), key=lambda r: int(r['id']))
with open(os.path.join(HERE, 'links_coding_sheet.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=cols + ['your code (S/X/D/P/O)', 'notes']); w.writeheader()
    for r in sample: w.writerow({k: r[k] for k in cols} | {'your code (S/X/D/P/O)': '', 'notes': ''})
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
words = {os.path.basename(p)[:-4]: len(re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", open(p, encoding='utf-8', errors='replace').read()))
         for t in TEAMS for p in glob.glob(os.path.join(paths.ANTHROPIC_TXT, t, '*.txt'))}
L = []; w = L.append
c = Counter(r['Claude code'] for r in rows); n = len(keep)
w(f'Hyperlinked words or phrases in the 110 articles: {len(rows)}; banners excluded: {c["B"]}; analysed: {n}')
w(f'Rate: {1000 * n / sum(words.values()):.1f} per 1,000 words overall; per article median '
  f'{sorted(1000 * sum(r["article"] == a for r in keep) / words[a] for a in words)[len(words) // 2]:.1f}\n')
w('What the links do (share of the analysed links)')
for k in 'SXDPO': w(f'  {k}  {c[k] / n:5.0%}  ({c[k]})  {NAME[k]}')
w(f'  S + X + D (the sourcing and simplifying functions together): {(c["S"] + c["X"] + c["D"]) / n:.0%}')
w('\nBy team (share of each team\'s links; n)')
w('  team                 ' + '  '.join(f'{k:>4}' for k in 'SXDPO') + '      n')
for t in TEAMS:
    tc = Counter(r['Claude code'] for r in keep if r['team'] == t); tn = sum(tc.values())
    w(f'  {t:20} ' + '  '.join(f'{tc[k] / tn:4.0%}' for k in 'SXDPO') + f'   {tn:4}')
w('\nBy destination (share of each destination\'s links; n)')
for d in ['Anthropic page/product', 'paper/report/PDF', 'other site', 'code/data', 'Wikipedia']:
    dc = Counter(r['Claude code'] for r in keep if r['destination'] == d); dn = sum(dc.values())
    w(f'  {d:24} ' + '  '.join(f'{k} {dc[k] / dn:4.0%}' for k in 'SXDPO') + f'   n {dn}')
s_links = [r for r in keep if r['Claude code'] == 'S']
w(f"\nClaim support (S, {len(s_links)} links): where the evidence sits")
for d, v in Counter(r['destination'] for r in s_links).most_common(): w(f'  {v / len(s_links):5.0%}  {d}')
own = sum(r['destination'] == 'Anthropic page/product' for r in s_links)
w(f'  -> {own / len(s_links):.0%} of claim-supporting links point to Anthropic\'s own pages (earlier posts, reports, system cards on the site)')
w(f'\nAnalyst coding sheet: links_coding_sheet.csv, 100 random analysed links (banners excluded), without Claude\'s codes.')
open(os.path.join(HERE, 'links_summary.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
