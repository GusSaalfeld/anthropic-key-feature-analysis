# The analysis: index

Every result of the study, in order of importance. Files are written by the R scripts in
[`../scripts/analysis/`](../scripts/analysis/) (run in order by [`../_targets.R`](../_targets.R)) unless marked
*frozen* (computed once, script in [`../scripts/frozen/`](../scripts/frozen/)) or *by hand*. `d` is Cohen's d,
positive = more frequent in Anthropic's articles.

| Folder | What it holds |
|---|---|
| [`1-core/`](1-core/) | **the core comparison**: Anthropic's articles against science press releases and student science reports |
| [`2-supporting/`](2-supporting/) | **the supporting comparisons**, which test the themes but never define them: peer labs, the previous year, the research papers, AI press releases |
| [`3-robustness/`](3-robustness/) | checks of the key features themselves |
| [`4-coding/`](4-coding/) | hand-coded samples of what the features do ([its README](4-coding/README.md)) |
| [`data/`](data/) | the per-text tables every result is computed from, and the hand-made inputs |
| [`drafts/`](drafts/) | earlier drafts and superseded outputs, kept for the record; nothing current depends on them |

## 1. Core: start here

| File | What it is |
|---|---|
| [`study-summary.md`](1-core/study-summary.md) | one-page overview: method, results, discussion, limitations |
| [`themes.md`](1-core/themes.md) | the draft themes, feature by feature, with every check |
| [`theme-tables.md`](1-core/theme-tables.md) | every theme feature for both taggers and all comparisons (generated) |
| [`chapter-comparison.md`](1-core/chapter-comparison.md) | the replication: this study's corpora and method against Batchelor & Smith (2026) |
| [`methods-and-limitations.md`](1-core/methods-and-limitations.md) | methods, every decision with its date, limitations, Claude's role |
| [`situational-analysis.md`](1-core/situational-analysis.md) | the situation of the articles: who writes them, for whom, why (*by hand*) |
| [`future-work.md`](1-core/future-work.md) | checks not done for this report: human coding of imperatives, links and communication verbs; the announcement list; tagger accuracy |
| [`figures/`](1-core/figures/) | figures 1–7, each as PNG, SVG and the CSV it is drawn from |

The core results, in [`1-core/`](1-core/):

| File | What it is |
|---|---|
| `key_features.txt` | the key features of every comparison, in words |
| `effect_sizes.csv` | d, 95% interval, Cliff's delta, standard error and df for every feature and comparison |
| `all_features.csv` | every MAT feature, all comparisons side by side |
| `mfte_all_features.csv`, `mfte_report.txt` | the same analysis with the second tagger, MFTE, and its agreement with MAT |
| `dimensions.txt`, `dimensions.csv`, `dimensions_anthropic_articles.csv` | Biber's (1988) dimensions |
| `dimensions_two_taggers.txt`, `.csv`, [`multidimensional-analysis.md`](1-core/multidimensional-analysis.md) | the dimensions recomputed with MFTE's counts |
| `chapter_features.csv`, `chapter_checks.txt` | the chapter's 22 key features and descriptive figures, recomputed |
| `theme-excerpts.md`, `feature_examples.txt` | the features in context (withheld from the public copy: they quote the corpora) |

## 2. Supporting comparisons

In [`2-supporting/`](2-supporting/):

| File | What it is |
|---|---|
| [`peer-labs/prespecified-checks.md`](2-supporting/peer-labs/prespecified-checks.md), `prespecified_checks.txt`, `.csv` | checks A–E, with decision rules written before their results |
| `peer-labs/peer_lab_checks.txt`, `.csv` | the theme features against DeepMind and OpenAI, with and without announcements (figure 5) |
| `peer-labs/announcements.csv` | which AI-lab texts are announcements (*by hand*, by a rule written first) |
| `research-papers/paired_article_vs_paper.csv`, `paired_sentence_matches.csv` | each of 20 articles against the paper it reports (figure 4) |
| `topic-check/spr_variant_checks.txt` | press releases about AI, and the chapter's text preparation (*frozen*) |
| Anthropic's previous year | the comparison "Anthropic vs Anthropic 2024-25" in `1-core/key_features.txt`, `all_features.csv` and `theme-tables.md` (figure 6) |

## 3. Robustness

In [`3-robustness/`](3-robustness/):

| File | What it checks |
|---|---|
| `multiplicity.csv` | Holm's correction over the 76 features of each comparison |
| `team_robustness.txt`, `.csv` | leave one team out; the team jackknife |
| `team_variation.txt`, `team_variation*.csv` | one register or several: the seven teams against each other (figure 7) |
| `trafilatura_check.txt`, `.csv`, `check_E.txt` | check D (a second text extractor); check E (the interval method) |
| `extraction_audit.txt`, `extraction-check.txt` | what each extraction rule removes; our extraction against Trafilatura |
| `split_half.txt`, `.csv` | features chosen in one random half, tested in the other (*frozen*) |
| `cutoff_sensitivity.txt` | the key features at cut-offs 0.3, 0.5 and 0.8 (*frozen*) |
| `review_sensitivity.txt`, `unclear_features.txt`, `approximation_checks.txt` | tagging quirks, unclear features, and where every feature comes from (*frozen*) |
| `feature_ranking.csv`, `feature_correlations.csv`, `feature_overlap.txt` | features ranked by \|d\|, and which co-occur |
| [`validation/`](3-robustness/validation/) | assumptions tested in order, with verdicts ([summary](3-robustness/validation/validation-summary.md)) (*frozen*) |
| [`cooccurrence/`](3-robustness/cooccurrence/) | which theme features occur together within texts (*frozen*) |
| `llm_markers.txt` | features associated with language-model writing (*frozen*) |

## 4. Coding

What a feature does in context, from hand-coded samples: *will* and *we* (second-coded by the author), communication
verbs (second-coded by an AI model), imperatives and links (one coder). See [`4-coding/README.md`](4-coding/README.md).

## Data

In [`data/`](data/):

| File | What it is |
|---|---|
| `per_text_features.csv`, `per_text_dimensions.csv`, `per_text_zscores.csv`, `per_text_mfte.csv` | every tagger count for every text: the analysis starts here (`FROM_TABLES=1`) |
| `lexical_diversity_R.csv` | MATTR and MTLD for every text |
| `mfte_features.csv` | the MFTE features analysed, each with its MAT twin and the chapter's value (*by hand*) |
| `themes.csv` | the theme definitions: which feature belongs to which theme (*by hand*) |
| `chapter_key_features.csv` | the chapter's published values (*by hand*, from Batchelor & Smith 2026) |
| `chapter_themes.csv` | the chapter's themes: which of its 22 key features belongs to which (*by hand*, from its Tables 8.3 and 8.4); used by the results document |
