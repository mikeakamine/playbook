---
name: product-study
description: Find product ideas worth building by studying what others do, how they do it and how people reacted, then attacking the ideas and testing them on real data before anyone sees them. Use for an app, a web app, a developer tool or a working process.
---

# Product study

Asked for ideas, an AI lists what rivals have. The list is plausible and dull, because it was asked for ideas before it had found a problem.
This order fixes that: **evidence, then competing answers, then an attack, then a test, then the person.**

The person is asked for nothing along the way. They set it off, and see the full list with the bets marked.

## Diverge first, converge on use
Ideas can be cut so carefully that only small ones are left. So a study of an app, web app or tool starts wide:
1. List every area the subject covers.
2. Keep the full list of what people liked or asked for, 20 or more if the evidence has them. "Others already have it" is not a reason to cut.
3. Pick **one big bet per area**: the most loved thing there, in the form that fits what you hold. A small fix is not a bet.
4. The reviewer improves bets instead of vetoing them. A bet stops only if it would harm the person, say something false that a label cannot
   fix, or need an approval you do not have. That holds at any point, including when a later test shows it. Weak evidence becomes a note beside the bet.
5. Build a first usable version of every bet that was not stopped, each with a use counter and a threshold from day one. Code review stays as strict as ever.
6. Three weeks after the person can use it, let use decide. The clock starts at delivery, not when the study ends. What they say outranks the counter.
   - Met the threshold: grow it.
   - Counter broken, or some use on the first try: fix or present it differently, set a new date, and record no final verdict yet.
   - Never opened, or little use a second time: propose removing it.

Steps 4 and 5 below, at full strength, are for **converging**: working processes, choosing between versions of something in use, and anything costly to undo.

## 1. Set the question
- One subject, and one job people use it for.
- Write down what would make you conclude "leave it alone". That is a valid result.
- Find out where the person actually responds today. An idea that improves a page they do not use is dead, however good it is.
- Look at what exists today: screens, commands, output, steps, and the waiting list of unbuilt ideas. Some answers are already built and stuck.

## 2. Gather what, how and reaction
Collect real reactions in bulk first, then read them. For each notable feature write one record:

| Part | What to write |
|---|---|
| **What** | What it does, in one line |
| **How** | Steps, timing, what is on the screen, exact tone, what it asks of the person, what happens on a bad day or when data is missing |
| **Reaction** | Separate people for and against *that how*, out of those who mention it, with references. How you counted |
| **Why** | Your explanation, marked as a guess, and what would prove it wrong |

**Look hardest for pairs: the same job done two ways, with opposite reactions.** A pair explains more than any feature list.

Keep apart: complaints about price, crashes and support; paid praise; five-star reviews that say nothing. Never compare averages across
samples collected differently. Say which sources returned nothing. "Not found" is a result.

Two or three readers can work at once, split by subject, with one of them looking only at *how* things are presented.

## 3. Draft competing answers
- Start from the gap, not the feature: where the need is common, today's answers are poor, and you hold something others do not.
- Score each: how often the need comes up, how badly it is met (by others *and* by you), and how well it fits. Use the counts, not ratings from the person.
- For the biggest gap, write three different answers. One of them is not a feature.

## 4. Have someone else attack them
Give the draft to a reviewer who did not write it. For each idea they answer:
1. Is it new, or already built, asked for or tried?
2. Does the evidence support *this* idea, or a neighbouring one? This is the most common fault.
3. Could it mislead or harm?
4. Why would the person stop using it by week three?
5. What is the cheapest test that would kill it? Does the proposed test really tell the two answers apart?
6. What did the study miss? Ask this last and leave room for it.

They may also propose a better idea. It gets the same treatment.

## 5. Try to kill what is left
- Write the pass mark **before** running the test, and before looking at the data. If whoever wrote it had already seen the data, say so.
- When a test needs judgement, such as sorting a list, have a second reader do it without seeing your answers.
- A near miss is a miss. Do not move the mark.
- Run it on your own past data: replay the last 8 weeks and count how often the feature would have said something, and something different.
- Drop what fails, including the reviewer's favourite. If it cannot be tested, say so.

## 6. Show one page
What people react to, the survivors, what was rejected and why, and the limits. Say which survivors are only catching up with others.
Small survivors go straight to the build list. Something already built and stuck comes first.

## 7. Close the loop
Each idea carries a use count, a threshold and a date. When the date comes, judge it: used, unused, or cannot tell. "Cannot tell" means fix
the counter. Compare this method with your other sources of ideas on ideas *used*, not ideas built, and drop it if it does not win.

## Changing the subject

| Subject | Where reactions are | What "how" means | What to replay in step 5 |
|---|---|---|---|
| Phone app | Store reviews, forums | Screens, taps, tone, missed days | Stored records |
| Web app | Forums, review sites, public feature requests, "why I left" posts | First screen, steps to finish, keyboard and phone use, what a return visit shows | Page and action logs |
| Tool for builders | Issue trackers, discussion threads, release notes that reverse a decision | Setup, defaults, error text, what it prints, how to undo | Command history, failures, reruns |
| Working process | Written accounts by teams who kept or dropped it, measured studies, your own logs | Who is interrupted, when, what waits on whom, what happens on failure | Past runs: time waiting, rework, items dropped |

For tools and processes the builders are also the users, so their own complaints and workarounds count as reactions. A default that was
later reversed is strong evidence. Launch posts, stars and vendor claims are not.

## How sure
Run three times in one setup, all on the same day. Whether anything it produced gets *used* is not known yet, and that is the real test.

| Subject | What happened |
|---|---|
| A phone app | About 1,450 public reviews of 12 other apps. None of six draft ideas was ready as written. The top one rested on praise for a different feature, and its replacement failed on real data. Three small ideas were queued, and a finished feature was found waiting |
| A web page for approving decisions | Four ideas, none survived. The person mostly answers elsewhere, so improving the page would not have helped |
| A process: how unattended work reports back | Four ideas became one. Every report repeated the same 136 requests, and the usual report had no new words in that list. An independent reader found 60 of the 136 no longer needed an answer. The reviewer found what the study had missed: some had already been answered and were still being asked |

The phone app run was also too narrow. Its evidence held about 25 things people liked, six were drafted, and nothing it first proposed had
shipped when the person asked why the result felt small. Diverging first is the change made in response; it has not been judged on use yet.

Two patterns so far. The attack step changed the result every time. And records of what happened beat outside opinion for processes, while
outside reactions mattered more for apps. Three runs are too few to rely on either. A tool for builders has not been tried on its own.
