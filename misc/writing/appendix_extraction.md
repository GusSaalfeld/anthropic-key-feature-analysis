# Appendix: how the texts were extracted

Every corpus was reduced to the authors' running prose before tagging, so that differences between corpora reflect
the writing, not page furniture. The rules were written per source, because each site marks up its pages
differently, and are applied by scripts published with the study. The scripts run on archived, unmodified copies
of the pages (each listed with its URL, retrieval time and SHA-256 checksum), so they give the same texts every time.

## Rules per corpus

| Corpus | Source | Removed | Kept | Script |
|---|---|---|---|---|
| Anthropic research articles (110) | archived article pages, reduced to the article (`clean_html.py`, below) | header details (date, team, buttons, cover image), author bylines and credits, images and interactive media, code and other preformatted blocks, reference and citation sections, footnote markers, tables and chart labels (runs of three or more short fragments without sentence punctuation), lines repeated back to back, the French translation of one bilingual article | title, headings, body paragraphs, lists, quotations, figure captions, footnotes | `to_txt.py` |
| Google DeepMind blog posts (48) | archived pages | scripts, images, media, code, tables; date, section and author line; names under pull quotes; buttons and calls to action ("Learn more about X"); related posts; acknowledgements and author sections | title, lead, body, headings, lists, quotations, captions | `scripts/collect/extract_deepmind.py`, then the line rules of `to_txt.py` |
| OpenAI research posts (62) | archived pages, the `<article>` element | navigation, table of contents, date line, buttons, images, code, tables, interactive figures, related-post cards | title, body, headings, captions of figures | `scripts/collect/extract_openai.py`, then `to_txt.py` |
| Science press releases (2,943) | full text from a published dataset (no HTML) | closing sections after "###", media contacts, "About <institution>", notes to editors, references, acknowledgements; EurekAlert!'s metadata block; funding statements; co-author lists, contact and social-media lines; URLs and DOIs (7.2% of words; every removal logged) | release title and body, datelines, quotations, "About the study" sections | `scripts/collect/clean_eurekalert.py` |
| Student reports, MICUSP (153) | the corpus's token files (no HTML) | nothing removed; one tokeniser error repaired ("it s" -> "its", 508 times) | body prose (the source has no reference lists and almost no tables) | `corpus/README.txt` |
| Research papers (20) | arXiv LaTeXML HTML, Distill HTML, or PDF through GROBID 0.9.1 | front and back matter, references, figures, tables, formulas, footnotes, appendices, by each format's own structural markup | body text | `scripts/collect/extract_papers.py`, `grobid_pdfs.py` |

**What the line rules removed from the 110 articles** (`audit_to_txt.py`, which replays the extraction and reproduces
every analysed text exactly; full list in `analysis/3-robustness/extraction_audit.txt`):

| Rule | Removed | What it was |
|---|---|---|
| Author bylines (first lines of an article) | 26 lines, 283 words, 20 articles | author lists and "*equal contribution" notes only |
| Runs of 3+ short lines without sentence punctuation | 27 runs, 627 words, 10 articles | table cells, chart labels, tab names, file hashes, one credits list; one table heading |
| Lines repeated back to back | 30 lines, 1,927 words, 4 articles | a figure caption repeated once per tab panel (kept once) |
| "Read the paper" / "View the report" lines | none | these buttons are already removed with the article header |

No running prose was removed. Hyperlinks stay as text: of the 3,001 links in the articles, 2,188 sit inside
paragraphs, and their words remain part of the sentence; only the link itself is dropped. One known residue: three
short name lists (29 words) remain in the OpenAI corpus (about 0.2 proper nouns per 1,000 words).

All corpora then get the same character conversion to ASCII (curly quotes, dashes and ellipses to their ASCII
forms; accented letters to their base letters), because MAT expects plain ASCII text.

## Check against an established extractor

The three web-page corpora were extracted a second time with Trafilatura 2.4.0 (Barbaresi 2021), with its
documented options only (plain text; comments, tables, images, links and formatting off; code blocks removed),
and tagged again with MAT and MFTE (check D, its reading rule written before extraction). Every robust theme
feature stays key in the same direction, and so do the features distinct from both peer labs; Dimension 1 keeps
its direction against every corpus. The results therefore do not depend on this study's extraction rules.

Trafilatura was not used as the main extraction. Measured against this study's texts, it keeps 93% of the
Anthropic articles' body prose, 87% of DeepMind's and 90% of OpenAI's, and adds between 3.5% and 10% other text (an
untranslated French version, acknowledgements, author lists, product promotion). No documented setting closes the
gap: keeping more text also keeps tables and image descriptions. Because its errors differ by site, it would add a
source of difference between the corpora being compared.

## The first step for the Anthropic articles

Each archived Anthropic page is first reduced to its article: the article header and content area, without the
table of contents, the side panel, interface controls (buttons such as "Copy" and "Read more", tab strips) and
hidden styling (`clean_html.py`). This step was first done before the scripts were written down; `clean_html.py`
records it, and rebuilding all 110 articles from the archived pages with it gives exactly the same texts as those
analysed.
