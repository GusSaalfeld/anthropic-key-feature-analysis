"""Download OpenAI's research-area pages (second peer AI-lab corpus) and list their metadata.

Takes every URL in four of openai.com's category sitemaps - research, publication, safety-and-alignment, science
(the site's research areas; robots.txt allows all but an unrelated folder) - downloads each page unmodified to
openai/raw/ (one request per second), and writes openai/raw/manifest.csv: URL, the sitemaps it is listed in,
published date (the page's first <time datetime>), title (og:title), retrieval time, bytes and SHA-256.
Selection of the study period and of research posts is done afterwards (extract_openai.py), as for DeepMind.
Run:  python collect_openai.py
"""
import csv, gzip, hashlib, os, re, time, urllib.request
from datetime import datetime, timezone
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.OPENAI, 'raw')
UA = {'User-Agent': 'Mozilla/5.0 (corpus research script; one request per second)', 'Accept-Encoding': 'identity'}
SITEMAPS = ['research', 'publication', 'safety-and-alignment', 'science']


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        data = r.read()
        return r.status, gzip.decompress(data) if data[:2] == b'\x1f\x8b' else data


os.makedirs(RAW, exist_ok=True)
where = {}
for sm in SITEMAPS:
    _, x = get(f'https://openai.com/sitemap.xml/{sm}/')
    for u in re.findall(r'<loc>([^<]+)</loc>', x.decode('utf-8')):
        where.setdefault(u, []).append(sm)
    time.sleep(1)
rows = []
for i, url in enumerate(sorted(where)):
    slug = url.rstrip('/').rsplit('/', 1)[-1]
    path = os.path.join(RAW, slug + '.html')
    try:
        if os.path.exists(path):
            status, data = 200, open(path, 'rb').read()
        else:
            status, data = get(url)
            open(path, 'wb').write(data)
            time.sleep(1)
        s = BeautifulSoup(data.decode('utf-8', errors='replace'), 'lxml')
        t = s.find('time', attrs={'datetime': True})
        og = s.find('meta', attrs={'property': 'og:title'})
        rows.append({'url': url, 'slug': slug, 'sitemaps': ' '.join(where[url]), 'status': status,
                     'date': t['datetime'][:10] if t else '', 'title': og['content'] if og else '',
                     'retrieved': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'bytes': len(data),
                     'sha256': hashlib.sha256(data).hexdigest()})
    except Exception as e:
        rows.append({'url': url, 'slug': slug, 'sitemaps': ' '.join(where[url]), 'status': f'error: {e}'})
    if i % 50 == 0:
        print(i, len(where), flush=True)
with open(os.path.join(RAW, 'manifest.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['url', 'slug', 'sitemaps', 'status', 'date', 'title', 'retrieved', 'bytes', 'sha256'])
    w.writeheader(); w.writerows(rows)
print(len(rows), 'pages;', sum(1 for r in rows if str(r['status']) == '200'), 'downloaded')
