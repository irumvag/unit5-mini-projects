"""AnimDeck: the UR-styled Deck from build_decks.py plus
  * a Fade transition on every slide,
  * click-by-click 'Appear' entrance animations (pptx-design: Appear only, consistent),
  * native, animatable teaching layouts: flow (with optional branches), grid cards,
    layered stack, formulas, comparison, bullet list, live-demo slide.

python-pptx has no animation API, so <p:transition> and <p:timing> are written as XML."""
import os

from lxml import etree
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from build_decks import (ACCENT, CODE_BG, Deck, FONT, GREY, ICON, MONO, TEXT, UR_BLUE, UR_DARK,
                         UR_LIGHT, UR_TINT, WHITE, H, W, hexrgb)

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
GOOD, BAD = hexrgb("1E7B4F"), hexrgb("B03A2E")


def _el(tag, **attrs):
    e = etree.SubElement if False else None
    el = etree.Element(qn(tag))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


class AnimDeck(Deck):
    def __init__(self, course, teaching=False):
        super().__init__(course)
        self.sec_label, self.tag = ("Section", "§") if teaching else ("Mini Project", "MP")
        self.clicks = {}          # slide -> list of click groups (list of shapes)

    # ------------------------------------------------------------ animation core
    def appear(self, slide, *shapes):
        """Register one click: all given shapes appear together on that click."""
        shapes = [s for s in shapes if s is not None]
        if shapes:
            self.clicks.setdefault(slide.slide_id, []).append(shapes)

    def _write_anim(self, slide, groups):
        sld = slide._element
        for old in sld.findall(qn("p:timing")) + sld.findall(qn("p:transition")):
            sld.remove(old)
        tr = etree.SubElement(sld, qn("p:transition"), spd="med")
        etree.SubElement(tr, qn("p:fade"))
        if not groups:
            return
        ids = iter(range(3, 10000))
        timing = etree.SubElement(sld, qn("p:timing"))
        root = etree.SubElement(etree.SubElement(timing, qn("p:tnLst")), qn("p:par"))
        ctn = etree.SubElement(root, qn("p:cTn"), id="1", dur="indefinite", restart="never", nodeType="tmRoot")
        seq = etree.SubElement(etree.SubElement(ctn, qn("p:childTnLst")), qn("p:seq"), concurrent="1", nextAc="seek")
        main = etree.SubElement(seq, qn("p:cTn"), id="2", dur="indefinite", nodeType="mainSeq")
        main_kids = etree.SubElement(main, qn("p:childTnLst"))
        for group in groups:
            outer = etree.SubElement(main_kids, qn("p:par"))
            octn = etree.SubElement(outer, qn("p:cTn"), id=str(next(ids)), fill="hold")
            etree.SubElement(etree.SubElement(octn, qn("p:stCondLst")), qn("p:cond"), delay="indefinite")
            mid = etree.SubElement(etree.SubElement(octn, qn("p:childTnLst")), qn("p:par"))
            mctn = etree.SubElement(mid, qn("p:cTn"), id=str(next(ids)), fill="hold")
            etree.SubElement(etree.SubElement(mctn, qn("p:stCondLst")), qn("p:cond"), delay="0")
            mkids = etree.SubElement(mctn, qn("p:childTnLst"))
            for i, shp in enumerate(group):
                par = etree.SubElement(mkids, qn("p:par"))
                ectn = etree.SubElement(par, qn("p:cTn"), id=str(next(ids)), presetID="1", presetClass="entr",
                                        presetSubtype="0", fill="hold", grpId="0",
                                        nodeType="clickEffect" if i == 0 else "withEffect")
                etree.SubElement(etree.SubElement(ectn, qn("p:stCondLst")), qn("p:cond"), delay="0")
                st = etree.SubElement(etree.SubElement(ectn, qn("p:childTnLst")), qn("p:set"))
                bh = etree.SubElement(st, qn("p:cBhvr"))
                c = etree.SubElement(bh, qn("p:cTn"), id=str(next(ids)), dur="1", fill="hold")
                etree.SubElement(etree.SubElement(c, qn("p:stCondLst")), qn("p:cond"), delay="0")
                etree.SubElement(etree.SubElement(bh, qn("p:tgtEl")), qn("p:spTgt"), spid=str(shp.shape_id))
                etree.SubElement(etree.SubElement(bh, qn("p:attrNameLst")), qn("p:attrName")).text = "style.visibility"
                etree.SubElement(etree.SubElement(st, qn("p:to")), qn("p:strVal"), val="visible")
        for evt, tag in (("onPrev", "p:prevCondLst"), ("onNext", "p:nextCondLst")):
            cond = etree.SubElement(etree.SubElement(seq, qn(tag)), qn("p:cond"), evt=evt, delay="0")
            etree.SubElement(etree.SubElement(cond, qn("p:tgtEl")), qn("p:sldTgt"))
        bld = etree.SubElement(timing, qn("p:bldLst"))
        for group in groups:
            for shp in group:
                if shp.has_text_frame and shp.text_frame.text.strip():
                    etree.SubElement(bld, qn("p:bldP"), spid=str(shp.shape_id), grpId="0", animBg="1")

    def save(self, path):
        for slide in self.p.slides:
            self._write_anim(slide, self.clicks.get(slide.slide_id, []))
        super().save(path)

    # ------------------------------------------------------------ small builders
    def _box(self, s, x, y, w, h, head, text, fill=UR_BLUE, num=None, head_size=19, text_size=15, icon=None):
        """Rounded box with optional number badge / icon; returns the main shape (group-free)."""
        b = self._rect(s, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
        b.adjustments[0] = 0.12
        tf = b.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Inches(0.15)
        light = fill in (UR_TINT, UR_LIGHT, WHITE)
        col = UR_DARK if light else WHITE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = (f"{num}. " if num else "") + head
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(head_size), True, col
        if text:
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(4)
            r2 = p2.add_run()
            r2.text = text
            r2.font.name, r2.font.size, r2.font.color.rgb = FONT, Pt(text_size), col
        return b

    def _arrow(self, s, x1, y1, x2, y2, color=UR_DARK, width=2.25):
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
        c.line.color.rgb = color
        c.line.width = Pt(width)
        ln = c.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
        return c

    def _takeaway(self, s, text, y=Inches(6.35)):
        bx = self._rect(s, Inches(0.5), y, Inches(12.3), Inches(0.62), UR_LIGHT)
        bar = self._rect(s, Inches(0.5), y, Inches(0.12), Inches(0.62), ACCENT)
        tb = self._text(s, Inches(0.8), y, Inches(11.9), Inches(0.62), text, 18, UR_DARK, True, anchor=MSO_ANCHOR.MIDDLE)
        return [bx, bar, tb]

    # ------------------------------------------------------------ teaching layouts
    def flow(self, title, steps, section=None, icon=None, takeaway=None, branches=None, vertical=False, intro=None):
        """steps: [(head, text)], each click reveals the next step (with its arrow).
        branches: optional [(head, text, 'good'|'bad')] stacked to the right of the last step."""
        s = self._slide()
        self._header(s, title, section, icon)
        top = Inches(1.55)
        if intro:
            self._text(s, Inches(0.5), top, Inches(12.3), Inches(0.5), intro, 18, GREY)
            top += Inches(0.55)
        bottom = Inches(6.2) if takeaway else Inches(6.85)
        n = len(steps)
        avail_w = Inches(12.3) - (Inches(3.2) if branches else 0)
        gap = Inches(0.5)
        if vertical:
            h = int((bottom - top - gap * (n - 1)) / n)
            w = Inches(8.5) if not branches else Inches(7.5)
            x = Inches(0.5)
            prev = None
            for i, (hd, tx) in enumerate(steps):
                y = top + i * (h + gap)
                b = self._box(s, x, y, w, h, hd, tx, num=i + 1, head_size=18, text_size=14)
                a = self._arrow(s, x + w // 2, prev.top + prev.height, x + w // 2, y) if prev is not None else None
                self.appear(s, a, b)
                prev = b
        else:
            w = min(int((avail_w - gap * (n - 1)) / n), Inches(4.2))
            h = min(bottom - top, Inches(2.6))
            y = top + (bottom - top - h) // 2
            prev = None
            for i, (hd, tx) in enumerate(steps):
                x = Inches(0.5) + i * (w + gap)
                b = self._box(s, x, y, w, h, hd, tx, num=i + 1, head_size=17 if n > 4 else 19,
                              text_size=13 if n > 4 else 15)
                a = self._arrow(s, prev.left + prev.width, y + h // 2, x, y + h // 2) if prev is not None else None
                self.appear(s, a, b)
                prev = b
        if branches:
            bx = Inches(12.8) - Inches(2.9)
            k = len(branches)
            bgap = Inches(0.25)
            bh = min(Inches(1.3), int((bottom - top - bgap * (k - 1)) / k))
            span = (k - 1) * (bh + bgap) + bh
            cy = prev.top + prev.height // 2
            y0 = max(top, min(cy - span // 2, bottom - span))
            shapes = []
            for j, (hd, tx, kind) in enumerate(branches):
                yy = y0 + j * (bh + bgap)
                b = self._box(s, bx, yy, Inches(2.9), bh, hd, tx, fill=GOOD if kind == "good" else BAD,
                              head_size=16, text_size=12)
                a = self._arrow(s, prev.left + prev.width, cy, bx, yy + bh // 2)
                shapes += [a, b]
            self.appear(s, *shapes)
        if takeaway:
            self.appear(s, *self._takeaway(s, takeaway))
        return s

    def grid(self, title, cards, section=None, icon=None, takeaway=None, cols=None):
        """cards: [(icon, head, text)] up to 8; each card appears on its own click."""
        s = self._slide()
        self._header(s, title, section, icon)
        n = len(cards)
        cols = cols or (n if n <= 4 else (3 if n in (5, 6, 9) else 4))
        rows = -(-n // cols)
        top = Inches(1.6)
        bottom = Inches(6.2) if takeaway else Inches(6.85)
        gap = Inches(0.25)
        cw = int((Inches(12.3) - gap * (cols - 1)) / cols)
        ch = int((bottom - top - gap * (rows - 1)) / rows)
        for i, (ic, hd, tx) in enumerate(cards):
            r, c = divmod(i, cols)
            x = Inches(0.5) + c * (cw + gap)
            y = top + r * (ch + gap)
            card = self._rect(s, x, y, cw, ch, UR_LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
            card.adjustments[0] = 0.08
            band = self._rect(s, x, y, Inches(0.09), ch, UR_BLUE)
            isz = Inches(0.62) if rows > 1 else Inches(0.9)
            if cw < Inches(3.4):   # narrow card: icon on top, heading full width under it
                pic = s.shapes.add_picture(ICON(ic), x + Inches(0.3), y + Inches(0.25), isz, isz)
                hdb = self._text(s, x + Inches(0.3), y + isz + Inches(0.35), cw - Inches(0.45), Inches(0.75),
                                 hd, 18 if rows > 1 else 20, UR_DARK, True)
                txb = self._text(s, x + Inches(0.3), y + isz + Inches(1.05), cw - Inches(0.45), ch - isz - Inches(1.15),
                                 tx, 14 if rows > 1 else 16, TEXT)
            else:
                pic = s.shapes.add_picture(ICON(ic), x + Inches(0.3), y + Inches(0.25), isz, isz)
                hdb = self._text(s, x + Inches(0.3) + isz + Inches(0.15), y + Inches(0.2), cw - isz - Inches(0.6), isz + Inches(0.1),
                                 hd, 19 if rows > 1 else 21, UR_DARK, True, anchor=MSO_ANCHOR.MIDDLE)
                txb = self._text(s, x + Inches(0.3), y + isz + Inches(0.4), cw - Inches(0.5), ch - isz - Inches(0.5),
                                 tx, 15 if rows > 1 else 17, TEXT)
            self.appear(s, card, band, pic, hdb, txb)
        if takeaway:
            self.appear(s, *self._takeaway(s, takeaway))
        return s

    def stack(self, title, layers, section=None, icon=None, takeaway=None):
        """layers bottom -> top: [(icon, head, text)]; revealed bottom-up, one per click."""
        s = self._slide()
        self._header(s, title, section, icon)
        n = len(layers)
        top, bottom = Inches(1.6), (Inches(6.2) if takeaway else Inches(6.85))
        gap = Inches(0.12)
        h = int((bottom - top - gap * (n - 1)) / n)
        for i, (ic, hd, tx) in enumerate(layers):
            y = bottom - (i + 1) * h - i * gap
            inset = Inches(0.35) * i
            fill = [UR_DARK, UR_BLUE, hexrgb("2E7FA3"), hexrgb("5FA3C2"), UR_TINT, UR_LIGHT][min(i, 5)]
            bar = self._rect(s, Inches(0.5) + inset, y, Inches(12.3) - 2 * inset, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
            light = fill in (UR_TINT, UR_LIGHT)
            pic = s.shapes.add_picture(ICON(ic, "blue" if light else "white"), Inches(0.75) + inset, y + (h - Inches(0.55)) // 2,
                                       Inches(0.55), Inches(0.55))
            t = self._text(s, Inches(1.5) + inset, y, Inches(3.9), h, hd, 20,
                           UR_DARK if light else WHITE, True, anchor=MSO_ANCHOR.MIDDLE)
            t2 = self._text(s, Inches(5.5) + inset, y, Inches(7.1) - 3 * inset, h, tx, 16, UR_DARK if light else WHITE,
                            anchor=MSO_ANCHOR.MIDDLE)
            self.appear(s, bar, pic, t, t2)
        if takeaway:
            self.appear(s, *self._takeaway(s, takeaway))
        return s

    def formulas(self, title, items, section=None, icon=None, takeaway=None):
        """items: [(formula, explanation)] shown as big formula cards, one per click."""
        s = self._slide()
        self._header(s, title, section, icon)
        n = len(items)
        top, bottom = Inches(1.6), (Inches(6.2) if takeaway else Inches(6.85))
        gap = Inches(0.25)
        h = int((bottom - top - gap * (n - 1)) / n)
        for i, (f, ex) in enumerate(items):
            y = top + i * (h + gap)
            fb = self._rect(s, Inches(0.5), y, Inches(5.6), h, UR_DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
            fb.adjustments[0] = 0.1
            ft = self._text(s, Inches(0.6), y, Inches(5.4), h, f, 26 if n < 4 else 22, WHITE, True,
                            align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, font=MONO)
            eb = self._rect(s, Inches(6.25), y, Inches(6.55), h, UR_LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
            eb.adjustments[0] = 0.1
            et = self._text(s, Inches(6.45), y, Inches(6.2), h, ex, 17, TEXT, anchor=MSO_ANCHOR.MIDDLE)
            self.appear(s, fb, ft, eb, et)
        if takeaway:
            self.appear(s, *self._takeaway(s, takeaway))
        return s

    def compare(self, title, left, right, section=None, icon=None, takeaway=None):
        """left/right: (head, icon, [points], 'good'|'bad'|None). Each side appears on a click."""
        s = self._slide()
        self._header(s, title, section, icon)
        bottom = Inches(6.2) if takeaway else Inches(6.85)
        for k, (hd, ic, pts, kind) in enumerate((left, right)):
            x = Inches(0.5) + k * Inches(6.25)
            fill = {"good": GOOD, "bad": BAD}.get(kind, UR_BLUE)
            head = self._rect(s, x, Inches(1.6), Inches(6.05), Inches(0.85), fill, MSO_SHAPE.ROUNDED_RECTANGLE)
            pic = s.shapes.add_picture(ICON(ic, "white"), x + Inches(0.2), Inches(1.75), Inches(0.55), Inches(0.55))
            ht = self._text(s, x + Inches(0.95), Inches(1.6), Inches(5), Inches(0.85), hd, 22, WHITE, True, anchor=MSO_ANCHOR.MIDDLE)
            body = self._rect(s, x, Inches(2.5), Inches(6.05), bottom - Inches(2.6), UR_LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
            body.adjustments[0] = 0.05
            tb = self._text(s, x + Inches(0.3), Inches(2.7), Inches(5.5), bottom - Inches(2.9),
                            ["▪  " + p for p in pts], 18, TEXT, spacing=10)
            self.appear(s, head, pic, ht, body, tb)
        if takeaway:
            self.appear(s, *self._takeaway(s, takeaway))
        return s

    def points(self, title, items, section=None, icon=None, side_icon=None, image=None, caption=None, takeaway=None):
        """Bullet list where each point appears on its own click; visual on the right."""
        s = self._slide()
        self._header(s, title, section, icon)
        right = image or side_icon
        w = Inches(6.0) if image else (Inches(8.2) if right else Inches(12.3))
        y = Inches(1.75)
        for it in items:
            dot = self._rect(s, Inches(0.55), y + Inches(0.17), Inches(0.14), Inches(0.14), ACCENT, MSO_SHAPE.OVAL)
            tb = self._text(s, Inches(0.85), y, w - Inches(0.4), Inches(0.85), it, 22, TEXT)
            self.appear(s, dot, tb)
            y += Inches(0.88)
        if image:
            x, yy, ww, hh = self._pic(s, image, Inches(6.6), Inches(1.6), Inches(6.3), Inches(4.4))
            self._caption(s, Inches(6.6), yy + hh + Inches(0.02), Inches(6.3), caption)
        elif side_icon:
            self._rect(s, Inches(9.2), Inches(1.95), Inches(3.6), Inches(3.6), UR_LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
            s.shapes.add_picture(ICON(side_icon), Inches(10.0), Inches(2.75), Inches(2.0), Inches(2.0))
        if takeaway:
            self.appear(s, *self._takeaway(s, takeaway))
        return s

    def demo(self, title, command, watch, section=None, folder=None):
        """Live-demo slide: command + what to watch on the left; right side left free for the terminal."""
        s = self._slide(UR_DARK)
        self._rect(s, 0, 0, Inches(4.9), H, UR_BLUE)
        self._rect(s, Inches(4.9), 0, Inches(0.07), H, ACCENT)
        pill = self._rect(s, Inches(0.5), Inches(0.5), Inches(2.3), Inches(0.55), ACCENT, MSO_SHAPE.ROUNDED_RECTANGLE)
        tf = pill.text_frame
        tf.text = "● LIVE DEMO"
        rr = tf.paragraphs[0].runs[0]
        rr.font.name, rr.font.size, rr.font.bold, rr.font.color.rgb = FONT, Pt(16), True, UR_DARK
        if section:
            self._text(s, Inches(3.0), Inches(0.5), Inches(1.7), Inches(0.55), f"MP {section}", 16, UR_TINT, True,
                       anchor=MSO_ANCHOR.MIDDLE)
        self._text(s, Inches(0.5), Inches(1.3), Inches(4.2), Inches(1.4), title, 28, WHITE, True)
        cb = self._rect(s, Inches(0.5), Inches(2.8), Inches(4.2), Inches(1.45), CODE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
        lines = ([f"cd {folder}"] if folder else []) + [f"$ {command}"]
        self._text(s, Inches(0.65), Inches(2.9), Inches(3.95), Inches(1.3), lines, 13, hexrgb("E5E7EB"), font=MONO)
        self._text(s, Inches(0.5), Inches(4.45), Inches(4.2), Inches(0.45), "Watch for", 18, ACCENT, True)
        self._text(s, Inches(0.5), Inches(4.9), Inches(4.2), Inches(2.3), ["▪  " + w for w in watch], 15, WHITE, spacing=6)
        # right side intentionally empty: presenter switches to the terminal here
        frame = self._rect(s, Inches(5.5), Inches(0.6), Inches(7.3), Inches(6.3), hexrgb("26324F"), MSO_SHAPE.ROUNDED_RECTANGLE)
        frame.adjustments[0] = 0.03
        for i, c in enumerate(["FF5F56", "FFBD2E", "27C93F"]):
            self._rect(s, Inches(5.8 + i * 0.3), Inches(0.85), Inches(0.17), Inches(0.17), hexrgb(c), MSO_SHAPE.OVAL)
        self._text(s, Inches(5.5), Inches(3.3), Inches(7.3), Inches(0.8), "Switch to the terminal and run the command",
                   18, hexrgb("8EA0C0"), align=PP_ALIGN.CENTER)
        return s

    def questions(self, title, qs, icon="checklist"):
        s = self._slide()
        self._header(s, title, None, icon)
        y = Inches(1.6)
        rowh = (Inches(5.3)) / len(qs)
        for i, q in enumerate(qs):
            num = self._rect(s, Inches(0.5), y + Inches(0.05), Inches(0.5), Inches(0.5), UR_BLUE, MSO_SHAPE.OVAL)
            tf = num.text_frame
            tf.text = str(i + 1)
            r = tf.paragraphs[0].runs[0]
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(16), True, WHITE
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER
            tb = self._text(s, Inches(1.2), y, Inches(11.6), rowh, q, 17, TEXT)
            self.appear(s, num, tb)
            y += rowh
        return s


def _glossary(self, title, pairs, section=None, icon="file-certificate", note=None):
    """Two-column glossary (Short form | Meaning, twice): ~20 terms per slide, compact rows."""
    s = self._slide()
    self._header(s, title, section, icon)
    half = -(-len(pairs) // 2)
    left, right = pairs[:half], pairs[half:]
    rowh = Inches(0.43)
    t = s.shapes.add_table(half + 1, 4, Inches(0.5), Inches(1.5), Inches(12.3), rowh * (half + 1)).table
    for i, cw in enumerate([1.7, 4.45, 1.7, 4.45]):
        t.columns[i].width = Inches(cw)
    for r in range(half + 1):
        t.rows[r].height = rowh
    for j, hd in enumerate(["Short form", "Meaning", "Short form", "Meaning"]):
        self._cell(t.cell(0, j), hd, 14, True, WHITE, UR_BLUE)
    for i in range(half):
        a = left[i]
        b = right[i] if i < len(right) else ("", "")
        fill = UR_LIGHT if i % 2 else WHITE
        for j, (txt, bold) in enumerate([(a[0], True), (a[1], False), (b[0], True), (b[1], False)]):
            self._cell(t.cell(i + 1, j), txt, 13, bold, UR_BLUE if bold else TEXT, fill)
            c = t.cell(i + 1, j)
            c.margin_top = c.margin_bottom = Inches(0.02)
    self._caption(s, Inches(0.5), Inches(6.62), Inches(12.3), note or "Abbreviations used in this unit", "Table")
    return s


AnimDeck.glossary = _glossary
