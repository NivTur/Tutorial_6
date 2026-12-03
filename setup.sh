#!/usr/bin/env bash
# Set up Tutorial 6 in one go: check your tools, install the ground, run the tests,
# check the agent and its blocks, test the lock, and open the wall's glass door.
# Safe to run again: it changes nothing that is already right.
cd "$(dirname "$0")" || exit 1
unset VIRTUAL_ENV   # a virtual environment left on from another folder (Week 5) would only add warnings

ok()   { printf '  \342\234\223 %s\n' "$1"; }
fail() { printf '  \342\234\227 %s\n    %s\n' "$1" "$2"; exit 1; }
step() { printf '\n%s\n' "$1"; }

echo "Tutorial 6 setup"

step "1. Where you are"
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) fail "This is Git Bash, not Linux." "Open the Ubuntu (WSL) terminal and run ./setup.sh there." ;;
esac
[ -f deliveries.py ] && [ -d .github ] || fail "This is not the Tutorial_6 folder." "cd ~/Tutorial_6, then ./setup.sh"
ok "in $(pwd)"

step "2. Your tools"
for tool in git python3 uv copilot; do
  command -v "$tool" >/dev/null 2>&1 || fail "$tool is not installed." "See the Week 4 handout, then run ./setup.sh again."
done
ok "git, python3, uv and copilot are installed"
version=$(copilot --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)
oldest=$(printf '%s\n%s\n' "$version" "1.0.118" | sort -V | head -n 1)
[ -n "$version" ] && [ "$oldest" = "1.0.118" ] || fail "Copilot CLI ${version:-?} is too old: autopilot needs 1.0.118 or newer." "Run: copilot update"
ok "Copilot CLI $version"

step "3. The ground (deliveries.py) and its packages"
uv sync --quiet || fail "uv sync failed." "Check your Wi-Fi, run ./setup.sh again, then tell your TA (README, 'If uv sync fails')."
judge=$(uv run python -c 'import importlib.util as u; print("PyVRP" if u.find_spec("pyvrp") else "the built-in check (tests/oracle.py)")')
ok "installed; rounds are judged by $judge"
cost=$(uv run python -c 'from deliveries import plan_round; print(plan_round({"vans": 2})["cost"])') \
  || fail "deliveries.py did not run." "Tell your TA."
ok "the ground answers: two vans cost $cost ₪ (a test, not counted in the run log)"

step "4. The tests"
result=$(uv run pytest -q 2>&1 | tail -n 1)
case "$result" in
  *failed*|*error*) fail "The tests fail: $result" "Run uv run pytest -q to see which, and tell your TA." ;;
esac
ok "$result"

step "5. Your agent and its blocks"
grep -q 'skills: \["shop-rules", "glossary-check", "round-report"\]' .github/agents/shop-helper.agent.md \
  || fail "The agent's skills: line is not the one this week needs." "Line 5 of .github/agents/shop-helper.agent.md must be: skills: [\"shop-rules\", \"glossary-check\", \"round-report\"]"
for f in .github/skills/shop-rules/SKILL.md .github/skills/glossary-check/SKILL.md \
         .github/skills/round-report/SKILL.md GLOSSARY.md .github/hooks/protect-contract-test.json \
         .github/hooks/protect-contract-test.py question.md score.py; do
  [ -f "$f" ] || fail "$f is missing." "Run git status; git checkout -- $f brings it back."
done
ok "shop-helper with rules, glossary, glossary-check and round-report"
ok "Sam's question (question.md) and the scorecard (score.py)"

step "6. The lock (no AI: the hook is tested by hand)"
deny=$(echo '{"toolName":"edit","toolArgs":{"path":"docs/cafes.md"}}' | python3 .github/hooks/protect-contract-test.py)
allow=$(echo '{"toolName":"edit","toolArgs":{"path":"docs/round-plan.md"}}' | python3 .github/hooks/protect-contract-test.py)
case "$deny" in *'"deny"'*) ;; *) fail "The lock did not block an edit to docs/cafes.md." "Tell your TA." ;; esac
[ -z "$allow" ] || fail "The lock blocked the report, docs/round-plan.md." "Tell your TA."
ok "it blocks docs/cafes.md and lets the agent save docs/round-plan.md"

step "7. The wall"
door="$HOME/.local/share/uv"
if ! copilot config sandbox.userPolicy.filesystem.readonlyPaths 2>/dev/null | grep -qxF "$door"; then
  copilot config sandbox.userPolicy.filesystem.readonlyPaths "$door" >/dev/null \
    || fail "Could not save the glass door in your Copilot settings." "Tell your TA."
  ok "glass door saved: the agent may read uv's Python inside the sandbox ($door, read-only)"
else
  ok "glass door already saved ($door, read-only)"
fi
chmod +x start-shop-helper.sh run-loop.sh new-run.sh
ok "start-shop-helper.sh, run-loop.sh and new-run.sh can run"

step "Ready."
echo "  Next: ./run-loop.sh"
echo "  When Copilot asks 'Enable autopilot mode', press 3 (Manual Approval). Never 1: it takes the wall down."
