# Key features of Anthropic's research articles

**A corpus study of how Anthropic writes about its research online, compared with science press releases, student
science reports and two peer AI labs.**

[![Reproduce](https://github.com/GusSaalfeld/anthropic-key-feature-analysis/actions/workflows/reproduce.yml/badge.svg)](https://github.com/GusSaalfeld/anthropic-key-feature-analysis/actions/workflows/reproduce.yml)
[![Code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![Content: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey)](LICENSE-content.md)
[![R 4.6.2](https://img.shields.io/badge/R-4.6.2-276DC3)](renv.lock)

This study tags every research article that Anthropic's seven research teams published in one year (110 articles,
27 Nov 2025 – 27 Nov 2026) for 76 grammatical and lexical features, and asks which features set them apart. It
replicates the key feature analysis of Batchelor & Smith (2026), which compared science press releases with student
science reports, and adds Anthropic's articles as a third register.

![Biber's Dimension 1 and Dimension 4 scores for every Anthropic article, science press release and student science report, with corpus means](analysis/1-core/figures/fig3_dimensions.png)
<sub>Every text on two of Biber's (1988) dimensions. On Dimension 1 (involved vs informational), Anthropic's articles
(mean −9.1) sit well to the involved side of both press releases (−17.0) and student reports (−14.1). On Dimension 4
(overt persuasion) they fall between the two (−0.4, against −2.5 and +0.4).</sub>

> [!NOTE]
> This is an **exploratory analysis**. The themes below are drafts, and the single-feature results are a screen, not
> confirmation: with seven research teams as clusters, most do not survive a correction for multiple comparisons.
> Of the hand-coded samples, *will* and *we* were second-coded by the author; communication verbs by an AI model;
> imperatives and links are one coder's results
> ([methods and limitations](analysis/1-core/methods-and-limitations.md)).

## Start here

| To see | Read |
|---|---|
| the whole study on one page: method, results, discussion | [study summary](analysis/1-core/study-summary.md) |
| the themes, feature by feature, with every check | [themes](analysis/1-core/themes.md) and their [tables](analysis/1-core/theme-tables.md) |
| how the replication of Batchelor & Smith turned out | [chapter comparison](analysis/1-core/chapter-comparison.md) |
| what the study can and cannot show | [methods and limitations](analysis/1-core/methods-and-limitations.md) |
| every result file, in order of importance | [the analysis index](analysis/README.md) |

The **core comparison** is Anthropic's articles against science press releases and student science reports
([`analysis/1-core/`](analysis/1-core/)). The **supporting comparisons** test the themes, never define them:
two peer AI labs, Anthropic's previous year, the research papers behind 20 of the articles, and press releases
about AI ([`analysis/2-supporting/`](analysis/2-supporting/)).

## At a glance

**Main results**

- **Replication.** All 22 of Batchelor & Smith's key features differ in the same direction in the rebuilt corpora
  (r = 0.95 with the chapter's effect sizes); 14 of the 22 reach the key cut-off (|d| > 0.5).
- **Against press releases**, 32 of the 76 features are key, 15 of them robust. **Against student reports**, 37 are
  key, 12 robust.
- **Overall style.** The articles are far more involved than either register on Biber's Dimension 1 (d = +1.45
  against press releases, +0.95 against student reports).

**Corpora**

| Corpus | Texts | Words | Role |
|---|--:|--:|---|
| Anthropic research articles, 2025–26 | 110 | 381,670 | the study corpus (7 research teams) |
| Science press releases (EurekAlert!) | 2,943 | 1,858,192 | Batchelor & Smith's popular-science register, rebuilt |
| Student science reports (MICUSP) | 153 | 389,803 | Batchelor & Smith's academic register, rebuilt |
| Google DeepMind and OpenAI research posts | 48 + 62 | 140,607 | peer AI labs, same year |
| The papers behind 20 of the articles | 20 | 194,728 | how the articles relate to their own papers |
| Anthropic research articles, 2024–25 | 55 | 128,044 | is the style stable? |
| Science press releases about AI (EurekAlert!) | 460 | 289,827 | is it the topic? |

**Draft themes** (features grouped by what they do, from the key features against press releases and student reports)

| # | Theme | Status | Against the peer labs (DeepMind, OpenAI) |
|---|---|---|---|
| 1 | First-hand reporting: *we*, few named sources | Supported | shared with both |
| 2 | Conversational involvement: *it*, *do*, pronouns, adverbs | Supported (strongest) | *it*, *do* and pronouns distinct from both |
| 3 | Less nominal, more clausal wording | Supported | attributive adjectives, lexical density, phrasal coordination distinct from both |
| 4 | Varied vocabulary in short words | Supported | word length distinct from both |
| 5 | No "scientific style": few passives | Supported | shared with both |
| 6 | Stance expressing forecasts, plans and suppositions | Partly supported | none distinct from both |

The full argument, feature by feature, is in the [draft themes](analysis/1-core/themes.md). The results write-up is
generated by the pipeline from [`misc/writing/results.qmd`](misc/writing/results.qmd), so every number in it comes
from the current outputs (rendered to `results.md`, `.html` and `.docx`).

## Download and reproduce

The repository holds every tagger count for every text, so the whole analysis reruns from a clone, with no texts
needed. It takes about 20 minutes on a laptop.

**1. Download** the repository: click **Code → Download ZIP** above and unzip it, or

```bash
git clone https://github.com/GusSaalfeld/anthropic-key-feature-analysis.git
cd anthropic-key-feature-analysis
```

**2. Run it**, with either R or Docker.

<table>
<tr><th>With R</th><th>With Docker</th></tr>
<tr><td valign="top">

Install [R 4.6.2](https://cran.r-project.org/) and [Quarto 1.11.9](https://quarto.org/). In the project folder,
start R once and install the exact package versions:

```r
renv::restore()
```

Then, from a terminal in the project folder:

```bash
FROM_TABLES=1 Rscript -e "targets::tar_make()"
```

In PowerShell: `$env:FROM_TABLES = "1"; Rscript -e "targets::tar_make()"`

</td><td valign="top">

Install [Docker](https://docs.docker.com/get-docker/). In the project folder:

```bash
docker build -t anthropic-corpus .
docker run --rm -e FROM_TABLES=1 -v "$PWD:/work" \
  anthropic-corpus Rscript -e "targets::tar_make()"
```

In PowerShell, write `${PWD}` for `$PWD`. Building the image takes about 8 minutes.

</td></tr>
</table>

**3. Check.** The run ends with two test suites that recompute every output independently; if they pass, you have
reproduced the study. Every result is rewritten in [`analysis/`](analysis/) and the results document in
[`misc/writing/`](misc/writing/): on Windows the files come out byte-identical, on Linux identical to about 1e-12.

**Optional: rebuild the comparison texts.** The press releases and student reports are not redistributed (see
[what is not shared](#what-is-not-shared)), but anyone can rebuild them exactly:

```bash
python -m pip install pandas pyarrow
python scripts/collect/get_corpora.py     # downloads the pinned sources (~360 MB), rebuilds, and checks all 6,499 texts
```

More detail, including a full rebuild from the texts: [REPRODUCING.md](REPRODUCING.md).

## How the study was done

1. **Corpus selection.** Every article Anthropic's seven research teams published in the study year, found on the
   team pages and the sitemap and archived byte for byte. The two comparison corpora were rebuilt from public
   sources with Batchelor & Smith's selection criteria; the peer labs and paired papers were collected the same way.
   → [`corpus/`](corpus/) ([its README](corpus/README.md)); the archived pages' manifest:
   [`corpus/anthropic-2025-26/reference-html/`](corpus/anthropic-2025-26/reference-html/)
2. **Corpus cleaning.** Each page reduced to its prose: no navigation, references, credits, contact details or
   boilerplate, with every removal logged. All corpora are cleaned to one standard.
   → [`scripts/collect/`](scripts/collect/), [`corpus/README.md`](corpus/README.md)
3. **Tagging.** Every text tagged by two taggers: MAT 1.3.3 (Biber's 1988 features and dimensions) and MFTE 1.6.0.2.
   MFTE uses a different part-of-speech tagger but feature rules revised from MAT's, so it is a partial cross-check,
   not a fully independent one.
   → MAT's statistics sit beside each corpus (`corpus/<corpus>/MAT_*/Statistics/`), MFTE's in
   [`corpus/tagger-output/mfte/`](corpus/tagger-output/mfte/); how MFTE was run: [`scripts/mfte/`](scripts/mfte/)
4. **Key feature analysis.** Cohen's d for every feature and comparison, with cluster-robust 95% intervals (articles
   clustered by research team) and Cliff's delta. A feature is *key* when |d| > 0.5, as in the chapter. Key features
   are then grouped by function into themes.
   → [`scripts/analysis/`](scripts/analysis/), [`analysis/`](analysis/)
5. **Additional checks.** The peer labs, a topic-matched set of AI press releases, body text only, a second text
   extractor, leave-one-team-out, split halves, the earlier year, Holm's correction, and hand-coded samples of what
   the features do. Most decision rules were written before the results were seen; the
   [methods log](analysis/1-core/methods-and-limitations.md) records each decision and whether it came after a result.
   → [prespecified checks](analysis/2-supporting/peer-labs/prespecified-checks.md),
   [`analysis/3-robustness/`](analysis/3-robustness/), [`analysis/4-coding/`](analysis/4-coding/)

## What's in the repository

Four top-level folders, plus the pipeline and environment files at the root.

| Folder | What it holds |
|---|---|
| [`analysis/`](analysis/) | every result, in order of importance ([index](analysis/README.md)) |
| &nbsp;&nbsp;[`1-core/`](analysis/1-core/) | the core comparison: study summary, themes, theme tables, key features, dimensions, figures, method notes |
| &nbsp;&nbsp;[`2-supporting/`](analysis/2-supporting/) | the supporting comparisons: peer labs, the previous year, the research papers, AI press releases |
| &nbsp;&nbsp;[`3-robustness/`](analysis/3-robustness/) | checks of the key features: team robustness, extraction, length, multiple comparisons, validation |
| &nbsp;&nbsp;[`4-coding/`](analysis/4-coding/) | hand-coded samples (*will*, *we*, communication verbs, imperatives, links), codebooks, agreement |
| &nbsp;&nbsp;[`data/`](analysis/data/) | the per-text tables every result is computed from, and the hand-made inputs (theme definitions, the chapter's values) |
| &nbsp;&nbsp;[`drafts/`](analysis/drafts/) | earlier drafts and superseded outputs, kept for the record |
| [`corpus/`](corpus/) | the corpora's sources, selection lists, manifests and tagger statistics (the texts are not shared) |
| [`scripts/`](scripts/) | the code: `analysis/` (R, run by [`_targets.R`](_targets.R)), `collect/`, `coding/`, `mfte/`, `tests/`, `frozen/`, `tools/` |
| [`misc/`](misc/) | the results document, literature notes, an exploratory Hacker News check, genre checks |

## What is not shared

The texts themselves, because they are other people's writing:

- **Anthropic, DeepMind and OpenAI pages** are public; their manifests record every URL and SHA-256, and
  [`scripts/collect/fetch_pages.py`](scripts/collect/fetch_pages.py) downloads them again. One exception: a dated
  copy of Anthropic's research index page, kept as the record for citations
  ([`corpus/anthropic-research-page/`](corpus/anthropic-research-page/)).
- **Press releases**: EurekAlert!'s [terms](https://www.eurekalert.org/terms) forbid redistribution without written
  permission. **Student reports**: MICUSP is free for study, research and teaching, not for republishing.
  [`scripts/collect/get_corpora.py`](scripts/collect/get_corpora.py) rebuilds both exactly.

The full list, with the hand-coded sheets that quote these texts: [WITHHELD.md](WITHHELD.md).

## Citation

Use **Cite this repository** (top right), or [`CITATION.cff`](CITATION.cff). The study replicates:

> Batchelor, J., & Smith, J. (2026). Communicating science to the public: A comparison of lexicogrammatical features
> in student-produced and popular science writing. In M. F. Williams & L. Meloncon (Eds.), *Liminality: The work of
> resilience in technical communication* (pp. 183–211). WAC Clearinghouse. https://doi.org/10.37514/TPC-B.2026.2869.2.08

## Licence

Code: [MIT](LICENSE). Documents, results and figures: [CC BY 4.0](LICENSE-content.md). The corpora's texts keep their
sources' terms.

<sub>Claude (Anthropic's model) wrote and ran much of this analysis; because Anthropic's own writing is the subject,
its role is disclosed in full in the [methods notes](analysis/1-core/methods-and-limitations.md).</sub>
