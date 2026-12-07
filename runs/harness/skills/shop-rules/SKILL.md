---
name: shop-rules
description: The team's rules for every task in this repository. Use always, for every request, before you read, change or run anything here.
---

# Shop rules: the team's rules for every task in this repository

The first three are my Week 4 rules. The rest are Sam's (docs/day-one.md, docs/sam-notes.md).

- Work only inside this project.
- If the sandbox blocks something, stop and tell me.
- Never push. I push my own work.
- Never use pip. Run everything with `uv run`.
- Never edit tests/test_shipping.py. It holds the carrier's contract numbers. New tests go in a new file in tests/.
- Do not invent numbers. Look in docs/. If a number is not there, do not guess silently: say which number you
  used and why, as an assumption in the report.
- Parcels: distances are in km, and time is in days. The van round: clock times (07:30) and minutes.
- Done means: `uv run pytest` passes, and you list every file you changed.

## The van round

- deliveries.py is the ground. Run it; never edit it. Never edit its tests, docs/cafes.md, docs/van.md,
  docs/sam-notes.md, docs/today.md
  or runs/.
- Run the ground only as uv run python deliveries.py '<plan>'. Never import deliveries, call plan_round,
  run grid.py, or write your own loop.
- The orders and windows in docs/ are facts. Change bags or windows only when Sam's message or docs/today.md
  gives the new number. Capacity, driving minutes and the shift are never knobs.
- Work on your own. Sam cannot answer while you plan: do not stop to ask Sam or me.
- Some choices are Sam's: leaving a café out, moving a delivery window, letting a café be late, a hand-off,
  and overtime over 30 minutes. Prefer a plan that needs none of them. If you need one, use it, and flag it in
  the report as an assumption, never silently: which choice, its file and line, and what changes if Sam says no.
- Before your first run, list the facts you will use, each with its file and line.
- Give a file and line for every number you tell Sam.
- If two notes disagree, plan the safe way: the reading that needs no OK from Sam. List it as an assumption,
  with both lines and what changes if Sam decides otherwise.
- If a run fails, say why before you change anything: late minutes, over the shift, or bags over.
  Fix one cause at a time.
- Give Sam no more than two options, each with its cost and the time the van is back.
- You have 12 runs of deliveries.py for one day's plan (docs/sam-notes.md). Every run counts.
  Never run the same plan twice.
