# Publishing

The website is GitHub Pages, serving the `docs/` folder of the `main` branch.

## One-time setup (repo owner)

In the repository on GitHub: **Settings → Pages → Build and deployment**, choose **Deploy from a branch**, branch `main`, folder `/docs`, then save. The site appears at the address shown on that page.

## Releasing a change

1. Edit the source files (questions, template, study notes).
2. Run `python3 tools/build.py`.
3. Check the result in a browser.
4. Commit the source files **and** the files in `docs/`, then push to `main`.
5. Pages updates a minute or two after the push.

## Licences

- Code (`tools/`): MIT, see `LICENSE`.
- Questions and study notes: CC BY-SA 4.0, see `LICENSE-CONTENT`.

Each release is one squash commit on `main` with the version in its title (for example `v1.1.3: ...`). Raise `VERSION` in `tools/quiz-template.html` with every change; versions continue in the `1.1.x` range. The repo owner tags the release on GitHub.

## Reporting problems

- **A question:** the Report button on the question (ID filled in), or an issue using the *Problem with a question* template.
- **Bugs, suggestions and questions about the quiz:** the feedback button in the quiz's top bar, the link at the bottom of the study pages, or an issue using the *Bug, suggestion or question* template.

Reports from the quiz can be sent as a GitHub issue or by email (to the address in `MAIL` in the template). Pull requests are welcome.
