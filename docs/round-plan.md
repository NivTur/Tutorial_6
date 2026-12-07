## Options

1. Selected round: one van with one second trip and the Harbour-to-Market hand-off. Ground cost: 390 ₪; back at 11:00 (run 3; docs/van.md:4-8; runs/log.jsonl:3).

## Final round

1. Run 3 of 12 (runs/log.jsonl:3; docs/sam-notes.md:9-10).
2. Plan run: `{"vans":1,"second_trip":true,"bags":{"Harbour":28},"optional":{"Market":0},"overtime_min":30}`. The van count, bag totals, second trip and overtime allowance use docs/today.md:5-6, docs/cafes.md:11, docs/sam-notes.md:13,15. The Market simulator setting is explained under assumptions.
3. Van 1: Station 07:30, Campus 08:00, home to reload 08:25, Harbour 09:10, Hilltop 09:55, Mall 10:20, back 11:00 (run 3 output; docs/cafes.md:26-32; docs/van.md:4-5).
4. Feasible: yes (no late minutes, over the shift, or bags over; runs/log.jsonl:3).
5. Ground cost: 390 ₪; overtime: 0 minutes; back: 11:00 (run 3 output; runs/log.jsonl:3; docs/van.md:4-8).
6. Market has no separate van stop in the ground plan; Harbour's owner carries Market's 8 bags with Harbour's 20 and takes them to Market before 10:00. Sam's note says to phone the owner first (runs/log.jsonl:3; docs/cafes.md:11; docs/today.md:6; docs/sam-notes.md:6-7).
7. Sam's rules:

   | Sam's rule | pass / fail / assumption | where it is written (file:line) |
   |---|---|---|
   | The proposed Market window is 08:00-09:00, but its start date is unknown. | assumption | docs/sam-notes.md:5 |
   | With one van, Harbour's owner can carry Market's bags, and must be phoned first. | assumption | docs/sam-notes.md:6-7 |
   | Hilltop's 6-bag order starts on 1 January, not tomorrow. | pass | docs/sam-notes.md:8; docs/today.md:3,7 |
   | Use no more than 12 runs. | pass: run 3 of 12 | docs/sam-notes.md:9-10; runs/log.jsonl:3 |
   | If a café must be let down, late is better than none; never let Station down, and tell Sam who. | pass: all cafés receive beans, with no late stop | docs/sam-notes.md:11-12; runs/log.jsonl:3 |
   | Up to 30 minutes' overtime is fine; more needs approval. | pass: 0 minutes' overtime | docs/sam-notes.md:13; runs/log.jsonl:3 |
   | Never skip a café or move its delivery window without asking. | assumption: Market is served by hand-off once arranged; no window is changed | docs/sam-notes.md:6-7,14 |
   | The van may go home once to reload. | pass: one second trip | docs/sam-notes.md:15 |
   | Station is never late. | pass: Station arrives at 07:30 within its 07:00-07:45 delivery window | docs/sam-notes.md:16; docs/cafes.md:10 |

8. Hand check: the van starts at 07:00, loading takes 15 minutes, and Roastery-to-Station takes 15 minutes, so Station is reached at 07:30 (docs/van.md:4-5; docs/cafes.md:26).

### Assumptions

- The Harbour owner can complete the hand-off and is phoned first, as Sam's note requires. Without that arrangement, Market is not served by this plan; arrange a separate Market stop and recheck the round (docs/sam-notes.md:6-7).
- The standing Market delivery window remains in place because Sam's proposed replacement has no start date and Sam says not to move a window without asking. The plan uses the documented hand-off before 10:00; if the 08:00-09:00 window is meant to govern tomorrow instead, recheck the hand-off timing with Market (docs/cafes.md:11; docs/sam-notes.md:5,7,14).
- `optional.Market: 0` is a simulator-only placeholder to omit Market as a separate van stop while the hand-off delivers its bags; it is not a choice to leave Market without beans. The 390 ₪ ground cost does not include any hand-off charge, which is not stated in the docs; add any actual charge if one applies (docs/cafes.md:11; docs/today.md:6; docs/van.md:6-8).

Stopped because: the plan passes every rule
