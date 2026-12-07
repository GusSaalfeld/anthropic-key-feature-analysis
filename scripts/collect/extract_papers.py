"""Convert the downloaded papers into prose-only text files for MAT, cleaned to match the other corpora:
corpus/research-papers/txt/<article file name>.txt, so each paper pairs with its article.

Sources and how their structure is identified (no layout guessing):
  arXiv papers (HTML)            arXiv's LaTeXML markup labels the title, authors, sections, figures,
                                 tables, equations, footnotes, bibliography and appendices
  Transformer Circuits (HTML)    the site's Distill markup labels citations, footnotes, figures, appendix
  PDF papers                     GROBID 0.9.1 (run separately: grobid_pdfs.py) converts each PDF to TEI XML,
                                 labelling header, abstract, body sections, figures and captions, tables,
                                 formulas, footnotes, references and back matter (annex, acknowledgements)

Kept: title, abstract, body text (introduction to discussion/conclusion, plus Methods sections), headings,
figure and table captions, footnotes.
Removed: author lists and affiliations, references, appendices and supplementary material,
acknowledgements, author contributions, funding and availability statements, tables, equations and maths,
code and listings, prompts and transcripts in boxes or figures, bare URLs.
Then the same line pipeline as to_txt.py: plain ASCII, lines without letters dropped, runs of 3+ short
fragments (table and chart labels) dropped; plus, for papers, lines that are mostly symbols (flattened
maths) dropped and sentences broken across lines rejoined.

The 2 pure-mathematics papers are written to papers/excluded (mathematical notation)/ instead of the corpus
folder: their prose is mostly inline notation that a part-of-speech tagger cannot process. 20 papers remain.
Only the 22 papers that are separate documents are converted; "Read in PDF" copies of an article (90%+ of
the article's text found in the PDF) are skipped. Word counts are written to papers/extraction_log.csv.
Run:  python scripts/collect/extract_papers.py
"""
import csv, glob, os, re, unicodedata, warnings
from collections import Counter
warnings.filterwarnings('ignore')
from bs4 import BeautifulSoup, NavigableString

stats = Counter()                                     # used by to_ascii (non-ASCII characters dropped)
HERE = os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import paths
RAW = os.path.join(paths.PAPERS, 'raw')
TEI = os.path.join(paths.PAPERS, 'grobid')
OUT = paths.PAPERS                    # extraction_log.csv
TXT_DIR = os.path.join(OUT, 'txt')                    # the papers corpus: MAT is run on this folder
MATH_DIR = os.path.join(OUT, 'excluded (mathematical notation)')
# pure-mathematics papers whose prose is mostly inline notation (59% and 81% of words in symbol-heavy
# paragraphs), which a part-of-speech tagger cannot process: extracted, but kept out of the corpus
MATH = ['discovering-cryptographic-weaknesses', 'riemann-zeta']
src = open(paths.TO_TXT, encoding='utf-8').read()
exec(src[src.index('ASCII = {'):src.index('def prose_like')])        # same ASCII table as the articles
exec(src[src.index('def to_ascii'):src.index('def convert')])

COPIES = ['labor-market-impacts', 'economic-index-march-2026-report', 'anthropic-economic-index-january-2026-report',
          '81k-economics', 'claude-code-expertise', 'economic-index-june-2026-report', 'project-swap',
          'what-work-can-robots-do', 'ai-expectations-gap', 'employment-at-anthropic', 'how-researchers-use-claude',
          'working-with-ai', 'reviewing-the-evidence-on-worker-retraining']
# back-matter headings, used where a source does not label back matter itself
STOP = re.compile(r'^\s*(\d+(\.\d+)*\.?\s+|[A-Z]\.?\s+)?(References|Bibliography|Works Cited|Literature Cited|Appendix|Appendices|'
                  r'Supplementary (Information|Materials?|Figures|Tables|Notes?)|Supporting Information|'
                  r'Acknowledge?ments?|Author Contributions?|Contributions|Data Availability|Code Availability|'
                  r'Data and Code Availability|Competing Interests?|Conflicts? of Interest|Funding)\b.*$', re.I)
METHODS = re.compile(r'^\s*(\d+\.?\s+)?(Methods|Materials and Methods|Online Methods)\s*$', re.I)
BLOCK = ['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'blockquote', 'figcaption', 'div', 'section', 'br', 'tr', 'dt', 'dd']


def finish(lines):
    """The to_txt.py line pipeline, plus clean-up needed for papers."""
    out = []
    for line in lines:
        line = to_ascii(line)
        line = re.sub(r'^\s*(\d+)(\s+\1){1,2}\s+', '', line)             # arXiv footnote marks "7 7 7"
        line = re.sub(r'(https?://|www\.)\S+', '', line)                   # bare URLs (as in the press releases)
        if re.match(r'\s*(We (would )?(also |additionally |further )?(like to |wish to )?(thank|acknowledge|are grateful)|'
                    r'(Thanks|Acknowledge?ments?) (to|go)\b)', line, re.I):
            continue
        line = re.sub(r'[ \t]+', ' ', line).strip()
        line = re.sub(r'\s+([,.;:!?])', r'\1', line)
        if re.search(r'[A-Za-z]', line):
            out.append(line)
    out = [l for i, l in enumerate(out) if i == 0 or l != out[i - 1]]
    merged = []                                   # sentences broken across lines
    for l in out:
        if len(merged) > 1 and not re.search(r'[.!?:;"\')\]]$', merged[-1]) and re.match(r'[a-z(]', l):
            merged[-1] += ' ' + l
        else:
            merged.append(l)
    out = [l for i, l in enumerate(merged)        # mostly symbols: maths flattened into text
           if i == 0 or sum(c.isalpha() or c.isspace() for c in l) / len(l) >= 0.8]
    short = [len(l.split()) <= 4 and not re.search(r'[.!?:]["\')]?$', l) for l in out]
    keep, i = [True] * len(out), 1                # line 0 is the title: always kept
    while i < len(out):
        j = i
        while j < len(out) and short[j]:
            j += 1
        if j - i >= 3:
            keep[i:j] = [False] * (j - i)
        i = max(j, i + 1)
    return [l for l, k in zip(out, keep) if k]


def html_text(root, cut_at):
    """Text of an HTML subtree with one line per block element, stopping at the first back-matter heading."""
    for h in root.find_all(['h1', 'h2', 'h3', 'h4']):
        if h.parent is not None and cut_at.match(' '.join(h.get_text(' ', strip=True).split())):
            for el in list(h.find_all_next()):
                if el.parent is not None:
                    el.extract()
            h.extract()
            break
    for el in root.find_all(BLOCK):
        el.insert_before(NavigableString('\n'))
        el.append(NavigableString('\n'))
    return root.get_text('').split('\n')


def footnotes(root, selector):
    notes = []
    for n in root.select(selector):
        notes.append(' '.join(n.get_text(' ', strip=True).split()))
        n.decompose()
    return notes


def captions_only(soup, root, fig_selector):
    """Replace each figure (and the boxes, plots or tables inside it) with its caption."""
    for fig in root.select(fig_selector):
        if fig.parent is None:
            continue
        caps = fig.find_all('figcaption') or fig.select('.text-caption')
        new = soup.new_tag('div')
        for c in caps:
            p = soup.new_tag('p')
            p.string = ' '.join(c.get_text(' ', strip=True).split())
            new.append(p)
        fig.replace_with(new)


def arxiv(path):
    s = BeautifulSoup(open(path, encoding='utf-8', errors='replace').read(), 'lxml')
    doc = s.find(class_='ltx_document')
    title = ' '.join(doc.find(class_='ltx_title_document').get_text(' ', strip=True).split())
    for el in doc.select('.ltx_title_document, .ltx_authors, .ltx_bibliography, .ltx_appendix, .ltx_acknowledgements, '
                         '.ltx_dates, .ltx_keywords, .ltx_classification, .ltx_pagination, .ltx_page_footer, '
                         '.ltx_listing, .ltx_lstlisting, table.ltx_equation, table.ltx_equationgroup, .ltx_eqn_table, '
                         'math, .ltx_Math, .ltx_ERROR, svg, img, .ltx_tag_section, .ltx_tag_subsection, '
                         '.ltx_tag_subsubsection, .ltx_tag_paragraph'):
        el.decompose()
    notes = footnotes(doc, '.ltx_note')
    for el in doc.select('.ltx_note_mark, sup.ltx_note_mark'):
        el.decompose()
    for el in doc.select('.ltx_inline-block, .ltx_minipage'):        # boxed prompts and transcripts
        if el.parent is not None and el.find(class_=['ltx_p', 'ltx_para']):
            el.decompose()
    captions_only(s, doc, 'figure')
    for el in doc.select('table, .ltx_tabular'):
        el.decompose()
    return title, html_text(doc, STOP) + notes


def circuits(path):
    s = BeautifulSoup(open(path, encoding='utf-8', errors='replace').read(), 'lxml')
    t = s.find('d-title')
    title = ' '.join((t.find('h1') if t and t.find('h1') else s.find('h1')).get_text(' ', strip=True).split())
    body = s.find('d-article') or s.body
    for el in body.select('script, style, svg, img, d-title, d-byline, d-cite, d-math, d-toc, d-tochead, d-appendix, '
                          'd-bibliography, .visual-toc-top, .article-header, .author, .authors, pre, button, table, '
                          'canvas, iframe, video, .prompt-block, email, scratchpad_reasoning, kbd'):
        el.decompose()
    for el in body.find_all(lambda tag: ':' in tag.name):        # custom transcript tags, e.g. <tool_use:email>
        el.decompose()
    notes = footnotes(body, 'd-footnote')
    captions_only(s, body, 'figure')
    return title, html_text(body, STOP) + notes


def tei(path):
    """GROBID TEI XML: title, abstract, body divisions (headings, paragraphs, list items), figure and table
    captions, footnotes. <back> (annex, acknowledgements, references...) and <listBibl> are never read;
    formulas and table contents are dropped. GROBID sometimes leaves back matter in <body>, so body
    divisions headed like back matter are skipped too (until a later Methods heading)."""
    s = BeautifulSoup(open(path, encoding='utf-8').read(), 'xml')
    clean = lambda el: ' '.join(el.get_text(' ', strip=True).split())
    t = s.find('titleStmt').find('title')
    title = clean(t) if t else ''
    lines = []
    ab = s.find('profileDesc') and s.find('profileDesc').find('abstract')
    if ab:
        lines += [clean(p) for p in ab.find_all('p')]
    body = s.find('text').find('body')
    for el in body.find_all(['formula', 'table']):
        el.decompose()
    notes = [clean(n) for n in body.find_all('note', attrs={'place': 'foot'})]
    for n in body.find_all('note'):
        n.decompose()
    skipping = False
    for el in body.find_all(['head', 'p', 'item', 'figDesc'], recursive=True):
        if el.name == 'head' and el.parent.name == 'div':
            h = clean(el)
            if STOP.match(h):
                skipping = True
            elif METHODS.match(h):
                skipping = False
            if not skipping:
                lines.append(h)
        elif not skipping and el.name in ('p', 'item') and not el.find_parent('figure'):
            lines.append(clean(el))
        elif not skipping and el.name == 'figDesc':
            lines.append(clean(el))                                 # figure and table captions
    return title, lines + notes


def main():
    log = []
    for path in sorted(glob.glob(os.path.join(RAW, '*.*'))):
        name, ext = os.path.splitext(os.path.basename(path))
        if ext not in ('.pdf', '.html') or any(name.endswith(c) for c in COPIES):
            continue
        if ext == '.pdf':
            teipath = os.path.join(TEI, name + '.tei.xml')
            if not os.path.exists(teipath):
                print(f'{name[:55]:55} no GROBID output yet - run grobid_pdfs.py')
                continue
            title, lines = tei(teipath)
            source = 'pdf via GROBID'
        else:
            html = open(path, encoding='utf-8', errors='replace').read()
            title, lines = arxiv(path) if 'ltx_document' in html[:300000] else circuits(path)
            source = 'arXiv HTML' if 'ltx_document' in html[:300000] else 'Transformer Circuits HTML'
        lines = finish([title] + [l for l in lines if l.strip()])
        txt = '\n\n'.join(lines) + '\n'
        folder = MATH_DIR if any(name.endswith(m) for m in MATH) else TXT_DIR
        os.makedirs(folder, exist_ok=True)
        open(os.path.join(folder, name + '.txt'), 'w', encoding='ascii', newline='\r\n').write(txt)
        log.append({'article': name, 'source': source, 'words kept': len(txt.split()), 'title': lines[0],
                    'in corpus': folder == TXT_DIR})
        print(f'{name[:55]:55} {source:26} {len(txt.split()):6}  {lines[0][:45]}')
    with open(os.path.join(OUT, 'extraction_log.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.DictWriter(fh, fieldnames=list(log[0]))
        w.writeheader()
        w.writerows(log)


if __name__ == '__main__':
    main()
