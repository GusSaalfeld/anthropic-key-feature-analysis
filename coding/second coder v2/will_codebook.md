# Codebook: *will* (prediction modals) - short version 2.1 (2026-12-03, after the pilot)

Code the `[[modal]]` (will, would, shall, 'll, 'd). Read the whole line. One code per line.
Used for theme 6 (stance expressing forecasts, plans and suppositions): the share of S.

| Code | Test | Example |
|---|---|---|
| **S** stance | The writer says something about a time or world that is not real yet: a forecast, a plan or promise, or a supposition about what might happen. | "AI [[will]] transform science"; "we [[will]] release the data"; "a city-wide outage [[would]] cost millions" |
| **D** description | The writer reports how something behaves or what happened, as fact; uses *would* for a fixed baseline, measure or set-up; or signposts what the text itself does. | "the model [[will]] refuse such requests" (= refuses); "the bridge she designed [[would]] stand for a century" (= stood); "chance [[would]] give 25% on a four-option quiz"; "in the next section we[['ll]] define three terms" |
| **R** reported | Someone else's own words: inside quotation marks, or a prompt, transcript or model output. | The model replied: "I [[will]] not help with that." |
| **X** not this feature | Not a prediction modal. | "she[['d]] already left" ('d = had) |
| **?** unsure | Write a note. | |

**Rules**
- Check R and X first.
  - The texts write quotation marks as `` (open) and '' (close). A quotation can open in an earlier sentence.
  - Indirect speech is the writer's wording, not R: "Smith says the method [[will]] spread" is coded S or D by content.
- S vs D: ask whether the writer is saying something about a time or world that is not real yet.
S when the would imagines something that doesn't exist or might happen.
D when it sets a baseline, a measure or a method ("the time a person would need to fill in the form").

  - If "whenever", "always" or "typically" fits without changing the point, code D: habits, how a system works,
    past habits ("each morning they [[would]] ...") and later events in a past story.
  - If "in future", "we intend to" or "if ..." fits, code S: forecasts, plans and promises, and imagined cases.
  - Hypothetical *would*: S when it imagines something that does not exist or might happen; D when it sets a
    baseline, a measure or a method ("the time a person [[would]] need to fill in the form").
  - *We'll* about the text itself (naming, defining, showing, walking the reader through) is D: it is done in the text.
  - If both fit, or neither does, code ? with a note.

*Version 1 → 2:* P, I and H → S. D, R and X unchanged. The S vs D test was rewritten on 2026-12-03, before any
second coding: the tense swap became the "not real yet" question with fit-in checks.
*Version 2.0 → 2.1 (after the pilot, rows 1-74, kappa 0.46):* rules added for quotation marks, indirect speech (coded
by content, no longer R), hypothetical *would* (baselines and set-ups are D) and text-guiding *we'll* (D). Examples
replaced where they resembled sheet items. These change the version 1 boundaries, so Claude recodes rows 75-150.
