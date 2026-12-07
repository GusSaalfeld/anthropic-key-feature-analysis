# How the new checks will be read (written before their results)

*Written 2026-11-30, while the MFTE runs for checks A and B were still tagging, so before any of their results
existed. Every result of these checks will be reported, favourable or not.*

## A. Without titles, headings, captions and short unpunctuated lines (`scripts/collect/build_body_only.py`)

- **What it tests:** whether the themes depend on text preparation. In the main analysis, Anthropic's texts keep
  titles, headings and figure captions, the press releases keep their titles, and the student reports have none.
  The DocuScope copy of MICUSP is body prose only; heading words occur in 1 of 153 files, so the student reports
  are not changed.
- **Rule** (the same for Anthropic and the press releases):
  1. drop the title line;
  2. drop lines of 20 words or fewer without sentence punctuation;
  3. drop lines that begin like a caption ("Figure 3");
  4. for Anthropic, also drop every line its HTML marks as a heading or caption.
- **What is removed:** Anthropic 8.7% of words, press releases 2.4%. Rule 2 is 0.6% and 0.7% of those words. It
  also drops some short list items and fragments, so the check is named for what it removes, not "body paragraphs
  only".
- **Measured with MFTE** (MAT has not been run on these texts). Every theme feature that MFTE counts, Anthropic
  against the press releases and against the student reports, original vs re-prepared texts.
- **Reading:**
  - A feature whose key status changes (|d| > 0.5 in the same direction) is reported as "sensitive to text
    preparation".
  - A theme holds if all of its key features keep their status, and is reported as partly sensitive otherwise.
  - The chapter replication (press releases vs student reports, the chapter's 19 MFTE-measured features) is
    reported for both versions.

## B. Second peer AI lab: OpenAI (`scripts/collect/collect_openai.py`, `extract_openai.py`)

- **What it tests:** which themes are Anthropic's own and which are shared by AI-lab research writing. It does not
  address the time gap between the corpora (the press releases are from 2021-22); that remains a limitation.
- **Selection, fixed before tagging:**
  - published in the study year (by the article's own date line);
  - research, publication, safety-and-alignment or science sitemap;
  - excluded: system and model cards, model launches, index pages, and the separate /safety-alignment/
    researcher blog.
  - Result: 62 posts, 96,779 words.
- **Measured with MFTE.** With MAT too if MAT is run on `corpus/peer-labs/openai/txt`.
- **Reading, per theme feature:**
  - **"Anthropic's own":** key against both DeepMind and OpenAI, in the theme's direction.
  - **"AI-lab trait":** key against neither.
  - **"Mixed":** key against one only.
  - A theme is called Anthropic's own only if most of its key features are.

## Checks already run when this was written (decision rules were in their scripts before they ran)

- `team_robustness.txt`: leave-one-team-out d and the team jackknife interval. "Holds" = key in the same
  direction without every single team.
- `split_half.txt`:
  - 1,000 random halves stratified by team, and a date split (first 55 vs last 55 articles).
  - "Stable" = key in both halves in at least 80% of random splits.
  - *Corrected 2026-12-01 (review point 5c):* an earlier line here said the date split "does not depend on team".
    It does: the two halves differ in team mix (Science 6 vs 14 articles, Engineering 10 vs 4), so differences
    between them mix time and team and are not change over the year.
- `will_we_summary.txt`: coded by Claude only. Unverified until a human codes `will_we_coding_sheet.csv`; its
  figures are not to be used in the themes as findings until then.

## Results (added 2026-11-30 after both runs; `prespecified_checks.txt`, `prespecified_checks.py`)

**A. Text preparation.** Read by the rule above:
- Themes 1, 2, 3 and 5 hold for every key feature MFTE counts: theme 1 3 of 3, theme 2 8 of 8, theme 3 8 of 8,
  theme 5 3 of 3. Features only MAT counts were not re-measured (MAT was not run on these texts): public verbs
  (theme 1); clausal *and*, pro-verb *do*, private verbs and demonstrative pronouns (theme 2); phrasal coordination
  (theme 3); *by*-passives (theme 5); suasive verbs (theme 6); linking adverbials (theme 7). (Wording corrected
  2026-12-01, review point 7.)
- Themes 4, 6 and 7 are partly sensitive, but only through borderline features, each moving by 0.09 or less
  across the cut-off:

  | Feature | Theme | Change | Effect |
  |---|---|---|---|
  | Word length vs students | 4 | -0.44 -> -0.50 | becomes key |
  | Present tense vs press releases | 6 | +0.50 -> +0.52 | becomes key |
  | *Be* vs students | 6, 7 | -0.51 -> -0.42 | stops being key |

- Removing headings and captions strengthens theme 3, as expected (they are noun phrases):
  - nouns vs students -0.51 -> -0.75;
  - finite verbs vs students +1.29 -> +1.45.
- Lexical diversity vs press releases rises from +0.53 to +0.71.
- The chapter replication is unchanged (r 0.95 -> 0.94; 14 of 19 key either way).

**B. Peer labs, first run (MFTE only, 2026-11-30; `prespecified_checks.txt`).** (A coding error was found and
fixed after the first run, not a change of rule: numpy added two true/false values as "or", so "key against both"
could not be counted. The output is the corrected run.)

*Labels revised 2026-12-01 (review points 1 and 10); the rule is unchanged.* "Anthropic's own" is now "distinct
from both peer labs". "AI-lab trait" is now "not distinct from the peers": being key against neither peer does
not show that the peers share the feature. That needs the direct test in the second version below.
- **Distinct from both peer labs** (key against both DeepMind and OpenAI): contractions, adverbs, *it*, indefinite
  pronouns (theme 2); fewer nouns, attributive adjectives and nominalisations, and lower lexical density (theme 3);
  shorter words (theme 4); negation (theme 6).
- **Not distinct from the peers** (key against neither): first person and the activity-verb share (theme 1);
  stranded prepositions, omitted *that*, imperatives (theme 2); prepositions and verb classes (theme 3); lexical
  diversity (theme 4); passives and *the* (theme 5); prediction and necessity modals and *be* (themes 6-7);
  existential *there* (theme 7).
- **Distinct from DeepMind only:** proper nouns, *wh*-clauses and finite verbs.
- **Theme verdicts, both counting units** (review point 2; the rule did not say which unit "most of its key
  features" counts in):
  - per feature: no theme has a majority; themes 2 and 3 have 4 of 8 each;
  - per construct (theme 3's three verb measures as one; lexical density, computed from the other word classes,
    left out): theme 3 has 3 of 5 (nouns, attributive adjectives, nominalisations), a majority.
- MFTE's feature list only: theme features that only MAT counts were not tested here (review point 2b).

**B, second version (2026-12-01, after MAT was run on the OpenAI texts; `peer_lab_checks.py`, `.txt`; revised the
same day after the second review, points 1-3 and 5).** Same rule and labels, plus these additions:
- from the first review: MAT where MAT counts the feature (the main tagger), MFTE otherwise; 95% bootstrap intervals
  (Anthropic resampled by team, then article; approximate with 7 teams); and the **direct test** of sharing: each
  peer against the same reference corpus, in the theme's direction;
- from the second review: intervals for the direct test (point 2); a team-jackknife interval for Anthropic against
  each peer (point 3); and a label for features the peers also show, so that "distinct" is no longer checked before
  "shared" (point 3).

Results:
- **Distinct from both peer labs, secure** (both intervals wholly beyond 0.5, and the team jackknife agrees):
  attributive adjectives (-1.52 vs DeepMind, -0.91 vs OpenAI) and lexical density (-1.64, -1.28), theme 3; word
  length (-1.67, -1.26), theme 4.
- **Distinct from both peer labs** (key against both; neither peer shares the direction): pro-verb *do*, *it*,
  indefinite and demonstrative pronouns (theme 2); less phrasal coordination (-1.23, -0.76) (theme 3).
- **Fewer nouns** (-1.29, -0.56) are key against both, but they are not part of the distinct core. OpenAI also has
  fewer nouns than the press releases (-0.78), the team-jackknife interval against OpenAI crosses zero (-1.27 to
  +0.16), and without announcements nouns are shared with OpenAI only. *(Corrected after the second review; listed
  as distinct before.)*
- **Anthropic furthest along a shared direction** (key against both, and both peers are key against the reference in
  the same direction): adverbs (+0.69, +0.60; the peers are +0.50 and +0.66 against press releases). *(Listed as
  distinct before.)*
- **More than both peers** (both intervals exclude 0, not key against both): contractions (+0.49, +0.51; DeepMind is
  also above the press releases, and the jackknife interval against DeepMind reaches below 0) and negation (+1.05,
  +0.49).
- **Shared with both peer labs**, by the direct test with intervals:
  - **secure** (both peers' intervals wholly beyond 0.5): first person (DeepMind +1.65 [+1.36, +2.03], OpenAI +1.70
    [+1.40, +2.08] against press releases), public verbs, prepositions, activity verbs, all and agentless passives,
    *the*, *be*, linking adverbials, existential *there*;
  - **near the cut-off** (an interval reaches below 0.5): imperatives (+0.63 [+0.38, +0.88], +0.64 [+0.45, +0.84]),
    suasive verbs and *by*-passives (both peers); activity-verb share, *wh*-clauses and lexical verbs (DeepMind);
    lexical diversity, necessity modals and concessives (OpenAI). Read these as a gradient: both peers move the same
    way as Anthropic, about as far or less far.
  - The peers go further than Anthropic on public verbs, lexical diversity, agentless passives, *the* and concessives
    (DeepMind); lexical and activity verbs (OpenAI); *be*, linking adverbials and existential *there* (both).
  - *Update 2026-12-02:* lexical diversity is now MAT's TTR (MATTR above). It is still shared with both labs (near
    the cut-off for OpenAI: DeepMind +0.83, OpenAI +0.59 against press releases), but DeepMind no longer goes
    further (Anthropic vs DeepMind -0.21, vs OpenAI -0.00). No other verdict or theme count changed.
- **Shared with one peer only:** proper nouns, clausal *and*, private verbs, present tense, finite verbs (OpenAI);
  omitted *that*, prediction modals (DeepMind).
- **Neither:** stranded prepositions, nominalisations.
- **Prediction modals** (point 1):
  - With all posts, DeepMind is above the press releases (+0.54 [+0.25, +0.82]) and OpenAI is not (+0.36 [+0.13,
    +0.58]). Anthropic is above OpenAI (+0.43 [+0.11, +0.79]) but not DeepMind (+0.22 [-0.16, +0.57]).
  - **DeepMind's result comes from its announcements** (check C). Without the announcements of all three labs,
    DeepMind is at the press releases' level (+0.15 [-0.19, +0.45]), and Anthropic is above both peers (+0.65 [+0.20,
    +1.15] and +0.41 [+0.03, +0.90]: "more than both peers").
  - Not a shared AI-lab trait. *(Corrected after the second review.)*
- **Theme verdicts** (counted by the verdict above; constructs as in the first run; "distinct" counts only features
  the peers do not share):

  | Theme | Distinct from both: features | constructs | Furthest along a shared direction | Shared with both | Other |
  |---|---|---|---|---|---|
  | 1 | 0 of 4 | 0 of 4 | 0 | 3 | 1 shared with one peer |
  | 2 | 4 of 12 | 4 of 12 | 1 (adverbs) | 2 | contractions more than both; 3 one peer; 1 neither |
  | 3 | 4 of 9 (incl. nouns) | 3 of 6 (4 of 7 with lexical density) | 0 | 3 | 1 one peer; 1 neither |
  | 4 | 1 of 2 | 1 of 2 | 0 | 1 | |
  | 5 | 0 of 4 | 0 of 2 | 0 | 4 | |
  | 6 | 0 of 7 | 0 of 7 | 0 | 3 | negation more than both; 3 one peer |
  | 7 | 0 of 7 | 0 of 7 | 0 | 6 | 1 neither |

  Theme 3 is the only theme near the rule's majority. Its count depends on the counting unit (3 of 6 constructs, 4
  of 7 if lexical density counts, 4 of 9 features), on the tagger (3 of 5 with MFTE alone: nominalisations are -0.46
  against DeepMind with MAT and -0.55 with MFTE, and phrasal coordination is counted only by MAT), and on nouns,
  which are not secure. So the rule's outcome turns on choices at the margin; the feature-level results above are
  the finding to report.
- **Author's decision, 2026-12-01 (after these results):** peer-lab results are reported feature by feature, not as
  theme verdicts. The theme-level result above is still reported, as pre-specified. Theme 7 has since become a
  framing statement (`themes.md`); this table keeps its number.
- **Taggers:** for the 26 MAT features MFTE also counts, the key/not-key call against both peers agrees for 21.
  The 5 that differ are at the cut-off (contractions +0.49 / +0.51; nominalisations -0.46 / -0.55; negation vs
  OpenAI +0.49 / +0.68) or count the feature differently (*wh*-clauses).
- **Dimension 1 against OpenAI** (`dimensions.txt`): +0.78 [+0.40, +1.35]; +0.89 [+0.51, +1.38] with MFTE's counts.
  OpenAI (-12.9) is itself more involved than the press releases (-17.0) and DeepMind (-16.6), and Anthropic (-9.1)
  more again. Dimension 3: -0.90. Dimensions 2, 4, 5 and 6: no difference.

## C. Announcements (written 2026-12-01, before any article was classified or any result computed)

- **Why:** the review of 2026-11-30 (point 6) noted that the OpenAI corpus contains product and programme
  announcements, which may use *will*, *we/our* and imperatives heavily. Anthropic's corpus has some too.
- **Rule, the same for Anthropic and OpenAI:** a text is an *announcement* if its main purpose, as stated in its
  title and first paragraph, is to announce something the organisation is making available or starting:
  - a product, feature or model;
  - an access, grant, fellowship or partnership programme;
  - funding;
  - an event;
  - a new publication venue (e.g. a new blog).
- **Not announcements:**
  - reports of research findings;
  - research outputs released with them (a benchmark, evaluation, dataset or open-source research tool, when
    the text describes it as research);
  - essays and policy analyses.
- **Procedure:** Claude classifies every text from its title and first paragraph only, records a one-line reason
  (`announcements.csv`), and only then computes anything. The classification is Claude's alone: the author did not check it for this report (`future-work.md`).
- **Reading:** check B (and its direct peer test) is rerun without announcements in both corpora, as a sensitivity
  check. The pre-specified result stays primary.
  - A feature whose verdict changes is "sensitive to announcements".
  - If the shared-trait verdicts for *will*, first person or imperatives disappear without announcements, they
    are reported as an announcement effect.

**Results (2026-12-01; `announcements.csv`, `peer_lab_checks.txt`; DeepMind added after the second review, point
1).**
- **The rule was first applied to Anthropic and OpenAI only.** DeepMind kept its posts, although DeepMind is half of
  every "shared" verdict. After the second review the same rule, unchanged, was applied to all 48 DeepMind posts, and
  check B was rerun without the announcements of all three labs.
- **Classified as announcements** (Claude's classification, not checked by the author):
  - Anthropic: 6 of 110 (1 borderline: anthropic-interviewer);
  - OpenAI: 9 of 62 (1 borderline: low-resource-programming-languages);
  - DeepMind: 17 of 48 (5 borderline: the games-partnership retrospective, the PlanAssist rollout, AlphaGenome 2 and
    the two Antigravity "Skills" posts). The other 12 are the 8 partnership and funding posts flagged at
    collection, the UK AI Security Institute partnership, ATL Saathi, the UK planning prototype and the Singapore
    scam-detection collaboration.
- **DeepMind was not classified blind to results.** The 8 posts flagged at collection had already been tested on
  prediction modals, by the reviewer and by Claude, before the classification. The other 40 were classified from
  title and opening only, before any result for them.
- **First run, Anthropic and OpenAI only (superseded):** 4 of 45 verdicts changed (contractions, nouns, activity
  verbs, negation); prediction modals kept "shared with DeepMind only".
- **With all three labs' announcements removed:** 14 of 45 verdicts change. Six only gain or lose a qualifier
  ("secure", "shares the direction", "peers go further", J). Eight change category:
  - **prediction modals:** shared with DeepMind only -> more than both peers. DeepMind against press releases goes
    from +0.54 to +0.15; Anthropic against DeepMind from +0.22 to +0.65 [+0.20, +1.15], against OpenAI +0.43 ->
    +0.41 [+0.03, +0.90];
  - contractions: more than both peers -> shared with DeepMind only;
  - all nouns: distinct from both -> shared with OpenAI only (vs OpenAI -0.56 -> -0.46);
  - negation: more than both peers -> neither;
  - *by*-passives (themes 5 and 7): shared with both -> shared with OpenAI only (DeepMind -0.56 -> -0.40);
  - activity-verb share: shared with both -> shared with OpenAI only (DeepMind +0.60 -> +0.42);
  - stranded prepositions: neither -> shared with DeepMind only.
- **Reading, by the rule above:**
  - **Prediction modals (*will*):** DeepMind's shared verdict disappears without announcements, so it is an
    announcement effect on the DeepMind side. Without it, Anthropic is above both labs on prediction modals.
  - **First person and imperatives keep their verdicts** (shared with both), so they are not an announcement effect.
  - Contractions, nouns, negation, *by*-passives and the activity-verb share are sensitive to announcements.

## D. Extraction with Trafilatura (written 2026-12-02, before any text was extracted or any result computed)

- **Why:** to test whether the results depend on this study's own extraction rules (`to_txt.py`,
  `extract_deepmind.py`, `extract_openai.py`), using an established, citable tool: Trafilatura (Barbaresi 2021).
- **Which texts:** the same articles, from the archived unmodified pages: 110 Anthropic articles (`corpus/anthropic-2025-26/reference-html`),
  48 DeepMind posts and 62 OpenAI posts (`corpus/<lab>/raw`, as listed in each `selection_log.csv`). The press
  releases, student reports and papers are not web pages here and are unchanged.
- **Settings:** Trafilatura 2.4.0, `extract()` with `output_format='txt'` and its documented options only:
  comments, tables, images, links and formatting off; everything else at its defaults; and `prune_xpath='//pre'`,
  which removes code blocks (the study's own rule; Trafilatura has no code option, and changing its global
  `MANUALLY_CLEANED` list did not remove code in a test). Then only the character conversion every corpus gets
  (`to_txt.to_ascii`). No other cleaning: Trafilatura's own choices (for example, dropping figure captions) stand.
- **Tagging:** MAT 1.3.3 with the same settings, run by the author on one folder per lab
  (`corpus/extraction-check/trafilatura/<lab>/`). Anthropic's teams are taken from the file names.
- **Comparison:** the key-feature comparisons rerun with the Trafilatura texts in place of the current ones: Anthropic
  vs press releases and vs student reports (the themes), Anthropic vs DeepMind and vs OpenAI (the peer-lab check),
  and Dimension 1. Word counts and what differs between the two extractions are reported too.
- **Reading rule:**
  - The results do not depend on this study's extraction if every robust (`*`) theme feature against the press
    releases or the student reports stays key in the same direction, and the three features "distinct from both
    peer labs (secure)" stay key against both labs in the same direction.
  - Borderline (`~`) features may cross the cut-off; those that do are listed as sensitive to extraction.
  - A robust theme feature that falls below 0.5 or changes direction is reported as dependent on extraction, with
    the cause traced in the texts (captions, code, footnotes, transcripts and so on).
  - The current extraction stays primary whatever the result (the author's decision, 2026-12-02, before extraction).

## E. Intervals for comparisons with Anthropic: team bootstrap or clubSandwich (written 2026-12-02, before any result of effect_sizes.R was produced or read; approved by the author the same day, still before the results were read)

- **Why:** the Anthropic articles come from 7 research teams, so they are not independent. The intervals so far come
  from this study's own two-stage cluster bootstrap (teams, then articles). With so few clusters, cluster bootstrap
  intervals are often too narrow (Cameron, Gelbach & Miller 2008); the team-jackknife flag J was added for that
  reason. `clubSandwich` (Pustejovsky & Tipton 2018) gives cluster-robust intervals with the CR2 small-sample
  correction and Satterthwaite degrees of freedom (Bell & McCaffrey 2002), which were designed for few clusters, in
  an established, citable package. `effect_sizes.R` computes both, side by side.
- **The two candidates** (for every comparison that includes an Anthropic corpus; comparisons without teams keep
  ordinary bootstrap intervals, now from `boot`):
  - (a) the current team bootstrap (custom code);
  - (b) `clubSandwich`: feature ~ corpus, clusters = Anthropic teams, every other text its own cluster; the interval
    for the difference in means divided by d's denominator, which is treated as fixed (an approximation, stated).
- **Decision rule, fixed before the results:**
  - **(b) becomes the main interval** for comparisons with an Anthropic corpus, whatever it does to the robust marks:
    it is the published method designed for few clusters, from an established package. The team bootstrap and
    the team jackknife (J) are reported beside it as sensitivity checks.
  - A feature for which (b) cannot be computed (no variation in one corpus, or a model that fails) keeps (a), and
    is flagged.
  - Very wide (b) intervals are not a reason to switch back: with 7 clusters, honest intervals are wide.
- **Reported whatever the outcome:** for each comparison, the number of robust (`*`) features under (a) and under
  (b); every feature whose mark changes; and every theme or peer-lab statement that rests on a changed mark, with
  its wording corrected.
- **Status:** drafted by Claude, approved unchanged by the author on 2026-12-02, before the results of
  `effect_sizes.R` were read.

**Results of D (2026-12-02; `trafilatura_check.txt`, `scripts/collect/extract_trafilatura.py`; MAT run by the author,
MFTE by Claude on the three Trafilatura folders).** Rule D's verdict: **the results do not depend on this study's
extraction.** Every theme feature was tested.
- All 23 robust theme features against the press releases or the student reports stay key in the same direction;
  none of the 27 borderline ones crosses the cut-off; all 10 MFTE-only theme comparisons (imperatives, the verb
  measures, lexical density, the activity-verb share) stay key in the same direction.
- The three features distinct from both peer labs (secure) stay key against both labs: attributive adjectives,
  word length and lexical density. So do *it*, pro-verb *do*, indefinite and demonstrative pronouns, phrasal
  coordination and adverbs. Nouns fall below the cut-off against OpenAI (-0.56 -> -0.45), consistent with their
  removal from the distinct core.
- Dimension 1: Anthropic stays more involved than every corpus (press releases +1.48, students +0.98, DeepMind
  +1.73, OpenAI +0.70; current +1.45, +0.95, +1.49, +0.78).
- Trafilatura's texts are shorter (Anthropic -8.5% words, mostly the figure captions it drops).

**Results of E (2026-12-02; `check_E.txt`, `effect_sizes.R`).** Applied as approved: `clubSandwich` intervals are
now the main intervals for comparisons with an Anthropic corpus (no feature needed the bootstrap fallback). Robust
features with the team bootstrap -> with `clubSandwich`:
- Anthropic vs press releases 19 -> 15: contractions, *it*, pro-verb *do* and *the* lose `*`;
- Anthropic vs student reports 14 -> 12: *by*-passives, omitted *that* and stranded prepositions lose `*`, public verbs
  gains it (the earlier, rounded results had 13: *by*-passives' interval end had been rounded to -0.50);
- Anthropic vs papers 17 -> 16; vs DeepMind 12 -> 12 (split auxiliaries lose, existential *there* gains);
  vs OpenAI 6 -> 6; vs 2024-25 0 -> 0.
- `clubSandwich` intervals are about as wide as the team bootstrap's (median ratio 0.90-1.14). The features losing
  `*` against press releases include the three the team jackknife already flagged (J).
- No key status or direction changes from E. Not yet applied: the intervals inside `peer_lab_checks.py`,
  `team_robustness.py` and `split_half.py`, which still use the team bootstrap; they move to R with the planned
  migration of the analysis scripts.
- *Added later on 2026-12-02:* `peer_lab_checks.py` was replaced by `peer_lab_checks.R`, which applies check E inside
  the peer-lab check too (clubSandwich for Anthropic vs each lab; boot for each lab vs the reference). Against the
  Python version (team bootstrap): one verdict changes category, contractions, from "more than both peers" to
  "shared with DeepMind only" (interval against DeepMind -0.02 to +0.99); two others change only in their
  "secure / near the cut-off" detail (without announcements: activity verbs, suasive verbs). Without
  announcements, 7 of 45 verdicts change category (8 before). Prediction modals without announcements: more than
  both peers, +0.65 [+0.25, +1.06] and +0.41 [+0.07, +0.75].

**E becomes the method (2026-12-02, the author's decision, made after E's results above).** To simplify the
method, the cluster-robust interval is now the only interval rule: `clubSandwich` CR2 with Satterthwaite degrees
of freedom for every comparison, the research teams of an Anthropic corpus as clusters and every other text as its
own cluster (`scripts/analysis/common.R`). The team bootstrap is dropped, not kept as a sensitivity check; its results under E stay
on record in `check_E.txt` (frozen). Comparisons with an Anthropic corpus are unchanged by this (they already used
CR2). Comparisons without one (e.g. press releases vs student reports, each peer lab vs a reference corpus) move
from the percentile bootstrap to CR2 with singleton clusters, whose standard error is Welch's. The team jackknife
(J) stays, as the check on dependence on single teams. The decision was made after E's results were known, but it
does not change any comparison with Anthropic, so it cannot have been chosen for its effect on them.

**D as the main extraction? (examined 2026-12-02, at the author's request; D stays a check).** Trafilatura was
tested as a replacement for this study's extraction, measuring how much of each article's body prose it recovers
(8-word sequences of the current text, without titles, headings and captions) and how much it adds:
- recovered (word-weighted): Anthropic 93.4% (median article 96.0%), DeepMind 86.7% (92.4%), OpenAI 90.3% (91.6%);
  6, 9 and 4 texts recover under 80%. Added text not in the current extraction: 3.5%, 9.7%, 7.1%.
- The losses are not random: opening paragraphs (DeepMind's AlphaEvolve post keeps 42%), quoted prompts and model
  outputs (*The assistant axis* 70%), testimonials, statistic call-outs and captions. The additions are a full
  French translation (*How Canada uses Claude*, +156%), acknowledgements and author lists, and product promotion.
- Settings do not fix this: `favor_recall` and tables change nothing; `favor_precision` drops DeepMind to 45%.
- This matches the published evaluations: Trafilatura scores about 0.90 F1 on mixed web pages (its own benchmark;
  Barbaresi 2021), and extraction quality depends strongly on the site and genre (Bevendorff et al. 2023, SIGIR).
- Because its errors differ by lab (DeepMind loses most), using it as the main extraction would add a source of
  difference between exactly the corpora the study compares. The site-specific extraction, validated by hand, stays
  primary; check D shows the results do not depend on it.
- Documented parameters tested as well (prose recovered / text added, % of words; Anthropic, DeepMind, OpenAI):
  defaults 93.4/3.5, 86.7/9.7, 90.3/7.1; `favor_recall` identical; `favor_recall` + tables + images 92.8/10.7,
  95.9/8.8, 94.0/12.7 (captions come back, but so do tables and alt text, which the study excludes as non-prose);
  the same in markdown no better; without fallback extractors (`fast`) worse for DeepMind (82.7). Anthropic's losses
  sit in tabbed panels (the quoted prompts of *The assistant axis*) and no documented option keeps them. Closing the
  gap would need site-specific rules again (e.g. `prune_xpath` lists per site), chosen after seeing the comparison.
