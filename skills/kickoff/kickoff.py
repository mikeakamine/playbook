#!/usr/bin/env python3
"""Helper for the /kickoff skill. Keeps the files and refuses to go on when a rule is broken.
No model call, no network, standard library only.
KICKOFF_HOME is the briefs folder (default ~/.kickoff)."""
import argparse
import contextlib
import datetime
import fcntl
import glob
import json
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "brief.template.md")
FILES = ("words.md", "said.json", "brief.md", "state.json")
MAX_SCREEN_WORDS = 450
MAX_ROW_WORDS = 45          # "runs well past 35 words"
MAX_CONTEXT = 200_000
RUN_ITSELF = {"", "run", "the run", "self", "me", "this run", "the run itself"}
STANDING_ORDERS = (
    "Look up what you can before asking me. Split this into jobs that don't need each other's answers and "
    "start them together, each in its own folder. When one piece is done, start the next. If something can be "
    "undone, do it and tell me how to undo it. Ask first only before anything reaches people, goes live for "
    "others, or can't be undone. Have a fresh agent check the result against words.md and the result lines. "
    "Before you stop, reread your last message: if it says you'll do something that can be undone, do it now.")


class Refuse(Exception):
    pass


# ---------- paths and files

def list_dir():
    return os.path.abspath(os.path.expanduser(os.environ.get("KICKOFF_HOME") or "~/.kickoff"))


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def write(path, data, new=False):
    """Atomic write. With new=True it fails instead of replacing an existing file."""
    if isinstance(data, str):
        data = data.encode("utf-8")
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".kickoff-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        if new:
            os.link(tmp, path)
        else:
            os.replace(tmp, path)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)


@contextlib.contextmanager
def locked(folder):
    fd = os.open(folder, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)


def json_lines(path):
    """Every readable object in a JSON-lines file; bad lines are skipped."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    d = json.loads(line)
                except (ValueError, RecursionError):
                    continue
                if isinstance(d, dict):
                    yield d
    except OSError:
        return


def brief_folder(arg):
    folder = os.path.abspath(os.path.expanduser(arg))
    missing = [n for n in FILES if not os.path.isfile(os.path.join(folder, n))]
    if missing:
        raise Refuse(f"no brief in {folder} (missing {', '.join(missing)})")
    return folder


def load(folder, name):
    try:
        return json.loads(read(os.path.join(folder, name)))
    except ValueError as e:
        raise Refuse(f"{name} is not readable JSON: {e}")


def save_state(folder, state):
    write(os.path.join(folder, "state.json"), json.dumps(state, indent=1, ensure_ascii=False) + "\n")


def add_session(state):
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID")
    if sid and sid not in state["sessions"]:
        state["sessions"].append(sid)


# ---------- the user's words

ABBREV = re.compile(r"(?:\b(?:e\.g|i\.e|etc|vs|Mr|Mrs|Ms|Dr|St)\.|^\d{1,2}\.)$", re.I)


def sentences(text):
    out = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*•]|\d{1,2}[.)])\s+", "", line).strip()
        if not line:
            continue
        held = ""
        for part in re.split(r"(?<=[.!?…])\s+|(?<=[.!?][\"')\]”])\s+", line):
            held = f"{held} {part}" if held else part
            if not ABBREV.search(held):
                out.append(held)
                held = ""
        if held:
            out.append(held)
    return [s for s in out if s.strip()]


# ---------- reading the brief

def sections(text):
    title, out, cur = "", {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip().lower()
            out[cur] = []
        elif line.startswith("# ") and cur is None:
            title = line[2:].strip()
        elif cur is not None:
            out[cur].append(line)
    return title, out


def bullets(lines):
    """Each "- " line with its wrapped lines, plus any loose text before the first one."""
    rows, loose = [], []
    for line in lines:
        if line.startswith("- "):
            rows.append(line[2:].strip())
        elif line.strip():
            if rows:
                rows[-1] += " " + line.strip()
            else:
                loose.append(line.strip())
    return rows, loose


def parts(row):
    return [p.strip() for p in row.split(" · ")]


def field(row, label):
    for p in parts(row):
        if p.lower().startswith(label.lower()):
            return p[len(label):].strip()
    return ""


def parse(text, said):
    title, sec = sections(text)
    b = {"title": title, "sections": sec, "faults": []}
    words = {s["id"]: s["text"] for s in said}

    b["said"] = []
    for row in bullets(sec.get("you said", []))[0]:
        m = re.match(r"(S\d+(?:\s*,\s*S\d+)*)\s+(.*)$", row)
        if not m:
            continue
        ids, rest = re.findall(r"S\d+", m.group(1)), m.group(2)
        # Cut their quoted words off, so that nothing inside them is read as a destination or a blank.
        cut = True
        while cut:
            cut = False
            for i in ids:
                quote = f'"{words.get(i, "")}"'
                if i in words and rest.rstrip().endswith(quote):
                    rest, cut = rest.rstrip()[:-len(quote)], True
        rest = re.sub(r'\s{2,}".*"\s*$', "", rest)
        kind, arrow, dest = rest.partition("→")
        b["said"].append({"ids": ids, "kind": kind.strip(), "dest": dest.strip() if arrow else ""})

    b["results"] = []
    for row in bullets(sec.get("result", []))[0]:
        m = re.match(r"(R\d+)\b\s*(.*)$", row)
        if m:
            what, _, check = m.group(2).partition("· check:")
            b["results"].append({"id": m.group(1), "text": what.strip(), "check": check.strip()})
        else:
            b["faults"].append(f"a Result line has no R number: {row}")

    b["lean"] = bullets(sec.get("lean", []))[0]

    q = " · ".join(bullets(sec.get("the question", []))[0])
    b["question"] = {k: field(q, k + ":") for k in ("Answers", "Bigger", "Right one")}

    b["filled"] = []
    for row in bullets(sec.get("filled in", []))[0]:
        m = re.match(r"(G\d+)\b\s*(.*)$", row)
        if not m:
            b["faults"].append(f"a Filled in row has no G number: {row}")
            continue
        g = {"id": m.group(1), "row": row, "text": m.group(2), "guess": "", "found": ""}
        ps = parts(m.group(2))
        for n, p in enumerate(ps):
            hit = re.match(r"(?:guess, because\s+(.+)|found:\s*(.+))$", p, re.I)
            if n and hit:
                g["guess"], g["found"] = (hit.group(1) or "").strip(), (hit.group(2) or "").strip()
                g["text"] = " · ".join(ps[:n])
        b["filled"].append(g)

    b["choices"] = []
    choice = sample = None
    for line in sec.get("better 1 or 2?", []):
        if line.startswith("- "):
            row = line[2:].strip()
            sample = None
            if re.match(r"none\b", row, re.I):
                choice = None
                continue
            m = re.match(r"(C\d+)\b\s*(.*)$", row)
            ps = parts(m.group(2) if m else row)
            d = re.match(r"if you say nothing:\s*([12])\.?$", ps[-1], re.I)
            choice = {"id": m.group(1) if m else "C?", "q": " · ".join(ps[:-1] if d else ps),
                      "default": d.group(1) if d else "", "samples": {}}
            b["choices"].append(choice)
        elif choice:
            m = re.match(r"\s+([12]) ·\s*(.*)$", line)
            if m:
                sample = m.group(1)
                choice["samples"][sample] = m.group(2).rstrip()
            elif sample and line.strip():
                choice["samples"][sample] += "\n" + line.rstrip()

    rows, loose = bullets(sec.get("first look", []))
    b["first"], b["no_first"] = [], None
    for row in loose + rows:
        m = re.match(r"none\b[,:]?\s*(?:because\b\s*(.*))?$", row, re.I)
        if m:
            b["no_first"] = (m.group(1) or "").strip()
            continue
        m = re.match(r"(F\d+)\b\s*(.*)$", row)
        if m:
            body = m.group(2)
            b["first"].append({"id": m.group(1), "piece": parts(body)[0], "one": field(body, "1:"),
                               "two": field(body, "2:"), "before": field(body, "ready before:")})

    b["limits"] = bullets(sec.get("limits", []))[0]
    b["may_change"] = []
    for row in b["limits"]:
        if row.lower().startswith("may change:"):
            b["may_change"] += [p.strip().strip("`") for p in row[len("may change:"):].split(";") if p.strip()]

    b["jobs"] = []
    for row in bullets(sec.get("jobs", []))[0]:
        m = re.match(r"(J\d+)\b\s*(.*)$", row)
        if not m:
            b["faults"].append(f"a Jobs row has no J number: {row}")
            continue
        after, serves = [], []
        for p in parts(m.group(2)):
            if re.match(r"after J\d+", p):
                after += re.findall(r"J\d+", p)
            elif re.match(r"for R\d+", p):
                serves += re.findall(r"R\d+", p)
        b["jobs"].append({"id": m.group(1), "after": after, "for": serves})
    return b


# ---------- check

def filled_in(value):
    return bool(value and value.strip(" .…"))


def faults_in(text, said):
    b = parse(text, said)
    f = list(b["faults"])
    rids = [r["id"] for r in b["results"]]

    placed = set()
    for row in b["said"]:
        name, dest = ", ".join(row["ids"]), row["dest"]
        aside = re.match(r"(?:no work|left out)\b(.*)$", dest, re.I)
        if aside:
            reason = re.match(r",?\s*because\s+(.*)$", aside.group(1), re.I)
            ok = bool(reason and filled_in(reason.group(1)))
        else:
            ok = bool(re.search(r"\b(?:[RGJ]\d+|lean|limits?)\b", dest))
            for r in re.findall(r"\bR\d+\b", dest):
                if r not in rids:
                    f.append(f"{name} is placed on {r}, a result line that doesn't exist")
        if ok and row["kind"]:
            placed.update(row["ids"])
    for s in said:
        if s["id"] not in placed:
            f.append(f'{s["id"]} isn\'t placed (needs a kind, → and a place): "{s["text"]}"')

    if not rids:
        f.append("no result line")
    for r in sorted({r for r in rids if rids.count(r) > 1}):
        f.append(f"{r} is used for two result lines")
    served = {r for j in b["jobs"] for r in j["for"]}
    for r in b["results"]:
        if not filled_in(r["text"]):
            f.append(f'{r["id"]} says nothing')
        if not filled_in(r["check"]):
            f.append(f'{r["id"]} has no way to check it (· check: …)')
        if r["id"] not in served:
            f.append(f'no job serves {r["id"]} (· for {r["id"]})')

    for key, value in b["question"].items():
        if not filled_in(value):
            f.append(f"The question: {key} is blank")

    who = [g for g in b["filled"] if g["text"].replace("’", "'").lower().startswith("who it's for")]
    if not who:
        f.append("no row for who it's for")
    for g in who:
        if not filled_in(g["text"][len("who it's for"):].lstrip(" :")):
            f.append(f'{g["id"]}: the row for who it\'s for is empty')
    for g in b["filled"]:
        if not (filled_in(g["guess"]) or filled_in(g["found"])):
            f.append(f'{g["id"]} says neither "guess, because …" nor "found: …"')
        n = len(g["row"].split()) - 1
        if n > MAX_ROW_WORDS:
            f.append(f'{g["id"]} is {n} words, well past 35')
    if len(b["filled"]) > 5:
        f.append(f'{len(b["filled"])} filled-in rows; five at most')

    if len(b["choices"]) > 2:
        f.append(f'{len(b["choices"])} choices; two at most')
    for c in b["choices"]:
        if not c["default"]:
            f.append(f'{c["id"]} has no default (· if you say nothing: 1)')
        if not all(filled_in(c["samples"].get(n, "")) for n in "12"):
            f.append(f'{c["id"]} needs two samples, "1 ·" and "2 ·"')

    if len(b["first"]) > 1:
        f.append("more than one first look")
    if b["first"] and b["no_first"] is not None:
        f.append("a first look and also a reason for skipping it")
    if not b["first"] and not filled_in(b["no_first"]):
        f.append("no first look and no reason for skipping it (none, because …)")
    for x in b["first"]:
        if not all(filled_in(x[k]) for k in ("piece", "one", "two", "before")):
            f.append(f'{x["id"]} needs the piece, "1:", "2:" and "ready before:"')

    jids = [j["id"] for j in b["jobs"]]
    if not jids:
        f.append("no jobs")
    for j in b["jobs"]:
        for a in j["after"]:
            if a not in jids or a == j["id"]:
                f.append(f'{j["id"]} waits for {a}, which doesn\'t exist')

    # A job can start once everything it waits for has. Missing and self waits are reported above.
    waits = {j["id"]: {a for a in j["after"] if a in jids and a != j["id"]} for j in b["jobs"]}
    while ready := [i for i, w in waits.items() if not w & waits.keys()]:
        for i in ready:
            del waits[i]
    if waits:
        f.append(f'jobs wait on each other, so they can never start: {", ".join(waits)}')

    if not any(os.path.isabs(p) for p in b["may_change"]):
        f.append('no absolute folder under "May change"')
    for p in b["may_change"]:
        if not os.path.isabs(p) and not p.startswith("<"):
            f.append(f'"May change" folder is not absolute: {p}')

    # Blanks are looked for with the quoted words removed: the user may type anything.
    scan = text
    for s in said:
        scan = scan.replace(f'"{s["text"]}"', '""')
    for blank in dict.fromkeys(re.findall(r"<[^<>\n]+>", read(TEMPLATE))):
        if blank in scan:
            f.append(f"blank left from the template: {blank}")

    n = count_words(render(b, said))
    if n > MAX_SCREEN_WORDS:
        f.append(f"the screen is {n} words; {MAX_SCREEN_WORDS} at most")
    return b, f


# ---------- the screen

def count_words(text):
    return sum(1 for w in text.split() if re.search(r"\w", w))


def sentence(text, end="."):
    text = text.strip()
    return text if not text or text[-1] in ".?!…\"”)" else text + end


def cap(text):
    return text[:1].upper() + text[1:]


def render(b, said, hold=False):
    words = {s["id"]: s["text"] for s in said}
    out = [f'**{b["title"]}**', "", "**What I heard**"]
    out += [f'- {r["text"]}' for r in b["results"]]
    if b["lean"]:
        out += ["", "**Which way I'll lean**"] + [f"- {x}" for x in b["lean"]]

    q = b["question"]
    out += ["", f'**The question I\'m answering:** {sentence(q["Answers"], "?")} The bigger one is: '
                f'{sentence(q["Bigger"], "?")} {sentence(cap(q["Right one"]))}']

    guesses = [g for g in b["filled"] if g["guess"]]
    found = len([g for g in b["filled"] if g["found"] and not g["guess"]])
    if guesses or found:
        out += ["", "**What you left out, and what I put in**"]
        out += [f'- {g["text"]} **({g["id"]}, my guess, because {g["guess"].rstrip(".")})**' for g in guesses]
        if found:
            more = "more " if guesses else ""
            out.append(f"- {found} {more}I looked up, with where I found it, in brief.md")

    dropped, idle = [], 0
    for row in b["said"]:
        if row["dest"].lower().startswith("left out"):
            quoted = " ".join(f'"{words[i]}"' for i in row["ids"] if i in words)
            reason = re.sub(r"^left out,?\s*", "", row["dest"], flags=re.I)
            dropped.append(f"- {quoted}: {reason}")
        elif row["dest"].lower().startswith("no work"):
            idle += len(row["ids"])
    if dropped:
        out += ["", "**What I'm leaving out**"] + dropped
    if idle:
        out += ["", f"{idle} of your lines need{'s' if idle == 1 else ''} no work (background or already done)."]

    if b["choices"]:
        out += ["", "**Asks**", "AI has made these decisions. You can override them here."]
        for c in b["choices"]:
            d = c["default"]
            out += ["", f'**{c["id"]}. Better 1 or 2: {c["q"]}** I\'m going with {d}. '
                        f'**If you leave it:** {d} stays.']
            out += [f'**{n}** · {c["samples"].get(n, "")}' for n in "12"]

    for x in b["first"]:
        out += ["", f'**First thing you\'ll see:** {sentence(x["piece"])[:-1]}, two ways: (1) {x["one"]}, or '
                    f'(2) {x["two"]}. It comes before {x["before"].rstrip(".")}; the rest keeps going.']
    if not b["first"] and b["no_first"]:
        out += ["", f'**No first look,** because {sentence(b["no_first"])}']

    out += ["", "**Limits I'll keep**"]
    folders = "; ".join(f"`{p}`" for p in b["may_change"])
    out.append(f"- Files change only in {folders}")
    out += [f"- {x}" for x in b["limits"] if not x.lower().startswith("may change:")]

    now_n = len([j for j in b["jobs"] if not j["after"]])
    later = len(b["jobs"]) - now_n
    jobs = f'{now_n} job{"" if now_n == 1 else "s"}'
    head = f"Ready to start {jobs}, once you say." if hold else f"Starting {jobs} now."
    tail = f' {later} more follow{"s" if later == 1 else ""}.' if later else ""
    out += ["", f"**{head}**{tail}"]
    return "\n".join(out) + "\n"


# ---------- the session log

def session_log(sid):
    if not sid or not re.fullmatch(r"[\w-]+", sid):
        return None
    config = os.path.expanduser(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude")
    hits = glob.glob(os.path.join(glob.escape(config), "projects", "*", sid + ".jsonl"))
    return max(hits, key=os.path.getmtime) if hits else None


def normal(text):
    """Text as compared between the screen and a message: markdown marks and spacing don't count."""
    text = re.sub(r"(?m)^\s*(?:[-*+•]\s+|>\s?)", "", text)
    return " ".join(re.sub(r"[*`#_\\]", "", text).split())


def assistant_messages(path):
    """(entries read, text of each assistant message). Text blocks only: never tool calls or output."""
    seen, messages = 0, {}
    for n, d in enumerate(json_lines(path)):
        seen += 1
        m = d.get("message")
        if d.get("type") != "assistant" or d.get("isSidechain") or not isinstance(m, dict):
            continue
        content = m.get("content")
        if isinstance(content, str):
            content = [{"type": "text", "text": content}]
        for c in content if isinstance(content, list) else []:
            if isinstance(c, dict) and c.get("type") == "text" and isinstance(c.get("text"), str):
                messages.setdefault(str(m.get("id") or f"line{n}"), []).append(c["text"])
    return seen, ["\n".join(t) for t in messages.values()]


def screen_was_shown(state):
    """True or False from the logs of this brief's sessions; None when there is no log to read."""
    sids = [os.environ.get("CLAUDE_CODE_SESSION_ID")] + state["sessions"]
    readable = False
    for sid in dict.fromkeys(s for s in sids if s):
        path = session_log(sid)
        if not path:
            continue
        seen, messages = assistant_messages(path)
        if not seen:
            continue
        readable = True
        for m in map(normal, messages):
            if any(s in m for s in state["screens"]):
                return True
    return False if readable else None


def too_long():
    """Why this conversation is too long to start in, or None.

    Dollars are NOT checked. Spend can't be worked out reliably from a session log: the only
    dollar figure there (a "cost-state" entry) is written when a session ends, so a running session has
    none or a stale one, and it counts the agents too. No price table is guessed at here."""
    path = session_log(os.environ.get("CLAUDE_CODE_SESSION_ID"))
    if not path:
        return None
    context, compacted = 0, False
    for d in json_lines(path):
        if d.get("isSidechain"):
            continue
        if d.get("isCompactSummary") or (d.get("type") == "system" and d.get("subtype") == "compact_boundary"):
            compacted = True
        m = d.get("message")
        usage = m.get("usage") if isinstance(m, dict) else None
        if d.get("type") == "assistant" and isinstance(usage, dict):
            total = sum(v for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
                        if isinstance(v := usage.get(k), int))
            context = total or context
    if compacted:
        return "this conversation has been compacted"
    if context > MAX_CONTEXT:
        return f"this conversation is at {context:,} tokens, over {MAX_CONTEXT:,}"
    return None


# ---------- commands

def cmd_new(a):
    if os.path.exists(os.path.join(list_dir(), "KICKOFF.OFF")):
        raise Refuse(f"kickoff is off: {os.path.join(list_dir(), 'KICKOFF.OFF')} exists")
    raw = sys.stdin.buffer.read()
    said = [{"id": f"S{n}", "text": t}
            for n, t in enumerate(sentences(raw.decode("utf-8-sig", "replace")), 1)]
    if not said:
        raise Refuse("no words on standard input")
    folder = os.path.abspath(os.path.expanduser(a.folder))
    os.makedirs(folder, exist_ok=True)
    with locked(folder):
        held = [n for n in FILES if os.path.lexists(os.path.join(folder, n))]
        if held:
            raise Refuse(f"{folder} already holds a brief ({', '.join(held)}); nothing was changed")
        t = now()
        title, about = " ".join(a.title.split()), " ".join(a.about.split())
        header = f"# {title}\n\n- Time: {t}\n- Reacting to: {about}\n\n## Typed, untouched (all below this line)\n"
        rows = []
        template = read(TEMPLATE)
        example = next(x for x in template.splitlines() if x.startswith("- S1 "))
        for s in said:
            rows.append(example.replace("S1", s["id"], 1).replace("<their words>", s["text"]))
        before, after = template.split(example)
        brief = before.replace("<the job in a few words>", title) + "\n".join(rows) + after
        state = {"title": title, "folder": folder, "about": about, "sessions": [], "status": "open",
                 "created": t, "started": None, "shown": None, "screens": [], "may_change": [],
                 "guesses": {}, "pieces": 0, "spent": 0, "lines": {}}
        add_session(state)
        contents = (header.encode("utf-8") + raw,
                    json.dumps(said, indent=1, ensure_ascii=False) + "\n",
                    brief,
                    json.dumps(state, indent=1, ensure_ascii=False) + "\n")
        wrote = []
        try:
            for name, data in zip(FILES, contents):
                path = os.path.join(folder, name)
                write(path, data, new=True)
                wrote.append(path)
        except BaseException:
            for path in wrote:
                with contextlib.suppress(OSError):
                    os.unlink(path)
            raise

    os.makedirs(list_dir(), exist_ok=True)
    with locked(list_dir()):
        path = os.path.join(list_dir(), "briefs.txt")
        listed = read(path).splitlines() if os.path.exists(path) else []
        if folder not in listed:
            write(path, "".join(x + "\n" for x in listed + [folder]))
    print(f"{folder}: {len(said)} lines, S1 to S{len(said)}. Fill in brief.md, then check.")
    wrong = list(json_lines(os.path.join(list_dir(), "wrong.jsonl")))[-10:]
    if wrong:
        print("\nGuesses corrected before:")
        for w in wrong:
            print(f'- guessed: {w.get("guess")} | you said: {w.get("said")}')


def run_check(folder, state):
    """Parse and check; when clean, write the result lines and folders into state (caller saves)."""
    said = load(folder, "said.json")
    b, f = faults_in(read(os.path.join(folder, "brief.md")), said)
    if f:
        raise Refuse("\n".join(f"- {x}" for x in f))
    lines = {}
    for r in b["results"]:
        old = state["lines"].get(r["id"])
        if old and old.get("text") == r["text"] and old.get("check") == r["check"]:
            lines[r["id"]] = old
        else:
            lines[r["id"]] = {"text": r["text"], "check": r["check"], "state": "not checked",
                              "evidence": "", "time": None, "by": ""}
    state["lines"], state["may_change"] = lines, b["may_change"]
    return b, said


def cmd_check(a):
    folder = brief_folder(a.folder)
    with locked(folder):
        state = load(folder, "state.json")
        run_check(folder, state)
        save_state(folder, state)
    print("ok")


def cmd_screen(a):
    folder = brief_folder(a.folder)
    with locked(folder):
        state = load(folder, "state.json")
        b, said = run_check(folder, state)
        if not a.hold:
            if state["status"] != "open":
                raise Refuse(f'this brief is {state["status"]}; it can be shown with --hold, not started')
            if not os.environ.get("CLAUDE_CODE_SESSION_ID"):
                print("warning: no $CLAUDE_CODE_SESSION_ID, so the length check was skipped", file=sys.stderr)
            why = too_long()
            if why and not a.here:
                raise Refuse(f"{why}. Show `screen <folder> --hold`, then `prompt <folder>` to paste after "
                             "/clear. --here starts it anyway, only on the user's word.")
        text = render(b, said, hold=a.hold)
        key = normal(text)
        if key not in state["screens"]:
            state["screens"].append(key)
        for g in b["filled"]:
            if g["guess"]:
                state["guesses"].setdefault(g["id"], f'{g["text"]} (because {g["guess"]})')
        if not a.hold:
            state["started"] = state["started"] or now()
        add_session(state)
        save_state(folder, state)
    sys.stdout.write(text)


def cmd_prompt(a):
    folder = brief_folder(a.folder)
    b = parse(read(os.path.join(folder, "brief.md")), load(folder, "said.json"))
    me = f"python3 -I {os.path.abspath(__file__)}"
    out = [f"/kickoff: run the brief in {folder}", f"First: {me} resume {folder}",
           "Then read words.md and brief.md there, show me the screen, and start the jobs.", "",
           "My changes (none if left blank): "]
    if b["choices"]:
        out += ["", "Open choices (the default runs if I say nothing):"]
        for c in b["choices"]:
            out.append(f'{c["id"]} {c["q"]} [default {c["default"]}]')
            out += [f'  {n} · {c["samples"].get(n, "")}' for n in "12"]
    if b["lean"]:
        out += ["", "Which way to lean:"] + [f"- {x}" for x in b["lean"]]
    for g in b["filled"]:
        if g["text"].replace("’", "'").lower().startswith("who it's for"):
            out += ["", g["text"]]
    out += ["", STANDING_ORDERS]
    print("\n".join(out))


STATES = {"met": "met", "notmet": "not met", "canttell": "can't tell", "cannottell": "can't tell"}


def cmd_line(a):
    folder = brief_folder(a.folder)
    value = STATES.get(re.sub(r"[^a-z]", "", a.state.lower()))
    if not value:
        raise Refuse("state must be: met, not met or can't tell")
    if value == "met" and not a.evidence.strip():
        raise Refuse("met needs --evidence")
    with locked(folder):
        state = load(folder, "state.json")
        if state["status"] != "open":
            raise Refuse(f'this brief is {state["status"]}')
        line = state["lines"].get(a.line)
        b = parse(read(os.path.join(folder, "brief.md")), load(folder, "said.json"))
        current = {r["id"]: (r["text"], r["check"]) for r in b["results"]}
        if not line or current.get(a.line) != (line["text"], line["check"]) or not state["may_change"]:
            raise Refuse(f"{a.line} isn't a checked result line as the brief stands now; run check first")
        shown = screen_was_shown(state)
        if shown is False:
            raise Refuse("the screen was never in a message to the user. Print `screen <folder>` as your "
                         "message, word for word, then record.")
        if shown:
            state["shown"] = state["shown"] or now()
        line.update(state=value, evidence=a.evidence.strip(), time=now(), by=a.by.strip())
        add_session(state)
        save_state(folder, state)
    print(f"{a.line}: {value} (by {a.by.strip()})")


def cmd_wrong(a):
    folder = brief_folder(a.folder)
    if not a.words.strip():
        raise Refuse("no words for what the user said instead")
    state = load(folder, "state.json")
    guess = state["guesses"].get(a.guess)
    if not guess:
        b = parse(read(os.path.join(folder, "brief.md")), load(folder, "said.json"))
        guess = next((g["row"] for g in b["filled"] if g["id"] == a.guess), None)
    if not guess:
        raise Refuse(f"no {a.guess} in this brief")
    os.makedirs(list_dir(), exist_ok=True)
    with locked(list_dir()):
        with open(os.path.join(list_dir(), "wrong.jsonl"), "ab+") as f:
            # a torn last line must not swallow the new record
            if f.tell():
                f.seek(-1, os.SEEK_END)
                if f.read(1) != b"\n":
                    f.write(b"\n")
            rec = {"time": now(), "folder": folder, "title": state["title"], "id": a.guess,
                   "guess": guess, "said": a.words}
            f.write((json.dumps(rec, ensure_ascii=False) + "\n").encode("utf-8"))
    print(f"saved: {a.guess}")


def cmd_resume(a):
    folder = brief_folder(a.folder)
    if not os.environ.get("CLAUDE_CODE_SESSION_ID"):
        raise Refuse("no $CLAUDE_CODE_SESSION_ID to record")
    with locked(folder):
        state = load(folder, "state.json")
        add_session(state)
        save_state(folder, state)
    print(f'this session has the brief "{state["title"]}" ({state["status"]})')


def cmd_close(a):
    folder = brief_folder(a.folder)
    status = a.status.replace("-", " ")
    if status not in ("matched", "handed back", "stopped"):
        raise Refuse("status must be: matched, handed-back or stopped")
    with locked(folder):
        state = load(folder, "state.json")
        if status == "matched":
            b, said = run_check(folder, state)  # a result line added or changed since is "not checked"
            bad = [f'{k} is {v["state"]}' for k, v in state["lines"].items() if v["state"] != "met"]
            bad += [f"{k} is met only on the run's own say" for k, v in state["lines"].items()
                    if v["state"] == "met" and " ".join(v["by"].lower().split()) in RUN_ITSELF]
            # The brief as it stands now must be the one they saw: a dropped line changes the screen.
            current = [k for k in (normal(render(b, said, hold=h)) for h in (False, True))
                       if k in state["screens"]]
            if not current or screen_was_shown(dict(state, screens=current)) is False:
                bad.append("the brief as it stands now was never shown; print `screen <folder>` as your message")
            if bad:
                raise Refuse("not matched: " + "; ".join(bad))
        state["status"] = status
        add_session(state)
        save_state(folder, state)
    print(f"closed: {status}")


def cmd_list(a):
    path = os.path.join(list_dir(), "briefs.txt")
    folders = [x for x in read(path).splitlines() if x.strip()] if os.path.exists(path) else []
    for folder in folders:
        try:
            s = json.loads(read(os.path.join(folder, "state.json")))
            met = sum(v["state"] == "met" for v in s["lines"].values())
            print(f'{s["status"]:<11} {met}/{len(s["lines"])} met  {s["title"]}  {folder}')
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            print(f"unreadable  {folder}")
    if not folders:
        print("no briefs")


def main(argv=None):
    p = argparse.ArgumentParser(prog="kickoff.py")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, *args):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        for arg in args:
            s.add_argument(arg)
        return s

    s = add("new", cmd_new, "folder")
    s.add_argument("--title", required=True)
    s.add_argument("--about", required=True)
    add("check", cmd_check, "folder")
    s = add("screen", cmd_screen, "folder")
    s.add_argument("--hold", action="store_true")
    s.add_argument("--here", action="store_true")
    add("prompt", cmd_prompt, "folder")
    s = add("line", cmd_line, "folder", "line", "state")
    s.add_argument("--evidence", default="")
    s.add_argument("--by", default="run")
    add("wrong", cmd_wrong, "folder", "guess", "words")
    add("resume", cmd_resume, "folder")
    add("close", cmd_close, "folder", "status")
    add("list", cmd_list)
    a = p.parse_args(argv)
    try:
        a.fn(a)
    except Refuse as e:
        print(f"refused:\n{e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
