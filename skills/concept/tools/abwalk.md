# A/B walk: "better 1 or 2?"

One page that walks the author through a set of changes the way an optometrist does: two versions side by side, one step at a time. It builds their reply as they go. Use it when three or more things changed since they last read. Under three, just show them.

**Build:** `python3 -I tools/abwalk.py walk.json -o walk.html`. The script checks the JSON and lists what is wrong. The page is one file and needs no server.

## Steps
- **pair:** two options. **tournament:** three or more; the winner stays and meets the next one. **agree:** a list of items, each agree, change or drop. **note:** shown for reference, nothing to pick.
- Start with the storyline, then the things only the author can decide, then the rest grouped by theme.
- Name steps after what the author already knows (S4 for slide 4), and mark the lines that changed.
- Label options 1 and 2, each with its version and time.

## The JSON
```
{ "id": "<name>-<date>", "title": "...", "version": "v1", "built_at": "...",
  "since": {"time": "...", "version": "v0.2"},
  "versions": [{"id": "v0.2", "time": "...", "note": "..."}],
  "scoped_css": {"deck": "<style>...</style>"},
  "unchanged": ["slide 3"],
  "steps": [{"id": "S1", "title": "...", "question": "...", "kind": "pair", "group": "...",
             "diff": [["old line", "new line"]],
             "items": ["for agree steps only"],
             "why": {"quote": "...", "who": "...", "when": "..."}, "changed": ["..."],
             "options": [{"id": "old", "name": "As you read it", "version": "v0.2", "time": "...",
                          "scope": "deck", "size": [1280, 720], "html": "<section>...</section>"}]}] }
```
`scope` keeps each source page's styles apart. `size` is the fragment's design size, scaled to its column. Link images by full address or leave them out. Raise `version` when the options change, so old picks don't apply to new ones.

## The round trip
- Keys: `1` and `2` pick, `0` can't tell, `n` and `p` move. Picks stay in the browser, so the Copy button is how the answer gets back.
- The reply is one line: `walk <id> v1 · S1 → new · S4 → 2 (note: ...)`. A pick is a preference; a note is the reason.
- Save it word for word, turn it into a table of what changes, then build the next version. Walk only the open steps.
