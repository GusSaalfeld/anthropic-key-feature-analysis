import glob, os, re, numpy as np
from collections import defaultdict
import zipfile
HERE_P = os.path.dirname(os.path.abspath(__file__))
_s = zipfile.ZipFile(os.path.join(HERE_P, 'mfte', 'mfte-1.6.0.2-py3-none-any.whl')).read('MFTE.py').decode('utf-8')
ext = _s[_s.index('def process_sentence_extended'):_s.index('def run_process_sentence')]   
L = {n: set(re.search(n + r'\s*=\s*"\(([^"]+)\)"', ext).group(1).split('|')) for n in ['vb_comm', 'nn_place', 'jj_time']}
os.chdir(os.path.dirname(HERE_P))
src = open('key_features.py', encoding='utf-8').read(); HERE = os.getcwd()
exec(src[:src.index('EARLIER = ')].replace("HERE = ", "_unused = "), globals())
print({k: len(v) for k, v in L.items()}, '| ours:', len(COMM_FORMS), len(PLACE_FORMS), len(TIME_SET))
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
C = {'Anthropic': [f'txt/{t}' for t in TEAMS], 'SPR': ['comparison/eurekalert'], 'MICUSP': ['comparison/micusp']}
per = defaultdict(lambda: defaultdict(list))
for c, ds in C.items():
    for dd in ds:
        for f in glob.glob(f'{dd}/ST_*/ST_*.txt'):
            toks = [t.rsplit('_', 1) for t in open(f, encoding='utf-8', errors='replace').read().split() if '_' in t]
            ws = [(w.lower(), tag) for w, tag in toks if tag not in PUNCT and any(ch.isalnum() for ch in w)]
            n = len(ws) or 1
            for k, test, ours in [('vb_comm', lambda t: t.startswith('VB'), COMM_FORMS), ('nn_place', lambda t: t in ('NN', 'NNS'), PLACE_FORMS), ('jj_time', lambda t: t.startswith('JJ'), TIME_SET)]:
                per[c][k + ' (ours)'].append(1000 * sum(test(t) and w in ours for w, t in ws) / n)
                per[c][k + ' (MFTE, Biber 2006)'].append(1000 * sum(test(t) and w in L[k] for w, t in ws) / n)
def d(x, y): x, y = np.array(x), np.array(y); return (y.mean() - x.mean()) / np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2)
chap = {'vb_comm': 0.76, 'nn_place': -0.76, 'jj_time': 0.52}
for k in ['vb_comm', 'nn_place', 'jj_time']:
    print(f'\n{k}: chapter SPR vs students {chap[k]:+.2f}')
    for v in ['(ours)', '(MFTE, Biber 2006)']:
        kk = f'{k} {v}'
        print(f'  {v:20} SPR vs students {d(per["MICUSP"][kk], per["SPR"][kk]):+.2f} | Anthropic vs SPR {d(per["SPR"][kk], per["Anthropic"][kk]):+.2f} | vs students {d(per["MICUSP"][kk], per["Anthropic"][kk]):+.2f}'
              f'   (rates per 1,000: SPR {np.mean(per["SPR"][kk]):.2f}, students {np.mean(per["MICUSP"][kk]):.2f}, Anthropic {np.mean(per["Anthropic"][kk]):.2f})')
