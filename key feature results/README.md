# Key feature results: index

Every result of the study. Files are written by the scripts in [`../analysis/`](../analysis/) unless marked
*frozen* (computed once, script in [`../frozen/`](../frozen/)) or *by hand*. `d` is Cohen's d, positive = more
frequent in Anthropic's articles.

## Start here

| File | What it is |
|---|---|
| [`draft themes.md`](draft%20themes.md) | the draft themes, feature by feature, with every check |
| [`theme tables.md`](theme%20tables.md) | every theme feature for both taggers and all comparisons (generated) |
| [`key_features.txt`](key_features.txt) | the key features of every comparison, in words |
| [`methods and limitations notes.md`](methods%20and%20limitations%20notes.md) | methods, every decision with its date, limitations, Claude's role |
| [`figures/`](figures/) | figures 1–7, each as PNG, SVG and the CSV it is drawn from |

## Main results

| File | What it is |
|---|---|
| `effect_sizes.csv` | d, 95% interval, Cliff's delta, standard error and df for every feature and comparison |
| `all_features.csv` | every MAT feature, all comparisons side by side |
| `mfte_all_features.csv`, `mfte_report.txt` | the same analysis with the second tagger, MFTE, and its agreement with MAT |
| `multiplicity.csv` | Holm's correction over the 76 features of each comparison |
| `dimensions.txt`, `dimensions.csv`, `dimensions_anthropic_articles.csv` | Biber's (1988) dimensions |
| `dimensions_two_taggers.txt`, `.csv`, [`multidimensional analysis.md`](multidimensional%20analysis.md) | the dimensions recomputed with MFTE's counts |
| `paired_article_vs_paper.csv`, `paired_sentence_matches.csv` | each article against the paper it reports |
| `feature_ranking.csv`, `feature_correlations.csv`, `feature_overlap.txt` | features ranked by \|d\|, and which co-occur |
| [`theme worksheet.md`](theme%20worksheet.md), `.csv` | the worksheet the themes were built from |
| [`theme excerpts.md`](theme%20excerpts.md) | each theme's features in context (withheld from the public copy: it quotes the corpora) |

## The replication

| File | What it is |
|---|---|
| [`chapter comparison.md`](chapter%20comparison.md) | this study's corpora and method against Batchelor & Smith (2026) |
| `chapter_features.csv`, `chapter_checks.txt` | the chapter's 22 key features and descriptive figures, recomputed |
| `spr_variant_checks.txt` | does the chapter's text preparation explain the features that do not replicate? (*frozen*) |

## Checks

| File | What it checks |
|---|---|
| [`prespecified checks.md`](prespecified%20checks.md), `prespecified_checks.txt`, `.csv` | checks A–E, with decision rules written before their results |
| `peer_lab_checks.txt`, `.csv` | the theme features against DeepMind and OpenAI, with and without announcements |
| `trafilatura_check.txt`, `.csv`, `check_E.txt` | check D (a second text extractor); check E (the interval method) |
| `team_robustness.txt`, `.csv` | leave one team out; the team jackknife |
| `team_variation.txt`, `team_variation*.csv` | one register or several: the seven teams against each other |
| `split_half.txt`, `.csv` | features chosen in one random half, tested in the other (*frozen*) |
| `cutoff_sensitivity.txt` | the key features at cut-offs 0.3, 0.5 and 0.8 (*frozen*) |
| `review_sensitivity.txt`, `unclear_features.txt`, `approximation_checks.txt` | tagging quirks, unclear features, and where every feature comes from (*frozen*) |
| `extraction_audit.txt`, `extraction check.txt` | what each extraction rule removes; our extraction against Trafilatura |
| `coding_intervals_R.txt` | the shares of the hand-coded samples, with intervals |
| [`validation/`](validation/) | assumptions tested in order, with verdicts ([`VALIDATION SUMMARY.md`](validation/VALIDATION%20SUMMARY.md)) (*frozen*) |
| [`cooccurrence/`](cooccurrence/) | which theme features occur together within texts (*frozen*) |
| `llm_markers.txt` | features associated with language-model writing (*frozen*) |
| `engagement_check.txt`, `engagement_themes.txt`, `.csv` | exploratory: do the features relate to Hacker News engagement? |

## Data

| File | What it is |
|---|---|
| `per_text_features.csv`, `per_text_dimensions.csv`, `per_text_zscores.csv`, `per_text_mfte.csv` | every tagger count for every text: the analysis starts here (`FROM_TABLES=1`) |
| `lexical_diversity_R.csv` | MATTR and MTLD for every text |
| `announcements.csv` | which AI-lab texts are announcements (*by hand*, by a rule written first) |
| [`situational analysis.md`](situational%20analysis.md) | the situation of the articles: who writes them, for whom, where (*by hand*) |
