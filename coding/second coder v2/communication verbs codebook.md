# Codebook: communication verbs - short version 2.0 (draft, 2026-12-03)

Code the `[[verb]]` in its line. One code per line. Reported: the shares of A, B and M.

| Code | Test | Example |
|---|---|---|
| **A** attribution | Someone else's words or research, as the source of a claim. | "researchers [[report]] that the effect doubles" |
| **B** own voice | The authors report their work, point within the text, or advise the reader. | "we [[describe]] the method below"; "as [[discussed]] in Section 3"; "we [[recommend]] ..." |
| **M** model talk | A person prompts or asks a model, or a model says or writes something. | "we [[asked]] the model to rate ..."; "Claude [[explained]] that ..." |
| **O** other use | Naming, writing code or other artefacts, or people's talk narrated as an event. | "a molecule [[called]] IgE"; "the agent [[wrote]] a patch"; "she [[told]] the team the next morning" |
| **X** not this feature | Not a sense of communicating. | "[[add]] two numbers"; "to [[confirm]] the result" (= verify) |
| **?** unsure | Write a note. | |

**Rules**
- A model as speaker or listener is M.
- A vs O: a claim attributed to someone is A; the speaking itself as the event is O.
- In a press release, the authors are the issuing institution; its researchers' words and research are A.

*Version 1 → 2:* C and D → M; E, F and H → O; G → X. A and B unchanged.
