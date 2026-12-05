# Codebook: what a hyperlink does - short version 2.0 (draft, 2026-12-03)

Code the function of the `[[linked phrase]]` in its sentence, not its destination. One code per line.
Reported: the share of each code, and S + X + D (sourcing and simplifying). Banners are already left out.

| Code | Test | Example |
|---|---|---|
| **S** supports | The sentence states something as true; the link is its evidence or source. | "studies have [[shown]] ..."; "data [[sourced from]] the census"; a CVE record for a vulnerability |
| **X** explains | The sentence names something whose explanation is behind the link. | "we ran it on [[a public benchmark]]"; "[[MATS]] scholars"; "read more" about others' work |
| **D** detail of this work | The article's own paper, appendix, system card, code, data or tool, or another part of this article. | "the [[full paper]]"; "see the appendix, [[below]]" |
| **P** promotes | Anthropic's products, model pages, programmes, careers or events, with no evidence role. | "try [[Claude Code]]"; "the [[Anthropic Fellows]] program" |
| **O** other | Credits, contact or feedback, social media, press coverage. | "thanks to [[Jane Doe]]" |
| **?** unsure | Write a note. | |

**Rules** (apply them in this order; the first that fits decides)
- The article's own work is D, even when the sentence states a result.
- A link framed as evidence is S, even on a name ("consistent with our findings on [[Firefox]]").
- An Anthropic model linked to its announcement is P; linked to a report that documents the claim, S.
- External organisations and programmes are X; Anthropic's own programmes are P.

*Version 1 → 2:* codes unchanged; the rules added during coding (links 264, 742, 1194, 1526, second pass) are
merged into these four. Version 1's B (banner) was never on the sheet.
