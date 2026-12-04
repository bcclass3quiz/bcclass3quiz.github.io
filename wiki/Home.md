# Project wiki

How this project works, for anyone who wants to fix a question, add one, or change the quiz.

## The big picture

```
questions/ch*.txt ─┐
tools/pics/*.svg  ─┼─►  tools/build.py  ─►  docs/index.html        (the quiz)
tools/quiz-template.html ┘
study-notes/*.md ───────►  tools/build.py  ─►  docs/cheat-sheet.html, docs/study-guide.html
```

- You edit the **source** files on the left.
- `python3 tools/build.py` checks them and writes the **generated** files in `docs/`.
- GitHub Pages serves `docs/` as the website.

Never edit anything in `docs/` by hand. The next build overwrites it.

## Pages

1. [How the build works](How-the-build-works.md)
2. [Editing questions](Editing-questions.md)
3. [The quiz page](The-quiz-page.md)
4. [Pictures and study notes](Pictures-and-study-notes.md)
5. [Publishing](Publishing.md)

## Quality in one paragraph

Every question is written from ICBC's *Driving Commercial Vehicles* guide and cites the guide page. All questions were rewritten to standard multiple-choice rules and then reviewed a second time against the guide text. The project is unofficial, ICBC has not reviewed it, and the real test may word things differently.
