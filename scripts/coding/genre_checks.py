"""Proposal (not part of the main analysis): measurable traces of the genre moves the analyst identified -
paragraph length, sentence length, in-text citations and in-text links. Reads the final text files (one
paragraph per line) and, for links, the read-only reference html. Output: misc/genre-checks/genre_checks.txt"""
import glob, os, re, numpy as np
from collections import Counter
from bs4 import BeautifulSoup
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))   # the repository root
TEAMS = ['alignment','economics','frontier red team','interpretability','societal impacts','science','engineering']
corp = {'Anthropic': sum([glob.glob(f'corpus/anthropic-2025-26/txt/{t}/*.txt') for t in TEAMS], []), 'Papers': glob.glob('corpus/research-papers/txt/*.txt'),
        'DeepMind': glob.glob('corpus/peer-labs/deepmind/txt/*.txt'), 'SPR': glob.glob('corpus/press-releases/sample/*.txt'), 'MICUSP': glob.glob('corpus/student-reports/*.txt')}
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
CITE = re.compile(r"\([A-Z][A-Za-z'\-]+(?: et al\.?| and [A-Z][A-Za-z'\-]+| & [A-Z][A-Za-z'\-]+)?,? (?:19|20)\d\d[a-z]?(?:[;,] [^)]{0,80})?\)|[A-Z][A-Za-z'\-]+ et al\.? \((?:19|20)\d\d[a-z]?\)|\[\d+(?:[,–\-]\s?\d+)*\]")
def text_stats(path):
    paras = []; sents = []; words = 0; cites = 0
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.strip(); n = len(WORD.findall(line)); words += n; cites += len(CITE.findall(line))
        if n >= 8 and re.search(r'[.!?:"”)]$', line):          # a paragraph, not a heading or label
            paras.append(n)
            sents += [len(WORD.findall(s)) for s in re.split(r'(?<=[.!?])\s+(?=[A-Z"“])', line) if len(WORD.findall(s)) >= 3]
    return {'para': np.median(paras) if paras else np.nan, 'sent': np.median(sents) if sents else np.nan,
            'paras_per_1000': 1000 * len(paras) / max(words, 1), 'cites_per_1000': 1000 * cites / max(words, 1), 'words': words}
S = {c: {os.path.basename(p): text_stats(p) for p in files} for c, files in corp.items()}
def dav(x, y):
    x, y = np.array(x, float), np.array(y, float); x, y = x[~np.isnan(x)], y[~np.isnan(y)]
    return (y.mean() - x.mean()) / np.sqrt((x.var(ddof=1) + y.var(ddof=1)) / 2)
print('Per text: median words per paragraph, median words per sentence, paragraphs per 1,000 words, in-text citations per 1,000 words')
print('(corpus means of the per-text values)')
for c in corp:
    v = list(S[c].values())
    print(f'  {c:9} paragraph' if c != 'MICUSP' else f'  {c:9} (no paragraph breaks in these files) sentence {np.nanmean([x["sent"] for x in v]):4.1f} | citations/1,000 {np.mean([x["cites_per_1000"] for x in v]):5.2f}') if c == 'MICUSP' else print(f'  {c:9} paragraph {np.nanmean([x["para"] for x in v]):5.1f} | sentence {np.nanmean([x["sent"] for x in v]):4.1f} | paragraphs/1,000 {np.mean([x["paras_per_1000"] for x in v]):4.1f} | citations/1,000 {np.mean([x["cites_per_1000"] for x in v]):5.2f}')
pairs = [f for f in S['Papers'] if f in S['Anthropic']]
print(f'\nArticle vs its own paper ({len(pairs)} pairs): d (positive = article higher), pairs where the article is higher')
for k, lab in [('para', 'words per paragraph'), ('sent', 'words per sentence'), ('cites_per_1000', 'citations per 1,000 words')]:
    a = [S['Anthropic'][f][k] for f in pairs]; p = [S['Papers'][f][k] for f in pairs]
    print(f'  {lab:28} article {np.nanmean(a):5.1f} vs paper {np.nanmean(p):5.1f} | d {dav(p, a):+.2f} | article higher in {sum(x > y for x, y in zip(a, p))}/{len(pairs)}')
for ref in ['SPR', 'DeepMind']:   # MICUSP texts keep no paragraph breaks
    print(f'  Anthropic vs {ref:8}: words per paragraph d {dav([x["para"] for x in S[ref].values()], [x["para"] for x in S["Anthropic"].values()]):+.2f}, '
          f'words per sentence d {dav([x["sent"] for x in S[ref].values()], [x["sent"] for x in S["Anthropic"].values()]):+.2f}')
# links in the article body (reference html is read only)
kinds = Counter(); per_text = []; anchors = Counter()
words_of = {os.path.splitext(f)[0]: S['Anthropic'][f]['words'] for f in S['Anthropic']}
def kind(h):
    h = h.lower()
    if h.startswith('#'): return 'same page (footnotes, sections)'
    if re.search(r'arxiv\.org|doi\.org|openreview|aclanthology|nature\.com|science\.org|pnas|ssrn|biorxiv|nber\.org|sciencedirect|academic\.oup|\.pdf($|\?)|assets\.anthropic\.com|assets\.claude\.com|cdn\.sanity|proceedings', h): return 'papers, reports and PDFs'
    if h.startswith('/') or re.search(r'transformer-circuits\.pub|anthropic\.com|claude\.(ai|com)', h): return "Anthropic's own pages and products"
    if 'wikipedia.org' in h: return 'Wikipedia'
    if re.search(r'github\.com|huggingface\.co', h): return 'code and data'
    return 'other sites (news, government, other labs, video)'
import random
WORDRE = re.compile(r"[A-Za-z]{2,}")
broad = []; hyper = []; anchors = []; kinds_h = Counter(); art_letters = art_words = 0
for f in sorted(glob.glob('corpus/anthropic-2025-26/reference-html/*.html')):
    stem = os.path.splitext(os.path.basename(f))[0]
    if stem not in words_of: continue
    soup = BeautifulSoup(open(f, encoding='utf-8', errors='replace').read(), 'html.parser')
    for el in soup.select('.VYxBBq_MetalistContainer, .VYxBBq_Cover, .yAH-gG_Actions, dl, nav, footer, header'):   # as to_txt.py, plus page furniture
        el.decompose()
    links = [a for p in soup.find_all(['p', 'li', 'figcaption', 'td']) for a in p.find_all('a') if a.get('href') and not a.get('href').startswith('/search')]
    for a in links: kinds[kind(a['href'])] += 1
    broad.append(1000 * len(links) / max(words_of[stem], 1))
    # the analyst's definition: words or phrases in the running text that are hyperlinked (not footnote markers or bare URLs)
    text_links = []
    for a in links:
        t = ' '.join(a.get_text(' ').split())
        if a.find_parent('sup') or not WORDRE.search(t) or re.match(r'(https?://|www\.)', t, re.I):
            continue
        text_links.append(a); anchors.append((t, kind(a['href']), stem))
        kinds_h[kind(a['href'])] += 1
    hyper.append(1000 * len(text_links) / max(words_of[stem], 1))
    body = ' '.join(p.get_text(' ') for p in soup.find_all(['p', 'li']))
    ws = WORD.findall(body); art_words += len(ws); art_letters += sum(len(x) for x in ws)
print(f'\nLinks in the Anthropic articles ({len(broad)} articles):')
print(f'  every hyperlink in the article text (earlier count, includes footnote markers): mean {np.mean(broad):.1f} per 1,000 words')
tot = sum(kinds.values())
for k, v in kinds.most_common(): print(f'      {v / tot:5.0%}  {k}')
print(f'  HYPERLINKED WORDS OR PHRASES (footnote markers and bare URLs excluded): mean {np.mean(hyper):.1f} per 1,000 words, median {np.median(hyper):.1f}, '
      f'range {min(hyper):.1f}-{max(hyper):.1f}; articles with none {sum(x == 0 for x in hyper)}')
tot = sum(kinds_h.values())
for k, v in kinds_h.most_common(): print(f'      {v / tot:5.0%}  {k}')
lens = [len(WORD.findall(t)) for t, _, _ in anchors]
aw = [x for t, _, _ in anchors for x in WORD.findall(t)]
print(f'  linked phrase length: median {np.median(lens):.0f} words; 1 word {np.mean([l == 1 for l in lens]):.0%}, 2-4 words {np.mean([2 <= l <= 4 for l in lens]):.0%}, 5+ words {np.mean([l >= 5 for l in lens]):.0%}')
print(f'  word length inside linked phrases {np.mean([len(x) for x in aw]):.2f} letters, against {art_letters / art_words:.2f} in the article text overall')
generic = re.compile(r'^(here|this|this post|this paper|our paper|the paper|full paper|read the (full )?(paper|report|post)|paper|report|blog post|post|link|this link|this report|announcement|technical report|system card|full report)$', re.I)
print(f'  generic link text ("here", "the paper", "full report"...): {np.mean([bool(generic.match(t)) for t, _, _ in anchors]):.0%}')
print('  most frequent linked phrases: ' + ', '.join(f'"{t}" {n}' for t, n in Counter(t.lower() for t, _, _ in anchors).most_common(15)))
rng = random.Random(2022)
print('  random sample of linked phrases (destination):')
for t, k, s in rng.sample(anchors, 30): print(f'      "{t[:70]}" -> {k}')
