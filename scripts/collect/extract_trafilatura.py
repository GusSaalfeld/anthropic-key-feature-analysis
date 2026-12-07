"""Check D (analysis/2-supporting/peer-labs/prespecified-checks.md): the three AI-lab corpora extracted with Trafilatura instead
of this study's own extraction, to test whether the results depend on it.

Source: the archived, unmodified pages of exactly the articles in the main analysis
  Anthropic  corpus/anthropic-2025-26/reference-html/<name>.html   for every corpus/anthropic-2025-26/txt/<team>/<name>.txt (110)
  DeepMind   deepmind/raw/<slug>.html               for every selected row of deepmind/selection_log.csv (48)
  OpenAI     openai/raw/<slug>.html                 for every selected row of openai/selection_log.csv (62)
Extraction: Trafilatura (version recorded in the log), extract() with output_format='txt' and documented options
only: comments, tables, images, links and formatting off; prune_xpath='//pre' (code blocks); all else default.
Then only the character conversion every corpus gets (to_txt.to_ascii). No other cleaning.
Output: trafilatura/<lab>/<same file name as the main corpus>.txt, and trafilatura/extraction_log.csv (words per
text in both extractions). The archived pages are read only.
Run from the comparison folder:  python extract_trafilatura.py
"""
import csv, glob, os, re, sys
import trafilatura

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
ROOT = paths.ROOT
OUT = os.path.join(paths.EXTRACTION, 'trafilatura')
# to_txt.py converts the whole corpus when imported, so only its definitions up to convert() are loaded
src = open(paths.TO_TXT, encoding='utf-8').read()
ns = {}
exec(src[:src.index('def convert(')], ns)
to_ascii = ns['to_ascii']

OPTIONS = dict(output_format='txt', include_comments=False, include_tables=False, include_images=False,
               include_links=False, include_formatting=False, prune_xpath='//pre')


def words(text):
    return len(text.split())


def jobs():
    """(lab, archived page, output name, current text file) for every text in the main analysis."""
    for cur in sorted(glob.glob(os.path.join(paths.ANTHROPIC_TXT, '*', '*.txt'))):
        team = os.path.basename(os.path.dirname(cur))
        if team in ('misc', 'anthropic institute', 'constitution'):      # not in the analysis (rule in README)
            continue
        name = os.path.basename(cur)[:-4]
        yield 'anthropic', os.path.join(paths.REFERENCE_HTML, name + '.html'), name, cur, team
    for r in csv.DictReader(open(os.path.join(paths.DEEPMIND, 'selection_log.csv'), encoding='utf-8-sig')):
        if r['selected'] == 'True':
            name = r['file'][:-4]
            slug = r['url'].rstrip('/').rsplit('/', 1)[1]
            yield 'deepmind', os.path.join(paths.DEEPMIND, 'raw', slug + '.html'), name, \
                os.path.join(paths.DEEPMIND, 'txt', r['file']), ''
    for r in csv.DictReader(open(os.path.join(paths.OPENAI, 'selection_log.csv'), encoding='utf-8-sig')):
        if r['selected'] == 'yes':
            name = f"{r['date']} {r['slug']}"
            yield 'openai', os.path.join(paths.OPENAI, 'raw', r['slug'] + '.html'), name, \
                os.path.join(paths.OPENAI, 'txt', name + '.txt'), ''


rows, missing = [], []
for lab, page, name, cur, team in jobs():
    if not os.path.exists(page) or not os.path.exists(cur):
        missing.append((lab, name, os.path.exists(page), os.path.exists(cur)))
        continue
    html = open(page, encoding='utf-8', errors='replace').read()
    text = to_ascii(trafilatura.extract(html, **OPTIONS) or '')
    os.makedirs(os.path.join(OUT, lab), exist_ok=True)
    open(os.path.join(OUT, lab, name + '.txt'), 'w', encoding='utf-8').write(text.strip() + '\n')
    rows.append({'lab': lab, 'team': team, 'text': name, 'words current': words(open(cur, encoding='utf-8').read()),
                 'words trafilatura': words(text)})

with open(os.path.join(OUT, 'extraction_log.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(f'Trafilatura {trafilatura.__version__}; options {OPTIONS}')
for lab in ('anthropic', 'deepmind', 'openai'):
    sub = [r for r in rows if r['lab'] == lab]
    cw, tw = sum(r['words current'] for r in sub), sum(r['words trafilatura'] for r in sub)
    print(f'{lab:9} {len(sub):3} texts  words: current {cw:,}  trafilatura {tw:,} ({100 * (tw - cw) / cw:+.1f}%)  '
          f'empty: {sum(r["words trafilatura"] == 0 for r in sub)}')
if missing:
    print('MISSING (lab, text, page found, current text found):', missing)
    sys.exit(1)
