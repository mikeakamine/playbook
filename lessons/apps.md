# Apps and web
Phone apps, widgets, screens and web pages. 24 lessons, strongest first. The core lessons are in [README.md](README.md).

### Expire flat telemetry when its heartbeats stop

**What happened:** A chart carried forward 0.0 indefinitely when readings had no reset timestamp. Another collector wrote checkpoints only when values changed, making an idle but healthy reading look stale. The fixes gave the chart a maximum hold age and used matching heartbeats to refresh checkpoint provenance.

**Do this:**
- Preserve a missing reset as missing.
- Expire carried-forward values using a cutoff tied to the expected heartbeat.
- Use a heartbeat as freshness evidence only if it matches the reading, was recorded by the reporting cutoff, and is recent enough at that cutoff.

**When it does not apply:** The display represents a persistent state that remains valid until explicitly changed.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Expiry was added for one data source; other sources on the same chart still have no age limit.

### Keep production writes out of simulator builds

**What happened:** A simulator reported itself as a phone and passed a phone-only sync guard. It twice wiped a production mirror by uploading an empty local set. In the documented recovery, 174 rows were restored from a snapshot.

**Do this:**
- Use an isolated backend for simulator runs.
- Audit startup, foreground, and background writes before adding another device.
- Have the server reject unauthorized full replacements and unexpected empty snapshots.
- Verify that the branch under test contains the write guards.

**When it does not apply:** The build uses an isolated disposable backend.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Most apps follow it.

### Flush the last update after throttling writes

**What happened:** A widget's five-second throttle wrote the first update and skipped later updates inside the throttle window. In a comparison using the same cold-cache setup, the old widget stayed stale, while a coalesced trailing write brought the revised widget into agreement with the app after about nine seconds.

**Do this:**
- Keep the latest pending state while writes are throttled.
- Schedule a trailing write even if no further updates arrive.
- Test a burst that ends inside the throttle window.

**When it does not apply:** Every intermediate state must be retained.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. A trailing write publishes the last update after throttling.

### Read form values back before previewing

**What happened:** Browser automation appended a new value to one left in a form from a previous submission. The form rejected the result. On a separate entry the same day, typed quantities silently failed to persist.

**Do this:**
- Clear the field before typing.
- Read the value back from the rendered control and compare it with the intended value before opening the preview.
- Compare the preview with the original instructions before submitting or handing off.

*How sure: seen several times.*

**Outcome:** Used in some places. The rule is saved for one working folder only, so sessions started elsewhere do not load it.

### Check deployed ancestry before publishing from a checkout

**What happened:** The deployment command could publish the contents of its working directory, including uncommitted edits. One checkout was 92 commits behind the revision already serving production, so deploying from it would have rolled back a live feature. Production was already serving the exact reviewed commit and was healthy, so the deploy was skipped. On another run, the same production deployment executed twice by accident and produced identical, healthy results.

**Do this:**
- Fetch the target branch and deploy from a clean checkout of the intended revision.
- Read the revision actually serving production.
- Confirm the live revision is an ancestor of the candidate unless performing a deliberate rollback.
- Verify the served revision after deployment.

**When it does not apply:** A trusted deployment pipeline already enforces revision, cleanliness, and ancestry.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Confirm what is live before deploying. No code enforces it.

### Trace every delayed write through cancellation and deletion

**What happened:** After the first review of a phone feature, every serious finding concerned work finishing after a lock, cancellation, or deletion. A checklist of delayed steps coincided with no timing findings on the rebuild, while a related change still had two.

**Do this:**
- List each asynchronous step that can change state after it returns.
- Decide what happens if the user locks, leaves, cancels, or deletes during that step.
- Test a late completion across each relevant transition.

**When it does not apply:** The operation has no delayed work or later state changes.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. It helped on one rebuild and in one app's tests, less on another piece of work, and never became a shared checklist.

### Defer writes that reenter the same publisher

**What happened:** A SwiftUI change callback wrote to another published property on the same object before the first notification had finished. All 4312 of 4312 main-thread samples showed the blocked stack, and moving the rebuild to a fresh main-actor turn let the first send release its lock.

**Do this:**
- Sample the blocked thread and trace the notification and lock owners.
- Schedule follow-on writes after the current publication finishes.
- Coalesce duplicate rebuild requests in that deferred work.

**When it does not apply:** The notification mechanism explicitly supports reentrant writes and the ordering is intentional.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Follow-on updates are deferred and combined, with no recurrence seen.

### Check push acceptance for the intended device

**What happened:** The push service accepted the tablet's request and returned HTTP 500 for the phone's request, yet the alert was marked complete. The first role-based repair exposed another case when a reinstall left the old labelled token invalid and the replacement unlabelled. The corrected flow records invalid-token results and uses them to choose retry targets.

**Do this:**
- Check whether the push service accepted the request for the intended device's current token.
- Record permanent token failures on every send path so stale tokens are excluded from retry targeting.
- Target retries after partial acceptance and keep attempts where every push failed eligible for bounded retries.

**When it does not apply:** Acceptance by the push service for any registered device satisfies the contract.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. The main alert paths check the intended device; one smaller notification path still counts any device as success.

### Check production data before reporting a simulator finding

**What happened:** An item seen in a simulator build was reported as present for the user. The physical phone and upstream service both showed it absent, while an old one-time repair still recreated it in the simulator.

**Do this:**
- Identify the build and data source behind the observation.
- Check the live device or authoritative service before reporting current user state.
- Look for fixtures and old repair code when environments disagree.

**When it does not apply:** The claim is explicitly limited to a simulator reproduction.

*How sure: seen once.*

**Outcome:** Could not tell. Could not tell whether this habit is followed; no written rule or code for it was found.

### Keep loading and failed reads distinct from empty results

**What happened:** A phone app started with empty collections that looked like successful fetches finding nothing. Cold launches briefly showed false empty states, and a failed load could leave the same message on screen indefinitely.

**Do this:**
- Track whether the read is pending, succeeded, or failed.
- Show a confirmed empty state only after a successful read.
- Exercise a slow response, a failed response, and a successful empty response.

**When it does not apply:** The value is available synchronously and an empty value is authoritative.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Screens track loading, loaded and failed separately before showing an empty state.

### Make local resume part of cache invalidation

**What happened:** A phone app refreshed one dataset from a view callback that effectively ran only on cold launch. Another cache stayed populated across overnight suspension and showed old data beside a current header.

**Do this:**
- Refresh on foreground activation when the view may survive suspension.
- Stamp short-lived cache entries with the period they describe.
- Test by keeping the process resident across a period boundary.

**When it does not apply:** The cached data is immutable or already validated on each relevant read.

*How sure: seen several times.*

**Outcome:** Used in some places. Most apps refresh when reopened; one app still reloads some screens only on first appearance or manual pull.

### Schedule widget entries that render expired data as stale

**What happened:** A WidgetKit timeline with one entry kept showing an expired reading as live until the next refresh. A second timeline entry allowed the display to turn stale without a fetch. Another implementation put that entry exactly on a strict age boundary and stayed fresh for up to ~6h past 36h.

**Do this:**
- If data will become stale before the next refresh, schedule an entry for the first time the freshness check will return stale.
- Evaluate freshness using the entry's own date.
- Assert that the generated expiry entry actually selects the stale state.

**When it does not apply:** The surface already reevaluates freshness at the required boundary.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Widgets still schedule an entry for the moment data goes stale, and a check guards it.

### Resolve visible rows to stable IDs before mutating

**What happened:** After a list acquired its own sort order, a swipe passed the displayed index into the unsorted store. Two attempts deleted two unrelated records and left the intended row in place.

**Do this:**
- Resolve the selection to a stable ID in the displayed collection.
- Mutate the backing store using that ID.
- Test a destructive action after sorting or filtering.

**When it does not apply:** The selection already comes from the backing collection by stable identity.

*How sure: seen once.*

**Outcome:** Still used. Sorted lists still resolve the swiped row to the item itself before deleting; no test guards it.

### Verify generated bundle metadata in the built app

**What happened:** An Xcode build completed without warnings and omitted an array-valued URL registration from its generated property list. An explicit property list restored the registration and added a device requirement that could prevent installation.

**Do this:**
- Inspect the built bundle for the metadata the feature needs.
- Diff generated and explicit metadata when changing how the bundle is assembled.
- Verify installation and the affected entry point on a supported target.

**When it does not apply:** The change has no effect on generated packaging or installation metadata.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Settings are still checked in the built app when they change, but release tooling checks only identifiers and versions.

### Return expected form errors as structured action results

**What happened:** A helpful server-thrown message reached a Next.js error boundary in development. Production stripped the message and exposed only an opaque digest, so the form switched to returning a safe message as ordinary action state.

**Do this:**
- Return a structured, user-safe message for expected failures.
- Log only the server-side details needed for diagnosis, with credentials and personal data removed.
- Verify the form's failure state against a production build.

**When it does not apply:** The caller should receive only a generic error for an unexpected failure.

*How sure: seen once.*

**Outcome:** Used in some places. Some forms return readable errors as results, but at least one expected conflict is still thrown.

### Match the server's text length unit on the client

**What happened:** An in-app Swift reply field counted grapheme clusters while its JavaScript server enforced a limit of 500 UTF-16 code units. Emoji and combining characters could pass the in-app check and still be rejected by the server. The separate lock-screen reply offered no live limit feedback or way to correct a rejected reply.

**Do this:**
- Specify the length unit in the API contract.
- Use that unit in every client. If the client truncates text, cut at a grapheme boundary and make the truncation visible.
- Test emoji and combining characters at the limit.

**When it does not apply:** All callers share the same validation implementation.

*How sure: seen once.*

**Outcome:** Used in some places. One reply field matches the server's length unit; another phone field still counts visible characters.

### Check permissions from the operating system when retrying

**What happened:** An iOS app persisted an 'asked' flag before requesting notification permission from the background, where the prompt might never appear. The flag prevented later attempts. The replacement retried while active only when iOS still reported the permission as undetermined.

**Do this:**
- Use the operating system's authorization state as the source of truth.
- Request permission from an active UI when the user has reached the relevant feature.
- Recheck an undetermined state on foreground entry and respect a recorded denial.

*How sure: seen once.*

**Outcome:** Used in some places. Most apps ask the operating system, but one reminder path still relies on a saved 'asked' flag.

### Keep background playback startup out of polling gates

**What happened:** A playback gate held the player at rate zero while a task polled for readiness. iOS could suspend the background app before the task released the gate, so a remote Play command could leave playback stuck. The app now lets AVPlayer handle buffering on background starts.

**Do this:**
- Use a custom polling gate only while the app is active.
- Release an existing gate before suspension or on remote Play.
- Exercise a restored stream from the lock screen with no foreground UI.

**When it does not apply:** The platform guarantees execution throughout the startup wait.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The playback wait runs only in the foreground, and tests cover background and remote-play cases.

### Set explicit styles on separate SwiftUI row actions

**What happened:** Two buttons in one SwiftUI Form row used automatic styling, so a tap could trigger both sending and discarding a queued change. The fix applied `.buttonStyle(.borderless)` to each button.

**Do this:**
- Use an explicit button style for independent actions sharing a Form row.
- Check each action separately in the real Form, especially when one action discards data.

**When it does not apply:** The buttons are in separate rows or already have independent targets.

*How sure: seen once.*

**Outcome:** Still used. Independent row buttons still carry explicit styles.

### Encode optional keys consistently in PostgREST batch inserts

**What happened:** A phone app batched records with and without optional provenance, and its encoder omitted the nil keys. PostgREST required identical keys across the batch. Explicit nulls preserved the optional provenance while giving every object the required shape.

**Do this:**
- Encode nullable optional fields consistently across objects in a batch.
- Test a mixed batch containing both populated and nil values.
- Keep follow-up deletes behind a successful insert.

**When it does not apply:** Omission is required to apply a server default or null is invalid for the column.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Batch uploads still write explicit nulls for empty optional fields.

### Verify the installed artifact came from this build

**What happened:** A device installer accepted an existing artifact in a persistent build directory even when the new build failed. Installation could report success while putting the previous binary on the device.

**Do this:**
- Stop the install path if the build fails.
- Use a fresh output directory or verify that the executable was relinked by this build.
- Verify that the installed build matches the new artifact and check the affected behavior before reporting a device fix.

**When it does not apply:** You are deliberately reinstalling a known earlier artifact.

*How sure: seen once.*

**Outcome:** Replaced. Direct device installs gave way to a release pipeline that builds fresh and checks the build number.

### Put text for browser language detection in the initial HTML

**What happened:** A client-rendered page sent almost no visible text in its initial HTML, too little for browser language detection. Server-rendering the initial content put substantially more text in that response, and local changes were applied after hydration.

**Do this:**
- Inspect the visible text in the initial HTML response.
- Server-render public content when browser features depend on it.
- Apply per-device overrides after hydration.

**When it does not apply:** The initial response must withhold content until the client is authorized.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Public content is still rendered on the server first; the fix was measured to work.

### Inspect the rendered screen before review

**What happened:** The test suite reported 348 passing tests. Inspecting the rendered phone screen showed that the controls covered their own hint.

**Do this:**
- Render the changed state before review.
- Capture the layout where the elements are most likely to compete for space.
- Check visibility in the screenshot and exercise the affected interaction in the running app.

**When it does not apply:** The change cannot affect visible or interactive behavior.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Screens are sometimes inspected, but no rule requires it before review.

### Refresh the reading view after a confirmed write

**What happened:** A phone app's list could show old data for up to 15 minutes after the server accepted a change. The repair refreshed the list on write confirmation and when its paired data source changed.

**Do this:**
- Invalidate or refresh the affected read model after the server accepts the write.
- Use the same invalidation when switching the active data source.
- Verify the visible result without waiting for the normal polling interval.

**When it does not apply:** The read model already receives authoritative write updates.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The list still refreshes as soon as the server accepts a change, with a test.
