"""Plain-text version of the archived research index page (corpus/anthropic-research-page/), so that a quotation can be
linked by line number on GitHub. The HTML is one long line; this writes one line per piece of visible text, in page
order: scripts, styles and icons removed, whitespace collapsed, nothing else changed (UTF-8, curly quotes kept).

Run:  python scripts/collect/research_page_text.py corpus/anthropic-research-page/research-2026-12-07.html
Writes the .txt beside the .html (same name).
"""
import os, sys
from bs4 import BeautifulSoup

page = sys.argv[1]
soup = BeautifulSoup(open(page, encoding='utf-8').read(), 'lxml')
for el in soup(['script', 'style', 'noscript', 'svg', 'template']):
    el.decompose()
lines = [' '.join(l.split()) for l in soup.get_text('\n').split('\n')]
lines = [l for l in lines if l]
out = os.path.splitext(page)[0] + '.txt'
open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print(f'{len(lines)} lines -> {out}')
