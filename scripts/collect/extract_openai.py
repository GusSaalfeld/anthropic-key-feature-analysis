"""Second peer AI-lab corpus: OpenAI's research-area posts from the study year, as prose-only text.

Selection (from openai/raw/, collect_openai.py):
  published 27 Nov 2025 - 27 Nov 2026 (the Anthropic corpus window; date = the article's own date line, the first
  "Month D, YYYY" inside <article> - the <time> elements on the page belong to navigation cards), and listed in
  the research, publication, safety-and-alignment or science sitemap.
  Excluded, as DeepMind's Models section was: system and model cards and their addenda (Anthropic does not publish
  these on its research pages), model launches ("Introducing GPT-..."), and the section index pages. Also excluded:
  the separate researcher blog at openai.com/safety-alignment/ (53 pages), because the Anthropic corpus likewise
  contains only the main site's research pages, not Anthropic's separate alignment blog.
Extraction matches the Anthropic articles: the article element is cleaned and then converted with to_txt.py's own
convert() (same ASCII table, block line breaks, reference sections dropped, bylines and runs of 3+ short fragments
dropped). Before that: navigation, the table of contents, the header's date/category line, buttons, images, code,
tables and interactive figures are removed; from figures and other embedded components only headings and
captions are kept (as for DeepMind and Anthropic). The author/tag block at the end is a run of short fragments.
Output: openai/txt/<date> <slug>.txt and openai/selection_log.csv.   Run:  python extract_openai.py
"""
import csv, os, re, tempfile
from datetime import datetime
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.OPENAI, 'raw')
TXT = os.path.join(paths.OPENAI, 'txt')
src = open(paths.TO_TXT, encoding='utf-8').read()
ns = {}
exec(src[:src.index('for path in sorted(')], ns)            # convert() and its helpers, unchanged
START, END = '2025-11-27', '2026-11-27'
DATE = re.compile(r'(January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d')
EXCLUDE = [(re.compile(r'System Card|Model Card|Addendum to', re.I), 'system/model card'),
           (re.compile(r'^Introducing GPT', re.I), 'model launch'),
           (re.compile(r'^OpenAI (Newsroom|Research)'), 'index page')]


def article_date(a):
    for el in a.find_all(['p', 'span', 'div']):
        t = el.get_text(' ', strip=True)
        if DATE.fullmatch(t):
            return datetime.strptime(t, '%B %d, %Y').strftime('%Y-%m-%d')
    return ''


def clean_article(s, a):
    for el in a.find_all(['nav', 'button', 'svg', 'img', 'picture', 'table', 'pre', 'code', 'video', 'iframe', 'canvas']):
        el.decompose()
    for el in a.select('div[class*="pointer-events-none"]'):          # floating table of contents
        el.decompose()
    for t in a.find_all('time'):                                        # related-post cards (title + section + date)
        card = t.find_parent('a')
        if card is not None and card.parent is not None:
            card.decompose()
    head = a.find(recursive=False)                                     # header block: keep the title only
    if head is not None and head.find('h1'):
        h1 = head.find('h1'); new = s.new_tag('h1'); new.string = h1.get_text(' ', strip=True)
        head.replace_with(new)
    for comp in a.select('div[class*="group"][class*="col-span-full"]'):   # embedded figures and components
        if comp.parent is None:
            continue
        keep = comp.find_all(['h2', 'h3', 'h4', 'h5', 'h6', 'figcaption'])
        new = s.new_tag('div')
        for k in keep:
            t = s.new_tag('h3' if k.name != 'figcaption' else 'p'); t.string = k.get_text(' ', strip=True); new.append(t)
        comp.replace_with(new)
    return a


man = list(csv.DictReader(open(os.path.join(RAW, 'manifest.csv'), encoding='utf-8-sig')))
os.makedirs(TXT, exist_ok=True)
log = []
for r in man:
    s = BeautifulSoup(open(os.path.join(RAW, r['slug'] + '.html'), encoding='utf-8').read(), 'lxml')
    a = s.find('article')
    date = article_date(a) if a else ''
    title = r['title']
    reason = ('separate researcher blog (safety-alignment)' if '/safety-alignment/' in r['url'] else
              'no article element' if a is None else 'no date' if not date else
              'outside study year' if not (START <= date <= END) else
              next((why for rx, why in EXCLUDE if rx.search(title)), ''))
    words = 0
    if not reason:
        html = '<html><body>' + str(clean_article(s, a)) + '</body></html>'
        with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as tf:
            tf.write(html)
        text = ns['convert'](tf.name); os.unlink(tf.name)
        words = len(text.split())
        open(os.path.join(TXT, f'{date} {r["slug"]}.txt'), 'w', encoding='ascii', newline='\r\n').write(text)
    log.append({'slug': r['slug'], 'date': date, 'sitemaps': r['sitemaps'], 'title': title,
                'selected': 'yes' if not reason else 'no', 'reason': reason, 'words': words})
with open(os.path.join(paths.OPENAI, 'selection_log.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=list(log[0])); w.writeheader(); w.writerows(log)
sel = [l for l in log if l['selected'] == 'yes']
print(f'{len(log)} pages; {len(sel)} selected; {sum(l["words"] for l in sel):,} words')
from collections import Counter
print(Counter(l['reason'] for l in log))
