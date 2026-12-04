# Using the quiz

**Online:** https://jverhaegh-debug.github.io/bc-class3-knowledge-test/ (works on any phone, no account needed)

**Offline:** download `docs/index.html` and open it in Safari, Chrome or Firefox. Email and file-preview apps may show the page without running it, so open it in the browser instead.

**Study notes:** [Quick cheat sheet](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/cheat-sheet.html) for experienced drivers, and [Study guide](https://jverhaegh-debug.github.io/bc-class3-knowledge-test/study-guide.html) for newcomers.

## How to study with it

The menu at the bottom has four screens:

- **Home:** your path to the mock test, the **Study session** button, today's goal, weak spots, flagged questions and your score per chapter.
- **Practice:** pick chapters and how many questions (10, 25, 50, 100 or all) for a quiz of your own.
- **Mock test:** the 35-question practice test, once it is unlocked.
- **Progress:** weak spots, flagged questions, scores per chapter and your recent quizzes.

The easiest way to study is to press **Study session** every time. Each session is 25 questions: topics you haven't had yet come first, with up to 5 of your weak spots mixed in. Once you have seen every topic, sessions focus on the questions you have missed most.

**Daily goal:** answer 50 questions a day. The home screen shows today's count, and the streak counts the days in a row you reached the goal.

## Unlocking the mock test

The mock test is locked until you are ready for it. It unlocks when all three steps are done:

1. **Study the topics:** you have answered questions on at least 70% of the topics (318 of 453).
2. **Get 80% right:** across every question you have tried, counting your last answer to each.
3. **70% in every chapter:** at least 10 questions tried in each chapter, with 70% right.

The home, Mock test and Progress screens show each step and which chapters are holding you back. There is no way to skip this. If your scores drop below the bar later, the mock test locks again until you bring them back up.

## What's in it

- 489 multiple-choice questions covering the Class 3 study chapters of ICBC's *Driving Commercial Vehicles* guide: 1, 2, 3, 4, 5, 7, 8, 9, 10 and 11, including air brakes
- Every question shows its chapter, study guide topic and ID. Every answer explains why, gives the guide page, and links to the study guide section, which is highlighted when it opens
- After a quiz, links to the study guide sections for the questions you missed
- Signs, traffic lights, lane signals and road lines shown as pictures
- No near-duplicates in one quiz, and topics you haven't had yet come up first, so repeated quizzes work through the whole bank
- A 35-question mock test with a weighted chapter mix (editable in `tools/mock-test.json`) and easier air brake questions. There is no feedback until the end, and it is scored against the 80% pass mark
- A results screen with a by-chapter breakdown and what to focus on next
- Weak-spot practice, flag or skip a question, keyboard shortcuts (A–D, Enter, F, S), score history and resume where you left off. All of it is saved only in your browser
- Light and dark mode, following your phone or computer setting
- One small HTML file: works on a phone, works offline, no account, no tracking

## Reporting problems and sending feedback

Feedback is very welcome, and it is what keeps the questions accurate.

- **Report** (under each answer's explanation): for a problem with that question. Pick what kind of problem, say what's wrong and, if you can, how it should read. The question ID and text are filled in for you.
- **Feedback** (the speech bubble at the top, or the link at the bottom of the study pages): for bugs, suggestions, questions or anything else. The quiz version, your browser and screen size are added for you.

Both can be sent as a GitHub issue (you press Submit there; nothing is sent until you do) or by email, or copied as text. The popup closes once it has opened GitHub or your email app.

See [The quiz page](The-quiz-page.md) for how it works inside.
