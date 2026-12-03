---
name: round-report
description: Turn a run of deliveries.py into a van-round report that Sam can check by hand. Use when I ask to report, show, explain or save a van round, or when you give Sam a plan. Not for choosing a plan, and not for running deliveries.py.
---

# Report a van round to Sam

Write the report with these headings, in this order: `## Options` (at most two), `## Final round` (steps 1 to 8
for the round you choose), `### Assumptions` (step 9), and last the `Stopped because:` line (step 10).

1. Take the JSON of the run you report, and its line `run <n> of 12`. If you are not sure which run, say which
   one you chose and why. Do not run deliveries.py again just to write the report.
2. Write the plan you ran, as JSON, on one line.
3. One line per van, in clock order, for example:

   `Van 1: Station 07:30, Campus 08:00, Harbour 08:50 (waits 10 min), Hilltop 09:45, Mall 10:10, back 10:50.`

   Write a trip home as `home to reload <clock time>`, and add `(<n> min late)` to a late stop.
4. One line: `Feasible: yes` or `Feasible: no`. If no, name each cause apart, with its number:
   late minutes (which café), over the shift (minutes), bags over (how many). Never say "time warp".
5. One line: the cost in ₪, the overtime in minutes, and the time the last van is back.
6. One line for every café that is not served: how it gets its beans tomorrow, or that it does not.
7. A table of Sam's rules, one row for each rule in Sam's message and in `docs/sam-notes.md`:

   | Sam's rule | pass / fail / assumption | where it is written (file:line) |

8. One hand check Sam can do: the first stop's clock time, worked out from `docs/van.md` and the
   driving minutes in `docs/cafes.md`.
9. A section `### Assumptions`: one line for each choice you made without Sam's OK (two notes that disagree, a
   rule that needs Sam's OK, a number no doc gives). Each line: the assumption, the doc lines it rests on
   (file:line), and what changes in the plan if Sam decides otherwise. If you made none, write `None.`
10. One line: `Stopped because:` and one of `the plan passes every rule`, `the run budget is used up`, or
    `the autopilot limit was reached`.

Use the words in `GLOSSARY.md`. Do not edit, create or delete any file, unless I ask you to save the
report. Then write only the file I name, with the create or edit tool, not with a shell command.
If that file is already there, add the new report at the end, under the heading I give; keep what is there.
