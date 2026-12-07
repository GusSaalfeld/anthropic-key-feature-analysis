# Frozen scripts (2026-12-02)

On 2026-12-02 the analysis was simplified (the author's decisions):

1. **A core set of checks.** The pipeline keeps the checks the paper relies on: cluster-robust intervals (check E,
   now the method), the team jackknife and leave-one-team-out (`team_robustness.R`), the second tagger
   (`mfte_features.R`, `dimensions_two_taggers.R`), the extraction check (check D, `trafilatura_check.R`), the
   peer labs with and without announcements (`peer_lab_checks.R`), the pre-specified checks A and B
   (`prespecified_checks.R`) and the coded samples. Every other check was **frozen**: computed once, its output kept,
   its script moved here and no longer rerun.
2. **The analysis in R only.** Python is used only to collect and extract the texts and to run MFTE. Every Python
   analysis script was replaced by an R script with the same definitions, and checked against it: the per-text data
   are identical (largest difference 4e-16), and so are d, Cliff's delta and the size-weighted d (to 1e-14).

## How to rerun a frozen script

The frozen outputs were produced by the code at the git tag `python-analysis-2026-12-02` (commit 5e5509e). To rerun one:
check out that tag in a separate folder (`git worktree add ../frozen-run python-analysis-2026-12-02`), install
`requirements.txt` (Python 3.15.0) and run the script from that folder's root. The scripts are kept here, unchanged,
for reading. The tag is in the author's repository; the public copy is a single commit without history.

**Paths.** The scripts use the folder names of the layout before 2026-12-05 (`key feature results/`, `comparison/`,
`txt/`, `coding/`, `MFTE results/`). Their outputs have since moved: `split_half`, `cutoff_sensitivity`,
`review_sensitivity`, `approximation_checks`, `unclear_features`, `llm_markers`, `check_E`, `validation/` and
`cooccurrence/` are in `analysis/3-robustness/`; `feature_examples.txt` and `chapter_checks.txt` in
`analysis/1-core/`; `spr_variant_checks.txt` in `analysis/2-supporting/topic-check/`; the theme worksheet in
`analysis/drafts/`.

## Frozen checks: script and output (outputs in `analysis/`, as listed above)

| Script | Output | What it is |
|---|---|---|
| `split_half.R` | `split_half.txt`, `.csv` | key features in random and date half-samples (flag H in the theme tables) |
| `validation.py` | `validation/` (T1-T8, `VALIDATION SUMMARY.md`) | validation of MAT's tagging, text lengths, a third tagger (NLTK), near-duplicates (flag L uses T3) |
| `review_sensitivity.py` | `review_sensitivity.txt` | features recounted after the qualitative review |
| `approximation_checks.py` | `approximation_checks.txt` | word lists and approximations behind some features |
| `unclear_features.py` | `unclear_features.txt` | close reading of features with an unclear function |
| `llm_markers.py` | `llm_markers.txt` | language-model markers (not a theme) |
| `cooccurrence.py` | `cooccurrence/` | which features occur together |
| `spr_variant_checks.py` | `spr_variant_checks.txt` | other versions of the press-release corpus |
| `feature_examples.py` | `feature_examples.txt`, `cutoff_sensitivity.txt`, `chapter_checks.txt` | examples for the qualitative review; the cut-off at 0.4 and 0.6 |
| `theme_worksheet.py` | `theme worksheet.md`, `.csv` | the author's working sheet for building the themes |
| (old `key_features.py`) | `check_E.txt` | check E as run: team bootstrap against clubSandwich, before E became the method |

These were computed before E became the method, so where they use intervals, comparisons without an Anthropic corpus
used the percentile bootstrap that CR2 (every text its own cluster) has since replaced. Comparisons with an Anthropic corpus used
the same cluster-robust intervals as now.

## Replaced scripts (the R script now in the project root does the same job)

| Old | New |
|---|---|
| `key_features.py`, `effect_sizes.R`, `export_per_text.py`, `mfte_tags.py` | `load_data.R`, `key_features.R` |
| `proposals_mfte/mfte_key_features.py` | `mfte_features.R` |
| `dimensions.py`, `dimensions_two_taggers.py` | `dimensions.R`, `dimensions_two_taggers.R` |
| `theme_tables.py`, `figures.py` | `theme_tables.R`, `figures.R` (ggplot2) |
| `prespecified_checks.py`, `trafilatura_check.py` | `prespecified_checks.R`, `trafilatura_check.R` |
| `verify_stats.R` (checked Python against R; nothing left to check) | `tests/test_stats.R` |
| `tests/test_stats.py` | `tests/test_stats.R` |
| `analyse_mat.py`, `compare_trafilatura.py` | early exploratory steps (team comparison of MAT output; first extraction comparison) |

`superseded outputs/` holds the outputs that the R scripts replaced under new names or locations (e.g.
`effect_sizes_R.csv` is now `effect_sizes.csv`; the MFTE report is now in `key feature results/`).
