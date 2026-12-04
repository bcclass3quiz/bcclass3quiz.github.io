# Editing questions

Questions are plain text, one file per chapter in `questions/` (see `questions/README.md` for the file list).

## The format

```
[C05-012] Chapter 5 | Guide p.97 | own
Q: The question
A) choice
B) choice
C) choice
D) choice
ANSWER: B
WHY: Short explanation shown after answering.
LEVEL: standard
TOPIC: Spring parking brakes
```

- `C05-012` is chapter 5, question 12. The number just has to be unique within the chapter.
- The quiz shuffles the order of the four choices every time, so `ANSWER` is the letter in the file, not on screen.
- The third header field says where the question came from: `guide review Qn`, `variant of ...`, `own`, `own (gap check)` or `own (picture)`.

## Topic (`TOPIC:`)

Every question needs a `TOPIC:` line right after `LEVEL:`. It is the exact name of a `###` section in `study-notes/study-guide.md` for that chapter (without the page note, so `Daily limits`, not `Daily limits (p.134)`). The quiz shows it on the question, and links the section from the review after a quiz. The build stops if the section doesn't exist. If a question is about something the study guide doesn't cover yet, add a short section or bullet to the study guide first. Chapters 8 and 9 share one file, so the section can be from either chapter.

## Difficulty (`LEVEL:`)

Every question needs a `LEVEL:` line right after `WHY:`. It is one of `basic`, `standard` or `hard`:

- **basic**: one well-known fact or plain common sense, with clearly wrong options.
- **standard**: a specific rule or term from the guide that you would know after reading it once.
- **hard**: an exact number or limit, an answer with several steps, or wrong options close to the right one.

The labels are the author's judgment, not measured difficulty. Variants (`b`, `c`, `d`) are rated separately. The build stops if a `LEVEL:` is missing or has any other value.

## Optional lines

- `IMG: sign-stop` shows `tools/pics/sign-stop.svg` with the question.
- `LINK: C10-008` puts two questions about the same fact in one group, so they never appear in the same quiz.

## Variants

`C05-012b`, `C05-012c` test the same fact another way. They share a group with `C05-012`, and the quiz draws at most one of the group. If a variant tests a different fact, give it its own number instead.

## Changing an ID

The quiz saves each person's history and flags under the question ID. If you change an ID, add `"old": "new"` to `tools/renamed.json` so the quiz copies their history across. Never reuse an old ID; the build stops if you do.

## Adding or fixing a question

1. Open the file for the chapter and find the question by its ID.
2. Edit it, or copy a block to add one with a new ID.
3. Run `python3 tools/build.py`. Fix anything it reports.
4. Open `docs/index.html` in a browser and try the question.
5. Commit the question file and the rebuilt `docs/`.

Write questions in your own words. Never copy text from the guide or from other practice tests.

## The checklist for a good question

These are the rules the whole bank was rewritten to, and the checks used in the review.

- The answer key is correct according to the guide, and the guide page is right.
- Numbers match the guide exactly.
- Exactly one option is defensible. If a wrong option is partly true according to the guide, replace it with a clearly false one.
- The correct answer isn't the longest, and the options are about the same length and style.
- No "all of the above", no "none of the above", no trick wording and no double negatives.
- The explanation says why the answer is right and, where useful, why a tempting wrong one is wrong.
