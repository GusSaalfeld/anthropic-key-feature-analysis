# Validation of the key feature analysis

Each assumption the analysis rests on, in the order the analysis depends on it: the test, the result, and
what changed. The numbers come from `validation.py` (report: `validation_report.txt`, CSVs alongside) and
from the checks run during the study (documented in `corpus/README.txt`). Effect sizes are Cohen's d
(positive = more frequent in the first-named corpus); "key" means |d| > 0.5, as in Batchelor & Smith (2026).

## 1. The corpus is the population it claims to be

**Assumption:** the 110 texts are all of Anthropic's team-attributed research articles from 27 Nov 2025 to
27 Nov 2026.
**Test:** every /research/ URL in anthropic.com's sitemap not already in the corpus was downloaded and dated.
**Result:** 2 articles from the study year are missing, and both carry no team label ("How scientists use
Claude to accelerate research", 15 Jan 2026; "Claude discovers a novel enzyme system", 23 Sep 2026). Under
the corpus rule (unattributed articles go to *misc*, which is excluded) they would not enter the analysis.
**Verdict:** holds. State the team-attribution rule in the methods. The sitemap itself is incomplete (it missed
4 Frontier Red Team articles found earlier from team pages), so completeness rests on both sources.
**Consequence for the statistics:** the 110 articles are a census of the year, not a sample. The intervals
therefore do not estimate uncertainty about other articles of that year. They describe how far each result
depends on the particular articles written: what Anthropic's writing process could have produced in a comparable
year. Say so in the methods.

## 2. Extraction keeps the authors' prose, and only that

**Tests:** line-by-line comparison with Trafilatura 2.4.0 (`compare_trafilatura.py`); share of words inside
quotation marks and block quotes; hand audits of every corpus; GROBID for PDF papers.
**Result:** about 90% agreement with Trafilatura, and the differences are explained (Trafilatura drops captions
and some body paragraphs and keeps code and transcripts). Quotations are 2.6% of Anthropic's words (22% in
press releases), so the involved style is the authors' own.
**Verdict:** holds.

## 3. "Anthropic research article" is one text variety

**Test:** share of each headline feature's variation that lies between the 7 teams (eta squared).
**Result:** low for first person (0.15), contractions (0.21), adverbs (0.22), passives (0.06), word length
(0.05), prediction modals (0.03); higher for nouns (0.40) and prepositions (0.38), where Economics is the most
noun-heavy, informational team (data reports). Every team differs from the press releases in the same
direction on the headline features.
**Verdict:** mostly holds. Mention Economics as a sub-type.

## 4. The comparison corpora are valid stand-ins

**Tests:** replication of the chapter's 22 features; near-duplicate check of the press releases.
**Result:**
- Replication r = 0.95 with MAT's TTR (since 2026-12-02; 0.96 with MATTR, and 0.95 before 2026-11-29, when
  communication verbs, place nouns and time adjectives moved from this study's word lists to MFTE's published Biber
  2006 lists). All 22 features go in the same direction.
- **14 of 22 reach the cut-off; 8 fall short** (15 and 7 with MATTR as the lexical-diversity measure). The 8 stay
  below 0.5 with either d formula:

  | Feature | Chapter | Here |
  |---|---|---|
  | common nouns | +0.62 | +0.03 |
  | present tense | -0.72 | -0.14 |
  | type-token ratio (MAT's TTR) | +0.53 | +0.23 |
  | linking adverbials | -0.93 | -0.49 |
  | place nouns | -0.76 | -0.45 |
  | definite article | -0.61 | -0.43 |
  | other subordinators | -0.65 | -0.42 |
  | predicative adjectives | -0.58 | -0.38 |

  - The chapter's value lies inside this study's 95% interval for 8 of 22. r measures direction and rank order,
    not size.
  - Common nouns and present tense are the clear failures: near zero here. MFTE reproduces both, and leaving the
    press releases uncleaned does not change them (`spr_variant_checks.txt`). The type-token ratio also falls
    below 0.3; the chapter's own TTR measure could not be identified (section 7).
  - The other five are the right direction but smaller.
  - Where a theme uses one of the seven, the replication gap matters most when the measurement may differ from
    the Biber Tagger's: present tense (theme 6) and linking adverbials (theme 7). *The* (theme 5) is an exact
    word count, so Anthropic's own d for it stands.
- No near-duplicate press releases (0 pairs sharing half their text). MICUSP is student writing and a weak stand-in for expert writing (the 20 paired
research papers differ from it sharply), which is why the papers were added.
**Verdict:** holds, with the stated caveats (time gap; MICUSP without references and tables).

## 5. Rates are comparable across corpora

**Test:** MAT normalises per 100 "Tokens"; are those words, or words plus punctuation?
**Result:** Tokens / words = 0.96-0.99 in every corpus: punctuation is not counted, so punctuation density
cannot bias the rates.
**Verdict:** holds.

## 6. The tagger counts what the features claim

**Tests:** (a) every headline feature recounted with an independent tagger (NLTK's averaged perceptron, not
the Stanford tagger MAT uses); (b) known lexical traps; (c) reading examples of every key feature (earlier).
**Result:**
- (a) MAT and NLTK agree closely: r = 0.97-0.99 across features, the same direction for 12-13 of 13, the same
  key/not-key call for 12-13 of 13 in every comparison. First person, *it*, contractions, modals, conditionals,
  past tense and passives match to within 0.05. Magnitudes of nouns, adverbs and prepositions depend on the
  tagger (MAT's adverbs include *how/when/where*), so treat their exact d values as tagger-specific.
- (b) MAT counts every "US" (the country) as first-person *us*: 2.2% of Anthropic's first person, 4.7% of
  MICUSP's. "%" is tagged as a noun (1.4% of Anthropic's nouns). Removing these changes no d by more than 0.05.
- (c) "write" (code), "across" (non-spatial), "AI" (proper noun) and "environment" (software) carry technical
  senses in Anthropic's texts (`review_sensitivity.txt`).
**Verdict:** holds as far as tested. The headline findings are reproduced by two independent taggers (NLTK here;
MFTE in `mfte_report.txt`; before 2026-12-02 in `scripts/mfte/`), which rules out MAT-specific errors for those features. It cannot rule
out errors that all open taggers share.
**Found 2026-11-30:** MAT converts British spellings to American before tagging (*grey* -> *gray*), and drops tokens
that contain underscores (code names such as `label_colors()`). This affects 17 of the 110 articles, a few tokens
each, mostly in Frontier Red Team articles. The effect on any rate is negligible, but it is worth a footnote.

## 7. Text length does not drive the results

**Test:** every text recounted in one random 400-word window, so all corpora have equal-length units
(press releases median 599 words, articles 2,678, papers 7,681).
**Result:** same direction for 17-19 of 19 headline features (r = 0.93-0.99 between full-text and window d),
but effects shrink by 0.13-0.28 on average, and several medium effects fall below 0.5 (for example Anthropic
vs press releases: prediction modals 0.79 -> 0.47, conditionals 0.50 -> 0.30). Large effects survive: first
person 1.73 -> 1.30, adverbs 1.18 -> 0.93, nouns -1.33 -> -1.13, prepositions -1.33 -> -1.02. (Shorter windows
add sampling noise, so window d values are a conservative lower bound.)
**Problem found - type-token ratio:** MAT's TTR counts the types in a text's first 400 tokens, so any text
shorter than 400 tokens scores low purely from its length. 11% of the press releases are that short (they
average 189 against 210). This deflated the press releases' TTR.
**Verdict:** direction robust; medium effects (0.5-0.7) are length-sensitive. **Changed:** MAT's TTR is now
compared over texts of 400+ tokens only, and the chapter's type-token ratio is matched with a length-independent
measure fixed in advance: the moving-average type-token ratio over a 400-word window (MATTR; Covington & McFall
2010), with MATTR over 100 words and MTLD (McCarthy & Jarvis 2010) as checks. With it the chapter's result
replicates (press releases vs student reports d +0.66, chapter +0.53; checks +1.00 and +0.92). Anthropic is
slightly more varied than press releases (+0.53, borderline; all three measures +0.53 to +0.57) and clearly more
varied than student reports (+1.18, robust), while using shorter words - so it splits the chapter's
"information density" theme.
**Changed again 2026-12-02 (the author's decision):** MATTR is computed from the text, not by a tagger, so the
lexical-diversity feature is now MAT's own TTR, compared over texts of 400+ tokens (12% of press releases are
shorter and are left out of this feature). MATTR400, MATTR100 and MTLD are kept as a check, labelled as not tagger
output. With MAT's TTR the chapter's result does not replicate (+0.23). Anthropic is more varied than press releases
(+0.57, weak: L, T, J, H) and than student reports (+0.71, not robust); every measure points the same way.

## 8. Cohen's d fits these distributions

**Test:** zero-inflation per feature; Cliff's delta (non-parametric), d on log rates, and 5%-winsorised d for
every key feature.
**Result:** Cliff's delta reaches "medium" (>= 0.33) for 20 of 24 key features against press releases, 23 of
26 against student reports, 22 of 29 against the papers; d on log rates keeps 24/24, 26/26 and 27/29.
Contractions are zero-inflated in student reports and papers but have very large deltas (+0.89, +0.93). The
weak ones are listed in `T5_robust_effect_sizes.csv`.
**Verdict:** holds for every headline feature. **Changed:** Cliff's delta is now reported for every key feature,
and features where it is below 0.33 are marked "(weak)".

## 9. Texts are independent observations

**Test:** cluster bootstrap (resample Anthropic's 7 teams, then articles within them) against the plain
bootstrap.
**Result:** intervals widen (first person vs press releases: plain [+1.54, +1.97], clustered [+1.40, +2.25]).
Headline features stay clearly key against press releases; against student reports, *it*, prepositions and
word length become borderline, and nouns are not significant.
**Verdict:** the plain bootstrap overstated precision. **Changed:** intervals for Anthropic corpora are now
cluster-bootstrapped by team.
**Added 2026-11-30 (`team_robustness.txt`):** with only 7 teams, a cluster bootstrap's intervals are approximate,
and often too narrow (Cameron, Gelbach & Miller 2008). Two further checks were run:
- **Leave one team out:** every key feature with |d| of 0.60 or more stays key, in the same direction,
  whichever team is left out. Against press releases, 27 of 32 key features hold; against student reports, 32 of
  37 (35 and 40 key features before 2026-12-02, when the three lexical-diversity measures computed from the text
  stopped counting as features). The ones that depend on a single team are all borderline (|d| 0.51-0.59): lexical
  diversity (the
  engineering and science teams), present tense (economics, interpretability), emphatics (economics), and nouns
  against student reports.
- **Team jackknife interval:** wider than the bootstrap. 14 of 32 (press releases) and 14 of 37 (student
  reports) lie wholly beyond 0.5 (14 of 35 and 17 of 40 before 2026-12-02: the three dropped measures were all
  wholly beyond 0.5 against students). Nouns against student reports cross zero.
- Report the intervals as approximate, and name the features that depend on one team.
- *Changed 2026-12-02 (check E, rule approved before the results):* the main intervals for comparisons with an
  Anthropic corpus are now cluster-robust intervals from `clubSandwich` (CR2 correction and Satterthwaite degrees of
  freedom, designed for few clusters); the team bootstrap is a sensitivity check. Robust features against press
  releases 19 -> 15 (contractions, *it*, pro-verb *do*, *the*), against student reports 14 -> 12 (*by*-passives, omitted *that* and
  stranded prepositions lose `*`, public verbs gains it). No key status or direction changes (`check_E.txt`).
- *Changed 2026-12-02:* results are no longer rounded between steps. Rounding had decided 11 boundary cases wrongly
  (e.g. present tense against DeepMind, exact d +0.505, had been treated as not key); a test now fails if any key
  or robust decision does not match the exact values.
- *Added 2026-12-01 (review point 4):* the theme tables show both: `*` (bootstrap) and a J flag where the
  jackknife interval is not wholly beyond 0.5. Four theme features marked `*` against press releases carry J:
  contractions [+0.48, +1.51], *it* [+0.48, +1.78], proper nouns [-1.24, -0.48] and *the* [-1.20, -0.43]. No
  direction changes.

## 10. Key features are not chance findings

**Test:** expected number of |d| > 0.5 by chance, given each comparison's sample sizes (76 features).
**Result:** effectively 0 for every comparison with Anthropic, the press releases and the student reports;
about 3 for comparisons with the 20 papers and about 0.3 with the 48 DeepMind posts.
**Verdict:** holds; papers comparisons need their intervals. **Changed:** each comparison in
`key_features.txt` now states its chance count.
**Revised 2026-11-30:** the first count assumed independent articles. Articles from one team resemble each other,
so each Anthropic corpus now counts as smaller (its effective size, reduced per feature by how similar articles
within a team are). With that, the chance counts are:

| Comparison | By chance | Key features found |
|---|---|---|
| Anthropic vs press releases | 0.5 | 32 |
| Anthropic vs student reports | 0.8 | 37 |
| Anthropic vs DeepMind | 1.8 | 38 |
| Anthropic vs OpenAI (added 2026-12-01) | 1.4 | 22 |
| Anthropic vs papers | 5.3 | 44 |
| Anthropic vs its 2024-25 articles | 4.0 | 12 |

(76 tagger features since 2026-12-02. Before, the three lexical-diversity measures computed from the text counted
too: 0.6 / 35, 0.9 / 40, 2.0 / 40, 1.5 / 22, 5.6 / 47, 4.2 / 12.)

- The year-to-year comparison is the one where chance matters: about a third of its key features could be chance.
- Overlapping or correlated features do not change the expected count, only its spread.
- `key_features.txt` also counts constructs once (three noun counts and two passive counts each count as one): 29
  constructs against press releases, 35 against student reports.

## 10b. The themes do not depend on which articles are included

**Test (`split_half.txt`):** each theme feature in two halves of the articles, against press releases and
student reports separately: 1,000 random halves (balanced by team), and the first 55 against the last 55 by date.
*Revised 2026-12-01 (review point 5):* re-measuring features chosen in all 110 articles cannot show whether they
were fitted to this sample, so a second test was added: **select the key features in one half, test them in the
other.**
**Result:**
- **Select in one half, test in the other:** of the features key in half A, 87% (against press releases) and 90%
  (against student reports) are key again, in the same direction, in half B (76 tagger features; 85% and 91% over 79
  before 2026-12-02). The key features are not fitted to this particular sample. (For theme features alone the
  rates are 97% and 93%, but the themes were chosen from all 110
  articles, so those rates are not independent of the selection; corrected after the second review.)
- **Re-measured in halves:** 46 of 55 key theme feature-comparisons are key in both halves in at least 80% of
  random splits; 48 in both date halves.
- Themes 1, 2, 3 and 5 are almost entirely stable.
- Near the cut-off (key in both halves in under 80% of splits; flag H). Each half has 55 articles, so a feature with
  d near 0.5-0.6 often misses the cut-off in one half by chance; every H feature has |d| of 0.60 or less:
  - lexical diversity against press releases (52% with MAT's TTR; 23% with MATTR);
  - nouns against student reports (23%);
  - indefinite pronouns against student reports (19%);
  - concessives (42%);
  - present tense (43%);
  - demonstrative pronouns (70%);
  - *be* (76%);
  - linking adverbials (79%).
- By date, contractions fall (+1.23 -> +0.78 against press releases) and word length shortens further (-0.82 ->
  -1.29). The two date halves differ in team mix (Science 6 vs 14 articles, Engineering 10 vs 4, Interpretability
  4 vs 1), so these shifts mix time and team and are **not** change over the year.
**Verdict:** the core of themes 1-3 and 5 is stable. Theme 4's lexical diversity, theme 6's present tense and
theme 7's concessives and linking adverbials (theme 7 is now a framing statement) rest on borderline effects. The flags are in the theme tables
(`theme-tables.md`, "checks" column).

## 11. The distinctive features belong to Anthropic, not to AI-lab blogs in general

**Test:** peer corpus of 48 Google DeepMind research-area blog posts from the same year.
**Result:**
- First person is **not** distinctive: DeepMind uses it as much (Anthropic vs DeepMind +0.11). It looks like a
  trait of AI-lab research blogs.
- The involved style overall **is** Anthropic's: Dimension 1 -9.1 against DeepMind -16.6 (d +1.49), which is
  the press releases' level (-17.0). Most DeepMind posts are "learned exposition" (67%), like press releases
  and papers; most Anthropic articles are "general narrative exposition" (67%).
- Against DeepMind, Anthropic has more *be* + predicative adjectives, negation, *seem/appear*, *that*-clauses,
  conditionals and past tense; and shorter words and fewer adjectives, nouns, phrasal coordination and
  present-participle clauses.
- Robust to dropping DeepMind's 8 partnership announcements and its same-day series of 6 Co-Scientist posts
  (Dimension 1 d stays between +1.35 and +1.64).
**Verdict:** supports an Anthropic-specific profile, but not for first person.

**Second peer lab (added 2026-12-01; 62 OpenAI research posts from the same year, both taggers;
`peer_lab_checks.txt`, `prespecified-checks.md` B and C).** With two peers, the claim is "distinct from both peer
labs", and sharing is tested directly (each peer against the same reference corpus, with intervals since the
second review).
- Anthropic is much closer to OpenAI than to DeepMind: 22 key features against OpenAI (1.4 expected by chance),
  38 against DeepMind (37 before 2026-12-02: present tense, exact d +0.505, had been rounded to +0.50).
- **Distinct from both:** with both intervals beyond 0.5 (the team jackknife agrees), fewer attributive adjectives,
  lower lexical density and shorter words; by point estimate, also less phrasal coordination, and more *it*,
  pro-verb *do*, indefinite and demonstrative pronouns. Adverbs: Anthropic goes further along a direction both peers
  share. Negation is above both but not key against both; contractions are shared with DeepMind only since
  check E (the cluster-robust interval against DeepMind reaches below 0).
- **Not secure** (corrected after the second review): fewer nouns. OpenAI also has fewer than the press releases,
  the team jackknife against OpenAI crosses zero, and without announcements nouns are shared with OpenAI only.
- **Shared with both:** first person (both peers +1.65 / +1.70 against press releases), imperatives, passives and
  the rest of theme 5, most of theme 7 (now a framing statement); on several of these the peers go further than
  Anthropic. Imperatives and *by*-passives are near the cut-off.
- **Prediction modals** (corrected after the second review): DeepMind's apparent sharing came from its
  announcements. Without the announcements of all three labs, Anthropic is above both peers (+0.65 / +0.41).
- **Dimension 1:** +0.78 [+0.40, +1.35] against OpenAI (+0.90 with MFTE). OpenAI (-12.9) is between Anthropic
  (-9.1) and DeepMind (-16.6). Text types: OpenAI 44% learned exposition, 40% general narrative exposition.
- Dropping announcements from all three labs (Anthropic 6, OpenAI 9, DeepMind 17) changes the category of 8 of 45
  verdicts (`prespecified-checks.md` C). First person and imperatives keep theirs.
**Revised verdict:** the section title overstates it. An Anthropic-specific profile holds for a plainer surface
(fewer attributive adjectives, lower lexical density, shorter words, less phrasal coordination) and a set of
involved features. First person, the absence of scientific style and the non-argumentative features are shared by
AI-lab research writing.
**Author's decisions (2026-12-01):** peer-lab results are reported feature by feature; themes 1 and 5 are presented
as AI-lab research writing; theme 7 becomes a framing sentence (`themes.md`).

## 12. The style is the writers', not a language-model fingerprint

**Test:** the features Reinhart et al. (2025, PNAS) found in instruction-tuned language-model text: more
present-participle clauses, nominalisations and phrasal coordination; fewer agentless passives.
**Result:** Anthropic's articles show the opposite on nominalisations and phrasal coordination, and their
present participles are close to press releases (+0.19). DeepMind's posts show more of these markers (present
participles +1.22 against press releases), but those are also traits of dense descriptive prose.
**Verdict:** no sign of language-model style: Anthropic shows fewer of these markers than the other corpora.
Model-assisted drafting cannot be ruled out, though, and authorship cannot be determined from these features.
This matters doubly here, because the analysis and the coding were done with Claude, Anthropic's model (see
`methods-and-limitations.md`). Between years (section 13) the articles moved *away* from these markers: fewer
nominalisations (d -0.78) and less phrasal coordination (-0.34), present participles unchanged (+0.19).

## 13. The profile is stable, not a one-year pattern

**Test:** the previous year's articles (27 Nov 2024 - 26 Nov 2025; 55 articles, same pipeline, kept in a
separate folder) against the study year; pooled, and within the 6 teams present in both years (Science did
not exist yet, and the team mix differs: Engineering 27% of articles then, 13% now; Economics 4 then, 20 now).
**Result:**
- The core profile already existed: against press releases the earlier year shows first person +2.09,
  contractions +1.25, adverbs +1.11, nouns -1.15, prepositions -1.03, passives -0.75.
- Pooled, no feature changes clearly between the years (12 pass |d| > 0.5, all with intervals crossing the
  cut-off); Dimension 1 moves from -10.8 to -9.1 (d +0.35, interval includes zero).
- Within teams the change is clearer, because the growth of Economics (the most informational team) masked
  it: weighting teams equally, Dimension 1 rises by +0.66 (more involved; up in 5 of 6 teams), Dimension 2 by
  +0.68 (more narrative; 5 of 6), past tense +0.56; word length falls in all 6 teams (-0.73) and
  nominalisations in 4 of 6 (-0.65). First person is stable (-0.21).
- "General narrative exposition" rises from 38% of articles to 67% (67% also without the Science team).
**Verdict:** the involved, first-person voice is an established feature of the articles across both years
(support for a stable register). On top of it there is a moderate shift, within teams, toward more involved,
narrative and plainer prose in 2025-26 - the opposite of a move toward density. Caveats: small teams (4-15
articles in the earlier year), the earlier year's sitemap-based collection may be incomplete, and older pages
may have been edited after publication without a dated notice.

## Not yet tested / open

- Wu & Ren (2024) corporate-blog dimension scores (needs the PDF; the publisher blocks automated download).
- Inter-rater reliability for the genre analysis (not part of this analysis).
- **Inter-rater reliability for every coded sample in this analysis.** All of them were coded by Claude only:
  communication verbs, imperatives, links, and prediction modals and first person (`analysis/4-coding/will-we`). Blind
  sheets for a human second coder exist; until they are coded, report the coded shares as unverified.
- Text preparation (headings, titles, captions): done (`prespecified-checks.md`, A): themes 1, 2, 3 and 5 hold; only borderline features cross the cut-off.
- Second peer lab (OpenAI, 62 posts): done with both taggers (section 11; `prespecified-checks.md`, B and C).
  *Corrected 2026-12-01:* an earlier line here called prediction modals a shared AI-lab trait; tested directly,
  they are not (DeepMind is above the press releases, OpenAI is not).
- The announcement classification (`announcements.csv`) is Claude's alone; the author's check is future work (`future-work.md`).
- Time: the press releases (2021-22) and student reports (2009) are older than the articles (2025-26). DeepMind
  is contemporaneous, but it isn't a press-release corpus, so part of the gap to the press releases may be change
  over time. No 2025-26 press-release sample is available (EurekAlert! blocks automated access; the dataset ends
  in 2023).

## Sources consulted for best practice

- Egbert, J., & Biber, D. (2023). Key feature analysis: a simple, yet powerful method for comparing text
  varieties. *Corpora*, 18(1). doi:10.3366/cor.2023.0275 (abstract only).
- Biber, D. (1990). Methodological issues regarding corpus-based analyses of linguistic variation. *Literary
  and Linguistic Computing*, 5(4), 257-269 (abstract only).
- Liimatta, A. (2024). Text length and short texts: an overview of the problem (full text, Helsinki repository).
- Le Foll, E., & Shakir, M. (2025). The Multi-Feature Tagger of English (MFTE): rationale, description and
  evaluation. *Research in Corpus Linguistics*, 13(2), 63-93 (full text). It confirms MAT reproduces the 1988
  Biber tagger but does not measure MAT's accuracy; no published MAT accuracy figures were found.
- Reinhart, A., et al. (2025). Do LLMs write like humans? Variation in grammatical and rhetorical styles.
  *PNAS*. doi:10.1073/pnas.2422455122 (arXiv full text).
- Larsson, T., Egbert, J., & Biber, D. (2022). On the status of statistical reporting versus linguistic
  description in corpus linguistics. *Corpora*, 17(1) (abstract): supports pairing statistics with text
  examples, as done in `feature_examples.txt`.
