# Tried and dropped

Approaches that were really tried in this work and then given up, so nobody has to repeat them. Many are small samples from one
person's projects: treat them as a warning to test first, not as proof.

| What was tried | Result |
|---|---|
| Written descriptions in place of saved screenshots | Did not help |
| A fixed limit on repair rounds after a failed review | Replaced |
| The smallest model for data-file edits | Replaced |
| Running eight agents at once | Replaced |
| A daily limit on automatic work starts | Replaced |
| Waking a model on a timer to check for work | Replaced |
| A separate review for every branch | Replaced |
| A backlog item for every minor review finding | Replaced |
| Unattended auto-merge with automatic repair | Dropped |
| Fuzzy text matching to tell whether two requests are the same | Replaced |
| Command-checking guards built to stop deliberate evasion | Replaced |
| Closing a long-running coordinator early to keep its context small | Did not help |
| The most expensive model as the everyday code reviewer | Dropped |
| A cheaper model as the only code reviewer | Did not help |
| Higher reasoning effort for small build jobs | Did not help |
| A nightly approval card for merging finished work | Dropped |
| Clearing a review backlog smallest change first | Did not help |
| Filing a ticket so someone else clears uncommitted edits | Did not help |
| A phone alert for each item as it crossed a threshold | Replaced |
| Saving a whole shared list on every edit | Replaced |

### Written descriptions in place of saved screenshots

**What was tried:** Pictures take most of the room in saved agent transcripts, so the plan was to store a written description, or the extracted text, instead of each screenshot.

**What happened:** On 31 pictures and 124 questions, descriptions answered 73% and extracted text 56%. Descriptions were often wrong about how things looked. A copy shrunk to 1,000 pixels answered 95%, the full picture 98%.

**Now:** Small pictures are kept, shrunk; pictures a person sent stay full size.

### A fixed limit on repair rounds after a failed review

**What was tried:** Work was parked after two, later four, rounds of fixes, so an agent could not patch forever.

**What happened:** It stopped work that was still getting better with each round.

**Now:** Repair while each review finds fewer serious problems and none returns; otherwise change the approach, and park after three approaches.

### The smallest model for data-file edits

**What was tried:** A small, cheap model was given a routine edit to a data file in an unattended run.

**What happened:** It wrote empty lists where an empty list meant 'researched, nothing found', so the file looked complete and was wrong. The merge was reverted.

**Now:** Small models do only mechanical work with an exact check; anything where a value carries meaning goes to a stronger one.

### Running eight agents at once

**What was tried:** An unattended run used eight parallel agents to get through more work in the time available.

**What happened:** The short-term usage allowance burned at about 39% an hour, and coordination rather than job count set the pace.

**Now:** At most about four at once, each shared resource owned by one agent.

### A daily limit on automatic work starts

**What was tried:** A scheduler was allowed to start unattended runs at most twice a day, later also spaced hours apart, as a safety brake.

**What happened:** It left paid-for allowance unused while ready work waited.

**Now:** Starts are limited only by remaining budget, running work and memory.

### Waking a model on a timer to check for work

**What was tried:** Scheduled jobs and in-session timers started a model every few minutes just to see whether anything needed doing.

**What happened:** In a seven-day audit, 83 of 84 runs of one scheduled check found nothing, each still loading a large context.

**Now:** A plain script checks first and starts a model only when there is work.

### A separate review for every branch

**What was tried:** Each parallel builder's work was sent to its own independent review.

**What happened:** Reviews came to 54% of the total cost across several runs.

**Now:** Builders never request review; the coordinator bundles each repository's work and reviews it once.

### A backlog item for every minor review finding

**What was tried:** So that non-blocking findings could not vanish with the report, each approved review filed a follow-up item.

**What happened:** Over 1,100 of about 5,600 backlog items came from these follow-ups.

**Now:** Only findings someone would notice, or that risk data, are filed; the rest go to a notes list per file.

### Unattended auto-merge with automatic repair

**What was tried:** A program reviewed finished agent branches, merged the approved ones and queued a repair job for the failed ones.

**What happened:** It still had six serious review findings after its last allowed repair, and its safety allow-list reached only 25 branches. A later version dropped automatic repair.

**Now:** A failed branch is parked with the evidence; repairs are picked up as ordinary work.

### Fuzzy text matching to tell whether two requests are the same

**What was tried:** Open requests carried between runs were matched by word overlap so that reworded ones would not be listed twice.

**What happened:** Review found six blocking faults: it could treat different asks as one and close something still open.

**Now:** Exact text identity, with any alias joined by hand and only an explicit record closing an item.

### Command-checking guards built to stop deliberate evasion

**What was tried:** A guard that reads shell commands before they run was hardened after each review against ever more contrived ways around it.

**What happened:** One permission guard went through four repair rounds, and no local text check can stop a process set on evading it.

**Now:** Such guards are judged on stopping accidents and habits and failing closed; real enforcement belongs on the server.

### Closing a long-running coordinator early to keep its context small

**What was tried:** For a ten-run trial, the coordinating agent stopped taking new work once its context passed a set size.

**What happened:** Cost per finished job did not fall. It was about 4% higher than in the 25 runs before, which is within normal variation.

**Now:** The trial switched itself off; the limit was not made a rule.

### The most expensive model as the everyday code reviewer

**What was tried:** Reviews were moved to the top model while its separate allowance looked unused.

**What happened:** Over 12 reviews the findings were real, but it drew the shared allowance about 1.6 times as fast and helped force an overnight run to be cancelled.

**Now:** Routine reviews use the next tier down; the top model is used sparingly.

### A cheaper model as the only code reviewer

**What was tried:** Past failed reviews were replayed to see whether a cheaper model could stand in for the strong reviewer.

**What happened:** A first pilot matched 6 of 6. It did not repeat: a mid-size model approved 6 of 30 changes the strong one had blocked, and a low-cost open model agreed on only 11 of 30 verdicts.

**Now:** Cheaper models build; the release review stays with a strong model.

### Higher reasoning effort for small build jobs

**What was tried:** Small and medium jobs were split between medium and high effort to see whether high landed more.

**What happened:** With 8 jobs each, both passed first review 6 times; medium landed 8 and high 6, the two misses unrelated to effort.

**Now:** Medium by default; more effort only for hard concurrency or meaning-heavy work, or after a failure.

### A nightly approval card for merging finished work

**What was tried:** Reviewed, tested branches were collected into one card for a person to approve each night.

**What happened:** Finished work sat waiting; four releases waited all day for a yes.

**Now:** Anything that passed review and tests and can be undone is merged without asking.

### Clearing a review backlog smallest change first

**What was tried:** To work down unreviewed branches, the smallest changes were picked first, expecting more to get through per run.

**What happened:** The count went from 158 to 161 and the experiment was reverted.

**Now:** Branches are picked by a script that skips ones which already conflict.

### Filing a ticket so someone else clears uncommitted edits

**What was tried:** Finished work could not be merged because other sessions had left edited files in the way, so an item naming them was added to the backlog.

**What happened:** Six merges were still blocked afterwards, the same as before.

**Now:** Nothing new: the step was dropped, and the loop just skips blocked branches.

### A phone alert for each item as it crossed a threshold

**What was tried:** The server sent a push the first time anything moved past a set level.

**What happened:** One day brought 73 pushes, 55 about things the reader had no stake in, and a name that kept moving was never reported again.

**Now:** An hourly ranked digest of the top few, with a daily budget.

### Saving a whole shared list on every edit

**What was tried:** A web page wrote back its full copy of a shared checklist after each tick, add or remove.

**What happened:** Two people, or a tab that had not refreshed, silently overwrote each other's changes, including typed text.

**Now:** Each edit is sent as one change and merged by item id.
