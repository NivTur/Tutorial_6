# GLOSSARY.md · Tutorial_6

One word for one thing. The agent uses these words, and knows the other names.
If an _Avoid_ word is listed under two terms, ask which one is meant.

**transit**
Days from pick-up to the customer’s door.
_Avoid_: lead time, delivery time

**total wait**
Packing time plus transit: the whole wait, from the order to the customer’s door.
_Avoid_: lead time

**packing time**
Days the warehouse needs to pack an order (2 days).

**express**
The faster service: 300 km per day, instead of 150.
_Avoid_: fast shipping

**round**
One van's morning: it leaves the roastery, visits its stops, and comes back.
_Avoid_: route, tour

**stop**
One café on a round, where the driver unloads (10 minutes).

**delivery window**
The clock times when a café can take its beans, for example 07:30–08:15.
_Avoid_: time window, opening hours

**late minutes**
Minutes the van arrives after a café's delivery window closes.
_Avoid_: time warp

**over the shift**
Minutes the van is back after 11:00, beyond the overtime we allowed.
_Avoid_: time warp

**overtime**
Minutes the driver works after 11:00. They are paid double.

**van**
One of our two delivery vans. Each holds 40 bags.
_Avoid_: vehicle, truck

**second trip**
The van goes home once, loads again (15 minutes) and goes out again.
_Avoid_: reload depot, multi-trip

**feasible**
A round with no late minutes, no minutes over the shift, and no more bags than the van holds.

**hand-off**
One café takes another café's bags with its own and carries them over. Only as Sam's notes say.

**run**
One call of deliveries.py with one plan. Every run from the terminal is written to runs/log.jsonl.
