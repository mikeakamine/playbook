# Spinoff: move an analysis into its own session

`/concept spinoff <slug> [topic words]`, "spin this off", "take this into its own session". No slug given: propose one in a line and carry on.

**Why:** a long-running session re-pays its whole context after every idle gap. An analysis that began as a quick answer bills every later turn until it leaves. Half a move fails too: a folder whose reply draft still lives in the old chat, or a new session with no folder.

## 1. Find the analysis
- Find this session's transcript, and search it by topic word. **Never read the whole transcript.** Keep the timestamps of the key messages.
- List the files this session wrote on the topic, and the questions still waiting on the user, with their numbers.
- **Anything that lives only in the chat goes to a file first:** a draft, query results, a number the user corrected. The new session reads files. What stays in the chat is lost.

## 2. Make the folder
- `concept.md`, with the frontmatter from the method, plus one line saying which session it came from. Write the TL;DR and the problem as far as they are known.
- Evidence: move the files only this analysis made. Copy anything another file links to, so no link breaks.
- `HANDOFF.md`, in this order:
  - **Resume:** a fresh session from files first, then the original session, marked expensive.
  - **Waiting on the user:** each open question word for word, with its number and what happens if they say nothing.
  - **State** and **Next:** what is done, where it is, and the new session's first step.

## 3. Leave pointers
- One line where the analysis started: "moved to `<slug>`", with the resume command.
- Each moved question becomes a pointer, so it isn't asked twice.

## 4. Hand over the start
Print it ready to paste:

```
cd <concepts folder>/<slug> && claude
/concept resume <slug>
```

- Name the model and effort for the work left: a strong model for argument and wording, a cheaper one for a re-query or a publish.
- **Never start the session yourself.** The user starts it, or says yes first.

## 5. Afterwards
Stop working the topic in the old session. A follow-up gets one line pointing to the new one. A new fact gets one dated line in its `HANDOFF.md`.

## Files, not a fork
Seed from files by default: the new session pays only for what it reads. A forked session carries the whole old context on every turn. Fork only when what matters lives in the chat, would cost more to rebuild than to carry, and the old context is still small.

## Before finishing
Say the folder, how many files moved, which questions were carried, and the start commands. Name anything that stayed in the chat.
