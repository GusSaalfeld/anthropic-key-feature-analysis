"""Reduce each archived Anthropic article page to its article (2026-12-02): the step that made the cleaned copies in
corpus/anthropic-2025-26/html/<team>/<name>.html, written down as a script after the fact. It keeps the page's article header and content area
and removes what is not the article: the table of contents, the side panel, buttons and tab strips (See more, Copy,
Read more, tab labels), code-block headers and hidden styling.
to_txt.py then converts the cleaned copies to plain text.

Check (default): rebuilds every cleaned copy in memory and compares to_txt.py's text from it with the text in
corpus/anthropic-2025-26/txt/<team>/; reports any difference and writes nothing.   Run: python scripts/collect/clean_html.py
Write:  python scripts/collect/clean_html.py --write   (rewrites only the cleaned copies whose text is unchanged; exits with an error if any
        differ; the archived pages are only read)
"""
import glob, os, sys
from bs4 import BeautifulSoup

import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
HERE = paths.ROOT
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
src = open(paths.TO_TXT, encoding='utf-8').read()
ns = {}
exec(src[:src.index('for path in sorted(')], ns)           # to_txt.py's convert() and helpers, unchanged
REMOVE = ['.VYxBBq_TableOfContentsContainer', '.EaEYjq_ConstellationPanelSlot', 'button',   # interface controls:
          '[role=tablist]', '.PbWBnq_header', '.KkSWWG_buttonContainer']          # See more, Copy, Read more, tab strips


def clean(page):
    r = BeautifulSoup(open(page, encoding='utf-8').read(), 'lxml')
    title = r.title.get_text() if r.title else ''
    url = r.find('link', rel='canonical')
    url = url['href'] if url is not None and url.has_attr('href') else ''
    parts = [r.find('header', class_='VYxBBq_Header'), r.find(class_='EaEYjq_ContentWrapper')]
    if any(p is None for p in parts):
        raise ValueError(f'{page}: article header or content not found')
    for p in parts:
        for sel in REMOVE:
            for el in p.select(sel):
                el.decompose()
        for el in p.find_all(style=True):
            if 'visibility:hidden' in el['style'].replace(' ', ''):
                del el['style']
    body = ''.join(str(p) for p in parts)
    return (f'<!DOCTYPE html>\n<html><head><meta charset="utf-8"/><base href="https://www.anthropic.com/"/>'
            f'<title>{title} | {url}</title></head>\n<body>\n{body}\n</body></html>\n')


write = '--write' in sys.argv
tmp = os.path.join(HERE, '_clean_check.html')
same = differ = fresh = 0
# which articles, and their teams: the manifest of the archived pages (so this also works on a clone, where the cleaned
# copies and texts do not exist yet; the pages come from fetch_pages.py)
import csv
man = [r for r in csv.DictReader(open(os.path.join(paths.REFERENCE_HTML, 'manifest.csv'), encoding='utf-8-sig')) if r['folder'] in TEAMS]
for r in sorted(man, key=lambda r: (r['folder'], r['file'])):
    team, name = r['folder'], r['file']
    page = os.path.join(paths.REFERENCE_HTML, name)
    if not os.path.exists(page):
        print(f'missing page: {name} (run fetch_pages.py)'); differ += 1; continue
    cur = os.path.join(paths.ANTHROPIC_HTML, team, name)
    html = clean(page)
    open(tmp, 'w', encoding='utf-8').write(html)
    new_txt = ns['convert'](tmp)
    os.remove(tmp)
    analysed = os.path.join(paths.ANTHROPIC_TXT, team, name[:-5] + '.txt')
    if not os.path.exists(analysed):                 # a rebuild from a clone: nothing to compare with
        fresh += 1
        if write:
            os.makedirs(os.path.dirname(cur), exist_ok=True); open(cur, 'w', encoding='utf-8').write(html)
        continue
    old_txt = open(analysed, encoding='utf-8').read()
    if new_txt == old_txt:
        same += 1
    else:
        differ += 1
        a, b = old_txt.split('\n'), new_txt.split('\n')
        print(f'DIFFERS: {team}/{name}  ({len(a)} vs {len(b)} lines; first difference:',
              next((f'{x[:70]!r} | {y[:70]!r}' for x, y in zip(a, b) if x != y), 'length') + ')')
    if write and new_txt == old_txt:                 # never write a copy whose text would differ from the analysed one
        open(cur, 'w', encoding='utf-8').write(html)
print(f'{same} texts identical, {differ} differ, {fresh} new (no analysed text to compare)'
      + (f' - copies written for {same + fresh}' if write else ' (check only; nothing written)'))
if differ:
    sys.exit(1)
