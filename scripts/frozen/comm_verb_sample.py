"""Proposal (not part of the main analysis): communication verbs - the chapter feature vb_comm - in a random sample of
50 instances each from Anthropic and the press releases, printed for coding by function. My codes are in
communication verbs coded sample.csv. Run from anywhere; reads the main corpus folder."""
import os; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import glob, os, random
src = open('key_features.py', encoding='utf-8').read(); HERE = os.getcwd()
exec(src[:src.index('EARLIER = ')].replace("HERE = ", "_unused = "), globals())
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
C = {'Anthropic': [f'txt/{t}' for t in TEAMS], 'SPR': ['comparison/eurekalert']}
rng = random.Random(2022)
for c, ds in C.items():
    inst = []
    for dd in ds:
        for f in sorted(glob.glob(f'{dd}/ST_*/ST_*.txt')):
            toks = [t.rsplit('_', 1) for t in open(f, encoding='utf-8', errors='replace').read().split() if '_' in t]
            for i, (w, tag) in enumerate(toks):
                if tag.startswith('VB') and w.lower() in COMM_FORMS:
                    inst.append(' '.join(x for x, _ in toks[max(0, i - 14):i]) + f' [[{w}]] ' + ' '.join(x for x, _ in toks[i + 1:i + 10]))
    print(f'\n===== {c} ({len(inst)} instances; random 50)')
    for j, s in enumerate(rng.sample(inst, 50), 1):
        print(f'{j:2}. {s}')
