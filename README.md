# BC Class 3 Knowledge Test Practice

Free, open-source practice quiz for the **British Columbia Class 3 learner's knowledge test** (and the code 20 heavy trailer endorsement material that overlaps it).

- 406 multiple-choice questions covering the Class 3 study chapters of ICBC's *Driving Commercial Vehicles* guide: 1, 2, 3, 4, 5, 7, 10 and 11, plus a few air brake basics
- Every answer explains why, and gives the guide page to read
- One small HTML file: works on a phone, works offline, no account, no tracking

> **Unofficial.** This project is not produced or endorsed by ICBC. Always study the current official guide; rules and numbers change.

## Use it

- **Online:** open the GitHub Pages site for this repository.
- **Offline:** download `docs/index.html` and open it in Safari, Chrome or Firefox. (Email and file-preview apps may show the page without running it; open it in the browser instead.)

Pick chapters, pick how many questions, and go. At the end you can review and retry the ones you missed.

## Repository layout

| Path | What it is |
|---|---|
| `questions/class3-questions.txt` | The question bank, plain text. This is the file to edit. |
| `tools/quiz-template.html` | The quiz page (HTML, CSS, JavaScript) without data |
| `tools/build.py` | Checks the question file and builds the quiz page |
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

`C05-012b`, `C05-012c` are variants testing the same fact another way; the quiz can draw just one per group. An optional `IMG: name` line attaches a built-in picture (for signs, road markings and diagrams).

After editing, rebuild:

```
python3 tools/build.py
```

The build stops and lists problems (missing answer, wrong number of choices, duplicate ID) instead of producing a broken quiz.

## Contributing

Found a wrong answer or an outdated rule? Open an issue with the question ID (shown under each explanation, e.g. `C03-006b`) and the guide page. Pull requests are welcome; please write questions in your own words, never copy text from the guide or other practice tests.

## Licence

- Code: MIT (`LICENSE`)
- Questions and study material: CC BY-SA 4.0 (`LICENSE-CONTENT`)
