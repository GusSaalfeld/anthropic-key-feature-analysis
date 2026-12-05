"""After the analyst fills in imperatives_coding_sheet.csv: agreement with Claude's codes on the same 50 imperatives
(percentage agreement and Cohen's kappa), a confusion table, and the disagreements listed for discussion."""
import csv, os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
COL, CODES = 'your code (T/P/C/Q/X)', 'TPCQX'
mine = {line.split('\t')[0]: line.split('\t')[1] for line in open(os.path.join(HERE, 'codes_claude.txt'), encoding='utf-8') if line.strip()}
sheet = [r for r in csv.DictReader(open(os.path.join(HERE, 'imperatives_coding_sheet.csv'), encoding='utf-8-sig')) if r[COL].strip()]
if not sheet:
    raise SystemExit(f'No codes yet: fill in the "{COL}" column of imperatives_coding_sheet.csv.')
pairs = [(r[COL].strip().upper()[:1], mine[r['id']], r) for r in sheet]
n = len(pairs); agree = sum(a == b for a, b, _ in pairs) / n
ca, cb = Counter(a for a, _, _ in pairs), Counter(b for _, b, _ in pairs)
pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
print(f"{n} imperatives coded by both. Agreement {agree:.0%}; Cohen's kappa {(agree - pe) / (1 - pe):.2f}")
two = lambda c: 'R' if c in 'TPC' else c                  # reader-directed vs quoted vs error
a2 = sum(two(a) == two(b) for a, b, _ in pairs) / n
print(f'Agreement on the coarse split (to the reader / quoted / not an imperative): {a2:.0%}')
print('rows = analyst, columns = Claude:  ' + ' '.join(f'{k:>3}' for k in CODES))
for a in CODES:
    print(f'  {a}  ' + ' '.join(f'{sum(1 for x, y, _ in pairs if x == a and y == b):3}' for b in CODES))
print('\nDisagreements:')
for a, b, r in pairs:
    if a != b:
        print(f'  #{r["id"]} analyst {a}, Claude {b}: "{r["imperative"]}" | {r["line"][:160]}')
