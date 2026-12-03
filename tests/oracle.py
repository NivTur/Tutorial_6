"""A second ground with no PyVRP: plain Python tries every round and prices it by hand.

tests/test_oracle.py checks that it gives the same answer as deliveries.py on 64 plans.
If a new PyVRP ever judges the town differently, that test fails. Standard library only,
so it also runs where PyVRP does not install:

    python3 tests/oracle.py '{"vans": 2}'

It has no run budget and no log. The hook protects this file.
"""
import itertools
import json
import sys

# The facts, copied from docs/ (test_oracle.py checks they match deliveries.py).
START, SHIFT_MIN, BAGS_PER_VAN, VANS = 7 * 60, 240, 40, 2
LOAD_MIN, UNLOAD_MIN, VAN_COST, PAY_PER_MIN = 15, 10, 150, 1
PLACES = ["Roastery", "Station", "Market", "Campus", "Harbour", "Hilltop", "Mall"]
MINUTES = [
    [0, 15, 20, 15, 30, 20, 30],
    [15, 0, 30, 20, 40, 35, 35],
    [20, 30, 0, 35, 15, 40, 45],
    [15, 20, 35, 0, 40, 20, 15],
    [30, 40, 15, 40, 0, 35, 45],
    [20, 35, 40, 20, 35, 0, 15],
    [30, 35, 45, 15, 45, 15, 0],
]
CAFES = {
    "Station": (12, "07:00", "07:45"),
    "Market": (8, "07:30", "08:15"),
    "Campus": (6, "08:00", "10:00"),
    "Harbour": (10, "09:00", "11:00"),
    "Hilltop": (5, "08:00", "12:00"),
    "Mall": (7, "10:00", "11:00"),
}


def minutes(hhmm):
    hours, mins = hhmm.split(":")
    return int(hours) * 60 + int(mins) - START


def clock(mins):
    return f"{(START + mins) // 60:02d}:{(START + mins) % 60:02d}"


def solve(plan):
    vans, overtime, trip = plan.get("vans", 1), plan.get("overtime_min", 0), plan.get("second_trip", False)
    bags = {c: plan.get("bags", {}).get(c, b) for c, (b, _, _) in CAFES.items()}
    win = {c: [minutes(x) for x in plan.get("windows", {}).get(c, [o, s])] for c, (_, o, s) in CAFES.items()}
    late_ok, optional = plan.get("late_ok", {}), plan.get("optional", {})

    def drive(order):
        """Walk one van's round by the clock. order: café numbers; 0 = home to reload."""
        t, here, load, trip_no, stops, bags_over = LOAD_MIN, 0, 0, 1, [], 0
        for to in list(order) + [None]:
            t += MINUTES[here][to or 0]
            if to:
                cafe = PLACES[to]
                opens, closes = win[cafe]
                stops.append({"trip": trip_no, "stop": cafe, "bags": bags[cafe], "arrive": clock(t),
                              "wait_min": max(0, opens - t), "late_min": max(0, t - closes)})
                t = max(t, opens) + UNLOAD_MIN
                load += bags[cafe]
                here = to
                continue
            bags_over += max(0, load - BAGS_PER_VAN)
            if to is None:
                break
            stops.append({"stop": "Roastery (reload)", "arrive": clock(t)})
            t, here, load, trip_no = t + LOAD_MIN, 0, 0, trip_no + 1
        late = sum(s.get("late_min", 0) for s in stops)
        late_not_allowed = sum(max(0, s["late_min"] - late_ok.get(s["stop"], 0)) for s in stops if "trip" in s)
        over_the_shift = max(0, t - SHIFT_MIN - overtime)
        cost = VAN_COST + PAY_PER_MIN * t + PAY_PER_MIN * max(0, t - SHIFT_MIN)   # overtime is paid double
        return (bags_over, late_not_allowed + over_the_shift, cost), {
            "stops": stops, "back": clock(t), "overtime_min": max(0, t - SHIFT_MIN),
            "over_the_shift_min": over_the_shift, "bags_over": bags_over, "late_min": late}

    cache = {}

    def best_order(group):
        if group not in cache:
            tries = []
            for perm in itertools.permutations(group):
                for cut in [None] + (list(range(1, len(perm))) if trip else []):
                    order = list(perm) if cut is None else list(perm[:cut]) + [0] + list(perm[cut:])
                    tries.append((drive(order)[0], order))
            cache[group] = min(tries, key=lambda x: x[0])      # min keeps the first of equals
        return cache[group]

    best = None
    for k in range(len(optional) + 1):
        for left_out in itertools.combinations(sorted(optional), k):
            todo = [PLACES.index(c) for c in CAFES if c not in left_out]
            for split in itertools.product(range(vans), repeat=len(todo)):
                used = [best_order(tuple(c for c, v in zip(todo, split) if v == van))
                        for van in range(vans) if van in split]
                score = [sum(u[0][i] for u in used) for i in range(3)]
                score[2] += sum(optional[c] for c in left_out)
                if best is None or tuple(score) < best[0]:
                    best = (tuple(score), [u[1] for u in used], left_out)
    (bags_over, broken, cost), orders, left_out = best
    rounds = [{"van": n, **drive(order)[1]} for n, order in enumerate(orders, start=1)]
    feasible = bags_over == broken == 0
    return {
        "feasible": feasible,
        "cost": cost if feasible else None,
        "vans_used": len(rounds),
        "late_min": sum(r["late_min"] for r in rounds),
        "over_the_shift_min": sum(r["over_the_shift_min"] for r in rounds),
        "bags_over": sum(r["bags_over"] for r in rounds),
        "not_served": list(left_out),
        "rounds": rounds,
    }


if __name__ == "__main__":
    print(json.dumps(solve(json.loads(sys.argv[1] if len(sys.argv) > 1 else "{}")), indent=1))
