"""Build the public copy of this repository (2026-12-02): the committed files minus those that quote texts which must
not be redistributed, as one fresh commit. The local repository keeps its full history privately.

Withheld (they quote the press releases, whose dataset states no licence, or the student reports):
  WITHHELD below - cleaning logs with every removed line, example concordances, coded samples and coding sheets
  (their lines are quoted from the texts), theme excerpts, the tagger-accuracy sheet and its key.
Reduced: the press-release lists keep their IDs, years, DOIs, journals, word counts and URLs, without the release titles.
Check: before anything is written, every file of the copy is scanned for 8-word sequences that occur in the press
releases or the student reports; the copy is refused if any file shares 3 or more (beyond ALLOWED, which hold only a few
common phrases).
Run from the project root:  python tools/make_public_copy.py <empty target folder>
Then, in the target folder: git init; git add -A; git commit (as the GitHub no-reply address); push.
"""
import csv, glob, io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder (this script is in tools/)
WITHHELD = [
    'comparison/eurekalert_removed.csv', 'comparison/eurekalert_ai_removed.csv', 'comparison/body_only_removed.csv',
    'key feature results/feature_examples.txt',
    'key feature results/archive 2026-11-29 before MFTE word lists/feature_examples.txt',
    'key feature results/theme excerpts.md',
    'coding/will_we/will_we_sample.csv', 'coding/will_we/will_we_coding_sheet.csv',
    'coding/second coder/will_we_coding_sheet.csv',
    'coding/communication verbs coded sample.csv', 'coding/communication verbs coding sheet.csv',
    'coding/second coder/communication verbs coding sheet.csv', 'coding/comm_verb_sample.txt',
    'coding/second coder/tagger_accuracy_sheet.csv', 'coding/tagger accuracy/key.csv',
    'coding/second coder v2/will_coding_sheet.csv', 'coding/second coder v2/we_coding_sheet.csv',
    'coding/second coder v2/communication verbs coding sheet.csv', 'coding/second coder v2/will_pilot_reconciled.csv',
]
# not withheld for rights but left out: the author's pipeline record, so that a reader's run recomputes every step
NOT_COPIED = ['_targets/meta/meta']
# the author's working history, kept in the private repository only (2026-12-03): superseded material and records of
# how the study changed, which a reader of the finished analysis does not need (frozen/ itself stays: it documents
# the scripts behind outputs the drafts still cite)
NOT_COPIED_PREFIXES = [
    'frozen/superseded outputs/',
    'key feature results/summary of changes ',
    'key feature results/archive 2026-11-29 before MFTE word lists/',
    'coding/peer review 2026-11-30/',
    'research_notes/',                      # the four notes merged into reports/Literature check for Anthropic paper.md
]
REDUCED = {'comparison/eurekalert_sample.csv': 'eurekaalert_title', 'comparison/eurekalert_ai_sample.csv': 'eurekaalert_title'}
ALLOWED = {'coding/links/links_all.csv', 'coding/links/links_coded_by_claude.csv'}   # 5 common phrases each
NOTE = '''# Withheld from the public copy

These files exist in the author's repository but are not published, because they quote texts that must not be
redistributed (the science press releases come from a dataset that states no licence; the student reports are licensed
for study, research and teaching). Everything else, including every result computed from them, is here.

{files}

The press-release lists (comparison/eurekalert_sample.csv, eurekalert_ai_sample.csv) are published without the
release titles: their IDs, DOIs and URLs identify every release. `python get_corpora.py` rebuilds the press releases
and student reports exactly, without redistributing them.

# Left out: the author's working history

Kept in the author's repository only, because a reader of the finished analysis does not need them (some documents
here still mention them):

{history}

Built by tools/make_public_copy.py.
'''

def toks(t): return re.findall(r'[a-z]+', t.lower())
def grams(w, n=8): return {hash(tuple(w[i:i + n])) for i in range(len(w) - n + 1)}

def main(dest):
    if os.path.exists(dest) and os.listdir(dest):
        sys.exit(f'{dest} is not empty')
    os.chdir(ROOT)
    if subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True).stdout.strip():
        sys.exit('commit first: the public copy is built from the last commit')
    files = [f for f in subprocess.run(['git', 'ls-files', '-z'], capture_output=True).stdout.decode('utf-8').split('\0') if f]
    missing = [f for f in WITHHELD if f not in files]
    if missing:
        print('note: not tracked (nothing to withhold):', missing)
    keep = [f for f in files if f not in WITHHELD and f not in NOT_COPIED and not f.startswith(tuple(NOT_COPIED_PREFIXES))]
    # scan the copy for text of the corpora that must not be redistributed
    ref = set()
    for pat in ('comparison/eurekalert/*.txt', 'comparison/eurekalert_ai/*.txt', 'comparison/eurekalert_raw/*.txt', 'comparison/micusp/*.txt'):
        for f in glob.glob(pat):
            ref |= grams(toks(open(f, encoding='utf-8', errors='replace').read()))
    if not ref:
        sys.exit('the corpus texts are needed for the check, and were not found')
    content = {}
    for f in keep:
        data = subprocess.run(['git', 'show', f'HEAD:{f}'], capture_output=True).stdout
        if f in REDUCED:
            rows = list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
            col = REDUCED[f]; fields = [c for c in rows[0] if c != col]
            out = io.StringIO(); w = csv.DictWriter(out, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
            w.writeheader(); w.writerows(rows); data = out.getvalue().encode('utf-8')
            # journal names (public bibliographic data, also named in the releases) are not checked
            chk = io.StringIO(); w2 = csv.DictWriter(chk, fieldnames=[c for c in fields if c != 'publication_source'],
                                                      extrasaction='ignore', lineterminator='\n')
            w2.writeheader(); w2.writerows(rows); check_text = chk.getvalue()
        else:
            check_text = None
        content[f] = data
        if os.path.splitext(f)[1].lower() in ('.png', '.svg', '.pdf', '.docx', '.whl', '.jpg') or f in ALLOWED:
            continue
        n = len(grams(toks(check_text if check_text is not None else data.decode('utf-8', errors='replace'))) & ref)
        if n >= 3:
            sys.exit(f'REFUSED: {f} shares {n} 8-word sequences with the press releases or student reports')
    content['WITHHELD.md'] = NOTE.format(files='\n'.join(f'- `{f}`' for f in WITHHELD),
                                         history='\n'.join(f'- `{q}...`' for q in NOT_COPIED_PREFIXES)).encode('utf-8')
    for f, data in content.items():
        p = os.path.join(dest, f); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(data)
    print(f'{len(content)} files written to {dest} ({len(WITHHELD)} withheld, {len(REDUCED)} reduced); text check passed')

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(os.path.abspath(sys.argv[1]))
