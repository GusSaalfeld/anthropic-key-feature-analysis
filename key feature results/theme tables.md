# Theme tables: both taggers

d = Cohen's d, positive = more in Anthropic. * = robust (95% cluster-robust interval beyond 0.5 and |Cliff's delta| >= 0.33
in the same direction); ~ = key (|d| > 0.5) but not robust; no mark = not key. "-" = the tagger does not count this feature.
Tests (DeepMind, OpenAI, 2024-25, own paper) are MAT's where MAT counts the feature, otherwise MFTE's (marked m).
Checks (MAT features key against that corpus; "ok" = passes all that apply):
  L = falls below 0.5 when every text is cut to one random 400-word window (validation T3; 19 headline features only)
  T = falls below 0.5 when one research team is left out (team_robustness.csv)
  J = the team-jackknife 95% interval is not wholly beyond 0.5 (team_robustness.csv)
  H = near the cut-off in half-samples: key in both halves in fewer than 80% of 1,000 random half-samples
      (split_half.csv; computed once, not rerun: frozen/README.md)

## 1. First-hand reporting

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| first-person pronouns | +1.79* | +1.76* | +1.48* | +1.47* | ok / ok | +0.11 | -0.12 | -0.31 | +1.09 (17/20) |  |
| proper nouns | -0.86* | -1.13* | -0.03 | -0.36 | J / - | -0.85 | +0.34 | -0.10 | -0.69 (2/20) |  |
| public verbs | -0.84* | - | +0.78* | - | ok / ok | +0.52 | +0.43 | +0.09 | +0.14 (12/20) |  |
| activity verbs, % of verbs | - | +0.74~ | - | +0.42 | - / - | +0.13m | -0.15m | +0.23m | -0.24 (7/20)m | doing rather than saying |

## 2. Conversational involvement

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| contractions | +0.99~ | +1.00~ | +1.66* | +1.65* | J / ok | +0.49 | +0.51 | -0.26 | +1.80 (20/20) |  |
| adverbs | +1.20* | +1.13* | +1.28* | +0.98* | ok / ok | +0.69 | +0.60 | +0.15 | +1.77 (20/20) |  |
| clausal and | +1.11* | - | +0.77~ | - | ok / J | +0.73 | -0.39 | +0.55 | -0.25 (7/20) |  |
| pro-verb do | +0.80~ | - | +0.73~ | - | ok / J | +0.58 | +0.58 | +0.62 | +1.37 (17/20) |  |
| pronoun it | +1.13~ | +1.11~ | +0.94~ | +0.92~ | J / J | +0.88 | +0.86 | +0.44 | +1.12 (18/20) |  |
| stranded prepositions | +0.67~ | +0.78~ | +0.84~ | +0.82* | J / ok | +0.05 | +0.26 | +0.58 | +0.44 (15/20) | taggers count differently (per-text r 0.55) |
| indefinite pronouns | +0.66~ | +0.65~ | +0.52~ | +0.71~ | J / T,J,H | +0.78 | +0.74 | +0.56 | +0.01 (7/20) | taggers count differently (r 0.24) |
| wh-clauses | +0.40 | +0.69~ | +0.99* | +1.34* | - / ok | -0.02 | -0.37 | +0.13 | +0.84 (15/20) |  |
| omitted that | +0.25 | +0.35 | +0.90~ | +0.87~ | - / ok | +0.05 | +0.46 | +0.09 | +0.67 (14/20) |  |
| private verbs | +0.33 | - | +0.71~ | - | - / J | +0.41 | +0.10 | -0.17 | +0.71 (17/20) |  |
| demonstrative pronouns | +0.37 | - | +0.59~ | - | - / T,J,H | +0.71 | +0.61 | -0.11 | +1.04 (17/20) |  |
| imperatives | - | +0.99* | - | +0.71~ | - / - | +0.33m | +0.37m | -0.50m | +0.28 (8/20)m | 62% address the reader (100 coded) |

## 3. Less nominal, more clausal wording

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| all nouns | -1.26* | -1.20* | -0.53~ | -0.51~ | ok / T,J,H | -1.29 | -0.56 | -0.32 | -1.64 (0/20) |  |
| prepositions | -1.29* | -0.88~ | -1.04~ | -0.81~ | ok / J | -0.03 | +0.09 | -0.17 | -0.41 (5/20) |  |
| attributive adjectives | -0.86* | -1.07* | -0.38 | -0.68~ | ok / - | -1.52 | -0.91 | -0.37 | -0.90 (4/20) |  |
| phrasal coordination | -1.08* | - | -1.11* | - | ok / ok | -1.23 | -0.76 | -0.34 | -0.43 (9/20) |  |
| nominalisations | -0.18 | -0.28 | -0.67~ | -0.59~ | - / J | -0.46 | -0.82 | -0.78 | -0.46 (5/20) | MFTE: Biber's rule on MFTE's nouns |
| finite verbs | - | +1.06* | - | +1.29* | - / - | +1.54m | +0.36m | +0.66m | +1.47 (17/20)m |  |
| lexical verbs (Biber 2006 classes) | - | +0.97* | - | +1.48* | - / - | +0.43m | -0.56m | -0.09m | +1.52 (19/20)m |  |
| activity verbs | - | +1.27* | - | +1.33* | - / - | +0.41m | -0.54m | +0.07m | +1.01 (16/20)m | mostly verb density |
| lexical density | - | -1.00* | - | -0.04 | - / - | -1.64m | -1.28m | -0.51m | -1.31 (2/20)m | a summary measure |

## 4. Varied vocabulary in short words

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| lexical diversity (TTR) | +0.57~ | - | +0.71~ | - | L,T,J,H / J | -0.21 | -0.00 | +0.15 | -0.03 (11/20) | MAT's TTR: different words in the first 400 (texts of 400+ words); MATTR400 check, not tagger output, in key_features.txt |
| word length | -1.04* | -1.10* | -0.28 | -0.44 | ok / - | -1.67 | -1.26 | -0.77 | -0.47 (5/20) |  |

## 5. No "scientific style"

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| all passives | -0.82* | -0.79* | -1.52* | -1.50* | ok / ok | +0.47 | +0.01 | -0.05 | -0.52 (6/20) |  |
| agentless passives | -0.76* | -0.80* | -1.44* | -1.51* | ok / ok | +0.53 | -0.00 | -0.07 | -0.53 (6/20) |  |
| definite article the | -0.82~ | - | -1.23* | - | J / ok | +0.69 | +0.49 | +0.47 | -0.65 (6/20) | counted in MAT's tagged text |
| by-passives | -0.39 | - | -0.79~ | - | - / J | -0.05 | +0.03 | +0.08 | -0.11 (7/20) |  |
| past-participle clauses | -0.17 | - | +0.31 | - | - / - | -0.12 | +0.19 | +0.41 | -0.13 (9/20) |  |

## 6. Stance expressing forecasts, plans and suppositions (what will or would be, not what must be)

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| prediction modals | +0.80* | +0.77* | -0.31 | -0.32 | L / - | +0.22 | +0.43 | +0.15 | +1.54 (18/20) |  |
| negation | +0.63~ | +0.76~ | +0.20 | +0.30 | J / - | +1.05 | +0.49 | +0.17 | +0.41 (13/20) |  |
| suasive verbs | +0.65~ | - | +0.30 | - | J / - | -0.25 | -0.13 | -0.09 | +0.33 (14/20) |  |
| present tense | +0.55~ | +0.50 | +0.45 | +0.40 | T,J,H / - | +0.50 | -0.25 | +0.01 | +0.17 (13/20) |  |
| necessity modals | +0.20 | +0.32 | -0.81* | -0.56~ | - / ok | +0.13 | -0.35 | -0.01 | +0.05 (13/20) |  |
| be as main verb | +0.11 | +0.26 | -0.60~ | -0.51~ | - / L,J,H | +1.29 | +0.77 | +0.32 | +1.05 (18/20) |  |
| private verbs | +0.33 | - | +0.71~ | - | - / J | +0.41 | +0.10 | -0.17 | +0.71 (17/20) |  |

## 7. Not argued like a student report

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| necessity modals | +0.20 | +0.32 | -0.81* | -0.56~ | - / ok | +0.13 | -0.35 | -0.01 | +0.05 (13/20) |  |
| linking adverbials | +0.00 | - | -0.59~ | - | - / J,H | +0.86 | +0.70 | -0.42 | -0.21 (7/20) |  |
| concessive subordinators | +0.05 | +0.07 | -0.55~ | -0.46 | - / T,J,H | +0.59 | +0.21 | -0.33 | -0.04 (10/20) |  |
| existential there | -0.16 | -0.16 | -0.68~ | -0.68~ | - / ok | +0.80 | +0.66 | -0.09 | +0.59 (9/20) |  |
| nominalisations | -0.18 | -0.28 | -0.67~ | -0.59~ | - / J | -0.46 | -0.82 | -0.78 | -0.46 (5/20) |  |
| be as main verb | +0.11 | +0.26 | -0.60~ | -0.51~ | - / L,J,H | +1.29 | +0.77 | +0.32 | +1.05 (18/20) |  |
| by-passives | -0.39 | - | -0.79~ | - | - / J | -0.05 | +0.03 | +0.08 | -0.11 (7/20) |  |

## Ungrouped

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| emphatics | +0.56~ | +0.48 | +0.87~ | +0.46 | T,J / J | +0.54 | +0.30 | +0.35 | +1.69 (17/20) | 82% more/most in MAT |
| common nouns | -0.62~ | -0.31 | -0.59~ | -0.25 | J / J | -0.75 | -1.02 | -0.34 | -1.55 (3/20) |  |
| place nouns | - | -0.35 | - | -0.87* | - / - | -0.27 | -0.12 | +0.09 | +0.07 (10/20) | main analysis: MFTE |
| place adverbials | +0.79* | +0.67~ | +0.69~ | +0.40 | ok / J | -0.28 | -0.31 | +0.10 | -0.26 (9/20) | taggers count differently (r 0.53) |
| time adverbials | +0.15 | -0.06 | +0.65~ | +0.46 | - / J | -0.27 | +0.13 | +0.45 | +0.75 (15/20) |  |
| communication verbs | - | -0.09 | - | +0.74~ | - / - | +1.09 | +0.54 | +0.18 | +0.59 (16/20) | main analysis: MFTE |
| time adjectives | - | -0.47 | - | +0.37 | - / - | -0.79 | -1.32 | -0.01 | +0.69 (15/20) | main analysis: MFTE |
| hedges | +0.03 | +0.43 | +0.08 | +0.51~ | - / - | +0.60 | +0.27 | +0.21 | +0.00 (3/20) |  |
| because | +0.10 | -0.21 | -0.34 | -0.95* | - / - | +0.16 | +0.19 | +0.28 | +0.21 (9/20) | taggers count differently (r 0.65) |
| wh-questions | +0.37 | +0.49 | +0.55~ | +0.70~ | - / T,J | +0.19 | +0.34 | -0.20 | +0.48 (7/20) |  |
| yes/no questions | - | +0.47 | - | +0.63~ | - / - | +0.51m | +0.56m | -0.01m | +0.20 (12/20)m |  |
| to-infinitives | +0.51~ | - | +0.34 | - | T,J / - | -0.64 | -0.10 | -0.62 | +2.28 (20/20) |  |
| that-clauses after verbs | -0.57~ | - | -0.39 | - | J / - | +0.94 | +0.20 | -0.14 | -0.16 (7/20) |  |
| present-participle clauses | +0.19 | - | +0.88* | - | - / J | -1.22 | -0.29 | +0.19 | +0.46 (12/20) |  |
| that-relatives | +0.54~ | +0.22 | +0.19 | +0.71~ | T,J / - | +0.81 | +0.35 | +0.00 | +0.47 (14/20) | MAT: object position only |

## Features only MFTE counts

| feature | vs SPR: MAT | MFTE | vs students: MAT | MFTE | checks (SPR / students) | vs DeepMind | vs OpenAI | vs 2024-25 | vs own paper | note |
|---|---|---|---|---|---|---|---|---|---|---|
| quantifiers | - | +1.20* | - | +0.84* | - / - | +1.37m | +0.55m | +0.43m | +0.32 (12/20)m |  |
|   of which each/every | - | +1.38* | - | +0.97* | - / - | +0.77m | +0.35m | +0.87m | -0.64 (5/20)m |  |
|   other quantifiers | - | +0.78* | - | +0.46 | - / - | +1.21m | +0.46m | +0.13m | +0.86 (15/20)m |  |
| progressive aspect | - | +0.56~ | - | +0.79* | - / - | -0.73m | -0.31m | -0.02m | +1.43 (19/20)m |  |
| aspectual verbs | - | +0.86* | - | +0.68~ | - / - | +0.42m | -0.09m | -0.09m | +0.42 (14/20)m |  |
| relational adjectives | - | +0.85* | - | +0.68~ | - / - | +0.53m | -0.11m | +0.26m | -0.33 (6/20)m |  |

