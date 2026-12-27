# Speed and cost
Slow jobs, wasted work and what usage numbers hide. 15 lessons, strongest first. The core lessons are in [README.md](README.md).

### Meter attempts even when they produce no result

**What happened:** A success-only report missed six failed attempts because the streaming API returned usage only in its final message. The attempt ledger also exposed a separate accounting loss where a second successful run overwrote the first run's cost.

**Do this:**
- Append one row per attempt, including retries and failures.
- Leave usage unknown when final counters never arrive.
- Reconcile observed usage with the provider's meter and keep daily summaries separate from attempt records.

**When it does not apply:** The provider already supplies authoritative per-attempt telemetry that covers failed calls.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Every attempt is still logged, including failures, with unknown usage left blank.

### Profile writes during routine state saves

**What happened:** Every playback-position save made a phone app sort its entire library again and write about 8 MB to a temporary file. After the fix, a minute of simulated playback went from about 170 MB of writes to about 0.15 MB. The physical-device improvement was still unverified.

**Do this:**
- Measure bytes written during one minute of ordinary use.
- Trace frequent saves through their observers and derived views.
- Rerun the same workload after the change and verify physical devices separately.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. The write measurement became a test, and later device readings confirmed a very large drop.

### Shrink the coordinator context that gets resent

**What happened:** Turns resumed after an hour made up a small share of measured work and a much larger share of measured usage cost. Restart frequency stayed roughly steady. As more bounded work moved to subagents, the main context halved and the measured cost per cold restart fell. An earlier analysis also found that most turns in the costly group followed a gap of more than an hour. A later run recorded that reopening a finished session reloads its old transcript, while a fresh parent could recover its task state from saved files.

**Do this:**
- Measure resumed turns separately from ordinary turns.
- Delegate bounded work with compact briefs and collect concise results.
- Compare the cost per restart as well as how often restarts happen.

**When it does not apply:** The runtime does not resend prior context on resume.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Work is still delegated with short briefs. Closing the coordinator early was also tried and did not lower the cost.

### Clock and score repair work when comparing reviewers

**What happened:** In one replay with the same model, medium and highest effort both matched 29 of 30 reference verdicts. Medium found 27 of 40 known blockers versus 30 of 40 at highest effort, flagged 26 additional blockers versus 37, and averaged 0.6 minutes per review versus 2.0. Each effort level ran once, and live repair rounds were unmeasured.

**Do this:**
- Replay identical cases at each effort level.
- Track missed blockers, additional findings, and review time together.
- Shadow the candidate on live reviews and measure the repair rounds it actually creates before changing the gate.

*How sure: tested against an alternative.*

**Outcome:** Used in some places. Replays now track speed and extra findings, but the planned live shadow trial has not run.

### Measure model cost per completed task

**What happened:** At the same token mix, one model would cost 3.1 times as much as the comparison model. It still ranked near the middle on observed total cost and reached the same stage in a third as many messages with a quarter as many cache-read tokens.

**Do this:**
- Give each model the same task and acceptance check.
- Count turns, cache activity, and repairs through completion.
- Compare total cost for accepted outcomes using the observed token mix.

**When it does not apply:** The workload has a fixed token mix and interaction count across models.

*How sure: seen once.*

**Outcome:** Still used. Models are still compared on cost per finished, accepted task.

### Audit streamed usage against an independent meter

**What happened:** A collector kept the first usage snapshot for each streamed request, reporting 7.7k output tokens where the provider reported 129.6k. Its cross-check agreed because it repeated the same first-snapshot rule.

**Do this:**
- Group records by request identity and inspect how usage changes across blocks.
- Use the provider's final counters when available. Use the per-field maximum only for cumulative counters that never decrease.
- Compare a real session against the provider's meter and separately count uniquely identified tool calls.

**When it does not apply:** The provider defines each record as a usage increment instead of a cumulative snapshot.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The usage collector now keeps the largest running count per request, guarded by a test.

### Measure cold starts before changing the loading UI

**What happened:** Two fixes targeted a launch freeze without ending it, and one suspected operation took 0.6 seconds and was already asynchronous. A launch trace captured phases before the first frame, when a spinner could not yet appear. The trace was kept in the shipping build to help diagnose freezes that reproduced on a real phone with real data.

**Do this:**
- Record phase timings and peak concurrency before the first frame.
- Capture a trace on a cold start with the real workload.
- Use the trace to choose the next change.

**When it does not apply:** The delay starts after the first frame and an existing trace already isolates it.

*How sure: seen once.*

**Outcome:** Still used, but it did not help. Timing traces stayed in the app, but the freeze turned out to be a deadlock found by sampling the hung process.

### Resume expensive pipelines from completed artifacts

**What happened:** An upload failed after generation and rendering had already finished. Retrying from the source paid for rendering again, so the pipeline added a publish-only path that reused the completed output.

**Do this:**
- Persist expensive intermediate artifacts and the metadata needed for delivery.
- Give the delivery stage its own retry entry point and make repeat attempts safe.
- Verify the artifact's recorded destination and apply the original publication checks before retrying.

**When it does not apply:** The intermediate artifact is incomplete, invalid, or too stale to publish.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Delivery can still be retried on its own, reusing finished audio, and tests guard that path.

### Check which billing mode a subprocess inherited

**What happened:** A headless model command was authenticated to a subscription and intended to use its allowance. Loading settings for an unrelated service could also supply a model API key and switch the command to metered billing.

**Do this:**
- Give scheduled model processes an explicit environment.
- Load only the credentials each subprocess needs.
- Verify the effective billing mode before doing work and stop if it differs from the intended mode.

**When it does not apply:** Metered billing is intentional and the job verifies that billing mode.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Model jobs strip metered keys and several verify billing first, but the general scheduled-job runner skips the verification.

### Deduplicate replayed usage by stable event ID

**What happened:** Resumed and forked sessions copied prior messages into new transcript files. In one usage audit, 53% of the records were duplicates. Deduplicating by message ID removed that source of inflation.

**Do this:**
- Identify which usage records are replayed on resume or fork.
- Deduplicate by the provider's stable event or message ID.
- Check totals on a session and a fork that shares its history.

**When it does not apply:** The metric intentionally counts every replay or includes separately billed replay events.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Usage is still counted once per message ID, with tests covering copied and forked history.

### Poll existing telemetry without waking a model

**What happened:** A status command invoked a model just to display usage readings that already existed on disk. Running it on a timer consumed the resource it was watching, so the replacement read and rendered the telemetry directly. In a 7-day audit, 83 of 84 runs of a recurring check had nothing to process. Each empty run used ~1.7M tokens because the check woke a model with a large context.

**Do this:**
- Read structured status from its existing store.
- Use ordinary code for polling and rendering.
- Invoke a model only when a change calls for interpretation or judgment.

**When it does not apply:** There is no machine-readable status and interpreting the available evidence is the task.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Most polling now runs as plain code, but at least one daily check still wakes a model just to look.

### Measure compaction using cache reads

**What happened:** On the same records, a detector flagged 5 possible compactions using total prompt size and 217 using cache reads. Compaction rewrote the reduced context, so new cache writes largely offset the read drop in the total.

**Do this:**
- Inspect cache reads and writes as separate series.
- Check candidate signals against known compaction events.
- Calibrate the threshold using the same series the detector evaluates.

**When it does not apply:** The platform emits reliable compaction events directly or its cache counters have different semantics.

*How sure: tested against an alternative.*

**Outcome:** Still used. The usage dashboard still detects compaction from cache reads, while the collector also reads explicit compaction markers.

### Reserve quota for review and closeout

**What happened:** In one run, usage in the short quota window went from 8% to 72% in 95 minutes while weekly usage moved from 76% to 83%. In another run, new builds stopped before the run's target, but the account-wide reading finished 1 percentage point over it during closeout.

**Do this:**
- Check the shortest applicable quota window as well as the weekly one.
- Reserve capacity for review, repairs, and release verification before admitting builds.
- Measure the reserve used at closeout and adjust it from repeated observations.

*How sure: seen several times.*

**Outcome:** Used in some places. Sprint rules still ask for a review reserve, but code projects burn rate and nothing tunes the reserve from closeouts.

### Cap request concurrency before the transport queues it

**What happened:** A cold launch peaked at 80, 57, and 15 concurrent requests across three endpoints. The transport hid some queueing and a provider throttled bursts, so the client switched to batches of six and started with the records the user would see first.

**Do this:**
- Measure peak in-flight requests by endpoint as well as totals.
- Bound concurrency at the caller and pace starts against provider quotas.
- Queue immediately visible work ahead of background work.

**When it does not apply:** An existing shared scheduler already enforces both concurrency and rate limits.

*How sure: seen once.*

**Outcome:** Used in some places. Concurrency is still capped with visible items first, but request starts are not paced against per-minute provider limits.

### Count overlapping telemetry fields only once

**What happened:** A report summed reasoning tokens on top of output tokens even though output already included them. The regression total dropped from 195 to 160 tokens after the chart and total were corrected. The collector also used verified version metadata to decide whether a recorded zero was meaningful.

**Do this:**
- Verify which child counters are already included in a reported total.
- Use a fixed fixture to check both the numeric total and the stacked display.
- Treat unversioned zero as unknown when coverage depends on the producer version.

**When it does not apply:** The provider documents the counters as disjoint.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The double count was fixed in the main code and a fixed test case guards it.
