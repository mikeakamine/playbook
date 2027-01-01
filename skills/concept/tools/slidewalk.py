"""Slide walk with visual callouts: each slide we comment on is shown as an image with numbered pins drawn on the parts
the comments are about, and the numbered comments beside it. Used by /concept whenever a page reviews or annotates
someone's deck or document (see pinwalk.md).

Inputs
  geometry  presentations.get JSON per deck with pageSize and slides(objectId, pageElements(objectId, size, transform,
            shape.text, table, elementGroup.children ...)).
  images    one JPEG per slide (getThumbnail LARGE), linked by relative path, never inlined.
  pins      {"find": "text on the slide"} -> box around the smallest element whose text contains it (case and spacing
            ignored); or {"box": [x, y, w, h]} in percent of the slide. Every pin carries "say" (HTML) and optional "tag".
API
  g = Geometry(path); g.box(n, find) -> (x, y, w, h) in percent, or None
  CSS (string) and figure(img, alt, pins, geom, n, caption, key) -> HTML; a pin whose text isn't found raises, so a deck
  edit shows up as a build failure, not a pin in the wrong place.
"""
import html, json, re

CSS = """
/* slide walk callouts (slidewalk.py) */
.sw{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(0,1fr);gap:22px;align-items:start;margin:10px 0 6px}
@media (max-width:860px){.sw{grid-template-columns:minmax(0,1fr)}}
.sw-fig{margin:0}
.sw-stage{position:relative;line-height:0;border:1px solid var(--rule)}
.sw-stage img{display:block;width:100%;height:auto}
.sw-box{position:absolute;border:2px dashed var(--mark);background:color-mix(in srgb,var(--mark) 7%,transparent);pointer-events:none;transition:background .15s}
.sw-pin{position:absolute;transform:translate(-55%,-60%);width:30px;height:30px;line-height:28px;text-align:center;
  font:700 1.35rem var(--f-hand);color:var(--paper);background:var(--mark);border-radius:50% 46% 52% 44%;text-decoration:none;
  box-shadow:none;outline:2px solid var(--paper)}
.sw-pin:hover,.sw-pin:focus-visible{background:var(--ink)}
.sw-fig figcaption{font-size:.8rem;color:var(--muted);margin-top:4px;line-height:1.4}
ol.sw-notes{list-style:none;margin:0;padding:0;counter-reset:none}
ol.sw-notes li{display:grid;grid-template-columns:30px minmax(0,1fr);gap:8px;margin:0 0 12px;padding:6px 6px 6px 0;border-top:1px solid var(--rule)}
ol.sw-notes li:target,ol.sw-notes li.on{background:var(--cell)}
.sw-n{font:700 1.4rem/1 var(--f-hand);color:var(--mark);text-align:center;padding-top:2px}
.sw-tag{font:600 .66rem/1.3 var(--f-body);letter-spacing:.09em;text-transform:uppercase;color:var(--muted);display:block;margin-bottom:2px}
.sw-tag.ask{color:var(--link)} .sw-tag.gap{color:var(--mark)} .sw-tag.note{color:var(--pin)}
.sw-stage.gutter{padding-left:34px;border:0}
.sw-stage.gutter .sw-in{position:relative;border:1px solid var(--rule)}
.sw-stage.gutter .sw-pin{transform:none;left:0 !important;width:26px;height:26px;line-height:24px;font-size:1.15rem}
.sw-stage.on .sw-box.on{background:color-mix(in srgb,var(--mark) 22%,transparent)}
/* second pin kind (doc comment threads): square, link colour, dotted box */
.sw-box.thread{border:2px dotted var(--link);background:color-mix(in srgb,var(--link) 6%,transparent)}
.sw-pin.thread{background:var(--link);border-radius:2px;width:auto;min-width:30px;padding:0 4px;font:600 .8rem/28px var(--f-mono)}
.sw-n{overflow-wrap:anywhere} li.thread .sw-n{color:var(--link);font:600 .78rem/1.2 var(--f-mono)}
"""

# hover a note -> light its box; hover a pin -> light its note
# Default colours and fonts. Define the same variables in your own page to restyle the walk.
ROOT = (":root{--paper:#F6F3EE;--ink:#2C2C2C;--muted:#6b6660;--rule:#cfc8bc;--cell:#efe9df;--mark:#a8321f;--link:#1f4e79;--pin:#5b6b3a;"
        "--f-body:Inter,system-ui,sans-serif;--f-hand:Caveat,cursive;--f-mono:ui-monospace,monospace}")
CSS_BLOCK = "<style>" + ROOT + CSS + "</style>"

JS = """<script>
document.querySelectorAll('[data-sw]').forEach(el=>{const k=el.dataset.sw;
 const set=v=>document.querySelectorAll('[data-sw="'+k+'"]').forEach(x=>{x.classList.toggle('on',v);const s=x.closest('.sw-stage');if(s)s.classList.toggle('on',v)});
 el.addEventListener('mouseenter',()=>set(true));el.addEventListener('mouseleave',()=>set(false));});
</script>"""

def _norm(s): return re.sub(r'\s+', ' ', s or '').strip().lower()

def _mul(a, b):  # affine (a, b, c, d, tx, ty) as Slides' scaleX, shearY, shearX, scaleY, translateX, translateY
    return (a[0]*b[0] + a[2]*b[1], a[1]*b[0] + a[3]*b[1], a[0]*b[2] + a[2]*b[3], a[1]*b[2] + a[3]*b[3],
            a[0]*b[4] + a[2]*b[5] + a[4], a[1]*b[4] + a[3]*b[5] + a[5])

def _tf(t):
    t = t or {}
    k = 12700 if t.get('unit') == 'PT' else 1
    return (t.get('scaleX', 1), t.get('shearY', 0), t.get('shearX', 0), t.get('scaleY', 1), t.get('translateX', 0) * k, t.get('translateY', 0) * k)

def _text(e):
    out = [r.get('textRun', {}).get('content', '') for r in e.get('shape', {}).get('text', {}).get('textElements', [])]
    for row in e.get('table', {}).get('tableRows', []):
        for c in row.get('tableCells', []):
            out += [r.get('textRun', {}).get('content', '') for r in c.get('text', {}).get('textElements', [])]
    return ''.join(out)

class Geometry:
    def __init__(self, path):
        d = json.load(open(path))
        ps = d['pageSize']; self.W = ps['width']['magnitude']; self.H = ps['height']['magnitude']
        self.slides = [self._flat(s.get('pageElements', []), (1, 0, 0, 1, 0, 0)) for s in d['slides']]

    def _flat(self, els, parent):
        out = []
        for e in els:
            m = _mul(parent, _tf(e.get('transform')))
            kids = e.get('elementGroup', {}).get('children')
            if kids: out += self._flat(kids, m); continue
            sz = e.get('size')
            if not sz: continue
            w, h = sz['width'].get('magnitude', 0), sz['height'].get('magnitude', 0)
            xs = [m[4], m[4] + m[0]*w, m[4] + m[2]*h, m[4] + m[0]*w + m[2]*h]
            ys = [m[5], m[5] + m[1]*w, m[5] + m[3]*h, m[5] + m[1]*w + m[3]*h]
            out.append((_norm(_text(e)), min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)))
        return out

    def box(self, n, find):
        q = _norm(find)
        hits = [e for e in self.slides[n - 1] if q and q in e[0] and e[3] > 0 and e[4] > 0]
        if not hits: return None
        t, x, y, w, h = min(hits, key=lambda e: e[3] * e[4])
        pct = lambda v, tot: round(max(0, min(100, 100 * v / tot)), 2)
        return (pct(x, self.W), pct(y, self.H), pct(w, self.W), pct(h, self.H))

def figure(img, alt, pins, geom, n, caption, key, gutter=False, size=(1600, 900)):
    """pins: list of dicts with find|box, say, tag; optional 'label' (shown instead of the number) and 'kind'
    (extra CSS class on pin, box and note, e.g. 'thread'), 'pin_at' (x, y) in percent. key: unique prefix for ids (e.g. 's8'). size: image w, h."""
    boxes, pinsh, notes, used = [], [], [], []
    for i, p in enumerate(pins, 1):
        b = p.get('box') or (geom.box(n, p['find']) if geom else None)
        if b is None: raise SystemExit(f'slidewalk: pin {key}.{i} text not on slide {n}: {p.get("find")!r}')
        x, y, w, h = b; k = f'{key}-{i}'; lab = p.get('label', i); kc = (' ' + p['kind']) if p.get('kind') else ''
        boxes.append(f'<span class="sw-box{kc}" data-sw="{k}" style="left:{x}%;top:{y}%;width:{w}%;height:{h}%"></span>')
        py = y
        if gutter:  # pins sit in a left gutter, off the image; nudge down if two pins would touch
            while any(abs(py - u) < 3.2 for u in used): py += 3.2
            used.append(py)
        if p.get('pin_at'): x, py = p['pin_at']  # optional pin position (percent), e.g. a box's right end
        pinsh.append(f'<a class="sw-pin{kc}" data-sw="{k}" href="#{k}" style="left:{x}%;top:{py}%" aria-label="Callout {lab}">{lab}</a>')
        tag = f'<span class="sw-tag {p.get("tagclass", "")}">{p["tag"]}</span>' if p.get('tag') else ''
        notes.append(f'<li id="{k}" class="{kc.strip()}" data-sw="{k}"><span class="sw-n">{lab}</span><div>{tag}{p["say"]}</div></li>')
    imgh = f'<a href="{img}"><img src="{img}" alt="{html.escape(alt)}" width="{size[0]}" height="{size[1]}" loading="lazy"></a>'
    stage = (f'<div class="sw-stage gutter"><div class="sw-in">{imgh}{"".join(boxes)}</div>{"".join(pinsh)}</div>' if gutter
             else f'<div class="sw-stage">{imgh}{"".join(boxes)}{"".join(pinsh)}</div>')
    return (f'<div class="sw"><figure class="sw-fig">{stage}'
            f'<figcaption>{caption}</figcaption></figure><ol class="sw-notes">{"".join(notes)}</ol></div>')


class PdfGeometry:
    """Doc pages from a PDF export (Drive files.export puts all tabs in one PDF). Mirrors Geometry for docs:
    box(page_no, find, clip=None) -> (x, y, w, h) in percent of the crop (or page), raising LookupError when the text
    isn't on that page, so a doc edit fails the build instead of moving a pin. clip = (x0, y0, x1, y1) in PDF points.
    render(page_no, out_jpg, clip=None, width=1600) writes the crop as a JPEG and returns its pixel (w, h).
    A phrase that wraps returns one rect per line from page.search_for; consecutive lines are joined. nth picks a later
    occurrence. Needs pymupdf (user site-packages: run with python3 -P, not -I)."""
    def __init__(self, pdf_path):
        import pymupdf
        self._f = pymupdf
        self.doc = pymupdf.open(pdf_path)

    def _clip(self, page, clip):
        return page.rect if clip is None else self._f.Rect(*clip)

    def rect(self, page_no, find, clip=None, nth=0):
        page = self.doc[page_no - 1]; c = self._clip(page, clip)
        hits = [r for r in page.search_for(find) if c.intersects(r)]
        if not hits: raise LookupError(f'PdfGeometry: text not on page {page_no}: {find!r}')
        groups = [[hits[0]]]
        for r in hits[1:]:  # a wrapped phrase continues on the next line(s); a new occurrence starts a new group
            prev = groups[-1][-1]
            same_line = abs(r.y0 - prev.y0) < 2 and -1 <= r.x0 - prev.x1 < 12   # justified text can split a match by word
            next_line = 0 <= r.y0 - prev.y1 < 4 and r.x0 < prev.x0 + 1
            if same_line or next_line: groups[-1].append(r)
            else: groups.append([r])
        if nth >= len(groups): raise LookupError(f'PdfGeometry: occurrence {nth} of {find!r} not on page {page_no}')
        u = self._f.Rect(groups[nth][0])
        for r in groups[nth][1:]: u |= r
        return self._f.Rect(u.x0 - 3, u.y0 - 2, u.x1 + 3, u.y1 + 2) & c

    def box(self, page_no, find, clip=None, nth=0):
        page = self.doc[page_no - 1]; c = self._clip(page, clip); u = self.rect(page_no, find, clip, nth)
        pct = lambda v, o, tot: round(max(0, min(100, 100 * (v - o) / tot)), 2)
        return (pct(u.x0, c.x0, c.width), pct(u.y0, c.y0, c.height), round(100 * u.width / c.width, 2), round(100 * u.height / c.height, 2))

    def render(self, page_no, out_jpg, clip=None, width=1600):
        page = self.doc[page_no - 1]; c = self._clip(page, clip); z = width / c.width
        pix = page.get_pixmap(matrix=self._f.Matrix(z, z), clip=c)
        pix.save(out_jpg, jpg_quality=82) if str(out_jpg).lower().endswith(('.jpg', '.jpeg')) else pix.save(out_jpg)
        return (pix.width, pix.height)
