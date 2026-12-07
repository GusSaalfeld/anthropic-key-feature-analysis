# Anthropic research articles, earlier comparison year (27 Nov 2024 – 26 Nov 2025)

**Purpose:** a second year, kept separate from the main corpus ([`../anthropic-2025-26/`](../anthropic-2025-26/),
27 Nov 2025 – 27 Nov 2026) so that it cannot affect that analysis. It allows a year-on-year comparison: is the
register of the articles stable (evidence for an established genre) or changing (evidence for a "shift")?

## Collection ([`collect_earlier_year.py`](../../scripts/collect/collect_earlier_year.py))

- Every `/research/` URL in anthropic.com's `sitemap.xml` that is not in the main corpus: 108 pages checked, each
  downloaded unmodified (one request per second), dated from the page's own "Published" field.
- 55 fall in the window; the 53 outside it were recorded in the manifest and not kept.
- `reference-html/` holds the 55 unmodified pages; [`reference-html/manifest.csv`](reference-html/manifest.csv)
  lists date, team, title, URL, retrieval time, HTTP status, size and SHA-256 for all 108.
- Teams: Engineering 15, Alignment 13, Societal Impacts 9, Frontier Red Team 9, Interpretability 5, Economics 4.
  (The Science team did not exist yet.)
- **Caveat:** the sitemap is incomplete (it missed 4 Frontier Red Team articles in the main year), so articles may
  be missing; Economics in particular looks low.

## Cleaning ([`clean_earlier_year.py`](../../scripts/collect/clean_earlier_year.py)), identical to the main corpus

1. Article header and body only: table of contents, navigation, related-articles panel, audio player, section bar,
   authors section, buttons, Download/Share controls and hiding styles removed (the main corpus's final cleaning
   steps). All 55 pages have the standard article layout.
2. Text conversion with the main corpus's [`to_txt.py`](../../scripts/collect/to_txt.py) code, imported unchanged.

Additional removals for this year only (none of these occur in the main corpus; checked):

- 6 dated update notices added to 5 pages after publication (189 words: text written later than the article, which
  would blur a year-on-year comparison);
- 2 "Anthropic (with &lt;partner&gt;)" bylines;
- 2 "Join our team" recruiting boxes (heading and one paragraph).

Not removed, as in the main corpus: short calls to action ending in a full stop ("Read the full paper."; 33 words
in the main corpus), and "Footnotes" headings (footnotes are kept in both).

**Limitation:** pages are as retrieved in Nov 2026. Edits made after publication without a dated notice (e.g., an
inline "Note: Much of the tooling landscape ... has changed since December 2024") cannot be detected; archived
snapshots from the publication date would be the stricter source.

## Text for MAT

`txt/`: 55 files, 128,044 words (median 2,031, mean 2,328, SD 1,770; one flat folder).

Two articles are very short because the pages are pointers to full reports elsewhere: "Insights on crosscoder model
diffing" (68 words) and "Detailed cyber evaluations of Claude 4" (169 words); their original pages contain only that
much text.

MAT has been run on `txt/` (Tag and Analyse, TTR 400, all Dimensions, Only VASW tags); its output is in
`txt/MAT_txt/` and `txt/ST_txt/`.

## Analysis

The pipeline reads this folder as the corpus "Anthropic 2024-25", with each article's team from
`reference-html/manifest.csv` for the team-clustered intervals. Results: the comparison "Anthropic vs Anthropic
2024-25" in [`key_features.txt`](../../analysis/1-core/key_features.txt) and
[`dimensions.txt`](../../analysis/1-core/dimensions.txt) (positive d = more frequent in 2025-26), and the figure
[`fig6_years`](../../analysis/1-core/figures/fig6_years.png).

## Results in brief

Details: [validation summary](../../analysis/3-robustness/validation/validation-summary.md), section 13.

- The core profile already existed in 2024-25: against science press releases, first person +2.09, contractions
  +1.25, adverbs +1.11, nouns −1.15, prepositions −1.03, passives −0.75.
- Pooled, nothing changes clearly between the years: 12 features pass |d| > 0.5, none with an interval beyond 0.5;
  Dimension 1 −10.8 → −9.1 (d +0.35, interval includes zero).
- The team mix differs (Engineering 27% of articles then, 13% now; Economics 4 then, 20 now; Science new), and
  Economics is the most informational team, which masks change. Weighting teams equally (the 6 teams present in
  both years): Dimension 1 +0.66 (more involved; up in 5 of 6 teams), Dimension 2 +0.68 (more narrative), past
  tense +0.56, word length −0.73 (down in all 6), nominalisations −0.65; first person stable (−0.21). "General
  narrative exposition" rises from 38% to 67% of articles (67% also without Science).
- Language-model markers (Reinhart et al. 2025) move the other way: fewer nominalisations (d −0.78), less phrasal
  coordination (−0.34), present participles unchanged (+0.19).
