"""Prose-only versions of the 2,943 sampled EurekAlert! releases (same sample as eurekalert_sample.csv).

Removes the non-prose material that was also removed from the Anthropic texts (credits, references,
contacts, metadata), so all three corpora are cleaned to one standard:
  1. closing sections: from a heading such as "Reference(s)", "Media contact", "Acknowledgements",
     "Journal Information", "About ...", "###", "For more information", "Notes to editors" to the end
     (only when the heading is in the second half of the release)
  2. EurekAlert!'s metadata block at the end: short lines without sentence punctuation (DOI, research
     method, subject, article title, publication date, journal, keyword lists)
  3. in the body: co-author list paragraphs, funding sentences, contact lines (e-mail, phone),
     social-media/link lines, and bare URLs
Everything removed is logged in eurekalert_removed.csv.

Needs the dataset files (nicolauduran45/eurekalert2papers on Hugging Face) - pass their folder:
    python clean_eurekalert.py <folder with part0.parquet and part1.parquet>
"""
import csv, os, re, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
OUT = paths.SPR
SAMPLE = os.path.join(paths.PRESS, 'eurekalert_sample.csv')
src = sys.argv[1]

# reuse the corpus's ASCII conversion so all corpora are encoded the same way
code = open(paths.TO_TXT, encoding='utf-8').read()
ns = {}
exec(code.split('def prose_like')[0], ns)
exec('def to_ascii' + code.split('def to_ascii')[1].split('def convert')[0], ns)
to_ascii = ns['to_ascii']

SECTION = re.compile(r'''^(?:\#\#\#|\#\ \#\ \#|-30-|references?|reference\ list|literature|citation|citations|original\ (?:source|publication|article)
    |source|paper|publication|article|study|journal|journal\ information|publication\ details|bibliographic\ (?:data|information)
    |media\ contacts?|press\ contacts?|contacts?|contact\ information|for\ more\ information.*|more\ information
    |acknowledge?ments?|funding|funding\ information|disclosures?|conflicts?\ of\ interest|competing\ interests?
    |notes?\ (?:to|for)\ editors?|editors?'?\ notes?|about\ (?!the\ (?:study|research|paper|trial|findings|project|survey|data)\b).{0,80}
    |keywords?|tags?)[:.]?$''', re.I | re.X)   # "About the study" sections describe the research: kept
METHOD_SUBJECT = re.compile(r'''^(?:experimental\ study|observational\ study|data/statistical\ analysis|computational\ simulation/modeling
    |randomized\ controlled/clinical\ trial|meta-analysis|systematic\ review|survey|case\ study|literature\ review|commentary/editorial
    |news\ article|people|animals|cells|human\ tissue\ samples|not\ applicable|animal\ tissue\ samples)$''', re.I | re.X)
DATE = re.compile(r'^\d{1,2}-[A-Z][a-z]{2}-\d{4}$')
DOI = re.compile(r'^(?:doi:?\s*)?(?:https?://(?:dx\.)?doi\.org/)?10\.\d{4,}/\S+$', re.I)
SENT_END = re.compile(r'[.!?]["\')\]]?$')
# co-author LISTS ("Co-authors are/include ...", "Other authors of the study were ..."), not quotations
# introduced by a co-author's name ("Co-author Dr Jenny Zhou: '...'")
COAUTHORS = re.compile(r'''^(?:(?:the\ )?(?:study's\ |paper's\ |other\ |additional\ )?co-?authors?|other\ authors?|additional\ authors?
    |(?:the\ )?authors?\ (?:of|on)\ the\ (?:study|paper|research)|the\ (?:study|paper)'s\ (?:other\ )?authors)
    (?:\ (?:of|on)\ the\ (?:new\ )?(?:study|paper|research|article))?
    \ (?:are|were|include|included|includes|is|was)\b''', re.I | re.X)
# A sentence is a funding statement when the funding clause is its main clause: it opens the sentence
# (no comma before it, so relative clauses like "the study, which was supported by X, is published..." stay),
# and it is not about evidence ("is supported by data") or publication.
FUNDING = re.compile(r'^[^,]{0,90}?\b(?:was|were|is|are|has\ been|have\ been)\s+(?:also\s+|partly\s+|partially\s+|primarily\s+|generously\s+)?'
                     r'(?:funded|supported|financed|sponsored)(?:\s+in\s+part)?\s+(?:by|through)\b(?!\s+(?:the\s+)?(?:evidence|data|findings|results|observations|fact)\b)'
                     r'|^[^,]{0,60}?\breceived\s+(?:funding|financial\s+support|support)\s+from\b|^funding\b|\bgrant\s+(?:no|number|#)', re.I)
CONTACT = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+|\b(?:tel|telephone|phone|mobile|fax)\s*:|(?:\+\d{1,3}[\s.-]?)\(?\d{1,4}\)?[\s.-]\d{2,4}[\s.-]\d{3,4}'
                     r'|\(\d{3}\)\s?\d{3}-\d{4}|\b\d{3}-\d{3}-\d{4}\b', re.I)
URL = re.compile(r'(?:https?://|www\.)\S+|\b(?:doi:?\s*)?10\.\d{4,}/[^\s,;)]+', re.I)
# competing-interest / disclosure statements (credits material, like funding statements)
COI = re.compile(r'\bcompeting\s+(?:financial\s+)?interests?\b|\bconflicts?\s+of\s+interests?\b|\boutside\s+the\s+submitted\s+work\b'
                 r'|\bco-?founders?\s+of\b[^.]{0,80}\bpatent', re.I)
ABBREV = re.compile(r'(?:\b[A-Z]\.|\bU\.S\.|\bU\.K\.|\b(?:Dr|Mr|Mrs|Ms|Prof|St|No|Inc|Ltd|Co|Jr|Sr|vs|al|e\.g|i\.e|Fig|Dept|Univ|Corp|Ave|Mt)\.)$')


def sentences(p):
    """Split a paragraph into sentences without breaking at abbreviations (U.S., John M., Dr., et al.)."""
    parts, out = re.split(r'(?<=[.!?])\s+(?=[A-Z"])', p), []
    for s in parts:
        if out and ABBREV.search(out[-1]):
            out[-1] += ' ' + s
        else:
            out.append(s)
    return out


def words(t):
    return len(t.split())


def clean(text):
    removed = []
    paras = [p.strip() for p in text.split('\n') if p.strip()]
    title, body = paras[0], paras[1:]
    # 1. closing sections: a closing heading after at least half of the release's words (position is
    #    measured in words, because releases often end with many short metadata lines), or "###" at the
    #    end of a paragraph
    total, seen = sum(words(p) for p in body) or 1, 0
    for i, p in enumerate(body):
        if '###' in p and seen + words(p.split('###')[0]) >= total / 2 and p.strip() != '###':
            head, tail = p.split('###', 1)
            removed.append(('closing section', '###' + tail + '\n' + '\n'.join(body[i + 1:])))
            body = body[:i] + ([head.strip()] if head.strip() else [])
            break
        if (seen >= total / 2 or (p.strip() == '###' and seen >= total / 4)) and SECTION.match(p) and words(p) <= 14 \
                and not SENT_END.search(p.rstrip(':')):
            removed.append(('closing section', '\n'.join(body[i:])))
            body = body[:i]
            break
        seen += words(p)
    # 2. trailing metadata block: only when the run of short, unpunctuated closing lines contains a hard
    #    metadata marker (DOI, EurekAlert! date, method/subject label, "Journal" label). Then remove from the
    #    first marker - plus the line just before it (journal name or article title) - to the end. A run
    #    with no marker is real content (e.g. a closing list) and is kept.
    def is_anchor(p):
        return bool(DATE.match(p) or DOI.match(p) or METHOD_SUBJECT.match(p) or re.match(r'(?i)^journal\b', p))
    j = len(body)
    while j > 0 and (is_anchor(body[j - 1]) or COI.search(body[j - 1]) or (words(body[j - 1]) <= 40 and not SENT_END.search(body[j - 1]))):
        j -= 1
    anchors = [k for k in range(j, len(body)) if is_anchor(body[k])]
    if anchors:
        # a short run is the metadata block itself: remove all of it; in a long run, start at the
        # first marker (plus the journal name / title line before it) so a closing list is not lost
        start = j if len(body) - j <= 8 else max(j, anchors[0] - 1)
        for p in body[start:]:
            removed.append(('metadata', p))
        body = body[:start]
    # 2b. a EurekAlert! metadata block interrupted by a punctuated title or a disclosure line: two or more
    #     method/subject/date markers among the last 12 paragraphs. Cut from the first of them (plus up to two
    #     short lines before it: journal name, DOI) to the end; what follows is disclosures or author notes.
    tail = range(max(0, len(body) - 12), len(body))
    marks = [k for k in tail if DATE.match(body[k]) or METHOD_SUBJECT.match(body[k])]
    if len(marks) >= 2:
        start = marks[0]
        for _ in range(2):
            if start - 1 >= 0 and words(body[start - 1]) <= 12 and not SENT_END.search(body[start - 1]):
                start -= 1
        for p in body[start:]:
            removed.append(('metadata', p))
        body = body[:start]
    # lines without letters (dividers such as "# # #", "***")
    for p in [p for p in body if not re.search(r'[A-Za-z]', p)]:
        removed.append(('divider', p))
    body = [p for p in body if re.search(r'[A-Za-z]', p)]
    # 3. body: co-author lists, contact and link lines, funding sentences, URLs
    kept = []
    for p in body:
        if COAUTHORS.match(p) or (CONTACT.search(URL.sub('', p)) and words(p) <= 40) or (URL.search(p) and words(URL.sub('', p)) <= 8):
            removed.append(('credits/contact/link line', p))
            continue
        keep_s = []
        for s in sentences(p):
            if CONTACT.search(URL.sub('', s)) or re.match(r'(?:please\s+)?(?:follow|connect\s+with|find\s+us|like\s+us|visit)\b.{0,80}\b(?:twitter|facebook|instagram|linkedin|website|@\w)', s, re.I) \
                    or re.fullmatch(r'[\s\W]*@\w+[\s\W]*', s):
                removed.append(('contact/social sentence', s))
            elif FUNDING.search(s) and 'publish' not in s.lower():
                removed.append(('funding sentence', s))
            elif COI.search(s):
                removed.append(('disclosure sentence', s))
            else:
                keep_s.append(s)
        p = ' '.join(keep_s)
        for h in re.findall(r'\(?(?<![\w@])@\w{2,}\)?', p):          # social-media handles inside prose
            removed.append(('URL', h))
        p = re.sub(r'\s*\(?(?<![\w@])@\w{2,}\)?', '', p)
        if URL.search(p):
            for u in URL.findall(p):
                removed.append(('URL', u))
            p = re.sub(r'\s{2,}', ' ', URL.sub('', p)).strip()
        if p:
            kept.append(p)
    return title, kept, removed


sample = pd.read_csv(SAMPLE, dtype={'file_id': str})
data = pd.concat([pd.read_parquet(os.path.join(src, f'part{i}.parquet'), columns=['eurekaalert_id', 'eurekaalert_title', 'eurekaalert_text'])
                  for i in (0, 1)])
data = data[data['eurekaalert_id'].isin(set(sample['file_id']))].drop_duplicates('eurekaalert_id')
log, before_total, after_total = [], 0, 0
for _, r in data.iterrows():
    raw = to_ascii(r['eurekaalert_text'])
    raw = '\n'.join(re.sub(r'[ \t]+', ' ', l).strip() for l in raw.split('\n'))
    title = to_ascii(r['eurekaalert_title'] or '').strip()
    _, kept, removed = clean((title or 'x') + '\n' + raw)
    out = (title + '\n\n' if title else '') + '\n\n'.join(kept) + '\n'
    open(os.path.join(OUT, f"{r['eurekaalert_id']}.txt"), 'w', encoding='ascii', newline='\r\n').write(out)
    before_total += words(raw); after_total += words('\n'.join(kept))
    for kind, t in removed:
        log.append({'file_id': r['eurekaalert_id'], 'removed': kind, 'words': words(t), 'text': t[:500]})
pd.DataFrame(log).to_csv(os.path.join(paths.PRESS, 'eurekalert_removed.csv'), index=False, encoding='utf-8-sig')
print(f'{len(data)} releases; body words {before_total} -> {after_total} ({100 * (before_total - after_total) / before_total:.1f}% removed)')
print(pd.DataFrame(log).groupby('removed')['words'].agg(['count', 'sum']).sort_values('sum', ascending=False).to_string())
