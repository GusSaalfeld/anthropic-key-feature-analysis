# Codebook: communication verbs - short version 2.2 (2026-12-05)

Code the `[[verb]]` in its line. Exactly one code letter per cell; put alternatives in the notes. Reported: the
shares of A, B and M. The `corpus` column says whether the line comes from Anthropic's articles or a press release.

| Code | Test | Example |
|---|---|---|
| **A** attribution | Someone else's words or research, as the source of a claim. | "researchers [[report]] that the effect doubles" |
| **B** own voice | The authors report their work, point within the text, or advise the reader. | "we [[describe]] the method below"; "as [[discussed]] in Section 3"; "we [[recommend]] ..." |
| **M** model talk | A person prompts or asks a language model, or a language model talks: answers, explains, refuses, writes a reply. | "we [[asked]] the model to rate ..."; "Claude [[explained]] that ..." |
| **O** other use | Naming, writing code or other artefacts, or people's talk narrated as an event. | "a molecule [[called]] IgE"; "the agent [[wrote]] a patch"; "she [[told]] the team the next morning" |
| **X** not this feature | Not a sense of communicating. | "[[add]] two numbers"; "to [[confirm]] the result" (= verify) |
| **?** unsure | Write a note. | |

**Rules**
- Sources. The authors' own text (a section, the appendix, this post) and their own earlier work is B; another
  party's paper or report is A. In a press release, the authors are the issuing institution; its researchers'
  words and research are A.
- Non-human sources. A study, dataset or scientific model that carries a claim ("results [[suggest]]", "our model
  [[predicts]]") is A when it is someone else's research (in a press release, the researchers') and B when it is
  the authors' own. *Data/results confirm that...* is a study showing a claim (A/B); a person or process checking
  something is X.
- Three kinds of "model": a language model as speaker or listener is M; a scientific or statistical model follows
  the A/B rule above; other software follows the software rule below.
- A language model writing code, files or another artefact is O ("the agent [[wrote]] a patch", "a scaffold
  [[written]] by the model"); what it writes in reply to someone is its talk, M ("what the model [[wrote]] back").
- A vs O: a claim attributed to someone is A; the speaking itself as the event is O. Naming is O whoever does it,
  the authors naming their own tools included. Talk between non-model participants (people, scripts, bots)
  narrated as an event is O, even when the line does not show the listener.
- X also covers *confirm* = verify, *inform* = shape or influence, label words (*measured*, *predicted* values), and
  *maintain*, *answer* or *add* in non-communication senses. If the subject is not a speaker or a source of a
  claim, and nothing is communicated to anyone, it is X.
- Software that is not a language model: instructing or configuring it is X. If the tool may be a language
  model, code ? with a note.
- Passives: code by where the claim comes from. An agentless passive that presents a claim as other people's
  (*it has been suggested / reported that*) is A; one that directs the reader (*it should be noted that*, *as
  described above*) is B. Only when the line cannot show which, code ?.
- Speaker unclear: code from the line as shown. A visible quotation cue (a quotation mark next to the verb, or a
  reporting frame) means someone else's words: A. With no visible cue, a first-person claim is B in Anthropic's
  articles; in a press release an *I* is A (an institution does not say *I*), and a *we* is A unless the line
  shows the institution speaking for itself (B).
- The text is tokenised: *ca n't* = can't, `` and '' are opening and closing quotation marks.

*Version 1 → 2:* C and D → M; E, F and H → O; G → X. A and B unchanged.
*Version 2.1 (2026-12-05, the author's decision, after reading rows 1-50 and coding some of them):* own text vs
other documents; non-human sources; three kinds of model; naming is O; wider X; software that is not a language
model; passives; speaker unclear by corpus; a corpus column added to the sheet. Rows 1-50 are therefore the
development set; rows 51-75, coded by both with these rules frozen, are the held-out test. Claude recodes
rows 1-75 under 2.1 before the author codes the test rows.
*Version 2.2 (2026-12-05, the author's decision, AFTER the test on rows 51-75):* a language model writing an
artefact is O, its reply is M (the O example and M's definition contradicted each other; found with id 1); talk
between non-model participants narrated as an event is O, listener shown or not (id 38). It does not change the
reported agreement.
