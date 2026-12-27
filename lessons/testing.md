# Testing
Tests that pass for the wrong reason. 21 lessons, strongest first. The core lessons are in [README.md](README.md).

### Block credential-file loading during tests

**What happened:** Tests cleared environment variables, but the application's configuration loader still read real credentials from disk. Four test artifacts reached live storage and two appeared in a public feed. A test invoked a real command whose final status publisher discovered local production credentials. Every suite run upserted a row made from test data into the live database. The credential loader was changed to require explicit injection under the test runner.

**Do this:**
- Put the test-mode restriction in the real configuration loader.
- Exercise it with a dummy credential file in a temporary directory and the relevant environment variables cleared.
- Require a separate opt-in and credentials scoped to an isolated environment for live integration tests.

**When it does not apply:** An explicitly authorized integration test uses an isolated live environment.

*How sure: seen several times.*

**Outcome:** Used in some places. One project enforces it in the loader. Others use narrower guards.

### Verify the conflict branch with the deployed database role

**What happened:** A mirror populated successfully when empty, then froze because duplicate rows took the update branch of an upsert and the client lacked UPDATE permission. A separate table needed real updates under the same restricted role, and its missing grant also caused repeated notifications.

**Do this:**
- In an isolated test table with the deployed grants and row policies, run the write as the client role against both an empty table and an existing key.
- Use conflict-ignore when a replay should leave the existing row alone.
- Grant and test a narrowly scoped update when the conflict branch must change state.

*How sure: seen several times.*

**Outcome:** Replaced. The app stopped writing with a restricted database role; a server proxy now decides which writes may update.

### Test route gates with the framework's matcher

**What happened:** A route exclusion looked correct by inspection, but Next.js evaluated it differently on dynamic paths. The regression suite imported the real matcher and ran it through Next.js's own build-time compiler instead of duplicating the pattern in the test.

**Do this:**
- Import the actual matcher configuration.
- Evaluate it with the framework's own compiler.
- Check that real public assets stay reachable and similarly named private routes still require authorization.

**When it does not apply:** An end-to-end suite already drives the deployed matcher and covers both cases.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Route gate tests still run the real matcher through the framework and fail on unclassified routes.

### Make a regression test fail through the real entry point

**What happened:** Reverting one call in a report builder left all 377 tests green while every displayed age reverted to time since last edit. A new test called the report builder itself and failed with that call removed.

**Do this:**
- Drive the production entry point with controlled inputs.
- Assert the values consumed by the user-facing output.
- Revert the critical line or restore the old behavior once to confirm the test catches it.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. Later fixes still record that the new test fails against the old behaviour.

### Reproduce broad suite failures on the untouched baseline

**What happened:** A full run of 2,613 tests produced one failure and three errors. All four reproduced with the original module, including silent system audio and a denied localhost bind. A separate provider change had one failure and three errors in its 2,644-test run, and all four also reproduced on the untouched baseline. A landing tool refused a branch that had passed review because the suite was already red on main on that Mac. Other runs likewise found pre-existing failures on main, including failures on a host running Python 3.15 while another host used 3.13.

**Do this:**
- Run the failing cases against the untouched baseline in the same environment.
- Report failures that reproduce on the baseline alongside focused regression results.

**When it does not apply:** The change alters the environment itself or the baseline cannot run under comparable conditions.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. The landing tool now reruns failing suites on the untouched base automatically.

### Run tests exactly as the merge tool runs them

**What happened:** A reviewed branch was reverted during landing because a new test depended on a path the developer had set by hand. In a separate run, having builders run the full suite before review coincided with a drop from one test-triggered rollback to zero.

**Do this:**
- Run the merge tool's configured command from the same working directory.
- Use the merge tool's environment and remove local overrides it does not supply.
- Verify that the intended suite was actually collected.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. The landing tool itself now runs its own test commands before review begins.

### Sample real outputs before committing to a fix

**What happened:** Three clips suggested that generating a sentence separately would fix a speech defect. A follow-up check used 30 clips and found 6 correct results out of 12 with separate generation and 6 out of 12 with the original approach. In a separate comparison, allowing one retry when a revised evaluator detected the defect increased the number of correct results from 4 to 9 out of 12.

**Do this:**
- Measure the proposed fix on representative artifacts before integration.
- Compare it with the unchanged path using the same success criterion.
- Keep the measured result separate from any claim about the feature being shipped.

*How sure: tested against an alternative.*

**Outcome:** Used in some places, and it worked. It worked when used, stopping a useless speech change, but no standing rule requires sampling before building.

### Test timeouts with work that ignores cancellation

**What happened:** An on-device model could hang indefinitely before the parser reached its fallback. Swift task groups wait for every child before returning, so a cancellable test stall would have passed even if a task-group rewrite broke the 12-second deadline for a worker that ignores cancellation.

**Do this:**
- Exercise the fallback with a test worker that ignores cancellation.
- Verify the fallback starts when the model's deadline expires while the worker is still stalled.
- Discard a late worker result and keep abandoned work away from shared writes.

**When it does not apply:** All child operations reliably honor cancellation and the caller is meant to wait for cleanup.

*How sure: seen once.*

**Outcome:** Still used. Timeout fallbacks are still exercised with a stalled worker that ignores cancellation, by a debug hook and a test.

### Check migration version uniqueness after merging branches

**What happened:** Three differently named migration files shared one version after a clean Git merge. Each branch was collision-free alone, but the migration runner used the version to identify migrations, so the three files needed distinct versions.

**Do this:**
- Extract the version key the migration runner actually uses.
- Fail integration checks when that key appears more than once.
- Run the check on the combined tree before applying migrations.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Test suites now fail when two database migrations share a version.

### Verify benchmark fixtures reach the code being timed

**What happened:** A refresh benchmark appeared to include 199 sibling sessions, yet the reader found zero first turns for them. Seeding a qualifying message made all 199 count. The fastest of five refreshes with the corrected fixture took 54.35 ms.

**Do this:**
- Populate the fields the production reader uses to admit records.
- Assert the number of records actually exercised before interpreting timings.
- Report whether the timing is a minimum, median, or single run.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The benchmark now seeds real records, checks how many were exercised and reports the fastest run.

### Sample a frozen process before adding instrumentation

**What happened:** A frozen app used 0% CPU while its hang detector reported zero hangs. The detector ran on the thread that was deadlocked. An external stack sample located the wait after ~an hour of instrumenting, rebuilding, and relaunching had failed to explain it.

**Do this:**
- Take an external stack sample while the process is frozen.
- Distinguish an idle event loop from a thread waiting on a lock.
- Run hang detection outside the executor it monitors.

**When it does not apply:** The issue is a past freeze and no process or stack capture remains.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Sampling frozen processes first stuck and found another deadlock, but the hang detector still runs on the thread it watches.

### Replay the action that produces the broken state

**What happened:** A test for a state change edited the stored record directly. It passed without exercising the action that produces that state in normal use.

**Do this:**
- Seed the state that exists before the action.
- Replay the action through its normal entry point.
- Assert the persisted state and the state users see.
- Run the regression against the old implementation and confirm it fails for the expected reason.

**When it does not apply:** The behavior under test is a pure function of the supplied end state.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The fix landed with a test that replays the cancellation through the normal action instead of editing stored data.

### Size heavy test concurrency per host

**What happened:** A test with a 3-second wall-clock limit failed while another full suite ran on the same machine, causing a rollback. After a test-wait fix, the suite passed 1001 of 1001 three times under load. A separate trial capped heavy runs at two and observed no load-related failures.

**Do this:**
- Reproduce the failure with the competing load present.
- Wait for observable completion where a fixed wall-clock limit is incidental.
- Cap heavy suites per host and retest under load.

**When it does not apply:** The elapsed-time bound is itself a product requirement.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Load flakes were fixed and Xcode work runs one at a time, but the general cap on heavy test runs was never written down.

### Replace test sleeps with a blocker the test releases

**What happened:** A concurrency test used a 4 s sleep to keep a worker blocked, but under load the worker could finish before the assertions ran. A semaphore kept it blocked until the test released it, and three full suite runs passed after the flake repairs.

**Do this:**
- Have the test double wait on a semaphore or equivalent signal.
- Assert that the caller can continue while the worker remains blocked.
- Release the worker after the assertions and check that it completes.

**When it does not apply:** Elapsed time itself is the behavior under test.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Concurrency tests still hold workers on a signal the test releases rather than on a timed sleep.

### Use real producer fixtures for cross-language parity

**What happened:** A TypeScript port was checked against expected output generated by the original Python code at three dates, including matching and reversal details. Other ports ran both implementations over the same cases so boundary differences could be tested without a simulator.

**Do this:**
- Generate expected outputs from the original implementation on synthetic inputs.
- Run the port against the same inputs, including threshold and time boundaries.
- Document intentional differences and test them separately.

**When it does not apply:** The old implementation is known to be wrong for the cases being changed.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Ports are still checked against the original implementation's outputs as part of the test suites.

### Check localized speech errors alongside overall similarity

**What happened:** A synthesized segment scored 0.92 on whole-text similarity despite passage-level defects. The new check measured omitted, repeated, and inserted spans. Follow-up fixes kept those measurements in source-word units when alignment split numbers or joined compounds.

**Do this:**
- Align the transcript to the script and measure contiguous missing and extra passages.
- Retain source-word weights through normalization and check numbers as whole units.
- Bind the integrity report to the exact render before publishing.

**When it does not apply:** Faithful wording is unnecessary and paraphrase is an acceptable output.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. Every publish path still checks for missing or repeated passages against the exact rendered audio.

### Check output contents after template rendering

**What happened:** A renderer reported that every section was mapped while dropping an entire section and substituting sample text. A separate regex edit also reported success after silently matching through the end of the document.

**Do this:**
- Check required section identifiers and distinctive content in the rendered artifact.
- Reject unexpectedly large replacements before writing.
- Assert that neighboring sections survive a targeted edit.

*How sure: seen several times.*

**Outcome:** Written down, not followed. The advice stayed in notes; the briefing renderer's own report is still what gets checked.

### Start execution timers when workers leave the queue

**What happened:** Parallel test sections shared a 28-second deadline, leaving a queued section only 0.02 seconds when it started. Moving the timer into the worker removed queue time from the execution budget. A later change increased the per-section limit from 28 to 60 seconds because some sections took 27 to 28 seconds and added load could make them time out.

**Do this:**
- Start each execution timer when its worker begins.
- Keep a separate outer deadline that covers queueing and all worker batches.
- Budget for observed runtime under load and retain shorter timeouts on individual commands.

**When it does not apply:** The deadline is intentionally end-to-end and includes queue latency.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Timers still start when a worker begins, with a separate outer limit, and a test guards it.

### Separate failed parity probes from matching results

**What happened:** A proxy parity check could treat matching error responses as proof that two access paths agreed. The repair made revoked access and matching errors fail verification. The client also stopped treating a proxy's HTTP 404 as a missing-migration error.

**Do this:**
- Require successful reads before comparing payloads.
- Fail verification explicitly if either path cannot be exercised.
- Use structured upstream errors to distinguish a resource lookup failure from a proxy failure, and verify migration status separately.

**When it does not apply:** The case explicitly tests error-response parity.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. The comparison check fails on matching errors, with a test. Other comparisons have no such check.

### Force the simulator through the branch under test

**What happened:** A simulator was assumed to lack the on-device model and always exercise the fallback. The model was present and handled the seeded input. A forced-stall test hook was needed to exercise the fallback.

**Do this:**
- Probe which capabilities the simulator actually exposes.
- Record which execution branch produced the result.
- Inject the failure or stall needed to enter the fallback.

**When it does not apply:** The test already controls and verifies the branch it exercises.

*How sure: seen once.*

**Outcome:** Still used. The forced-stall hook and the record of which branch ran are still in the app.

### Rebuild from scratch to count compiler warnings

**What happened:** An incremental Xcode build emitted diagnostics only for files it recompiled. Warnings in untouched files vanished from both the build output and the issue navigator, making the project-wide count look lower.

**Do this:**
- Build into a fresh Derived Data directory for a warning census.
- Use the same configuration and target for before-and-after counts.
- Keep incremental diagnostics separate from the project-wide baseline.

**When it does not apply:** You only need diagnostics from the files just changed.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Warning counts are still taken from fresh builds, and later changes report them that way.
