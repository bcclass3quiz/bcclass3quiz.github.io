# BC Class 3 Knowledge Test Practice

## ▶ [Start the practice quiz](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/)

**https://jverhaegh-debug.github.io/bc-class3-knowledge-test/** (works on any phone, no account needed)

**Study notes:** [Quick cheat sheet](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/cheat-sheet.html) for experienced drivers · [Study guide](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/study-guide.html) for newcomers (both print well)

Free, open-source practice quiz for the **British Columbia Class 3 learner's knowledge test** (and the code 20 heavy trailer endorsement material that overlaps it).

- 421 multiple-choice questions covering the Class 3 study chapters of ICBC's *Driving Commercial Vehicles* guide: 1, 2, 3, 4, 5, 7, 10 and 11, plus a few air brake basics
- Every answer explains why, and gives the guide page to read
- Signs, traffic lights, lane signals and road lines shown as pictures
- No near-duplicates in one quiz, and topics you haven't had yet come up first, so repeated quizzes work through the whole bank
- One small HTML file: works on a phone, works offline, no account, no tracking

> **Unofficial.** This project is not produced or endorsed by ICBC. Always study the current official guide; rules and numbers change.

## Use it

- **Online:** [jverhaegh-debug.github.io/bc-class3-knowledge-test](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/)
- **Offline:** download `docs/index.html` and open it in Safari, Chrome or Firefox. (Email and file-preview apps may show the page without running it; open it in the browser instead.)

Pick chapters, pick how many questions, and go. At the end you can review and retry the ones you missed. With "New topics first" on, each quiz draws topics you haven't seen yet; once you've seen them all, the cycle starts over (the page remembers this in your browser).

## Repository layout

| Path | What it is |
|---|---|
| `study-notes/` | Quick cheat sheet and newcomer study guide (Markdown; built into pages in `docs/`) |
| `questions/class3-questions.txt` | The question bank, plain text. This is the file to edit. |
| `tools/quiz-template.html` | The quiz page (HTML, CSS, JavaScript) without data |
| `tools/build.py` | Checks the question file and builds the quiz page |
| `tools/make_pics.py` | Draws the pictures (SVG) into `tools/pics/` |
| `docs/index.html` | The built quiz, served by GitHub Pages |

## Question format

```
[C05-012] Chapter 5 | Guide p.97 | own
Q: The question
A) choice
B) choice
C) choice
D) choice
ANSWER: B
WHY: Short explanation shown after answering.
```

`C05-012b`, `C05-012c` are variants testing the same fact another way; the quiz can draw just one per group. Two optional lines:

- `IMG: sign-stop` shows the picture `tools/pics/sign-stop.svg` with the question.
- `LINK: C10-008` puts two questions about the same fact in one group, so they never appear in the same quiz (variants like `b` and `c` are grouped automatically).

The pictures are original drawings of standard sign shapes and colours, made by `tools/make_pics.py`. Edit or add drawings there and run it, or drop your own SVG into `tools/pics/`.

After editing questions or study notes, rebuild:

```
python3 tools/build.py
```

The build stops and lists problems (missing answer, wrong number of choices, duplicate ID) instead of producing a broken quiz.

## Contributing

Found a wrong answer or an outdated rule? Open an issue with the question ID (shown under each explanation, e.g. `C03-006b`) and the guide page. Pull requests are welcome; please write questions in your own words, never copy text from the guide or other practice tests.

## Licence

- Code: MIT (`LICENSE`)
- Questions and study notes: CC BY-SA 4.0 (`LICENSE-CONTENT`)
