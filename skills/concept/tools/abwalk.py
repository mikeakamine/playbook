#!/usr/bin/env python3
"""A/B walk-through generator: one JSON file in, one self-contained HTML page out.

  python3 -I abwalk.py walk.json [-o walk.html]

See abwalk.md (same folder) for the JSON shape and the reply format.
"""
import argparse, difflib, html, json, re, sys
from pathlib import Path

ESC = html.escape


# ---------- CSS scoping: prefix every selector so fragments from different pages can't collide ----------
def _split_selectors(sel):
    out, depth, cur = [], 0, ""
    for ch in sel:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur); cur = ""
        else:
            cur += ch
    out.append(cur)
    return [s.strip() for s in out if s.strip()]


def _scope_sel(s, p):
    m = re.match(r"^(html|body|:root)\b(.*)$", s)
    if m:
        rest = m.group(2).strip()
        if rest.startswith(","):
            rest = rest[1:]
        if re.match(r"^(html|body)\b", rest):          # "html body x"
            return _scope_sel(rest, p)
        return (p + " " + rest).strip() if rest and not rest[0] in ">+~:" else p + rest
    return p + " " + s


def scope_css(css, prefix):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        head = css[i:j].strip()
        # find the matching close brace
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        body = css[j + 1:k - 1]
        if head.startswith("@media") or head.startswith("@supports"):
            out.append(head + "{" + scope_css(body, prefix) + "}")
        elif head.startswith("@"):
            out.append(head + "{" + body + "}")
        elif head:
            out.append(",".join(_scope_sel(s, prefix) for s in _split_selectors(head)) + "{" + body + "}")
        i = k
    return "\n".join(out)


# ---------- fragment hygiene ----------
def prefix_ids(frag, pre):
    """Rename ids defined inside a fragment (and references to them) so two versions of one slide can sit on a page."""
    ids = set(re.findall(r'\bid="([^"]+)"', frag))
    if not ids:
        return frag
    def rid(m):
        return m.group(1) + pre + m.group(2) + m.group(3)
    pat = "|".join(re.escape(x) for x in sorted(ids, key=len, reverse=True))
    frag = re.sub(r'(\bid=")(%s)(")' % pat, rid, frag)
    frag = re.sub(r'(url\(#)(%s)(\))' % pat, rid, frag)
    frag = re.sub(r'((?:xlink:)?href="#)(%s)(")' % pat, rid, frag)
    frag = re.sub(r'(aria-(?:labelledby|describedby)=")(%s)(")' % pat, rid, frag)
    return frag


def notes_of(opt):
    if opt.get("notes"):
        return opt["notes"]
    m = re.search(r'\bdata-notes="([^"]*)"', opt.get("html", ""))
    return html.unescape(m.group(1)) if m else ""


def check(walk):
    errs = []
    for k in ("id", "title", "version", "built_at", "steps"):
        if not walk.get(k):
            errs.append("walk: missing " + k)
    seen = set()
    for st in walk.get("steps", []):
        sid = st.get("id", "?")
        if sid in seen:
            errs.append(sid + ": duplicate step id")
        seen.add(sid)
        if not re.match(r"^[A-Za-z][A-Za-z0-9_-]*$", sid) or sid.lower().startswith("abw"):
            errs.append(sid + ": step id must be a letter then letters, digits, - or _ (and not start with abw)")
        kind = st.get("kind")
        opts = st.get("options", [])
        if kind not in ("pair", "tournament", "note", "agree"):
            errs.append(sid + ": kind must be pair|tournament|note|agree")
        if kind == "agree":
            items = st.get("items") or []
            if not items or not all(isinstance(x, str) and x.strip() for x in items):
                errs.append(sid + ": an agree step needs items (a list of non-empty strings)")
        for d in st.get("diff") or []:
            if not (isinstance(d, (list, tuple)) and len(d) == 2 and all(isinstance(x, str) for x in d)):
                errs.append(sid + ": diff entries must be [old line, new line]")
        if "group" in st and not (isinstance(st["group"], str) and st["group"].strip()):
            errs.append(sid + ": group must be a non-empty string")
        if kind == "pair" and len(opts) != 2:
            errs.append(sid + ": a pair needs 2 options, has %d" % len(opts))
        if kind == "tournament" and len(opts) < 3:
            errs.append(sid + ": a tournament needs 3+ options, has %d" % len(opts))
        ids = [o.get("id") for o in opts]
        if len(set(ids)) != len(ids) or None in ids:
            errs.append(sid + ": option ids must be present and unique")
        for o in opts:
            for f in ("name", "version", "time", "html"):
                if not o.get(f):
                    errs.append("%s/%s: missing %s" % (sid, o.get("id"), f))
    return errs


# ---------- page ----------
CSS = r"""
*{box-sizing:border-box}
html,body{margin:0;background:#F6F3EE;color:#2C2C2C}
body{font-family:'Inter',system-ui,sans-serif;font-size:16px;line-height:1.5}
a{color:#2C2C2C}
.abw-cv{font-family:'Caveat',cursive;font-weight:700}
#abw-rail{position:fixed;left:0;top:0;bottom:60px;width:232px;overflow:auto;border-right:1.5px solid #2C2C2C;padding:22px 14px 22px 18px;background:#F6F3EE;z-index:5}
#abw-rail h4{font-family:'Playfair Display',Georgia,serif;font-size:20px;margin:0 0 2px}
#abw-rail .abw-count{font-size:13px;color:#7A7A7A;margin:0 0 12px}
#abw-rail ol{list-style:none;margin:0;padding:0}
#abw-rail li a{display:flex;gap:8px;align-items:baseline;text-decoration:none;padding:5px 4px;font-size:14px;line-height:1.3;border-left:3px solid transparent}
#abw-rail li a.cur{border-left-color:#C0392B;background:#ECE6DC}
#abw-rail .sid{font-weight:600;min-width:30px}
.abw-dot{width:10px;height:10px;border:1.5px solid #2C2C2C;border-radius:50%;flex:0 0 10px;align-self:center}
.abw-dot.picked{background:#2C2C2C}
.abw-dot.noted{background:#C0392B;border-color:#C0392B}
#abw-rail .abw-keys{font-size:12px;color:#7A7A7A;margin-top:18px;line-height:1.5}
#abw-main{margin-left:232px;padding:34px 40px 140px;max-width:1700px}
.abw-kicker{font-variant:small-caps;letter-spacing:.08em;color:#7A7A7A;font-size:14px}
h1.abw-h1{font-family:'Playfair Display',Georgia,serif;font-size:38px;line-height:1.12;margin:4px 0 10px}
.abw-since{border-top:2px solid #2C2C2C;border-bottom:1px solid #CFC8BC;padding:12px 0 14px;margin:14px 0 8px}
.abw-since b{font-weight:600}
.abw-tl{display:flex;flex-wrap:wrap;gap:6px 0;align-items:stretch;margin:10px 0 6px;padding:0;list-style:none}
.abw-tl li{display:flex;align-items:center;max-width:380px}
.abw-tl .card{border:1.5px solid #2C2C2C;padding:6px 12px;font-size:14px;line-height:1.35;align-self:stretch}
.abw-tl li.read .card{border-color:#C0392B}
.abw-tl .v{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:20px}
.abw-tl .t{color:#7A7A7A;font-size:13px}
.abw-tl .arr{font-family:'Caveat',cursive;font-size:28px;padding:0 10px;color:#7A7A7A}
#abw-rail li.abw-grp{font-variant:small-caps;letter-spacing:.06em;color:#C0392B;font-size:13px;font-weight:600;margin:12px 0 2px;padding-left:4px}
#abw-rail li.abw-grp:first-child{margin-top:0}
h3.abw-group{font-family:'Playfair Display',Georgia,serif;font-size:24px;margin:58px 0 -26px;color:#C0392B}
h3.abw-group .gl{font-variant:small-caps;letter-spacing:.08em;font-family:'Inter',system-ui,sans-serif;font-size:13px;color:#7A7A7A;display:block;font-weight:600}
.abw-dot.part{background:linear-gradient(90deg,#2C2C2C 50%,transparent 50%)}
.abw-diff{list-style:none;margin:12px 0 4px;padding:8px 12px;border:1.5px dashed #7A7A7A;max-width:1300px;font-size:14px;line-height:1.45}
.abw-diff li{display:grid;grid-template-columns:minmax(0,1fr) 28px minmax(0,1fr);gap:4px 6px;padding:3px 0}
.abw-diff li + li{border-top:1px solid #E2DBCF}
.abw-diff .o{color:#7A7A7A}
.abw-diff .a{font-family:'Caveat',cursive;font-size:22px;line-height:1;color:#C0392B;text-align:center}
.abw-diff del{background:#EFD9D5;color:#7A2A20;text-decoration:line-through}
.abw-diff ins{background:#F7E39A;text-decoration:none;font-weight:600}
.abw-diff .k{font-variant:small-caps;letter-spacing:.06em;font-size:12px;color:#7A7A7A;display:block}
.abw-diff-h{font-variant:small-caps;letter-spacing:.08em;color:#7A7A7A;font-size:13px;margin:0}
.abw-items{list-style:none;margin:14px 0 0;padding:0;max-width:1300px}
.abw-item{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 12px;border:1.5px solid #CFC8BC;padding:10px 12px;margin:0 0 10px;cursor:pointer}
.abw-item.foc{border-color:#C0392B;box-shadow:3px 3px 0 #C0392B}
.abw-item .n{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:34px;line-height:1}
.abw-item .tx{font-size:17px;line-height:1.4}
.abw-item .row{grid-column:2;display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.abw-item button{font:inherit;font-size:14px;background:#F6F3EE;color:#2C2C2C;border:1.5px solid #2C2C2C;padding:4px 12px;cursor:pointer}
.abw-item button.on{background:#2C2C2C;color:#F6F3EE}
.abw-item button[data-act="ag-d"].on{background:#C0392B;border-color:#C0392B}
.abw-item input{font:inherit;font-size:14px;border:0;border-bottom:1.5px solid #2C2C2C;background:transparent;padding:3px 2px;flex:1 1 260px;max-width:560px}
.abw-gcard{font-size:19px;line-height:1.4;padding:18px 16px;min-height:120px}
.abw-gcard .gk{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:26px;color:#C0392B;margin-right:8px}
.abw-gcard small{display:block;color:#7A7A7A;font-size:14px;margin-top:8px}
#abw-end{border-top:2px solid #2C2C2C;margin:56px 0 0;padding-top:16px}
#abw-end h2{font-family:'Playfair Display',Georgia,serif;font-size:30px;margin:0 0 4px}
#abw-reply-end{font-family:ui-monospace,Menlo,monospace;font-size:14px;white-space:pre-wrap;word-break:break-word;background:#ECE6DC;border:1.5px solid #2C2C2C;padding:12px 14px;max-width:1300px;user-select:all;-webkit-user-select:all}
.abw-copy-big{font:inherit;font-size:20px;font-weight:600;background:#C0392B;color:#F6F3EE;border:0;padding:12px 30px;cursor:pointer;margin-top:12px}
.abw-tl .you{font-family:'Caveat',cursive;font-weight:700;color:#C0392B;font-size:17px}
.abw-unch{font-size:14px;color:#7A7A7A;margin:6px 0 0}
.abw-step{border-top:2px solid #2C2C2C;margin:46px 0 0;padding-top:16px;scroll-margin-top:12px}
.abw-step h2{font-family:'Playfair Display',Georgia,serif;font-size:30px;line-height:1.15;margin:0 0 4px}
.abw-step h2 .sid{color:#C0392B;margin-right:10px}
.abw-q{font-size:20px;font-style:italic;margin:2px 0 10px;max-width:1000px}
.abw-ctx{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:8px 34px;max-width:1300px;font-size:15px}
.abw-why{margin:0;border-left:3px solid #C0392B;padding:2px 0 2px 12px;font-family:Georgia,serif;font-style:italic;font-size:15px;line-height:1.45}
.abw-why + .abw-why{margin-top:8px}
.abw-why cite{display:block;font-style:normal;font-family:'Inter',system-ui,sans-serif;font-size:13px;color:#7A7A7A}
.abw-chg{margin:0;padding-left:18px}
.abw-src{font-size:13px;color:#7A7A7A;margin:6px 0 0}
.abw-prog{font-size:14px;color:#7A7A7A;margin:16px 0 6px;min-height:21px}
.abw-pair{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px}
.abw-big{font-family:'Playfair Display',Georgia,serif;font-weight:700;font-size:64px;line-height:.9}
.abw-col.win .abw-big{color:#C0392B}
.abw-col.win .abw-opt{outline:3px solid #C0392B;outline-offset:4px}
.abw-lab{margin:4px 0 8px;font-size:14px;line-height:1.35}
.abw-lab b{font-weight:600;font-size:17px;display:block}
.abw-lab span{color:#7A7A7A}
.abw-frag{border:1.5px solid #2C2C2C;background:#F6F3EE;overflow:hidden;position:relative}
.abw-frag.flow{padding:10px 12px;overflow:auto}
.abw-frag.flow svg{max-width:100%;height:auto}
.abw-fit{position:relative;width:100%;overflow:hidden}
.abw-fit-in{position:absolute;left:0;top:0;transform-origin:0 0}
.abw-notes{font-size:14px;margin:6px 0 0}
.abw-notes summary{cursor:pointer;color:#7A7A7A}
.abw-notes div{white-space:pre-line;padding:6px 0 0;line-height:1.5}
.abw-all{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:26px}
.abw-all .abw-opt .abw-big{display:none}
.abw-ctrl{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:16px 0 4px}
.abw-ctrl button{font:inherit;font-size:15px;background:#F6F3EE;color:#2C2C2C;border:1.5px solid #2C2C2C;padding:7px 14px;cursor:pointer}
.abw-ctrl button.pk{font-weight:600}
.abw-ctrl button:hover{background:#ECE6DC}
.abw-ctrl button:focus-visible,.abw-ctrl input:focus-visible{outline:2px solid #C0392B;outline-offset:2px}
.abw-ctrl input{font:inherit;font-size:15px;border:0;border-bottom:1.5px solid #2C2C2C;background:transparent;padding:5px 2px;min-width:280px;flex:1 1 280px;max-width:560px}
.abw-ctrl .lnk{font-size:14px;color:#7A7A7A;cursor:pointer;text-decoration:underline}
.abw-flag{font-family:'Caveat',cursive;font-weight:700;font-size:21px;color:#C0392B;border:2px solid #C0392B;padding:0 8px;margin-left:12px;vertical-align:middle;display:inline-block;transform:rotate(-2deg)}
.abw-show{margin-top:14px}
.abw-result{font-family:'Caveat',cursive;font-weight:700;font-size:26px;color:#C0392B;margin:4px 0 0;min-height:30px}
#abw-bar{position:fixed;left:0;right:0;bottom:0;height:60px;background:#F6F3EE;border-top:2px solid #2C2C2C;display:flex;align-items:center;gap:12px;padding:0 16px 0 18px;z-index:6}
#abw-bar .lab{font-variant:small-caps;letter-spacing:.08em;color:#7A7A7A;font-size:13px;white-space:nowrap}
#abw-reply{flex:1 1 auto;font-family:ui-monospace,Menlo,monospace;font-size:13px;white-space:nowrap;overflow-x:auto;user-select:all;-webkit-user-select:all}
#abw-bar button{font:inherit;font-size:18px;font-weight:600;background:#C0392B;color:#F6F3EE;border:0;padding:10px 28px;cursor:pointer}
#abw-bar a{font-size:13px;color:#7A7A7A;cursor:pointer}
@media (max-width:900px){#abw-rail{display:none}#abw-main{margin-left:0;padding:20px 14px 120px}.abw-pair,.abw-ctx{grid-template-columns:1fr}}
@media print{#abw-rail,#abw-bar,.abw-ctrl{display:none}#abw-main{margin-left:0}}
"""

JS = r"""
(function(root){
'use strict';
/* ---- pure core ---- */
function newState(n){ return {champ:0, next:1, hist:[], done:n<2, winner:n<2?0:null, allTies:false, note:''}; }
function pick(st, n, v){            // v: 1 = left (champion) better, 2 = right (challenger) better, 0 = can't tell
  if(st.done) return st;
  var s=JSON.parse(JSON.stringify(st));
  s.hist.push({a:s.champ, b:s.next, v:v});
  if(v===2) s.champ=s.next;
  s.next++;
  if(s.next>=n){ s.done=true; s.winner=s.champ; s.allTies=s.hist.every(function(h){return h.v===0;}); }
  return s;
}
function newAgree(m){ var it=[]; for(var k=0;k<m;k++) it.push({v:null, note:''}); return {items:it, focus:0, note:''}; }
var AG={a:'agree', c:'change', d:'drop'};
function setItem(st, k, v){          // v: 'agree' | 'change' | 'drop'; the same choice again clears it
  var s=JSON.parse(JSON.stringify(st)); if(!s.items[k]) return s;
  s.items[k].v=(s.items[k].v===v)?null:v; return s;
}
function status(step, st){
  if(step.kind==='agree'){
    if(!st||!st.items) return 'open';
    var nv=st.items.filter(function(x){return x.v;}).length;
    if(nv===st.items.length) return 'picked';
    return (nv||st.note||st.items.some(function(x){return x.note;}))?'part':'open';
  }
  if(step.kind==='note') return (st&&st.note)?'noted':'open';
  if(st&&st.done) return 'picked';
  return (st&&st.note)?'noted':'open';
}
function agreeReply(step, st){
  var bits=[];
  (st.items||[]).forEach(function(x,k){
    if(!x.v&&!x.note) return;
    bits.push((k+1)+(x.v?' '+x.v:'')+(x.note?' (note: '+x.note+')':''));
  });
  var tail=st.note?(' (note: '+st.note+')'):'';
  if(!bits.length) return tail?step.id+tail:'';
  return step.id+' \u2192 '+bits.join(' \u00b7 ')+tail;
}
function replyLine(walk, states){
  var parts=['walk '+walk.id+' '+walk.version];
  walk.steps.forEach(function(step){
    var st=states[step.id]; if(!st) return;
    var note=st.note?(' (note: '+st.note+')'):'';
    if(step.kind==='agree'){ var r=agreeReply(step, st); if(r) parts.push(r); return; }
    if(step.kind==='note'){ if(st.note) parts.push(step.id+': '+st.note); return; }
    if(st.done){
      var o=step.options[st.winner];
      parts.push(step.id+' \u2192 '+(st.allTies?"can't tell":(o.reply||o.name))+note);
    } else if(st.note){ parts.push(step.id+note.replace(/^ /,' ')); }
  });
  return parts.join(' \u00b7 ');
}
var core={newState:newState, pick:pick, newAgree:newAgree, setItem:setItem, status:status, replyLine:replyLine};
root.ABW=core;
if(typeof document==='undefined'||!document.getElementById('abw-data')) return;

/* ---- page wiring ---- */
var walk=JSON.parse(document.getElementById('abw-data').textContent);
var KEY='abwalk:'+walk.id+':'+walk.version, states={};
try{ states=JSON.parse(localStorage.getItem(KEY)||'{}')||{}; }catch(e){ states={}; }
var cur=0, showAll={};
function $(sel,el){ return (el||document).querySelector(sel); }
function $$(sel,el){ return [].slice.call((el||document).querySelectorAll(sel)); }
function stepEl(i){ return document.getElementById(walk.steps[i].id); }
function st(i){ var s=walk.steps[i];
  if(!states[s.id]||(s.kind==='agree'&&!states[s.id].items)) states[s.id]=(s.kind==='agree')?newAgree(s.items):newState(s.options.length);
  return states[s.id]; }
function save(){ try{ localStorage.setItem(KEY, JSON.stringify(states)); }catch(e){} }
function card(i,k){ return $('.abw-opt[data-k="'+k+'"]', stepEl(i)); }
function fit(el){
  $$('.abw-fit',el).forEach(function(f){
    var w=+f.getAttribute('data-w'), h=+f.getAttribute('data-h'), cw=f.clientWidth; if(!cw) return;
    var k=cw/w; f.style.height=(h*k)+'px';
    var inn=$('.abw-fit-in',f); inn.style.width=w+'px'; inn.style.height=h+'px'; inn.style.transform='scale('+k+')';
  });
}
function render(i){
  var step=walk.steps[i], el=stepEl(i), s=st(i), n=step.options.length;
  var pool=$('.abw-pool',el), pair=$('.abw-pair',el), all=$('.abw-all',el), prog=$('.abw-prog',el), res=$('.abw-result',el);
  var noteIn=$('.abw-note',el); if(noteIn && document.activeElement!==noteIn) noteIn.value=s.note||'';
  if(step.kind==='agree'){
    $$('.abw-item',el).forEach(function(li){
      var k=+li.getAttribute('data-i'), x=s.items[k]||{};
      li.classList.toggle('foc', k===s.focus);
      $$('button',li).forEach(function(b){ b.classList.toggle('on', AG[b.getAttribute('data-act').slice(3)]===x.v); });
      var inp=$('.abw-inote',li); if(inp && document.activeElement!==inp) inp.value=x.note||'';
    });
    var nv=s.items.filter(function(x){return x.v;}).length;
    prog.textContent=nv+' of '+s.items.length+' answered \u00b7 keys: j / k move, a agree, c change (then type the note, Enter), d drop';
    res.textContent=(nv===s.items.length)?'All '+nv+' answered.':'';
  } else if(step.kind!=='note'){
    $$('.abw-opt',el).forEach(function(c){ pool.appendChild(c); });
    var cols=$$('.abw-col',el);
    cols.forEach(function(c){ c.classList.remove('win'); });
    if(showAll[i]){
      pair.hidden=true; all.hidden=false;
      for(var k=0;k<n;k++) all.appendChild(card(i,k));
    } else {
      pair.hidden=false; all.hidden=true;
      var L=s.champ, R=s.next;
      if(s.done){ var last=s.hist[s.hist.length-1]||{a:0,b:1}; L=s.winner; R=(last.a===L)?last.b:last.a; }
      $('.abw-slot',cols[0]).appendChild(card(i,L));
      $('.abw-slot',cols[1]).appendChild(card(i,R));
      if(s.done&&!s.allTies) cols[0].classList.add('win');
    }
    var rounds=Math.max(1,n-1);
    if(step.kind==='tournament') prog.textContent=s.done?('All '+n+' seen in '+rounds+' comparisons.'):('Comparison '+(s.next)+' of '+rounds+' \u00b7 the one you keep stays on the left as 1.');
    else prog.textContent=s.done?'Picked.':'';
    if(s.done) res.textContent=s.allTies?"Can't tell":('Winner: '+step.options[s.winner].name);
    else res.textContent='';
    var b=$('[data-act="all"]',el); if(b) b.textContent=showAll[i]?'back to 1 vs 2':'show all side by side';
  }
  fit(el);
  var dot=$('#abw-rail a[href="#'+step.id+'"] .abw-dot'); if(dot) dot.className='abw-dot '+status(step,s);
}
function renderBar(){
  var line=replyLine(walk, states);
  $('#abw-reply').textContent=line;
  var end=$('#abw-reply-end'); if(end) end.textContent=line;
  var done=walk.steps.filter(function(s){ return status(s,states[s.id])!=='open'; }).length;
  $('#abw-done').textContent=done+' of '+walk.steps.length+' answered';
}
function itemNote(i,k){ var li=$('.abw-item[data-i="'+k+'"]',stepEl(i)); return li?$('.abw-inote',li):null; }
function act(i,a,k){
  var step=walk.steps[i];
  if(step.kind==='agree'){
    var s0=st(i), m=step.items;
    if(k===undefined||k===null||isNaN(k)) k=s0.focus;
    if(a.slice(0,3)==='ag-'){ var v=AG[a.slice(3)]; states[step.id]=setItem(s0,k,v); states[step.id].focus=k;
      var chosen=states[step.id].items[k].v;
      if(v==='change'&&chosen){ var inp=itemNote(i,k); if(inp&&inp.focus) inp.focus(); }
      else if(chosen&&k<m-1) states[step.id].focus=k+1; }
    else if(a==='j'||a==='k'){ s0.focus=Math.max(0,Math.min(m-1,s0.focus+(a==='j'?1:-1))); }
    else if(a==='foc'){ s0.focus=k; }
    else if(a==='redo'){ var nt=s0.note, keep=s0.items.map(function(x){return x.note;}); states[step.id]=newAgree(m); states[step.id].note=nt;
      keep.forEach(function(n,j){ states[step.id].items[j].note=n; }); }
    else if(a==='next'){ go(i+1); return; }
    save(); render(i); renderBar(); return;
  }
  if(a==='1'||a==='2'||a==='0'){ if(step.kind==='note') return; states[step.id]=pick(st(i), step.options.length, +a); showAll[i]=false; }
  else if(a==='all'){ showAll[i]=!showAll[i]; }
  else if(a==='redo'){ var note=st(i).note; states[step.id]=newState(step.options.length); states[step.id].note=note; }
  else if(a==='next'){ go(i+1); return; }
  save(); render(i); renderBar();
}
function setCur(i){
  cur=Math.max(0,Math.min(walk.steps.length-1,i));
  $$('#abw-rail li a').forEach(function(a,k){ a.classList.toggle('cur',k===cur); });
}
function go(i){
  if(i<0||i>=walk.steps.length) return; setCur(i);
  stepEl(i).scrollIntoView({block:'start'});
  try{ history.replaceState(null,'','#'+walk.steps[i].id); }catch(e){}
}
walk.steps.forEach(function(step,i){
  var el=stepEl(i);
  el.addEventListener('click',function(e){
    setCur(i);
    var t=e.target.closest?e.target.closest('[data-act]'):null;
    var li=(step.kind==='agree'&&e.target.closest)?e.target.closest('.abw-item'):null;
    if(!t){ if(li&&st(i).focus!==+li.getAttribute('data-i')) act(i,'foc',+li.getAttribute('data-i')); return; }
    e.preventDefault(); act(i,t.getAttribute('data-act'), t.getAttribute('data-i')!==null?+t.getAttribute('data-i'):(li?+li.getAttribute('data-i'):undefined));
  });
  var noteIn=$('.abw-note',el);
  if(noteIn) noteIn.addEventListener('input',function(){ st(i).note=noteIn.value.trim(); save(); render(i); renderBar(); });
  $$('.abw-inote',el).forEach(function(inp){
    var k=+inp.getAttribute('data-i');
    inp.addEventListener('input',function(){ st(i).items[k].note=inp.value.trim(); save(); render(i); renderBar(); });
    inp.addEventListener('keydown',function(e){
      if(e.key==='Enter'||e.key==='Escape'){ e.preventDefault(); if(inp.blur) inp.blur(); document.activeElement=null;
        var s=st(i); if(e.key==='Enter'&&k<walk.steps[i].items-1) s.focus=k+1; save(); render(i); }
    });
  });
  render(i);
});
document.addEventListener('keydown',function(e){
  var t=e.target||{}; if(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||e.metaKey||e.ctrlKey||e.altKey) return;
  var k=e.key;
  var ag=walk.steps[cur].kind==='agree';
  if(ag&&(k==='a'||k==='c'||k==='d')){ e.preventDefault(); act(cur,'ag-'+k); }
  else if(ag&&(k==='j'||k==='k')){ e.preventDefault(); act(cur,k); }
  else if(k==='1'||k==='2'||k==='0'){ e.preventDefault(); act(cur,k); }
  else if(k==='n'){ e.preventDefault(); go(cur+1); }
  else if(k==='p'){ e.preventDefault(); go(cur-1); }
});
var ticking=false;
window.addEventListener('scroll',function(){
  if(ticking) return; ticking=true;
  (window.requestAnimationFrame||setTimeout)(function(){
    ticking=false; var best=0, lim=window.innerHeight*0.4;
    walk.steps.forEach(function(s,i){ if(stepEl(i).getBoundingClientRect().top<lim) best=i; });
    if(best!==cur) setCur(best);
  });
});
window.addEventListener('resize',function(){ walk.steps.forEach(function(s,i){ fit(stepEl(i)); }); });
if(window.ResizeObserver){ var ro=new ResizeObserver(function(){ walk.steps.forEach(function(s,i){ fit(stepEl(i)); }); }); ro.observe($('#abw-main')); }
$$('.abw-copy').forEach(function(b){
  var label=b.textContent;
  b.addEventListener('click',function(){
    var txt=replyLine(walk, states);
    function ok(){ b.textContent='Copied'; setTimeout(function(){ b.textContent=label; },1500); }
    if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(txt).then(ok,function(){}); }
    else { var r=document.createRange(); r.selectNodeContents($('#abw-reply')); var sel=getSelection(); sel.removeAllRanges(); sel.addRange(r); try{ document.execCommand('copy'); ok(); }catch(e){} }
  });
});
$('#abw-reset').addEventListener('click',function(e){
  e.preventDefault(); if(!confirm('Clear every pick and note on this walk?')) return;
  states={}; save(); walk.steps.forEach(function(s,i){ render(i); }); renderBar();
});
var h=(location.hash||'').slice(1), hi=walk.steps.map(function(s){return s.id;}).indexOf(h);
setCur(hi>=0?hi:0); if(hi>=0) stepEl(hi).scrollIntoView({block:'start'});
window.addEventListener('hashchange',function(){ var j=walk.steps.map(function(s){return s.id;}).indexOf(location.hash.slice(1)); if(j>=0) setCur(j); });
renderBar();
})(typeof window!=='undefined'?window:globalThis);
"""


def opt_html(step, k, o, scopes):
    frag = prefix_ids(o["html"], "%s-%s-" % (step["id"], o["id"]))
    sc = (" abw-sc-" + o["scope"]) if o.get("scope") in scopes else ""
    if o.get("size"):
        w, h = o["size"]
        body = ('<div class="abw-frag%s"><div class="abw-fit" data-w="%d" data-h="%d" style="aspect-ratio:%d/%d">'
                '<div class="abw-fit-in">%s</div></div></div>' % (sc, w, h, w, h, frag))
    else:
        body = '<div class="abw-frag flow%s">%s</div>' % (sc, frag)
    notes = notes_of(o)
    nt = ('<details class="abw-notes"><summary>speaker notes</summary><div>%s</div></details>' % ESC(notes)) if notes else ""
    return ('<div class="abw-opt" data-k="%d" data-opt="%s"><div class="abw-lab"><b>%s</b><span>%s \u00b7 %s</span></div>%s%s</div>'
            % (k, ESC(o["id"]), ESC(o["name"]), ESC(o["version"]), ESC(o["time"]), body, nt))


def word_diff(old, new):
    """Return (old_html, new_html) with removed words in <del> and added words in <ins>."""
    a, b = re.findall(r"\S+", old), re.findall(r"\S+", new)
    oo, nn = [], []
    ops = [list(x) for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()]
    k = 1
    while k < len(ops) - 1:     # a lone matched word between two changes reads as noise: fold it into one change
        if ops[k][0] == "equal" and ops[k][2] - ops[k][1] == 1 and ops[k - 1][0] != "equal" and ops[k + 1][0] != "equal":
            ops[k - 1:k + 2] = [["replace", ops[k - 1][1], ops[k + 1][2], ops[k - 1][3], ops[k + 1][4]]]
        else:
            k += 1
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            oo.append(ESC(" ".join(a[i1:i2]))); nn.append(ESC(" ".join(b[j1:j2])))
            continue
        if i2 > i1:
            oo.append("<del>%s</del>" % ESC(" ".join(a[i1:i2])))
        if j2 > j1:
            nn.append("<ins>%s</ins>" % ESC(" ".join(b[j1:j2])))
    return " ".join(oo) or "<i>(none)</i>", " ".join(nn) or "<i>(cut)</i>"


def diff_html(step):
    rows = []
    for d in step.get("diff") or []:
        old, new = d[0], d[1]
        label = ""
        m = re.match(r"^\[([^\]]+)\]\s*", old)          # optional "[headline] " role tag on the old line
        if m:
            label, old = m.group(1), old[m.end():]
            new = re.sub(r"^\[[^\]]+\]\s*", "", new)
        o, n = word_diff(old, new)
        rows.append('<li><span class="o">%s%s</span><span class="a">\u2192</span><span>%s</span></li>'
                    % (('<span class="k">%s</span>' % ESC(label)) if label else "", o, n))
    if not rows:
        return ""
    return '<p class="abw-diff-h">Changed text, old \u2192 new</p><ul class="abw-diff">%s</ul>' % "".join(rows)


def step_html(step, scopes):
    whys = step.get("why") or []
    if isinstance(whys, dict):
        whys = [whys]
    why = "".join('<blockquote class="abw-why">\u201c%s\u201d<cite>%s, %s</cite></blockquote>'
                  % (ESC(w["quote"]), ESC(w.get("who", "")), ESC(w.get("when", ""))) for w in whys)
    chg = ("<div><b>What changed</b><ul class=\"abw-chg\">%s</ul></div>" % "".join("<li>%s</li>" % ESC(c) for c in step["changed"])) if step.get("changed") else ""
    src = ('<p class="abw-src">Sources: %s</p>' % " \u00b7 ".join('<a href="%s">%s</a>' % (ESC(s["href"]), ESC(s["label"])) for s in step["sources"])) if step.get("sources") else ""
    ctx = '<div class="abw-ctx"><div>%s</div><div>%s%s</div></div>' % (why, chg, src) if (why or chg or src) else ""
    q = '<p class="abw-q">%s</p>' % ESC(step["question"]) if step.get("question") else ""
    flag = ' <span class="abw-flag">%s</span>' % ESC(step["flag"]) if step.get("flag") else ""
    head = '<h2><span class="sid">%s</span>%s%s</h2>%s%s%s' % (ESC(step["id"]), ESC(step["title"]), flag, q, ctx, diff_html(step))
    if step["kind"] == "agree":
        sid = ESC(step["id"])
        items = "".join(
            '<li class="abw-item" data-i="%d"><span class="n">%d</span><span class="tx">%s</span><span class="row">'
            '<button type="button" data-act="ag-a" data-i="%d">Agree</button><button type="button" data-act="ag-c" data-i="%d">Change</button>'
            '<button type="button" data-act="ag-d" data-i="%d">Drop</button>'
            '<input class="abw-inote" data-i="%d" type="text" placeholder="note (what to change, or why)" aria-label="note for %s item %d"></span></li>'
            % (k, k + 1, ESC(txt), k, k, k, k, sid, k + 1) for k, txt in enumerate(step["items"]))
        shown = ""
        if step.get("options"):
            shown = '<div class="abw-all abw-show">%s</div>' % "".join(opt_html(step, k, o, scopes) for k, o in enumerate(step["options"]))
        ctrl = ('<div class="abw-ctrl"><input class="abw-note" type="text" placeholder="note on the whole list (optional)" aria-label="note for %s">'
                '<span class="lnk" data-act="redo">redo</span><span class="lnk" data-act="next">next step</span></div>' % sid)
        return ('<section class="abw-step" id="%s" data-kind="agree">%s<p class="abw-prog"></p><ol class="abw-items">%s</ol>%s%s'
                '<p class="abw-result"></p></section>' % (sid, head, items, ctrl, shown))
    if step["kind"] == "note":
        ctrl = ('<div class="abw-ctrl"><input class="abw-note" type="text" placeholder="one line, then n for next" aria-label="note for %s">'
                '</div>' % ESC(step["id"]))
        shown = ""
        if step.get("options"):
            shown = '<div class="abw-all abw-show">%s</div>' % "".join(opt_html(step, k, o, scopes) for k, o in enumerate(step["options"]))
        return '<section class="abw-step" id="%s" data-kind="note">%s%s%s<p class="abw-result"></p></section>' % (ESC(step["id"]), head, shown, ctrl)
    pool = "".join(opt_html(step, k, o, scopes) for k, o in enumerate(step["options"]))
    stage = ('<p class="abw-prog"></p><div class="abw-pair">'
             '<div class="abw-col"><div class="abw-big">1</div><div class="abw-slot"></div></div>'
             '<div class="abw-col"><div class="abw-big">2</div><div class="abw-slot"></div></div></div>'
             '<div class="abw-all" hidden></div>'
             '<div class="abw-ctrl"><button class="pk" data-act="1">1 is better</button><button class="pk" data-act="2">2 is better</button>'
             '<button data-act="0">can\'t tell</button><input class="abw-note" type="text" placeholder="one-line note (optional)" aria-label="note for %s">'
             '<button data-act="all">show all side by side</button><span class="lnk" data-act="redo">redo</span><span class="lnk" data-act="next">next step</span></div>'
             '<p class="abw-result"></p>' % ESC(step["id"]))
    return ('<section class="abw-step" id="%s" data-kind="%s">%s%s<div class="abw-pool" hidden>%s</div></section>'
            % (ESC(step["id"]), step["kind"], head, stage, pool))


def build(walk):
    scopes = walk.get("scoped_css") or {}
    scoped = "".join("<style>%s</style>" % scope_css(re.sub(r"</?style[^>]*>", "", css), ".abw-sc-" + name)
                     for name, css in scopes.items())
    since = walk.get("since") or {}
    tl = []
    for v in walk.get("versions", []):
        read = since.get("version", "").endswith(v["id"]) or since.get("version") == v["id"]
        arr = '<span class="arr">\u2192</span>' if tl else ""       # arrow travels with the card it points to
        tl.append('<li class="%s">%s<div class="card"><span class="v">%s</span> <span class="t">%s</span><br>%s%s</div></li>'
                  % ("read" if read else "", arr, ESC(v["id"]), ESC(v.get("time", "")), ESC(v.get("note", "")),
                     '<br><span class="you">%s</span>' % ESC(since.get("mark", "you read this")) if read else ""))
    steps = walk["steps"]
    comps = sum(max(0, len(s.get("options", [])) - 1) for s in steps if s["kind"] in ("pair", "tournament"))
    n_items = sum(len(s.get("items") or []) for s in steps if s["kind"] == "agree")
    n_notes = sum(1 for s in steps if s["kind"] == "note")
    count = ["%d steps" % len(steps), "%d comparisons (each one \u201c1 or 2?\u201d)" % comps]
    if n_items:
        count.append("%d items to agree, change or drop" % n_items)
    if n_notes:
        count.append("%d note%s" % (n_notes, "" if n_notes == 1 else "s"))
    unch = walk.get("unchanged") or []
    rail, body, grp = [], [], None
    for s in steps:
        g = s.get("group")
        if g and g != grp:
            rail.append('<li class="abw-grp">%s</li>' % ESC(g))
            body.append('<h3 class="abw-group"><span class="gl">theme</span>%s</h3>' % ESC(g))
        grp = g
        rail.append('<li><a href="#%s"><span class="abw-dot"></span><span class="sid">%s</span><span>%s</span></a></li>'
                    % (ESC(s["id"]), ESC(s["id"]), ESC(s.get("short") or s["title"])))
        body.append(step_html(s, scopes))
    data = {"id": walk["id"], "version": walk["version"],
            "steps": [dict({"id": s["id"], "kind": s["kind"],
                            "options": [{"id": o["id"], "name": o["name"], "reply": o.get("reply")} for o in s.get("options", [])]},
                           **({"items": len(s["items"])} if s["kind"] == "agree" else {}),
                           **({"group": s["group"]} if s.get("group") else {}))
                      for s in steps]}
    data_js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    has_agree = any(s["kind"] == "agree" for s in steps)
    head = (
        '<div class="abw-kicker">A/B walk \u00b7 %s \u00b7 %s \u00b7 built %s</div><h1 class="abw-h1">%s</h1>'
        '<div class="abw-since"><b>%s</b> (%s, %s): %s.'
        '<ol class="abw-tl">%s</ol>%s</div>'
        % (ESC(walk["id"]), ESC(walk["version"]), ESC(walk["built_at"]), ESC(walk["title"]),
           ESC(since.get("heading", "Since you last read")), ESC(since.get("time", "")), ESC(since.get("version", "")),
           ESC(", ".join(count)), "".join(tl),
           ('<p class="abw-unch">Unchanged, not in the walk: %s.</p>' % ESC(", ".join(unch))) if unch else ""))
    end = ('<section id="abw-end"><h2>Your reply</h2><p>Every pick and note, in one line. Copy it and paste it into the session.</p>'
           '<pre id="abw-reply-end"></pre><button class="abw-copy abw-copy-big" id="abw-copy-end" type="button">Copy reply</button></section>')
    keys = ('Keys: <b>1</b> / <b>2</b> pick \u00b7 <b>0</b> can\'t tell \u00b7 <b>n</b> / <b>p</b> next / previous step'
            + (' \u00b7 on a list: <b>j</b> / <b>k</b> move, <b>a</b> agree, <b>c</b> change, <b>d</b> drop' if has_agree else "") + '.')
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>%s \u00b7 %s</title>'
        '<style>%s</style>%s</head><body>%s'
        '<nav id="abw-rail" aria-label="Steps"><h4>The walk</h4><p class="abw-count" id="abw-done"></p><ol>%s</ol>'
        '<p class="abw-keys">%s</p></nav>'
        '<main id="abw-main">%s%s%s</main>'
        '<div id="abw-bar"><span class="lab">Your reply</span><code id="abw-reply"></code><button class="abw-copy" id="abw-copy" type="button">Copy reply</button>'
        '<a id="abw-reset" href="#">reset</a></div>'
        '<script type="application/json" id="abw-data">%s</script><script>%s</script></body></html>\n'
        % (ESC(walk["title"]), ESC(walk["version"]), CSS, scoped, walk.get("head_html", ""), "".join(rail), keys, head,
           "".join(body), end, data_js, JS))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("json")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()
    walk = json.loads(Path(a.json).read_text(encoding="utf-8"))
    errs = check(walk)
    if errs:
        sys.exit("abwalk: invalid walk:\n  " + "\n  ".join(errs))
    out = Path(a.out) if a.out else Path(a.json).with_suffix(".html")
    page = build(walk)
    out.write_text(page, encoding="utf-8")
    print("wrote %s (%d bytes, %d steps)" % (out, len(page.encode()), len(walk["steps"])))


if __name__ == "__main__":
    main()
