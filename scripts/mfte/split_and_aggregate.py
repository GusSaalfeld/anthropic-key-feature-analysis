"""MFTE trial, memory workaround. MFTE tags 10 files at a time, and 10 long texts (research papers of up to 30,000
words) exhaust WSL's 3.7 GB. So long texts are split into parts of at most ~2,500 words at paragraph breaks,
the parts are tagged, and the raw counts of the parts are summed back into one row per text. Raw counts are
additive, so per-word rates are exactly what tagging the whole text would give, apart from sentences that MFTE
would have joined across a paragraph break (none should be). MFTE's own TTR (first 400 words) and lexical
density cannot be summed: they are taken from the parts weighted by words and are not used in the analysis.

  python3 split_and_aggregate.py split <source folder> <parts folder>
  python3 split_and_aggregate.py aggregate <MFTE Statistics folder of the parts> <output Statistics folder>
  python3 split_and_aggregate.py merge <output Statistics folder> <Statistics folder of batch 1> <batch 2> ...
(merge: for a corpus tagged in batches of files, because MFTE's memory grows with every 10-file chunk it tags)
"""
import csv, os, re, sys
from collections import Counter, defaultdict

MAX_WORDS = 2500


def split(src, dst):
    os.makedirs(dst, exist_ok=True)
    n_in = n_out = 0
    for f in sorted(os.listdir(src)):
        if not f.endswith('.txt'):
            continue
        n_in += 1
        stem = f[:-4]
        paras = [p for p in open(os.path.join(src, f), encoding='utf-8', errors='ignore').read().split('\n')]
        parts, cur, cur_n = [], [], 0
        for p in paras:
            k = len(p.split())
            if cur and k > 0 and cur_n + k > MAX_WORDS:   # blank lines never start a part (no empty parts)
                parts.append(cur); cur, cur_n = [], 0
            cur.append(p); cur_n += k
        if cur:
            parts.append(cur)
        for i, part in enumerate(parts, 1):
            name = f'{stem}.txt' if len(parts) == 1 else f'{stem}__part{i:02d}.txt'
            open(os.path.join(dst, name), 'w', encoding='utf-8').write('\n'.join(part))
            n_out += 1
    print(f'{n_in} texts -> {n_out} files (parts of at most ~{MAX_WORDS} words)')


def aggregate(stats_in, stats_out):
    aggregate_many([stats_in], stats_out)


def aggregate_many(stats_ins, stats_out):
    """Several MFTE runs (batches) into one table. MFTE writes only the tags that occur in a run, so the columns
    are the union over runs (in first-seen order) and a tag missing from a run counts 0 there."""
    rows, feats = [], []
    for d in stats_ins:
        rr = list(csv.DictReader(open(os.path.join(d, 'counts_raw.csv'), encoding='utf-8')))
        rows += rr
        feats += [c for c in (rr[0] if rr else {}) if c not in ('Filename', 'Words', 'AWL', 'TTR', 'LDE') and c not in feats]
    dup = [f for f, k in Counter(r['Filename'] for r in rows).items() if k > 1]
    if dup:
        sys.exit(f'same file in more than one run: {sorted(dup)[:5]}')
    tot = defaultdict(lambda: defaultdict(float))
    for r in rows:
        stem = re.sub(r'__part\d+$', '', re.sub(r'\.txt$', '', r['Filename']))
        w = float(r['Words'] or 0)
        t = tot[stem]
        t['Words'] += w
        for c in ('AWL', 'TTR', 'LDE'):
            t[c] += w * float(r[c] or 0)
        for c in feats:
            t[c] += float(r.get(c) or 0)
    os.makedirs(stats_out, exist_ok=True)
    head = ['Filename', 'Words', 'AWL', 'TTR', 'LDE'] + feats
    with open(os.path.join(stats_out, 'counts_raw.csv'), 'w', newline='', encoding='utf-8') as fr, \
         open(os.path.join(stats_out, 'counts_word-based_normed.csv'), 'w', newline='', encoding='utf-8') as fn:
        wr, wn = csv.writer(fr), csv.writer(fn)
        wr.writerow(head); wn.writerow(head)
        for stem, t in sorted(tot.items()):
            W = t['Words'] or 1
            avg = [round(t[c] / W, 4) for c in ('AWL', 'TTR', 'LDE')]
            wr.writerow([stem + '.txt', int(t['Words'])] + avg + [int(t[c]) for c in feats])
            wn.writerow([stem + '.txt', int(t['Words'])] + avg + [round(100 * t[c] / W, 4) for c in feats])
    open(os.path.join(stats_out, 'AGGREGATED_FROM_PARTS.txt'), 'w').write(
        f'Rows summed from parts of at most ~{MAX_WORDS} words (split_and_aggregate.py). Per-word rates are exact; '
        'TTR and LDE are word-weighted averages of the parts and are not used.\n')
    print(f'{len(rows)} part files -> {len(tot)} texts')


if __name__ == '__main__':
    if sys.argv[1] == 'merge':       # merge <output Statistics folder> <Statistics folder of run 1> <run 2> ...
        aggregate_many(sys.argv[3:], sys.argv[2])
    else:
        {'split': split, 'aggregate': aggregate}[sys.argv[1]](sys.argv[2], sys.argv[3])
