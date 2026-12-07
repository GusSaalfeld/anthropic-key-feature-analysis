# Methods and limitations: notes for the paper

*Written 2026-11-30. Collects what the methods and limitations sections need to state, from the two reviews of the
analysis (critiques 1-16 and 15 further points). Details are in `chapter-comparison.md` and
`validation/VALIDATION SUMMARY.md`.*

## 1. Disclosure: Claude's role

- **What Claude did.** Claude (Anthropic's model, used through Claude Code) wrote and ran the collection,
  cleaning and analysis scripts. It ran MFTE, computed every statistic and drafted the themes. It also coded
  every sample in this analysis:
  - 100 communication verbs;
  - 100 imperatives;
  - 1,805 links;
  - 150 prediction modals and 150 first-person pronouns (100 Anthropic, 50 press releases);
  - which of the Anthropic, OpenAI and DeepMind texts are announcements (by a rule written first; `prespecified
    checks.md` C).
- **What the author did.** The author ran MAT, set the research questions and rules, approved each change of method,
  and decides the themes.
- **Conflict of interest.** The model that did this work is made by the organisation whose writing is studied. The
  articles themselves may have been drafted with Claude; the language-model check finds no sign of model style
  (fewer markers than any other corpus), but this cannot be ruled out.
- **Mitigation:**
  - The tagger counts and statistics are deterministic and reproducible from the scripts.
  - Every coded share says who coded it. *will* and *we*: second-coded by the author by hand, with Cohen's kappa
    or exact agreement on held-out rows. Communication verbs: second-coded by an AI model (Gemini), reported as
    agreement between two AI coders, not human reliability. Imperatives and links: one coder's results (Claude).
    Human checks of the last three are future work (`future-work.md`).
  - The themes are the author's decision.

## 2. Decisions made during the study

The study is exploratory. These decisions were made after some results were known; each is documented where it
was made. List them in the methods, or in an appendix.

| Decision | When / why | Informed by results? |
|---|---|---|
| Clean all corpora to body prose | before tagging, to compare writing rather than boilerplate | no |
| Cut-off \|d\| > 0.5 | the chapter's | no |
| d with the chapter's printed formula | kept although the size-weighted version fits the chapter better | yes, and resisted |
| MAT's TTR -> MATTR (400-word window) | after a length artefact was found in TTR (validation T4) | yes (the artefact, not the d) |
| Intervals clustered by team | after the plain bootstrap proved too narrow (T7) | yes |
| Hand-built word lists -> MFTE's published lists | the author's choice to rely on taggers; replication r 0.95 -> 0.96 | partly |
| MFTE as second tagger | approved 2026-11-29 | no |
| Emphatics moved out of theme 2 | after reading: 82% are *more/most* | yes |
| Themes grouped | after all key features were known (as in key feature analysis generally) | by design |
| Uncleaned press releases | tested, not adopted (fit gain 0.03, from boilerplate) | yes, and resisted |
| Headings/captions check; OpenAI corpus | reading rules written before results (`prespecified-checks.md`) | no |
| Peer-lab labels: "Anthropic's own" -> "distinct from both peer labs"; "AI-lab trait" -> "not distinct from the peers"; direct test of sharing added | 2026-12-01, review points 1 and 10; rule unchanged | yes (the labels overstated what the rule tests) |
| Theme verdicts reported per feature and per construct | 2026-12-01, review point 2; the rule had not fixed its unit | yes; both reported, neither adopted |
| OpenAI added to the main analysis (MAT) | 2026-12-01, after MFTE-only check B | no |
| Announcement sensitivity check | rule written 2026-12-01 before classifying (`prespecified-checks.md` C) | no |
| Split-half: select-in-one-half, test-in-the-other added; H = "near the cut-off" | 2026-12-01, review point 5 | yes (the first version could not answer its question) |
| Jackknife shown beside the bootstrap (flag J), not replacing it | 2026-12-01, review point 4 | no |
| Peer-lab results reported feature by feature, not as theme verdicts | 2026-12-01, the author's decision: the theme verdict turned on one feature at the cut-off and on the tagger | yes; the pre-specified theme-level result is still reported (`prespecified-checks.md` B) |
| Themes 1 and 5 presented as AI-lab research writing, not Anthropic's alone | 2026-12-01, the author's decision, after the direct test of sharing | yes |
| Theme 7 reduced to a framing sentence | 2026-12-01, the author's decision: weak, borderline, overlaps themes 5 and 6, shared with both peer labs | yes |
| Announcement rule applied to DeepMind too | 2026-12-01, second review point 1 (it had been applied to Anthropic and OpenAI only) | yes: 8 DeepMind posts had already been tested on prediction modals; the other 40 were classified before any result |
| Intervals for the direct sharing test; "furthest along a shared direction" label; team jackknife on the peer comparisons | 2026-12-01, second review points 2-3 | yes (nouns and adverbs moved out of "distinct") |
| Split-half headline: all features (85% / 91%; 87% / 90% over the 76 tagger features since 2026-12-02), not theme features | 2026-12-01, second review point 4 | no (the numbers were already in the output) |
| Lexical diversity: MATTR -> MAT's own TTR (texts of 400+ words); MATTR400, MATTR100 and MTLD kept as a check, labelled as not tagger output, and no longer counted as key features; MFTE's TTR dropped from the two-tagger dimensions | 2026-12-02, the author's decision: rely on tagger output only. MFTE's TTR is not the first 400 words for texts MFTE tagged in parts | yes: the replication falls from 15 to 14 of 22 (MAT's TTR +0.23 against the chapter's +0.53); theme 4's lexical diversity becomes weaker but keeps its direction |
| Statistics computed with established R packages: effect sizes (effectsize, effsize), intervals (boot; clubSandwich for comparisons with Anthropic), lexical-diversity check (quanteda.textstats, koRpus), coded-share intervals (survey), coder agreement (irr); pipeline with targets, environments recorded (renv.lock, requirements files), tests, local git | 2026-12-02, the author's decision to rely on established, citable tools | no for the effect sizes (identical to the old values); the lexical-diversity check and coded-share intervals shift slightly |
| Main intervals for comparisons with Anthropic: clubSandwich (CR2) instead of the team bootstrap | 2026-12-02, check E: rule written and approved before the results were read | yes: robust marks against press releases 19 -> 15, against students 14 -> 12 (`check_E.txt`) |
| Results no longer rounded between steps | 2026-12-02: rounding had decided 11 boundary cases wrongly | yes: 6 features became key (e.g. present tense vs DeepMind, d +0.505) and 4 Cliff's deltas fell just below 0.33 |
| Check D completed with MFTE on the Trafilatura texts | 2026-12-02, rule written before extraction | no: the results do not depend on this study's extraction |
| E made the method: CR2 for every comparison, team bootstrap dropped | 2026-12-02, after E's results, to simplify the method | no for any comparison with Anthropic; comparisons without it move by 1-3 robust features (summary of changes 2026-12-02, section 5) |
| Core checks only; the other checks frozen (computed once, not rerun) | 2026-12-02, to simplify the method | no: their outputs are kept (scripts/frozen/README.md) |
| Analysis in R only (Python for collecting and extracting texts and running MFTE) | 2026-12-02 | no: per-text data identical; d and Cliff's delta identical to 1e-14 |
| Trafilatura examined as the main extraction; kept as a check | 2026-12-02, at the author's request, after check D | no (prespecified-checks.md, D) |
| Methodological critique (8 points) taken up: situational analysis, two-layer framing, team variation, feature overlap and ranking, tagger hand-check (sheet drawn), excerpts, census framing, scope of claims | 2026-12-02, the author's decision | no result changes; adds analyses and caveats (`situational-analysis.md`, `team_variation.txt`, `feature_overlap.txt`, `theme-excerpts.md`) |
| Multiple comparisons: the `*` marks stay unadjusted; Holm's correction over each comparison's 76 tagger features reported beside them (`multiplicity.csv`, last line of each block in `key_features.txt`) | 2026-12-03, quality-control review; the author's decision | no for the marks and for Holm (chosen before its results were seen); the second count ("differs from zero") was added after the first result, so that "not shown beyond 0.5" is not read as "no difference" |
| Short codebooks for the second coding (only the codes the paper reports, plus X and ?; will/we split into two sheets); Claude's first codes mapped, not recoded (`analysis/4-coding/`) | 2026-12-03, the author's decision, after a review of the version 1 codebooks; before any second coding | no: no second codes exist yet; Claude's code shares were not shown to the second coder |
| Second coding starts with the first 75 rows of each sheet; if the lower end of kappa's 95% interval is below 0.667, the sheet is coded to row 100, and the will and we sheets, if still below, to all 150 | 2026-12-03, the author's decision, written before any second coding (`analysis/4-coding/second-coding.md`) | no |
| The will sheet's rows 1-74 become a pilot (kappa 0.46 [0.28, 0.62], 68 rows compared); the codebook is revised on three boundaries the pilot exposed (hypothetical *would*, reported speech, text-guiding *we'll*), and both coders code fresh rows 75-150 under it, Claude blind to the author's codes. Decided after the pilot result, so it is reported as such, with the pilot kappa | 2026-12-03, the author's decision | no |
| will codebook 2.1, from the pilot: indirect speech is coded by content (S/D), not R, so that press releases, whose voice is largely paraphrased researchers, stay comparable (consistent with the communication-verbs codebook); hypothetical *would* is S only when it imagines something that does not exist or might happen, D for baselines, measures and set-ups; text-guiding *we'll* is D; `` '' are quotation marks. No separate hypothetical code | 2026-12-03, the author's decision, before the fresh rows were coded | no |
| Second coding scope: will (rows 75-124, against Claude's recodes under codebook 2.1), we and communication verbs, 50 rows each, no extension rule; imperatives and links set aside, their claims reported as Claude-only and unverified. Exploratory analysis, so precision is traded for time (kappa's interval about +/-0.14) | 2026-12-03, the author's decision, before these rows were coded | no |
| we sheet: the author refined the codebook (2.1-2.3) while reading rows 1-50 before coding them, so rows 1-50 are a development set (48/48 agree; not reported as reliability) and rows 51-75 the held-out test, coded by both with the rules frozen (23/23 agree, 2 unsure; 92% if the unsure rows count as disagreements). Codebook 2.4 (after the test) closes the two gaps the unsure rows exposed: quotations that open in an earlier sentence, and indirect speech coded by who is meant. will: the 8 disagreements on rows 75-124 reconciled (6 to the second coder, 2 to Claude) and the rules used written into will codebook 2.2. Reconciled codes: `will_reconciliation.csv`, `we_reconciliation.csv` | 2026-12-05, the author's decisions | the development/test split and codebooks 2.2/2.4 were decided after seeing agreement; the reported kappas are from codes fixed before comparison |
| Communication verbs: the author amended the codebook (2.1) after reading rows 1-50, so rows 1-50 are the development set and rows 51-75 the held-out test (Claude recoded rows 1-75 first). The sheet itself was coded by Gemini (Google; version not recorded) used as a second coder, not by the author: development 47/47 and test 24/24 agree, which shows two AI coders apply the codebook consistently, not that a human would. The will and we second coding is by the author by hand. No human check of communication verbs (the author's decision, for time): their shares are reported as Claude-coded, checked for consistency against a second AI coder, without human validation | 2026-12-05, the author's statement and decision | no: a description of who coded |
| The will/we shares are recomputed from final codes under will codebook 2.2 and we codebook 2.4 (`analysis/4-coding/will-we/codes_final.txt`, `make_final_codes.py`): rows coded by both coders keep the agreed or reconciled code (will 120 of 150, we 75 of 150); the rest are Claude's codes under the final codebooks. Four pilot rows where the author's reconciled code differed from the final rules were resolved by those rules (`pilot_differences.csv`). A research-question rule was then added to will codebook 2.2 (the author's decision, 2026-12-05): *would* after a study verb reporting a study that was done, in any tense, is D; planned studies stay S, and survey questions asking respondents to forecast or imagine stay S. It settles pilot id 34 (D) and moves one agreed row, id 88, from S to D (`final_code_changes.csv`). Result: Anthropic's stance share 57% -> 42%, the press releases' 32% -> 48%, the stance ratio per 1,000 words 3.3 -> 1.6 [1.1-2.4]; first-hand *we* 80% -> 81% | 2026-12-05, the author's decision to recompute | yes: the shares change because the codebooks changed; the codebooks were settled by the second coding, not chosen for these results |
| Imperatives and links are reported as one coder's results (Claude); human checks of imperatives, links and communication verbs, and the tagger accuracy hand-check, are left for future work (`future-work.md`) | 2026-12-05, the author's decision | no |
| The author's check of the announcement list (`announcements.csv`) is left for future work; the list is reported as Claude's classification. The situational profile's open entries are filled with the author's impressions, marked as unclear or unsure | 2026-12-05, the author's decision | no |

## 3. Statements the methods need

- **Press-release sample.** 2,943 drawn at random (random_state = 2022) from the 30,634 eurekalert2papers releases
  that pass the chapter's filters (2021-22, de-duplicated, 300-2,000 words). They are comparable to the chapter's
  texts, not the same ones.
- **Student reports.** The DocuScope copy of MICUSP: the chapter's 153 reports, body prose only. It has no
  headings, references or tables; the chapter's copy had all three.
- **The chapter's d values** were read from Figure 8.1 (low resolution), accurate to about +/-0.01.
- **Sign convention.** The chapter's prose and its worked example disagree; this study follows the prose (footnote).
- **Census.** The 110 articles are all of the year's team-attributed research articles. The intervals show how far
  a result depends on the particular articles, not sampling uncertainty about a larger population. With 7 teams,
  the clustered intervals are approximate. Leave-one-team-out and jackknife checks are in `team_robustness.txt`.
- **Tagger behaviour.** MAT converts British spellings to American and drops tokens containing underscores (code
  names). This affects 17 articles, a few tokens each.
- **Replication.** 14 of the chapter's 22 features reach the cut-off here; 8 fall short (list in `chapter
  comparison.md` section 3). One of them is the type-token ratio: MAT's TTR gives +0.23 against the chapter's +0.53,
  and the chapter's own TTR measure could not be identified.
- **Statistics in R.** The whole analysis runs in R 4.6.2 (`renv.lock`) as a `targets` pipeline; Python is used
  only to collect and extract the texts and to run MFTE. d is computed with `effectsize` (the chapter's formula,
  and the size-weighted one as a sensitivity check) and Cliff's delta with `effsize`. Every d equals
  `lsr::cohensD` (`method = "unequal"`; the size-weighted one `"pooled"`), the package the chapter names, to
  1e-12 (tested in `scripts/tests/test_stats.R`). 95% intervals: `clubSandwich` CR2 with Satterthwaite degrees of freedom
  for every comparison (check E): clusters = the research teams of an Anthropic corpus, every other text its own
  cluster. The R analysis replaced Python scripts on 2026-12-02 and reproduces their per-text data exactly and
  their d and Cliff's delta to 1e-14 (`scripts/frozen/README.md`).
- **Lexical diversity.** MAT's TTR (Biber 1988: different words in the first 400) is compared over texts of 400+
  words only; 12% of the press releases are shorter. Length-independent measures computed from the text (MATTR,
  Covington & McFall 2010; MTLD, McCarthy & Jarvis 2010) are reported as a check, not as tagger output.

- **What the intervals mean.** The 110 articles are a census, not a sample: the intervals express uncertainty about
  the writing practice that produced them, with the seven teams as its independent sources
  (`situational-analysis.md`, section 4).
- **Multiple comparisons.** Each comparison tests 76 tagger features. The `*` marks are per feature and not adjusted,
  as in the chapter, which uses the |d| cut-off alone. "Robust" is the same as a one-sided test that d lies beyond 0.5
  (p < 0.025). With Holm's (1979) correction over the 76 features of each comparison (`multiplicity.csv`):

  | Anthropic against | robust features still beyond 0.5 | key features still different from zero |
  |---|---|---|
  | press releases | 1 of 15 (phrasal coordination) | 10 of 32 |
  | student reports | 6 of 12 | 21 of 37 |
  | research papers | 4 of 16 | 22 of 44 |
  | DeepMind | 4 of 12 | 23 of 38 |
  | OpenAI | 2 of 6 | 11 of 22 |

  The comparison with press releases loses most. Its interval rests on Anthropic's seven teams (Satterthwaite df about
  5), and at that df Holm's first step needs t of about 7.3, against 2.5 for one interval. The other comparisons have df
  of 14 to 34 (t about 3.8 to 4.4). Holm is conservative here, because many of the 76 features are correlated or
  near-duplicates (`feature_correlations.csv`). The comparisons that do not involve Anthropic keep more (for example
  DeepMind against press releases, 10 of 13), because they have no team clustering.

## 4. Limitations

- **Themes are interpretive groupings.** Within the Anthropic articles the theme features mostly do not co-occur
  (median |rho| 0.13; `feature_overlap.txt`): a theme gathers features with a shared function, not a statistical
  factor. All and agentless passives are near-duplicates and count once.
- **Tagger accuracy unverified by hand**: the blind sheet (`tagger_accuracy_sheet.csv`) is not coded for this report
  (`future-work.md`); agreement of the two taggers shows consistency, not accuracy.
- **Reference registers differ in date as well as topic.** The AI-topic press releases hold topic still, not date; no
  same-year press-release corpus could be built.

1. **Scope: prose only.** Interactive figures, charts, code, tables and transcripts carry much of what these
   articles communicate. The taggers see none of them; captions are the only trace. Text inside images (diagram
   labels, annotated screenshots, chart titles, quoted transcripts shown as pictures) is part of the articles'
   rhetoric too, and is not in the texts either. This is a scope limit, and it matters for an attention-economy
   argument.
2. **Audience is assumed, not shown.** Comparing with press releases assumes a general audience. The articles may
   address researchers, policymakers or prospective staff, and probably differ by team. Claims about an
   "approachable register" describe the text, not its readers.
3. **House style vs authors' choices.** Editing and any style guide are invisible in the texts. Contractions,
   first person and short words may be house style, so claims are about how the organisation's articles read,
   not how its researchers write.
4. **Team mixes topic, authorship and sub-genre.** Economics publishes data reports and Frontier Red Team security
   write-ups, so "team" cannot be read as one variable.
5. **Time.** The press releases are from 2021-22 and the student reports from 2009. DeepMind (2025-26) shows the
   involved style is not simply the period, but part of the gap to press releases may be change over time.
6. **Peer labs.** "Distinct from both peer labs" rests on two labs, DeepMind (48 posts) and OpenAI (62 posts), so it
   is not a claim about AI labs in general. With both taggers, a plainer surface and a set of involved features are
   distinct from both; first person, the absence of scientific style and the non-argumentative features are shared
   (`prespecified-checks.md`, B). Several verdicts are sensitive to the labs' announcements (`prespecified-checks.md`,
   C), the announcement list is Claude's classification, not checked by the author (`future-work.md`), and
   the DeepMind part of it was drawn up after part of that result was known.
7. **Paired papers are not representative.** The 20 articles with their own paper come from:

   | Team | Paired / all |
   |---|---|
   | Interpretability | 5/5 |
   | Science | 7/20 |
   | Alignment | 4/14 |
   | Frontier Red Team | 3/28 |
   | Societal Impacts | 1/9 |
   | Economics | 0/20 |
   | Engineering | 0/14 |

   "Fewer nouns than its own paper in 20 of 20" holds for research-heavy articles only.
8. **Some coded samples have no human check** (section 1): imperatives and links are one coder's results (Claude),
   and communication verbs were checked by a second AI model, not a human (`future-work.md`).
9. **The attention-economy frame is not measured.** The features show how the articles are written. They are
   *consistent with* writing for a broad, attention-limited readership, but they are not evidence of it.
   Engagement on Hacker News is a separate, exploratory question; if reported, it is one technical community, not
   attention in general.
10. **Model-assisted drafting** of the articles cannot be ruled out (section 1).
11. **Single features are screened, not confirmed.** With 76 features per comparison and seven teams, the data
    cannot show most single features to be beyond the cut-off once every feature is corrected for: against press
    releases only phrasal coordination passes Holm's correction, and 10 of the 32 key features are shown to differ
    at all (section 3). The `*` marks are per-feature evidence for an exploratory key feature analysis. Claims should
    rest on effect sizes and on themes that several features support, not on any one mark.
12. **Blockquotes lose their quotation marks in the extracted text.** In 21 of the 110 articles, quotations from
    outside experts, participants or customers are HTML blockquotes; the extracted text keeps the words but not the
    quotation, so a coder sees the speaker's *we* or *will* as the writer's own. It touches 2.1% of the articles'
    first-person pronouns and 1.3% of their prediction modals, and 1 of the coded sample rows (we id 230, resolved
    from the source to Q; `analysis/4-coding/blockquote_check.txt`). The tagger counts are unaffected; the coded shares of F
    (theme 1) and S (theme 6) can be overstated by at most about that much.

## 5. Data availability (draft)

| Material | Can be shared |
|---|---|
| Scripts, settings (MAT 1.3.3: Tag and Analyse, TTR 400, all Dimensions, Only VASW tags; MFTE 1.6.0.2), all result tables | yes |
| Anthropic articles | URLs, dates and SHA-256 of the analysed pages (`corpus/anthropic-2025-26/reference-html/manifest.csv`); the texts themselves are Anthropic's |
| Press releases | release IDs, and a script that rebuilds the exact texts: `scripts/collect/get_corpora.py` downloads the source dataset at the version used (SHA-256 checked) and checks every text against the analysed copy (`corpus/corpus_checksums.csv`). The texts are not shared: EurekAlert!'s terms forbid redistribution without written permission from EurekAlert! and AAAS, and the dataset states no licence |
| MICUSP | paper IDs, and the same script rebuilds the exact texts from DocuScope's copy. Not shared: MICUSP is the Regents of the University of Michigan's, free for study, research and teaching, with no licence to republish |
| DeepMind, OpenAI | URLs and SHA-256 (`raw/manifest.csv`) |
| Hacker News | aggregated points and comments per article, with the retrieval time (a snapshot) |

Not reproducible exactly: MAT is a desktop program run by hand; Anthropic can edit pages after publication (the
hashes identify the version analysed).
