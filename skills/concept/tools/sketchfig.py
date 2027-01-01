#!/usr/bin/env python3
"""Animated stick figures for a concept page or slide, as plain inline SVG + CSS. No libraries, no JavaScript.

The rules are in concept.md, "Animated stick figures". This file makes the easy way the right way:
  - limbs have joints and turn at them; there is no call that moves a whole figure
  - an object in `hold` is drawn inside the forearm, so a hand can't leave what it holds
  - every scene has a still pose that reads without motion (print, screenshots, reduced-motion settings)
  - keyframe names carry the scene's id, so two scenes on one page can't overwrite each other

  import sketchfig as sk
  s = sk.Scene(900, 300, "A person hands a note to a robot", cycle=4)
  wave = s.swing(-25, 20, *s.vary(.3, .65))                    # its own speed and starting point
  s.figure("human", 150, 280, moves={"foreL": wave}, pose={"armL": 60, "foreL": 90})
  html = s.svg()                                               # paste into the page
  strip = s.strip([0, 1.2, 2.6])                               # the same scene as stills, for a PDF

  python3 sketchfig.py demo out.html       three worked scenes, each with its strip
  python3 sketchfig.py check page.html     broken, unused or unguarded animations in a built page (exit 1 if any)

Limbs: armL foreL armR foreR legL shinL legR shinR (L = left on screen). Angles are degrees, clockwise on screen.
"""
import hashlib
import html
import random
import re
import sys

INK, ACCENT, YELLOW, BLUE, GREEN, PAPER = "#2C2C2C", "#ff470f", "#f2ca00", "#009ed6", "#2f9e66", "#fffdf8"
CALM = ("@media (prefers-reduced-motion:reduce){.skf *{animation:none!important}}"
        "@media print{.skf:not(.skf-still) *{animation:none!important}}")
ANIM = re.compile(r"animation:([\w-]+) ([\d.]+)s ([a-z-]+(?:\([^)]*\))?) (-?[\d.]+)s infinite( alternate)?( paused)?(?=[;\"])")


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


# ---------------------------------------------------------------- drawing
def line(pts, col=INK, w=4):
    return ('<path d="M' + " L".join(f"{n(x)},{n(y)}" for x, y in pts)
            + f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def curve(d, col=INK, w=3):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'


def text(x, y, words, size=26, col=INK, anchor="middle"):
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="Caveat,\'Comic Sans MS\',cursive" font-size="{size}" fill="{col}" '
            f'text-anchor="{anchor}">{html.escape(words)}</text>')


def note(x, y):
    """A small written note, centred on x, y."""
    return (f'<rect x="{n(x - 13)}" y="{n(y - 10)}" width="26" height="20" rx="2" fill="{YELLOW}" stroke="{INK}" stroke-width="2.5"/>'
            + line([(x - 8, y - 3), (x + 8, y - 3)], INK, 2) + line([(x - 8, y + 3), (x + 4, y + 3)], INK, 2))


def tick(x, y):
    return line([(x - 14, y), (x - 4, y + 11), (x + 16, y - 13)], GREEN, 6)


def turned(ox, oy, inner, move="", pose=0):
    """inner, turned about the joint (ox, oy): pose is the still angle, move the animation on top of it."""
    g = f'<g style="transform-origin:{n(ox)}px {n(oy)}px;{move}">{inner}</g>' if move else inner
    return f'<g transform="rotate({n(pose)} {n(ox)} {n(oy)})">{g}</g>' if pose else g


# ---------------------------------------------------------------- a scene
class Scene:
    def __init__(self, w, h, label, cycle=4.0, seed=1):
        """label: the sentence the drawing acts out. It is also what a screen reader says. cycle: seconds for the whole story."""
        if not label.strip():
            raise ValueError("write the sentence the drawing acts out first; it is the label")
        self.w, self.h, self.label, self.cycle = w, h, label, cycle
        self.id = "k" + hashlib.sha1(f"{label}{seed}".encode()).hexdigest()[:5]
        self.rng, self.used, self.css, self.body = random.Random(seed), set(), [], []

    # ---- timing
    def vary(self, lo, hi):
        """(seconds, start) for one part of a crowd. No two parts share a speed; the seed makes every build the same."""
        for _ in range(500):
            t = round(self.rng.uniform(lo, hi), 2)
            if t not in self.used:
                self.used.add(t)
                return t, -round(self.rng.uniform(0, 2 * t), 2)
        raise ValueError(f"no unused speed left between {lo} and {hi}: widen the range")

    # ---- moves: each returns a style to hang on a limb or an object
    def _key(self, steps):
        name = f"{self.id}-{len(self.css)}"
        self.css.append("@keyframes " + name + "{" + "".join(f"{n(p)}%{{{v}}}" for p, v in steps) + "}")
        return name

    def _loop(self, steps, timing="ease-in-out"):
        if steps[0][0] != 0 or steps[-1][0] != 100 or [p for p, _ in steps] != sorted(p for p, _ in steps):
            raise ValueError("story moves run from 0 to 100 percent, in order")
        return f"animation:{self._key(steps)} {n(float(self.cycle))}s {timing} 0s infinite;"

    def turn(self, steps):
        """Story move at a joint: [(percent, degrees), ...] over the scene's cycle."""
        return self._loop([(p, f"transform:rotate({n(a)}deg)") for p, a in steps])

    def shift(self, steps):
        """Story move of an object between hands: [(percent, dx, dy), ...]."""
        return self._loop([(p, f"transform:translate({n(x)}px,{n(y)}px)") for p, x, y in steps])

    def show(self, steps):
        """On/off at set moments: [(percent, 1 or 0), ...]. The first value is also the still pose."""
        return f"opacity:{steps[0][1]};" + self._loop([(p, f"opacity:{v}") for p, v in steps], "steps(1,end)")

    def swing(self, a, b, seconds, start=0.0):
        """A gesture, there and back: a wave, a stride, a flag. Short (0.3 to 1.4 s) and not tied to the story's cycle."""
        name = self._key([(0, f"transform:rotate({n(a)}deg)"), (100, f"transform:rotate({n(b)}deg)")])
        return f"animation:{name} {n(float(seconds))}s ease-in-out {n(float(start))}s infinite alternate;"

    # ---- parts
    def add(self, inner, move=""):
        self.body.append(f'<g style="{move}">{inner}</g>' if move else inner)

    def figure(self, kind, x, feet, scale=1.0, moves=None, pose=None, mouth="smile", hold=None, look=0):
        """A person ("human") or a robot ("robot") standing at x with its feet on y = feet.
        moves: limb -> style from turn() or swing(). pose: limb -> still angle. mouth: "smile", "open", or the changes over the
        story, [(0, "smile"), (40, "open"), (100, "smile")]. hold: {"R": svg} drawn with that hand at 0,0, or a function of (x, y).
        look: eyes and mouth shifted towards what the figure is looking at (-8 to 8)."""
        moves, pose, hold = dict(moves or {}), dict(pose or {}), hold or {}
        limbs = {a + b for a in ("arm", "fore", "leg", "shin") for b in "LR"}
        if set(moves) - limbs or set(pose) - limbs:
            raise ValueError(f"unknown limb: {sorted((set(moves) | set(pose)) - limbs)}. Only limbs move, never the whole figure")
        person = kind == "human"
        col, w = (INK, 4) if person else (ACCENT, 3.5)
        if person:
            head, neck, sh, hip, ey, my = -130, -108, (0, -84), (0, -40), -134, -120
            arm = lambda s: ((s * 14, -64), (s * 20, -44))
            leg = lambda s: ((s * 10, -20), [(s * 18, 0)])
            o = f'<circle cx="0" cy="{head}" r="22" fill="{PAPER}" stroke="{col}" stroke-width="4"/>'
            eyes = "".join(f'<circle cx="{look + s * 8}" cy="{ey}" r="3" fill="{col}"/>' for s in (-1, 1))
        else:
            head, neck, sh, hip, ey, my = -132, -114, (0, -92), (0, -38), -136, -125
            arm = lambda s: ((s * 30, -92), (s * 30, -70))
            leg = lambda s: ((s * 9, -19), [(s * 18, 0), (s * 28, 0)])
            o = (line([(0, -150), (0, -164)], col, 3.5) + f'<circle cx="0" cy="-168" r="4.5" fill="{col}"/>'
                 f'<rect x="-22" y="-150" width="44" height="36" rx="9" fill="{PAPER}" stroke="{col}" stroke-width="3.5"/>')
            eyes = "".join(f'<circle cx="{look + s * 9}" cy="{ey}" r="4.5" fill="{col}"/>'
                           f'<circle cx="{look + s * 9 + 1.5}" cy="{ey - 1.5}" r="1.4" fill="#fff"/>' for s in (-1, 1))
        blink = self._key([(0, "transform:scaleY(1)"), (93, "transform:scaleY(1)"), (96, "transform:scaleY(.1)"), (100, "transform:scaleY(1)")])
        t = round(self.rng.uniform(3.2, 4.8), 2)
        o += (f'<g style="transform-origin:0px {ey}px;animation:{blink} {n(t)}s linear {n(-round(self.rng.uniform(0, t), 2))}s infinite;">{eyes}</g>')
        faces = {"smile": curve(f"M{look - 9},{my - 3} Q{look},{my + 5} {look + 9},{my - 3}", col, 2.8),
                 "open": f'<ellipse cx="{look}" cy="{my}" rx="5.5" ry="5" fill="{col}"/>'}
        if isinstance(mouth, str):
            o += faces[mouth]
        else:
            for name in sorted({f for _, f in mouth}):
                o += f'<g style="{self.show([(p, int(f == name)) for p, f in mouth])}">{faces[name]}</g>'
        o += line([(0, neck), hip], col, w)
        for side, s in (("L", -1), ("R", 1)):
            k, foot = leg(s)
            shin = turned(*k, line([k] + foot, col, w), moves.get("shin" + side, ""), pose.get("shin" + side, 0))
            o += turned(*hip, line([hip, k], col, w) + shin, moves.get("leg" + side, ""), pose.get("leg" + side, 0))
        for side, s in (("L", -1), ("R", 1)):
            e, hand = arm(s)
            held = hold.get(side, "")
            held = held(*hand) if callable(held) else (f'<g transform="translate({n(hand[0])} {n(hand[1])})">{held}</g>' if held else "")
            fore = turned(*e, held + line([e, hand], col, w), moves.get("fore" + side, ""), pose.get("fore" + side, 0))
            o += turned(*sh, line([sh, e], col, w) + fore, moves.get("arm" + side, ""), pose.get("arm" + side, 0))
        self.body.append(f'<g transform="translate({n(x)} {n(feet)}) scale({n(float(scale))})">{o}</g>')

    # ---- output
    def _wrap(self, css, body, cls, label):
        return (f'<svg viewBox="0 0 {self.w} {self.h}" class="{cls}" role="img" aria-label="{html.escape(label)}" '
                f'style="width:100%;height:auto;display:block"><style>{css}</style>{body}</svg>')

    def svg(self):
        return self._wrap("".join(self.css) + CALM, "".join(self.body), "skf", self.label)

    def still(self, at):
        """The scene frozen `at` seconds in: every animation paused, with its start moved back by that much."""
        hold = lambda m: f"animation:{m[1]} {m[2]}s {m[3]} {n(float(m[4]) - at)}s infinite{m[5] or ''} paused"
        return self._wrap("".join(self.css), ANIM.sub(hold, "".join(self.body)), "skf skf-still", f"{self.label} ({n(float(at))} s in)")

    def strip(self, times):
        cells = "".join(f'<div style="flex:1;border:1px solid {INK};padding:4px">{self.still(t)}</div>' for t in times)
        return f'<div style="display:flex;gap:8px">{cells}</div>'


# ---------------------------------------------------------------- check a built page
def check(page):
    """Problems in a page's animated drawings, as a list of strings."""
    bad = []
    for i, svg in enumerate(re.findall(r'<svg[^>]*class="skf[ "].*?</svg>', page, re.S), 1):
        defined, css = set(re.findall(r"@keyframes ([\w-]+)", svg)), svg.split("</style>")[0]
        body = svg[len(css):]
        used = {m[1] for m in ANIM.finditer(body)}
        if body.count("animation:") != len(ANIM.findall(body)):
            bad.append(f"drawing {i}: an animation is malformed (order is name, seconds, timing, start, infinite)")
        bad += [f"drawing {i}: uses {x}, which is not defined" for x in sorted(used - defined)]
        bad += [f"drawing {i}: defines {x} and never uses it" for x in sorted(defined - used)]
        if not svg.split(">")[0].count("skf-still") and "prefers-reduced-motion" not in css:
            bad.append(f"drawing {i}: no reduced-motion rule")
        if not re.search(r'aria-label="[^"]+"', svg):
            bad.append(f"drawing {i}: no label")
    names = [x for svg in re.findall(r'<svg[^>]*class="skf".*?</svg>', page, re.S) for x in re.findall(r"@keyframes ([\w-]+)", svg)]
    bad += [f"two drawings both define {x}" for x in sorted({x for x in names if names.count(x) > 1})]
    return bad


# ---------------------------------------------------------------- worked scenes
def scene_relay():
    """A story loop: every part shares the 3 s cycle, and the faces change when the baton does."""
    s = Scene(620, 260, "One runner passes the baton to the next, who runs on with it", cycle=3)
    s.add(line([(40, 236), (580, 236)], INK, 3))
    s.add("".join(line([(84 - i * 8, y), (150 - i * 8, y)], INK, 3) for i, y in enumerate((110, 140, 170))))
    baton = line([(-4, 0), (40, 0)], BLUE, 11)
    step = {"legR": -27, "shinR": 21, "legL": 27, "shinL": 21}                     # the still pose is already mid-stride
    run = lambda d: {"legR": s.swing(35, -35, .6, d), "shinR": s.swing(-21, 21, .6, d),
                     "legL": s.swing(-35, 35, .6, d), "shinL": s.swing(-21, 21, .6, d - .6)}
    s.figure("human", 235, 234, 1.15, {**run(0), "armL": s.swing(-14, 26, .6), "armR": s.turn([(0, 0), (40, 0), (54, 50), (80, 50), (94, 0), (100, 0)])},
             {**step, "armR": -50, "foreR": -16, "armL": 32, "foreL": 50}, look=7, mouth=[(0, "open"), (40, "smile"), (97, "open"), (100, "open")],
             hold={"R": f'<g style="{s.show([(0, 1), (40, 0), (97, 1), (100, 1)])}"><g transform="rotate(66)">{baton}</g></g>'})
    s.figure("robot", 385, 234, 1.15, {**run(-.6), "armR": s.swing(-26, 14, .6), "armL": s.turn([(0, 0), (40, 0), (62, -112), (84, -112), (97, 0), (100, 0)]),
                                       "foreL": s.turn([(0, 0), (40, 0), (62, -48), (84, -48), (97, 0), (100, 0)])},
             {**step, "armL": -8, "foreL": 84, "armR": 20, "foreR": -60}, look=7, mouth=[(0, "smile"), (40, "open"), (97, "smile"), (100, "smile")],
             hold={"L": f'<g style="{s.show([(0, 0), (40, 1), (97, 0), (100, 0)])}"><g transform="rotate(104)">{baton}</g></g>'})
    return s, [0, 1.0, 1.5, 2.1]


def scene_crowd():
    """Gestures only: nobody is in step, because every flag and every wave has its own speed and start."""
    s = Scene(760, 260, "A mixed crowd of people and robots waves flags and hands, each at its own pace", seed=53)
    s.add(line([(30, 236), (730, 236)], INK, 3))
    for i, col in enumerate((ACCENT, BLUE, YELLOW, GREEN, "#7b4f9e")):
        x, kind = 70 + i * 142, ("human", "robot")[i % 2]
        cloth = f'<path d="M0,-96 q20,-10 40,0 t36,0 v34 q-18,10 -36,0 t-40,0 z" fill="{col}" stroke="{INK}" stroke-width="2.5"/>'
        pole = line([(0, 20), (0, -98)], INK, 3.2) + turned(0, -80, cloth, s.swing(-4, 4, *s.vary(.6, 1.3)))
        pose = ({"armR": -62, "foreR": -52, "armL": 70, "foreL": 60} if kind == "human"
                else {"armR": 20, "foreR": -152, "armL": 0, "foreL": 165})
        upright = -pose["armR"] - pose["foreR"]                                   # the pole stands up whatever the arm does
        s.figure(kind, x, 234, .92, {"armR": s.swing(-7, 7, *s.vary(.6, 1.3)), "foreL": s.swing(-24, 20, *s.vary(.3, .65))}, pose,
                 hold={"R": f'<g transform="rotate({upright})">{pole}</g>'})
    return s, [0, .5, 1.1]


def scene_handover():
    """A working relationship, acted out. One note at a time: it is in a hand, or on the desk, never in both."""
    s = Scene(560, 250, "A person hands over a note once; the robot does the work and hands it back checked", cycle=6)
    s.add(line([(40, 228), (520, 228)], INK, 3))
    s.add(f'<rect x="346" y="146" width="116" height="8" rx="3" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
          + line([(356, 156), (356, 226)], INK, 3) + line([(452, 156), (452, 226)], INK, 3))
    checked = note(0, 0) + f'<g transform="translate(0 -26) scale(.8)">{tick(0, 0)}</g>'
    give = {"armR": -58, "foreR": -16}
    s.figure("human", 170, 226, 1.1, {"armR": s.turn([(0, 0), (18, 0), (28, 58), (70, 58), (80, 0), (100, 0)])}, give, look=6,
             mouth=[(0, "open"), (18, "smile"), (97, "open"), (100, "open")],
             hold={"R": f'<g transform="rotate(74) translate(12 0)"><g style="{s.show([(0, 1), (18, 0), (100, 0)])}">{note(0, 0)}</g>'
                        f'<g style="{s.show([(0, 0), (82, 1), (97, 0), (100, 0)])}">{checked}</g></g>'})
    tap = [(36 + 3 * k, -62 if k % 2 else -82) for k in range(10)]
    s.figure("robot", 306, 226, 1.1, {"foreL": s.turn([(0, 0), (8, 0), (16, 90), (22, 90), (30, 0), (66, 0), (74, 90), (84, 90), (92, 0), (100, 0)]),
                                      "foreR": s.turn([(0, 0), (30, 0)] + tap + [(68, 0), (100, 0)])},
             look=0, hold={"L": f'<g transform="rotate(-90) translate(-6 0)"><g style="{s.show([(0, 0), (18, 1), (30, 0), (100, 0)])}">{note(0, 0)}</g>'
                                f'<g style="{s.show([(0, 0), (66, 1), (82, 0), (100, 0)])}">{checked}</g></g>'})
    s.add(note(414, 135), s.show([(0, 0), (30, 1), (66, 0), (100, 0)]))
    return s, [0, 1.25, 2.9, 4.7]


def demo():
    out = []
    for make in (scene_relay, scene_crowd, scene_handover):
        s, times = make()
        out.append(f"<h2>{html.escape(s.label)}</h2><p>{html.escape(' '.join(make.__doc__.split()))}</p>{s.svg()}<p>As stills:</p>{s.strip(times)}")
    return ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Animated stick figures</title>'
            '<body style="background:#F6F3EE;color:#2C2C2C;font:16px/1.5 Georgia,serif;max-width:900px;margin:0 auto;padding:24px">'
            + "".join(out) + "</body></html>")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "demo":
        page = demo()
        problems = check(page)
        open(sys.argv[2], "w", encoding="utf-8").write(page)
        print(f"wrote {sys.argv[2]}; {len(problems)} problems")
    elif len(sys.argv) == 3 and sys.argv[1] == "check":
        problems = check(open(sys.argv[2], encoding="utf-8").read())
        print("\n".join(problems) or "no problems")
    else:
        sys.exit(__doc__)
    sys.exit(1 if problems else 0)
