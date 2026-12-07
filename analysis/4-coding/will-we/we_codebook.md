# Codebook: *we* (first-person pronouns) - short version 2.4 (2026-12-05)

Code the `[[pronoun]]` (I, me, my, we, us, our ...). Read the whole line. Exactly one code letter per cell;
put alternatives in the notes.
Used for theme 1 (first-hand reporting): the share of F; and theme 2 (involvement): the share of N.

| Code | Test | Example |
|---|---|---|
| **F** first-hand | The authors, their team or their organisation, in the text's own narration. | "[[we]] trained a classifier"; "[[our]] models"; "in this post [[we]]'ll cover..." |
| **N** inclusive | The writer with the reader, or people in general. | "as [[we]] saw above"; "[[we]] as a society" |
| **Q** quoted | Someone else's or a model's *I/we*, shown by a visible cue. | The participant said: "[[I]] trust it more now." |
| **X** not this feature | Not first person. | "sales in the [[US]]" |
| **?** unsure | Write a note. | |

**Rules**
- Check in this order: X first, then Q, then decide F or N. A pronoun inside someone else's words, shown by a
  visible cue, is Q, whoever it refers to.
- Q needs a visible cue: quotation marks, a reporting verb that introduces the person's own words (*said:*,
  *wrote:*, *told us:*), or a transcript
  label (*Prompt:*, *Response:*, a speaker's name and a colon, or a turn marker such as *Turn 17*). Without one,
  code who is meant; a model's or a participant's *I/we* with no cue is X.
- A quotation can open in an earlier sentence: the pronoun is Q if a closing quotation mark follows it with no
  opening mark in between. A quotation mark that only opens after the pronoun is not a cue.
- Indirect speech is the writer's wording, not Q: "…the way odors affect [[our]] brains, Smith noted" is coded
  by who is meant (here N). Q needs the person's own words: in quotation marks, after a reporting verb and colon,
  or after a transcript label.
- An institution's *we* in the text's own narration is F (a press release's university or hospital speaking for
  itself). The same pronoun inside a quoted researcher or spokesperson is Q.
- F vs N: F is the writer's side only (the authors, their team, their institution; a single author's *I*). N
  includes the reader or people at large. Code only the marked pronoun.
- Test for every F vs N case: if *the authors* fits, F; if *you and I* or *people in general* fits, N. If both
  fit and the context does not choose, code ? with a note.
- *We and others*, *we, like others*: F. The marked *we* names the writer's side; *others* is a separate group.
- Text-guiding *we*: naming what the writers do in the text (*we'll cover*, *we'll define*, *we'll share*) is F;
  taking the reader through the text (*as we'll see*, *as we saw above*) is N. Test: if *the authors* fits, F;
  if *you and I* fits, N.
- The text is tokenised: *we 'll* = we'll, *ca n't* = can't, `` and '' are opening and closing quotation marks.

*Version 1 → 2:* A and O → F. N, Q and X unchanged.
*Version 2.1 (2026-12-05, the author's decision, before the we rows were coded):* transcript labels count as a
cue for Q; a model's or participant's uncued *I/we* is X; mixed lines are coded by the marked pronoun only.
*Version 2.2 (2026-12-05, the author's decision, before the we rows were coded):* check order X, Q, then F/N;
quoted institutional *we* is Q, narrated institutional *we* is F; text-guiding *we* split into F (what the writers
do in the text) and N (taking the reader along).
*Version 2.3 (2026-12-05, the author's decision, before the we rows were coded):* turn markers count as
transcript labels; the authors / you-and-I test applies to every F vs N case, with ? when both fit; *we and
others* is F; one code per cell.
*Version 2.4 (2026-12-05, the author's decision, AFTER the held-out test on rows 51-75):* a quotation that opens
in an earlier sentence counts as a cue if its closing mark follows the pronoun; indirect speech is coded by who is
meant, as in the will codebook. It closes the two gaps the test's unsure rows exposed (ids 263, 296; also 295 in
the development set). It does not change the reported agreement; it applies to the reconciliation and the shares.
