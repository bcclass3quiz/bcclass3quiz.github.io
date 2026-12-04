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

## Reporting problems

Open an issue with the question ID (shown under each explanation, e.g. `C03-033b`) and the guide page. Pull requests are welcome.
