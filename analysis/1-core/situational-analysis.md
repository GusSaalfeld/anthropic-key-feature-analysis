# Situational analysis and the paper's framing (draft, 2026-12-02)

*Written in response to the methodological critique of 2 December (points 1, 2, 7 and 8;
`misc/peer-reviews/methodological-critique-2026-12-02.md`). A draft for the author: the facts come
from the corpus documentation; entries marked **[author]** give the author's impression (2026-12-05) where the documents are silent; they are
not established and are stated as limitations. Kept
separate from the genre (move) analysis, which is the author's.*

Key features describe linguistic differences; they explain something only when each is tied to a difference in the
situations the texts are written in (Biber & Conrad 2019, *Register, genre, and style*, ch. 2). This document gives
that situational profile for every corpus and ties each theme to one situational difference, as a hypothesis the
excerpts (`theme-excerpts.md`) and the author's genre analysis can confirm or reject.

## 1. Situational profiles

| Parameter (Biber & Conrad) | Anthropic research articles | Science press releases (SPR) | Student science reports (MICUSP) | DeepMind / OpenAI posts |
|---|---|---|---|---|
| **Writers** | researchers in 7 named teams of the company that built the systems described; about 60 of 110 articles credit named authors, the rest speak as "we"/Anthropic. Who else shapes them is not documented; the author's impression is that a team of communicators helps the researchers **[author, unclear]** | press officers of universities and institutes, writing about other people's research | final-year undergraduates and graduate students, writing alone | researchers and communications staff of the two other labs (whether the mix is the same as Anthropic's is not known **[author, unsure]**) |
| **Writer's relation to the content** | first-hand: the writers did the work, or their colleagues did | second-hand: reports and quotes the researchers | first-hand: the student did the experiment | first-hand, as Anthropic |
| **Readers** | mixed and unknown: researchers, policymakers, journalists, customers, the interested public (no evidence of the intended audience found **[author, unclear]**) | journalists first, then the public | one instructor, who grades | mixed, as Anthropic |
| **Relation writer - reader** | an organisation addressing the public; no interaction; the writer's institution is also the subject | an institution courting the press | a student being assessed by an expert | as Anthropic |
| **Channel and format** | written; long web pages (median 2,682 words) with headings, figures, interactive charts, links to papers and code; read on screens | written; short web text (median 591 words) for re-use by journalists | written; course report (median ~2,000 words), sections set by the assignment | written web pages; shorter than Anthropic (median 855 words DeepMind, 1,297 OpenAI) |
| **Production** | planned, revised, collaborative; possibly drafted with AI assistance (the language-model check found no sign of it) | planned, revised, follows a news template | planned, revised, single author, deadline-bound | as Anthropic |
| **Setting** | 2025-26; on the company's own site, published when the company chooses | 2021-22; distributed through EurekAlert | 2000s; a university course | 2025-26; the companies' own sites |
| **Communicative purposes** | report and explain research; show the systems' capabilities and risks; demonstrate the company's safety commitments; build trust; possibly recruit. The author's impression: informing, building expertise and ethos, and marketing; which is primary is for the genre analysis to decide **[author, unsure]** | make research newsworthy; get coverage for the institution | show competence in a disciplinary genre; get a grade | as Anthropic, with more product and partnership announcements (17 of 48 DeepMind posts) |
| **Topic** | AI systems: their behaviour, safety, uses and economic effects | all sciences (AI in a few) | seven science and engineering disciplines | AI research and its applications |

**What this means for the design.** The two established registers differ from the Anthropic articles in date, topic,
writer and purpose at once. So a difference against the press releases or the student reports cannot be pinned on
one situational parameter by the corpora alone; it is pinned by the reasoning below and tested where a
comparison holds one parameter still:
- **topic**, held still by 460 AI-topic press releases (2021-22, the same years as the main sample): 20 of the 22
  theme features key against the press releases stay key against these (`spr_variant_checks.txt`). So most of the
  Anthropic profile is not the topic.
- **date and situation of the writer**, held still by the peer labs (same year, same kind of organisation, same
  topic): what survives against DeepMind and OpenAI is Anthropic's own (`peer_lab_checks.txt`).
- **writer and research**, held still by each article's own research paper (same research, same organisation,
  different audience): 42 features are key, article against paper (`key_features.txt`, paired).
- **year**, held still by Anthropic's own earlier year (12 key features, none robust).
- **date for the reference registers** is not held still: a same-year press-release corpus would need new
  collection (EurekAlert blocks automated access, and the dataset used ends in 2022). A limitation to state.

## 2. Two layers (the paper's structure)

1. **Where AI-lab research writing sits among science-communication registers**: Anthropic (with DeepMind and OpenAI
   for comparison) against the press releases and the student reports. This is the replication's frame and where the
   themes come from.
2. **What is Anthropic's own within AI-lab writing**: Anthropic against DeepMind and OpenAI, feature by feature
   (the author's decision of 2026-12-01). The secure core: fewer attributive adjectives, lower lexical density,
   shorter words.

Themes 1 and 5 are framed as AI-lab research writing (layer 1, shared with the peers), as decided on 2026-12-01.

## 3. Each theme and the situational difference it reflects (hypotheses)

| Theme | Situational difference (hypothesis) | Evidence to check |
|---|---|---|
| 1. First-hand reporting (more first person; fewer proper nouns and public verbs than press releases) | **writer's relation to the content**: researchers report their own work ("we found") where press officers report others' ("X said") | Excerpts: part of the first person is *quoted model output* (e.g. Opus 3 speaking in "deprecation-updates-opus-3"); the functional reading should separate the authors' "we" from quoted "I". The *we* coding (coding/will_we) measures this once second-coded. |
| 2. Conversational involvement (contractions, adverbs, *it*, pro-verb *do*, wh-clauses ...) | **relation to the reader and channel**: an organisation explaining its reasoning to a broad, non-specialist web readership, in the blog tradition | Holds in 5-7 of 7 teams for most features (`team_variation.txt`); the features do not form one co-occurrence cluster (`feature_overlap.txt`), so the theme groups several devices by function. |
| 3. Less nominal, more clausal wording | **purpose and readers**: explaining processes and reasoning rather than packing information for experts or journalists | The most team-dependent features (nouns, prepositions; Economics is the most nominal team): a register-wide tendency with a sub-register exception. |
| 4. Varied vocabulary in short words | **readers**: a non-specialist audience; plain diction | TTR is key in only 3-4 of 7 teams: word length carries the theme. |
| 5. No "scientific style" (fewer passives, fewer *the*) | **writer's relation to the content**: agents are named because the writers are the agents; against the student reports also **purpose** (the assessed genre's impersonal conventions) | Key in 6-7 of 7 teams. |
| 6. Stance expressing forecasts, plans and suppositions | **purpose**: forecasting what AI systems will do and what follows for policy and society; and explaining how the systems behave | Second-coded (2026-12-05): 42% of Anthropic's prediction modals are the writer's stance and 51% describe how a system behaves, so the theme reflects both purposes; stance uses per 1,000 words are 1.6 times the press releases' [1.1-2.4]. |
| F. (framing) not argued like a student report | **purpose and relation**: not written to be assessed | A framing statement, not a theme (2026-12-01). |

## 4. What the statistics mean (point 7)

The 110 articles are not a sample: they are every article the seven teams published in the year (a census). The
95% intervals therefore do not describe uncertainty about a larger population of existing articles. They describe how
precisely the data pin down the *process* that produces Anthropic's articles - the teams' writing practice - of which
these 110 are one realisation; the cluster-robust intervals treat the teams as the units of that process. Suggested
sentence for the methods: "Because the 110 articles are the complete set for the year, intervals express uncertainty
about the writing practice that produced them, not about a sample from a larger set of existing articles; the
cluster-robust intervals treat the seven research teams as independent sources of that practice."

## 5. The scope of the claims (point 8)

- Key features describe linguistic differences and, through the situational analysis, explain them. They cannot show
  effects on readers or on attention: the engagement analysis found no link between the articles' linguistic profile
  and their reception (`engagement_check.txt`), which is consistent with this.
- The attention-economy argument therefore rests on the genre analysis and on the situational analysis (who writes for
  whom, with what purpose); the key features support it as evidence of how the articles are written, not of their
  effect.
- Wording to avoid: "engages readers", "attracts attention", "persuades". Wording that fits: "is written in a more
  involved style than", "addresses the reader directly", "reports its own work in the first person".
