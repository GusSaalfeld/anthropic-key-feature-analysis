"""Rebuild the two comparison corpora that cannot be redistributed: the science press releases and the student reports.

Why they are not in the repository (checked 2026-12-03):
  - Press releases: EurekAlert!'s terms of use (https://www.eurekalert.org/terms, section 7) forbid republishing or
    redistributing releases without written permission from EurekAlert! and AAAS; the copyright in each release stays
    with the institution that issued it. The Hugging Face dataset they come from states no licence.
  - Student reports: MICUSP is owned by the Regents of the University of Michigan, "freely available for study,
    research and teaching" (MICUSP Fair Use Statement); no licence to republish the texts is given.
So nothing is redistributed: this script downloads both public sources, pinned to the versions the study used and
checked by SHA-256, rebuilds the texts with the study's own scripts, and checks every text against the study's
copies (corpus/corpus_checksums.csv). Using the texts is subject to the sources' terms.

Builds (about 360 MB of downloads into corpus/downloads/, which git ignores; a few minutes):
  corpus/student-reports/           153 student reports            (scripts/collect/build_micusp.py)
  corpus/press-releases/sample/     2,943 press releases, cleaned  (scripts/collect/clean_eurekalert.py; IDs in eurekalert_sample.csv)
  corpus/press-releases/uncleaned/  the same releases, uncleaned   (scripts/collect/build_spr_variants.py)
  corpus/press-releases/ai-topic/   460 press releases about AI    (scripts/collect/build_spr_variants.py)
The press releases are selected by the release IDs in corpus/press-releases/eurekalert_sample.csv (drawn at random from the
30,634 eligible releases, corpus/README.txt); the AI releases by the rule in build_spr_variants.py.

Usage, from the project root (needs requirements.txt: pandas, pyarrow):
  python scripts/collect/get_corpora.py                    download (if needed), build, check
  python scripts/collect/get_corpora.py --check            only check the texts already in corpus/
  python scripts/collect/get_corpora.py --write-checksums  (the author) record the analysed texts' checksums
"""
import csv, hashlib, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
ROOT = paths.ROOT
DL = paths.DOWNLOADS
CHECKSUMS = paths.p('corpus', 'corpus_checksums.csv')
# the checksum file's folder labels (kept from the first layout) and where those texts now are
DIRS = {'micusp': paths.MICUSP, 'eurekalert': paths.SPR, 'eurekalert_raw': paths.SPR_RAW, 'eurekalert_ai': paths.SPR_AI}
FOLDERS = list(DIRS)

HF = 'https://huggingface.co/datasets/nicolauduran45/eurekalert2papers/resolve/a7334a531ca6f8020645854e15b0dfacd8c7d1a4/data/'
DS = 'https://raw.githubusercontent.com/browndw/docuscope-ca-online/df01c2a2a3c5812b4d63d6dd79ad34e440f2f83e/webapp/_corpora/cd/F_MICUSP_by_paper/'
SOURCES = [   # url, saved as, SHA-256
    (HF + 'train-00000-of-00002.parquet', 'eurekalert2papers/part0.parquet',
     '40c6c409cdec5ad84be03abf2969659464994d2521ac6244da3fce52b19172ed'),
    (HF + 'train-00001-of-00002.parquet', 'eurekalert2papers/part1.parquet',
     'a3c6a97a8fda62c6564ae628020110b6c12d98135c5f54fa21043144811b1ae0'),
    (DS + 'ds_tokens.gz', 'docuscope/ds_tokens.gz',
     '54b194876b64b2c46fa168682114d0ea4a562a95fc1572908b20043eb4aabb5a'),
]


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def download():
    for url, name, digest in SOURCES:
        path = os.path.join(DL, name)
        if os.path.exists(path) and sha256(path) == digest:
            print(f'have {name}')
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        print(f'downloading {url}')
        req = urllib.request.Request(url, headers={'User-Agent': 'corpus-rebuild-script'})
        with urllib.request.urlopen(req) as r, open(path + '.part', 'wb') as f:
            for block in iter(lambda: r.read(1 << 20), b''):
                f.write(block)
        got = sha256(path + '.part')
        if got != digest:
            os.remove(path + '.part')
            sys.exit(f'{name}: SHA-256 {got} is not the version the study used ({digest}); the source has changed')
        os.replace(path + '.part', path)


def build():
    py = [sys.executable]
    for args in ([os.path.join(HERE, 'build_micusp.py'), os.path.join(DL, 'docuscope', 'ds_tokens.gz')],
                 [os.path.join(HERE, 'clean_eurekalert.py'), os.path.join(DL, 'eurekalert2papers')],
                 [os.path.join(HERE, 'build_spr_variants.py'), os.path.join(DL, 'eurekalert2papers')]):
        print('running', os.path.relpath(args[0], ROOT))
        subprocess.run(py + args, check=True, cwd=HERE)


def texts():
    for folder in FOLDERS:
        d = DIRS[folder]
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith('.txt'):
                yield folder, f, os.path.join(d, f)


def write_checksums():
    with open(CHECKSUMS, 'w', newline='', encoding='utf-8') as out:
        w = csv.writer(out, lineterminator='\n')
        w.writerow(['folder', 'file', 'sha256'])
        n = 0
        for folder, f, path in texts():
            w.writerow([folder, f, sha256(path)]); n += 1
    print(f'{n} checksums written to {os.path.relpath(CHECKSUMS, ROOT)}')


def check():
    want = list(csv.DictReader(open(CHECKSUMS, encoding='utf-8')))
    have = {(folder, f): path for folder, f, path in texts()}
    bad, missing = [], []
    for row in want:
        path = have.pop((row['folder'], row['file']), None)
        if path is None:
            missing.append(row)
        elif sha256(path) != row['sha256']:
            bad.append(row)
    for folder in FOLDERS:
        n = sum(r['folder'] == folder for r in want)
        print(f'  {folder:15} {n:5} texts expected; '
              f'{sum(r["folder"] == folder for r in bad)} differ, {sum(r["folder"] == folder for r in missing)} missing')
    if have:
        print(f'  {len(have)} texts not in the study (e.g. {sorted(have)[0]})')
    if bad or missing or have:
        sys.exit('the rebuilt corpora are NOT identical to the analysed ones')
    print(f'all {len(want)} texts are identical to the ones analysed')


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    if arg == '--write-checksums':
        write_checksums()
    elif arg == '--check':
        check()
    elif arg == '':
        download(); build(); check()
    else:
        sys.exit(__doc__)
