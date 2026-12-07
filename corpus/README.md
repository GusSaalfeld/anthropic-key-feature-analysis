# Corpora: sources, selection, cleaning and checks

*Last updated 7 Dec 2026: Markdown version; folder names follow the repository's layout of 5 Dec 2026; key-feature
counts updated to the cluster-robust intervals.* Validation details:
[validation summary](../analysis/3-robustness/validation/validation-summary.md). Every result: the
[analysis index](../analysis/README.md).

The study compares Anthropic's online research articles with the two corpora of Batchelor & Smith (2026), plus
further comparisons added to test specific claims:

> Batchelor, J., & Smith, J. (2026). Communicating science to the public: A comparison of lexicogrammatical
> features in student-produced and popular science writing. In M. F. Williams & L. Melonçon (Eds.), *Liminality:
> The work of resilience in technical communication* (pp. 183–211). WAC Clearinghouse.
> https://doi.org/10.37514/TPC-B.2026.2869.2.08

## Corpora

Word counts are whitespace-separated words in the final text files.

| Corpus | Folder | Texts | Words | Median | Role |
|---|---|--:|--:|--:|---|
| Anthropic research articles | `anthropic-2025-26/txt/<team>/` | 110 | 381,670 | 2,682 | study corpus, 27 Nov 2025 – 27 Nov 2026 |
| Science press releases (SPR) | `press-releases/sample/` | 2,943 | 1,858,192 | 591 | the chapter's popular-science corpus, rebuilt |
| Student science reports (MICUSP) | `student-reports/` | 153 | 389,803 | 2,017 | the chapter's academic corpus, rebuilt |
| Research papers (paired) | `research-papers/txt/` | 20 | 194,728 | 7,474 | expert write-ups of 20 of the articles |
| Google DeepMind blog posts | `peer-labs/deepmind/txt/` | 48 | 43,828 | 867 | peer AI lab, same year |
| OpenAI research posts | `peer-labs/openai/txt/` | 62 | 96,779 | | second peer AI lab, same year |
| Anthropic articles, earlier year | `anthropic-2024-25/txt/` | 55 | 128,044 | 2,031 | 27 Nov 2024 – 26 Nov 2025 ([its README](anthropic-2024-25/README.md)) |

Other folders, all for checks:

- `press-releases/ai-topic/`: 460 press releases about AI;
- `press-releases/uncleaned/`: the sample before cleaning;
- `extraction-check/`: body-only and Trafilatura re-extractions (check D);
- `tagger-output/mfte/`: MFTE's output for every corpus.

Not a corpus: [`anthropic-research-page/`](anthropic-research-page/) holds a dated copy of Anthropic's research index
page (7 Dec 2026), the one archived page that is shared, kept as the record for citations.

MAT's output sits beside each corpus's texts, in `MAT_<folder>/Statistics/`. Only the lists, manifests, logs and
tagger statistics are in the repository; the texts are not ([WITHHELD.md](../WITHHELD.md);
[`get_corpora.py`](../scripts/collect/get_corpora.py) rebuilds the press releases and student reports).

The chapter's own texts are not published, so SPR and MICUSP were rebuilt from public sources using the chapter's
selection criteria (Methods > Corpus Collection, and Table 8.1).

## Student reports (`student-reports/`): 153 texts, 389,803 words (mean 2,548, SD 1,661)

**Chapter:** 153 texts, 408,019 words, mean 2,667 (SD 1,788).

**Selection** (same as the chapter): MICUSP papers of type "Report" from seven disciplines (natural resources and
environment (NRE), biology (BIO), nursing (NUR), civil and environmental engineering (CEE), industrial and
operations engineering (IOE), physics (PHY), mechanical engineering (MEC)) by final-year undergraduates (G0) and
first- to third-year graduate students (G1–G3). This gives exactly 153 papers, the chapter's number.

**Source:** the complete MICUSP token files in the DocuScope project
(https://github.com/browndw/docuscope-ca-online, `webapp/_corpora/cd/F_MICUSP_by_paper`), because elicorpora.info
blocks automated access. Each text is the paper's tokens joined with their original spacing, so wording is exact;
paragraph breaks are not kept. File names are MICUSP paper IDs (e.g. `BIO_G0_02_1` =
https://elicorpora.info/view?pid=BIO.G0.02.1). Word counts differ slightly from the chapter's because the tools
count words differently.

**Content:** body prose only. The DocuScope copy has no reference lists and almost no tables (the chapter's version
included both). In-text citations remain (they are part of sentences), as do a few figure captions (13 texts) and
short equations (14 texts).

**Repair:** the DocuScope tokeniser had split every "its" into "it s" (508 times); these were rejoined (which is why
the word count is 508 lower than the 390,311 reported before the repair).

**Rebuild:** [`build_micusp.py`](../scripts/collect/build_micusp.py), run by
[`get_corpora.py`](../scripts/collect/get_corpora.py), which downloads `ds_tokens.gz` pinned to DocuScope commit
df01c2a and checks it by SHA-256. The texts are not redistributed.

MICUSP © The Regents of the University of Michigan, 2009; free for study, research and teaching.

## Press releases (`press-releases/sample/`): 2,943 texts, 1,858,192 words after cleaning (mean 631, SD 220)

**Chapter:** 2,943 texts, 2,061,562 words, mean 700 (SD 252), released 2021–2022, collected Dec 2022.

**Source:** the Hugging Face dataset `nicolauduran45/eurekalert2papers` (110,317 EurekAlert! releases with full
text, each linked to the paper it reports), because eurekalert.org blocks automated access. The dataset states no
licence: use the texts for analysis only; do not redistribute them.

**Selection**, as close to the chapter as the data allows:

| Releases | Step |
|--:|---|
| 110,317 | all releases in the dataset (all report published research, as in the chapter) |
| 33,634 | released 2021–2022: paper year 2021 or 2022, and release ID below 975,000 (IDs from about 925,000 run chronologically; 975,000+ are 2023 releases) |
| 32,431 | duplicate texts removed |
| 30,634 | 300 to 2,000 words (the chapter's length limits) |
| 2,943 | random sample to match the chapter's size (pandas `sample`, `random_state=2022`) |

Not reproducible from the data: the chapter also removed picture/video items (the length filter removes most of
these), and its exact release dates and sample are unknown, so these are not the same 2,943 texts but a comparable
sample of the same register, years and length.

Each file is the release title plus body text; the file name is the EurekAlert! release ID.

**Rebuild:** [`get_corpora.py`](../scripts/collect/get_corpora.py) downloads the dataset pinned to revision a7334a5
(SHA-256 checked) and runs [`clean_eurekalert.py`](../scripts/collect/clean_eurekalert.py) and
[`build_spr_variants.py`](../scripts/collect/build_spr_variants.py); every text is checked against
[`corpus_checksums.csv`](corpus_checksums.csv).
[`press-releases/eurekalert_sample.csv`](press-releases/eurekalert_sample.csv) lists every release with its title,
paper year, DOI, journal and URL (its `words` column is the length before cleaning, which the 300–2,000 selection
used, as in the chapter).

No near-duplicates: no two releases share half their text (8-word shingles; validation T8).

### Prose-only cleaning

[`clean_eurekalert.py`](../scripts/collect/clean_eurekalert.py); every removal is logged in
[`press-releases/eurekalert_removed.csv`](press-releases/eurekalert_removed.csv).

All corpora are body prose only, so that differences reflect the writing, not boilerplate. The press releases lost
7.2% of their words (1,969,655 → 1,858,192):

| Words | Removed |
|--:|---|
| 92,253 | closing sections after "###", "Media contact", "About &lt;institution&gt;", "Notes to editors", "Reference", "Acknowledgements" etc. (only when they follow at least half of the text) |
| 30,737 | EurekAlert!'s metadata block (journal, DOI, method/subject labels, article title, date) and the disclosures that follow it |
| 12,098 | funding statements ("This work was supported by ...", as the main clause of a sentence) |
| 5,286 | co-author lists, contact lines, social-media/link lines |
| 1,481 | URLs, DOIs, handles, contact sentences, competing-interest sentences, divider lines |

**Kept on purpose:** datelines ("TUCSON, Arizona –"), quotations, "About the study" sections, figure-style captions
in the body, bullet lists, and sentences that mention funding only in a relative clause ("The study, which was
supported by X, is published in ...").

The 2,943-text sample was not re-drawn: 22 releases are under 300 words after cleaning (the length filter was
applied before cleaning), and 11% are under 400 words, which matters for the type-token ratio (see Analysis).

Audited by hand for false positives (real prose removed): the rules were revised until none were found in the
samples checked; 6 releases keep a stray date line and 10 a method/subject label (a few words).

## Extraction check: Trafilatura (`extraction-check/trafilatura/`)

Check D (2026-12-02; rule in [prespecified checks](../analysis/2-supporting/peer-labs/prespecified-checks.md), D,
written first). The same 110 Anthropic articles, 48 DeepMind posts and 62 OpenAI posts, re-extracted from the
archived pages with Trafilatura 2.4.0 ([`extract_trafilatura.py`](../scripts/collect/extract_trafilatura.py):
documented options only, with comments, tables, images, links and formatting off and `prune_xpath='//pre'` for code
blocks), then only `to_txt`'s ASCII conversion.

Words: Anthropic 349,103 (current 381,670; −8.5%, mostly dropped figure captions), DeepMind 42,317 (−3.4%), OpenAI
94,620 (−2.2%); per text in [`extraction_log.csv`](extraction-check/trafilatura/extraction_log.csv). The current
extraction stays primary; this is a check.

## Press-release variants for validity checks

[`build_spr_variants.py`](../scripts/collect/build_spr_variants.py); MFTE only; results in
[`spr_variant_checks.txt`](../analysis/2-supporting/topic-check/spr_variant_checks.txt).

- **`press-releases/uncleaned/`**: the same 2,943 releases uncleaned (mean 669 words), to test whether the chapter's
  uncleaned text preparation explains the features that do not replicate. Result: it moves word length and nouns
  toward the chapter but not common nouns or present tense; mean |d − chapter| 0.23 → 0.20.
- **`press-releases/ai-topic/`**: 460 releases about AI: same dates, release-ID range, de-duplication, 300–2,000
  words and cleaning as the main sample; the paper's title/abstract and the release title both match an AI pattern;
  none in the main sample (`eurekalert_ai_sample.csv`; removals in `eurekalert_ai_removed.csv`). Result: 20 of the
  22 theme features (plus quantifiers) key against the main sample stay key against these.

Same use restriction as the main sample: analysis only, do not redistribute.

## Body text only (`extraction-check/body-only/`)

Anthropic and the press releases without titles, headings, captions and short unpunctuated lines.
[`build_body_only.py`](../scripts/collect/build_body_only.py); every removed line is in
[`body_only_removed.csv`](extraction-check/body_only_removed.csv).

Anthropic loses 8.7% of its words (mostly lines its HTML marks as headings or captions), the press releases 2.4%
(mostly titles). The rule for short unpunctuated lines (0.6% and 0.7% of words) also removes some short list items.
MICUSP is unchanged: the DocuScope copy is body prose only (one paragraph-free line per file; heading words in 1 of
153 files). MFTE only. Same use restriction for the press-release texts.

## OpenAI (`peer-labs/openai/txt/`): 62 research posts, 96,779 words

The second peer AI-lab corpus.

**Collection** ([`collect_openai.py`](../scripts/collect/collect_openai.py)): every URL in openai.com's research,
publication, safety-and-alignment and science sitemaps (robots.txt allows all but an unrelated folder), 298 pages,
downloaded unmodified one per second to `peer-labs/openai/raw/` with [`manifest.csv`](peer-labs/openai/raw/manifest.csv)
(URL, sitemaps, retrieval time, SHA-256).

**Selection** ([`extract_openai.py`](../scripts/collect/extract_openai.py);
[`selection_log.csv`](peer-labs/openai/selection_log.csv)):

- published 27 Nov 2025 – 27 Nov 2026, by the article's own date line (the page's `<time>` elements belong to
  navigation cards);
- excluded: system and model cards (7), model launches (2), index pages, pages without a date (4) or article (6),
  and the separate researcher blog at `/safety-alignment/` (53). The Anthropic corpus likewise has only the main
  site's research pages, not Anthropic's separate alignment blog.

**Extraction:** the article element, cleaned (navigation, table of contents, date line, buttons, images, code,
tables, interactive figures and related-post cards removed; headings and captions of figures kept), then
`to_txt.py`'s own `convert()`. Tagged with MFTE and with MAT (2026-12-01, same settings as the other corpora: output
in `peer-labs/openai/txt/MAT_txt/` and `ST_txt/`). MAT updates the modified time of the `.txt` files it reads; their
content is unchanged.

**Announcements** (product, programme, funding, event or new-venue announcements, by the rule in
[prespecified checks](../analysis/2-supporting/peer-labs/prespecified-checks.md), C): 9 of the 62 posts, listed in
[`announcements.csv`](../analysis/2-supporting/peer-labs/announcements.csv); used only for a sensitivity check.

## Anthropic articles (`anthropic-2025-26/txt/<team>/`): 110 articles, 7 teams

Every article listed on the seven research team pages, published 27 Nov 2025 – 27 Nov 2026, plus 4 Frontier Red
Team articles the team page omitted (found in the sitemap). Teams: Frontier Red Team 28, Economics 20, Science 20,
Alignment 14, Engineering 14, Societal Impacts 9, Interpretability 5.

**Unmodified pages:** [`anthropic-2025-26/reference-html/`](anthropic-2025-26/reference-html/) (manifest with URLs
and SHA-256). **Excluded by rule:** articles with no team attribution (misc), the Anthropic Institute pages and the
constitution. A sitemap sweep found 2 more research articles from the year, both without a team label (so misc
under the rule): "How scientists use Claude to accelerate research" (15 Jan 2026) and "Claude discovers a novel
enzyme system" (23 Sep 2026).

**Text conversion** ([`to_txt.py`](../scripts/collect/to_txt.py)): header details, bylines, credits, reference
lists, code and pre blocks, tables and chart labels removed; titles, headings, captions and footnotes kept.
Quotations are 2.6% of the words (press releases 22%), so the analysed voice is the authors' own. Step by step,
from web page to text: [anthropic_corpus_steps.md](anthropic-2025-26/anthropic_corpus_steps.md).

**Extraction cross-check** ([`compare_trafilatura.py`](../scripts/frozen/compare_trafilatura.py),
[`extraction-check.txt`](../analysis/3-robustness/extraction-check.txt)): about 90% line agreement with Trafilatura
2.4.0; the differences are captions and some body paragraphs (which Trafilatura drops) and code, transcripts and a
French translation (which it keeps).

## Research papers (`research-papers/txt/`): 20 papers paired with their articles, 194,728 words (mean 9,736)

The full write-ups that Anthropic research articles link to as their source ("Read the paper", "Read the technical
report", "our paper"), for a paired comparison: same research, same organisation, expert audience (cf. Sumner et
al., 2014; Zou & Hyland, 2019). Each file has the same name as its article.

**Collection** ([`collect_papers.py`](../scripts/collect/collect_papers.py)): 35 linked documents downloaded
unmodified to `research-papers/raw/` (manifest with URL, date, size, SHA-256). 13 "Read in PDF" links were PDF
copies of the article itself (91–97% of the article's 8-word sequences found in the PDF) and 1 belonged to an
article outside the corpus: both excluded. 22 papers remain; every one has Anthropic authors (3 are co-written with
university labs).

**Extraction** ([`extract_papers.py`](../scripts/collect/extract_papers.py)), using each source's own structural
markup:

| Papers | Source | Method |
|--:|---|---|
| 9 | arXiv | arXiv's LaTeXML HTML (labels sections, figures, tables, equations, footnotes, bibliography, appendices) |
| 3 | Transformer Circuits | HTML papers (Distill markup: citations, footnotes, figures, appendix) |
| 10 | PDF | GROBID 0.9.1 ([`grobid_pdfs.py`](../scripts/collect/grobid_pdfs.py); standard CRF models, no external consolidation), which labels header, abstract, body, figures, tables, formulas, footnotes, references and back matter. PDFs were processed up to the page before their supplementary material (4 papers), which is excluded anyway. |

**Kept:** title, abstract, body (including Methods), headings, figure/table captions, footnotes. **Removed:**
authors and affiliations, references, appendices and supplements, acknowledgements, contributions,
funding/availability/conflict statements, tables, equations, code, boxed prompts and transcripts, URLs. Then the
same text pipeline as the articles (ASCII, lines without letters and runs of short fragments removed), plus
rejoining of sentences broken across lines and removal of symbol-heavy lines.

**Excluded after extraction:** the 2 pure-mathematics papers (HAWK key recovery; Riemann zeta zeros), whose prose
is mostly inline notation (59% and 81% of words in symbol-heavy paragraphs) that a part-of-speech tagger cannot
process; kept in `research-papers/excluded (mathematical notation)/`. Their articles stay in the Anthropic corpus.
20 papers remain (9 arXiv, 3 Transformer Circuits, 8 PDF).

Trafilatura was tested on the HTML papers too: it keeps references and appendices (up to 5 times the main text), so
it was used only as a cross-check, not for extraction.

Paper scores differ somewhat by source route (Dimension 1: arXiv −19, PDF −17, Transformer Circuits −13), most
likely reflecting the type of paper in each route (interpretability essays vs biology reports) rather than the
extraction.

## Google DeepMind (`peer-labs/deepmind/txt/`): 48 blog posts, 43,828 words (median 867)

**Purpose:** to separate what is Anthropic's from what is typical of AI-lab research blogs.

**Collection** ([`collect_deepmind.py`](../scripts/collect/collect_deepmind.py)): every `/blog/` URL in
deepmind.google's sitemap (robots.txt allows all), 361 pages, downloaded unmodified one per second to
`peer-labs/deepmind/raw/` with [`manifest.csv`](peer-labs/deepmind/raw/manifest.csv) (date, section and authors from
the pages' own metadata, URL, SHA-256). 17 pages arrived gzip-compressed and were stored decompressed.

**Selection** ([`extract_deepmind.py`](../scripts/collect/extract_deepmind.py);
[`selection_log.csv`](peer-labs/deepmind/selection_log.csv)): published in the study year (54 posts), in the blog's
research areas: Research, Science, Responsibility & Safety (48). Excluded: Models (6 model and product launches,
which Anthropic publishes under /news). Kept but flagged for a sensitivity check: 8 partnership/funding
announcements and a same-day series of 6 Co-Scientist case studies (removing them leaves Anthropic vs DeepMind on
Dimension 1 between d +1.35 and +1.64; no headline feature changes direction).

**Announcements** (added 2026-12-01 after the second review; rule in
[prespecified checks](../analysis/2-supporting/peer-labs/prespecified-checks.md), C, the same as for Anthropic and
OpenAI): 17 of the 48 posts (5 borderline), listed in
[`announcements.csv`](../analysis/2-supporting/peer-labs/announcements.csv); used only for the sensitivity check in
[`peer_lab_checks.R`](../scripts/analysis/peer_lab_checks.R). Without them, DeepMind's prediction modals fall to the
press releases' level.

**Extraction** uses the page markup, as for the articles: title, lead, body, headings, lists, quotations and
captions kept; date/section/author line, names under pull quotes, buttons and calls to action ("Learn more about
X"), Related posts, Acknowledgements/Authors sections, images, code and tables removed; then the `to_txt.py` line
pipeline.

## MAT

MAT 1.3.3 (Nini), "Tag and Analyse", TTR 400, all Dimensions, "Only VASW tags", run once on each folder: the 7
Anthropic team folders, `student-reports/`, `press-releases/sample/`, `research-papers/txt/`,
`peer-labs/deepmind/txt/`, `peer-labs/openai/txt/` and the earlier year's `txt/`.

MAT normalises per 100 "Tokens"; these are words (punctuation is not counted: Tokens / words = 0.96–0.99 in every
corpus), so punctuation density cannot bias the rates.

## Analysis (historical: the Python version of 28 Nov 2026)

On 2 Dec 2026 the analysis was rewritten in R ([`scripts/analysis/`](../scripts/analysis/), run by
[`_targets.R`](../_targets.R)) with the same definitions. The Python scripts named below are in
[`scripts/frozen/`](../scripts/frozen/), and their outputs, now written by the R scripts, are in
[`analysis/`](../analysis/) (the [analysis index](../analysis/README.md) says where). The method described here
still holds, apart from what [methods and limitations](../analysis/1-core/methods-and-limitations.md) records as
changed since. The most important change: the 95% intervals are now cluster-robust (clubSandwich CR2, check E),
not the cluster bootstrap described below. Output file names below are as they were then.

**`key_features.py`** → `all_features.csv`, `key_features.txt`, `chapter_features.csv`,
`paired_article_vs_paper.csv`

- **Effect size:** Cohen's d with the chapter's written formula and worked example,
  d = (M2 − M1) / sqrt((SD1² + SD2²) / 2), sign kept (positive = more frequent in the first-named corpus). The
  size-weighted SD (`lsr::cohensD`'s default; the chapter names lsr but not the method) is reported alongside as a
  check.
- **Key feature:** |d| > 0.5, the chapter's cut-off.
- **95% confidence intervals** (then): bootstrap, 2,000 resamples. For Anthropic corpora teams are resampled first,
  then articles (cluster bootstrap), because articles from one team are not independent; other corpora resample
  texts.
- **Cliff's delta** (non-parametric) beside every d; a key feature with |delta| < 0.33 is marked "(weak)".
- **Lexical diversity** (since 2026-12-02, the author's decision to rely on tagger output): the chapter's
  `tt_ratio` is matched with MAT's own TTR (Biber 1988: the types in the first 400 tokens). Shorter texts would
  score low from their length alone, so TTR is compared over texts of 400+ tokens only (12% of the press releases,
  6 DeepMind posts, 2 OpenAI posts, 1 article and 1 student report are left out of this feature). MFTE's TTR is not
  used: MFTE tagged long texts in parts, so its TTR is not the first 400 words of the text.
- **A lexical-diversity check**, computed from the text files and labelled as not tagger output: the moving-average
  type-token ratio (MATTR; Covington & McFall 2010) over 400 words (texts of 400+ words) and 100 words, and MTLD
  (McCarthy & Jarvis 2010). These were the main measure until 2026-12-02; they are now shown on one line under each
  comparison in `key_features.txt` and are not counted as key features.
- **Length check** (Spearman correlation with text length, within each corpus): whole-text TTR −0.72 to −0.89;
  MATTR400 0.00 (Anthropic), +0.07 (SPR), +0.14 (MICUSP), +0.20 (DeepMind), i.e. length-free, but −0.52 for the 20
  papers, most likely content (the longest are technical reports that repeat their terminology). Lexical diversity
  is a percentage, so it needs no per-1,000-word normalisation.
- **Chance:** each comparison states how many key features chance alone would produce at its sample sizes.
- **Paired analysis:** each article against its own paper (20 pairs): mean difference, d_av (difference / average
  SD, comparable with the corpus d), d_z (paired), an interval over pairs, and in how many pairs the article is
  higher.
- **Extra features from MAT's Stanford-tagged files** (`ST_*`): all/common/proper nouns and *the* (exact counts).
- **Communication verbs, time adjectives and place nouns** come from MFTE 1.6.0.2 (Le Foll & Shakir 2025), which
  implements Biber's (2006) published lists (tags COMM, JJTIME, NNPLACE;
  [`mfte_tags.py`](../scripts/frozen/mfte_tags.py)). Until 2026-11-29 they were word lists built for this study;
  the earlier results are kept in
  [`analysis/drafts/2026-11-29-before-mfte-word-lists/`](../analysis/drafts/2026-11-29-before-mfte-word-lists/).
  [`approximation_checks.txt`](../analysis/3-robustness/approximation_checks.txt) lists the source of every
  feature: none uses a word list built for this study, and none is computed outside the taggers (the
  lexical-diversity check, MATTR and MTLD, is not tagger output and is not a feature).

**`dimensions_two_taggers.py`** → `dimensions_two_taggers.txt/.csv`: Biber's dimensions recomputed with MFTE's
counts wherever MFTE has an equivalent feature (MAT's formula and Biber's 1988 norms recovered exactly from MAT's
output), to check that the dimension results do not depend on the tagger.

**`dimensions.py`** → `dimensions.csv`, `dimensions.txt` (Biber 1988 dimensions; same d and intervals; paired
article vs paper; closest text types). MAT's Dimension 1 includes MAT's own TTR, which is low for the 11% of press
releases under 400 words; this makes press releases look slightly more involved, so it understates, not inflates,
the gap between Anthropic and press releases.

| Script | Output |
|---|---|
| `theme_worksheet.py` | `theme-worksheet.md/.csv` (every feature key against press releases and/or student reports, for grouping into themes); draft themes are in [`themes.md`](../analysis/1-core/themes.md) |
| `cooccurrence.py` | `cooccurrence/` (which major features co-occur across the articles) |
| `figures.py` | `figures/` (300-dpi PNG and SVG): fig1 chapter features, fig2 replication, fig3 dimensions, fig4 article vs paper, fig5 peer lab, fig6 years |
| `feature_examples.py` | `feature_examples.txt` (word forms and example sentences for every key feature), `cutoff_sensitivity.txt` (0.3 / 0.5 / 0.8 cut-offs), `chapter_checks.txt` |
| `review_sensitivity.py` | `review_sensitivity.txt` (features recomputed without technical word senses) |
| `validation.py` | `validation/` (tests T1–T9; summary in `validation-summary.md`) |

## Replication check ([`chapter_features.csv`](../analysis/1-core/chapter_features.csv))

Across the chapter's 22 features, this study's SPR-vs-MICUSP d correlates r = 0.95 with Figure 8.1 (0.96 with
MATTR as the lexical-diversity measure, before 2026-12-02; 0.95 with the earlier word lists); all 22 point the same
way; 14 are key (|d| > 0.5) and 19 exceed 0.3. Effects are generally smaller than the chapter's (the chapter's value
lies inside this study's 95% interval for 8 of 22).

The type-token ratio does not replicate with MAT's TTR (+0.23, chapter +0.53); the length-independent check does
(MATTR +0.66, MATTR100 +1.00, MTLD +0.92), but it is not tagger output, and the chapter's own measure could not be
identified. Two more do not replicate:

| Feature | d | Chapter | Note |
|---|--:|--:|---|
| common nouns | 0.03 | 0.62 | both corpora have ~261 per 1,000 words |
| present tense | −0.14 | −0.72 | unchanged on equal-length texts |

Neither is an artefact of the Stanford tagger: a second tagger (MFTE 1.6.0.2 with Stanza; partly independent of
MAT, since its rules derive from MAT's) gives the same results, +0.06 and −0.13. The difference therefore lies
either in the chapter's Biber Tagger (for common nouns, possibly in where it draws the line between common and
proper nouns; all nouns together give +0.77 here) or in differences between the chapter's samples and these.
Neither can be tested without the Biber Tagger, which is not public.

The chapter's own descriptive figures (word length, modals, Tables 8.5 and 8.6, "new") are recomputed in
[`chapter_checks.txt`](../analysis/1-core/chapter_checks.txt); most are within a few per cent.

## Results at a glance

Details in [`key_features.txt`](../analysis/1-core/key_features.txt),
[`dimensions.txt`](../analysis/1-core/dimensions.txt) and the
[validation summary](../analysis/3-robustness/validation/validation-summary.md).

**Key features per comparison** (|d| > 0.5; robust in brackets: interval wholly beyond 0.5 and |delta| ≥ 0.33;
76 tagger features; cluster-robust intervals):

| Comparison | Key (robust) |
|---|--:|
| SPR vs MICUSP | 17 (12) |
| Anthropic vs SPR | 32 (15) |
| Anthropic vs MICUSP | 37 (12) |
| Anthropic vs papers | 44 (16) |
| Article vs own paper, paired | 42 |
| Anthropic vs DeepMind | 38 (12) |
| Anthropic vs OpenAI | 22 (6) |
| Anthropic 2025-26 vs 2024-25 | 12 (0) |

- **Lexical diversity** (MAT's TTR, % different words among the first 400; texts of 400+ words): Anthropic 54.7; SPR
  52.5; MICUSP 51.5; papers 55.8; DeepMind 55.5; OpenAI 54.7. Anthropic vs SPR +0.57 (weak), vs MICUSP +0.71 (not
  robust); the MATTR check points the same way (+0.53, +1.18). Its words are shorter than press releases' (−1.04),
  so it splits the chapter's "information density" theme.
- **Dimension 1** (involved + / informational −), means: Anthropic −9.1; Anthropic 2024-25 −10.8; MICUSP −14.1;
  DeepMind −16.6; SPR −17.0; papers −17.2. Closest text type: Anthropic 67% general narrative exposition; SPR 65%,
  papers 65% and DeepMind 67% learned exposition; MICUSP 50% scientific exposition.
- **Article vs own paper:** the article is more involved (Dimension 1) in 20 of 20 pairs and more overtly
  persuasive (Dimension 4) in 19 of 20; it has fewer nouns in all 20.
- **Peer labs** (DeepMind and OpenAI; [`peer_lab_checks.txt`](../analysis/2-supporting/peer-labs/peer_lab_checks.txt)):
  first person, passives and the absence of argument features are shared with both, so they describe AI-lab
  research writing. Distinct from both: fewer attributive adjectives, lower lexical density, shorter words
  (secure), less phrasal coordination, and more *it*, pro-verb *do*, indefinite and demonstrative pronouns.
  Dimension 1 puts Anthropic above both labs.
- **Years:** the core profile already existed in 2024-25; within teams, 2025-26 is more involved (+0.66), more
  narrative (+0.68) and uses shorter words (−0.73).

## Qualitative review

`feature_examples.py`, `review_sensitivity.py`.

Reading examples of every key feature showed that in the Anthropic texts *write* is mostly writing code, *across* is
mostly non-spatial, *AI* is tagged as a proper noun, and *environment* is mostly a software environment.
[`review_sensitivity.txt`](../analysis/3-robustness/review_sensitivity.txt) shows which findings depend on these
senses. MAT also counts every *US* (the country) as first-person *us* (2.2% of Anthropic's first person) and "%" as
a noun; removing these changes no d by more than 0.05 (validation T2).

## Corrections made during the study

- **Effect size:** briefly switched to the size-weighted SD, then restored the chapter's written formula (its worked
  example confirms it); the size-weighted version is kept as a check.
- **MICUSP word count:** 390,311 before the "its" repair, 389,803 after.
- **Dimension means:** an early calculation included MAT's team-average rows; corrected values exclude them
  (Anthropic Dimension 1: −9.06, not −8.99; 67%, not 69%, general narrative exposition).
- **Confidence intervals:** changed to the team-clustered bootstrap after validation, then (2 Dec 2026, check E) to
  cluster-robust CR2 intervals with the teams as clusters. Robust features against press releases 19 → 15, against
  student reports 14 → 12.
- **Type-token ratio:** first restricted to texts of 400+ tokens (validation), then replaced for the chapter
  comparison by the length-independent MATTR, which restores the replication (see Analysis). The earlier conclusion
  that Anthropic's lexical diversity advantage was "not a finding" is revised: it is borderline against press
  releases (+0.53) and robust against student reports (+1.18).
- **Type-token ratio again** (2026-12-02, the author's decision): MATTR is computed from the text, not by a tagger,
  so the feature is now MAT's own TTR (texts of 400+ tokens) and MATTR/MTLD are a labelled check. The replication
  falls to 14 of 22 (MAT's TTR +0.23); Anthropic is more varied than press releases (+0.57, weak) and student reports
  (+0.71, not robust). MFTE's TTR was dropped from the two-tagger dimensions.
- **Paper extraction:** the first hand-written PDF extractor was replaced by GROBID; Trafilatura was tested and
  rejected for extraction (see Research papers).
- **The two Anthropic years are not pooled.** Pooling (165 articles) leaves the core differences intact (first
  person, contractions, adverbs, nouns, prepositions, passives) but averages away the features that shifted between
  years (word length −1.04 → −0.77, past tense +0.19 → +0.01, nominalisations −0.18 → +0.06 vs press releases).
  2025-26 stays the main corpus; the earlier year is used only for the stability/shift comparison and as a
  robustness check.
