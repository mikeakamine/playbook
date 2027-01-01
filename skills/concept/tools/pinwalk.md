# Pin walk: prep on someone else's deck or document

The source itself, shown as images, with numbered pins on the exact passages and the notes beside them. For someone preparing to respond who doesn't have the source open.

## The page, top to bottom
1. **Header.** The title is the one-line finding, not the source's title. Under it: the source's main assumption or ask, and what the page covers.
2. **Main points.** Three to five, ranked by what would change the outcome. One sentence each, linking to the pins that hold the evidence. Say whether a person has reviewed them.
3. **Open questions** only named people can answer, each with who.
4. **The walk.** One block per section or slide, in source order (by importance when reviewing only parts of a deck). Each has:
   - what the source says there, in plain words, and a short call: strong, gap, challenge, open, raised already;
   - the page image with two to four pins, and a note for each: "They say … Our read … Confirm with …";
   - on documents, existing comment threads as a second kind of pin. If a thread already makes the point, cite it;
   - a drafted comment, folded. Never post it without the user's yes to the exact text.
5. **After the walk:** sources, limits, and the draft reply to whoever asked.

## Rules
- **Pins are evidence, not conclusions.** Conclusions live in the main points.
- **Label every note's evidence:** owner confirmed, the source says, derived (show the arithmetic), or AI guess.
- **Look at the image, not only the extracted text.** Tables and charts pasted as pictures carry titles and scope labels that text extraction never returns. A chart's scope may appear only in the picture, so a partial number can read as a total.
- **Anchor every pin on exact source text,** so an edit to the source fails the build instead of moving the pin. Use a hand-placed box only for a picture with no text.
- **Check placement once per source** by drawing the boxes on the images and looking at a contact sheet.
- **Link images; don't inline them.** Keep the page private by default: it holds someone else's material.

## The script
`slidewalk.py`, beside this file, is a small library for your own page builder:
```
import slidewalk as sw
g = sw.PdfGeometry("source.pdf")           # or sw.Geometry("deck.json") from a slides API export
g.render(3, "p3.jpg")                       # page 3 as an image
pins = [{"box": g.box(3, "exact words"), "tag": "Gap", "say": "They say ... Our read: ..."}]
html = sw.CSS_BLOCK + sw.figure("p3.jpg", "Page 3", pins, None, 3, "Page 3", key="p3") + sw.JS
```
`PdfGeometry` needs `pymupdf`. For slides, save each slide as an image yourself and pass `{"find": "exact words"}` with a `Geometry`.
