"""Download Google DeepMind blog posts (peer AI-lab corpus) and list their metadata.

Takes every /blog/ URL in https://deepmind.google/sitemap.xml (robots.txt allows all), downloads each page
unmodified to deepmind/raw/ (one request per second), and writes deepmind/raw/manifest.csv with the
page's own metadata: published date (article:published_time), section (article:section), authors,
title, URL, retrieval time, bytes and SHA-256. Some responses arrive gzip-compressed even when not
requested; those pages are stored decompressed (as HTML). Selection of the study period and of research
posts is done afterwards from the manifest (extract_deepmind.py).   Run:  python collect_deepmind.py
"""
import csv, gzip, hashlib, os, re, time, urllib.request
from datetime import datetime, timezone
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.DEEPMIND, 'raw')
UA = {'User-Agent': 'Mozilla/5.0 (corpus research script; one request per second)', 'Accept-Encoding': 'identity'}


def ungzip(data):
    """Some responses arrive gzip-compressed even when not requested; store the page itself (HTML)."""
    return gzip.decompress(data) if data[:2] == b'\x1f\x8b' else data


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.status, ungzip(r.read())


os.makedirs(RAW, exist_ok=True)
_, sm = get('https://deepmind.google/sitemap.xml')
urls = sorted(set(u for u in re.findall(r'<loc>([^<]+)</loc>', sm.decode('utf-8'))
                  if '/blog/' in u and not u.rstrip('/').endswith('/blog')))
rows = []
for i, url in enumerate(urls):
    slug = url.rstrip('/').rsplit('/', 1)[-1]
    path = os.path.join(RAW, slug + '.html')
    try:
        if os.path.exists(path):
            status, data = 200, open(path, 'rb').read()
            if data[:2] == b'\x1f\x8b':                   # saved compressed by an earlier run: repair
                data = ungzip(data)
                open(path, 'wb').write(data)
        else:
            time.sleep(1)
            status, data = get(url)
            open(path, 'wb').write(data)
    except Exception as e:
        rows.append({'slug': slug, 'url': url, 'error': str(e)[:80]})
        continue
    s = BeautifulSoup(data, 'lxml')
    meta = lambda p: (s.find('meta', property=p) or {}).get('content', '')
    rows.append({'slug': slug, 'date': meta('article:published_time')[:10], 'section': meta('article:section'),
                 'authors': meta('article:author'), 'title': (s.title.get_text(strip=True) if s.title else '').replace(' — Google DeepMind', ''),
                 'url': url, 'retrieved': datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
                 'http_status': status, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'error': ''})
    if i % 50 == 0:
        print(i, slug, rows[-1].get('date'), rows[-1].get('section'), flush=True)
with open(os.path.join(RAW, 'manifest.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.DictWriter(fh, fieldnames=['slug', 'date', 'section', 'authors', 'title', 'url', 'retrieved', 'http_status',
                                       'bytes', 'sha256', 'error'])
    w.writeheader()
    w.writerows(rows)
print('done', len(rows))
