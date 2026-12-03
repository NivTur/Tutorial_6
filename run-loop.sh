#!/usr/bin/env bash
# Run the loop: start shop-helper inside the wall, on autopilot, and give it Sam's question (question.md).
# Then watch. Press Esc twice only if you decide to step in.
cd "$(dirname "$0")" || exit 1
if [ -e docs/round-plan.md ]; then
  echo "This run already has a report: docs/round-plan.md."
  echo "Score it (uv run python score.py), keep it (./new-run.sh), then run the loop again."
  exit 1
fi
# Keep a copy of the harness this run starts with, so you can compare runs later.
rm -rf runs/harness && mkdir -p runs/harness
cp -R question.md start-shop-helper.sh .github/agents .github/skills runs/harness/
exec ./start-shop-helper.sh -i "$(cat question.md)"
