#!/usr/bin/env python3
"""Refuse private-looking content. Exit 0 clean, 1 hits found, 2 could not check.

Checks every file git tracks or would add. Add your own words (names, employers, places, products), one per line, to
the file named by PLAYBOOK_PRIVATE_WORDS, default ~/.config/playbook/private-words.txt. Keep that list out of the
repo: the list itself is private. A missing list is an error, so the check cannot pass by accident.

--patterns-only skips the word list. It is for the automatic check on GitHub, which cannot see anyone's list. It is weaker:
never use it in place of the full check before sharing."""
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORDS = pathlib.Path(os.environ.get("PLAYBOOK_PRIVATE_WORDS", "~/.config/playbook/private-words.txt")).expanduser()
PATTERNS = {
    "email address": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "web link": r"https?://\S+",
    "home folder path": r"/(?:Users|home)/\w+",
    "money amount": r"[$€£]\s?\d",
    "long number": r"\b\d{7,}\b",
    "phone or ID number": r"\b\d{3}-\d{2,3}-\d{4}\b",
    "IP address": r"\b\d{1,3}(?:\.\d{1,3}){3}\b",
    "key or token": r"\b(?:sk|pk|ghp|gho|xox[abp]|AKIA)[-_]?[A-Za-z0-9]{10,}|github_pat_\w+|-----BEGIN [A-Z ]*PRIVATE KEY",
}


def main():
    patterns_only = sys.argv[1:] == ["--patterns-only"]
    if sys.argv[1:] and not patterns_only:
        print("could not check: the only option is --patterns-only", file=sys.stderr)
        return 2
    try:
        words = [] if patterns_only else [w.strip() for w in WORDS.read_text().splitlines() if w.strip() and not w.startswith("#")]
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                             capture_output=True, check=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"could not check: {e}", file=sys.stderr)
        return 2
    if not words and not patterns_only:
        print(f"could not check: {WORDS} is empty", file=sys.stderr)
        return 2
    rules = [(k, re.compile(v)) for k, v in PATTERNS.items()]
    if words:
        rules.append(("private word", re.compile(r"\b(?:" + "|".join(map(re.escape, words)) + r")\b", re.I)))
    files, hits = [f for f in out.split("\0") if f], 0
    for f in files:
        p = ROOT / f
        if not p.exists():
            continue
        try:
            text = f + "\n" + p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"{f}: not text, needs a person to look")
            hits += 1
            continue
        for n, line in enumerate(text.splitlines()):
            for label, rule in rules:
                if rule.search(line):
                    print(f"{f}:{n}: {label}")
                    hits += 1
    print(f"{hits} hit(s) in {len(files)} files")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
