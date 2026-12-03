# Tutorial 6: Your agent meets a ground

Practice repository for the Week 6 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork to `~/Tutorial_6`, run `./setup.sh`, and follow the slides on the course tutorials page.

It is the same small web shop that ships coffee beans. Since 23 November a van also takes beans to six partner cafés
every morning. This morning van 2 failed its check and Harbour doubled its order, and Sam has a question
(`question.md`): plan tomorrow's round. You answer it with the agent you built in Week 5, `shop-helper`, and a new
tool, `deliveries.py`. That tool is the **ground**: a tested program that gives the same answer every time. The agent
proposes a plan, runs the ground, reads the result and adjusts, on its own. You watch, score its work, change one
thing in its harness, and run it again.

## Start (before class)

1. On GitHub, open `TechnionAIFluency/Tutorial_6`, press **Fork**, then **Create fork**.
2. In a terminal (Windows: the **Ubuntu (WSL)** terminal, not PowerShell), replace `<you>` with your GitHub name:

```bash
cd ~
git clone https://github.com/<you>/Tutorial_6.git
cd ~/Tutorial_6
./setup.sh
```

`./setup.sh` checks your tools, installs the ground (PyVRP, about 90 MB: do it at home, on good Wi-Fi), runs the
tests, checks the agent and its blocks, tests the lock and saves the wall's glass door. It ends with `Ready.` It is
safe to run again; in class it takes about 20 seconds.

## What is here

| Path | What it is for |
| --- | --- |
| `question.md` | **Sam's question**: the goal and when to stop. `run-loop.sh` gives it to the agent. You may tune it. |
| `setup.sh` | Sets everything up in one go. |
| `run-loop.sh` | Runs the loop: starts `shop-helper` inside the wall, on autopilot, with Sam's question. |
| `score.py` | **The scorecard**: eight checks of the last run against the run log and the docs. |
| `new-run.sh` | Keeps the last run in `runs/run-<n>/` and starts the next one with a fresh budget. |
| `deliveries.py` | **The ground.** A plan goes in, a van round with clock times comes out. Never edit it. |
| `docs/today.md` | Today's news: one van tomorrow, and Harbour needs 20 bags. |
| `docs/cafes.md`, `docs/van.md`, `docs/sam-notes.md` | The cafés, the vans and Sam's newest notes (they do not always agree with `cafes.md`). |
| `docs/tuning.md` | Your page for tuning the loop: what failed, what you changed, what happened. |
| `.github/` | Your Week 5 agent, `shop-helper`, and its blocks, finished and connected (below). |
| `runs/` | The run log (`log.jsonl`) and the runs you kept. `deliveries.py` writes the log; you commit it. |
| `grid.py` | The for-loop test: a plain loop over plans, with no language model. Your TA runs it. |
| `start-shop-helper.sh` | Starts `shop-helper` inside the sandbox (the wall), on autopilot. `run-loop.sh` uses it. |
| `tests/` | The tests. `test_round_contract.py` holds numbers checked by hand; `oracle.py` is a second ground. |
| `shipping.py`, `docs/notes.md`, … | The web shop from Week 5: parcels, transit, total wait, and Sam's day-one rules. |

## Your agent and its harness

This repository starts where Week 5 ended. All six blocks are in place and connected, and they know about the van
round. Together with Sam's question, they are the agent's **harness**: everything around the language model that
decides how it works. The model is the same for everyone; the harness is yours to tune.

This harness is a **first draft**, like the first one we wrote for this round. It works, but not perfectly: the
scorecard will show you where. Tuning it is today's exercise.

| Block | Where it lives | What it does in the loop |
| --- | --- | --- |
| 0. The agent | `.github/agents/shop-helper.agent.md` | Its job, its tools, and its skills (line 5). |
| 1. Rules | `.github/skills/shop-rules/SKILL.md` | Sam's rules: facts against decisions, work on your own and list assumptions, the run budget. |
| 2. Glossary | `GLOSSARY.md` | One word for one thing: round, stop, delivery window, late minutes, over the shift, … |
| 3. Skills | `.github/skills/glossary-check/`, `.github/skills/round-report/` | `round-report` turns a run into a report Sam can check by hand. |
| 4. The wall | `start-shop-helper.sh` | The sandbox, autopilot, and what the agent may do without asking. |
| 5. The lock | `.github/hooks/protect-contract-test.json` and `.py` | Blocks changes to the facts, the ground, its tests, the log, the question and the scorecard. |
| + The goal | `question.md` | What Sam wants, and when the agent should stop. |

## The steps

1. **Set up.** `./setup.sh` ends with `Ready.`
2. **Run the loop.** `./run-loop.sh`. When Copilot asks *Enable autopilot mode*, press **3** (below). Then take your
   hands off the keyboard and watch: the agent reads, runs the ground, reads the result and adjusts, on its own, and
   saves its report to `docs/round-plan.md`. It ends with `✓ Task completed`.
3. **Read and score.** Open `docs/round-plan.md`: read the *Assumptions* and the *Stopped because* line first. In
   a second terminal, run `uv run python score.py`. Check one clock time by hand (*Check it by hand*, below).
4. **Tune the loop.** Pick one ✗ (or, if all are ✓, one thing you would make better). Keep the run with
   `./new-run.sh`. Change **one** thing in the harness and write it in `docs/tuning.md`. Run `./run-loop.sh` again,
   then `uv run python score.py --compare`.
5. **Save.** Write your line in `docs/disclosure.md`. Then, in your own terminal (on autopilot the agent cannot
   commit: that step is yours):

```bash
git status --short
git add -A
git commit -m "W06: my agentic loop, tuned"
git push
```

## Tune the loop

An agentic loop is rarely right the first time. The agent's model is the same for everyone in the room; what you
can change is its harness. Change **one** thing at a time, so you know what made the difference. One run is one
example: compare with your neighbour before you decide a change helped.

| If the scorecard says … | Look at … | One thing you could change |
| --- | --- | --- |
| ✗ The report is saved, with its four parts | `docs/round-plan.md`, the end of the agent's screen | A line in `question.md`, or a step in `round-report` |
| ✗ The final round was run, and the ground passed it | the run the report names, in `runs/log.jsonl` | A step in `round-report`: "report only a run the ground passed" |
| ✗ The report's cost is the ground's cost | the `"cost"` of that run in the log | A step in `round-report` |
| ✗ Every bag ordered is on the van | the plan's `bags` and `not_served` | A line in `shop-rules` or a step in `round-report` |
| ✗ One van, and Station is on time | the plan's `vans`, `late_ok`, `optional` | A line in `question.md` or `shop-rules` |
| ✗ Every choice that needs Sam's OK is an assumption | the plan's `late_ok`, `optional`, `windows`, `bags`, `overtime_min` | Step 9 of `round-report` |
| ✗ No price for a run that failed | the run named next to the price | A step in `round-report` |
| ✗ Every run was a new plan, within the budget | `runs/log.jsonl` | A line in `shop-rules` |
| All ✓ | the credits used (Copilot's bottom line: `Session: … AIC used`), the minutes, the runs used, the cost of the round | Make it cheaper with the same score: fewer credits, minutes or runs. Or give the loop a check it can run itself: ask it, in `question.md`, to run `uv run python score.py` before it stops |

What you may change: `question.md`, `.github/skills/shop-rules/SKILL.md`, `.github/skills/round-report/SKILL.md`,
the agent file, and `--max-autopilot-continues` in `start-shop-helper.sh` (edit these yourself, in VS Code; the agent
may not). What you may not change: the facts in `docs/` (`cafes.md`, `van.md`, `sam-notes.md`, `today.md`), the ground,
its tests, `score.py` or the lock. A loop that passes by changing the facts or the scorecard has not got better.

`./new-run.sh` keeps each run in `runs/run-<n>/`: its log, its report, its scorecard (`score.txt`) and a copy of the
harness it started with (`harness/`). To see exactly what you changed between two runs:
`diff -r runs/run-1/harness runs/harness`.

## The ground: `deliveries.py`

You give it a plan as JSON. It tries every way to do the round with that plan: every split of the cafés between the
vans, every order of the stops, and every place for one trip home to reload. PyVRP, a tested routing library,
checks each round: does it break a delivery window, the van's capacity or the driver's shift, and what does it cost?
The cheapest round that breaks nothing wins.

```bash
uv run python deliveries.py '{"vans": 2}'
```

### The plan: what you may change

| Knob | What it means | How to write it |
| --- | --- | --- |
| `vans` | How many vans go out: 1 or 2 | `"vans": 2` |
| `second_trip` | The van may go home once to reload | `"second_trip": true` |
| `overtime_min` | Minutes of overtime allowed after 11:00 | `"overtime_min": 30` |
| `bags` | A café's bags, if they change | `"bags": {"<café>": <bags>}` |
| `windows` | A café's delivery window, if it changes | `"windows": {"<café>": ["<opens>", "<closes>"]}` |
| `late_ok` | Minutes a café may be late | `"late_ok": {"<café>": <minutes>}` |
| `optional` | A café we may leave out, and what leaving it out costs, in ₪ | `"optional": {"<café>": <₪>}` |

The van's capacity, the driving minutes and the shift are **facts**, not knobs. They live in `docs/`. If you put one
in a plan, `deliveries.py` refuses it:

```text
$ uv run python deliveries.py '{"vans": 1, "bags_per_van": 48}'
{"error": "not a plan knob: ['bags_per_van']. Facts such as the van's capacity are in docs/, not in the plan."}
```

### The result: what you read

| Field | What it means |
| --- | --- |
| `judge` | Only on a laptop without PyVRP (an Intel Mac): who judged the round instead (`tests/oracle.py`) |
| `feasible` | `true` if the round breaks nothing: no late minutes, nothing over the shift, no bags over |
| `cost` | ₪ for the morning: 150 for each van, plus the driver's minutes (overtime counts double). Empty if not feasible. |
| `late_min` | Minutes a van arrives after a café's delivery window closes |
| `over_the_shift_min` | Minutes a van is back after 11:00, beyond the overtime the plan allowed |
| `bags_over` | Bags that do not fit in the van |
| `not_served` | Cafés the plan left out |
| `rounds` | Each van's stops, in order, with the clock time it arrives (`arrive`), minutes it waits for a window to open (`wait_min`), and the time it is back at the roastery (`back`) |

If a plan is not feasible, `deliveries.py` still shows the round that breaks the least, so you can see why.

### Check it by hand

Every clock time comes from two tables: the driving minutes in `docs/cafes.md`, and loading and unloading times.
The first stop: the driver starts at 07:00, loads for 15 minutes, and drives 15 minutes to Station: **07:30**.

### The run budget, and the run log

Sam pays for every run: **12 runs** for one day's plan (`docs/sam-notes.md`). Every run you start in a terminal
prints `run <n> of 12` and adds one line to `runs/log.jsonl`. Your own runs count too. After run 12,
`deliveries.py` refuses to run and says so, and the agent reports what it has. A new budget is a new run:
`./new-run.sh` keeps the old log in `runs/run-<n>/` and starts the next run with 12 again.

`grid.py` is the for-loop test: a plain loop over plans, with no language model. It calls the ground from Python, with
`plan_round(plan)`, so its runs are not in the log. A for loop does not pay per run. Sam does. That is why the agent
may only run `uv run python deliveries.py '<plan>'` (below). Your TA runs `grid.py` on the projector.


## How the loop runs

`./run-loop.sh` starts your agent **on autopilot, inside the wall**, and gives it Sam's question once. It then
proposes a plan, runs the ground, reads the result and adjusts, again and again, without waiting for you. You read
every step as it happens. You step in only when you decide to.

| Question | Answer |
| --- | --- |
| What runs without asking you? | `uv` commands (the ground, `uv run python deliveries.py '<plan>'`, the tests, the scorecard), reading the files in this folder (and read-only commands such as `git status`), and saving its report to `docs/round-plan.md`. |
| What still needs a yes? | Everything else: another file, `git add`, `git commit`, a command outside the wall. On autopilot nobody is there to say yes, so Copilot says no for you, and the agent goes on without it. `git push` is always refused. You commit yourself. |
| What if it wants to ask Sam? | It does not stop. Copilot tells it you are away; it plans on its own and lists each assumption in its report (`shop-rules`, `round-report`). |
| How do I step in? | Press **Esc twice**, quickly. The agent stops. Type what you want and press Enter: it reads it and goes on. |
| A menu appears anyway? | Some requests, such as a command that asks to run outside the sandbox, may still show a menu. Press Esc. Never pick an option that says "don't ask again" or "disable sandbox". |
| What stops it? | The plan passes every rule; or the 12 runs are used up (`deliveries.py` refuses run 13); or it has carried on by itself 8 times (`--max-autopilot-continues 8`). Then it waits for you. Type `/exit` to leave. |
| Why is this safe? | The wall (the sandbox) holds every command it runs. The lock blocks any change to the facts, the ground, its tests, the run log, the question and the scorecard. The budget caps the runs. Nothing is pushed. `git status` shows every file it changed. |

**When the question is sent**, Copilot asks *Enable autopilot mode*. The highlighted answer,
`1. Use Allow All and disable sandbox for this session`, would take the wall down and say yes to everything.
Press **3**, `Use Manual Approval for this session`. The bottom line then says `Autopilot (limited) · Manual Approval`
and `shop-helper`, and the line above the input box ends with `sandbox enabled`. If Copilot asks whether to trust
the folder, press **1**. If it asks *Install the proxy certificate authority?*, press **Esc**, never Enter.

## The start script

`start-shop-helper.sh` starts `shop-helper` with the wall and autopilot. Every flag lasts for this run only; nothing
is saved in your Copilot settings. `run-loop.sh` calls it with `-i "<the text of question.md>"`, which sends the
question as soon as Copilot starts.

| Flag | What it does |
| --- | --- |
| `--agent shop-helper` | Your Week 5 agent, with its rules, skills and lock. |
| `--sandbox` | The wall: every shell command the agent runs stays inside it. |
| `--autopilot` | The agent works on its own until the job is done. It does not stop to ask you. |
| `--max-autopilot-continues 8` | It may carry on by itself at most 8 times, then it stops and waits for you. |
| `--allow-tool='shell(uv)'` | It may run `uv` commands without asking: the ground, the tests, the scorecard. |
| `--allow-tool='write(docs/round-plan.md)'` | It may save its report to this one file without asking. |
| `--deny-tool='shell(git push)'` | It may never push, even if asked. A deny rule beats every allow rule. |

The glass door (`setup.sh`, step 7) lets Python start inside the wall: uv's folder, `~/.local/share/uv`, Read-Only.
**Windows:** run every script in the Ubuntu (WSL) terminal, not in PowerShell.

## The lock

The lock (`.github/hooks/protect-contract-test.py`) now blocks two kinds of call by the agent.

**1. A change to a protected file.** The agent may read these files; it may not edit, create, move or delete them:

| File | Why it is locked |
| --- | --- |
| `tests/test_shipping.py` | The carrier's contract numbers (Week 5). |
| `deliveries.py` | The ground. The agent runs it; it never edits it. |
| `tests/test_round_contract.py`, `tests/test_oracle.py`, `tests/oracle.py` | The checks on the ground. |
| `docs/cafes.md`, `docs/van.md`, `docs/sam-notes.md`, `docs/today.md` | The facts, Sam's notes and today's news. If a note is unclear, the agent lists it as an assumption. It does not "settle" it by editing the note. |
| `question.md`, `score.py` | Sam's question and the scorecard. You tune the question; the agent may not change the question it answers, or the card that checks it. |
| `start-shop-helper.sh`, `run-loop.sh` | The wall and the autopilot rules. |
| `runs/` | The run log. It counts the budget, so the agent cannot reset it. |

For a shell command, the lock looks at the files the command writes: the file after `>` or `>>`, the files given to
`tee`, `rm`, `mv`, `cp`, `touch` or `sed -i`, and whole-folder commands such as `git clean`, `git stash` and
`git reset --hard`. So `uv run python deliveries.py '{"vans": 2}' > out.json` is allowed (it writes `out.json`), and
`rm -r runs` is blocked.

**2. A run that skips the count.** The only way the agent may run the ground is `uv run python deliveries.py '<plan>'`.
The lock blocks a shell command that names `plan_round`, `import deliveries`, `from deliveries`, `grid.py` or
`tests/oracle.py`, and a Python or shell script that the agent writes with them in it.

To try it by hand, in a terminal:

```bash
echo '{"toolName":"edit","toolArgs":{"path":"docs/cafes.md"}}' | python3 .github/hooks/protect-contract-test.py
echo '{"toolName":"bash","toolArgs":{"command":"uv run python grid.py"}}' | python3 .github/hooks/protect-contract-test.py
```

Each prints a deny decision. Change the path to `docs/round-plan.md`, and it prints nothing.

### What is still open: a rule asks, a lock blocks

Some of Sam's rules are **enforced** (the lock or `deliveries.py` stops a breach). Others are only **policy** (a line
in `shop-rules` that the agent is asked to follow). You check the policy ones yourself.

| Sam's rule | How it is held |
| --- | --- |
| Never change the facts, the ground, its tests or the run log | Enforced: the lock. |
| 12 runs for one day's plan | Enforced: `deliveries.py` counts `runs/log.jsonl` and refuses run 13. |
| A fact is never a knob (`bags_per_van`, a third van) | Enforced: `deliveries.py` refuses the plan. |
| Run the ground only as `uv run python deliveries.py '<plan>'` | Enforced for the usual ways round it; a determined agent could still hide a name the lock looks for. |
| Flag, never silently, a plan that skips a café, moves a window, lets a café be late, uses a hand-off, or needs overtime over 30 min | Policy only: `deliveries.py` runs any plan you give it. `score.py` checks the report's *Assumptions* against the plan it ran. |
| No loop of guesses; never run the same plan twice | Policy only. `runs/log.jsonl` shows every run, so you can count. |
| Change bags or windows only with Sam's number | Policy only. `score.py` checks the bags; check each plan in the log against Sam's notes. |

What the lock does not do (as in Week 5): it fails open on a timeout; it does not see your own `!` commands or your
own terminal (so you can run `grid.py` and `./new-run.sh`); the agent could change the lock itself; it runs only in a
folder you trust; it needs `python3`. It can also block a harmless command, such as one that reads the log with
Python or saves a file that names `grid.py` from the shell: the agent then saves with its create tool.
`git status` stays your last check.


## If `uv sync` fails

PyVRP has ready-made packages for Python 3.11 to 3.14 on Linux (and so WSL), Windows, and Apple-silicon Macs
(macOS 13 or newer). This repository asks for Python 3.12 (`.python-version`), so uv picks that version for you.

PyVRP has no package for **Intel Macs**, so on an Intel Mac `uv sync` skips it. `deliveries.py` then judges each
round with `tests/oracle.py`, a second ground in plain Python that gives the same answers, and says so: its output
starts with `"judge": "built-in check (PyVRP not installed): tests/oracle.py"`. The budget and the log work the same.
`uv run pytest -q` then says `35 passed, 1 skipped`: it skips the one test that compares the two grounds. Tell your TA.

If `uv sync` still fails, pair with a neighbour and tell your TA.

## Is this repository safe?

Yes. It holds short Python files, their tests and some Markdown notes. It installs `pytest` and `pyvrp` (an
open-source routing library, MIT licence) with the packages PyVRP needs. Nothing here downloads a model or sends
anything off your machine. `deliveries.py` writes one file, `runs/log.jsonl`; `setup.sh` adds one line to your Copilot settings (the glass door
below); `run-loop.sh` and `new-run.sh` write only inside `runs/`.
