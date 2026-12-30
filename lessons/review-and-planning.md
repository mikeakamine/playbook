# Review and planning
Reviewing, estimating and choosing work. 21 lessons, strongest first; the two newest are at the end. The core lessons are in [README.md](README.md).

### Calibrate estimates on later jobs and freeze their ranges

**What happened:** A team tested p60–p80 on 98 older runs against 50 newer runs. P80 estimated 917.5 minutes against 1,024.76 actual minutes, while p60 estimated 520.1 minutes.

**Do this:**
- Fit candidate percentiles on older completed jobs and compare them on newer jobs.
- Exclude unfinished jobs, missing actuals, and zero-minute records from calibration.
- Freeze the estimate and its range when work starts. Track review and repair separately.

*How sure: tested against an alternative.*

**Outcome:** Still used. Sprint estimates are still calibrated from past jobs and frozen at the start.

### Check mergeability before spending an independent review

**What happened:** Of 93 built branches awaiting review, 28 conflicted with the target and could not land through that review path. A later check found 7 of 30 conflicting heads already had evidence that the work had landed through another branch.

**Do this:**
- Probe the exact head against the current target before queuing a review.
- Distinguish a confirmed conflict from a failed probe.
- Look for independently landed work before assigning a rebuild.

**When it does not apply:** The review is explicitly meant to assess an unmergeable draft.

*How sure: seen several times.*

**Outcome:** Used in some places. The landing tool checks for conflicts before review, but direct review runs do not.

### Run deterministic checks before paying for review

**What happened:** The landing tool ran tests after paid review. Two overlapping 30-day snapshots counted 48 and then 72 landing attempts whose tests failed after a reviewer had already run.

**Do this:**
- Run relevant tests, build checks, and lint before model review.
- Send a passing revision to the reviewer.
- Keep the post-merge checks to catch integration failures.

**When it does not apply:** An emergency review must start before a runnable environment is available.

*How sure: seen several times.*

**Outcome:** Still used. Tests now run before paid review, both in the landing tool and in the sprint rules.

### Check current behavior before reserving a worktree

**What happened:** One screening pass avoided 11 duplicate dispatches, but two still slipped through because their checks showed that a code path existed without testing its behavior. A later run found about a dozen already-fixed items by checking current code, with two slipping through when a worktree was reserved first. One automatic batch admitted 4 of 8 jobs that were already fixed. After a 30-second check of main was added, the next batch initially reported 0 of 10 stale admissions while flagging one case whose cited code was only on an unmerged branch. The following report counted one stale admission in that batch.

**Do this:**
- Run a behavioral reproduction on the target revision before allocating a workspace.
- Search current main and outstanding branches for the exact requirement.
- Confirm deployment separately when the report concerns live behavior.

**When it does not apply:** The assigned task is to investigate whether the problem exists.

*How sure: seen several times.*

**Outcome:** Used in some places, and it worked. Sprints screen for already-fixed work by searching the code, but do not require reproducing the problem first.

### Score review severity separately from bug detection

**What happened:** A reviewer matched all six pilot verdicts in cases selected because the reference reviewer had blocked them. In a larger replay it spotted 36 of 40 known defects, rated 27 of 40 as blocking, and would have shipped six cases the reference reviewer stopped. An open-weight model passed 31 of 31 hidden tests on small coding tasks, and three real changes it built landed after at most one repair each. Given only the diffs for 30 past reviews with 40 confirmed bugs, it found eight and raised seven false alarms. Another reviewer, with access to the surrounding code and tests, found 30 of the 40 bugs.

**Do this:**
- Replay the exact revisions that contained defects confirmed by later fixes.
- Record what code, tests, and tools each reviewer can access.
- Score detection, blocking classification, and the final ship verdict separately.
- Include cases labeled low risk and inspect every case the candidate would ship.

**When it does not apply:** The reviewer only supplies advisory notes and cannot affect shipping.

*How sure: tested against an alternative.*

**Outcome:** Still used. Reviewer trials still score bug detection, blocking calls and the final verdict separately.

### Bind passing review evidence to the current artifact

**What happened:** A publication gate could clear a verdict awaiting listening if it counted zero unheard clips, even when there were no clips. It could also accept a record for an earlier render. In the same pipeline, exact matching on every hash could drop a human rejection because an unrelated hash was unreadable. The repairs check that clearance applies to the current artifact and preserve a rejection when the affected artifact can still be identified.

**Do this:**
- For a verdict awaiting listening, require a set of clips with none left unheard or an explicit acknowledgment that the publication policy allows.
- Recheck the artifact bindings at the publication boundary.
- Keep a recorded rejection when the remaining evidence identifies the affected artifact and no readable identifier contradicts the match.

**When it does not apply:** There is no durable review decision or downstream action that relies on it.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Publishing still requires review evidence tied to the current version, and tests guard it.

### Sample outputs the model calls high confidence

**What happened:** In a 68-file naming pilot, 8 of 24 medium-confidence names needed fixes, and 1 of 8 spot-checked high-confidence names was wrong. All 4 low-confidence documents became clear once the reviewer saw the second page.

**Do this:**
- Show the proposer the first substantive page as well as any cover page.
- Have a stronger reviewer independently name the medium- and low-confidence items before comparing answers.
- Sample high-confidence items and expand the review if the sample reveals too many errors.

**When it does not apply:** Every output can be verified by an exact deterministic check.

*How sure: seen once.*

**Outcome:** Still used, and it worked. A stronger model still checks uncertain answers and a sample of confident ones, built into the renaming tool.

### Make review tools fail explicitly when review never ran

**What happened:** A review tool returned success when launched from the wrong shell. The merge tool ran its own review before allowing the merge. The eventual shell check needed a repair for an invocation with a shell flag.

**Do this:**
- Return a nonzero status when the review environment is unsupported.
- Require an explicit approval record tied to the revision before merging.
- Exercise the wrong-shell case with and without invocation flags.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The review tool now fails loudly when it cannot run, with tests covering the wrong-shell cases.

### Count who could benefit before building

**What happened:** A count showed that most eligible records already had a transcript and that only 25 could benefit from a longer excerpt. The threshold was 30, so the check stopped the build in about a minute.

**Do this:**
- Set a minimum reach before looking at the records.
- Count cases the change would actually improve after accounting for existing behavior.
- Use the count to decide whether to build, narrow, or drop the change.

**When it does not apply:** A rare case is enough to justify fixing a safety, accessibility, or correctness problem.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Counting beneficiaries first stopped one build, but it never became a written planning step.

### Smoke-test required runtimes before selecting work

**What happened:** A batch was planned around a mobile simulator without checking that it could run. The blocker surfaced 14 minutes in and held five finished changes.

**Do this:**
- Launch the required runtime on the actual test host before freezing the plan.
- Run a representative command under the same permissions.
- Assign verification to a host that can execute it.

**When it does not apply:** The declared outcome is source-only and needs no runtime confirmation.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Checking the runtime first worked the next time, but it was never built into planning.

### Key saved reviews to the revision across worktrees

**What happened:** A landing tool repeated a review that had just passed because the first run executed in a different working folder. It also filed another follow-up for minor findings that might overlap the first.

**Do this:**
- Look up the verdict by repository and reviewed revision instead of the current working folder.
- Search for overlapping follow-ups before filing them from a replay.
- Run a fresh review when the revision or review scope changes.

**When it does not apply:** The review includes local edits or other inputs that the revision does not identify.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Saved reviews are now found by revision across working folders; follow-ups are deduplicated by identifier, not by overlap.

### Measure effort with the harness

**What happened:** One run measured small and medium builds at 4-13 min against estimates of 60-100 min. Agents' own time reports were 3-8x high, and review plus repair took more effort than building. One run took 91 minutes of building against 55 estimated and 25 repair rounds against 8 estimated. Another recorded 199.4 minutes across scored work against 197.8 estimated and needed 13 repair rounds against 5.5 estimated.

**Do this:**
- Freeze estimates before dispatch and include review and repair.
- Collect actual duration and usage from the execution harness.
- Recalibrate planning estimates after multiple runs show the same pattern.

**When it does not apply:** The task is trivial enough that measurement would cost more than the planning decision.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Estimates are still frozen up front, scored against measured time and used to recalibrate.

### Fix false-positive checks at the source

**What happened:** A publishing check blocked harmless wording because it matched a phrase used in sensitive material. A separate integrity check had wrongly held 7 artifacts. Rewriting and regenerating the first artifact would have left the same check in place for the next run.

**Do this:**
- Identify the exact condition that caused the false positive.
- Add examples for both the harmless case and the content that should still be blocked.
- Rerun the corrected check on the original artifact.

**When it does not apply:** The original artifact independently needs a content change.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. It remains a standing rule, and misfiring checks have since been repaired rather than worked around.

### Give reviewers check results for the exact revision

**What happened:** A review reported a build as unverified even though it had passed, because the result never reached the reviewer. In a later run, all three reviews that received revision-bound evidence had no caveats about the attached checks. A separate landing retry reused its approval after correcting the test runner without changing the revision.

**Do this:**
- Attach the revision, check commands, environment, and results to the review brief.
- Keep the brief free of the builder's rationale when it could bias independent review.
- After an operational failure, rerun the affected checks and reuse approval only if the same revision and review scope still apply and the review policy permits it.

**When it does not apply:** The revision or the evidence required for approval has changed.

*How sure: seen several times.*

**Outcome:** Used in some places. Check results reach reviewers only when someone writes them into the brief by hand.

### Verify each reader-facing claim against its source

**What happened:** In a research run, 26 of 186 checked claims were mismatched or unverifiable. In a separate run, both reader-facing changes initially made claims their data could not support. That review called for checking each claim against its evidence. The next run reviewed different work and recorded no first-review failures for unsupported claims, though other findings remained.

**Do this:**
- Pair each factual sentence or metric with the observation that supports it.
- Provide that evidence directly to the reviewer.
- Test a counterexample in which the input should produce a narrower or unknown claim.

*How sure: seen several times.*

**Outcome:** Used in some places. A claim-checking tool was built but never wired in; some research roles still require sources.

### Keep unrelated changes out of the final repair

**What happened:** A change met its intended behavior on 32,550 generated inputs, but the last review rejected a side change added during repair. Removing only that side change cleared the next review.

**Do this:**
- Match each edit in the repair to a review finding.
- Move incidental improvements to a separate change.
- Rerun the acceptance check on the narrowed revision.

**When it does not apply:** The extra edit is necessary to preserve the original contract.

*How sure: tested against an alternative.*

**Outcome:** Used in some places, and it worked. Repair instructions are now narrow, but nothing tells builders to move side improvements elsewhere.

### Match build evidence to canonical repository identity

**What happened:** Build evidence could be credited to the wrong repository when independent repositories had the same branch name. The planner grouped linked worktrees by their common Git directory and refused ambiguous matches instead of accepting the first branch it found.

**Do this:**
- Identify a Git repository by its common Git directory across worktrees and symlinks.
- Scope branch evidence and caches to that repository.
- Test same-name branches in independent repositories in both discovery orders.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Build evidence is still tied to the true repository, guarded by tests.

### Record both revisions that define a reviewed diff

**What happened:** A reviewer recorded the reviewed tip under the expected field but used a different field name for the base. Downstream tooling reconstructed the base from reflogs, and timing around a merge could misclassify covered commits. The review log was changed to carry the exact base in the field its consumer reads.

**Do this:**
- Record the exact base and head at review time.
- Use field names shared by the reviewer and the enforcing tool.
- Test a merge that lands in the same recorded second as the review.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Reviews still record both ends of the change under names the enforcing tool reads.

### Separate maintenance from the rotation that allocates work

**What happened:** Cleanup tasks and new work competed for the same turns, and patching the rotation did not fix the conflict. Moving cleanup alongside a turn gave the intended category exactly 30 of 120 turns in tests, with cleanup never changing the next category.

**Do this:**
- Run periodic housekeeping outside the rotation for primary work.
- Test the expected allocation across a full cycle.
- Verify that inserting a cleanup leaves the next primary selection unchanged.

**When it does not apply:** Maintenance is intentionally one of the categories that receives an allocation.

*How sure: seen once.*

**Outcome:** Replaced, and it worked. The side-by-side clean-up was swapped for counting the share over primary turns only, which clean-ups cannot shift.

### Find the problem before asking AI for ideas

**What happened:** Idea lists written straight from "what do rivals have?" were plausible and rarely surprising. One study instead read about
1,450 public reviews for how each feature worked and how people reacted to that. The clearest finding was a pair: an estimate that *explained*
how people felt was disputed in about 3 of 50 mentions, while a score that *overruled* how they felt was called wrong in about 15 of 27 low
reviews that mentioned it. A feature list would have shown two similar numbers.

**Do this:**
- Record what a feature does, how it does it, how people reacted to that how, and your guess at why.
- Look for the same job done two ways with opposite reactions.
- Only then write ideas, several per problem.

**When it does not apply:** The person has already asked for something specific. Build that.

*How sure: seen once.*

**Outcome:** Still used, adopted too recently to judge. The steps are in `skills/product-study`.

### Try to kill an idea on real data before showing it

**What happened:** An independent reviewer read six scored ideas and found none ready as written. The top one was supported by praise for a
neighbouring feature. The reviewer's own replacement sounded better, and then failed a test on past records that took minutes to run.

**Do this:**
- Ask whether the evidence is about this idea or the one next to it.
- Write the pass mark first, then replay the idea over past data.
- Show only what survives, and list what did not.

**When it does not apply:** There is no past data. Say it is untested and ship the smallest version with a use count.

*How sure: seen in three studies, all in one setup on one day.*

**Outcome:** Still used, adopted too recently to judge.
