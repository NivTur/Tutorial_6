"""The for-loop test: no language model. Loop over the plan knobs; the cheapest plan that works wins.

    uv run python grid.py                      # tomorrow's round
    uv run python grid.py --card '<plan>'      # after Sam's news: you type the news as a plan

The grid calls plan_round() directly, so its runs are not counted in runs/log.jsonl.
A for loop does not pay per run. Sam does.
"""
import itertools
import json
import sys
import time

from deliveries import CAFES, check, plan_round


def grid_a():
    """Vans x second trip x overtime x leaving out 0, 1 or 2 cafés. Leaving one out is priced at 150 ₪."""
    return [{"vans": v, "second_trip": trip, "overtime_min": ot,
             **({"optional": {c: 150 for c in left_out}} if left_out else {})}
            for v in (1, 2) for trip in (False, True) for ot in (0, 30, 60)
            for k in range(3) for left_out in itertools.combinations(CAFES, k)]


def grid_card(news):
    """Sam's news, as a plan, x overtime x one café allowed to be late."""
    return [{**news, "overtime_min": ot, **({"late_ok": {c: late}} if late else {})}
            for ot in (0, 30, 60) for c in CAFES for late in (0, 15, 30, 45, 60)]


def search(title, plans):
    print(title)
    start = time.perf_counter()
    runs = [(plan, plan_round(plan)) for plan in plans]
    seconds = time.perf_counter() - start
    works = [(r["cost"], n) for n, (plan, r) in enumerate(runs) if r["feasible"]]
    print(f"{len(runs)} plans in {seconds:.1f} s, {len(works)} of them work. "
          f"None of these runs is in runs/log.jsonl.")
    if not works:
        return
    plan, r = runs[min(works)[1]]
    print("\nThe cheapest plan that works:")
    print(f"  plan   {json.dumps(plan)}")
    print(f"  cost   {r['cost']} ₪, vans {r['vans_used']}, not served: {', '.join(r['not_served']) or 'nobody'}")
    for van in r["rounds"]:
        stops = ", ".join(f"{s['stop']} {s['arrive']}" + (f" ({s['late_min']} min late)" if s.get("late_min") else "")
                          for s in van["stops"])
        print(f"  van {van['van']}: {stops}; back {van['back']} (overtime {van['overtime_min']} min)")
    print("\nYour turn: which line in docs/ does this plan break? Is every number in the plan in a doc?")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        search("Grid: vans x second trip x overtime x leave out 0-2 cafés (150 ₪ for each café left out)", grid_a())
    elif len(args) == 2 and args[0] == "--card":
        try:
            news = json.loads(args[1])
            check(news)
        except ValueError as err:
            sys.exit(f"error: {err}")
        search(f"Grid after Sam's news: {json.dumps(news)} x overtime x one café late", grid_card(news))
    else:
        sys.exit("usage: uv run python grid.py [--card '<plan>']")
