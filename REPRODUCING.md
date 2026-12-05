# Reproducing the study

The [README](README.md) gives the short version. This page has the detail: what a run from a clone does, how to
rebuild everything from the texts, the pipeline's steps, and the software.

## From a clone: the analysis

| | |
|---|---|
| **You need** | R 4.6.2 and Quarto 1.11.9, or Docker. The analysis is R only. |
| **Packages** | `renv::restore()` installs the versions in `renv.lock` into the project's own library (`.Rprofile` switches it on in every R session started in the folder). The lock file has 108 entries; about 6 are R's own base and recommended packages, so restore reports about 102 installed. |
| **Run** | `FROM_TABLES=1 Rscript -e "targets::tar_make()"` (PowerShell: `$env:FROM_TABLES = "1"; Rscript -e "targets::tar_make()"`). If Quarto is not on your PATH, set `QUARTO_PATH` to the Quarto executable first. |
| **Docker** | `docker build -t anthropic-corpus .` (about 8 minutes; the base image is pinned by digest, the packages by a dated snapshot), then `docker run --rm -e FROM_TABLES=1 -v "$PWD:/work" anthropic-corpus Rscript -e "targets::tar_make()"`. |
| **Time** | About 30 minutes on a laptop; `key_features.R` and `mfte_features.R` take most of it. |

**What it does.** `FROM_TABLES=1` starts from the shared per-text tables (`key feature results/per_text_*.csv`: every
tagger count for every text) and reruns the whole analysis after them: effect sizes and intervals, key features, both
taggers, the dimensions, every check, the theme tables, the figures, the results document, and two test suites:

- `tests/test_stats.R` tests the code;
- `tests/test_outputs.R` recomputes every output independently.

Tests that need the unshared texts are skipped, and say so.

**Same results?** On Windows every output file is byte-identical. On Linux (Docker) every statistic is the same to
about 1e-12, but:

- a mean printed at a rounding boundary (for example 0.065) can show its last digit differently;
- the figures' PNG and SVG files render differently;
- `results.docx` carries the date it was built.

The test suites compare numbers with a tolerance, not text. A GitHub Actions job
([`.github/workflows/reproduce.yml`](.github/workflows/reproduce.yml)) runs the whole analysis in Docker on every
push.

## From the texts: everything

The texts are not in the repository ([WITHHELD.md](WITHHELD.md)). To rebuild them:

| Corpus | How |
|---|---|
| Anthropic, DeepMind and OpenAI pages | `python collect/fetch_pages.py <manifest>` downloads them again (one request per second) from `reference html/manifest.csv`, `corpus 2024-25/reference html/manifest.csv` or `comparison/<lab>/raw/manifest.csv`, and compares each page's SHA-256 with the copy analysed. Pages change or disappear, so a "changed" page is not the one analysed. Then run steps 0 and 1 below. |
| Press releases and student reports | `python get_corpora.py` downloads both public sources at the versions used (SHA-256 checked; about 360 MB), rebuilds the texts with the study's scripts, and checks all 6,499 against `comparison/corpus_checksums.csv`. |

The main corpus's articles were found on the seven team pages and the sitemap (`reference html/README.txt`) and
archived with curl; the manifest records every address.

With the texts in place and MAT and MFTE rerun (steps 2 and 2b), `Rscript -e "targets::tar_make()"` without
`FROM_TABLES` rebuilds everything, including the per-text tables (about 7 minutes) and lexical diversity (about 3.6
hours).

### Upstream steps (by hand, in this order)

| Step | Script or tool | What it does |
|---|---|---|
| 0 | `collect/clean_html.py` | archived page → cleaned article HTML in `<team>/`. Run without arguments, it checks that rebuilding gives the analysed texts exactly; `--write` rewrites the copies. |
| 1 | `collect/to_txt.py` | cleaned HTML → `txt/<team>/`. The comparison corpora have their own scripts in `comparison/`; check A's texts come from `comparison/build_body_only.py`, check D's from `comparison/extract_trafilatura.py`. |
| 2 | MAT 1.3.3 (Windows) | on every text folder: Tag and Analyse, TTR 400, all Dimensions, Only VASW tags, z-score correction off |
| 2b | MFTE 1.6.0.2 (WSL) | `MFTE results/run_split.sh`, `run_batches.sh`, `run_trafilatura.sh` → `MFTE results/output/<corpus>/` |
| 3 | coded samples | sampling scripts in `coding/will_we/` and `coding/imperatives/`; the second coding in `coding/second coder v2/` |

## The pipeline

[`_targets.R`](_targets.R) (the targets package) runs every step that is out of date, in order. Each script's header
says what it reads and writes; outputs go to `key feature results/`.

| Script (in `analysis/`) | What it does |
|---|---|
| `lexical_diversity.R` | MATTR (quanteda.textstats) and MTLD (koRpus): the lexical-diversity check (3.6 hours) |
| `load_data.R` | the taggers' output → the per-text tables (`per_text_features`, `_dimensions`, `_zscores`, `_mfte`) |
| `key_features.R` | effect sizes for every comparison (effectsize, effsize; 95% intervals: clubSandwich CR2), key features, Holm's correction, the chapter's 22 features, each article against its own paper |
| `mfte_features.R` | the second tagger: the same analysis on MFTE's features, and its agreement with MAT |
| `dimensions.R`, `dimensions_two_taggers.R` | Biber's (1988) dimensions, and the dimensions recomputed with MFTE's counts |
| `team_robustness.R` | leave one team out; the team jackknife (flag J) |
| `peer_lab_checks.R` | the theme features against DeepMind and OpenAI, with and without announcements |
| `prespecified_checks.R` | checks A (text preparation) and B (peer labs), with MFTE |
| `trafilatura_check.R` | check D: the AI-lab corpora extracted with Trafilatura |
| `team_variation.R` | one register or several: the seven teams against each other (figure 7) |
| `feature_overlap.R` | every feature ranked by \|d\|; which theme features co-occur |
| `theme_excerpts.R` | `theme excerpts.md`: each theme's features in context (needs the tagged texts) |
| `theme_tables.R` | `theme tables.md`: every theme feature, both taggers, all checks |
| `figures.R` | figures 1–7 (ggplot2) → `key feature results/figures/` |
| `coding_intervals.R` | shares of the coded samples, with intervals clustered by article (survey) |
| `common.R` | shared definitions: d, the interval rule, the robust mark, exact CSV output |

Then `tests/test_stats.R`, `writing/results.qmd` (rendered to `.docx`, `.html` and `.md`) and `tests/test_outputs.R`.
Second-coder agreement (Cohen's kappa and Krippendorff's alpha, irr) is computed in `coding/second coder v2/`.

Hand-made inputs: `data/` (the chapter's Figure 8.1 values, the theme definitions, MFTE's labels) and
`key feature results/announcements.csv`.

## Further documentation

| Document | What it covers |
|---|---|
| [`comparison/README.txt`](comparison/README.txt) | every corpus, the method, the replication check, corrections |
| [`key feature results/methods and limitations notes.md`](key%20feature%20results/methods%20and%20limitations%20notes.md) | the methods for the paper, every decision with its date, the limitations, Claude's role |
| [`key feature results/prespecified checks.md`](key%20feature%20results/prespecified%20checks.md) | checks whose decision rules were written before their results |
| [`key feature results/validation/VALIDATION SUMMARY.md`](key%20feature%20results/validation/VALIDATION%20SUMMARY.md) | each assumption tested, in order, with verdicts and fixes |
| [`writing/appendix_extraction.md`](writing/appendix_extraction.md) | how every corpus was extracted |
| [`reference html/README.txt`](reference%20html/README.txt) | the archived article pages and their manifest |
| [`corpus 2024-25/README.txt`](corpus%202024-25/README.txt) | the previous year's articles (27 Nov 2024 – 26 Nov 2025) |
| [`frozen/README.md`](frozen/README.md) | checks computed once and no longer rerun |
| [`reports/`](reports/) | a literature review of the paper draft's claims |

## Software

- **Collection and extraction:** MAT 1.3.3 (Nini), MFTE 1.6.0.2 (Le Foll & Shakir; Stanza, in WSL), GROBID 0.9.1,
  Trafilatura 2.4.0, PyMuPDF, BeautifulSoup. Python versions: `requirements.txt`; MFTE's environment:
  `MFTE results/requirements_mfte.txt` and `MFTE results/environment.txt`.
- **Analysis:** R 4.6.2 with effectsize, effsize, lsr, clubSandwich, boot, survey, irr, quanteda.textstats, koRpus,
  ggplot2, targets and testthat (`renv.lock`); Quarto 1.11.9.

## History

The author's repository keeps the full history. This public copy is built from it by `tools/make_public_copy.py` as
one commit, without the files listed in [WITHHELD.md](WITHHELD.md).
