---
name: aoc-day
description: Set up an Advent of Code day from its puzzle page on adventofcode.com - writes README/NN.md and its README.md link, examples/NN.txt, inputs/NN.txt, the DayNN.cs stub, and the Program.cs entry. Use when the user asks to set up or start a day, or for the puzzle README / write-up / example / input for a day, or to refresh the README after solving a part (to pick up Part Two and the answers).
argument-hint: "[day]"
---

# Set up an AoC day

`aoc_day.py` (next to this file) does the work; don't hand-write what it generates.

| File | Behaviour |
|---|---|
| `README/NN.md` | Puzzle page as Markdown. Regenerated on every run (overwrites hand edits). |
| `README.md` | Adds/updates `- [NN - Title](./README/NN.md)`. |
| `examples/NN.txt` | First `<pre>` block in Part One. Created only if missing. |
| `inputs/NN.txt` | Downloaded with the session cookie. Created only if missing (gitignored). |
| `DayNN.cs` | Solution stub. Created only if missing. |
| `Program.cs` | `new DayNN("Day NN: Title", "NN.txt", "NN.txt", "", "")` in day order. Added only if missing. |

During the event, `.github/workflows/setup-day.yml` runs this script with `--ci` at unlock time and commits everything but the input. So after a `git pull` the day is usually set up already, and a local run just downloads `inputs/NN.txt` (and later refreshes the README for Part Two).

1. Run from the repo root, with the day if the user gave one (defaults to today's puzzle, US Eastern):
   ```
   python3 .claude/skills/aoc-day/aoc_day.py [DAY]
   ```
   Rerunning is safe: it refreshes the README and skips everything that exists. That is how Part Two and the answers get added after a solve.
2. If it warns about the session cookie, the page was fetched logged out: Part One only, no answers, no input. Tell the user to set `AOC_SESSION` in their shell profile, or save the adventofcode.com `session` cookie to `~/.config/aocd/token`, then rerun. Never print, echo, or commit the cookie.
3. Read the generated `README/NN.md` and fix only real conversion problems (an odd list, emphasis running across words, markup the converter doesn't know).
4. If `examples/NN.txt` was created, check it against the README: it should be the example *input*, not a diagram of an intermediate state or a fragment. If the first block was the wrong one, replace the file with the right block. If Part Two introduces a different example, tell the user rather than overwriting (a day takes one example file).
5. Run `dotnet build -v q` to confirm the new stub compiles.
6. Report what the script did and `git status --short`. Don't commit: the user commits with their solution as `Day NN: Part 1` / `Day NN: Part 2`.

## README format

- `# --- Day N: Title ---`, then `## --- Part One ---` (on day 1, after the event intro that ends "Good luck!"), and `## --- Part Two ---` once unlocked.
- `<em>` → `*text*`; highlighted values `<code><em>x</em></code>` → `` *`x`* ``; examples → fenced code blocks; links made absolute.
- Answers become hidden comments, `<!-- Your puzzle answer was X. -->`, followed by AoC's "...complete!" star line.
