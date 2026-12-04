# The quiz page

The whole quiz is one file, `tools/quiz-template.html`: the layout (CSS), the quiz code (JavaScript) and a placeholder where the build inserts the questions. There is no framework and no server. It makes no network requests.

## How a quiz is chosen

When you press Start, the page:

1. Takes the questions from the chapters you ticked and shuffles them.
2. If "New topics first" is on, puts topics you haven't seen yet at the front. When you've seen every topic in the chosen chapters, the cycle starts over.
3. If "No near-duplicates" is on, keeps one question per group.
4. Cuts the list to the number you picked.

## What it saves in your browser

Everything is in the browser's local storage, under keys starting `c3q.`. Nothing is sent anywhere, and nothing is shared between devices.

| Key | What |
|---|---|
| `settings` | Your chapter ticks, question count and the two options |
| `seen` | Topic groups you have already been asked |
| `stats` | For each question, times right, times wrong, and whether the last try was right (used for weak spots) |
| `flags` | Questions you flagged |
| `hist` | Your last 20 quiz scores |
| `run` | The quiz in progress, so you can resume |

"Clear my data" on the home page erases `stats`, `flags`, `hist`, `seen` and `run`.

## Features

- **Weak spots:** questions whose last answer was wrong. They drop off once you answer them correctly.
- **Flag and skip:** a skipped question moves to the end of the quiz and doesn't count until you answer it.
- **Resume:** the quiz saves after every answer. Quit counts as finishing and clears the saved place.
- **Question ID and topic:** the question ID (for example `C05-012`) and its study guide topic show on every question. The topic is hidden in the mock test.
- **Report a problem:** the Report button opens a short form (kind of problem, what's wrong, suggested fix). "Send it on GitHub" opens a new GitHub issue with the question ID, text and the reporter's notes already filled in. The page sends nothing itself. The form explains how to make a free GitHub account, and has a "Copy the report" button for people who would rather not. Not shown in the mock test.
- **Study guide review:** after a practice quiz, "Study these sections" lists the study guide sections you missed most, and each missed question links to its section. Links open the study guide page on the website (a downloaded copy of the quiz needs a connection for this). Not shown in the mock test.
- **Keyboard:** A–D or 1–4 to answer, Enter or Space for Next, F to flag, S to skip.

## Mock test

The "Mock test" card on the start page builds a 35-question test:

- The number of questions from each chapter is set in `tools/mock-test.json`, with one question per topic group. The real test's chapter mix isn't published, so these weights are the author's estimate; change them and rebuild. A chapter can also be limited to certain difficulty levels: air brakes (chapters 8-9) currently gets 4 questions, all `basic`, to keep the mock test light on them.
- No right or wrong feedback and no running score until the end. You pick an answer and press Next. Skip, flag and the keyboard shortcuts still work, and skipped questions come back at the end.
- It is scored out of 35, so a question you never answer counts as wrong. You need 28 (80%) to pass, like the real test.
- "End test" asks for a second tap if questions are still unanswered. If you end early, the results page lists the unanswered questions without their answers (and flagged questions you never answered stay hidden too), so a test can't be used to read the answer key. Answers for questions you did answer are always shown.
- The results page shows Pass or Not yet, with a review of every question you missed. "Retry missed" then re-asks those as ordinary practice, with feedback.
- Mock tests are saved in your history with a flag, shown as dark bars on the start page, and the progress card counts how many you have taken, your best score and how many passed. A mock test in progress can be resumed like any quiz.
- There is no timer.

## The results page

- **Score ring** with a tick at the 80% pass mark, a pass or below line, and how you compare with your last 5 quizzes.
- **Tiles** for right, missed and not answered.
- **By chapter** bars for this quiz, coloured green (80% or more), amber (60–79%) or red, with a "Focus next" line for the weakest chapter when two or more chapters were asked.
- **Review** cards for what you missed and what you flagged.
- **Buttons:** Retry (the missed questions, or the whole quiz again after a perfect score), New quiz (starts at once with your last settings) and Quit (back to the start page).

The pass mark comes from ICBC's [knowledge test tip sheet](https://www.icbc.com/assets/en/4zwylo9j9OaOX2I7Q8Epat/knowledge-test-tip-sheet.pdf): the Class 2/3/4 test has 35 questions and needs 28 right (80%). The sheet also lists a 45-minute maximum, which this quiz doesn't time.

## Where to change things

The code is in the `<script>` at the bottom of the template. The main functions are `start()` (home page), `ask()` (a question), `answer()`, `next()` and `finish()` (results). The version label (`VERSION`) is near the top. The project is pre-release, so versions are `0.x` (currently `0.9`). Raise the number when you release a change.

After any change, rebuild (`python3 tools/build.py`) and try the page in a browser at desktop and phone width.
