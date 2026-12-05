"""Hacker News submissions of the 110 Anthropic articles, from HN's public search API (https://hn.algolia.com/api).

For each article, the slug of its URL (manifest.csv; e.g. "smart-contracts") is searched in submitted URLs together
with "anthropic", and a submission counts when its URL is on an anthropic.com host (www, red., alignment. ...) and
its last path segment is exactly that slug. This catches the same article posted from another Anthropic address
(Frontier Red Team articles are often posted as red.anthropic.com/<year>/<slug>/). Not counted: other pages about
the same work (e.g. a companion paper on transformer-circuits.pub, news coverage), and discussions without a link.
Only public story data is kept (id, title, URL, points, comments, date) - no usernames.

    python collect_hn.py      -> hn_submissions.csv (one row per submission), hn_by_article.csv (one row per article)
Retrieved values are a snapshot: points and comments can still change, mostly in the first days after a post.
"""
import json, os, re, time, urllib.parse, urllib.request
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEAMS = ['alignment', 'economics', 'frontier red team', 'interpretability', 'societal impacts', 'science', 'engineering']
API = 'https://hn.algolia.com/api/v1/search?'


def get(params):
    req = urllib.request.Request(API + urllib.parse.urlencode(params), headers={'User-Agent': 'corpus-research-script'})
    for attempt in range(3):
        try:
            return json.load(urllib.request.urlopen(req, timeout=30))
        except Exception:
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f'HN API failed for {params}')


def slug_of(url):
    path = urllib.parse.urlparse(url).path.rstrip('/')
    return re.sub(r'\.html?$', '', path.split('/')[-1]).lower()


man = pd.read_csv(os.path.join(ROOT, 'reference html', 'manifest.csv'))
man = man[man['folder'].isin(TEAMS)].copy()
man['article'] = man['file'].str.replace(r'\.html$', '', regex=True)
man['slug'] = man['final_url'].fillna(man['url']).map(slug_of)
subs = []
for _, a in man.iterrows():
    page, seen = 0, set()
    while True:
        d = get({'query': f"{a['slug'].replace('-', ' ')} anthropic", 'restrictSearchableAttributes': 'url',
                 'tags': 'story', 'hitsPerPage': 100, 'page': page})
        for h in d['hits']:
            u = h.get('url') or ''
            host = urllib.parse.urlparse(u).netloc.lower()
            if (host == 'anthropic.com' or host.endswith('.anthropic.com')) and slug_of(u) == a['slug'] and h['objectID'] not in seen:
                seen.add(h['objectID'])
                subs.append({'article': a['article'], 'team': a['folder'], 'hn_id': h['objectID'], 'title': h.get('title'),
                             'url': u, 'points': h.get('points') or 0, 'comments': h.get('num_comments') or 0,
                             'submitted': h.get('created_at')})
        page += 1
        if page >= d.get('nbPages', 0) or page >= 10:
            break
        time.sleep(0.3)
    time.sleep(0.3)
S = pd.DataFrame(subs)
S.to_csv(os.path.join(HERE, 'hn_submissions.csv'), index=False, encoding='utf-8-sig')
g = S.groupby('article') if len(S) else None
A = man[['article', 'folder', 'date', 'final_url']].rename(columns={'folder': 'team'}).set_index('article')
if g is not None:
    A['submissions'] = g.size()
    A['points_total'] = g['points'].sum()
    A['comments_total'] = g['comments'].sum()
    A['points_best'] = g['points'].max()
    A['comments_best'] = g['comments'].max()
    A['first_submitted'] = g['submitted'].min()
A = A.fillna({'submissions': 0, 'points_total': 0, 'comments_total': 0, 'points_best': 0, 'comments_best': 0})
A['retrieved'] = pd.Timestamp.now('UTC').strftime('%Y-%m-%d %H:%M UTC')
A.to_csv(os.path.join(HERE, 'hn_by_article.csv'), encoding='utf-8-sig')
posted = (A['submissions'] > 0).sum()
print(f'{len(S)} submissions of {posted} of {len(A)} articles; median best points among posted '
      f'{A.loc[A["submissions"] > 0, "points_best"].median():.0f}; articles with 100+ points {(A["points_best"] >= 100).sum()}')
