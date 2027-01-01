import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import kickoff  # noqa: E402

WORDS = ("The sign-up page is too long. I like how the seed swap page does it. I think people give up when we "
         "ask for plot size. Why do we ask for a phone number? Don't touch the payment form. Love the drawing "
         "at the top.\n")
SID = "test-session"

# A worked example: an invented garden sign-up page.
GARDEN = """# A shorter sign-up page for the garden

## You said
- S1 result → R1  "The sign-up page is too long."
- S2 example → lean  "I like how the seed swap page does it."
- S3 theory → J1, R3  "I think people give up when we ask for plot size."
- S4 question → R2  "Why do we ask for a phone number?"
- S5 limit → limit  "Don't touch the payment form."
- S6 liked it → lean  "Love the drawing at the top."

## Result
- R1 A sign-up page someone can finish on a phone in under two minutes · check: time it on a phone
- R2 Why we ask for a phone number, and the question gone if nothing uses the answer · check: find what reads the field
- R3 Whether plot size is where people give up · check: the count of where people stop

## Lean
- Like the seed swap page: one question at a time
- Keep the drawing at the top

## The question
- Answers: how do we make sign-up shorter? · Bigger: why don't people who want a plot end up with one? · Right one: this one, because nearly everyone who finishes gets a plot

## Filled in
- G1 Who it's for: new neighbours, on a phone, in a hurry · guess, because the link goes out on a paper flyer
- G2 First small test: count where people stop, before cutting anything · guess, because the new page rests on it
- G3 Where it lives: the signup folder · found: /srv/garden/README.md

## Better 1 or 2?
- C1 What the page opens with · if you say nothing: 1
  1 · "Want a plot? Four questions, two minutes."
  2 · "Plots open in spring. Tell us where you live and we'll find you one."

## First look
- F1 The first question, at phone size · 1: one question a screen · 2: all four on one screen · ready before: the rest of the page is built

## Limits
- May change: /srv/garden/signup
- The payment form stays as it is.
- Private unless you say share. Nothing reaches people without your yes.

## Jobs
- J1 stops/ · count where people stop · for R3
- J2 phone/ · find what uses the phone number · for R2
- J3 page/ · build the first question two ways · for R1
- J4 rest/ · build the rest of the page · after J3 · for R1

## Then
- A fresh agent checks R1 to R3
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = os.path.join(self.tmp.name, "home")
        self.folder = os.path.join(self.tmp.name, "garden")
        self.briefs = os.path.join(self.tmp.name, "briefs")
        os.makedirs(self.home)

    def k(self, *args, stdin=b"", ok=True, sid=SID):
        env = dict(os.environ, HOME=self.home, KICKOFF_HOME=self.briefs, CLAUDE_CODE_SESSION_ID=sid,
                   PYTHONDONTWRITEBYTECODE="1")
        env.pop("CLAUDE_CONFIG_DIR", None)
        r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "kickoff.py"), *args],
                           input=stdin, capture_output=True, env=env)
        out = r.stdout.decode() + r.stderr.decode()
        if ok is not None:
            self.assertEqual(r.returncode == 0, ok, out)
        return out

    def new(self, brief=GARDEN, words=WORDS):
        self.k("new", self.folder, "--title", "A shorter sign-up page for the garden",
               "--about", "the sign-up page", stdin=words.encode())
        if brief:
            self.put("brief.md", brief)

    def put(self, name, text):
        with open(os.path.join(self.folder, name), "w") as f:
            f.write(text)

    def get(self, name, mode="r"):
        with open(os.path.join(self.folder, name), mode) as f:
            return f.read()

    def state(self):
        return json.loads(self.get("state.json"))

    def log(self, *entries, bad=True):
        d = os.path.join(self.home, ".claude", "projects", "p")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, SID + ".jsonl"), "w") as f:
            if bad:
                f.write('not json\n[1,2]\n{"type":"assistant","message":null}\n\xff\n')
            for e in entries:
                f.write(json.dumps(e) + "\n")


def said_by_model(text, usage=None, mid="m1"):
    return {"type": "assistant", "message": {"id": mid, "content": [{"type": "text", "text": text}],
                                             "usage": usage or {"input_tokens": 10}}}


class CheckFaults(Base):
    def setUp(self):
        super().setUp()
        self.new()
        self.said = json.loads(self.get("said.json"))

    def faults(self, brief):
        return kickoff.faults_in(brief, self.said)[1]

    def one(self, old, new, expect, count=1):
        self.assertIn(old, GARDEN)
        found = self.faults(GARDEN.replace(old, new, count))
        self.assertEqual(len(found), 1, found)
        self.assertIn(expect, found[0])

    def test_base_passes(self):
        self.assertEqual(self.faults(GARDEN), [])
        self.assertEqual(self.k("check", self.folder).strip(), "ok")
        s = self.state()
        self.assertEqual([v["state"] for v in s["lines"].values()], ["not checked"] * 3)
        self.assertEqual(s["may_change"], ["/srv/garden/signup"])

    def test_line_not_placed(self):
        self.one('- S6 liked it → lean  "Love the drawing at the top."\n', "", "S6 isn't placed")

    def test_line_on_missing_result(self):
        self.one("S1 result → R1 ", "S1 result → R9 ", "R9, a result line that doesn't exist")

    def test_left_out_without_reason(self):
        self.one("liked it → lean", "liked it → left out", "S6 isn't placed")

    def test_no_result_line(self):
        start, end = GARDEN.index("## Result"), GARDEN.index("## Lean")
        brief = GARDEN[:start] + GARDEN[end:]
        self.assertIn("no result line", self.faults(brief))

    def test_result_without_check(self):
        self.one(" · check: time it on a phone", "", "R1 has no way to check it")

    def test_result_no_job_serves(self):
        self.one("count where people stop · for R3", "count where people stop", "no job serves R3")

    def test_question_blank(self):
        self.one("Answers: how do we make sign-up shorter?", "Answers: ", "Answers is blank")
        self.one("Bigger: why don't people who want a plot end up with one?", "Bigger: ", "Bigger is blank")
        self.one(" · Right one: this one, because nearly everyone who finishes gets a plot", "",
                 "Right one is blank")

    def test_no_who(self):
        self.one("G1 Who it's for:", "G1 Readers:", "no row for who it's for")

    def test_unmarked_guess(self):
        self.one(" · guess, because the new page rests on it", "", "G2 says neither")

    def test_six_rows(self):
        extra = "".join(f"- G{n} Row {n} · found: x.md\n" for n in (4, 5, 6))
        self.one("## Better", extra + "\n## Better", "five at most")

    def test_long_row(self):
        self.one("the signup folder", "the signup folder " + "very " * 45, "well past 35")

    def test_third_choice(self):
        extra = "".join(f"- C{n} More · if you say nothing: 2\n  1 · a\n  2 · b\n" for n in (2, 3))
        self.one("## First look", extra + "\n## First look", "two at most")

    def test_choice_without_default(self):
        self.one(" · if you say nothing: 1", "", "C1 has no default")

    def test_choice_without_two_samples(self):
        self.one('  2 · "Plots open in spring. Tell us where you live and we\'ll find you one."\n', "",
                 "needs two samples")

    def test_no_first_look(self):
        start, end = GARDEN.index("- F1"), GARDEN.index("## Limits")
        self.assertIn("no first look", self.faults(GARDEN[:start] + GARDEN[end:])[0])
        skipped = GARDEN[:start] + "none, because nothing is read\n\n" + GARDEN[end:]
        self.assertEqual(self.faults(skipped), [])

    def test_two_first_looks(self):
        self.one("## Limits", "- F2 Another · 1: a · 2: b · ready before: c\n\n## Limits", "more than one")

    def test_first_look_missing_parts(self):
        self.one(" · 2: all four on one screen", "", "F1 needs")
        self.one(" · ready before: the rest of the page is built", "", "F1 needs")

    def test_empty_who_row_fails(self):
        self.one("Who it's for: new neighbours, on a phone, in a hurry", "Who it's for: …",
                 "who it's for is empty")

    def test_circular_jobs_fail(self):
        brief = GARDEN.replace("· for R3", "· after J2 · for R3").replace("· for R2", "· after J1 · for R2")
        found = self.faults(brief)
        self.assertEqual(len(found), 1, found)
        self.assertIn("wait on each other", found[0])

    def test_no_jobs(self):
        brief = GARDEN[:GARDEN.index("- J1 stops")] + GARDEN[GARDEN.index("## Then"):]
        self.assertIn("no jobs", self.faults(brief))

    def test_job_waits_for_missing(self):
        self.one("after J3", "after J9", "J4 waits for J9")

    def test_no_absolute_folder(self):
        found = self.faults(GARDEN.replace("May change: /srv/garden/signup", "May change: signup"))
        self.assertTrue(any('no absolute folder under "May change"' in x for x in found), found)

    def test_template_blank(self):
        self.one("- A fresh agent checks R1 to R3", "- <what follows once the jobs are back>",
                 "blank left from the template")

    def test_screen_too_long(self):
        self.one("Keep the drawing at the top", "Keep the drawing " + "word " * 450, "450 at most")

    def test_failed_check_writes_nothing(self):
        self.put("brief.md", GARDEN.replace("after J3", "after J9"))
        self.k("check", self.folder, ok=False)
        self.assertEqual(self.state()["lines"], {})


class New(Base):
    def test_words_byte_for_byte(self):
        raw = b"\n  Too long.\r\n\tWhy \xe2\x80\x94 really?  \xff\nkeep  <folder> \"this\"   "
        self.k("new", self.folder, "--title", "t", "--about", "a", stdin=raw)
        self.assertTrue(self.get("words.md", "rb").endswith(b"(all below this line)\n" + raw))
        self.assertEqual(len(json.loads(self.get("said.json"))), 4)

    def test_users_angle_brackets_are_not_blanks(self):
        words = 'Keep the <folder> → R9 "bit".\n'
        self.new(brief=None, words=words)
        brief = GARDEN[:GARDEN.index("- S1")] + '- S1 limit → limit  "Keep the <folder> → R9 "bit"."\n\n' + \
            GARDEN[GARDEN.index("## Result"):]
        self.assertEqual(kickoff.faults_in(brief, json.loads(self.get("said.json")))[1], [])

    def test_fresh_brief_is_numbered_and_fails_check(self):
        self.new(brief=None)
        self.assertIn('- S6 <kind> → ', self.get("brief.md"))
        self.assertIn("blank left from the template", self.k("check", self.folder, ok=False))

    def test_symbol_only_line_is_numbered(self):
        self.k("new", self.folder, "--title", "t", "--about", "a", stdin="Too long.\n👎\n".encode())
        self.assertEqual([(s["id"], s["text"]) for s in json.loads(self.get("said.json"))],
                         [("S1", "Too long."), ("S2", "👎")])

    def test_failed_new_removes_only_its_own_files(self):
        os.makedirs(self.folder)
        self.put("notes.txt", "mine")
        real = kickoff.write

        def fail(path, data, new=False):
            if path.endswith("brief.md"):
                raise OSError("disk full")
            real(path, data, new)

        stdin = io.TextIOWrapper(io.BytesIO(b"words."))
        with mock.patch.dict(os.environ, KICKOFF_HOME=self.briefs), mock.patch.object(kickoff, "write", fail), \
                mock.patch.object(sys, "stdin", stdin), mock.patch.object(sys, "stderr", io.StringIO()):
            self.assertEqual(kickoff.main(["new", self.folder, "--title", "t", "--about", "a"]), 1)
        self.assertEqual(os.listdir(self.folder), ["notes.txt"])

    def test_never_overwrites(self):
        self.new()
        before = {n: self.get(n, "rb") for n in kickoff.FILES}
        self.assertIn("already holds a brief",
                      self.k("new", self.folder, "--title", "x", "--about", "y", stdin=b"other.", ok=False))
        self.assertEqual(before, {n: self.get(n, "rb") for n in kickoff.FILES})

    def test_lone_brief_is_kept(self):
        os.makedirs(self.folder)
        self.put("brief.md", "mine")
        self.k("new", self.folder, "--title", "x", "--about", "y", stdin=b"words.", ok=False)
        self.assertEqual(self.get("brief.md"), "mine")

    def test_no_words(self):
        self.k("new", self.folder, "--title", "x", "--about", "y", stdin=b" \n ", ok=False)

    def test_default_briefs_folder(self):
        with mock.patch.dict(os.environ, HOME=self.home, KICKOFF_HOME=""):
            self.assertEqual(kickoff.list_dir(), os.path.join(self.home, ".kickoff"))

    def test_off_file(self):
        os.makedirs(self.briefs)
        open(os.path.join(self.briefs, "KICKOFF.OFF"), "w").close()
        self.assertIn("off", self.k("new", self.folder, "--title", "x", "--about", "y", stdin=b"a.", ok=False))
        self.assertFalse(os.path.exists(self.folder))


class Run(Base):
    def test_garden_screen(self):
        self.new()
        screen = self.k("screen", self.folder)
        for part in ("What I heard", "Which way I'll lean", "The question I'm answering:",
                     "What you left out, and what I put in", "(G1, my guess, because",
                     "1 more I looked up, with where I found it, in brief.md", "Asks",
                     "AI has made these decisions. You can override them here.", "Better 1 or 2:",
                     "First thing you'll see:", "Limits I'll keep", "Files change only in",
                     "Starting 3 jobs now.", "1 more follows."):
            self.assertIn(part, screen)
        self.assertLessEqual(kickoff.count_words(screen), 450)
        self.assertTrue(self.state()["started"])

    def test_hold_does_not_start(self):
        self.new()
        self.assertIn("once you say", self.k("screen", self.folder, "--hold"))
        self.assertIsNone(self.state()["started"])

    def test_line_refused_until_shown(self):
        self.new()
        screen = self.k("screen", self.folder)
        tool = {"type": "user", "message": {"content": [{"type": "tool_result", "content": screen}]}}
        call = {"type": "assistant", "message": {"id": "c", "content": [
            {"type": "tool_use", "name": "Bash", "input": {"command": screen}}]}}
        args = ("line", self.folder, "R1", "met", "--evidence", "timed")
        self.log(tool, call, said_by_model("Here is the gist."))
        self.assertIn("never in a message", self.k(*args, ok=False))
        self.log(tool, said_by_model(screen + "\nPhone number: see R2."))
        self.k(*args)
        self.assertTrue(self.state()["shown"])

    def test_no_log_lets_line_through(self):
        self.new()
        self.k("check", self.folder)
        self.k("line", self.folder, "R1", "not met")
        self.k("line", self.folder, "R1", "met", ok=False)
        self.k("line", self.folder, "R9", "can't tell", ok=False)

    def test_changed_result_needs_check_again(self):
        self.new()
        self.k("check", self.folder)
        self.k("line", self.folder, "R1", "met", "--evidence", "x", "--by", "fresh agent")
        self.put("brief.md", GARDEN.replace("under two minutes", "under one minute"))
        self.k("line", self.folder, "R1", "met", "--evidence", "x", ok=False)
        self.assertIn("R1 is not checked", self.k("close", self.folder, "matched", ok=False))

    def test_close_matched_refuses_after_result_dropped(self):
        self.new()
        self.log(said_by_model(self.k("screen", self.folder)))
        for r in ("R1", "R2"):
            self.k("line", self.folder, r, "met", "--evidence", "x", "--by", "fresh agent")
        self.put("brief.md", GARDEN.replace("J1, R3", "left out, because later").replace(
            "- R3 Whether plot size is where people give up · check: the count of where people stop\n", "")
            .replace("count where people stop · for R3", "count where people stop · for R1"))
        self.k("check", self.folder)
        self.assertIn("never shown", self.k("close", self.folder, "matched", ok=False))
        screen = self.k("screen", self.folder)  # run, but not yet put in a message
        self.assertIn("never shown", self.k("close", self.folder, "matched", ok=False))
        self.log(said_by_model(screen))
        self.k("close", self.folder, "matched")

    def test_missing_session_id_warns(self):
        self.new()
        self.assertEqual(self.k("screen", self.folder, sid="").count("length check was skipped"), 1)
        self.assertNotIn("warning", self.k("screen", self.folder))

    def test_close_matched(self):
        self.new()
        self.k("screen", self.folder)
        for r in ("R1", "R2", "R3"):
            self.k("line", self.folder, r, "met", "--evidence", "x")
        self.assertIn("run's own say", self.k("close", self.folder, "matched", ok=False))
        for r in ("R1", "R2"):
            self.k("line", self.folder, r, "met", "--evidence", "x", "--by", "fresh agent")
        self.k("close", self.folder, "matched", ok=False)
        self.k("line", self.folder, "R3", "met", "--evidence", "x", "--by", "fresh agent")
        self.k("close", self.folder, "matched")
        self.assertIn("matched     3/3 met", self.k("list"))

    def test_close_not_met_and_handed_back(self):
        self.new()
        self.k("check", self.folder)
        self.k("close", self.folder, "matched", ok=False)
        self.k("close", self.folder, "handed-back")
        self.assertEqual(self.state()["status"], "handed back")

    def test_too_long(self):
        big = {"input_tokens": 1000, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 199000}
        compact = {"type": "system", "subtype": "compact_boundary"}
        self.new()
        for entries, why in (([said_by_model("hi", big)], "over 200,000"),
                             ([compact, said_by_model("hi")], "compacted")):
            self.log(*entries)
            self.assertIn(why, self.k("screen", self.folder, ok=False))
            self.assertIsNone(self.state()["started"])
            self.k("screen", self.folder, "--hold")
        self.k("screen", self.folder, "--here")
        self.assertTrue(self.state()["started"])

    def test_small_session_starts(self):
        self.new()
        self.log(said_by_model("hi", {"input_tokens": 5, "cache_read_input_tokens": 199000}),
                 dict(said_by_model("x", {"input_tokens": 900000}, "m2"), isSidechain=True))
        self.k("screen", self.folder)

    def test_prompt_wrong_resume(self):
        self.new()
        self.k("screen", self.folder)
        p = self.k("prompt", self.folder)
        for part in (self.folder, "My changes", "C1 What the page opens with", "Keep the drawing",
                     "Who it's for", "Look up what you can before asking me."):
            self.assertIn(part, p)
        self.put("brief.md", GARDEN.replace("count where people stop, before", "ask five people, before"))
        self.k("wrong", self.folder, "G2", "just cut it")
        self.k("wrong", self.folder, "G9", "x", ok=False)
        self.k("resume", self.folder)
        self.assertEqual(self.state()["sessions"], [SID])
        other = os.path.join(self.tmp.name, "next")
        out = self.k("new", other, "--title", "n", "--about", "a", stdin=b"More.")
        self.assertIn("count where people stop", out)
        self.assertIn("you said: just cut it", out)


if __name__ == "__main__":
    unittest.main()
