#!/usr/bin/env bash
# Keep this run in runs/run-<n>/ (its log, its report, its scorecard and its harness),
# and start the next run with a fresh budget of 12.
cd "$(dirname "$0")" || exit 1
if [ ! -e runs/log.jsonl ] && [ ! -e docs/round-plan.md ]; then
  echo "Nothing to keep yet: run ./run-loop.sh first."
  exit 1
fi
n=1
while [ -e "runs/run-$n" ]; do n=$((n + 1)); done
mkdir -p "runs/run-$n"
uv run python score.py > "runs/run-$n/score.txt"
for f in runs/log.jsonl docs/round-plan.md runs/harness; do
  if [ -e "$f" ]; then mv "$f" "runs/run-$n/"; fi
done
cat "runs/run-$n/score.txt"
echo
echo "Kept in runs/run-$n/. The next run has a fresh budget of 12 runs."
echo "Change one thing (README, 'Tune the loop'), then: ./run-loop.sh"
