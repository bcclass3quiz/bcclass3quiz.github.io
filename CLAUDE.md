# CLAUDE.md: quick map for working on this repo

Practice quiz for the **BC Class 3 learner's knowledge test**, built from ICBC's *Driving Commercial Vehicles* guide. Live at https://jverhaegh-debug.github.io/bc-class3-knowledge-test/ (GitHub Pages serves `docs/` on `main`). The product is finished; work is mostly bug fixes and question corrections from user reports. The wiki (`wiki/`) has the full detail; this page is the short version.

## Build and test

```
pip install markdown playwright && python3 -m playwright install chromium   # once
python3 tools/build.py        # checks questions, writes docs/index.html, study-guide.html, cheat-sheet.html
python3 tools/test_quiz.py    # 40 browser tests of the built page; all must pass
python3 tools/test_quiz.py report_by_email -v   # one test, full error
```

Never edit `docs/` by hand. Commit source files and the rebuilt `docs/` together. Pushing does not run the build.

## Where things are

| Path | What |
|---|---|
| `questions/ch*.txt` | The questions, one file per chapter (format in `questions/README.md` and `wiki/Editing-questions.md`) |
| `study-notes/study-guide.md` | Study guide; each `###` section is a topic that questions link to (`TOPIC:`) |
| `study-notes/quick-cheat-sheet.md` | Cheat sheet |
| `tools/quiz-template.html` | The whole quiz page: CSS, then one `<script>`; the build injects data at `/*__DATA__*/null` |
| `tools/build.py` | Validates and builds everything; chapter names in `CHAPTERS` / `CH_FILE` |
| `tools/mock-test.json` | Mock test size and chapter mix |
| `tools/renamed.json` | Old question ID → new ID, so saved progress carries over |
| `tools/make_pics.py`, `tools/pics/` | SVG pictures for sign and road-line questions |
| `tools/test_quiz.py` | Playwright tests (one function per test, `@test` decorator, `Ctx` helper) |

## The quiz script (`tools/quiz-template.html`), top to bottom

Search by function name; the file is large, so read only the part you need.

- **Settings and saved data:** `VERSION`, `store` (localStorage, keys `c3q.*`), `COUNTS`, `loadSettings()`, `settings`, `stats`, `flags`, `hist`, `run`.
- **Popups:** `MAIL`, `toast()`, `copyReport()`, `openReport(q)` (per question), `openFeedback(from)` (bugs, ideas), `openSettings()` (gear: chapters and session size). All use `#rep` / `.repcard`; keys are ignored while `#rep` exists.
- **Resume:** `persist()`, `savedRun()`, `recordRun()`.
- **Menu:** `start(tab)` shows `home()`, `mockTab()` or `progress()`.
- **Mock test unlock:** `READY` thresholds, `readiness()`, `pathCard()`, `lockedMockCard()`, `startMock()`, `buildMockPool()`.
- **Study session:** `studySession()` (uses `settings`), `sessionLabel()`.
- **Daily goal:** `GOAL`, `daily`, `countToday()`, `streak()`.
- **Quiz flow:** `begin(list, mock)`, `ask()`, `toggleFlag()`, `skip()`, `answer()`, `next()`, `finish()` (results, `PASS`).

CSS uses variables (`--acc`, `--ink`, `--card`, `--line`, `--mute`, `--ok`, `--bad`, `--warn`, ...) with light and dark mode from `prefers-color-scheme`.

## Rules

- **Accuracy first.** Every question and answer must match the guide (`drive_commercial_veh_full.pdf`, kept in the Claude project, not the repo). Write in our own words; never copy guide text or other practice tests.
- **Propose before changing.** Tell the owner (Jan) the finding and the planned change, and wait for approval. Merge only when he says so.
- **Question IDs are saved progress.** Never reuse an ID; a rename needs an entry in `tools/renamed.json`. Questions sharing a number (`C05-012`, `C05-012b`) are one topic group.
- **Mock test:** no review aids (topic, study guide links, right/wrong) while it runs. The small red "Report a problem" link is allowed, but its popup and email must not reveal the topic or the answer.
- **Versions:** raise `VERSION` in the template for every app change, in the `1.1.x` range. Docs-only changes don't need a new version.
- **Releases:** one squash commit per release on `main`, titled `v1.1.x: ... (#PR)`. Open PRs with `gh api repos/jverhaegh-debug/bc-class3-knowledge-test/pulls` (`gh pr create` doesn't work in Claude sessions).
- Reports arrive by email (to `MAIL`) or as GitHub issues; the quiz has no GitHub sending.

## Planned

Before the next feature round, split `tools/quiz-template.html` into smaller source files (for example `src/style.css` and `src/js/*.js` by area) that `build.py` joins back into the single `docs/index.html`, with tests split to match. Do it first, as a change with no behaviour difference, checked by the existing tests.
