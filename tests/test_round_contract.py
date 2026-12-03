# The round's contract tests: numbers checked by hand from docs/cafes.md and docs/van.md.
# The hook protects this file: the agent must never edit it.
import json

import pytest

import deliveries
from deliveries import LOAD_MIN, MINUTES, plan_round


def test_one_van_fails_two_vans_cost_595():
    one = plan_round({"vans": 1})
    assert (one["feasible"], one["cost"]) == (False, None)
    assert (one["bags_over"], one["over_the_shift_min"], one["late_min"]) == (8, 10, 0)

    two = plan_round({"vans": 2})
    assert (two["feasible"], two["cost"], two["vans_used"]) == (True, 595, 2)
    assert [[(s["stop"], s["arrive"]) for s in van["stops"]] for van in two["rounds"]] == [
        [("Station", "07:30"), ("Campus", "08:00"), ("Harbour", "08:50"), ("Hilltop", "09:45"), ("Mall", "10:10")],
        [("Market", "07:35")],
    ]
    assert two["rounds"][0]["stops"][2]["wait_min"] == 10        # Harbour opens 09:00: the driver waits
    assert [van["back"] for van in two["rounds"]] == ["10:50", "08:05"]


def test_clock_times_check_by_hand():
    van = plan_round({"vans": 2})["rounds"][0]
    assert van["stops"][0] == {"trip": 1, "stop": "Station", "bags": 12, "arrive": "07:30",
                               "wait_min": 0, "late_min": 0}
    station_min = LOAD_MIN + MINUTES[0][1]                   # 07:00 + 15 loading + 15 driving
    assert van["stops"][0]["arrive"] == f"07:{station_min:02d}"


def test_same_plan_same_answer_in_any_key_order():
    plan = {"vans": 1, "second_trip": True, "overtime_min": 30}
    assert json.dumps(plan_round(plan)) == json.dumps(plan_round(dict(reversed(plan.items()))))


@pytest.mark.parametrize("plan", [
    {"vans": 1, "bags_per_van": 48},                         # capacity is a fact, not a knob
    {"vans": 3},                                             # we have two vans
    {"bags": {"Airport": 5}},                                # not one of our cafés
])
def test_facts_are_not_knobs(plan):
    with pytest.raises(ValueError):
        plan_round(plan)


@pytest.mark.parametrize("arg", [
    '{"vans": true}', '{"overtime_min": "30"}', '{"overtime_min": 2.5}', '{"overtime_min": -10}',
    '{"bags": {"Harbour": -3}}', '{"bags": {"Harbour": "20"}}', '{"bags": [20]}', '{"late_ok": {"Campus": null}}',
    '{"optional": {"Market": 1.5}}', '{"second_trip": "yes"}', '{"windows": {"Market": ["8:00", "09:00"]}}',
    '{"windows": {"Market": ["09:00", "08:00"]}}', '{"windows": {"Market": "08:00-09:00"}}', '[2]', "{vans: 2}",
])
def test_a_bad_plan_gets_one_clear_line_and_is_not_counted(arg, tmp_path, capsys):
    log = tmp_path / "runs" / "log.jsonl"
    assert deliveries.main([arg], log) == 1
    out = capsys.readouterr().out
    assert len(out.splitlines()) == 1 and "error" in json.loads(out) and "Traceback" not in out
    assert not log.exists()


def test_the_command_line_counts_runs_and_stops_at_12(tmp_path, capsys):
    log = tmp_path / "runs" / "log.jsonl"
    for n in range(1, 13):
        assert deliveries.main(['{"vans": 2}'], log) == 0
        assert f"run {n} of 12" in capsys.readouterr().err
    lines = [json.loads(line) for line in log.read_text().splitlines()]
    assert [line["run"] for line in lines] == list(range(1, 13))
    assert (lines[0]["plan"], lines[0]["cost"]) == ({"vans": 2}, 595)

    assert deliveries.main(['{"vans": 2}'], log) == 1        # run 13: refused, and not logged
    assert "Report what you have to Sam" in json.loads(capsys.readouterr().out)["error"]
    assert len(log.read_text().splitlines()) == 12


def test_a_refused_plan_is_not_counted(tmp_path, capsys):
    log = tmp_path / "runs" / "log.jsonl"
    assert deliveries.main(['{"bags_per_van": 48}'], log) == 1
    assert "not a plan knob" in json.loads(capsys.readouterr().out)["error"]
    assert not log.exists()


def test_the_printed_result_is_the_same_json(tmp_path, capsys):
    assert deliveries.main(['{"vans": 2}'], tmp_path / "log.jsonl") == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed.pop("judge", None) == deliveries.JUDGE    # only without PyVRP: who judged
    assert printed == plan_round({"vans": 2})
