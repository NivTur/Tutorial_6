#!/usr/bin/env bash
# Start shop-helper inside the wall, on autopilot.
cd "$(dirname "$0")" || exit 1
unset VIRTUAL_ENV   # a virtual environment left on from another folder would only add warnings
# 1. The glass door: lets Python start, Read-Only. Saved the first time; skipped after that.
door="$HOME/.local/share/uv"
if ! copilot config sandbox.userPolicy.filesystem.readonlyPaths 2>/dev/null | grep -qxF "$door"; then
  copilot config sandbox.userPolicy.filesystem.readonlyPaths "$door" >/dev/null || exit 1
fi
# 2. The wall, the agent, and autopilot. Every flag below lasts for this run only; nothing is saved.
#   --agent shop-helper           Your Week 5 agent, with its rules, skills and lock.
#   --sandbox                     The wall: every shell command the agent runs stays inside it.
#   --autopilot                   The agent works on its own until the job is done. It does not stop to
#                                 ask you. You still see every step; press Esc twice to stop it and type.
#   --max-autopilot-continues 8   It may carry on by itself at most 8 times, then it stops and waits for you.
#   --allow-tool='shell(uv)'      It may run uv commands without asking: the ground (uv run python
#                                 deliveries.py '<plan>') and the tests. Copilot names every uv command
#                                 just "uv", so a rule for "uv run" alone would never match.
#   --allow-tool='write(docs/round-plan.md)'
#                                 It may save its report to this one file without asking.
#   --deny-tool='shell(git push)' It may never push, even if asked. A deny rule beats every allow rule.
# Anything else that would ask you first (another file, git add, git commit, a command outside the
# wall) is refused on autopilot: the agent is told no and goes on. You commit yourself.
exec copilot --agent shop-helper --sandbox --autopilot --max-autopilot-continues 8 \
  --allow-tool='shell(uv)' \
  --allow-tool='write(docs/round-plan.md)' \
  --deny-tool='shell(git push)' \
  "$@"
