#!/usr/bin/env python3
"""Connect a folder of Markdown notes. Reads only; writes nothing; no network.

  graph.py NOTES find WORDS       notes holding every word
  graph.py NOTES near NOTE        what a note is joined to, and why
  graph.py NOTES path NOTE NOTE   the shortest chain between two notes
  graph.py NOTES bridges          likely joins between notes in different folders

NOTE is a file name without .md, or words from it. Two kinds of join:
  stated   one note links to the other with [[name]]
  likely   both use several uncommon words (shown as the reason)
"""
import collections, itertools, math, pathlib, re, sys

WORD = re.compile(r"[a-z][a-z0-9]{3,}")
LINK = re.compile(r"\[\[([^\]|#]+)")
MIN_SHARED = 3      # uncommon words two notes must share
PER_NOTE = 3        # likely joins kept per note


def load(folder):
    root, notes, skipped = pathlib.Path(folder), {}, 0
    for p in sorted(root.rglob("*.md")):
        try:
            body = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            skipped += 1
            continue
        notes[str(p.relative_to(root).with_suffix(""))] = body
    if skipped:
        print(f"skipped {skipped} unreadable note(s)", file=sys.stderr)
    return notes


def build(notes):
    """{(a, b): (kind, reason)} with a < b."""
    joins, by_name = {}, collections.defaultdict(list)
    for n in notes:
        by_name[n.split("/")[-1].lower()].append(n)
    for a, body in notes.items():
        for name in LINK.findall(body):
            name = name.strip()
            targets = [name] if name in notes else by_name[name.split("/")[-1].lower()]
            if len(targets) == 1 and targets[0] != a:      # an ambiguous name is not a fact
                joins[tuple(sorted((a, targets[0])))] = ("stated", f"{a} links to {targets[0]}")

    words = {n: set(WORD.findall((n + " " + body).lower())) for n, body in notes.items()}
    holders = collections.defaultdict(list)
    for n, ws in words.items():
        for w in ws:
            holders[w].append(n)
    limit = max(2, len(notes) // 20)                        # a word in more notes than this is common
    shared = collections.defaultdict(list)
    for w, ns in holders.items():
        if 2 <= len(ns) <= limit:
            for pair in itertools.combinations(sorted(ns), 2):
                shared[pair].append(w)
    rarity = {w: math.log(len(notes) / len(ns)) for w, ns in holders.items()}
    ranked = sorted(((sum(rarity[w] for w in ws), pair, ws) for pair, ws in shared.items() if len(ws) >= MIN_SHARED),
                    key=lambda x: (-x[0], x[1]))
    kept = collections.Counter()
    for _, (a, b), ws in ranked:
        if (a, b) not in joins and kept[a] < PER_NOTE and kept[b] < PER_NOTE:
            top = sorted(ws, key=lambda w: (-rarity[w], w))[:5]
            joins[(a, b)] = ("likely", "both mention " + ", ".join(top))
            kept[a] += 1
            kept[b] += 1
    return joins


def find(notes, query):
    ws = query.lower().split()
    hits = [n for n, body in notes.items() if all(w in (n + " " + body).lower() for w in ws)]
    return sorted(hits, key=lambda n: (-sum(w in n.lower() for w in ws), n))


def pick(notes, query):
    exact = [n for n in notes if query.lower() in (n.lower(), n.split("/")[-1].lower())]
    hits = exact or find(notes, query)
    if not hits:
        sys.exit(f"no note matches: {query}")
    return hits[0]


def neighbours(joins):
    out = collections.defaultdict(list)
    for (a, b), (kind, why) in sorted(joins.items()):
        out[a].append((b, kind, why))
        out[b].append((a, kind, why))
    return out


def path(joins, a, b):
    near, came, queue = neighbours(joins), {a: None}, collections.deque([a])
    while queue and b not in came:
        n = queue.popleft()
        for m, kind, why in near[n]:
            if m not in came:
                came[m] = (n, kind, why)
                queue.append(m)
    if b not in came:
        return None
    steps = []
    while came[b]:
        n, kind, why = came[b]
        steps.append((n, b, kind, why))
        b = n
    return steps[::-1]


def main(argv):
    need = {"find": 1, "near": 1, "path": 2, "bridges": 0}
    if len(argv) < 2 or argv[1] not in need or len(argv) - 2 < need[argv[1]]:
        sys.exit(__doc__)
    folder, command, rest = argv[0], argv[1], argv[2:]
    if not pathlib.Path(folder).is_dir():
        sys.exit(f"not a folder: {folder}")
    notes = load(folder)
    if command == "find":
        print("\n".join(find(notes, " ".join(rest))[:20]) or "nothing found")
        return
    joins = build(notes)
    if command == "near":
        n = pick(notes, " ".join(rest))
        print(n)
        for m, kind, why in neighbours(joins)[n] or [("nothing yet", "-", "")]:
            print(f"  [{kind}] {m}  {why}")
    elif command == "path":
        a, b = pick(notes, rest[0]), pick(notes, rest[1])
        steps = path(joins, a, b)
        print(f"no chain from {a} to {b}" if steps is None else f"{a} -> {b}")
        for x, y, kind, why in steps or []:
            print(f"  {x} -> {y}  [{kind}] {why}")
    else:
        rows = [(a, b, why) for (a, b), (kind, why) in joins.items() if kind == "likely" and a.split("/")[0] != b.split("/")[0]]
        print("\n".join(f"{a} <-> {b}  {why}" for a, b, why in rows[:20]) or "no bridges found")


if __name__ == "__main__":
    main(sys.argv[1:])
