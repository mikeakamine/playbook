---
name: pre-gate
description: Checklist to run after the last edit and before saying work is done or asking for review. Use at the end of any build, fix or repair round.
---

# Pre-gate

A few minutes here is cheaper than a failed review.

## 1. What could this break? (every change)
- Name the one fact that makes the change safe, for example "this function is only called from X".
- Prove it by running the real code, not by searching text. If you cannot, write "unproven".
- Look past text search: data formats, database columns, other languages reading the same data, flags, settings.

## 2. Prove it works (every change)
- Run the real thing: the command, the app, the page, the query. Read the actual value and the exit code.
- "It compiles", cached output and your own print statement prove nothing.
- For a bug fix, test with the record that actually failed, not an invented one.

## 3. Attack the assumption (after two failed fixes)
- Write the assumption both fixes shared in one sentence.
- Find an observation that would differ if it were false. Run it before writing the third fix.

## 4. Ask someone to break it (large changes, or the second repair onward)
- Give a second reviewer the change and ask them to break it.
- A finding counts only with the command that was run and its output. Rerun it yourself.
- Keep anything not reproduced in the report, labelled "unconfirmed".

## Report
The safety fact and how far it was proven; the command and its output; anything unproven; for repairs, the assumption.

Some ideas adapted from pstack (MIT license).
