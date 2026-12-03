"""Tomorrow's van round to the partner cafés: the ground for Tutorial 6.

A plan goes in as JSON and a report comes out as JSON:

    uv run python deliveries.py '{"vans": 2}'

Six cafés are few enough to try every round: every split between the vans, every order
of the stops, and every place for one trip home to reload. PyVRP, a tested routing
library, judges each round: does it break a window, the van's capacity or the driver's
shift, and what does it cost? The cheapest round that breaks nothing wins. Its clock
times are then replayed on the minutes table, so you can check them by hand. If PyVRP
and the replay ever disagree, the program stops with an error.

We do not use PyVRP's own search (Model.solve). On this town it misses rounds that work.

Every run from the command line counts against the run budget (docs/sam-notes.md: 12 runs
for one day's plan) and adds one line to runs/log.jsonl. Facts come from docs/.

PyVRP has no package for Intel Macs, so pyproject.toml skips it there. Without PyVRP this
program judges each round with tests/oracle.py, the second ground in plain Python (it gives
the same answers: tests/test_oracle.py), and says so in its output: "judge".
"""
import datetime
import itertools
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

try:
    from pyvrp import Activity, ActivityType, Model, Route
    JUDGE = None                             # PyVRP judges each round
except ImportError:                          # Intel Macs: no PyVRP package (pyproject.toml)
    JUDGE = "built-in check (PyVRP not installed): tests/oracle.py"

START = 7 * 60                               # docs/van.md: the driver starts at 07:00
SHIFT_MIN, BAGS_PER_VAN, VANS = 240, 40, 2   # docs/van.md: 4 h shift, 40 bags, two vans
LOAD_MIN, UNLOAD_MIN = 15, 10                # docs/van.md, docs/cafes.md
VAN_COST, PAY_PER_MIN = 150, 1               # docs/van.md; overtime is paid double
RUN_BUDGET = 12                              # docs/sam-notes.md: at most 12 runs for one day's plan
LOG = Path(__file__).resolve().parent / "runs" / "log.jsonl"
PLACES = ["Roastery", "Station", "Market", "Campus", "Harbour", "Hilltop", "Mall"]
MINUTES = [                                  # docs/cafes.md: driving minutes, row -> column
    [0, 15, 20, 15, 30, 20, 30],
    [15, 0, 30, 20, 40, 35, 35],
    [20, 30, 0, 35, 15, 40, 45],
    [15, 20, 35, 0, 40, 20, 15],
    [30, 40, 15, 40, 0, 35, 45],
    [20, 35, 40, 20, 35, 0, 15],
    [30, 35, 45, 15, 45, 15, 0],
]
CAFES = {                                    # docs/cafes.md: bags, window opens, window closes
    "Station": (12, "07:00", "07:45"),
    "Market": (8, "07:30", "08:15"),
    "Campus": (6, "08:00", "10:00"),
    "Harbour": (10, "09:00", "11:00"),
    "Hilltop": (5, "08:00", "12:00"),
    "Mall": (7, "10:00", "11:00"),
}
KNOBS = {"vans", "overtime_min", "second_trip", "bags", "windows", "late_ok", "optional"}


def minutes(hhmm):
    hours, mins = hhmm.split(":")
    return int(hours) * 60 + int(mins) - START


def clock(mins):
    return f"{(START + mins) // 60:02d}:{(START + mins) % 60:02d}"


def _whole(value, what):
    """A whole number from 0 to 10000, or a clear error."""
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 10000:
        raise ValueError(f"{what} must be a whole number from 0 to 10000, not {json.dumps(value)}")
    return value


def _cafes(plan, key):
    """A knob that maps cafés to values: a JSON object whose keys are our cafés."""
    value = plan.get(key, {})
    if not isinstance(value, dict):
        raise ValueError(f'{key} is a JSON object, for example {{"Harbour": 20}}')
    if set(value) - set(CAFES):
        raise ValueError(f"unknown café in {key}: {sorted(set(value) - set(CAFES))}. "
                         f"Our cafés: {', '.join(CAFES)} (docs/cafes.md)")
    return value


def _clock(value, cafe):
    if not isinstance(value, str) or not re.fullmatch(r"([01][0-9]|2[0-3]):[0-5][0-9]", value) \
            or minutes(value) < 0:
        raise ValueError(f'windows: {cafe} needs two clock times from 07:00 to 23:59, '
                         f'for example ["08:00", "09:00"], not {json.dumps(value)}')
    return minutes(value)


def check(plan):
    """Refuse anything that is not a plan knob. Returns the plan as one sorted JSON key."""
    if not isinstance(plan, dict):
        raise ValueError('a plan is a JSON object, for example {"vans": 2}')
    if set(plan) - KNOBS:
        raise ValueError(f"not a plan knob: {sorted(set(plan) - KNOBS)}. Facts such as the "
                         f"van's capacity are in docs/, not in the plan.")
    vans = plan.get("vans", 1)
    if isinstance(vans, bool) or vans not in range(1, VANS + 1):
        raise ValueError(f"vans must be 1 or 2: we have {VANS} vans (docs/van.md)")
    if not isinstance(plan.get("second_trip", False), bool):
        raise ValueError("second_trip is true or false")
    _whole(plan.get("overtime_min", 0), "overtime_min")
    for key, what in (("bags", "bags"), ("late_ok", "late_ok minutes"), ("optional", "optional ₪")):
        for cafe, value in _cafes(plan, key).items():
            _whole(value, f"{what} for {cafe}")
    for cafe, window in _cafes(plan, "windows").items():
        if not isinstance(window, list) or len(window) != 2:
            raise ValueError(f'windows: {cafe} needs ["opens", "closes"], for example ["08:00", "09:00"]')
        if _clock(window[0], cafe) > _clock(window[1], cafe):
            raise ValueError(f"windows: {cafe} opens after it closes")
    return json.dumps(plan, sort_keys=True)


@lru_cache(maxsize=64)
def _solve(key):
    plan = json.loads(key)
    if JUDGE:                                # no PyVRP here: the second ground judges
        from tests import oracle
        return oracle.solve(plan)
    vans, overtime, trip = plan.get("vans", 1), plan.get("overtime_min", 0), plan.get("second_trip", False)
    bags = {c: plan.get("bags", {}).get(c, b) for c, (b, *_) in CAFES.items()}
    win = {c: [minutes(x) for x in plan.get("windows", {}).get(c, w)] for c, (_, *w) in CAFES.items()}
    late_ok, optional = plan.get("late_ok", {}), plan.get("optional", {})

    m = Model()                              # the town, as PyVRP sees it
    locs = [m.add_location(x=i, y=0, name=p) for i, p in enumerate(PLACES)]
    home = m.add_depot(locs[0], service_duration=LOAD_MIN, name="Roastery")
    m.add_vehicle_type(num_available=vans, capacity=BAGS_PER_VAN, fixed_cost=VAN_COST,
                       tw_early=0, start_late=0, shift_duration=SHIFT_MIN, max_overtime=overtime,
                       unit_distance_cost=0, unit_duration_cost=PAY_PER_MIN,
                       unit_overtime_cost=PAY_PER_MIN, reload_depots=[home] if trip else [],
                       max_reloads=1)
    for i, cafe in enumerate(PLACES[1:], start=1):
        m.add_client(locs[i], delivery=bags[cafe], service_duration=UNLOAD_MIN, name=cafe,
                     tw_early=win[cafe][0], tw_late=win[cafe][1] + late_ok.get(cafe, 0))
    for a, row in zip(locs, MINUTES):
        for b, mins in zip(locs, row):
            m.add_edge(a, b, distance=mins, duration=mins)
    data = m.data()

    def replay(order):                       # order: café numbers 1-6; 0 = home to reload
        t, here, load, n, stops, bags_over = LOAD_MIN, 0, 0, 1, [], 0
        for to in [*order, None]:
            t += MINUTES[here][to or 0]
            if to:
                cafe = PLACES[to]
                stops.append({"trip": n, "stop": cafe, "bags": bags[cafe], "arrive": clock(t),
                              "wait_min": max(0, win[cafe][0] - t), "late_min": max(0, t - win[cafe][1])})
                t, load, here = max(t, win[cafe][0]) + UNLOAD_MIN, load + bags[cafe], to
                continue
            bags_over += max(0, load - BAGS_PER_VAN)
            if to is None:
                break
            stops.append({"stop": "Roastery (reload)", "arrive": clock(t)})
            t, here, load, n = t + LOAD_MIN, 0, 0, n + 1
        return {"stops": stops, "back": clock(t), "overtime_min": max(0, t - SHIFT_MIN),
                "over_the_shift_min": max(0, t - SHIFT_MIN - overtime), "bags_over": bags_over,
                "late_min": sum(s.get("late_min", 0) for s in stops)}

    @lru_cache(maxsize=None)
    def best_order(group):                   # one van: (bags over, minutes broken, cost), order
        best = None
        for perm in itertools.permutations(group):
            for cut in [None, *range(1, len(perm))] if trip else [None]:
                order = list(perm) if cut is None else [*perm[:cut], 0, *perm[cut:]]
                route = Route(data, [Activity(ActivityType.DEPOT, 0) if i == 0 else
                                     Activity(ActivityType.CLIENT, i - 1) for i in order], 0)
                r = replay(order)
                broken = r["bags_over"], r["late_min"] - sum(min(s["late_min"], late_ok.get(
                    s["stop"], 0)) for s in r["stops"] if "trip" in s) + r["over_the_shift_min"]
                if route.is_feasible() != (broken == (0, 0)):
                    raise RuntimeError(f"PyVRP and the replay disagree on {order}")
                score = (*broken, route.fixed_vehicle_cost() + route.duration_cost())
                if best is None or score < best[0]:
                    best = (score, order)
        return best

    best = None
    for k in range(len(optional) + 1):
        for skip in itertools.combinations(sorted(optional), k):
            todo = [PLACES.index(c) for c in CAFES if c not in skip]
            for split in itertools.product(range(vans), repeat=len(todo)):
                vans_ = [best_order(tuple(c for c, v in zip(todo, split) if v == van))
                         for van in range(vans) if van in split]
                score = tuple(sum(v[0][i] for v in vans_) for i in range(3))
                score = score[:2] + (score[2] + sum(optional[c] for c in skip),)
                if best is None or score < best[0]:
                    best = (score, [v[1] for v in vans_], skip)
    (bags_over, broken, cost), orders, skip = best
    rounds = [{"van": n, **replay(order)} for n, order in enumerate(orders, start=1)]
    feasible = bags_over == broken == 0
    return {
        "feasible": feasible,
        "cost": cost if feasible else None,
        "vans_used": len(rounds),
        "late_min": sum(r["late_min"] for r in rounds),
        "over_the_shift_min": sum(r["over_the_shift_min"] for r in rounds),
        "bags_over": sum(r["bags_over"] for r in rounds),
        "not_served": list(skip),
        "rounds": rounds,
    }


def plan_round(plan):
    """Run one plan. Knobs (all optional): vans, overtime_min, second_trip,
    bags {café: n}, windows {café: [open, close]}, late_ok {café: minutes},
    optional {café: price of skipping it}. Does not count against the run budget."""
    return json.loads(json.dumps(_solve(check(plan))))


def readable(result):
    """The result as JSON, with one line for each stop, so that a person can read it."""
    text = json.dumps(result, indent=1, ensure_ascii=False)
    text = re.sub(r'"not_served": \[[^\]]*\]', lambda m: '"not_served": ' + json.dumps(result["not_served"]), text)
    return re.sub(r'\{\n\s+"(?:trip|stop)".*?\n\s+\}', lambda m: json.dumps(json.loads(m[0]), ensure_ascii=False),
                  text, flags=re.DOTALL)


def main(argv, log=LOG):
    """The command line: one run, counted against the budget and written to the log."""
    try:
        if len(argv) > 1:
            raise ValueError("give one plan, as JSON in single quotes: "
                             "uv run python deliveries.py '{\"vans\": 2}'")
        try:
            plan = json.loads(argv[0] if argv else "{}")
        except ValueError:
            raise ValueError("the plan is not valid JSON. Use double quotes inside single quotes: "
                             "'{\"vans\": 2}'") from None
        check(plan)
        done = len(log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0
        if done >= RUN_BUDGET:
            raise ValueError(f"Run budget used: {done} of {RUN_BUDGET} runs are in runs/log.jsonl "
                             f"(docs/sam-notes.md). Report what you have to Sam.")
        result = plan_round(plan)
        if JUDGE:
            result = {"judge": JUDGE, **result}
        log.parent.mkdir(exist_ok=True)
        with log.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"run": done + 1, "at": datetime.datetime.now().isoformat(timespec="seconds"),
                                "plan": plan, **{k: v for k, v in result.items() if k != "rounds"}},
                               ensure_ascii=False) + "\n")
    except Exception as err:                 # one clear line, never a traceback
        print(json.dumps({"error": str(err) or type(err).__name__}, ensure_ascii=False))
        return 1
    print(f"run {done + 1} of {RUN_BUDGET} (runs/log.jsonl)", file=sys.stderr, flush=True)
    print(readable(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
