# Data
Imports, syncs, stale values and missing rows. 35 lessons, strongest first. The core lessons are in [README.md](README.md).

### Preserve legitimate duplicate rows with occurrence keys

**What happened:** One import collapsed 89 legitimate records because their visible fields matched other rows. A separate import sent two genuine rows with the same conflict key, causing the database to reject the whole batch.

**Do this:**
- Check real exports for repeated rows that represent distinct events.
- If the source supplies no stable ID, use occurrence suffixes only where the export format lets you match occurrences reliably across imports.
- Test overlapping imports and verify that replay matches existing keys without merging distinct events.

**When it does not apply:** The source supplies stable record IDs or explicitly guarantees that identical rows are redundant.

*How sure: seen several times.*

**Outcome:** Still used. Imports still keep genuine repeats apart with occurrence numbers.

### Page to an empty response

**What happened:** A client requested 5,000 rows and treated anything smaller as complete, but its PostgREST server capped each response at 1,000. Other readers hit the same cap with different limits, so the replacement paged in stable key order until an empty response. A separate audit found two more tables where a successful response could be cut off at the configured cap.

**Do this:**
- For offset pagination over a fixed result set, order by a unique key and advance by the number of rows returned.
- Stop on an empty page if the API guarantees that it means the end, even if an earlier page was short.
- Test against a fake server whose cap is lower than the requested limit.

**When it does not apply:** The API supplies an authoritative continuation cursor or end marker, or the result set can change between offset requests.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. One reader pages fully and is tested; others still stop early or request past the server cap.

### Queue changes against stable IDs instead of whole lists

**What happened:** A phone queued whole-list replacements built from its last read. Replaying one after another client added rows deleted those newer rows. The replacement queued individual operations and applied them to the server's current list. A phone app sent an entire cached collection to change one selection, so a stale copy could wipe another client's edits. Two collections switched to individual set operations while continuing to replay legacy whole-collection entries.

**Do this:**
- Represent add, update, and removal as operations on stable entry IDs.
- Make operation replay safe, including a late retry of an add after removal.
- Apply pending operations in order over the newest snapshot for the local preview.

**When it does not apply:** The user intends to replace the full collection and the server checks the base revision.

*How sure: seen several times.*

**Outcome:** Used in some places. Some collections now change item by item; a day's plan is still replaced whole.

### Make stale edits fail at the write boundary

**What happened:** An older browser tab could erase text edited elsewhere, and a background republish could overwrite a comment saved after its read. Conditional writes made stale actions match zero rows, letting callers report a conflict or reread before retrying.

**Do this:**
- Carry the revision, expected status, or prior value shown when the action was prepared.
- Compare that basis in the database update itself.
- Inspect the matched-row count and report a conflict or reread when it is zero.

**When it does not apply:** The write is an independent append or a commutative update with defined replay behavior.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Stale edits are rejected, with tests, on the main path. Not every editing screen compares versions yet.

### Distinguish an empty result from an unreadable source

**What happened:** A timed-out lookup became an empty list, so a write endpoint treated every submitted item as unmatched and returned HTTP 200 without writing anything. Other jobs also hid failed reads behind empty results, including reads used to decide whether to send an alert or make a write.

**Do this:**
- Represent successful empty results and read failures separately.
- Abort before writes or sends that require the missing data.
- Expose degraded status for optional inputs and test both the failed and genuinely empty cases.

**When it does not apply:** A documented compatibility case treats a specifically identified missing source as optional.

*How sure: seen several times.*

**Outcome:** Used in some places. Key paths now report failed reads, but at least one script still treats them as empty.

### Acknowledge imports only after a durable save

**What happened:** A sync engine acknowledged bundles whose imports failed, so those bundles were dropped instead of staying pending. The revised engine kept them pending and acknowledged them only after a durable save. A separate transcript pipeline also kept completed output recoverable when saving its reference failed.

**Do this:**
- Persist the imported result before acknowledging or discarding the source artifact.
- Keep failed imports available for retry without discarding completed work.
- Exercise the save-failure path and verify the same input can finish later.

**When it does not apply:** An unreadable payload is deliberately rejected with a terminal disposition.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Imports are still acknowledged only after a durable save, with tests.

### Bind decisions to the exact revision reviewed

**What happened:** A web screen could submit a decision after the underlying notes changed. A separate automated judge could finish after a newer plan was saved. Both paths were changed to bind their writes to the version originally read.

**Do this:**
- Carry the rendered snapshot or revision into the action.
- Require it to match in the conditional write.
- Treat a mismatch as stale and reload before permitting a retry.
- Suppress dependent side effects when the write loses the race.

**When it does not apply:** The operation is independent of the state the caller saw.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Saved decisions are still tied to the version that was read, and tests cover stale submissions.

### Audit derived decisions that still read snapshot fields

**What happened:** An audit found six instances of snapshot values driving decisions that needed current data. In one fix, a calculation already used a current value while the adjacent rule still used an old classification.

**Do this:**
- Search comparisons, filters, and sorts for stored derived fields.
- Recompute changing classifications from durable inputs or fetch current observations.
- Keep historical fields frozen for as-of reporting and reconciliation.
- Label any fallback to older evidence.

**When it does not apply:** The question explicitly asks what was true at the time of the snapshot.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. The rule still holds: changing classifications are recomputed, and a later review caught one more stale read before release.

### Check sparse keys before discarding rows

**What happened:** A real export contained valid rows with a blank primary display identifier and populated alternate fields. An early skip silently removed those rows in three separate code paths.

**Do this:**
- Classify special records before applying a missing-key guard.
- Use a supported alternate identifier when the record type allows one.
- Reconcile raw totals and row categories with what each consumer ingests.

**When it does not apply:** A missing identifier makes a record invalid and the importer reports rejected rows.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. The fix covers most import paths, but one kind of record can still be skipped when its main identifier is blank.

### Read the event log instead of parsing rendered notes

**What happened:** Four versions that recovered work items from human-readable notes were parked after reviews kept finding unfamiliar wording. The version that read the original event log passed on its second review, after adding a missing event for edits that previously reached only the note.

**Do this:**
- Find where the original event is recorded.
- Check that creation and edits both reach that source.
- Build the derived view from the event data and test an edit as well as a creation.

**When it does not apply:** The event log lacks required history and there is no way to backfill or recover it.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. The system now reads the original event log, which passed review after several attempts at parsing notes had failed.

### Match known identifiers directly in free text

**What happened:** Trying to extract identifiers from free text drew repeat findings across two sprints. Matching the identifier already available in structured data resolved those findings. In a separate use, the approach still missed a way an identifier had been written in older notes.

**Do this:**
- Take the expected identifier from the structured record.
- Test how it is delimited and formatted in the text.
- Measure coverage separately for older records written by hand.

**When it does not apply:** The task is to discover an identifier that is unavailable anywhere else.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. Matching a known identifier is still used and ended repeat review findings, though older handwritten notes remain harder to match.

### Deduplicate archival and processing independently

**What happened:** An upload reached the archive before its database write failed. Re-uploading the identical file still parsed it, but the archive check skipped the database write, so the normal upload path could not retry that write.

**Do this:**
- Track archival and database commit as separate outcomes.
- Let a known file retry its database stage without creating another archive record, and make replay safe if the earlier write already committed.
- Test a failure after archival and replay the identical input.

**When it does not apply:** A single transaction commits both stages together.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Archiving and saving are still tracked separately, with a test that retries a failed save.

### Require overlapping inputs to describe the same observation window

**What happened:** When the current period's baseline was unavailable, the pipeline fell back to the previous period's baseline and paired it with a current-period change in at least one entry. In all, 18 of 22 entries were judged against the wrong period. Rerunning with settled inputs changed 5 of the 8 decisions revisited.

**Do this:**
- Carry the observation window on each input.
- Use a consistent set of inputs for each supported mode.
- Reject a mixed set before running downstream decisions.

**When it does not apply:** The calculation intentionally compares different periods and states which period each input represents.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Inputs now carry their date, and runs with mostly outdated data are refused.

### Checkpoint streamed logs at completed message boundaries

**What happened:** A scanner held the last message back for up to five minutes because one response could span several lines. A completion field let finished groups flush immediately, and a check across 151 real groups found no later block after that field appeared.

**Do this:**
- Use the producer's completion signal when advancing the incremental cursor.
- Leave incomplete groups available for the next pass.
- Verify the completion signal against real multi-record messages.

**When it does not apply:** The producer offers no trustworthy completion signal.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The log reader still uses the completion signal and holds back unfinished messages.

### Carry the observation time through every cache rewrite

**What happened:** A widget's freshness check used the snapshot write time. Republishing an unchanged cached list gave old selections a fresh timestamp, so the widget treated them as current until the list carried its own original selection time.

**Do this:**
- Store the time each independently refreshed component was observed.
- Preserve that time when copying a component into a newly published snapshot.
- Test republishing across an expiry boundary without fetching new source data.

**When it does not apply:** Every successful snapshot write necessarily observes all its inputs again.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Cached lists still keep their original selection time, with checks covering republishing across a day boundary.

### Sync changes by content when timestamps miss edits

**What happened:** Fields filled in after the last activity timestamp stayed stale in 204 of 1,990 remote agent records. Another 75 session records with no timestamp were pushed whenever the sync hook ran. A per-record content fingerprint handled both cases and was saved only after a successful response.

**Do this:**
- Fingerprint the record as it will be sent.
- Compare it with the last successfully sent fingerprint for the same record ID.
- Save the new fingerprint after acknowledgement.

**When it does not apply:** A reliable revision counter already advances whenever any synced field changes.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Syncing still compares content fingerprints, and tests cover it.

### Claim the record before moving its file

**What happened:** If an automatic worker moved a file after a manual review read its pending record, the review could write a status pointing to a missing file and orphan the actual file. The fix made the review claim conditional on both the status and file location it had read.

**Do this:**
- Have competing writers honor the same claim protocol.
- Claim with a conditional update on the expected status and location.
- Check that exactly one record matched before touching the file.
- Return a refresh-and-retry message if another actor already changed the record.
- Make the operation recoverable if the file move fails or is interrupted after the claim.

**When it does not apply:** All filesystem and record changes already go through one serialized owner.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Records are still claimed before files move, with tests for races and failed moves.

### Keep explicit empty updates distinct from missing input

**What happened:** A resumed job omitted its specification after the last item was removed, so two downstream registrations retained stale entries. An explicit empty list now clears the registrations for that run. Resume also handles the legacy case where a registration exists and the specification is absent.

**Do this:**
- Define explicit empty input as a request to clear previously registered items.
- Limit the clear to the registration being replaced, such as the one for the original run.
- Exercise the transition from a populated run to an empty resume.

**When it does not apply:** The contract explicitly defines missing input as a complete empty replacement.

*How sure: seen once.*

**Outcome:** Still used, and it worked. An explicit empty list now clears old registrations, and a test covers resuming after the last item is removed.

### Make full replacements reject older data

**What happened:** A legacy importer still replaced a whole table after a newer intake path took over. Running it would have erased ~3 months of newer data. The fix compared parsed source dates with the live snapshot and refused to move backward.

**Do this:**
- Compare the incoming snapshot's own source date with the destination's before replacing rows.
- Parse dates before comparing them.
- Report how far the replacement would roll back.
- Test the rejection and any deliberate rollback option.

**When it does not apply:** The operation restores a deliberately selected historical snapshot.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Full replacements still refuse older data, and the same check was later added to the newer upload path.

### Rerun migration checks on real exports after every parser fix

**What happened:** An export contained 13 checklists, but the converter still counted 0 after it learned to recognize checklist markers on the parent list. The real export nested the checklist items in a second list, and adding support for that shape brought the converter to 17 passing tests.

**Do this:**
- Compare source and output counts for each structured content type.
- Inspect the actual input and output when a total stays at zero after a fix.
- Keep a regression fixture with the real nesting shape.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. The check found and fixed the problem against real data, but the converter has not yet been merged.

### Claim one-shot actions atomically and test the crash gap

**What happened:** A race test showed that two browser tabs could both apply the same one-shot action. A conditional update let only one request claim it.

**Do this:**
- Use a conditional write to let only one request claim the action.
- Have the losing client re-read the current state and handle a result that is still pending.
- If the claim and result must commit together, use one transaction and test what happens if the worker stops before commit.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Single-winner claims are in use, but one two-step action still has no protection if it stops midway.

### Compare predictions with the next unseen outcome

**What happened:** A report treated a high historical success rate as a durable prediction. Checked against the next unseen outcomes, the flagged cases did no better than the unflagged ones, so the report dropped the predictive claim.

**Do this:**
- Calculate each predictor from observations available at the time.
- Score it against the next unseen outcome and compare with an unflagged baseline.
- Remove predictive language and rules that the forward check does not support.

**When it does not apply:** The statistic is explicitly descriptive and never used to predict or decide.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. Predictive claims are now checked against later outcomes, and newer studies state their test before scoring.

### Check coverage before trusting the count of observations

**What happened:** A report gave five observations spanning seven expected intervals the same availability label as five consecutive observations. A separate chart drew an unbroken line across a missing 5-minute observation. The fixes used expected interval coverage to determine the label and where to break the line.

**Do this:**
- Derive the expected intervals independently of the records received.
- Check for gaps before computing or labelling a fixed-window result.
- Render gaps when a continuous line would imply data was observed.

**When it does not apply:** Irregular sampling is intentional and the calculation accounts for it.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Gap checks are still applied and were extended to more calculations.

### Test mixed line endings across CSV consumers

**What happened:** An export used CRLF for its header and LF for its data rows. Other consumers tolerated the mixed endings, but one CSV parser returned only one of three expected records of a particular type. Normalizing the line endings restored all three.

**Do this:**
- Use an actual export to test every parser that consumes it.
- Normalize supported mixed line endings at intake.
- Assert exact parsed row counts on a mixed-ending fixture.

**When it does not apply:** Byte-for-byte line endings inside fields are meaningful and must be preserved.

*How sure: tested against an alternative.*

**Outcome:** Used in some places, and it worked. Line endings are still normalized at intake, but no test with mixed endings and exact row counts was found.

### Check input freshness independently of output consistency

**What happened:** Two checks compared outputs derived from the same stale input, so both kept passing as the source fell behind. The status display gained per-input timestamps and used the oldest required input to determine freshness.

**Do this:**
- Carry a source timestamp for every required input.
- Use the oldest required input when the inputs share a freshness limit. Otherwise, check each required input against its own limit.
- Flag missing timestamps separately and keep reconciliation against raw inputs independent.

**When it does not apply:** The outputs are deliberately pinned to a historical snapshot.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Freshness is still judged by the oldest required input, and checks cover stale and missing files.

### Read back the database shape after conditional creation

**What happened:** A conditional create silently skipped an existing table owned by another application. The writer needed fifteen columns and the existing table had four, yet later statements still dropped and recreated a read policy on that table.

**Do this:**
- Give independently owned tables distinct names or schemas.
- Check which application owns the existing table and verify its columns and types before changing policies or grants.
- Read back the resulting schema and policies after applying the migration.

**When it does not apply:** A migration system already verifies ownership, schema, and policy definitions before and after applying changes.

*How sure: seen once.*

**Outcome:** Still used. Separate table names and reading back the schema after changes are still the practice.

### Test new constraints against updates to legacy rows

**What happened:** Review found that a PostgreSQL CHECK constraint marked NOT VALID could still reject later upserts involving legacy rows that violated the check. An explicit cutoff for legacy rows was added while the migration was still unapplied.

**Do this:**
- Run existing update and upsert paths against legacy fixtures after adding the constraint.
- Make the legacy cutoff or backfill explicit.
- Test nullable inputs independently because a CHECK can pass on NULL.

**When it does not apply:** The table has no existing rows or the legacy data has already been verified against the new rule.

*How sure: seen once.*

**Outcome:** Still used. The legacy cutoff and empty-value protections remain in the database rule.

### Validate the size of destructive replacement inputs

**What happened:** A delete-and-replace sync guarded against empty input, but a partial read of 2 of 175 entries could still delete 173. The server and phone added a shrink check, and a later change made an empty-read pause visible to the user.

**Do this:**
- Compare the incoming count with the last known complete count before deleting rows.
- Refuse suspicious shrinkage with a visible reason.
- Use a separate path for an intentional mass removal.

**When it does not apply:** The input is explicitly a delta or comes with an authoritative completeness guarantee.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Suspicious shrinkage is still refused and shown to the user, with tests.

### Store calendar dates as dates when users choose days

**What happened:** A phone stored a date-picker choice as an instant and derived the date again in the device's zone at sync time. A harness showed the unstamped value could drift after a zone change. Saving the chosen calendar date once kept it stable.

**Do this:**
- Capture a date-only value in the picker context.
- Serialize that value unchanged during sync.
- For older records, recover the chosen date from stored context when possible. If the original date is unknown, use an explicit migration rule and save the result once.

**When it does not apply:** The event represents a real instant whose displayed day should change with the viewer's time zone.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The chosen calendar date is still saved once, and a check confirms it wins over later recalculation.

### Validate each import against its own coverage range

**What happened:** An importer used the earliest and latest dates across all uploaded files as one continuous range. A stored record in a gap could be overwritten by an incoming record 3 days away, or an older export could cause the incoming record to be skipped. The reconciliation now checks coverage against the incoming record's own file.

**Do this:**
- Carry source-file coverage with each imported record.
- Consider an approximate match only if the incoming file covers the stored record's date, then require matching identity fields, a defined date tolerance, and one-to-one pairing.
- Use the same coverage rule when counting unmatched records.

**When it does not apply:** The batch format guarantees one continuous coverage range.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Imports are still reconciled only within each file's own date range.

### Treat coverage gaps as unknown results

**What happened:** A checker treated the absence of matching rows as a clear result even when the export covered too short a period. The fix added an unknown state for empty matches backed by incomplete coverage, while preserving positive findings.

**Do this:**
- Record the source's coverage or freshness separately from its rows.
- Return unknown when a negative result requires coverage the source lacks.
- Keep positive matches that the available evidence supports.

**When it does not apply:** A trustworthy source explicitly confirms complete coverage of the query.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Incomplete coverage is still reported as unknown, and this has since spread to places that first omitted it.

### Preserve source freshness when copying files

**What happened:** Copying an export without preserving its metadata would have made a 3-month-old input appear newly fetched. Using the newest date inside the file also gave the wrong signal during periods when the source had no activity.

**Do this:**
- Choose a timestamp that measures the freshness you are reporting.
- Preserve source metadata across staging copies or store the acquisition time separately.
- Test a fresh copy of an old input and a fresh export with no recent activity.

**When it does not apply:** The timestamp is explicitly intended to show staging time.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Copies still preserve the original file time.

### Filter for relevance before capping search results

**What happened:** An evidence collector limited the branch list before checking which branches matched the task. Relevant unmerged work could disappear behind unrelated entries, a failure reproduced with thirty irrelevant branches listed first.

**Do this:**
- Apply the relevance filter before the display or result cap.
- Report omissions when a separate scanning limit stops the search.
- Test a relevant result placed after many irrelevant entries.

**When it does not apply:** The omitted range is intentionally out of scope and callers treat the result as a sample.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The filter-before-limit fix remains, with a test, in a helper that is run by hand.

### Measure plausible follow-through before keeping recurring alerts

**What happened:** An audit of a recurring digest and related alerts found a plausibly timed follow-up action for 2 of 144 distinct items, or 1.4%. Another signal surfaced 86 of the 144 items at some point during the audit period, or 59.7%. It surfaced the same item on the same day in 68 of 206 events checked, or 33%.

**Do this:**
- Define the downstream action and relevant time window before auditing.
- Exclude actions that predate the alert.
- Report eventual overlap and timely overlap with their own denominators.

**When it does not apply:** The alert is mandatory or is intended solely to provide awareness.

*How sure: seen once.*

**Outcome:** Used in some places. Auditing led to retiring one recurring digest, but another low-response alert is still sent.

### Calculate freshness only while updates are expected

**What happened:** A client changed its stale indicator to count only time inside the source's refresh window. It also started supplying weekday exceptions to a widget that had no calendar of its own.

**Do this:**
- Define the periods when the source can produce a fresh update.
- Accumulate freshness age only within those periods and pass exceptions to lightweight clients.
- Check the displayed badge after its next client reload.

**When it does not apply:** The source is expected to update continuously.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Staleness is still counted only while updates are expected, with holiday exceptions passed to the widget.
