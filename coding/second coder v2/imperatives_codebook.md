# Codebook: imperatives - short version 2.0 (draft, 2026-12-03)

Code the imperative MFTE tagged (column "imperative"), in its line. Read the previous line too. One code per line.
T, P and C are Hyland's (2002) directives (Hyland, K. 2002. Directives: Argument and engagement in academic
writing. *Applied Linguistics* 23(2): 215-239). Shares are reported over real imperatives (all but X); X is the
tagger's error rate.

| Code | Test | Example |
|---|---|---|
| **T** textual | Sends the reader to another part of the text or to another text. | "See Figure 3"; "Read the paper here"; "Learn more." |
| **P** physical | Tells the reader to do something outside the text. | "Report the configuration you used"; "Fail loudly."; "Enjoy." |
| **C** cognitive | Guides the reader's reasoning or attention. | "Note that the fix is not correct"; "Take the centralized market"; "let's consider ..." |
| **Q** quoted | Addressed to someone other than the reader: a model, an agent, a participant, or quoted. | "keep text between tool calls to <=25 words" (a system prompt) |
| **X** not this feature | Not an imperative: a noun, label, caption, code, name, or a verb in a statement. | "Use case."; "Eloundou et al. mark" |
| **?** unsure | Write a note. | |

**Rules**
- A directive in quotation marks or addressed to a model or participant is Q, even if it reads like advice.
- A heading that gives advice is P. "Let's" + thinking is C; "let's turn to section 3" is T.
- Bare verbs in a list after a lead-in ("they can: ... Accelerate migrations") are X, unless the lead-in addresses
  the reader.

*Version 1 → 2:* codes unchanged; the rules are shorter.
