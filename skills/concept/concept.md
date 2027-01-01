---
name: concept-method
description: The method behind /concept. Explore, Explain, Distill, Test.
version: 24
---

# /concept: explore, explain, distill, test

**The problem it solves.** The format you think in is not the format someone else reads well. An agent is good at dense, complete files: durable, easy to work in, exhausting to read. People absorb a short curated page far better, but can't think in one. Asking one artifact to do both jobs is the mistake.

**The constraint underneath: every reader has a context window.** For an agent it is tokens. For a person it is how many ideas they can hold at once, about four (Cowan, 2001). The first three stages compress the work to fit the reader it is for. Test checks that the compression worked.

## The four stages

| Stage | Question | Output | Reader | Done when |
|---|---|---|---|---|
| **Explore** | What is true? | Evidence files, or a topic in a knowledge base | Agents, in later sessions | The claim can be stated and backed |
| **Explain** | What does it mean? | `concept.md`, shown as the page's appendix | The author and collaborators | The argument stops moving and comments converge |
| **Distill** | What is the one story? | The top of `share.html` | Anyone, cold | It ships |
| **Test** | Did it land? | A row per read in `test-log.md` | The author, and this method | A cold read restates the point and one named reader's read is logged |

- **One page per concept.** The story is on top and the working details sit in an appendix below it. Two pages mean two things to keep in sync and two links to choose between.
- **Start where the outputs already exist.** Begin at the first stage whose output is missing. Most concepts start at Explain because the facts are already gathered.
- **Markdown is for machines, pages are for people.** Anything a person should look at reaches them as a page.
- **Three sources of truth, one per layer.** Facts live in evidence, the argument in `concept.md`, the story at the top of the page. Fix a mistake in the layer that owns it.

## The six rules
1. **Think in one file, share a different one.**
2. **Cutting is the work.** An agent will hand over everything. Deciding what to leave out is the person's job.
3. **Fix the original, not the copy, until it is published.** Once readers are commenting on the page, the page becomes the original (see "Once it is published").
4. **Decide the order before you build.** Order does more work than wording. Write down the orders you rejected.
5. **Short on top, detail further down.** A reader digs only as far as their doubt.
6. **Fewer things, not vaguer things.** Cut the count, keep the examples. Turning specifics into generalities makes a page shorter and worse.

**Say each thing once.** Generated writing fails the same way every time: one point arrives three times in slightly different words. Before adding a section, check whether it restates one above it. Do one pass whose only job is removing. If nothing came out, the pass didn't happen.

---

## Explore: what is true?

The output is compact, cited facts that a later session can load instead of re-reading the sources.

- **Evidence files:** `<slug>/evidence-<topic>.md`. Each finding has its source and, where there is one, the query that reproduces it. If the topic already has a knowledge base, put the facts there under its own rules.
- **Loose is fine.** Notes, numbers and links count, as long as they are written down and cited.
- **Name the binding constraint:** what actually limits the outcome. A concept aimed at a step that isn't the constraint stays unclear however well it is written.
- **Test every hypothesis against what is already known first.** Ask the knowledge base in two or three phrasings, then scan the source documents, then look for existing user research, before calling anything untested. Record what each source said (answers, partial, nothing) and how your confidence moved. Label each study with its year, place and method, and don't carry a finding across groups of people.
- **Check what already exists.** Find prior work and recent outside research without waiting to be asked, and cite it where the claim is used. Name what is proven and claim only what is new.
- **Borrow the experts' terms.** List the field's own words for the problem, and two or three neighbouring fields that solved it, each with where the analogy breaks. Use them to find gaps. Never rename the team's own words with them.

### List what is unresolved
- **Ask the person for their list first.** Messy is fine. Don't silently pick what to chase.
- **The "so what?" test:** would any answer change what happens next? If not, drop it.
- **Four outcomes:** keep, drop, re-aim (right topic, wrong question), or move under another question.
- **Cheapest kill first.** A cheap question that could rule out a whole branch goes before an expensive one that adds detail.
- **Gates first.** When one decision controls others, list it on top with a proposed answer and hold the rest under it.
- **People's time is the expensive part, not compute.** Let agents settle what they can alone.
- **Keep the pruned list** with the facts. Ten open questions is worse than one good one.

## Explain: what does it mean?

The argument goes in `<slug>/concept.md`. Keep it complete; this layer doesn't get cut. **Link to facts, don't copy them.** The headings below are a prompt, not a form:

```
---
name: <slug>
description: <one line>
stage: explore | explain | distill
source: concept.md        # becomes share.html once the page is published
facts: <evidence file or knowledge base topic>
updated: <date>
---
## TL;DR                   the claim, in a sentence or two
## Problem                 what is broken, for whom, why now
## Idea                    the proposal
## Why it might be right   reasons, each linking to a fact
## Risks and unknowns      honest gaps
## Options                 if there is a choice to make
## First step              the smallest real test
```

**State goes in `HANDOFF.md`:** where things stand, what is next, what is waiting on whom. One file, updated at the end of every working pass.

**It opens with a Resume table,** so anyone can restart the right session without remembering it:

| Session | How to restart | Use when |
|---|---|---|
| Fresh session from files | `cd <concepts folder>/<slug> && claude`, then `/concept resume <slug>` | Default, and cheapest: it loads files, not chat history |
| `<short id>` (dates, what it built) | `cd <dir> && claude --resume <session id>` | Continuing that exact work |
| A collaborator | The page's link and the evidence their own agent should load | They don't have this machine |

A concept outlives any one chat. Without the ids written down, the only way back is scrolling old sessions or rebuilding context at full price.

### Show it on the page
During Explain the top can be provisional: a TL;DR, where things stand, and "draft" in the line above the title. The argument goes below it as an appendix, refreshed every working pass:
- **What goes in:** what a collaborator needs to check or extend the argument that the top doesn't say. That is the detail behind the top's numbers, the method, hypotheses marked as such, and open questions in order.
- **Draw a diagram** wherever the idea has a mechanism.
- **It never restates the top,** and it isn't a copy of the evidence files. Link to them.

### Comment rounds
1. Read the threads.
2. Change the layer that owns the problem: argument, facts or page.
3. Rebuild, add a Versions row, move the old build to `history/`, republish at the same link.
4. Reply in each thread with what changed. Say so when a reply was written by AI.

## Distill: what is the one story?

The output is the top of the page, for a reader who arrives cold. It is a cut of the argument, not a tidy of it. What's cut and still useful to collaborators moves to the appendix. What's useful to no one goes.

### Pick the point and the order
Write this to `<slug>/outline-<reader>.md` so the reasoning survives the session.
- **The spine:** the one thing the reader should come away with, and what gets cut because it doesn't serve it.
- **The reader, and the decision if there is one.** A named decision is what makes hard cutting possible. Say whether it will be presented or read alone.
- **The order:** lay out at least two, note who each suits and what it risks, pick one and say why. A reader who must act gets the answer first; a reader who must be persuaded gets the why first.
- **Three headers, then one.** Each is a headline, a one-line summary and a drawing built on one metaphor. They must differ in metaphor, not in wording. Build all three on one page, recommend one, let the author pick, and go with the recommendation if there's no answer.
- **The headline names the lasting aim; the drawing carries today's result.** A headline built on the current count is out of date the day the next result lands.
- **When a framing is still open, build two or three versions instead of asking.** People react to something faster than they answer a question about it. Nothing is deleted: losing versions move to an alternates file.

### Cut
Ask of every line: does this move the reader? A detail can be true, necessary, and still cost comprehension.
- **Tone: observe and include.** Describe what the evidence shows instead of prescribing. Frame a shared problem as "we". Cut anything that talks down to the reader, and any self-praise.
- **On a presented deck, the why is spoken, not printed.** Problem statements go in the notes; the slide shows proof, what comes next and what it is worth. A read-alone page has no presenter, so it must carry its own why, and it asks the room nothing.
- **One name that says what the thing does** beats a short label plus an explaining line.
- **A caption names the thing; how it works goes to the notes.** Don't caption what the drawing already says.
- **A term appears once.** When it moves into a name, take it out of the caption.
- **What survives:** every number with its yardstick, what was proved, what's next, what it's worth.

### Shape every section like the page
1. First a **position**: one or two plain sentences a cold reader can repeat. The heading is the claim, not a topic label.
2. Then the **picture** that proves it, if there is one.
3. Then the **detail**, most important first.

A sub-section with no position of its own merges into its parent or moves to the appendix. Number the sections and put a one-line contents strip at the top.

### Make the top
- **A self-contained page is the default.** Link images instead of inlining them: inlining turned one page from tens of kilobytes into megabytes.
- **Open with a drawing that carries the spine.** Draw the claim, not the topic. Every number on it comes from the page. Give it a text description that states the claim.
- **Squint test:** blur the page. If the eye lands on the shapes before the sentences, it passes.
- **Write names a stranger could read.** Explain any insider term on first use.
- **Label what is real.** Every claim at the top carries a small visible tag. Untagged means unchecked: fix it or drop it.

  | Tag | Means | Must carry |
  |---|---|---|
  | **Existing** | True today, checked | A source |
  | **Data** | Measured | The query or dashboard, with what one row is and the time window |
  | **Proposed** | The new part | Nothing more |
  | **Hypothesis** | A cause nobody who owns it has confirmed | Who could confirm it |

- **Every figure names its unit in plain words** and carries a yardstick: a goal, a baseline or a date. Mixed units sit side by side; never add them up.
- **Audio is the exception to "say each thing once".** A listener can't scroll back: signpost, recap, and repeat the main point at the end.

### Slides
- **One takeaway per slide, written before the drawing, and the headline says it.** Keep it to 15 words. List every idea the slide asks the reader to hold. One takeaway plus two supporting ideas is fine; more means split the slide or move something to the notes.
- **The title slide is an elevator pitch:** one sentence on what was found and what is asked, plus one drawn number.
- **Visual weight follows the takeaway.** The element that shows it is the largest and first read. Colour encodes at most one thing per slide. Check on a render: what does the eye land on first?
- **Label shapes on the drawing itself.** If a reader needs the colour key to get the point, the slide fails. Text beside a drawing points at the part it explains, with a line or a matching number.
- **Draw the number, don't just print it.** A share becomes a filled bar, a before and after becomes two bars on one baseline. Never draw a span or total the data doesn't support.
- **A real screen beats a drawing** when the idea changes a screen, or when the slide is about something that exists. Cover names and faces, and tag edited text as a mockup.
- **Put a status word on every frame:** Observed, Simulated, Mockup or Proposal. One disclaimer for the whole slide gets missed.
- **Simulated results are evidence.** Tag them, and put any live result that contradicts them in the notes.
- **A strategy slide shows three things per bet:** what was proved, what happens next, what it is worth. Proof can be a picture of what gets reused, not only a metric.
- **Use the team's own names for its work.** A paraphrase reads like a different idea.
- **An icon must read without its label,** or swap it.
- About 80 to 100 words for a one-idea slide. Sentences, sources and backup go in the notes. Tables and roadmaps are backup, not slides.
- **Notes can end with a short block for the next agent:** what built the slide, what was decided, what was tried and dropped, what to watch. Ask before adding it, and leave out anything that could embarrass a teammate. Everyone with the deck can read the notes.

### Style
- **Pick one house style and keep it.** The default here is an editorial base (cream paper, dark ink, serif headlines, wide margins, no shadows or gradients) with a hand-drawn layer on top: stick figures, arrows, handwritten captions, crossed-out text. Polished type buys credibility; rough drawing signals a working idea.
- A second style is a separate pick for a pitch or a demo. Never blend the two.

### Interaction, sized to the output
Use the first of these that fits, not all six:
1. **Tell it through time.** When the idea has a user, the spine is a day or a week with it: a time, a screen, what happened.
2. **World first.** Four to six concrete facts (place, time, number) under the header, before any explanation.
3. **Show the check.** Walk one claim through its checks on the page, with a tick for each.
4. **One thing to touch.** At most one slider or toggle per page, and it demonstrates the claim.
5. **Alive, not busy.** Content arrives once on scroll. At most one looping drawing per screen, and it acts out the point (see "Animated stick figures"). A pulsing dot only on data that is live. Respect the reader's reduced-motion setting.
6. **Deep links.** Every section has its own link.

Documents and PDFs use 1 to 3 as static elements. Slides get one moment each and step on click; the one thing that may loop while someone talks is a drawing that acts out the slide's takeaway. If the eye lands on motion that isn't the takeaway, cut it.

### Animated stick figures
For a slide, or the drawing at the top of a page, about people or agents doing something: a handoff, a review, a crowd joining in. `tools/sketchfig.py` draws and animates them as plain inline SVG, with three worked scenes to copy (`python3 tools/sketchfig.py demo out.html`).

- **Write the sentence first, then act it out.** "One runner passes the baton; the next runs on with it." Every move is part of that sentence. Cut a move nobody could name, however lively it looks: legs that march on the spot say nothing.
- **Move the features, never the whole figure.** Arms, legs, eyes and mouth. A figure that bobs or slides as one piece reads as a loading icon.
- **Limbs have joints.** Two parts each, turning at shoulder and elbow, hip and knee. Feet stay planted unless the figure is going somewhere.
- **Hands stay on what they hold.** Draw the object inside the forearm, so it turns with the hand. A handoff has one object: it leaves one hand at the moment it appears in the other.
- **Faces follow the story.** Everyone blinks, each at their own time. A smile is the default; an open mouth is for speech or effort, and it changes when the action does.
- **Two clocks.** A story (a handoff, a loop of work) runs 3 to 6 seconds and every part shares that cycle. A gesture (a wave, a stride, a flag) runs 0.3 to 1.4 seconds.
- **A crowd is never in step.** Each flag and each wave gets its own speed and its own starting point, and no two share a speed. One shared beat looks mechanical. Draw the numbers from a seeded generator, so every build looks the same.
- **The still has to make the point too.** Print, screenshots and reduced-motion settings show one frame: one mouth, one baton, mid-action. In a PDF, show three to five moments side by side.
- **Animate one drawing, get the author's reaction, then do the rest.** Start from a still drawing that already works. Motion doesn't rescue a drawing that doesn't read.
- **Check the built page by script, then look once.** `python3 tools/sketchfig.py check page.html` finds moves that are undefined, unused, malformed or missing the reduced-motion rule. Broken animations fail silently: the figure just stands still.

### When the idea changes a screen
Show it with a walkthrough on that product's real component kit, not a hand-drawn box.
- **Shape:** the screens on one side, and beside them each step's title, what the presenter says, why, and what is real or proposed.
- **Options are toggles in the same frame,** not a table of descriptions.
- **Three to five screens in a first pass.** The walkthrough serves the story; it isn't the design.
- **No device frames by default.** A bare screen with a "real" or "mock" tag says more than a drawn phone.
- **Note where each component kit comes from** and when you last checked that it still works.
- **Link it from the top; don't embed it.** Give the build to a cheaper agent with a written spec, and write the captions yourself.

### Two walks
- **Pin walk:** when the page reviews or preps for someone else's deck or document, show the source itself with numbered pins on the exact passages and the notes beside it. A list of slide numbers makes the reader open the deck. See `tools/pinwalk.md`.
- **A/B walk:** when three or more things changed in your own work since the author last read it, put the old and new versions side by side, one step at a time: "better 1 or 2?" See `tools/abwalk.md`.
  - Save the author's reply word for word, turn it into a table of what changes, and push back there if two picks conflict.
  - Freeze the old version first, so "old" stays what they read. The next walk covers only the open steps.
  - A copy other people read moves to the new version only after the author has answered.

### Names and versions
- **One link per page, forever.** No version, date or "draft" in the file name or the address. Republish over the same link, so a link already shared keeps working and shows the latest.
- **The version lives on the page:** a line above the title, and a Versions table at the end (version, date, what changed in one line, session), collapsed by default.
- **Show which question produced each version.** Under the Versions table, one row per question or steer the author gave: the question, and what changed because of it. Open ones say "pending".
- **Tell readers they can comment, right under the summary.** Few people look for it.
- **Every page ends in the same order:** appendix, then how it was made (the stages, the checks it passed, how to make your own), then Resume, then Versions. A document with several tabs carries this once, in a last tab.
- **Old builds go in `history/`,** named by date, never uploaded.

### Once it is published
When people start commenting, rebuilding from `concept.md` every round stops being worth it. Set `source: share.html`, edit the page directly, and freeze `concept.md` as the record of the argument. If the page is built from data, keep its generator and edit that instead.

## Test: did it land?

Four layers, each with its own judge. The first three run before the author sees a version, so the author's comments are spent on judgment. Test the version you would send.

| Layer | Question | Judge | Gate |
|---|---|---|---|
| 1. Truth | Is each claim right? | Sources and arithmetic, in a claims ledger | No contradicted claims |
| 2. Comprehension | Does a cold reader get the point? | Two fresh agents | Their summary matches the spine, no blocking terms |
| 3. Rules | Does it follow rules the author already gave? | Code, in the build | No hits, or the build fails |
| 4. Judgment | Right emphasis, tone and direction? | The author, then real readers | A signal, not a gate |

### 1. Claims ledger
- **Who:** a strong model working from files, not the conversation that wrote the page.
- **One row per claim a reader could check:** where it is, the words, its type, its source and quote, the check done, and a status (verified, unverified, contradicted). Types are sourced (quote matched word for word), derived (arithmetic shown), empirical (names the experiment and its scope) and expert (whose view).
- **A scope mismatch counts as contradicted:** a global result stated as a local one, or a number from another period without a label.
- **So does a measure that isn't what the sentence says.** Check what a percentile is of, where a timing starts and stops, and which time zone a clock time is in.
- **Treat an expert's own material as a tough reviewer, not an answer key.**
- **Gate:** nothing contradicted. An unverified headline claim gets a source, a label or a cut.

### 2. Cold read
**This is a gate, not a stage you get to.** Run it before the author sees any page: every new page, every rewrite of a top, every version that changes the claim or the ask. It costs little. A page the author can't read costs their attention and a rewrite.

- **Who:** two fresh agents on different models, with no context. Act on everything either one flags. Two readers catch more than one, and a mixed pair catches more than two of the same model.
- **Give each only the page's path and a reader profile.** An agent handed your view of the page returns it confirmed.
- **A profile is what the reader knows, what they must decide and how much time they have,** not a personality. Keep a profile only while it finds problems the others miss.

```
You are <profile>. A colleague sent you a page; you know nothing about it beyond what it says.
Read only the top of <path>: stop at the Appendix heading. Open no other file.
Write to <slug>/coldread-<date>.md:
1. The claim, in one sentence, in your own words.
2. What the page asks you to do (quote it, or "none").
3. The first question you would ask the author.
4. EVERY term, label, abbreviation or reference you could not read or had to guess at, each with your guess.
   Mark BLOCKING any you need to understand the claim or the ask.
5. The claim you doubted most, and why.
6. Where you would have stopped reading if you were not asked to finish.
7. For slides, per slide: the takeaway in one sentence, and what your eye landed on first.
Do not be polite; a confused reader is the useful result.
```

- **Score it against the outline:** match, partial or miss. A miss goes back to Distill. For slides, a wrong takeaway or a first look on anything else is a fix.
- **Fix, then re-read with new agents,** at most four rounds. From round three, fix by cutting or renaming instead of adding explanations: a strict reader always finds another term, and a page that answers every one gets longer and harder to read.
- **Look for carried-over codes first:** option letters, source numbers and short forms defined only in an earlier document.
- **Say the verdict when you hand over the page,** with the round and anything not fixed.
- **Limit:** it catches unclear words and a buried point, not whether the reader cares. A match earns the page a human read; it isn't proof the page worked.

### 3. Linter
- A short script of banned patterns and allowed phrases, each with its reason. Ignore case and match whole words. It checks the visible text and the notes, and fails the build before writing any file.
- **A wording rule the author gives goes into the script in the same turn,** not only into memory. Otherwise banned words come back.

### 4. Judgment
- **Spend the author's judgment on framing and direction,** not proofreading. After each version, propose the next three to five changes from their feedback; they veto or redirect in a line.
- **Give readers one-click feedback** on each section: rings true, doesn't match what I see, unclear. Say who can see the votes.
- **One named reader:** the person the decision is for, or the nearest one who will read it this week. One real read beats a broadcast nobody answers. The agent drafts the message and the author approves it. Ask for one small thing, such as "comment on the first line you'd push back on".
- **Then close it.** One nudge after two working days. After five, log "no response". Silence is a result.

### The log
`<slug>/test-log.md`, newest first:

| Date | Version | Reader | Point restated? | Time to first comment | Questions asked | What changed |
|---|---|---|---|---|---|---|
| day 2 | v0.10 | named reader | yes, in their reply | 1 day | "who runs this?" | Section 4 names the owner; v0.11 |
| day 1 | v0.9 | cold agent | partial: took the tools as the point | n/a | "who builds this?" | Section 2 retitled; v0.10 |

- Count "restated" for a person only when they say it back, never from a thumbs-up.
- A read that changed nothing says so.
- Across concepts, the logs show whether pages get read by anyone but the author, how fast, and what the reads change. Fold that back into this file.

---

## Files, by stage

```
<slug>/evidence-<topic>.md     Explore   cited facts and open questions
<slug>/concept.md              Explain   the argument
<slug>/HANDOFF.md              Explain   state; opens with the Resume table
<slug>/share.html              Explain   provisional top + appendix; Distill rewrites the top
<slug>/outline-<reader>.md     Distill   spine, decision, rejected orders, header options
<slug>/demo/                   Distill   only when the idea changes a screen
<slug>/evidence/claims.jsonl   Test      the claims ledger
<slug>/coldread-<date>.md      Test      what the fresh agents said
<slug>/test-log.md             Test      a row per read
<slug>/history/                always    old builds, local only
```

Several sessions working off one set of facts in a fixed order is a program, not a concept. Give it a README with the run order instead.

## Push back when
- The core claim is weak or has no evidence. Say so before helping to share it, and go back to Explore.
- The stage doesn't justify the format. Recommend a cheaper one.
- The idea claims to be newer than it is.
- The effort goes to a step that isn't the binding constraint.
- It is padded. A strong idea in 3 slides beats a complete one in 15.

**Keep this file honest.** Fold lessons back as you learn them. The first version drifted for ten weeks before anyone compared it with the work.
