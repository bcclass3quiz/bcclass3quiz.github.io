# BC Class 3 Knowledge Test Practice

## ▶ [Start the practice quiz](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/)

**https://jverhaegh-debug.github.io/bc-class3-knowledge-test/** (works on any phone, no account needed)

**Study notes:** [Quick cheat sheet](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/cheat-sheet.html) for experienced drivers · [Study guide](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/study-guide.html) for newcomers

**More resources:** [official ICBC guide and forms, other practice tests, safety links](#other-study-resources)

Free, open-source practice quiz for the **British Columbia Class 3 learner's knowledge test**: the quiz and study material you need to get your Class 3 learner's licence.

- 475 multiple-choice questions covering all the Class 3 study chapters of ICBC's *Driving Commercial Vehicles* guide: 1, 2, 3, 4, 5, 7, 8, 9, 10 and 11, including air brakes
- Every answer explains why, and gives the guide page to read
- Signs, traffic lights, lane signals and road lines shown as pictures
- No near-duplicates in one quiz, and topics you haven't had yet come up first, so repeated quizzes work through the whole bank
- A 35-question mock test with a weighted chapter mix (editable in `tools/mock-test.json`) and easier air brake questions: no feedback until the end, scored against the 80% pass mark
- A results dashboard with your score against the 80% pass mark, a by-chapter breakdown and what to focus on next
- Weak-spot practice, flag or skip a question, keyboard shortcuts (A–D, Enter), score history and resume where you left off. All saved only in your browser
- One small HTML file: works on a phone, works offline, no account, no tracking

## About this project and its quality

This is a free study aid for people preparing for the B.C. Class 3 learner's knowledge test. It was created together with Claude, an AI assistant from Anthropic (using the Opus and Sonnet models). It supports your studying and is not the real test. The aim is that anyone who works through it understands the material and doesn't just memorise answers.

**How the questions were checked**
- Every question is written from ICBC's *Driving Commercial Vehicles* guide and cites the guide page to read.
- All 475 questions were rewritten to standard multiple-choice rules. The right answer is not the longest one. Wrong options are plausible but clearly wrong. There are no "all of the above" options and no trick wording.
- Every chapter was then reviewed a second time against the guide text. We checked that each answer key is correct, that numbers match the guide, and that no question has two defensible answers. Where a wrong option was partly true, we replaced it.

**What it can't promise**
- It isn't official and ICBC hasn't reviewed it. The real test may word things differently, and rules and numbers change, so always check the current guide.
- Mistakes can still slip through. If you find one, open an issue with the question ID (like `C05-012`) and the guide page, and we'll fix it.

> **Unofficial.** This project is not produced or endorsed by ICBC. Always study the current official guide; rules and numbers change.

## Other study resources

These are resources we found useful while building this project. None of them are part of it, and the sites outside ICBC are unofficial.

**Official (ICBC and the B.C. government)**
- [Driving Commercial Vehicles](https://icbc.com/driver-licensing/driving-guides/Driving-commercial-vehicles): ICBC's guide for Classes 1 to 4, the air brake endorsement and the heavy trailer endorsement. The test is written from this guide.
- [MV2930 Trip Inspection Report](https://partners.icbc.com/assets/456havu9MyrvqJcgmVbvb3/mv2930.pdf): the blank pre-trip form. Practise filling it in.
- [MV2933 pre-trip inspection results](https://partners.icbc.com/assets/2rf6qvXGkoxQjuHMI8Z1kj/mv2933.pdf): the score sheet the examiner uses for the Class 1 or 3 pre-trip.
- [MV2931 road test scoring form](https://partners.icbc.com/assets/QfVdzooMLhnFsJVZNSIqR/mv2931.pdf): how the road test is scored.
- [ICBC towing guide](https://www.icbc.com/assets/en/UElaCZzewJf97eCStvjIa/towing-trailer-full-guide.pdf): written for recreational trailers, but useful for coupling, the tug test and trailer brakes.
- [Motor Vehicle Act Regulations, Division 6](https://free.bcpublications.ca/civix/document/id/complete/statreg/26_58_03): the actual brake rules for trucks and trailers.

**Practice tests**
- [Valley Driving School practice tests](https://valleydrivingschool.com/additional-training-practice-tests): Class 3, Code 20 (heavy trailer), air brake and signs tests. The best of the driving school sites we checked.
- [Valley Driving School: Code 20 information](https://www.valleydrivingschool.com/heavy-trailer-endorsement-code-20): what the heavy trailer endorsement involves.
- [tests.ca Class 3 practice tests](https://tests.ca/british-columbia/bc-class-3-commercial-licence-practice-test-6): free tests and a large "marathon" test. Has ads and a paid upgrade.

**Safety and how-to**
- [DriveSmartBC: The Trailer Tug Test Revisited](https://drivesmartbc.ca/towing/trailer-tug-test-revisited): plain-language advice from a retired traffic constable.
- [WorkSafeBC: Trailer loads can shift, resulting in fatalities](https://www.worksafebc.com/en/resources/health-safety/hazard-alerts/trailer-loads-can-shift-resulting-in-fatalities?lang=en): a hazard alert on load shift.
- [WorkSafeBC: Hazards of driving trucks and trailers with live loads](https://www.worksafebc.com/en/resources/health-safety/hazard-alerts/stability-handling-hazards-driving-trucks-with-live-loads): liquid loads that slosh.
- [Road Safety at Work: vehicle inspections](https://roadsafetyatwork.ca/resource/tool-kit/vehicle-inspections-and-maintenance): a pre-trip video and checklist (the checklist is for light vehicles).

Know a good resource? Open an issue or a pull request.

## Use it

- **Online:** [jverhaegh-debug.github.io/bc-class3-knowledge-test](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/)
- **Offline:** download `docs/index.html` and open it in Safari, Chrome or Firefox. (Email and file-preview apps may show the page without running it; open it in the browser instead.)

Pick chapters, pick how many questions, and go. At the end you can review and retry the ones you missed. With "New topics first" on, each quiz draws topics you haven't seen yet; once you've seen them all, the cycle starts over (the page remembers this in your browser).

## Repository layout

| Path | What it is |
|---|---|
| `study-notes/` | Quick cheat sheet and newcomer study guide (Markdown; built into pages in `docs/`) |
| `questions/ch01.txt` ... `ch11.txt` | The question bank, plain text, one file per chapter (see `questions/README.md`). These are the files to edit. |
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

## How it works

See the [project wiki](wiki/Home.md) for how the build, the question files and the quiz page fit together.

## Contributing

Found a wrong answer or an outdated rule? Open an issue with the question ID (shown under each explanation, e.g. `C03-006b`) and the guide page. Pull requests are welcome; please write questions in your own words, never copy text from the guide or other practice tests.

## Licence

- Code: MIT (`LICENSE`)
- Questions and study notes: CC BY-SA 4.0 (`LICENSE-CONTENT`)
