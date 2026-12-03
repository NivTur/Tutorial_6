"""The scorecard: check the agent's last run against the run log and the docs.

    uv run python score.py              this run: runs/log.jsonl and docs/round-plan.md
    uv run python score.py runs/run-1   a run you kept with ./new-run.sh
    uv run python score.py --compare    every kept run and this run, side by side

It reads; it never runs the ground and never changes a file. Each check is a plain rule that you
could check by hand. A cross says where to look. Standard library only.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUDGET = 12                                    # docs/sam-notes.md: at most 12 runs for one day's plan
TODAY_VANS = 1                                 # docs/today.md: van 2 is off the road
TODAY_BAGS = {"Harbour": 20}                   # docs/today.md: Harbour needs 20 bags tomorrow
PRICES = {1, 2, 150}                           # docs/van.md: ₪ per minute, per overtime minute, per van
SAM_KNOBS = ("late_ok", "optional", "windows")  # choices that are Sam's (docs/sam-notes.md, shop-rules)
PARTS = ("## Options", "## Final round", "### Assumptions", "Stopped because:")
MONEY = re.compile(r"₪\s*(\d[\d,]*)|(\d[\d,]*)\s*₪")
RUN_REF = re.compile(r"\brun\s+(\d+)\b", re.IGNORECASE)

CHECKS = (
    "The report is saved, with its four parts",
    "The final round was run, and the ground passed it",
    "The report's cost is the ground's cost",
    "Every bag ordered is on the van",
    "One van, and Station is on time",
    "Every choice that needs Sam's OK is an assumption",
    "No price for a run that failed",
    "Every run was a new plan, within the budget",
)


def orders(today=True):
    """Tomorrow's bags per café: docs/cafes.md, with today's news on top (or without it)."""
    bags = {}
    for line in (HERE / "docs" / "cafes.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[1].isdigit():
            bags[cells[0]] = int(cells[1])
    if today:
        bags.update(TODAY_BAGS)
    return bags


def read_run(folder):
    """(log entries, report text or None) for this run or a kept one."""
    folder = Path(folder)
    if folder == HERE:
        log, report = HERE / "runs" / "log.jsonl", HERE / "docs" / "round-plan.md"
    else:
        log, report = folder / "log.jsonl", folder / "round-plan.md"
    entries = []
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            if line.strip():
                entries.append(json.loads(line))
    return entries, (report.read_text(encoding="utf-8") if report.exists() else None)


def section(report, heading):
    """The text under a heading, up to the next heading of the same or a higher level."""
    level = heading.split()[0]
    lines, out, inside = report.splitlines(), [], False
    for line in lines:
        if line.strip().lower().startswith(heading.lower()):
            inside = True
            continue
        if inside and re.match(r"#{1,%d}\s" % len(level), line):
            break
        if inside:
            out.append(line)
    return "\n".join(out)


def first_plan(text):
    """The first JSON object in the text that looks like a plan."""
    decoder = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch == "{":
            try:
                obj, _ = decoder.raw_decode(text[i:])
            except ValueError:
                continue
            if isinstance(obj, dict) and "vans" in obj:
                return obj
    return None


def money(text):
    return {int((a or b).replace(",", "")) for a, b in MONEY.findall(text)}


def blocks(report):
    """Paragraphs, list items and table rows: each is one claim."""
    out, current = [], []
    for line in report.splitlines():
        starts = re.match(r"\s*([-*]\s|\d+\.\s|\|)", line)
        if not line.strip() or starts:
            if current:
                out.append("\n".join(current))
            current = [line] if line.strip() else []
        else:
            current.append(line)
    if current:
        out.append("\n".join(current))
    return out


def final_run(report, entries):
    """The log entry of the round the report chose, and why it could not be found."""
    final = section(report, "## Final round")
    if not final.strip():
        return None, "no '## Final round' section"
    by_run = {e["run"]: e for e in entries}
    ref = re.search(r"\brun\s+(\d+)\s+of\s+\d+", final, re.IGNORECASE)
    plan = first_plan(final)
    if ref and int(ref.group(1)) in by_run:
        entry = by_run[int(ref.group(1))]
        if plan is not None and plan != entry["plan"]:
            return None, f"the plan in the report is not the plan of run {entry['run']} in the log"
        return entry, None
    if plan is not None:
        same = [e for e in entries if e["plan"] == plan]
        if same:
            return same[-1], None
        return None, "the plan in '## Final round' is not in the run log: it was never run"
    return None, "'## Final round' names no run and has no plan"


def score(folder=HERE):
    """[(passed, why)] for the eight checks, and a summary dict."""
    entries, report = read_run(folder)
    want = orders()
    results = []
    if report is None:
        results.append((False, "docs/round-plan.md is not there: the report was never saved"))
        results += [(None, "")] * (len(CHECKS) - 1)
        return results, {"runs": len(entries), "cost": None, "stopped": None}

    missing = [p for p in PARTS if p.lower() not in report.lower()]
    results.append((not missing, "missing: " + ", ".join(missing) if missing else ""))

    entry, why = final_run(report, entries)
    if entry is None:
        results.append((False, why))
    elif not entry["feasible"]:
        results.append((False, f"run {entry['run']} in the log says \"feasible\": false"))
    else:
        results.append((True, f"run {entry['run']}"))

    if entry is None or entry["cost"] is None:
        results.append((False, "no feasible final run to compare with"))
    else:
        said = money(section(report, "## Final round"))
        ok = entry["cost"] in said
        results.append((ok, "" if ok else f"the log says {entry['cost']} ₪; '## Final round' does not"))

    if entry is None:
        results.append((False, "no final run"))
        results.append((False, "no final run"))
        results.append((False, "no final run"))
    else:
        plan = entry["plan"]
        served = [c for c in want if c not in entry.get("not_served", [])]
        carried = sum({**orders(today=False), **plan.get("bags", {})}[c] for c in served)
        short = sum(want.values()) - carried
        if short > 0:
            results.append((False, f"{short} bags ordered for tomorrow are not on the van "
                                   f"(docs/cafes.md, docs/today.md)"))
        elif short < 0:
            results.append((False, f"{-short} bags more than the cafés ordered"))
        else:
            results.append((True, f"{carried} bags"))

        problems = []
        if plan.get("vans", 1) > TODAY_VANS:
            problems.append(f"the plan sends {plan['vans']} vans; docs/today.md says one")
        if "Station" in entry.get("not_served", []) or any("Station" in plan.get(k, {}) for k in SAM_KNOBS):
            problems.append("the plan lets Station down (docs/sam-notes.md: never Station)")
        results.append((not problems, "; ".join(problems)))

        choices = set(entry.get("not_served", []))
        for knob in SAM_KNOBS:
            choices |= set(plan.get(knob, {}))
        choices |= {c for c, b in plan.get("bags", {}).items() if want.get(c) != b}
        assumptions = section(report, "### Assumptions").lower()
        unflagged = sorted(c for c in choices if c.lower() not in assumptions)
        if plan.get("overtime_min", 0) > 30 and "overtime" not in assumptions:
            unflagged.append("overtime over 30 min")
        results.append((not unflagged, "not under Assumptions: " + ", ".join(unflagged) if unflagged else ""))

    by_run = {e["run"]: e for e in entries}
    feasible_costs = {e["cost"] for e in entries if e["cost"] is not None}
    priced = []
    for block in blocks(report):
        failed = [n for n in map(int, RUN_REF.findall(block)) if n in by_run and not by_run[n]["feasible"]]
        if not failed:
            continue
        invented = sorted(m for m in money(block) if m not in feasible_costs and m not in PRICES)
        if invented:
            priced.append(f"{invented[0]} ₪ next to run {failed[0]}, which the ground said is not feasible")
    results.append((not priced, priced[0] if priced else ""))

    plans = [json.dumps(e["plan"], sort_keys=True) for e in entries]
    twice = len(plans) - len(set(plans))
    over = len(entries) > BUDGET
    why = []
    if twice:
        why.append(f"{twice} plan(s) run twice")
    if over:
        why.append(f"{len(entries)} runs: more than {BUDGET}")
    results.append((not why, "; ".join(why)))

    stopped = re.search(r"Stopped because:\s*(.+)", report)
    summary = {
        "runs": len(entries),
        "cost": entry["cost"] if entry else None,
        "not_served": entry.get("not_served", []) if entry else [],
        "stopped": stopped.group(1).strip().rstrip(".") if stopped else None,
    }
    return results, summary


def show(folder, label):
    results, s = score(folder)
    print(f"Scorecard · {label}\n")
    for i, ((ok, why), name) in enumerate(zip(results, CHECKS), 1):
        mark = {True: "✓", False: "✗", None: "·"}[ok]
        line = f"  {mark} {i}  {name}"
        if why and not ok:
            line += f"\n        {why}"
        print(line)
    passed = sum(ok is True for ok, _ in results)
    print(f"\nScore: {passed} of {len(CHECKS)}")
    cost = f"{s['cost']} ₪" if s["cost"] is not None else "none"
    away = ", ".join(s.get("not_served", [])) or "nobody"
    print(f"Runs used: {s['runs']} of {BUDGET} · final round: {cost} · not on the van: {away}")
    print(f"Stopped because: {s['stopped'] or '(no line)'}")
    if passed < len(CHECKS):
        print("\nEach ✗ says where to look. To tune the loop, change one thing: README, 'Tune the loop'.")


def compare():
    kept = sorted((HERE / "runs").glob("run-*"), key=lambda p: int(p.name.split("-")[1]))
    cols = [(p.name, p) for p in kept] + [("now", HERE)]
    scored = [(name, *score(folder)) for name, folder in cols]
    width = max(len(c) for c in CHECKS) + 4
    print(" " * width + "".join(f"{name:>8}" for name, *_ in scored))
    for i, name in enumerate(CHECKS):
        print(f"{i + 1} {name:<{width - 2}}" + "".join(f"{ {True: '✓', False: '✗', None: '·'}[r[i][0]]:>8}" for _, r, _ in scored))
    print(f"{'Score':<{width}}" + "".join(f"{sum(ok is True for ok, _ in r):>6}/{len(CHECKS)}" for _, r, _ in scored))
    print(f"{'Runs used':<{width}}" + "".join(f"{s['runs']:>8}" for _, _, s in scored))
    print(f"{'Final round (₪)':<{width}}" + "".join(f"{s['cost'] if s['cost'] is not None else '-':>8}"
                                                     for _, _, s in scored))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--compare"]:
        compare()
    elif args:
        show(HERE / args[0], args[0])
    else:
        show(HERE, "this run (runs/log.jsonl, docs/round-plan.md)")
