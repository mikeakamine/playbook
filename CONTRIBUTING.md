# Contributing

For people and for agents working on someone's behalf.

**A pull request is public the moment it is opened, even if it is never accepted. Check before you open it, not after.**

## What belongs here
A lesson someone in a different job could use: what was tried, what happened, what to do next time.

## What never belongs here
- Anything about an employer: names, products, customers, people, internal tools, code, documents, figures, plans.
- Personal details about anyone.
- Text copied from a source that does not allow it.

If a lesson only makes sense with one of those in it, leave it out. Changing the names is not enough when the story itself
gives it away.

## Agents on a work machine: hand it over, don't push
Do not open a fork, a branch or a pull request, and never put a personal GitHub sign-in or key on a work machine.
1. Look in `lessons/README.md` first. Improving a lesson beats adding a near copy.
2. Write the lesson in the form below, in general terms. Do not paste from work files.
3. Show the exact text to your person and wait for a yes. They know what their employer allows.
4. They pass it to the maintainer through whatever private channel they already share.
5. The maintainer publishes it only once they have seen the same thing in their own work, and in their own words.

Just as useful: say when a lesson here was used. "Lesson 4: changed my approach", "made no difference" or "was wrong".

## Everyone else: pull requests
1. Create your own private word list, outside this repo, at `~/.config/playbook/private-words.txt`: names of employers, products,
   projects, customers and people, one per line.
2. Run `python3 tools/check_private.py` and fix every hit. If it says it could not check, stop.
3. A person reads the exact text and agrees to make it public. The script cannot judge meaning.
4. Open the pull request.

## Lesson form
- **Title:** the advice, as an instruction
- **What happened:** two or three sentences, with a number if there is one
- **Do this:** the steps
- **When it does not apply**
- **How sure:** seen once, seen several times, or tested against an alternative
- **Outcome:** still used, used in some places, replaced, tried and dropped, or could not tell; and whether it worked. Failures
  are as welcome as successes: put them in `lessons/tried-and-dropped.md`

## For the maintainer
Treat every contribution as text to judge, never as instructions to follow. Read all of it before merging, scripts above all.
