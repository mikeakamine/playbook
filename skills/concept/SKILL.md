---
name: concept
description: Bring clarity to a complex idea in four stages. Explore (what is true, kept compact in evidence files), Explain (the argument, shown as the page's appendix), Distill (the one clear story on top of the same page, for anyone cold), Test (a claims check, a cold read by fresh agents, a linter and one named reader, logged). Use when the user wants to think through, write up or present a concept.
---

# Concept

**The method lives in one file: `concept.md`, beside this one. Read it, then follow it.** This file only routes. A second copy of the method is a second thing to keep in sync.

**Where concepts go:** one folder per concept inside the user's concepts folder (`concepts/` under their usual working folder). If there isn't one, ask once where it should live and remember the answer. On Linux, check the folder's exact case before creating anything: a second folder that differs only by case splits the work in two without an error.

## Routing

`/concept <args>`: take the stage from the args, then run it from `concept.md`.

| Args look like | Do |
|---|---|
| "explore …", "what do we know about …", "gather" | **Explore** |
| "explain …", "appendix", "iterate on …" | **Explain** |
| "distill …", "final", "one-pager", "for <reader>", names a decision | **Distill** |
| "deck …", "slides", "talk" | **Distill**, built as slides (see "Slides") |
| "test …", "cold read", "did it land", "who read it" | **Test** |
| "pin walk <doc or deck>", "prep me on this deck" | Not a stage: annotate someone else's source, `tools/pinwalk.md` |
| "A/B walk", "better 1 or 2", "what changed since I read it" | Not a stage: compare our own versions, `tools/abwalk.md` |
| "animate the figures", "make the sketch move" | Not a stage: `concept.md`, "Animated stick figures", with `tools/sketchfig.py` |
| "spinoff <slug>", "take this into its own session" | Not a stage: follow `spinoff.md` |
| "resume <slug>", "continue the <slug> concept" | Read `<slug>/HANDOFF.md` and continue from the files, not from memory of a chat |
| no stage given | The first stage whose output doesn't exist yet |

With no stage given, look for evidence files, then the page (`share.html`) with an appendix, then an outline for the reader, then a test log. Start at the first one missing and say which stage that is in one line. Don't stop to ask.

Only **Distill** needs a reader, and it needs a named decision only when the story ends in an ask.

## Before finishing

Say which stage ran, which of its outputs exist, the cold-read verdict for any page you hand over, and the resume commands from `HANDOFF.md`. Name anything missing.
