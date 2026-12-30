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

## 5. Keep improving
Building alone runs out of good work. Let each run also move one improvement cycle forward, so it does not depend on someone thinking of ideas:

**pick a question -> study it -> attack the ideas -> queue what survives -> a later run builds it -> check whether it was used -> pick again**

- Give each run one research turn. What the person said or did comes first.
- About once a week make that turn a full `product-study`. Rotate the subject: an app, a web app, a tool, a process.
- Do not build an idea in the run that found it, so the person can see it and say no.
- Give every idea a use count, a threshold and a date. Spend at least one turn in three checking ideas already released.
- Give more turns to the sources whose ideas get *used*. Being built proves little.
- Keep it inside the run's own budget. It adds no permission to publish, message or spend.

The step most likely to be skipped is checking. In one setup, 158 ideas had been named and only 12 had a clear "used" or "not used".

## 6. Close
- Rerun the tests after merging, not only before.
- Report, in order: what the person must do, what they can now use, what did not finish and why.
- Compare estimates with actuals, and change one thing for next time.
