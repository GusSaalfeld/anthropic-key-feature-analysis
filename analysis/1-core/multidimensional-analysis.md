# Multidimensional analysis (Biber 1988), with both taggers

**What this is.** Every text is scored on Biber's (1988) six dimensions of register variation. MAT 1.3.3 computes
the scores (`dimensions.R`). The dimensions are recomputed with MFTE 1.6.0.2's counts, as a check that no result
depends on the tagger (`dimensions_two_taggers.R`). Results: `dimensions.txt` and `dimensions_two_taggers.txt`.
95% intervals are cluster-robust (CR2, the research teams as clusters; check E), as everywhere since 2026-12-02;
intervals for an article against its own paper are a bootstrap over the 20 pairs.

**How both taggers are used.**
- MAT scores a dimension as a sum of z-scores. Each feature's rate is standardised against Biber's 1988 mean and
  SD, then added or subtracted according to how the feature loads on the dimension. MAT keeps only features with
  a Biber mean above 1.
- Both parts were recovered exactly from MAT's own output, so nothing is assumed:
  - Regressing each dimension score on the z-scores gives weights of exactly +1, -1 or 0 (residual 0.000).
  - Regressing each z-score on its rate gives Biber's mean and SD.
- MFTE's rates are standardised against the same norms. A feature pairing is used only if the two taggers' rates
  correlate at r >= 0.70 over all 3,391 texts (3,329 before OpenAI was added on 2026-12-01; no pairing changed).
  - 29 pairings pass (r = 0.73-1.00). MFTE's TTR (r = 0.75) is no longer paired, since 2026-12-02: MFTE tagged long
    texts in parts, so its TTR is not the first 400 words of the text. MAT's TTR is used in every version.
  - Five fail and stay MAT-only: *because*, discourse particles, indefinite pronouns, place adverbials and stranded
    prepositions.
- Each dimension then gets three versions:
  - **shared features, MAT vs MFTE:** the same features from each tagger, so any difference is the tagger alone.
  - **combined:** MFTE's count wherever MFTE has the feature, MAT's for the rest. This is "both tags" in one score.
  - **MAT:** the published score.

| Dimension | Features | MFTE has | Usable as a tagger check? |
|---|---|---|---|
| 1. Involved vs informational | 24 | 16 | yes |
| 2. Narrative | 6 | 3 | partly - public verbs, participle clauses and synthetic negation are MAT-only |
| 3. Explicit reference | 7 | 3 | partly - phrasal coordination and *wh*-relatives are MAT-only |
| 4. Overt persuasion | 6 | 4 | yes |
| 5. Abstract information | 4 | 1 | no (passives only) |
| 6. On-line elaboration | 2 | 1 | no (demonstratives only) |

## Mean scores (MAT)

| Dimension | Anthropic | SPR | MICUSP | Papers | DeepMind | OpenAI | Anthropic 2024-25 |
|---|---|---|---|---|---|---|---|
| 1. Involved vs informational | **-9.1** | -17.0 | -14.1 | -17.2 | -16.6 | -12.9 | -10.8 |
| 2. Narrative | -2.0 | -1.8 | -3.3 | -2.8 | -1.3 | -2.8 | -3.1 |
| 3. Explicit reference | **+2.6** | +6.3 | +6.6 | +4.3 | +5.0 | +4.4 | +4.0 |
| 4. Overt persuasion | -0.4 | -2.5 | +0.4 | -3.7 | +0.1 | -0.7 | +0.1 |
| 5. Abstract information | +2.0 | +2.6 | +4.7 | +3.6 | +0.2 | +1.4 | +2.7 |
| 6. On-line elaboration | +0.2 | +0.2 | +0.2 | -0.4 | -0.7 | +0.1 | +0.5 |

Closest text type (Biber 1989; MAT):

| Corpus | Closest text types |
|---|---|
| Anthropic | 67% general narrative exposition |
| Press releases | 65% learned exposition |
| Papers | 65% learned exposition |
| DeepMind | 67% learned exposition |
| OpenAI | 44% learned exposition, 40% general narrative exposition |
| Student reports | 50% scientific exposition |
| Anthropic 2024-25 | 38% general narrative exposition |

## Comparisons, both taggers

d = Cohen's d, positive = higher in Anthropic. The two "shared features" columns use the same features from each
tagger.

| Dim. | Comparison | MAT d [95% CI] | Shared: MAT | Shared: MFTE | Combined [95% CI] |
|---|---|---|---|---|---|
| 1 | vs SPR | +1.45 [+1.07, +1.83] | +1.44 | +1.39 | +1.41 [+1.04, +1.78] |
| 1 | vs students | +0.95 [+0.57, +1.33] | +0.95 | +0.91 | +0.92 [+0.56, +1.28] |
| 1 | vs DeepMind | +1.49 [+1.06, +1.93] | +1.51 | +1.52 | +1.48 [+1.06, +1.90] |
| 1 | vs OpenAI | +0.78 [+0.36, +1.19] | +0.81 | +0.95 | +0.90 [+0.49, +1.30] |
| 1 | vs papers | +1.73 [+1.20, +2.27] | +1.73 | +1.58 | +1.62 [+1.10, +2.14] |
| 1 | vs 2024-25 | +0.35 [-0.28, +0.98] | +0.30 | +0.36 | +0.40 [-0.21, +1.01] |
| 2 | vs SPR | -0.14 [-0.53, +0.24] | -0.27 | -0.09 | -0.06 [-0.46, +0.33] |
| 2 | vs students | +0.80 [+0.39, +1.21] | -0.01 | +0.17 | +0.90 [+0.48, +1.32] |
| 2 | vs OpenAI | +0.47 [+0.02, +0.93] | +0.44 | +0.47 | +0.50 [+0.04, +0.96] |
| 2 | vs 2024-25 | +0.73 [+0.14, +1.32] | +0.69 | +0.65 | +0.72 [+0.14, +1.31] |
| 3 | vs SPR | -1.34 [-1.66, -1.01] | -0.60 | -0.42 | -1.24 [-1.53, -0.96] |
| 3 | vs students | -1.73 [-2.12, -1.35] | -1.16 | -0.89 | -1.57 [-1.92, -1.21] |
| 3 | vs DeepMind | -0.90 [-1.36, -0.44] | -0.45 | -0.24 | -0.82 [-1.26, -0.38] |
| 3 | vs OpenAI | -0.90 [-1.35, -0.44] | -0.90 | -0.92 | -0.91 [-1.34, -0.48] |
| 3 | vs 2024-25 | -0.69 [-1.43, +0.05] | -0.84 | -0.96 | -0.73 [-1.46, +0.00] |
| 4 | vs SPR | +0.82 [+0.45, +1.19] | +0.54 | +0.66 | +0.86 [+0.46, +1.27] |
| 4 | vs students | -0.28 [-0.62, +0.06] | -0.69 | -0.47 | -0.16 [-0.52, +0.21] |
| 4 | vs papers | +1.51 [+0.96, +2.06] | +1.28 | +1.54 | +1.65 [+1.08, +2.21] |
| 5 | vs SPR | -0.24 [-0.56, +0.09] | -0.76 | -0.80 | -0.26 [-0.58, +0.06] |
| 5 | vs students | -1.16 [-1.52, -0.80] | -1.44 | -1.51 | -1.20 [-1.55, -0.85] |
| 5 | vs DeepMind | +0.84 [+0.39, +1.28] | +0.53 | +0.56 | +0.85 [+0.41, +1.29] |
| 6 | vs DeepMind | +0.82 [+0.38, +1.27] | +0.45 | +0.47 | +0.82 [+0.36, +1.27] |

Each article against its own paper (MAT, 20 pairs):

| Dimension | d | Pairs where the article is higher |
|---|---|---|
| 1 | +1.66 | 20/20 |
| 2 | +0.99 | 16/20 |
| 3 | -1.26 | 1/20 |
| 4 | +2.07 | 19/20 |
| 5 | -0.58 | 4/20 |
| 6 | +0.69 | 18/20 |

## Findings

**1. Involved vs informational: the articles are the most involved texts of all seven corpora.**
- **Scores:** -9.1, against -13 to -17 elsewhere. That is +1.45 against press releases and +0.95 against students.
  The article is above its own paper in 20 of 20 pairs, and above both peer labs: DeepMind (+1.49) and OpenAI
  (+0.78 [+0.36, +1.19]; +0.90 with MFTE's counts). So it is distinct from both peer labs. OpenAI (-12.9) is itself
  more involved than press releases (+0.78 against them) and lies between DeepMind and Anthropic.
- **Against OpenAI** (+3.9 points): longer words (+0.9 | +0.8), more attributive adjectives (+0.7 | +0.8), less
  *it* (+0.7 | +0.7) and *be* as main verb (+0.4 | +0.5) in OpenAI's posts; OpenAI has more clausal *and* (-0.3).
- **Tagger check:** this is the most robust finding. On the 15 shared features the two taggers give +1.44 vs +1.39
  (SPR) and +0.95 vs +0.91 (students). The combined score is +1.41 [+1.04, +1.78] and +0.92 [+0.56, +1.28].
- **What drives it** (contributions to the mean difference, MAT | MFTE):
  - Against press releases (+8.0): fewer nouns (+1.2 | +1.3), attributive adjectives (+0.8 | +0.9) and
    prepositions (+0.8 | +0.5), and shorter words (+0.7 | +0.7). More *it* (+0.9 | +0.9), clausal *and* (+0.8,
    MAT), first person (+0.6 | +0.6) and negation (+0.3 | +0.4). Higher lexical diversity (MAT's TTR) pulls the
    other way (-0.5).
  - Against students (+5.0): mostly the involved side - *it*, first person, clausal *and*, private verbs,
    contractions - plus fewer prepositions. MAT's emphatics add +0.7 (MFTE +0.3); that is mostly *more* and *most*,
    so it should not be read as emphasis.
- **Supports:** themes 1, 2 and 3 together. Dimension 1 is the established, co-occurrence-based basis for treating
  involvement (theme 2) and less nominal wording (theme 3) as one register shift.
- **Caution:** the move from 2024-25 is small and uncertain (+0.35, interval crosses zero).

**2. Narrative: Anthropic narrates as much as press releases, and more than students, but not through past tense.**
- **Scores:** about equal to press releases (-0.14), above students (+0.80), above its own papers (+0.99; 16/20)
  and up since 2024-25 (+0.73).
- **Tagger check:** both taggers agree on the shared features (past tense, third person, perfect aspect). Those
  features show no difference from students (-0.01 | +0.17).
- **What drives it:** the gap with students comes from MAT-only features - present-participle clauses (+0.7) and
  public verbs (+0.4). DeepMind is more narrative only because of participle clauses (-1.8).
- **Supports:** the decision to drop "narrating the research" as a theme. Past tense, the core of narration, is at
  the press-release level.

**3. Explicit reference: the lowest score of any corpus.**
- **Scores:** +2.6, against +4.0 to +6.6. That is -1.34 against press releases and -1.73 against students; also
  below its own paper (1/20), DeepMind (-0.90) and OpenAI (-0.90; there driven by phrasal coordination, -1.1, and
  nominalisations, -0.8 | -0.8).
- **What drives it:** mostly less phrasal coordination (-2.0 of -3.7 against press releases; MAT only), then fewer
  nominalisations (MAT -0.7 | MFTE -0.5 against students) and more adverbs.
- **Tagger check:** both taggers agree in direction on their 3 shared features. MFTE lacks phrasal coordination and
  *wh*-relatives, so it cannot check the main driver.
- **Supports:** theme 3: noun phrases are not packed with coordinated and nominalised material.
- **Caution:** MAT's manual warns that its Dimension 3 scores are less reliable than the others.

**4. Overt persuasion: between the registers, and well above the papers.**
- **Scores:** above press releases (+0.82), at the students' level (-0.28, interval crosses zero), far above its
  own paper (+2.07; 19/20).
- **Tagger check:** holds on the shared features (+0.54 | +0.66) and combined (+0.86 [+0.46, +1.27]).
- **What drives it:** against press releases, prediction modals (+0.6 | +0.5), to-infinitives (+0.6; MAT),
  suasive verbs (+0.5; MAT) and conditionals (+0.3 | +0.4). Against students, fewer necessity modals
  (-0.7 | -0.6).
- **Supports:** theme 6 - more stance than press releases, but *will/would* rather than *should/must*.

**5. Abstract information: much lower than students, like press releases.**
- **Scores:** -1.16 against students, -0.24 against press releases, below its own paper (-0.58; 4/20), above
  DeepMind (+0.84), no different from OpenAI (+0.27).
- **What drives it:** against students, fewer agentless passives (-1.2 | -1.3) and linking adverbials (-1.0; MAT).
- **Tagger check:** only passives can be checked with MFTE, and they agree.
- **Supports:** themes 5 and 7.

**6. On-line elaboration: no difference** from press releases or students (both about 0). Higher than DeepMind
(+0.82) and than its own paper (+0.69); no different from OpenAI (+0.15). Not used for any theme.

**Against OpenAI overall** (added 2026-12-01): only Dimensions 1 and 3 are key (+0.78, -0.90). Dimensions 2, 4, 5
and 6 are not (+0.47, +0.11, +0.27, +0.15); Dimension 2's interval only just excludes zero (+0.47 [+0.02, +0.93]),
so Anthropic may narrate slightly more than OpenAI, but not by a key margin. The Dimension 5 and 6 differences from DeepMind are therefore DeepMind's,
not Anthropic's.

## What the multidimensional analysis adds to the key features

- It puts several themes on Biber's co-occurrence-based dimensions rather than on grouping by reading:
  - themes 1-3 on Dimension 1
  - theme 6 on Dimension 4
  - themes 5 and 7 on Dimension 5
  - theme 3 also on Dimension 3
- It gives one register-level summary: the articles are **general narrative exposition**. Press releases, the
  papers and DeepMind are learned exposition, OpenAI is split between the two, and student reports are scientific
  exposition. That is the clearest
  single statement of how far the articles sit from the other science registers.
- Both taggers agree wherever both can measure a dimension (Dimensions 1 and 4 fully, 2 and 3 on their shared
  features). No dimension result depends on MAT's tagging alone, except the parts built from MAT-only features:
  - phrasal coordination (Dimension 3)
  - public verbs and participle clauses (Dimension 2)
  - linking adverbials (Dimension 5)

## Limits

- **Text length:** MAT's Dimension 1 includes its length-dependent TTR. Short press releases get a lower TTR, which
  makes them look slightly more involved. This understates the gap with Anthropic; it does not inflate it.
- **Coverage:** Dimensions 5 and 6 cannot be checked with MFTE, so they rest on MAT alone.
- **Norms:** the dimensions are Biber's 1988 ones, derived from 1980s general English, not from these corpora. They
  describe these texts against that reference frame; they are not a new factor analysis of science communication.
