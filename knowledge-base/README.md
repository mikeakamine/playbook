# A knowledge base that connects things

A searchable list finds what you ask for. A graph also shows what belongs together: a decision, the note that led to
it, and the work that came out of it.

## The method
1. **Leave the sources where they are.** Read notes, decisions, research and backlog items. Never edit them. The
   graph can always be rebuilt.
2. **Make each record a thing** with an id, a title, its text and where it came from.
3. **Keep two kinds of join, and never mix them up.**
   - *Stated:* one record names the other. This is a fact.
   - *Likely:* two records share several uncommon words. This is a guess, so show the shared words and let the reader judge.
4. **Give every join a reason.** A line with no explanation cannot be trusted or corrected.
5. **Ask it four questions.**
   - *Find:* which things mention this?
   - *Near:* what is this joined to, and why?
   - *Path:* how do these two connect?
   - *Bridges:* which items in different projects look like one idea?

## What we learned
- Plain word matching was enough to be useful, with no model and no network. On about 11,700 things it made
  5,200 stated joins and 1,500 likely ones in a few seconds.
- Rare words carry the meaning. Ignore common ones, and words that appear in many of your own records.
- Limit likely joins per thing (three worked), or the graph becomes a hairball.
- One unreadable record must not stop the build. Skip it, count it and say so.
- A guess must never quietly become a stated join when the data is reused.
- Use it before proposing something: look near the idea first, to see what was already decided or tried.

## Privacy
The graph is more sensitive than any one note, because it joins them. Share the method and the script, not the graph.
Keep the output out of version control.

## Try it
`graph.py` is a small version for a folder of Markdown notes. It needs only Python 3.

    python3 graph.py NOTES_FOLDER near "some words"
    python3 graph.py NOTES_FOLDER path "first note" "second note"
    python3 graph.py NOTES_FOLDER bridges

A `[[note-name]]` link makes a stated join. The folder a note sits in counts as its project.
