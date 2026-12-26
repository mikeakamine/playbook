---
name: sprint-plan
description: Plan, run and close a stretch of unattended agent work on a backlog. Use when someone wants several backlog items worked on while they are away.
---

# Sprint plan

## 1. Before starting
- State one goal: what will be finished and usable at the end.
- Set the limits: end time, usage budget, and what agents may not do (publish, message people, change accounts, delete data).
- Confirm the usage numbers are fresh. A stale meter reads as "nothing spent".

## 2. Choose the work
An item is ready only if all of these hold:
- one check exists that fails now and will pass when it is done;
- it is not already on the main branch, and nobody else has it;
- it does not depend on an unanswered question;
- merging it changes nothing live without a person knowing.

Rank by what the person will notice. Work that is nearly finished comes before new work.

## 3. Estimate and assign
- Write an estimate per item before starting and do not edit it later. Include review and repair time.
- Use the cheapest model that can do the job; stronger ones for security, money, data structure and edits that carry meaning.
- Run at most about four agents at once. One owner per file and per shared device.
- Each brief states the goal, the output format, the sources to use, the limits and the check.

## 4. Run
- When one finishes, start the next ready item. Finishing the first list is not a reason to stop.
- Review each result in a fresh context. Repair while it converges; otherwise change the approach.
- Stop when the goal is met, the time or budget ends, or nothing ready remains. Record which.

## 5. Close
- Rerun the tests after merging, not only before.
- Report, in order: what the person must do, what they can now use, what did not finish and why.
- Compare estimates with actuals, and change one thing for next time.
