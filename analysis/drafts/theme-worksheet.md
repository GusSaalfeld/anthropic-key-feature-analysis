# Theme worksheet: Anthropic's key features against the chapter's two corpora

47 features with |d| > 0.5 against science press releases (SPR) and/or student reports (MICUSP). Positive d = more frequent in Anthropic. `*` robust (95% interval beyond 0.5 and Cliff's delta >= 0.33); `~` key but borderline or weak. Biber dims: the feature's dimension in Biber (1988) and side (D1- = informational, D1+ = involved, D2 = narrative, D3+ = explicit reference, D4 = persuasion, D5 = abstract, D6 = elaboration). Co-occurrence across the articles: `key feature results/cooccurrence/`. Examples: `feature_examples.txt`.

| Feature | vs SPR | vs students | Anthropic is | Biber | Chapter theme | Notes | Your theme |
|---|---|---|---|---|---|---|---|
| public verbs (say, report) | -0.84* | +0.78* | between: less than SPR, more than students | D2+ | Reports of past events (SPR) | "write" mostly = writing code | |
| word length | -1.04* | -0.28 | less than SPR | D1- | Information density (SPR) |  | |
| attributive adjectives | -0.86* | -0.38 | less than SPR | D1- |  |  | |
| past-participle clauses | -0.59~ | -0.31 | less than SPR | D5+ |  |  | |
| that-clauses after verbs | -0.57~ | -0.39 | less than SPR | D6+ |  |  | |
| proper nouns | -0.86* | -0.03 | less than SPR (students similar) |  | Reports of past events (SPR) | "AI" tagged as proper noun; names here are models, not people | |
| passives (all) | -0.82* | -1.52* | less than both | D5+ | Scientific style (students) |  | |
| prepositions | -1.29* | -1.04~ | less than both | D1- |  |  | |
| phrasal coordination | -1.08* | -1.11* | less than both | D3+ |  |  | |
| definite article the | -0.82~ | -1.23* | less than both |  | Scientific style (students) | partly follows from fewer nouns | |
| all nouns | -1.26* | -0.53~ | less than both | D1- | Reports of past events (SPR) |  | |
| common nouns | -0.62~ | -0.59~ | less than both |  | Reports of past events (SPR) | subset of all nouns | |
| place nouns | -0.35 | -0.87* | less than students |  | Writing prompt (students) | "environment" mostly software | |
| by-passives | -0.39 | -0.79~ | less than students |  |  |  | |
| necessity modals | +0.20 | -0.81* | less than students (SPR similar) | D4+ | Expression of stance (students) |  | |
| existential there | -0.16 | -0.68~ | less than students (SPR similar) |  |  |  | |
| nominalisations | -0.18 | -0.67~ | less than students (SPR similar) | D3+ |  |  | |
| be as main verb | +0.11 | -0.60~ | less than students (SPR similar) | D1+ | Expression of stance (students) |  | |
| linking adverbials | +0.00 | -0.59~ | less than students (SPR similar) | D5+ | Coherence and arguments (students) |  | |
| concessive subordinators | +0.05 | -0.55~ | less than students (SPR similar) |  |  |  | |
| prediction modals | +0.80* | -0.31 | more than SPR | D4+ | Expression of stance (students) |  | |
| suasive verbs (ask, require) | +0.65~ | +0.30 | more than SPR | D4+ |  |  | |
| present tense | +0.55~ | +0.45 | more than SPR | D1+ | Expression of stance (students) |  | |
| to-infinitives | +0.51~ | +0.34 | more than SPR | D4+ |  |  | |
| negation | +0.63~ | +0.20 | more than SPR (students similar) | D1+ |  |  | |
| that-relatives (object) | +0.54~ | +0.19 | more than SPR (students similar) |  |  |  | |
| first-person pronouns | +1.79* | +1.48* | more than both | D1+ |  | shared with DeepMind (+0.11) | |
| contractions | +0.99~ | +1.66* | more than both | D1+ |  |  | |
| adverbs | +1.20* | +1.28* | more than both | D3- |  |  | |
| pronoun it | +1.13~ | +0.94~ | more than both | D1+ |  | often refers to Claude / the model | |
| clausal coordination | +1.11* | +0.77~ | more than both | D1+ |  |  | |
| pro-verb do | +0.80~ | +0.73~ | more than both | D1+ |  |  | |
| stranded prepositions | +0.67~ | +0.84~ | more than both | D1+ |  |  | |
| place adverbials | +0.79* | +0.69~ | more than both | D3- |  | "across" mostly non-spatial (across runs/tasks) | |
| emphatics | +0.56~ | +0.87~ | more than both | D1+ |  |  | |
| lexical diversity (TTR) | +0.57~ | +0.71~ | more than both | D1- | Information density (SPR) | MAT's TTR, texts of 400+ words; MATTR and MTLD (check, not tagger output) agree in direction | |
| indefinite pronouns | +0.66~ | +0.52~ | more than both | D1+ |  |  | |
| wh-clauses | +0.40 | +0.99* | more than students |  |  |  | |
| omitted that | +0.25 | +0.90~ | more than students | D1+ |  |  | |
| private verbs (think, find) | +0.33 | +0.71~ | more than students | D1+ |  |  | |
| demonstrative pronouns | +0.37 | +0.59~ | more than students | D1+ |  |  | |
| wh-questions | +0.37 | +0.55~ | more than students |  |  |  | |
| present-participle clauses | +0.19 | +0.88* | more than students (SPR similar) | D2+ |  | also a language-model marker (Reinhart et al.) | |
| communication verbs | -0.09 | +0.74~ | more than students (SPR similar) |  | Reports of past events (SPR) | "write" (code), "ask" (a model) | |
| past tense | +0.19 | +0.67~ | more than students (SPR similar) | D2+ | Reports of past events (SPR) |  | |
| time adverbials | +0.15 | +0.65~ | more than students (SPR similar) | D3- |  |  | |
| that-relatives (subject) | -0.00 | +0.63~ | more than students (SPR similar) |  |  |  | |

Left out to avoid double counting: MAT's noun count (= all nouns), short passives (= 90% of all passives), the combined modal count (the three modal types are listed).
