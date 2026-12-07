# Withheld from the public copy

These files exist in the author's repository but are not published, because they quote texts that must not be
redistributed (the science press releases come from a dataset that states no licence; the student reports are licensed
for study, research and teaching). Everything else, including every result computed from them, is here.

- `corpus/press-releases/eurekalert_removed.csv`
- `corpus/press-releases/eurekalert_ai_removed.csv`
- `corpus/extraction-check/body_only_removed.csv`
- `analysis/1-core/feature_examples.txt`
- `analysis/1-core/theme-excerpts.md`
- `analysis/4-coding/will-we/will_we_sample.csv`
- `analysis/4-coding/will-we/will_coding_sheet.csv`
- `analysis/4-coding/will-we/we_coding_sheet.csv`
- `analysis/4-coding/will-we/will_pilot_reconciled.csv`
- `analysis/4-coding/communication-verbs/coded-sample.csv`
- `analysis/4-coding/communication-verbs/comm_verb_sample.txt`
- `analysis/4-coding/communication-verbs/coding-sheet.csv`
- `analysis/4-coding/tagger-accuracy/tagger_accuracy_sheet.csv`
- `analysis/4-coding/tagger-accuracy/key.csv`

The press-release lists (corpus/press-releases/eurekalert_sample.csv and eurekalert_ai_sample.csv) are published
without the release titles: their IDs, DOIs and URLs identify every release. `python scripts/collect/get_corpora.py`
rebuilds the press releases and student reports exactly, without redistributing them.

# Left out: the author's working history

Kept in the author's repository only, because a reader of the finished analysis does not need them (some documents
here still mention them):

- `analysis/drafts/superseded-outputs/...`
- `analysis/drafts/summary-of-changes-...`
- `analysis/drafts/2026-11-29-before-mfte-word-lists/...`
- `misc/peer-reviews/...`

Built by scripts/tools/make_public_copy.py.
