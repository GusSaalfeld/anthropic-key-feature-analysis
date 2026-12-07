# Coding: what the features do in context

A tagger counts a feature; it cannot say what the feature does. For five features, a random sample of tokens was
read in context and coded by function, so that the themes can say, for example, what Anthropic's *we* refers to.
The shares, with 95% intervals clustered by text, are in [`coding_intervals_R.txt`](coding_intervals_R.txt)
(written by `scripts/analysis/coding_intervals.R`, part of the pipeline).

| Folder | Sample | Coders | Codes used in the analysis |
|---|---|---|---|
| [`will-we/`](will-we/) | 150 *will* and 150 *we* (100 Anthropic, 50 press releases each) | Claude, then the author by hand on held-out rows (*will* kappa 0.73; *we* 23/23); disagreements reconciled | [`codes_final.txt`](will-we/codes_final.txt) (built by `scripts/coding/make_final_codes.py`) |
| [`communication-verbs/`](communication-verbs/) | 100 communication verbs (50 Anthropic, 50 press releases) | Claude, then Gemini (an AI model) as second coder: agreement between two AI coders, not human reliability | `codes_claude_comm_verbs_v2_1.txt` |
| [`imperatives/`](imperatives/) | 100 imperatives, Anthropic | Claude only (one coder's results) | `codes_claude.txt`, summary in `imperatives_summary.txt` |
| [`links/`](links/) | all 1,805 hyperlinked phrases, Anthropic (a census) | Claude only (one coder's results) | `links_coded_by_claude.csv`, summary in `links_summary.txt` |
| [`tagger-accuracy/`](tagger-accuracy/) | 967 tagged and untagged tokens, a blind sheet for checking the taggers by hand | not yet coded (see `../1-core/future-work.md`) | none |

In each folder:

- `codebook.md` (in `will-we/`: `will_codebook.md` and `we_codebook.md`) is the codebook the reported codes follow
  (version 2: only the codes the paper reports, plus X, not this feature, and ?, unsure); `codebook-v1.txt` is the
  first, longer version, kept because Claude's first codes used it and were mapped to version 2.
- `coding-sheet.csv` (or `will_coding_sheet.csv`, `we_coding_sheet.csv`) is the blind sheet a second coder fills in:
  the token in context, in random order, without the first coder's codes.
- The sample files hold the source of every token.

Agreement between the coders: [`second_coder_agreement_v2.txt`](second_coder_agreement_v2.txt) and, for the *will*
pilot, `will-we/second_coder_agreement_v2_will_pilot.txt`. How the second coding was planned and run, with every
decision and its date: [`second-coding.md`](second-coding.md). Changes made to the final codes by rules added after
the coding: `will-we/final_code_changes.csv`.

[`blockquote_check.txt`](blockquote_check.txt) checks how many coded features fall inside quoted blocks.

The sheets and samples that quote the press releases are withheld from the public copy (`../../WITHHELD.md`).
The sampling scripts (`scripts/coding/*_sample.py`, `extract_links.py`) also write the version-1 blind sheets
under their old names; those sheets were superseded by `coding-sheet.csv` and are not kept.
