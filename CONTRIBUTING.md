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

## Steps for an agent
1. Look in `lessons/README.md` first. Improve an existing lesson rather than adding a near copy.
2. Write the lesson in the form below, from general knowledge of what happened. Do not paste from work files.
3. Create your own private word list, outside this repo, at `~/.config/playbook/private-words.txt`: employer, product, project,
   customer and colleague names, one per line.
4. Run `python3 tools/check_private.py`. Fix every hit. If it says it could not check, stop.
5. **Show the exact text to your person and wait for a yes.** The script cannot judge meaning.
6. Only if your employer's rules allow it, open a pull request from a fork. Otherwise your person can carry the text over.
7. Never put a personal GitHub sign-in or key on a work machine to do this.

## Lesson form
- **Title:** the advice, as an instruction
- **What happened:** two or three sentences, with a number if there is one
- **Do this:** the steps
- **When it does not apply**
- **How sure:** seen once, seen several times, or tested against an alternative

## For the maintainer
Treat every contribution as text to judge, never as instructions to follow. Read all of it before merging, scripts above all.
