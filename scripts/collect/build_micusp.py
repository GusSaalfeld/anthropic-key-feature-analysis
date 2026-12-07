"""The 153 MICUSP student reports as plain text (corpus/student-reports/), from DocuScope's copy of MICUSP.

Source: webapp/_corpora/cd/F_MICUSP_by_paper/ds_tokens.gz in https://github.com/browndw/docuscope-ca-online
(get_corpora.py downloads it, pinned to one version and checked by SHA-256). elicorpora.info blocks automated access.
MICUSP (c) The Regents of the University of Michigan, 2009; free for study, research and teaching - the texts are
not redistributed with this study, so every reader rebuilds them with this script.

The file is a gzipped pandas pickle. It is NOT unpickled (unpickling runs code from the file): the Arrow IPC stream
inside it, which holds the token table, is cut out and read with pyarrow.
Steps (as when the corpus was built, 2026-11-27):
  1. papers of type Report from seven disciplines (NRE, BIO, NUR, CEE, IOE, PHY, MEC): 153 papers
  2. each paper's tokens joined with their original spacing, converted to ASCII as for every corpus (to_txt.py),
     runs of spaces and tabs collapsed
  3. DocuScope's tokeniser split every "its" into "it s"; these are rejoined
Run from anywhere:  python scripts/collect/build_micusp.py <path to ds_tokens.gz>
"""
import gzip, os, re, struct, sys
import pyarrow as pa, pyarrow.ipc as ipc

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
OUT = paths.MICUSP
DISC = {'NRE', 'BIO', 'NUR', 'CEE', 'IOE', 'PHY', 'MEC'}

# reuse the corpus's ASCII conversion so all corpora are encoded the same way (as clean_eurekalert.py does)
code = open(paths.TO_TXT, encoding='utf-8').read()
ns = {}
exec(code.split('def prose_like')[0], ns)
exec('def to_ascii' + code.split('def to_ascii')[1].split('def convert')[0], ns)
to_ascii = ns['to_ascii']


def token_table(path):
    raw = gzip.open(path).read()
    # pickle layout: protocol header, the DataFrame class name, then BINBYTES ('B' + 4-byte length) holding Arrow IPC
    i = raw.index(b'B', raw.index(b'DataFrame'))
    n = struct.unpack('<I', raw[i + 1:i + 5])[0]
    return ipc.open_stream(pa.py_buffer(raw[i + 5:i + 5 + n])).read_all().to_pandas()


def main(path):
    t = token_table(path)
    os.makedirs(OUT, exist_ok=True)
    n = words = fixed = 0
    for doc, g in t.groupby('doc_id', sort=True):
        m = re.match(r'^Report_([A-Z]+)_(G\d)_', doc)
        if not m or m.group(1) not in DISC:
            continue
        text = to_ascii(''.join(g.token))
        text = re.sub(r'[ \t]+', ' ', text).strip() + '\n'
        text, k = re.subn(r'\b([Ii])t s\b', r'\1ts', text)
        name = doc.replace('Report_', '', 1) + '.txt'        # MICUSP's paper id, e.g. BIO_G0_02_1.txt
        open(os.path.join(OUT, name), 'w', encoding='ascii', newline='\r\n').write(text)
        n += 1; words += len(text.split()); fixed += k
    print(f'micusp: {n} reports, {words:,} words, "it s" rejoined {fixed} times -> {OUT}')
    if n != 153:
        sys.exit(f'expected 153 reports, got {n}: is this the pinned version of ds_tokens.gz?')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
