# Quality and accuracy

This is a free study aid, created together with Claude, an AI assistant from Anthropic (Opus and Sonnet models). It supports your studying and is not the real test. The aim is that anyone who works through it understands the material and doesn't just memorise answers.

## How the questions were checked

1. **Written from the guide.** Every question comes from ICBC's *Driving Commercial Vehicles* guide and cites the guide page to read.
2. **Rewritten to standard multiple-choice rules.** Wrong options are plausible but clearly wrong. There are no "all of the above" options and no trick wording.
3. **Reviewed against the guide, chapter by chapter.** We checked that each answer key is correct, that numbers match the guide, and that no question has two defensible answers. Where a wrong option was partly true, we replaced it.
4. **Second review (v0.10).** Every question was checked again, and the ones flagged as unclear or arguable were re-checked by a stronger model reading as an educator and test writer. All answer keys and numbers were verified against the guide text, and none were wrong. Wording fixes were made where a careful reader could defend a wrong option.
5. **Answer cues reduced.** The right answer was the longest option in 38% of questions. It is now 35%, no key stands out by a wide margin, and the key letter is spread evenly across A to D. Picking the longest option is no longer a good strategy.
6. **Mixed topic groups split.** Questions about different facts had been grouped as if they were variants of one. 143 were renumbered so that a quiz can no longer skip a topic just because a similar-looking one was drawn. Your saved progress is carried over automatically.
7. **Gaps filled.** 14 questions were added for topics the guide covers that the bank didn't.

The build also checks the files automatically: missing answers, the wrong number of choices, duplicate IDs, broken links and missing pictures stop the build.

## What it can't promise

- It isn't official and ICBC hasn't reviewed it. The real test may word things differently, and rules and numbers change, so always check the current guide.
- Mistakes can still slip through. If you find one, press **Report** on the question (it fills in the question ID for you and sends it by email), or open an issue with the question ID (like `C05-012`) and the guide page, and we'll fix it.

## Rollback

The version before the v0.10 review is kept on the branch `backup/v0.9-before-review`.
