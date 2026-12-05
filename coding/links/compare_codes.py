"""After the analyst fills in links_coding_sheet.csv: agreement with Claude's codes on the same 100 links
(percentage agreement and Cohen's kappa), with a confusion table and the disagreements listed for discussion."""
import csv, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
mine = {r['id']: r['Claude code'] for r in csv.DictReader(open(os.path.join(HERE, 'links_coded_by_claude.csv'), encoding='utf-8-sig'))}
sheet = [r for r in csv.DictReader(open(os.path.join(HERE, 'links_coding_sheet.csv'), encoding='utf-8-sig')) if r['your code (S/X/D/P/O)'].strip()]
pairs = [(r['your code (S/X/D/P/O)'].strip().upper()[:1], mine[r['id']], r) for r in sheet]
n = len(pairs); agree = sum(a == b for a, b, _ in pairs) / n
ca, cb = Counter(a for a, _, _ in pairs), Counter(b for _, b, _ in pairs)
pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
print(f'{n} links coded by both. Agreement {agree:.0%}; Cohen\'s kappa {(agree - pe) / (1 - pe):.2f}')
print('rows = analyst, columns = Claude:  ' + ' '.join(f'{k:>3}' for k in 'SXDPO'))
for a in 'SXDPO': print(f'  {a}  ' + ' '.join(f'{sum(1 for x, y, _ in pairs if x == a and y == b):3}' for b in 'SXDPO'))
print('\nDisagreements:')
for a, b, r in pairs:
    if a != b: print(f'  #{r["id"]} analyst {a}, Claude {b}: "{r["linked phrase"]}" | {r["sentence"][:160]}')
