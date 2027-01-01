---
name: kickoff
description: >-
  Turn the user's reactions into a long run. They react to a page, draft or result in
  their own words; this sorts what they said, looks up or guesses what they left out, shows one
  screen with at most two "better 1 or 2?" choices, starts several agents at once, and puts a small
  real sample in two versions in front of them early. Use for "/kickoff", "kick this off", "run
  with this feedback", "turn this into a run", or a page of reactions where they want the work done
  rather than discussed. Not for a single small fix, or a question they want answered.
---

# /kickoff: from reactions to a running job

The user reacts; they never fill in a form. Comparing two things is easier than describing one, and filling the gaps is the skill's job.

Helper, no model call: `kickoff.py`, beside this file. `k` below stands for `python3 -I <skill folder>/kickoff.py`.

**Skip it when** one agent could finish in about 20 minutes, or they asked a question. Do the thing, and say in one line that it didn't need a brief.

## 1. Keep their words

Take what they typed with the command. If that's empty, take their messages since the thing they're reacting to was shown. Answers to earlier numbered questions in the same message are applied straight away and aren't part of the brief.

`k new <folder> --title "<the job in a few words>" --about "<what they were reacting to: path or link>" < words.txt`

- Folder: the project's own `work/<round or date-name>/`; with no project, `<runs folder>/<date>-<name>/`.
- It saves the words untouched, numbers them S1, S2…, and prints the guesses the user has corrected before. Read those first.

## 2. Sort every numbered line

| Kind | Test | Goes to |
|---|---|---|
| Result | someone else could check it at the end | `## Result` |
| Lean | it picks between two ways that would both pass | `## Lean` |
| Example | a finished thing to copy | `## Lean`, as "like …", opened and read first |
| Theory | they think something causes something ("I think", "might be", "maybe") | a job that tests it. Never built on as if true |
| Question | they ask how, whether or why | answered in the result, by name |
| Limit | leave alone, private, spend | `## Limits` |
| Liked it | praise | `## Lean`, as "keep …" |

One line can be two kinds, and lines that say one thing can share a row (`- S1, S2, S3 lean → lean`). Nothing is dropped. Background or already done: `no work, because …` (they see a count). Something they asked for that you won't do: `left out, because …` (they see each one). When they say something is unclear or wrong, the result is the thing fixed, not an explanation.

## 3. Find what they left out

**First, the question itself.** Write the question this job answers in one line, then the bigger one it sits under. If answering the bigger one would change what gets built, answer that one, or make it a choice. A run can answer a good question that wasn't theirs.

Go down this list. It is ordered by how often each was missed in past jobs (count out of 21):

1. **Who reads or uses it, and what for** (6)
2. **A small test before the big build**, or a check on the claim everything rests on (4)
3. **A finished thing it should look like** (3)
4. **Where to start, when to stop, what it may spend** (3)
5. **What shape it takes and where it lives** (2)

For each, in this order:

- **Look it up**: the project's handoff file, CLAUDE.md and memory, the thing they're reacting to, their earlier corrections on the same thing, the source it was made from. For what's known outside, saved research first, then the web. Write `found: <file>`.
- **Guess it**, and mark it `guess`. Write what you'd do and why, never "to be decided".
- **Five rows at most, 35 words each**: the ones that would change the result if wrong. Smaller guesses go in the agents' files, not in front of the user. Don't put a spend cap in the brief while they're in the session; the caps are for the follow-up.
- **Offer it as a choice** only if all three hold: no file, and nothing they have said, answers it; the two answers would make different finished things; and it's their taste, their direction or their audience. At most two. If more qualify, keep the ones that settle the most others and guess the rest.

A choice shows two real samples, not two descriptions: the opening lines each way, the two tables. If a few lines can't show the difference, it's a first look instead.

## 4. Plan a first look

Most of what people correct they can only judge once they see it. So the first piece of work they will read, see or hear is **a small finished sample in two versions**, shown as "better 1 or 2?" while the rest carries on.

- **Pick the piece most likely to be wrong,** at full quality: one slide, one worked card, the opening minute of sound, one screen with real rows. Not an outline, a plan or a style tile.
- **The two differ in one thing that matters,** such as how much is on it, what it opens with, or who it speaks to. Say what differs in one line.
- **It takes under two minutes to judge** and comes before the bulk is built. The bulk that depends on it waits or runs on the default; everything else carries on.
- **What they say about it is new reactions.** Sort them as in step 2, add the result lines, and carry on. Something they say that fits neither version counts most.
- Skip it only when nothing they'll read, see or hear comes out. Write `none, because …`.

## 5. Write the brief

Fill in `brief.md` (the headings and line formats are already in it). The user reads these lines, so write "you", not their name. Then `k check <folder>` and fix what it lists.

**Splitting the work:** jobs that don't need each other's answers, each in its own folder, named with the result lines they serve. A job that needs another's answer says `· after J1`, so the screen counts it apart. If a guess holds up everything, a small test of it is the first job.

## 6. Show one screen, then start

Print `k screen <folder>` as your message, word for word: tool output doesn't reach the user. It's 450 words at most, and `k line` refuses to record results if the session's log shows the screen was never in a message to them. Under it, answer each question they asked in a line, or say which result line will.

**Don't wait,** unless they asked to read the brief before it runs: then `k screen <folder> --hold`, and give them `k prompt <folder>`, which has a line for their changes and shows any open choice. Otherwise start the jobs in the same turn. Work that a choice affects runs on the marked default. If they answer mid-run, change only what it touches. If they say a guess was wrong, change it and record it: `k wrong <folder> G2 "<what they said>"`.

Give each agent a file to work from, not a long message: the goal, the user's words, its result lines, the rawest source, what would mislead it, and how its result is checked from outside.

A session that takes over a brief runs `k resume <folder>` first. If the conversation is already over 200K tokens or has been compacted, `k screen` refuses to start: show `k screen <folder> --hold`, then `k prompt <folder>` to paste after `/clear`, and say so. `--here` starts it anyway, only on the user's word.

## 7. Keep going

- When one piece is done, start the next. If it can be undone, do it, and say how to undo it.
- Ask first only before anything reaches people, goes live for others, or can't be undone. That includes spend by an unattended run without a dollar cap.
- After each piece: `k line <folder> R2 met --evidence "<file or check>"`.
- Before you stop, reread your last message. If it says you'll do something that can be undone, do it now.

## 8. Check it from outside

**Before you stop:** a fresh agent that did none of the work gets `words.md`, the result lines and the files, not your summary. For each line: met, not met or can't tell, with evidence, saved with `k line … --by "fresh agent"`. Not met and undoable: do the next piece and check again, until a round gains nothing. If only taste or direction is left, hand back one "better 1 or 2?".

**After you stop:** leave the brief open. An unattended follow-up is not part of this skill, so a person or a later session does that check: a new agent checks each line against the real files. If a line isn't met and changing text in files can close it, it does that one piece, checks again and tells the user, with an undo. A gap that needs a build, a test or a reader goes to a session that can do those. What only the user can settle comes back as one "better 1 or 2?".

Read a single verdict on a borderline line as a question, not a fact.

Close early only with `k close <folder> handed-back` or `k close <folder> stopped`. A run can't call its own work matched.

**The report:** what exists now, first. Then each result line in the user's words with its state, guesses that mattered, how to undo, and one link.

## Off and undo

- Off: a file named `KICKOFF.OFF` in the folder that lists the briefs. The helper refuses to open new briefs while it exists.
- Undo: delete the skill folder. Briefs stay in their projects.

## Settings to choose

- **Briefs folder.** `KICKOFF_HOME`, default `~/.kickoff`. It holds `briefs.txt` (the list of briefs), `wrong.jsonl` (guesses you corrected) and `KICKOFF.OFF`. It is also the runs folder for briefs without a project: `<briefs folder>/<date>-<name>/`.
- **Session logs.** For Claude Code they are `~/.claude/projects/*/<session id>.jsonl` (under `CLAUDE_CONFIG_DIR` if you set it), and the session id is `$CLAUDE_CODE_SESSION_ID`. The helper reads them to see whether the screen was shown and how long the conversation is. With another agent, change `session_log` in `kickoff.py`; with no log, those two checks are skipped.
- **The follow-up is not built.** If you want an unattended one, first decide whether anything may run unattended at all, and set its spending limits: per check, per piece, per job and per day.
