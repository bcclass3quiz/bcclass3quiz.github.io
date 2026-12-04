# How the build works

## Running it

```
python3 tools/build.py
```

It needs Python 3 and the `markdown` package (`pip install markdown`, which is only used for the study notes).

## What it does

1. **Reads the question files.** Every `questions/ch*.txt` file, in order. It stops with an error if a chapter file is missing or an unexpected one is there.
2. **Parses and checks every question.** See the list below.
3. **Joins linked questions into groups** so the quiz never shows two questions about the same fact together.
4. **Loads the pictures** from `tools/pics/`. Only pictures that a question actually uses are included.
5. **Writes `docs/index.html`.** It takes `tools/quiz-template.html` and replaces the placeholder `/*__DATA__*/null` with all the questions, chapter names and pictures as JSON. The result is one self-contained file, which is why the quiz works offline.
6. **Builds the study pages.** It turns `study-notes/quick-cheat-sheet.md` and `study-notes/study-guide.md` into `docs/cheat-sheet.html` and `docs/study-guide.html`.

## What the checks catch

The build stops and lists the problems instead of producing a broken quiz. It reports the file and line for:

- a question in the wrong chapter file
- a header chapter that doesn't match the question ID
- a missing question text, answer or explanation
- a number of options other than four
- a missing or invalid `LEVEL:` (must be basic, standard or hard)
- a missing `TOPIC:`, or one that isn't a `###` section of the study guide for that chapter
- duplicate options in one question
- a `LINK:` to an ID that doesn't exist
- a picture name with no matching file
- a duplicate question ID

## The mock test mix

`tools/mock-test.json` holds the mock test size, how many questions come from each chapter, and optional difficulty limits. The build checks that the counts add up to the size, every chapter is listed, and each chapter has enough topics at the allowed levels.

## Nothing builds automatically

Pushing to GitHub does not run the build. After you change a question, the template or a study note, run the build and commit the files in `docs/` along with your change. If you forget, the website still shows the old version.

## Where the chapter list lives

The chapter names and the chapter-to-file map are at the top of `tools/build.py` (`CHAPTERS` and `CH_FILE`). Chapters 8 and 9 are grouped as "8-9" and share one file.
