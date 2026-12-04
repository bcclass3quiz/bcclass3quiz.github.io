# Repository layout

| Path | What it is |
|---|---|
| `questions/ch01.txt` ... `ch11.txt` | The question bank, plain text, one file per chapter (see `questions/README.md`). These are the files to edit. |
| `study-notes/` | Quick cheat sheet and newcomer study guide (Markdown; built into pages in `docs/`) |
| `CLAUDE.md` | Short map of the repo, build and test commands, and the rules, for Claude sessions and new contributors |
| `tools/quiz-template.html` | The quiz page (HTML, CSS, JavaScript) without data |
| `tools/build.py` | Checks the question files and builds the quiz page |
| `tools/mock-test.json` | The chapter mix for the 35-question mock test |
| `tools/renamed.json` | Old question IDs and their new IDs, so saved progress carries over (see [Editing questions](Editing-questions.md)) |
| `tools/test_quiz.py` | Automated tests for the built quiz page (see [The quiz page](The-quiz-page.md#tests)) |
| `tools/make_pics.py` | Draws the pictures (SVG) into `tools/pics/` |
| `tools/pics/` | The pictures used by questions (signs, signals, road lines) |
| `docs/` | The built quiz (`index.html`), cheat sheet and study guide, served by GitHub Pages. Never edit by hand. |
| `wiki/` | These pages |
| `.github/ISSUE_TEMPLATE/` | Issue forms: *Problem with a question* and *Bug, suggestion or question* |

After editing questions or study notes, rebuild with `python3 tools/build.py`.
