"""Clean the earlier-year pages exactly as the main corpus was cleaned, then convert them to text for MAT.

Step 1 (same steps as the main corpus's team folders): from each unmodified page in reference-html/, keep
the article header and body (article > .VYxBBq_Header + .EaEYjq_ContentWrapper); remove the table of
contents, navigation, related-articles panel, audio player, section bar, authors section, buttons and the
Download PDF / Share controls, and the inline styles that hid content once scripts were removed. Write
<team>/<date> <slug>.html with "Title | URL" as the page title. Pages without that standard article
layout go to "other layout/" (as in the main corpus, where they were kept out of the analysis).
Step 2: convert each team folder with the main corpus's own to_txt.py code (imported unchanged, not
copied) to txt/<team>/<same name>.txt, for MAT.
Run:  python clean_earlier_year.py
"""
import csv, glob, os, re
from collections import Counter
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
OUT = paths.EARLIER                                # corpus/anthropic-2024-25: html/<team>/, txt/
REF = os.path.join(paths.EARLIER, 'reference-html')
HIDE = re.compile(r'\s*(visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?(?![.\d])|transform\s*:[^;]+)\s*;?', re.I)

# the main corpus's text conversion, imported unchanged (everything before its own file loop)
src = open(paths.TO_TXT, encoding='utf-8').read()
ns = {'__file__': paths.TO_TXT}
exec(src[:src.index('for path in sorted(glob.glob(')], ns)
convert = ns['convert']

counts = Counter()
for r in csv.DictReader(open(os.path.join(REF, 'manifest.csv'), encoding='utf-8-sig')):
    if r['in window'] != 'True':
        continue
    raw = open(os.path.join(REF, r['file']), 'rb').read()
    s = BeautifulSoup(raw, 'lxml')
    title = s.title.get_text(strip=True) if s.title else r['title']
    canon = s.find('link', rel='canonical')
    url = canon['href'] if canon else r['url']
    for x in s(['script', 'style', 'noscript', 'link', 'meta']):
        x.decompose()
    a = s.find('article')
    hdr = a.find(class_='VYxBBq_Header', recursive=False) if a else None
    body = a.find(class_='EaEYjq_ContentWrapper', recursive=False) if a else None
    folder = r['team'].lower() if (hdr and body and r['team']) else 'other layout'
    if folder == 'other layout':
        frag = BeautifulSoup(str(a or s.body), 'lxml')
    else:
        frag = BeautifulSoup(str(hdr) + '\n' + str(body), 'lxml')
    for el in frag.select('.VYxBBq_TableOfContentsContainer, nav, .EaEYjq_ConstellationPanelSlot, [class*="_player"], '
                          '.f4L05W_Bar, .UxquqW_Section, button'):
        el.decompose()
    # update notices added to the page after publication (dated boxes; 5 articles, 189 words): text written
    # later than the article, so removed to keep the year comparison clean. The main corpus has none.
    for el in frag.select('li.sg7Vka_update'):
        counts['update notices removed'] += 1
        el.decompose()
    for t in frag.find_all(string=re.compile(r'^\s*(Download PDF|Download ePub|Share)\s*$')):
        el = t.parent
        if el is None or el.parent is None:
            continue
        while el.parent and el.parent.name != 'body' and len(el.parent.get_text(' ', strip=True).split()) <= 6:
            el = el.parent
        el.decompose()
    for el in frag.find_all(style=True):
        new = HIDE.sub('', el['style']).strip()
        if new:
            el['style'] = new
        else:
            del el['style']
    inner = ''.join(str(c) for c in frag.body.contents)
    os.makedirs(os.path.join(OUT, 'html', folder), exist_ok=True)
    out_html = os.path.join(OUT, 'html', folder, r['file'])
    open(out_html, 'w', encoding='utf-8').write(
        f'<!doctype html>\n<html><head><meta charset="utf-8"><base href="https://www.anthropic.com/">'
        f'<title>{title} | {url}</title></head>\n<body>\n{inner}\n</body></html>\n')
    counts[folder] += 1
    if folder != 'other layout':
        txt = convert(out_html)
        # older-template leftovers that the main corpus does not contain (checked: 0 occurrences there):
        # "Anthropic (with <partner>)" bylines, and "Join our team" recruiting boxes (heading + one paragraph)
        paras = txt.rstrip('\n').split('\n\n')
        keep = []
        skip_next = False
        for p in paras:
            if skip_next:
                skip_next = False
                if p.startswith("If you're interested"):
                    counts['recruiting paragraphs removed'] += 1
                    continue
            if re.fullmatch(r'Anthropic \(with [^)]*\)', p.strip()):
                counts['partner bylines removed'] += 1
                continue
            if p.strip() == 'Join our team':
                counts['recruiting headings removed'] += 1
                skip_next = True
                continue
            keep.append(p)
        txt = '\n\n'.join(keep) + '\n'
        # one flat folder, so MAT needs a single run; each article's team is in reference-html/manifest.csv
        os.makedirs(os.path.join(OUT, 'txt'), exist_ok=True)
        open(os.path.join(OUT, 'txt', r['file'][:-5] + '.txt'), 'w', encoding='ascii', newline='\r\n').write(txt)
print(dict(counts))
for k, v in ns['stats'].most_common():
    print(f'  {v:6} {k}')
