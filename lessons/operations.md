# Operations
Scheduled jobs, retries, queues and releases. 31 lessons, strongest first. The core lessons are in [README.md](README.md).

### Put a wall-clock deadline around the entire stream

**What happened:** A streaming request sat for 72 minutes on 0.59s of CPU. Server-sent ping frames kept resetting the per-read timeout even though the operation made no progress, so the job gained a deadline covering the stream and all retries. A background fetch could stall on a server that kept the response alive by dripping bytes. The replacement gave the entire operation a 90-second wall-clock deadline covering connection, headers, and body. It also rejected bodies shorter than their declared length before caching them.

**Do this:**
- Start the deadline before the first attempt.
- Give retries only the time remaining in the original budget.
- Leave time before the host cuts off execution to record the outcome.

**When it does not apply:** The stream is intentionally open-ended and has its own supervision.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Whole-operation deadlines guard the main jobs, but one web fetch still relies on a per-read timeout.

### Treat a lost response as an unknown write outcome

**What happened:** One sync retry treated a transport exception as proof an insert had rolled back, even though only the response might have been lost. A separate notification sender could release its deduplication claim after a connection failure even if the notification had gone out. One publishing flow could upload successfully and then fail to record confirmation, leaving a retry able to publish again. A separate follow-up flow could queue another publication when a publication marker existed without verification. Both changes stopped automatic repeats and flagged the need to verify the outcome.

**Do this:**
- Distinguish a confirmed rejection from a request whose outcome is unknown.
- Keep the deduplication claim when delivery is uncertain.
- Reconcile the destination before repeating a write that may already have happened.

**When it does not apply:** The destination guarantees that retries with the same key are idempotent.

*How sure: seen several times.*

**Outcome:** Used in some places. Most senders keep the claim when delivery is uncertain, but one alert path still retries after a lost response.

### Invalidate stale receipts before replacing export files

**What happened:** An export retry failed halfway through a table while the previous manifest still marked the export complete. The replacement invalidated the manifest first, verified temporary files before replacing the originals, and published a new success manifest last. A half-finished rebuild could leave a ready marker behind after the output it referred to had changed. The repair required the file on disk to match the marked artifact, and two new tests failed on the earlier version before the full suite of 3,156 tests passed.

**Do this:**
- Invalidate the previous success receipt before modifying anything it vouches for.
- Verify each temporary file before atomically replacing the original. For JSON Lines, check the row count, parseability, byte count, and final newline.
- Publish the complete manifest only after every file passes.

**When it does not apply:** Each attempt writes a fresh immutable generation and publishes it through a single atomic pointer swap.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Old success markers are still cleared first and republished only after verification, with tests.

### Read back the state a sync claims to have written

**What happened:** A swallowed write refusal left a server mirror incomplete for weeks. Reading the stored records after each sync made it possible to detect the mismatch and suppress a warning when a write reported an error but the server already held the intended state. A command reported a successful edit without saving it, and its default output could hide part of the stored record.

**Do this:**
- Read back just the fields needed to verify the result.
- Compare the intended and stored records, not just the write response.
- Publish only the latest sync's verification result.

**When it does not apply:** The write response itself authoritatively returns the full committed state visible to consumers.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. The app still reads stored records back after syncing and only marks success when they match.

### Bind resumable artifacts to their actual inputs

**What happened:** A resume shortcut trusted an existing manifest and reused old audio after the script had changed. Binding the manifest to the ordered speaker and text inputs made the shortcut detect edits while still allowing unchanged segments to be reused. An audio pipeline keyed its resume manifest on the raw script and silently reused output after pronunciation rules changed. A legacy manifest also reused stale audio after script edits on both backends. Once transformed input was checked, a stale render also had to go through the paid-attempt cap.

**Do this:**
- Record a fingerprint of the effective inputs in the top-level manifest, including text after pronunciation rules are applied.
- Check it before a resume shortcut can bypass per-step validation.
- Preserve stale artifacts separately and reuse only parts whose own inputs still match.

**When it does not apply:** The manifest is already addressed by immutable input identity.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Resume shortcuts still check a fingerprint of the actual inputs, including pronunciation changes, before reusing audio.

### Require delivery evidence beyond HTTP success

**What happened:** A notification endpoint could return HTTP success while reporting zero successful sends. One queue dropped those entries, and another sender treated HTTP success alone as sufficient. The fixes inspected the response body and handled zero sends explicitly.

**Do this:**
- Check the service's reported send count and duplicate status.
- Retain retryable undelivered payloads with a bounded retry policy.
- Report expired or permanently failed items separately from successful sends.

**When it does not apply:** The operation's stated milestone is acceptance into a durable delivery queue.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Most notification senders check the delivery count, but a couple still treat a successful web response as delivered.

### Lock quota checks through reservation

**What happened:** Concurrent dispatch checks observed [0, 0, 1] running jobs before the fix and [0, 1] after the check and claim shared a lock. In a separate review runner, eight concurrent calls passed a one-run cap before reservation became atomic. Afterward, only one launched.

**Do this:**
- Use the same lock for every entry point that shares the cap.
- Check capacity and persist the reservation before releasing the lock.
- Run the job and sleep for retries outside the lock.
- Test simultaneous callers at the last available slot.

**When it does not apply:** The queue or backing store already enforces admission atomically.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Capacity checks and reservations still happen under one lock, with tests for simultaneous callers.

### Check remaining time immediately before committing side effects

**What happened:** A regression test showed that an alert request could still claim and send at 41 seconds, suppressing the next run. The fix checks the 40-second cutoff before claiming. In a separate benchmark run with 3,000 calls across 200 sessions, a refresh took 120.9 ms and published no verdict after missing its deadline.

**Do this:**
- Measure elapsed time from request start.
- Recheck after slow reads and just before claiming or publishing.
- Skip a claim when the deadline has passed, and invalidate an older result if it could be mistaken for a result about newer inputs.

**When it does not apply:** The deadline is advisory and late results remain valid.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Time limits are still rechecked right before claiming or publishing, with a regression test.

### Confirm the scheduler will actually reach new code

**What happened:** An automated reporter passed its tests but was attached to a job that had been switched off. The proposed repair moved it to an active scheduled job, with the first real invocation still to be verified. In a separate case, a manual request returned HTTP 200 while the scheduler was still disabled.

**Do this:**
- Trace the new code from the enabled scheduler entry.
- Check the installed configuration and recent invocations.
- Observe the first real invocation and verify its expected effect.

**When it does not apply:** The code is intended to run manually.

*How sure: seen several times.*

**Outcome:** Used in some places. A job monitor and one repair apply it, but at least one written scheduled check is not installed.

### Use separate keys for deduplication and attempt receipts

**What happened:** A notification ledger used the logical send key as its primary key. A second attempt to record the same send would hit a key conflict, leaving no receipt that identified the second sender.

**Do this:**
- Keep a unique logical key where senders claim work.
- Give each audit receipt its own identity and index the logical key for lookups.
- Record which deployment attempted the send and what outcome it observed.

**When it does not apply:** The table only claims work and attempt evidence is already kept elsewhere.

*How sure: seen once.*

**Outcome:** Still used. Send receipts got their own identity, so a second attempt at the same send can be recorded.

### Bisect rejected batches to save valid events

**What happened:** A single invalid event could cause the uploader to set aside all 200 events in a batch, including 199 valid ones. The revised uploader split rejected batches, set aside only individually rejected events, and limited isolation work to 16 additional requests per flush.

**Do this:**
- Split a batch after a validation rejection and resolve each half in order.
- Quarantine a rejected event only after it fails on its own.
- Advance the cursor only over resolved events and resume when the request budget is exhausted.
- Keep a way to retry quarantined events after a client fix.

**When it does not apply:** The batch is an indivisible transaction or a rejected request may already have applied some of its events without deduplication.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The uploader still splits rejected batches so only the bad events are set aside, and a test checks it.

### Check that an acknowledgement covers the version you sent

**What happened:** An upload queue deleted an entry after acknowledgement even if the entry had been rewritten while the upload was running. The queue now compares the stored copy with what was sent and leaves a newer copy pending.

**Do this:**
- Capture the queued payload or its revision before sending.
- On acknowledgement, compare and remove the entry in one operation that cannot race with a rewrite.
- Test an edit between request start and acknowledgement.

**When it does not apply:** Every queued entry is immutable and each revision has a unique queue key.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Upload queues still keep a newer copy when an older one is acknowledged.

### Treat an automatic deployment as part of the push

**What happened:** Pushing the main branch deployed directly to production. The pre-push report hid changed files after the first 12, missed project links below depth 4, and could drop repository-wide coverage when a nested deployment was also configured.

**Do this:**
- Discover every deployment linked to the repository before approving a push.
- Include repository-wide changes when any deployment covers the repository root.
- Show the full set of changed files covered by the deployments.

**When it does not apply:** The remote branch has no automatic deployment.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The pre-push check still reports whether a push deploys and lists every affected file.

### Keep remote reservations after the local launcher dies

**What happened:** A dispatcher could lose its local parent while the remote worker was still running. The repair kept both the remote slot and shared quota reserved until confirmed remote completion or the enforced deadline plus cleanup grace.

**Do this:**
- Persist the reservation before starting the remote worker.
- Release it on confirmed remote exit or once the enforced remote deadline and its cleanup grace period have both passed.
- Test local parent death while the remote worker's status is unknown.

**When it does not apply:** The launcher can prove its exit also terminates the worker.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Remote jobs keep their reservation after the launcher dies, and tests cover it.

### Allow for verified rounding at provider window boundaries

**What happened:** For an idle usage window, the provider rounded the reset timestamp up, placing fresh samples 0 to 6 seconds before the computed window start. That check contributed to ten waves containing 60 jobs being queued and cancelled before execution at 0% usage. The fix added a 10-second tolerance to the start comparisons.

**Do this:**
- Compare raw provider timestamps with the boundaries computed locally.
- Apply a bounded tolerance only where the rounding discrepancy was observed.
- Keep the reset, ceiling, and staleness checks in place.

**When it does not apply:** There is no evidence that the provider rounds timestamps.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The ten-second rounding allowance is still applied at usage window starts, with a test.

### Give delayed notifications an expiry tied to their claim

**What happened:** A notification queue held two intervention warnings and sent them 2.5 hours after both jobs had ended. The sender gained a validity deadline that expires irrelevant warnings before sending.

**Do this:**
- Attach a validity deadline when creating a time-sensitive warning.
- Check it both on initial submission and before releasing a held message.
- Record expiration so operators can distinguish it from a send.

**When it does not apply:** The notification remains useful regardless of delay.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Time-sensitive notifications still expire instead of arriving late, and expiry is recorded.

### Acknowledge webhooks quickly and expire stranded requests

**What happened:** A webhook service had no automatic retries, while downstream processing took 120-170s. A dropped event could leave a record pending indefinitely, and a uniqueness rule on pending records would then reject every new request.

**Do this:**
- Record enough information to resume the work before acknowledging the webhook, then process it asynchronously.
- Record the outcome where the caller can retrieve it.
- Expire stranded requests even if no later webhooks arrive, and test both dropped deliveries and crashes after acknowledgment.

**When it does not apply:** The caller requires a synchronous result and the entire operation fits its deadline.

*How sure: seen once.*

**Outcome:** Used in some places. The webhook answers quickly and works in the background, but stuck requests expire only when another request arrives.

### Run a missed-start check outside the monitored job

**What happened:** A failure alert could fire before a late retry succeeded. If the scheduled job never started, no alert would go out. A targeted run could also confuse the completion check until the expected run was tracked separately.

**Do this:**
- Track the expected run separately from manual or targeted executions.
- Run the watchdog somewhere it can still check for a missing attempt if the monitored job's host sleeps.
- Allow the retry window to finish before reporting the job as failed.

*How sure: seen once.*

**Outcome:** Used in some places. Some overdue-job checks exist, but most run on the same machine or only show when someone looks.

### Count eligible work after skipping deferred items

**What happened:** A worker with a limit of 1 sliced its oldest-first list before checking eligibility. The oldest item was deferred, so the worker repeatedly processed nothing and starved everything behind it. Counting only items taken up for processing removed the blockage. A recovery job selected the newest unfinished batch first and checked eligibility afterward. New ineligible work always won that selection, so the first version silently skipped the eligible missed batch behind it.

**Do this:**
- Check completion, backoff, and quarantine before consuming a processing slot.
- Count failed paid attempts against the budget.
- Test a deferred first item with an eligible item immediately behind it.

**When it does not apply:** The cap deliberately limits every candidate inspected, including skipped ones.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Limits still count only eligible items, so a deferred item no longer blocks the ones behind it.

### Scope command recovery to the actual failure reason

**What happened:** One wrapper retried without attribution whenever stderr mentioned a particular option, including when the option value was invalid or the error was unrelated. A publishing wrapper suggested retrying through a command that applied the same integrity refusal. Both recovery paths were narrowed to the failure that actually occurred.

**Do this:**
- Distinguish unsupported options from invalid values and unrelated execution failures.
- Confirm the proposed recovery can change the condition that blocked the original operation.
- Preserve the real error when no applicable recovery exists.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Retries and recovery hints are still limited to the failure that actually happened.

### Verify the source revision used to build releases

**What happened:** A release checkout lagged behind the reviewed revision, leaving two fixes out of use. In another run, the app changes were reviewed and pushed, but only 1 of 3 original commitments reached its declared delivery milestone because two app releases were held.

**Do this:**
- Record the source revision used to build the release artifact.
- Verify the artifact reaches the declared release milestone.
- Check installation or live behavior separately when either is part of acceptance.

**When it does not apply:** The agreed milestone is a reviewed source change only.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. The release tool builds from the reviewed main line and records which revision went out.

### Check liveness before acting on a missing heartbeat

**What happened:** A running launchd job had no recent tick, making it look inactive. In a separate run, a watcher interpreted silence during a 25-minute test as a stall.

**Do this:**
- Check whether the expected process is still alive before restarting or replacing it.
- Account for long-running child commands while the parent waits.
- Use a heartbeat tied to the process that owns the run.

**When it does not apply:** The heartbeat is an explicit deadline contract and crossing it calls for a different intervention.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Some monitors check whether a process is alive, but the stall alarm still relies on quiet files.

### Check the destination before replaying a cross-system create

**What happened:** A phone app could create an item successfully and then fail to mark the source record processed. The next pass saw the pending source record and created the same item again.

**Do this:**
- Attach the source record's stable ID to the destination item.
- Look for that ID before repeating creation.
- Retry the source acknowledgment when the item already exists.
- Use destination-enforced uniqueness if concurrent writers can race the lookup.

**When it does not apply:** The destination already accepts an idempotency key for creation.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The phone app still checks for an existing item before creating it again, and a test guards it.

### Keep targeted runs out of full-run completion records

**What happened:** An ad hoc request about a subset wrote the same completion record as the full job. That record could then cause the full job to skip and make a partial result look like a complete summary.

**Do this:**
- Include execution scope in completion identity.
- Let a targeted run publish only the records it covers.
- Test that a successful targeted run leaves the full run eligible.

**When it does not apply:** The targeted run actually meets the full job's coverage and validation requirements.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Targeted runs still do not count as the full job, so the full run still happens.

### Run unattended protected reads through a bounded wrapper

**What happened:** macOS tied a protected-folder grant to the executable path, and successive CLI updates triggered fresh grants. An unattended run waited on a prompt until its 1200s timeout. The replacement bounded a wrapper's mirror step to 30s and had the versioned CLI read the mirror.

**Do this:**
- Check whether an executable update changes the identity associated with a filesystem grant.
- Use an authorized, stable wrapper to copy only what the unattended job needs and restrict access to the copy.
- Bound the copy and report the input unavailable if it cannot be prepared.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. The time-limited local copy is still used and runs finish. The copy step does not cover everything the lesson asks.

### Scope retry penalties to the thing that failed

**What happened:** A background processor could defer individual items for failures caused by a missing executable, a network outage, or an exhausted run budget. The replacement checked connectivity separately and reserved per-item backoff for failures attributable to that item.

**Do this:**
- Classify shared dependency failures separately from invalid or broken inputs.
- Recheck connectivity before penalizing an item for a name-resolution failure.
- Stop or defer the run for a shared outage while retaining the item's retry allowance.

**When it does not apply:** A resource failure has been shown to follow the individual input consistently.

*How sure: seen once.*

**Outcome:** Used in some places. One processor separates outages from bad items; another still penalizes items when the shared model call fails.

### Distinguish slow responses from a dead service

**What happened:** A local service under memory pressure answered in 5-30 s with a median of 7 s, so a client that gave up at 5 s reported it offline. The client raised its request timeout from 5 s to 20 s and used the age of the last successful reading to decide when to warn.

**Do this:**
- Measure response times and resource pressure while the false offline status occurs.
- Set a bounded request timeout using the observed latency.
- Use the age of the last good response to decide when the display needs an offline or stale warning.

**When it does not apply:** The caller has a hard latency deadline and needs to abandon each request sooner.

*How sure: seen once.*

**Outcome:** Still used. The display still waits longer for slow responses and judges offline by the age of the last reading.

### Keep rebuild inputs until downstream recovery is verified

**What happened:** In a regression test, pruning removed chunk 0 before a published artifact had a valid manifest for backfill. The fix kept the chunks until the manifest matched the publication and checked again just before deletion. A later repair passed the configured storage destination to both checks.

**Do this:**
- Identify the evidence recovery requires before making an artifact eligible for cleanup.
- Check that the downstream manifest matches the published object at its configured destination.
- Recheck the condition immediately before deleting rebuild inputs.

**When it does not apply:** The deleted inputs are reproducible and have no outstanding recovery use.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Cleanup still keeps rebuild files until the published output is verified.

### Edit deployed scripts in a scratch copy

**What happened:** An agent edited an active script in place, leaving unreviewed revisions live for about 6 minutes. A later run exercised the scratch-copy workflow successfully.

**Do this:**
- Copy the active script into an isolated workspace.
- Review and test that copy.
- Install the reviewed version and verify the installed version matches.

**When it does not apply:** Edits already go through an isolated checkout and a separate deployment step.

*How sure: seen once.*

**Outcome:** Used in some places. Used for some edits, but the written rule for unversioned files only asks for a backup.

### Keep read-only probes separate from the job verdict

**What happened:** A download reached 100% and exited cleanly, but the wrapper reported failure because a later file listing found nothing. Another session flagged that piping tests into tail could hide the test command's failure.

**Do this:**
- Capture the main command's exit status before formatting output or running diagnostics.
- Use pipeline status handling or log first and print the excerpt separately.
- Report diagnostics independently unless they are part of the acceptance check.

**When it does not apply:** The later probe is required to prove that the deliverable is usable.

*How sure: seen once.*

**Outcome:** Still used. It is now a line in the checklist builders run before declaring work done.

### Scope false-alarm approvals to one output and failure

**What happened:** A proposed recovery path reused approved audio for the exact script and recording, avoiding another render. Review found that if delivery kept failing for an unrelated reason, the approval could bypass the retry cap on each scheduled attempt until the day changed.

**Do this:**
- Bind an override to the reviewed artifact, inputs, and validation finding.
- Reuse the approved artifact during delivery recovery.
- Keep retry limits in force for unrelated failures.

*How sure: seen once.*

**Outcome:** Tried and dropped. An approval override for false alarms was built, broke tests when merged, and never shipped.
