# Pictures and study notes

## Pictures (signs, signals, road markings)

The pictures are simple original drawings of standard shapes and colours. They are not copies of any guide's artwork.

- `tools/make_pics.py` draws them as SVG files into `tools/pics/`.
- To add one, add an entry in `make_pics.py` (`pics["sign-name"] = ...`), run it with `python3 tools/make_pics.py`, then use `IMG: sign-name` in a question and rebuild.
- You can also drop your own SVG into `tools/pics/` and use its file name.
- Flashing lights are animated inside the SVG, so they work with no extra code.

## Study notes

The cheat sheet and study guide are Markdown files in `study-notes/`:

| File | Becomes |
|---|---|
| `quick-cheat-sheet.md` | `docs/cheat-sheet.html` (for experienced drivers) |
| `study-guide.md` | `docs/study-guide.html` (for newcomers) |

Each `## Heading` becomes a chapter section with an entry in the side menu, and the first line (`# Title: Subtitle`) becomes the page heading. Links between the two notes (`study-guide.md`, `quick-cheat-sheet.md`) are rewritten to the HTML pages by the build.

Rebuild after editing, and commit the files in `docs/`.
