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

1. [Using the quiz](Using-the-quiz.md)
2. [Quality and accuracy](Quality-and-accuracy.md)
3. [Study resources](Study-resources.md)
4. [Repository layout](Repository-layout.md)
5. [How the build works](How-the-build-works.md)
6. [Editing questions](Editing-questions.md)
7. [The quiz page](The-quiz-page.md)
8. [Pictures and study notes](Pictures-and-study-notes.md)
9. [Publishing](Publishing.md)

## Quality in one paragraph

Every question is written from ICBC's *Driving Commercial Vehicles* guide and cites the guide page. Every answer key and number was checked against the guide, twice. The project is unofficial, ICBC has not reviewed it, and the real test may word things differently. Details: [Quality and accuracy](Quality-and-accuracy.md).
