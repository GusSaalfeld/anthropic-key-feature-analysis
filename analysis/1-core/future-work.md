# Looking to the future: checks not done for this report

These checks would strengthen the results, but they are not part of this report (the author's decision,
2026-12-05). The report states each gap as a limitation (`methods-and-limitations.md`, section 4). The sheets
and codebooks are kept so that each check can be run later without new set-up.

## 1. Hand-code imperatives and links

- **Now:** one coder (Claude) coded 100 imperatives and all 1,805 links. The shares are one coder's results, with no
  agreement measure.
- **To do:** the author (or another human coder) codes a held-out set blind to Claude's codes. Use the design from the
  *we* coding: write the codebook rules, code a development set, freeze the rules, then code a test set and report
  agreement on the test set only.
  - Imperatives: 50 rows, Cohen's kappa with its 95% interval.
  - Links: a random sample of about 100 of the 1,805.
- **Files:** `analysis/4-coding/imperatives/`, `analysis/4-coding/links/`, and `imperatives/codebook.md` and `links/codebook.md` in
  `analysis/4-coding/`.

## 2. Hand-code communication verbs

- **Now:** the second coder was Gemini, an AI model (24/24 agree on held-out rows). This shows two AI coders agree,
  not that a human would agree.
- **To do:** a human codes a **new** sample under codebook 2.2. The 100 rows already coded cannot be used: the author
  has seen them with Gemini's codes. Draw new tokens from both corpora, code blind, and report kappa.
- **Files:** `analysis/4-coding/communication-verbs/codebook.md`; `scripts/frozen/comm_verb_sample.py` drew the first
  sample (use a new seed and exclude the tokens already coded).

## 3. Check the announcement list

- **Now:** Claude sorted all 220 AI-lab texts (Anthropic 110, OpenAI 62, DeepMind 48) into announcements and other
  texts, by a rule written first, from each text's title and first paragraph (`analysis/2-supporting/peer-labs/announcements.csv`;
  rule in `prespecified-checks.md`, C). The author has not checked the list. It matters for theme 6: without the
  announcements, prediction modals change from "shared with DeepMind" to "more than both peer labs".
- **To do:** the author reads the reason for each of the 32 texts classed as announcements (Anthropic 6, OpenAI 9,
  DeepMind 17) and the 7 borderline ones: anthropic-interviewer; low-resource-programming-languages; and DeepMind's
  games-partnership retrospective, PlanAssist rollout, AlphaGenome 2 and the two Antigravity "Skills" posts. If any
  call changes, rerun `scripts/analysis/peer_lab_checks.R` and update the peer-lab lines in `themes.md`.

## 4. Check tagger accuracy by hand

- **Now:** MAT and MFTE agree on most features, but agreement shows the taggers are consistent, not that they are
  accurate.
- **To do:** code the blind sheet `analysis/4-coding/tagger-accuracy/tagger_accuracy_sheet.csv` (967 rows): is each tagged token
  really the feature? Report precision per feature, starting with the features the themes rest on.
- **Why it matters most for:** the features the two taggers count differently (stranded prepositions, indefinite
  pronouns) and imperatives, where 25% of coded tokens were tagging errors (mostly figure captions).
