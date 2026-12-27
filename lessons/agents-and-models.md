# Agents and models
Running several agents, prompts, model choice and approvals. 21 lessons, strongest first. The core lessons are in [README.md](README.md).

### Verify effective model settings in the transcript

**What happened:** A headless Claude Code invocation ignored the effort setting in its agent definition. The comparison harness passed effort explicitly and checked the recorded setting before treating two runs as different experimental arms. A worker path ignored the effort requested on the job record. Another report omitted directly started workers and had no evidence of their runtime effort. The repairs passed resolved effort into the worker and kept observed settings separate from requests.

**Do this:**
- Set the intended value through the invocation mechanism the runtime honors.
- Read the effective setting from runtime evidence.
- Treat runs with identical or unknown settings as inconclusive for that comparison.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Comparison runs set effort explicitly and check what the runtime actually recorded.

### State the failing input and required result in repairs

**What happened:** Repair wording itself caused repeat failures. After briefs were limited to the failing input and required result, with assertion changes checked against the original requirement, first-pass approvals went from 4/5 to 5/5 and repairs from 2 to 0 in one comparison. The work differed between runs.

**Do this:**
- Quote the failing input and the behavior it must produce.
- Treat the reviewer's proposed implementation as a hypothesis to check.
- Read any changed assertions against the original acceptance criteria before re-review.

**When it does not apply:** A verified implementation constraint must also be carried into the repair.

*How sure: tested against an alternative.*

**Outcome:** Still used, and it worked. Repair instructions state the failing input and required result, with early runs showing fewer repeat repairs.

### Verify the downstream write before reporting agent success

**What happened:** An agent CLI exited successfully even when a submit step failed or was never reached. The wrapper began requiring a fresh result from the submit step. A later review found that an earlier skip marker could still signal success if a submit was attempted and failed in the same run.

**Do this:**
- Give each run a fresh result location.
- Have the submitter initialize the result before doing work and record success only after the response confirms it.
- Represent an intentional skip, partial success, and failure explicitly.

**When it does not apply:** The child process directly owns the write and reliably propagates its outcome through the exit code.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. One scheduled job now requires proof of the write; sibling jobs in the same wrapper still trust a clean exit.

### Persist the inputs the model actually saw

**What happened:** An agent reasoned over a prepared batch, but the result writer attached its decisions to rows fetched again at submission time. A later refresh could replace input values under an earlier decision, leaving the record unable to show what the model had evaluated.

**Do this:**
- Capture the decision inputs when assembling the prompt.
- Carry that snapshot or its immutable identifier through submission.
- Use the same snapshot when persisting and explaining the decision.

**When it does not apply:** The inputs are already immutable and looked up by their exact version.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Decisions are saved against the snapshot the model was shown, and a test guards it.

### Check research coverage before trusting a negative finding

**What happened:** A primary-source audit found six wrong findings out of eleven. In two cases, the model reported no clear cause even though relevant same-day disclosures were available. Sixteen of eighteen runs had used every permitted search, so the absence of a result could reflect an exhausted search budget.

**Do this:**
- Record the number of searches and what they covered.
- Flag negative findings when the search budget ran out.
- Spot-check apparently cautious negative findings against primary sources.

**When it does not apply:** A complete authoritative lookup can directly establish absence.

*How sure: seen once.*

**Outcome:** Used in some places. Search counts and coverage grades are still recorded, but one submission path can no longer flag an exhausted search budget.

### Bind human approvals to the offered work

**What happened:** A dispatcher used the nearest available options file to interpret an approval. When two offers existed, one approval launched work in both across two polls. The fix bound the approval to the specific offer the person saw.

**Do this:**
- Include the offer's stable identity in the approval record.
- Resolve the response against that exact offer and its allowed choices.
- Test two outstanding offers and a replay of the same response.

*How sure: seen once.*

**Outcome:** Replaced, and it worked. The approval-reply launcher that applied this was superseded by automatic starts that need no per-run approval.

### Key handoffs by unique run ID

**What happened:** Using a display name as a handoff key can make two runs write to the same file, so the later close can overwrite the earlier brief.

**Do this:**
- Use an immutable run ID as the storage key.
- Keep the readable session name as metadata.
- Test two same-name sessions closing in both orders.

**When it does not apply:** The artifact is intentionally a single latest-state snapshot.

*How sure: seen once.*

**Outcome:** Used in some places. State files use unique IDs, but the readable handoff file is still named by session name; the fix is still open.

### Use the allocated worktree path and verify its branch

**What happened:** Guessing the next worktree slot put six files on another agent's branch. A revert restored the original file contents but left two extra commits, so any review tied to the earlier revision would leave the new branch head unreviewed.

**Do this:**
- Read the actual path returned by the allocator.
- Assert the expected branch before the first write.
- Check whether a recovery commit changed the revision covered by approval.

*How sure: seen once.*

**Outcome:** Used in some places. Workers now use the path the allocator returns, but nothing requires checking the branch before the first write.

### Make pending approvals visible to the merge tool

**What happened:** An agent merged a wording change while the operator's decision was still open because the work item carried no hold. The merge tool was then changed to check the open decision directly and name it when it stops a merge.

**Do this:**
- Link approval decisions to stable work-item identifiers.
- Check the decision record at the point where the change would take effect.
- Report the outstanding decision when blocking the action.

**When it does not apply:** The decision is advisory and the action is already authorized.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The merge tool refuses work named in an unanswered question, and tests cover it.

### Verify stale holds against repository state before skipping work

**What happened:** A picker saw only 3 of 955 open items. Its fast path skipped Git, paused work stayed invisible indefinitely, and several project entries resolved to directories that did not exist. Running the full check added about 1.3 seconds per run.

**Do this:**
- Log how many candidates each admission filter rejects.
- Resolve project entries to real repositories before screening their work.
- Check whether old paused work landed and recover it when eligible, reusing the earlier branch when practical.

**When it does not apply:** An explicit hold still applies.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The picker verifies old holds against the repository and records why each candidate was rejected.

### Stop after the headless job writes its result

**What happened:** Two headless runs exited after 4 and 12 minutes while delegated work was still outstanding. One parent ended its turn expecting to continue later. The other lost its background workers at a 600s ceiling.

**Do this:**
- Run required child work in the foreground or supervise it with an external runner.
- Require a durable completion report before treating a run as finished.
- Keep enough state to resume an interrupted run.

**When it does not apply:** An independent supervisor owns the background work and reliably collects its results.

*How sure: seen several times.*

**Outcome:** Still used, and it worked. Scheduled runs must leave proof of completion, and long steps run in the foreground or outside the model.

### Let the model research before requiring structured output

**What happened:** Forcing a particular result tool made the model call it before it could search, so it returned literal placeholders. With automatic tool selection, it could research first, while the caller handled paused responses and prompted once for the final tool call if needed.

**Do this:**
- Allow research tools before the final result tool.
- Continue explicitly paused responses within the run budget.
- Validate the final payload and treat an absent result as incomplete.

**When it does not apply:** All evidence is already in the prompt and the first action should be the structured response.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The model may research first and then return its structured result.

### Keep model output examples out of extractor syntax

**What happened:** If the model echoed the prompt's JSON example after its actual result, the extractor would select the example as the last well-formed block and publish its placeholder headline.

**Do this:**
- Show schema examples using a form the result extractor does not recognize.
- Reject placeholder values after parsing.
- Test an echoed example after a valid result.

**When it does not apply:** The model returns a separately typed payload and no prose extractor runs.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Example blocks cannot be picked up as results, placeholders are rejected, and a test covers it.

### Edit the canonical source for generated instructions

**What happened:** A hand edit changed one generated reviewer prompt while leaving its companion agent definition stale. The next render would also have erased the edit. Moving the wording into the shared source let both outputs regenerate consistently.

**Do this:**
- Find the canonical source before changing a rendered prompt or agent definition.
- Regenerate all consumers from that source.
- Check both the required wording in the source and the generated files for drift.

**When it does not apply:** The file is maintained directly and has no generator.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Agent definitions are generated from one source and checked for drift.

### Expire abandoned claims after a grace period

**What happened:** A planner recovered abandoned work, but its launcher still dropped the same item because the old claim was present. Both now use the same liveness check, so an abandoned claim can pass through planning and launch consistently.

**Do this:**
- Use one claim-liveness check at planning and execution time.
- Reclaim work only after the grace period expires and you verify the owner is gone.
- Test an abandoned item from selection through launch.

**When it does not apply:** The claim records a durable exclusive reservation that intentionally survives its owner.

*How sure: seen once.*

**Outcome:** Still used, and it worked. Planning and launch share one test for whether a claim is still alive.

### Tie the default timer to the decision the user saw

**What happened:** An automatic decision could inherit the original display time after its proposed default, class, or reversibility changed. The repair required those fields to match the timer's recorded metadata. A related repair also held defaults when decision history was unreadable. A decision-expiry tool could apply a changed default before the user had seen it. A separate reconciliation required each answer to be interpreted against the exact recommendation originally presented.

**Do this:**
- Bind the timer to the proposed action and its decision metadata.
- Restart the timer after the changed decision is shown.
- Hold automatic action when the required history or metadata is unreadable.

**When it does not apply:** The action has no user review period.

*How sure: seen once.*

**Outcome:** Still used, and it worked. A changed proposal restarts its review timer, and unreadable history blocks automatic action.

### Replace guesses about preferences with dated user comments

**What happened:** Phrase rules misread spoken comments as standing likes or dislikes. The workflow removed the classifier and showed dated comments to the authoring agent, which could interpret them in context.

**Do this:**
- Preserve the user's wording and comment date.
- Pass relevant comments to the task that needs to interpret the preference.
- Filter deleted comments without rewriting the remaining language.

**When it does not apply:** The preference is already captured in an explicit structured control.

*How sure: seen once.*

**Outcome:** Still used, and it worked. The writing agent reads dated comments in the user's own words instead of keyword guesses.

### Keep one maintained copy of a production prompt

**What happened:** A hand-copied prompt drifted and silently dropped four output columns. Serving the prompt from one maintained source removed the duplicate that could drift.

**Do this:**
- Have callers load the same versioned prompt.
- Test the rendered prompt and its required output fields.
- Use generated copies when a runtime requires a local artifact.

**When it does not apply:** The prompt variants are intentionally different and have separate output contracts.

*How sure: seen once.*

**Outcome:** Used in some places. The main path loads one served prompt, but an older second copy still exists and has drifted.

### Save handoffs that survive an aborted successor

**What happened:** A review traced how reading only the newest closed run could lose lessons and unfinished work if that run picked up a handoff and then aborted before carrying it forward. Pickup was changed to look back up to 3 runs for the last normal close when the latest run aborted.

**Do this:**
- Save unresolved work and lessons in a durable handoff at close.
- On pickup, recover from the last usable checkpoint and record what happened to each carried item.
- Key handoffs by a unique run identity because display labels can recur.

**When it does not apply:** A separate durable store already preserves all unresolved work and the context needed to resume it, even when a run aborts.

*How sure: seen once.*

**Outcome:** Still used, and it worked. A new run recovers unfinished work back to the last normal close.

### Enforce shared agent permissions through the tools

**What happened:** One agent never loaded the written rules, leaving any behavior enforced only by those instructions unprotected. The session moved the discussion about relaxing restrictions to checks Git could enforce.

**Do this:**
- Enforce shared permissions where the state change is accepted, such as with server-side branch protection for Git pushes.
- Test that an unauthorized change is rejected even when an agent starts without the project brief.
- Use written rules to explain the guard and its approved workflow.

**When it does not apply:** The rule is a preference with no consequence if an agent overlooks it.

*How sure: seen once.*

**Outcome:** Used in some places, and it worked. Local tools block many unsafe actions. Enforcing the same rules on the server is separate work.

### Replay proposed gates against outputs users already liked

**What happened:** A script editor was tried on three episodes with user feedback and two the user liked. It caught most recorded issues, missed some, and raised two or three false alarms on each liked episode. The editor was advisory and could not hold publication.

**Do this:**
- Include accepted outputs as well as criticized ones in the replay set.
- Compare suggestions with the specific feedback and inspect unsolicited flags on the accepted outputs.
- Start in advisory mode when false alarms could interrupt delivery.

*How sure: seen once.*

**Outcome:** Used in some places. The editor ships as advice only; the replay against liked outputs was not found as a repeatable check.
