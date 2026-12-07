# Second coding, version 2: short codebooks (draft, 2026-12-03)

The same items as `analysis/4-coding/`, in the same order, with short codebooks: only the codes the paper
reports, plus X (not this feature) and ? (unsure). Version 1 stays as it was until the author adopts this one.
Don't open the other coding folders while coding: they hold Claude's codes.

| Sheet | Rows | Codebook | Codes |
|---|---|---|---|
| will_coding_sheet.csv | 150 | will_codebook.md | S D R X ? |
| we_coding_sheet.csv | 150 | we_codebook.md | F N Q X ? |
| imperatives/coding-sheet.csv | 100 | imperatives/codebook.md | T P C Q X ? |
| links/coding-sheet.csv | 100 | links/codebook.md | S X D P O ? |
| communication-verbs/coding-sheet.csv | 100 | communication-verbs/codebook.md | A B M O X ? |

The tagger accuracy sheet is unchanged: code it in `analysis/4-coding/`.

## Scope and rows (2026-12-03, the author's decision; this is an exploratory analysis)

Second coding covers three sheets, **50 rows each**, in the order the sheet gives (the order is random):
- will: rows **75-124** (rows 1-74 were the pilot, below), against Claude's codes under will codebook 2.1
  (`analysis/4-coding/will-we/codes_claude_will_v2_1.txt`, made before the author coded these rows);
- we: rows 1-50 (development set) and 51-75 (held-out test), below;
- communication verbs: rows 1-50 (development set) and 51-75 (held-out test), below.

Imperatives and links are set aside (kept in case the analysis becomes an academic paper); their claims are reported
as one coder's results (Claude). The human checks left for later are listed in `analysis/1-core/future-work.md`. Agreement is reported with kappa's 95% interval; there is no extension rule. With 50 rows
the interval is wide (about +/-0.14), enough to show a large disagreement, not to establish reliability precisely.
This replaces the 75-row rule (also fixed before the rows concerned were coded).

**will sheet, 2026-12-03 (after the first result):** rows 1-74 are a pilot (kappa 0.46 [0.28, 0.62]). The codebook is
revised on the boundaries the pilot exposed; rows 75-150 are then coded by both coders under the revised codebook, and
the agreement reported is over those rows, with the pilot reported beside it.
`will_pilot_reconciled.csv` holds the author's pilot codes after seeing the disagreements (17 changed; a
reconciliation record, not an agreement measure). The committed pilot codes are in `will_coding_sheet.csv`, rows 1-74.

**we sheet, 2026-12-05:** the author refined the we codebook (2.1-2.3) while reading rows 1-50, before coding
them, and Claude recoded those rows under each version first. Because the rules were written on rows 1-50, they are
the development set (reported, not as reliability). Rows 51-75 are the held-out test: Claude coded them under 2.3
(`analysis/4-coding/will-we/codes_claude_we_test.txt`) before the author, and the rules stay frozen while they are coded.

**communication verbs, 2026-12-05:** the same design. The author amended the codebook (2.1) after reading rows 1-50
and coding some of them, and a `corpus` column was added to the sheet (the press-release rules depend on it). Rows
1-50 are the development set and rows 51-75 the held-out test; Claude recoded rows 1-75 under 2.1
(`analysis/4-coding/communication-verbs/codes_claude_comm_verbs_v2_1.txt`) before the author coded the test rows.
**The communication-verbs sheet was coded by Gemini (version not recorded), used as the second coder, not by the author** (the
author's statement, 2026-12-05). Its agreement with Claude is a consistency check between two AI coders, not human
reliability. The will and we sheets were coded by the author by hand.

How:
1. Code each row with its codebook's letter. Use ? (with a note) rather than guessing or leaving a row empty.
2. Then run, from the corpus root:  `Rscript "scripts/coding/second_coder_agreement_v2.R"`
   It maps Claude's version 1 codes to the short codes (every short code is a merge of version 1 codes, so Claude
   does not recode) and writes `second_coder_agreement_v2.txt`. Add `--test` to see it work first.

Changes from version 1:
- will: P, I, H -> S (stance expressing forecasts, plans and suppositions); D, R, X unchanged; the S vs D test is now a "not real yet" question with fit-in checks (it was a tense swap).
- we: A, O -> F (first-hand); N, Q, X unchanged.
- communication verbs: C, D -> M (model talk); E, F, H -> O (other use); G -> X; A, B unchanged.
- imperatives, links: codes unchanged; rules shortened (links: the mid-coding amendments merged into four rules).
- every codebook: ? added; every sheet has a notes column.
- the will/we sheet is split into a will sheet and a we sheet (one codebook per sheet; same rows, same order within each).

`make_sheets_v2.R` made the sheets from version 1 (it refuses to overwrite a sheet with codes in it).
`coding_intervals.R` needs no change: it already reports the merged groups (P+I+H, A+O, T+P+C, C+D).
The sheets quoting press releases are withheld from the public copy (`make_public_copy.py`).
