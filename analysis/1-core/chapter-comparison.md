# This study against Batchelor & Smith (2026), chapter 8

*For the methods and discussion sections. Written 2026-11-29 after a full reading of the chapter (Liminality, ed.
Williams; chapter 8, "Communicating Science to the Public"). Quotations are from the chapter.*

## 1. Method: what matches

| Element | Chapter | This study |
|---|---|---|
| Press releases | 2,943 EurekAlert! releases, 2021-2022, collected Dec 2022; picture/video items, duplicates and texts under 300 or over 2,000 words removed | 2,943 releases from the same years and source (via the eurekalert2papers dataset), same rules: duplicates removed, 300-2,000 words. Picture/video items cannot be identified in the dataset; the length filter removes most. Of the 30,634 releases that pass the filters, 2,943 were drawn at random (pandas, random_state = 2022) to match the chapter's size. They are a comparable sample, not the chapter's texts (`corpus/README.txt`) |
| Student reports | 153 MICUSP "reports", 7 disciplines (NRE, BIO, NUR, CEE, IOE, PHY, MEC), final-year undergraduates and graduate years 1-3 | The same selection, which gives exactly 153 papers. The available copy (DocuScope) is body prose only: no headings, reference lists or tables (heading words occur in 1 of 153 files) |
| Normalisation | per text, per 1,000 words | per text; per 1,000 words, or MAT's per 100 words (d does not depend on the unit) |
| Effect size | Cohen's d with the unweighted formula as printed: (M2 - M1) / sqrt((SD1^2 + SD2^2) / 2) | the printed formula (see 2.3) |
| Cut-off | \|d\| > 0.5, justified against 0.3 (Biber & Egbert 2018) and 0.8 (Egbert & Biber 2020) | \|d\| > 0.5; 0.3 and 0.8 reported as sensitivity checks |
| Interpretation | key features grouped into functional themes, illustrated with text samples | the same, with example sentences for every key feature |

Notes for the methods:
- **Sign convention.** The chapter's prose defines d as the comparison mean minus the reference mean, but its worked
  example (11.67 and 7.5, SDs 5 and 3.5) gives +0.97, which is reference minus comparison; by the prose's rule it is
  -0.97. This study follows the prose. Footnote the inconsistency.
- **The chapter's d values** were read from its Figure 8.1, a low-resolution image with some labels overlapping
  their dots. They are accurate to about +/-0.01, possibly less for overlapping labels.

## 2. Method: what differs, and what it does

**2.1 Text preparation.** The chapter removed whole items only ("picture/video articles, duplicated texts, and texts
less than 300 words or longer than 2,000 words"). Its student reports "include textual features like headings and
subheadings, citations and references, figures and tables, and formulae".
- This study cleaned all corpora to body prose (credits, metadata, contacts, reference lists and code removed), so
  that differences reflect the writing rather than boilerplate.
- Consequence: the press releases average 631 words after cleaning and 669 before, against the chapter's 700.
- Test: the same 2,943 releases uncleaned, tagged with MFTE, against the student reports on the chapter's 19
  features that MFTE measures (`spr_variant_checks.txt`, section A):

  | | r with the chapter | key with the chapter's sign | mean \|d - chapter\| |
  |---|---|---|---|
  | cleaned (used) | 0.95 | 14 of 19 | 0.23 |
  | uncleaned | 0.95 | 13 of 19 | 0.20 |

  - Uncleaned text matches the chapter's magnitudes slightly better, mainly in the noun-heavy and long-word features
    that credits, contact details and journal metadata inflate: word length +0.58 -> +0.79 (chapter +0.79), all
    nouns +0.74 -> +0.95 (chapter +1.04), proper nouns +0.74 -> +0.95 (chapter +0.80). URLs (-0.03 -> +0.69) show
    what boilerplate adds.
  - It does **not** explain the two features that fail: common nouns -0.00 (chapter +0.62) and present tense
    -0.21 (chapter -0.72).
  - Decision: keep the cleaned corpus. The gain in fit is small (0.03), it comes from boilerplate rather than
    prose, and the chapter's own wording ("press release language") concerns the prose. Report the uncleaned
    figures as a sensitivity check: the chapter's results probably include some boilerplate.
- The student-report side cannot be tested: the available copy of MICUSP has no reference lists or tables, and the
  site that holds the full papers blocks automated access.
- **The reverse inconsistency.** The student reports have no headings, titles or captions; Anthropic's texts keep all
  three, and the press releases keep their titles. A check with these removed from Anthropic and the press releases
  was run (MFTE; `prespecified-checks.md`, A): themes 1, 2, 3 and 5 hold, and the chapter replication is unchanged (r 0.94, 14 of 19 key).

**2.2 Tagger.**
- The chapter used the Biber Tagger ("about 150 different grammatical and lexicogrammatical features"), which is
  not public.
- This study uses MAT 1.3.3 for Biber's (1988) 67 features and dimensions, and MFTE 1.6.0.2 for the three Biber
  (2006) semantic classes the chapter uses (communication verbs, place nouns, time adjectives). MFTE also serves as
  a second tagger, partly independent of MAT: it uses a different part-of-speech tagger (Stanza), but its feature
  rules are a revision of MAT's implementation of Biber (1988), so agreement is a partial check.
- Known definitional differences:
  - *Be able to.* The chapter's Table 8.5 lists *able* at 0.09 per 1,000 words among the student reports' predicative
    adjectives. MAT counts it as a predicative adjective in every corpus (0.49-0.64 per 1,000 words), so the Biber
    Tagger evidently treats *be able to* separately. Removing *able* moves the predicative-adjective d only slightly
    toward the chapter (-0.36 -> -0.41; chapter -0.58), so the count was not changed.
  - **Common nouns and present tense** do not replicate (d 0.03 and -0.14; chapter 0.62 and -0.72). Both open
    taggers agree on these (MFTE: +0.06 and -0.13), and leaving the press releases uncleaned does not change them
    (2.1), so the cause lies either in the Biber Tagger or in the samples.
  - **Type-token ratio:** the chapter reports means of 32.2 and 31 (SDs 2.16 and 2.42) and describes a text as having
    "an overall TTR of 38, meaning that 38% of its words were unique". This measure could not be identified. This
    study uses MAT's TTR (Biber 1988: different words in the first 400; texts of 400+ words only), which does not
    replicate (+0.23; chapter +0.53). Until 2026-12-02 it used a length-independent measure computed from the text
    (moving-average TTR, 400-word window), which matched the size (+0.66). That measure is now only a check, because
    it is not tagger output (the author's decision). Neither is certainly the chapter's measure.

**2.3 How d was computed.** The chapter prints the unweighted formula but states that "Cohen's d values were
calculated using the lsr package". `lsr::cohensD`'s default pools the SDs weighted by sample size; with 2,943 against
153 texts, that is close to the press releases' SD alone.

| d version | r with the chapter | Key (of 22) | Mean \|d - chapter\| |
|---|---|---|---|
| printed formula (used) | 0.954 | 14 | 0.22 |
| size-weighted (lsr default) | 0.954 | 14 | 0.19 |

(With MAT's TTR since 2026-12-02; with MATTR before: 0.958 / 15 / 0.21 and 0.955 / 15 / 0.18.)

The weighted version matches the chapter's magnitudes more closely, especially the modals (prediction -1.32 vs the
chapter's -1.28; necessity -1.19 vs -1.09). So the chapter's values were probably computed with the weighted
default.
- Switching would change 5 borderline verdicts in Anthropic vs press releases (all within about 0.1 of the cut-off:
  second-person pronouns, that-clauses after verbs, to-infinitives, object that-relatives, postnominal past
  participles).
- It would change none in Anthropic vs student reports, and two in press releases vs students.
- Decision: keep the printed formula. It is what the chapter states, and it does not let the far larger corpus set
  the SD. Report the weighted version as a sensitivity check and note the discrepancy in a footnote. Both versions
  are in `all_features.csv`.

**2.4 Added in this study** (the chapter reports d only):
- 95% intervals, cluster-robust with the research teams as clusters for the Anthropic corpora (clubSandwich CR2;
  check E, since 2026-12-02; a team bootstrap before that)
- Cliff's delta
- the number of key features expected by chance
- a second tagger
- cut-off and word-sense sensitivity checks
- Biber's (1988) dimensions (`multidimensional-analysis.md`)
- leave-one-team-out and team-jackknife checks, and chance counts that allow for team clustering
  (`team_robustness.txt`, `key_features.txt`)
- a split-half check of every theme feature (`split_half.txt`)
- topic-matched and uncleaned press-release checks (`spr_variant_checks.txt`)

## 3. Results: the replication

**Key features.** Across the chapter's 22 key features: r = 0.95 and all 22 in the same direction, but r measures
direction and rank order, not size.
- **14 of 22 reach the cut-off (|d| > 0.5); 8 fall short** with either d formula: common nouns (+0.03; chapter
  +0.62), present tense (-0.14; -0.72), type-token ratio (+0.23; +0.53), linking adverbials (-0.49; -0.93), place
  nouns (-0.45; -0.76), definite article (-0.43; -0.61), other subordinators (-0.42; -0.65), predicative adjectives
  (-0.38; -0.58).
- 19 of 22 are above 0.3.
- The chapter's value lies inside our 95% interval for 8 of 22, so effects are generally smaller here.
- Common nouns, present tense and the type-token ratio are the clear failures (below 0.3). The other five go in the
  right direction but are weaker.
- *Changed 2026-12-02:* lexical diversity is now MAT's TTR, not the length-independent MATTR (now a check, not
  tagger output). With MATTR the figures were 15 of 22, r = 0.96, 20 above 0.3 and 9 inside the interval.
- Themes that use a non-replicating feature (present tense in theme 6, linking adverbials in the framing statement
  that replaced theme 7, *the* in
  theme 5) say so in `themes.md`.

**Descriptive figures** (per 1,000 words unless stated; `chapter_checks.txt`):

| Figure | Chapter: press releases | This study: press releases | Chapter: students | This study: students |
|---|---|---|---|---|
| Word length (letters) | 5.41 | 5.40 | 5.19 | 5.19 |
| Necessity + prediction modals | 3.09 | 2.72 | 8.30 | 8.01 |
| Short passives | 8.91 | 9.72 | 14.10 | 13.87 |
| Long (by-) passives | 1.95 | 1.25 | 1.99 | 1.50 |
| Postnominal passives | 3.87 | 3.54 | 3.43 | 2.68 |
| All passives | 14.70 | 14.51 | 19.50 | 18.05 |
| Texts containing *new* | 71% | 73% | - | 63% |

- Most passive verbs: press releases *be published* (chapter) / *be used*, then *be published* (here); students
  *be used* in both.

**The chapter's interpretive cautions apply here too.** The chapter notes that its word-length and TTR differences
are "practically small, representing mere percentage point differences" despite medium-to-large d. The same caution
applies to this study's word-length result for Anthropic against press releases (5.11 against 5.40 letters, d
-1.04). The chapter also reads place nouns as topic-driven ("writing prompt"), as this study does.

## 4. For the discussion

**4.1 Limitations the chapter states, which this study addresses.**

| The chapter's limitation | How this study addresses it |
|---|---|
| "we studied a broad sample of press releases and a broad - but unrelated - sample of student-produced science writing. In doing so, we are not able to make claims about how specific content is changed" | 20 articles are compared with their own research papers (paired analysis). Topic is also held constant in a second way: Anthropic against 460 press releases about AI from the same source and years. Of the 22 features checked (theme features plus quantifiers) that are key against the main sample, 20 stay key; only lexical diversity and the activity-verb share fall below the cut-off (`spr_variant_checks.txt`, section B) |
| "differences in the formal characteristics of the corpora (i.e., number and length of texts) likely shape our results" | type-token ratio compared over texts of 400+ words only, with length-independent lexical diversity as a check; interval estimates; tests on texts of equal length (validation) |
| "we did not assess effectiveness in this study" | partly: an exploratory test of Hacker News engagement (`engagement_check.txt`). Dimension 1 shows no detectable relation once team, date and length are controlled (rho +0.17 [-0.02, +0.36]; controlled beta +0.03 [-0.15, +0.20]). Neither do the seven themes or the measurable traces of genre moves (links, paragraph and sentence length, citations, imperatives; all q >= 0.89; `engagement_themes.txt`). Engagement differs mainly by team, i.e. topic |
| "we are unable to confidently determine authorial intent" | not addressed (also textual only) |

**4.3 Limitations of this comparison itself.**
- **Time.** The press releases are from 2021-22 and the student reports from 2009, against articles from 2025-26.
  DeepMind and OpenAI (same year) show that the involved style (themes 2 and 3) is not simply the period: Anthropic
  is more involved than both (Dimension 1 +1.49 and +0.78). But neither is a press-release corpus, so part of the
  size of Anthropic's gap to the press releases may be change over time. No
  2025-26 press-release sample could be collected (EurekAlert! blocks automated access; the dataset ends in 2023).
- **Census.** The 110 articles are all of the year's team-attributed research articles. The intervals describe how
  far a result depends on the particular articles, not sampling from a larger population.
- **Seven of the chapter's features do not reach the cut-off here** (section 3), so comparisons on those features
  rest on a weaker baseline.

**4.2 Where Anthropic sits on the features behind the chapter's six recommendations.** The recommendations are for
"teachers and practitioners wanting to emulate the language of popularized science press releases", and the chapter
makes "no claims as to whether using these features will improve the effectiveness" of such texts. Anthropic's
articles are not press releases. So this table describes how press-release-like Anthropic is on each set of features;
it is not a scorecard of good practice. Positive d = more frequent in Anthropic than in press releases.

| Recommendation | Anthropic, on these features | Evidence |
|---|---|---|
| (1) "Tell stories with active voice" | **Like press releases, and more so** | all passives -0.82\* vs press releases, -1.52\* vs students (MFTE -0.79\* / -1.50\*) |
| (2) "Include others' words by using quotations and communication verbs" | **Unlike press releases** | 2.6% of words quoted, against 22%. Communication verbs equal overall (-0.09), fewer without *write/ask* (-0.52); in a coded sample, 78% of the press releases' report others' words, against 4% of Anthropic's |
| (3) "Avoid technical jargon" (in the chapter: nontechnical nouns in noun-heavy prose) | **Beyond press releases in one sense** | fewer nouns (-1.26\*) and more verbs (finite verbs +1.06\*) than press releases. By reading, technical terms remain as noun compounds |
| (4) "Use adjectives of time to highlight the importance of research" | **Less than press releases** | time adjectives -0.47 vs press releases. *New* still appears in 91% of articles, because they are longer |
| (5) "Minimize expressions of authorial stance" | **Unlike press releases** | more prediction modals (+0.80\*; length-sensitive: +0.47 at equal length) and negation (+0.63~) than press releases. Fewer necessity modals than students (-0.81\*). In a coded sample (second-coded by the author; final codes under will codebook 2.2), 42% [31-54%] of Anthropic's prediction modals express the writer's stance, against 48% [34-63%] in press releases, where 44% are quotations; per 1,000 words Anthropic has about 1.6 times the press releases' stance uses [1.1-2.4] |
| (6) "Report facts rather than make arguments" | **Like press releases** | linking adverbials at the press-release level (+0.00), fewer than students (-0.59~) |

**Reading:** Anthropic is like press releases (or more so) on the features behind the recommendations about voice
and argument, and beyond them on unpacking noun phrases. It is unlike them on the three most specific to press
releases as news: quoting others, marking timeliness and withholding stance. This is consistent with an organisation reporting its own research in its own
voice (theme 1) rather than relaying others' research as news.
