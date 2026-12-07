"""Earlier comparison year: Anthropic research articles published 27 Nov 2024 - 26 Nov 2025.

Kept in its own folder of the main corpus (corpus/anthropic-2024-25/) so it cannot affect that analysis.
Takes every /research/ URL in https://www.anthropic.com/sitemap.xml that is not already in the main
corpus manifest, downloads each page unmodified (one request per second) to reference-html/, reads the
page's Published date and Team, and writes reference-html/manifest.csv. Pages outside the date window are
deleted after their metadata is recorded (manifest column "in window"). The sitemap is known to be
incomplete, so the manifest is a starting list: articles missing from it may need adding by hand.
Run:  python collect_earlier_year.py
"""
import csv, hashlib, os, re, time, urllib.request
from datetime import datetime, timezone
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.EARLIER, 'reference-html')
START, END = '2024-11-27', '2025-11-26'
UA = {'User-Agent': 'Mozilla/5.0 (corpus research script; one request per second)'}
MONTHS = {m: i for i, m in enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], 1)}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.status, r.geturl(), r.read()


def parse_date(text):
    m = re.search(r'([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4})', text)
    return f'{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}' if m and m.group(1) in MONTHS else ''


os.makedirs(RAW, exist_ok=True)
done = {r['url'].rstrip('/') for r in csv.DictReader(open(os.path.join(paths.REFERENCE_HTML, 'manifest.csv'), encoding='utf-8-sig'))}
_, _, sm = get('https://www.anthropic.com/sitemap.xml')
urls = sorted({u.rstrip('/') for u in re.findall(r'<loc>([^<]+)</loc>', sm.decode('utf-8'))
               if re.search(r'anthropic\.com/research/[^/]+/?$', u) and '/team/' not in u} - done)
print(len(urls), 'research URLs not in the main corpus', flush=True)
rows = []
for i, url in enumerate(urls):
    slug = url.rsplit('/', 1)[-1]
    try:
        time.sleep(1)
        status, final, data = get(url)
    except Exception as e:
        rows.append({'slug': slug, 'url': url, 'error': str(e)[:80]})
        continue
    s = BeautifulSoup(data, 'lxml')
    meta = {}
    for dt in s.select('dt'):
        dd = dt.find_next_sibling('dd')
        if dd:
            meta[dt.get_text(strip=True)] = dd.get_text(' ', strip=True)
    date = parse_date(meta.get('Published', '')) or parse_date((s.find('time') or s).get_text(' ')[:2000])
    inwin = bool(date) and START <= date <= END
    name = f'{date} {slug}.html' if date else f'undated {slug}.html'
    if inwin or not date:
        open(os.path.join(RAW, name), 'wb').write(data)
    rows.append({'file': name if (inwin or not date) else '', 'date': date, 'team': meta.get('Team', ''),
                 'title': (s.title.get_text(strip=True) if s.title else ''), 'url': url, 'final_url': final,
                 'in window': inwin, 'retrieved': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
                 'http_status': status, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'error': ''})
    if i % 25 == 0:
        print(i, date, meta.get('Team', ''), slug, flush=True)
with open(os.path.join(RAW, 'manifest.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['file', 'date', 'team', 'title', 'url', 'final_url', 'in window', 'retrieved',
                                       'http_status', 'bytes', 'sha256', 'error'])
    w.writeheader()
    w.writerows(rows)
inw = [r for r in rows if r.get('in window')]
print('done:', len(rows), 'checked;', len(inw), 'in window;', sum(1 for r in rows if r.get('date') == ''), 'undated')
