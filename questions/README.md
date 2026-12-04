# Question files

One file per chapter. Edit the file for the chapter you are changing, then run `python3 tools/build.py`.

| File | Chapter |
|---|---|
| `ch01.txt` | 1: Getting your licence |
| `ch02.txt` | 2: Braking and stopping |
| `ch03.txt` | 3: Basic driving skills |
| `ch04.txt` | 4: Fuel-efficient driving |
| `ch05.txt` | 5: Trucks and trailers |
| `ch07.txt` | 7: Hours of service |
| `ch08-09.txt` | 8 and 9: Air brakes |
| `ch10.txt` | 10: Pre-trip inspections |
| `ch11.txt` | 11: Signs, signals and road markings |

The build stops with an error if a question is in the wrong file, the chapter in its header doesn't match its ID, or it has a missing answer or explanation, a number of options other than four, or duplicate options. Every question also needs a `LEVEL: basic|standard|hard` line after `WHY:` (see `wiki/Editing-questions.md` for what the three levels mean), and a `TOPIC:` line after `LEVEL:` naming its study guide section.

## IDs

- `C05-012` is chapter 5, question 12.
- `C05-012b`, `C05-012c` are variants of `C05-012` that test the same fact another way. The quiz draws at most one question from each group.
- Use `LINK: C10-008` to put two questions about the same fact in one group.

## The third field in the header line

Says where the question came from: `guide review Qn` (based on a review question at the end of that chapter), `variant of ...`, `own` (written from the chapter text), `own (gap check)` (written to fill a topic gap) or `own (picture)` (a sign, signal or road marking).
