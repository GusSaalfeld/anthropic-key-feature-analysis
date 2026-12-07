# Study summary: where the key feature analysis landed (2026-12-05)

A one-page overview of the whole study: method, results and discussion. The details are in `themes.md`,
`chapter-comparison.md` (section 4 is written for the discussion), `methods-and-limitations.md` and
`situational-analysis.md`. The checks left for later are in `future-work.md`.

## Question and frame

How do Anthropic's online research articles compare with two established science-communication registers? The
study replicates Batchelor & Smith's key feature analysis (*Liminality*, ch. 8: science press releases against
student science reports) and asks where Anthropic's articles sit. The paper's frame is the attention economy; the
key features describe how the articles are written, not how readers respond.

## Method

- **Core corpora:** 110 Anthropic research articles (every team-attributed article, Nov 2025 - Nov 2026, 7 teams: a
  census); 2,943 science press releases (EurekAlert, 2021-22, the chapter's filters); 153 student science reports
  (MICUSP, the chapter's set).
- **Supporting corpora** (test the themes, never define them): DeepMind (48 posts) and OpenAI (62 posts) from the
  same year; Anthropic's previous year (55 articles); 20 articles paired with their own research paper; 460
  press releases about AI (a topic check).
- **Measurement:** two taggers, MAT (Biber 1988 features and dimensions) and MFTE (a second tagger, partly independent of MAT: a different part-of-speech tagger, but feature rules revised from MAT's); 76
  features; nothing counted outside the taggers.
- **Statistics:** Cohen's d (the chapter's formula), key = |d| > 0.5; Cliff's delta beside it; cluster-robust (CR2)
  95% intervals with the teams as clusters; "robust" = the interval is wholly beyond 0.5. The analysis runs in R as
  a `targets` pipeline with tests.
- **Robustness checks:** equal-length texts; leave one team out and a team jackknife; split-half selection;
  headings and captions removed; a second text extraction (Trafilatura); Holm's correction for multiple comparisons.
- **Coded samples** (what a feature does in context):
  - *will* and *we*: 150 each, second-coded by the author by hand (*will* kappa 0.73 on 50 held-out rows; *we*
    23/23 on held-out rows);
  - communication verbs: second-coded by an AI model (Gemini), so agreement between two AI coders, not human
    reliability;
  - imperatives and links: one coder's results (Claude).

## Results

**Replication.** All 22 of the chapter's key features go the same way (r = 0.95); 14 reach the cut-off, and the
effects are generally smaller than the chapter's. Present tense, common nouns and the type-token ratio fail. Good
enough to build on, with those features flagged wherever a theme uses them.

**Themes** (defined against the press releases and the student reports):

1. **First-hand reporting.** Much more first person (+1.79 against press releases); fewer proper nouns and public
   verbs. 81% of Anthropic's *we* is the authors, the team or the company; in press releases 74% of *we* is inside
   quotations. 78% of the press releases' communication verbs report others' words, against 4% of Anthropic's.
   2.6% of Anthropic's words are quoted, against 22%. Shared with both peer labs: a trait of AI-lab research
   writing.
2. **Conversational involvement** (the strongest theme). More contractions, adverbs, *it*, pro-verb *do*, pronouns
   and imperatives; Dimension 1 much more involved (d = +1.45 against press releases, +0.95 against students). 62% of
   imperatives address the reader ("see", "imagine", "consider"). *It*, *do* and the pronouns are distinct from both
   peer labs.
3. **Less nominal, more clausal wording.** Fewer nouns, prepositions, attributive adjectives and phrasal
   coordination; more verbs. The noun result holds against press releases only. By reading, technical terms stay
   as noun compounds: a tendency in framing, not in terminology.
4. **Varied vocabulary in short words.** Shorter words (-1.04 against press releases), distinct from both peer labs.
   The variety half is weak and may be the topic.
5. **No "scientific style."** Fewer passives and fewer *the* than both reference corpora. Shared with the peer labs
   (DeepMind goes further).
6. **Stance expressing forecasts, plans and suppositions.** More *will* and *would* than press releases, but about
   half of them describe how a system behaves. The share that is the writer's stance is no higher than in press
   releases (42% against 48%), so the extra stance per 1,000 words is modest: 1.6 times [1.1-2.4]. Fewer necessity
   modals than students: stance about what will or would be, not what must be. Partly supported; several features
   are borderline.

**Framing statement** (not a theme): on the features the chapter tied to students' argument-building, the articles
resemble press releases, as the peer labs' posts do.

**Not supported:** narrating the research (past tense is at the press releases' level).

**Outside the themes:** item-by-item method detail. Distributive *each/every* ("for each model") is far more
frequent than in press releases (3.3 against 0.8 per 1,000 words): the articles keep the design detail that press
releases strip out.

**Supporting comparisons:**
- **Peer labs:** themes 1 and 5 and the framing statement are AI-lab research writing in general. Anthropic's own: a
  plainer surface (fewer attributive adjectives, lower lexical density, shorter words, less phrasal coordination)
  and involved features (*it*, *do*, pronouns), with adverbs going further along a direction the peers share.
  Prediction modals are above both peers once announcements are removed.
- **Previous year:** stable (12 features differ between the years, none robust).
- **Own research paper:** the article is a re-registered version of its paper: more contractions and adverbs in 20
  of 20 pairs, fewer nouns in 20 of 20.
- **Links** (one coder): 4.5 per 1,000 words; 43% support a claim, 28% explain a term, 15% point to the work's own
  detail, 11% promote.

**Against the chapter's six recommendations for press releases:** the articles are like press releases or go
further on active voice (1) and reporting rather than arguing (6), and go beyond them on avoiding jargon in the
sense of fewer nouns and more verbs (3). They are unlike press releases on quoting others (2), marking timeliness
(4) and withholding stance (5): the features most specific to press releases as news.

## Discussion

- The articles do not sit on a line between press releases and student reports. They take the press releases'
  active, non-argumentative surface and push it toward plain, involved, spoken-like prose. They report the
  organisation's own research in its own voice, where press releases relay others' research as news. Part of this
  is AI-lab research writing generally; Anthropic's own contribution is the plainer, more conversational surface.
- Situationally, this fits researchers reporting their own work, likely with communicators' help (the author's
  impression), for purposes that probably include informing, building expertise and ethos, and marketing. Promotion
  shows in the links (11%) and the corporate first-person voice. Which purpose is primary is for the genre analysis.
- **Scope:** the features are consistent with writing for a broad, attention-limited readership but are not evidence
  of effects; the Hacker News check found no link between the linguistic profile and engagement. The
  attention-economy argument rests on the genre and situational analyses, with the key features as supporting
  evidence. Wording that fits: "written in a more involved style", "addresses the reader directly". Wording to
  avoid: "engages readers", "attracts attention".

## Limitations

- Only 7 teams carry the interval against press releases: after Holm's correction, 1 of the 15 robust features
  against press releases survives (phrasal coordination). The themes rest on patterns across several features and
  on effect sizes; present the analysis as exploratory.
- The reference corpora are older (2021-22 press releases, 2000s student reports) and differ in date, topic,
  writer and purpose at once.
- Some coded samples have no human check; the announcement list is Claude's classification (`looking to the
  future.md`).
- Blockquotes lose their quotation marks in the extracted text (about 2% of first-person pronouns).
- Model-assisted drafting of the articles cannot be ruled out, though they carry fewer model markers than any other
  corpus.
- Disclosure: Claude, made by the organisation studied, did the computational work.
