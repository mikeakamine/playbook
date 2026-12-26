# Lessons

The 13 core lessons are below. Start with them. Another 177 are grouped by topic, for when you hit that kind of problem:

| Topic | Lessons | About |
|---|---|---|
| [Speed and cost](speed-and-cost.md) | 15 | Slow jobs, wasted work and what usage numbers hide |
| [Testing](testing.md) | 21 | Tests that pass for the wrong reason |
| [Review and planning](review-and-planning.md) | 19 | Reviewing, estimating and choosing work |
| [Agents and models](agents-and-models.md) | 21 | Running several agents, prompts, model choice and approvals |
| [Operations](operations.md) | 31 | Scheduled jobs, retries, queues and releases |
| [Data](data.md) | 35 | Imports, syncs, stale values and missing rows |
| [Apps and web](apps.md) | 24 | Phone apps, widgets, screens and web pages |
| [Security and privacy](security.md) | 11 | Access rules, secrets and what agents may read |

Each one: what happened, then what to do.

## Speed

### 1. Look for work repeated inside a loop before anything clever
A refresh took 38 seconds. For each of about 360 comments it turned every backlog row into text and split it into
words again, although the rows never changed. Preparing each row once, before the loop, cut it to about 2 seconds
in a 15-line change.

**Do:** time the steps and find the slow one. In its inner loop, ask of each line: does this depend on the loop
variable? If not, move it out. Do this before adding a cache, parallel work or a new tool.

```python
# before: every row is converted again for every comment
for comment in comments:
    for row in rows:
        blob = json.dumps(row).lower()
        ...

# after: once per row
prepared = [(row, json.dumps(row).lower()) for row in rows]
for comment in comments:
    for row, blob in prepared:
        ...
```

### 2. Put the cheap test in front of the expensive one
The same change checked `needle in text` before running a regular expression. Most rows fail the cheap test, so the
expensive one rarely runs.

**Do:** use this only when failing the cheap test guarantees failing the expensive one. Otherwise results change.

### 3. Prove the fast version gives the same answer
The old and new versions ran on the same real data and their outputs matched before the change went in.

**Do:** save the old output, compare it with the new, and report the comparison next to the timing.

## Quality

### 4. When repairs stop converging, change the approach
A fixed limit on repair rounds stopped work that was nearly finished. No limit lets an agent patch a bad design forever.

**Do:** keep repairing while each review finds fewer blocking problems than the one two rounds earlier and no fixed
problem returns. When that stops being true, change something real: drop the failing part, rebuild with a simpler
design, or give the findings to a different builder. Park the work after three approaches, noting what each taught.

### 5. Two failed fixes usually share a wrong assumption
**Do:** write the assumption in one sentence, find an observation that would differ if it were false, and look. Only
then write the third fix.

### 6. The reviewer must not be the builder
A reviewer that has read the builder's reasoning tends to accept it.

**Do:** review in a fresh context, given only the requirement and the change. Tie approval to that exact version; any
later edit needs a new review.

## Working with several agents

### 7. Many readers, one writer
Reading and research split well. Two agents editing the same files do not.

**Do:** give each file, main branch and shared device a single owner. Bundle jobs that touch the same file.

### 8. A job is not ready until someone can check it
Vague jobs come back as confident work on the wrong thing. Some jobs had already shipped weeks earlier.

**Do:** before starting, write one check that fails today and will pass when the job is done. Also search the main
branch to see whether it already exists.

### 9. The number of agents at once sets the cost
Eight agents at once used up a usage window at about 39% an hour. Coordination and review can also cost more than the building.

**Do:** start with one agent. Go up to about four only for independent jobs, and track coordinating, building and
reviewing separately.

### 10. Do not use the smallest model where a blank has a meaning
A small model wrote empty lists into a data file. There, an empty list meant "researched, nothing found", so the
file looked complete and was wrong.

**Do:** use small models for mechanical work with an exact check. Use a stronger one for edits that carry meaning.

## Operations

### 11. Mark a job done after it succeeds, not when it starts
A daily refresh timed out, but had already recorded that it ran, so it would not have tried again until the next day.

**Do:** write the "done" marker last. Test the case where the job dies halfway.

### 12. A zero may mean the meter is broken
A cost report showed zero spend for a whole run because its collector had been failing for days.

**Do:** show when the data was last updated beside the number, and show "unknown" when it is stale.

### 13. Ask for one decision, with a default
Open questions pile up unanswered.

**Do:** make one recommendation the person can accept or reject, and say what happens if they do not answer. Never use a
default for anything that cannot be undone.
