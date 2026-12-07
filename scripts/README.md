# Scripts

All scripts run from the repository root. Where files live is set in one place: [`analysis/paths.R`](analysis/paths.R)
for R and [`paths.py`](paths.py) for Python.

| Folder | Language | What it does | How it runs |
|---|---|---|---|
| [`analysis/`](analysis/) | R | the whole analysis, from the tagger counts to every result, table and figure | by the pipeline, [`../_targets.R`](../_targets.R): `Rscript -e "targets::tar_make()"` |
| [`tests/`](tests/) | R | two test suites that recompute every output independently | at the end of the pipeline |
| [`collect/`](collect/) | Python | collecting the pages and papers, cleaning them, converting them to text; rebuilding the press releases and student reports (`get_corpora.py`) | once, by hand ([`../REPRODUCING.md`](../REPRODUCING.md)) |
| [`mfte/`](mfte/) | bash, Python | running the second tagger, MFTE 1.6.0.2, in WSL, with its environment | once, by hand |
| [`coding/`](coding/) | Python, R | drawing the hand-coding samples, building the coding sheets, agreement, the final codes | once, by hand |
| [`tools/`](tools/) | Python | building the public copy of the repository without the texts that must not be redistributed | by the author |
| [`frozen/`](frozen/) | Python, R | checks computed once and no longer rerun, kept so their outputs can be read with their code ([README](frozen/README.md)); their paths are those of the old layout | not rerun |

MAT 1.3.3, the first tagger, is a Windows program run by hand on each corpus folder; its output sits beside the
texts (`corpus/<corpus>/MAT_<folder>/Statistics/`).
