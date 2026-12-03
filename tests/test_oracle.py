# deliveries.py (judged by PyVRP) and tests/oracle.py (plain Python) must agree on 64 plans.
# If a new PyVRP judges the town differently, this test fails. The hook protects this file.
import random

import pytest

import deliveries
from tests import oracle


def some_plans(n=64, seed=6):
    """n plans that use every knob, drawn the same way every time (a fixed seed)."""
    rng, cafes, plans = random.Random(seed), list(deliveries.CAFES), []
    while len(plans) < n:
        plan = {"vans": rng.choice([1, 2]), "second_trip": rng.random() < 0.6,
                "overtime_min": rng.choice([0, 15, 30, 60])}
        if rng.random() < 0.5:
            plan["bags"] = {rng.choice(cafes): rng.randint(3, 30)}
        if rng.random() < 0.3:
            opens = rng.randrange(7 * 60, 10 * 60, 15)
            closes = opens + rng.choice([45, 60, 120])
            plan["windows"] = {rng.choice(cafes): [f"{opens // 60:02d}:{opens % 60:02d}",
                                                   f"{closes // 60:02d}:{closes % 60:02d}"]}
        if rng.random() < 0.3:
            plan["late_ok"] = {rng.choice(cafes): rng.choice([10, 30, 60])}
        if rng.random() < 0.3:
            plan["optional"] = {rng.choice(cafes): rng.choice([0, 100, 200])}
        plans.append(plan)
    return plans


def test_the_oracle_uses_the_same_facts():
    for name in ("START", "SHIFT_MIN", "BAGS_PER_VAN", "VANS", "LOAD_MIN", "UNLOAD_MIN",
                 "VAN_COST", "PAY_PER_MIN", "PLACES", "MINUTES", "CAFES"):
        assert getattr(oracle, name) == getattr(deliveries, name), name


@pytest.mark.skipif(bool(deliveries.JUDGE), reason="PyVRP is not installed (Intel Mac): nothing to compare")
def test_same_answer_with_and_without_pyvrp():
    plans = some_plans()
    assert len(plans) == 64
    for plan in plans:
        assert deliveries.plan_round(plan) == oracle.solve(plan), plan
