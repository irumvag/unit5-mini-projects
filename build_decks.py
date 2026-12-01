"""Build the two Unit 5 decks (python-pptx), following the pptx-design skill:
Arial + one monospace face for code, 36pt titles / 22-24pt points / <=16pt captions,
University of Rwanda palette (UR Blue #00628B from ur.ac.rw), point form (<=5 bullets),
one message + one visual per slide (icon, diagram, chart, photo or code), numbered
figures with sources, numbered citations and a reference slide.

Run after the simulations and make_visuals.py:   .venv/bin/python build_decks.py"""
import ast
import os
import re

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(ROOT, "assets")
ICON = lambda n, c="blue": os.path.join(A, "icons", f"{n}_{c}.png")
DIAG = lambda n: os.path.join(A, "diagrams", n)
PHOTO = lambda n: os.path.join(A, "downloads", "photos", n)
LOGO = os.path.join(A, "downloads", "ur_logo.png")       # official white UR logo (ur.ac.rw)

hexrgb = lambda h: RGBColor.from_string(h.lstrip("#"))
UR_BLUE, UR_DARK, UR_TINT, UR_LIGHT = hexrgb("00628B"), hexrgb("202C45"), hexrgb("CFE3EC"), hexrgb("EEF5F8")
ACCENT, WHITE, GREY, TEXT = hexrgb("E39B26"), hexrgb("FFFFFF"), hexrgb("6B7280"), hexrgb("1F2937")
CODE_BG = hexrgb("1E2633")
FONT, MONO = "Arial", "Courier New"
W, H = Inches(13.333), Inches(7.5)

PHOTO_CREDITS = {
    "cell_tower.jpg": "Photo: J.smith, Wikimedia Commons, CC BY-SA 2.5",
    "smartphone.jpg": "Photo: Gannu03, Wikimedia Commons, CC BY-SA 4.0",
    "server_room.jpg": "Photo: Florian Hirzinger, Wikimedia Commons, CC BY-SA 3.0",
}


def func_source(path, name, max_lines=16, skip_doc=True):
    """Exact source of a function from our scripts (docstring removed) for code slides."""
    src = open(path).read()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            seg = ast.get_source_segment(src, node)
            if skip_doc:
                seg = re.sub(r'\n\s+"""[\s\S]*?"""', "", seg, count=1)
            lines = [l for l in seg.splitlines() if l.strip()]
            if len(lines) > max_lines:
                lines = lines[:max_lines - 1] + ["    ..."]
            return "\n".join(lines)
    raise KeyError(name)


class Deck:
    def __init__(self, course):
        self.p = Presentation()
        self.p.slide_width, self.p.slide_height = W, H
        self.course, self.n = course, 0
        self.counters = {}

    # ------------------------------------------------------------ primitives
    def _slide(self, bg=WHITE):
        s = self.p.slides.add_slide(self.p.slide_layouts[6])
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = bg
        self.n += 1
        return s

    def _rect(self, s, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
        r = s.shapes.add_shape(shape, x, y, w, h)
        r.fill.solid(); r.fill.fore_color.rgb = color; r.line.fill.background()
        r.shadow.inherit = False
        return r

    def _text(self, s, x, y, w, h, text, size, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, font=FONT, spacing=None):
        tb = s.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = anchor
        for i, line in enumerate(text if isinstance(text, list) else [text]):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = align
            if spacing:
                para.space_after = Pt(spacing)
            r = para.add_run()
            r.text = line
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = font, Pt(size), bold, color
        return tb

    def _pic(self, s, path, x, y, maxw, maxh, center=True):
        iw, ih = Image.open(path).size
        sc = min(maxw / iw, maxh / ih)
        w, h = int(iw * sc), int(ih * sc)
        ox = (maxw - w) // 2 if center else 0
        s.shapes.add_picture(path, x + ox, y, w, h)
        return x + ox, y, w, h

    def _cover(self, s, path, x, y, w, h):
        """Fill box (x,y,w,h) with the photo, cropping to keep aspect (half/full bleed)."""
        iw, ih = Image.open(path).size
        pic = s.shapes.add_picture(path, x, y, w, h)
        box_r, img_r = w / h, iw / ih
        if img_r > box_r:
            c = (1 - box_r / img_r) / 2
            pic.crop_left = pic.crop_right = c
        else:
            c = (1 - img_r / box_r) / 2
            pic.crop_top = pic.crop_bottom = c
        return pic

    def _credit(self, s, x, w, text):
        self._rect(s, x, Inches(7.05), w, Inches(0.38), UR_DARK)
        self._text(s, x + Inches(0.08), Inches(7.05), w - Inches(0.1), Inches(0.38), text, 10, WHITE, anchor=MSO_ANCHOR.MIDDLE)

    def _caption(self, s, x, y, w, text, prefix="Figure"):
        self.counters[prefix] = self.counters.get(prefix, 0) + 1
        self._text(s, x, y, w, Inches(0.45), f"{prefix} {self.counters[prefix]}: {text}", 13, GREY, align=PP_ALIGN.CENTER)

    def _header(self, s, title, section=None, icon=None):
        self._rect(s, 0, 0, W, Inches(1.2), UR_BLUE)
        self._rect(s, 0, Inches(1.2), W, Inches(0.06), ACCENT)
        x0 = Inches(0.5)
        if icon and os.path.exists(ICON(icon, "white")):
            s.shapes.add_picture(ICON(icon, "white"), Inches(0.45), Inches(0.25), Inches(0.7), Inches(0.7))
            x0 = Inches(1.35)
        self._text(s, x0, Inches(0.1), Inches(10.2), Inches(1.0), title, 34, WHITE, True, anchor=MSO_ANCHOR.MIDDLE)
        if section:
            pill = self._rect(s, Inches(11.55), Inches(0.38), Inches(1.3), Inches(0.46), UR_DARK, MSO_SHAPE.ROUNDED_RECTANGLE)
            tf = pill.text_frame; tf.text = f"{getattr(self, 'tag', 'MP')} {section}"
            r = tf.paragraphs[0].runs[0]
            r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(14), True, WHITE
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        self._text(s, Inches(0.5), Inches(7.05), Inches(9), Inches(0.35), "University of Rwanda  ·  " + self.course, 11, GREY)
        self._text(s, Inches(12.1), Inches(7.05), Inches(0.75), Inches(0.35), str(self.n), 11, GREY, align=PP_ALIGN.RIGHT)

    def _bullets(self, s, items, x, y, w, h, size=22):
        tb = s.shapes.add_textbox(x, y, w, h)
        tf = tb.text_frame
        tf.word_wrap = True
        for i, it in enumerate(items):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.space_after = Pt(12)
            r1 = para.add_run(); r1.text = "▪  "
            r1.font.name, r1.font.size, r1.font.color.rgb = FONT, Pt(size), ACCENT
            r2 = para.add_run(); r2.text = it
            r2.font.name, r2.font.size, r2.font.color.rgb = FONT, Pt(size), TEXT

    # ------------------------------------------------------------ slide types
    def title(self, title, subtitle, hook, photo):
        s = self._slide(UR_DARK)
        self._cover(s, PHOTO(photo), Inches(7.6), 0, Inches(5.733), H)
        self._rect(s, Inches(7.6), 0, Inches(0.08), H, ACCENT)
        if os.path.exists(LOGO):
            self._pic(s, LOGO, Inches(0.7), Inches(0.5), Inches(3.2), Inches(1.4), center=False)
        self._text(s, Inches(0.7), Inches(2.0), Inches(6.6), Inches(2.1), title, 40 if len(title) <= 30 else 32, WHITE, True, anchor=MSO_ANCHOR.BOTTOM)
        self._text(s, Inches(0.7), Inches(4.2), Inches(6.6), Inches(0.9), subtitle, 20, UR_TINT)
        self._rect(s, Inches(0.7), Inches(5.25), Inches(1.6), Inches(0.06), ACCENT)
        self._text(s, Inches(0.7), Inches(5.45), Inches(6.6), Inches(1.0), hook, 20, WHITE)
        self._credit(s, Inches(7.68), Inches(5.65), PHOTO_CREDITS[photo])

    def section(self, number, title, question, photo, icon):
        s = self._slide(UR_BLUE)
        self._cover(s, PHOTO(photo), 0, 0, Inches(4.6), H)
        self._rect(s, Inches(4.6), 0, Inches(0.08), H, ACCENT)
        circ = self._rect(s, Inches(5.4), Inches(1.4), Inches(1.6), Inches(1.6), WHITE, MSO_SHAPE.OVAL)
        s.shapes.add_picture(ICON(icon), Inches(5.75), Inches(1.75), Inches(0.9), Inches(0.9))
        self._text(s, Inches(7.3), Inches(1.5), Inches(5.6), Inches(1.4), f"{getattr(self, 'sec_label', 'Mini Project')} {number}", 26, ACCENT, True, anchor=MSO_ANCHOR.MIDDLE)
        self._text(s, Inches(5.4), Inches(3.2), Inches(7.5), Inches(1.7), title, 38 if len(title) <= 32 else 30, WHITE, True, anchor=MSO_ANCHOR.BOTTOM)
        self._text(s, Inches(5.4), Inches(5.0), Inches(7.5), Inches(1.2), question, 22, UR_TINT)
        self._credit(s, 0, Inches(4.6), PHOTO_CREDITS[photo])

    def icon_cards(self, title, cards, section=None, icon=None):
        """Grid of up to 4 cards: (icon, heading, one-line text). Outline / method slides."""
        s = self._slide()
        self._header(s, title, section, icon)
        n = len(cards)
        cw = Inches(12.3 / n - 0.25)
        for i, (ic, hd, tx) in enumerate(cards):
            x = Inches(0.5) + i * (cw + Inches(0.25))
            self._rect(s, x, Inches(1.75), cw, Inches(4.9), UR_LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
            self._rect(s, x, Inches(1.75), cw, Inches(0.1), UR_BLUE)
            circ = self._rect(s, x + cw / 2 - Inches(0.75), Inches(2.2), Inches(1.5), Inches(1.5), UR_TINT, MSO_SHAPE.OVAL)
            s.shapes.add_picture(ICON(ic), x + cw / 2 - Inches(0.5), Inches(2.45), Inches(1.0), Inches(1.0))
            self._text(s, x + Inches(0.2), Inches(3.95), cw - Inches(0.4), Inches(0.9), hd, 22, UR_DARK, True, PP_ALIGN.CENTER)
            self._text(s, x + Inches(0.25), Inches(4.85), cw - Inches(0.5), Inches(1.7), tx, 17, TEXT, align=PP_ALIGN.CENTER)

    def bullets(self, title, items, section=None, icon=None, side_icon=None, image=None, caption=None):
        s = self._slide()
        self._header(s, title, section, icon)
        if image:
            self._bullets(s, items, Inches(0.5), Inches(1.7), Inches(5.6), Inches(5.2))
            x, y, w, h = self._pic(s, image, Inches(6.3), Inches(1.6), Inches(6.6), Inches(4.7))
            self._caption(s, Inches(6.3), y + h + Inches(0.05), Inches(6.6), caption)
        else:
            self._bullets(s, items, Inches(0.5), Inches(1.75), Inches(8.0), Inches(5.0), 24)
            self._rect(s, Inches(9.1), Inches(1.95), Inches(3.7), Inches(3.7), UR_LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
            s.shapes.add_picture(ICON(side_icon or icon), Inches(9.85), Inches(2.7), Inches(2.2), Inches(2.2))

    def diagram(self, title, path, caption, section=None, icon=None, takeaway=None):
        s = self._slide()
        self._header(s, title, section, icon)
        maxh = Inches(4.55) if takeaway else Inches(5.1)
        x, y, w, h = self._pic(s, path, Inches(0.7), Inches(1.5), Inches(11.9), maxh)
        self._caption(s, Inches(0.7), y + h + Inches(0.02), Inches(11.9), caption)
        if takeaway:
            bx = self._rect(s, Inches(0.5), Inches(6.42), Inches(12.3), Inches(0.58), UR_LIGHT)
            self._rect(s, Inches(0.5), Inches(6.42), Inches(0.12), Inches(0.58), ACCENT)
            self._text(s, Inches(0.8), Inches(6.42), Inches(11.9), Inches(0.58), takeaway, 18, UR_DARK, True, anchor=MSO_ANCHOR.MIDDLE)

    def code(self, title, path, func, notes, section=None, max_lines=16, size=None):
        """Real code from our script (dark editor card) + 3-4 explanation points."""
        s = self._slide()
        self._header(s, title, section, "code")
        funcs = func if isinstance(func, (list, tuple)) else [func]
        src = "\n\n".join(func_source(path, fn, max_lines) for fn in funcs)
        lines = [re.sub(r"\s{2,}#.*$", "", l) if len(l) > 62 else l for l in src.splitlines()]
        src = "\n".join(lines)
        longest = max(len(l) for l in lines)
        if size is None:  # largest size fitting 7.4in x 4.3in (Courier ~0.6em wide)
            size = max(11, int(min(20, 7.4 * 72 / (0.6 * longest), 4.3 * 72 / (1.18 * len(lines)))))
        func = "(), ".join(funcs)
        self._rect(s, Inches(0.5), Inches(1.6), Inches(7.9), Inches(5.0), CODE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
        for i, c in enumerate(["FF5F56", "FFBD2E", "27C93F"]):
            self._rect(s, Inches(0.75 + i * 0.28), Inches(1.78), Inches(0.16), Inches(0.16), hexrgb(c), MSO_SHAPE.OVAL)
        self._text(s, Inches(1.7), Inches(1.68), Inches(6.5), Inches(0.35), os.path.basename(path), 12, hexrgb("9CA3AF"), font=MONO)
        tb = s.shapes.add_textbox(Inches(0.7), Inches(2.1), Inches(7.6), Inches(4.4))
        tf = tb.text_frame; tf.word_wrap = True
        kw = re.compile(r"\b(def|return|if|else|elif|for|while|in|not|and|or|import|raise|break|None|True|False|class)\b")
        for i, line in enumerate(src.splitlines()):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            pos = 0
            code_part, _, comment = line.partition("#") if "#" in line and '"#' not in line else (line, "", "")
            for m in kw.finditer(code_part):
                self._run(para, code_part[pos:m.start()], size, "E5E7EB")
                self._run(para, m.group(), size, "F2A65A", True)
                pos = m.end()
            self._run(para, code_part[pos:], size, "E5E7EB")
            if comment:
                self._run(para, "#" + comment, size, "7FB3C8")
        self._text(s, Inches(8.75), Inches(1.65), Inches(4.2), Inches(0.5), "What it does", 22, UR_BLUE, True)
        self._bullets(s, notes, Inches(8.75), Inches(2.25), Inches(4.2), Inches(4.4), 20)
        self._caption(s, Inches(0.5), Inches(6.62), Inches(7.9), f"{func}() in {os.path.basename(path)}", "Code")

    def _run(self, para, text, size, color, bold=False):
        if not text:
            return
        r = para.add_run(); r.text = text
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = MONO, Pt(size), bold, hexrgb(color)

    def figure(self, title, path, caption, section=None, icon=None, takeaway=None):
        self.diagram(title, path, caption, section, icon, takeaway)

    def table(self, title, header, rows, section=None, caption=None, col_w=None, size=17, icon=None, takeaway=None):
        s = self._slide()
        self._header(s, title, section, icon)
        t = s.shapes.add_table(len(rows) + 1, len(header), Inches(0.5), Inches(1.65), Inches(12.3), Inches(0.5) * (len(rows) + 1)).table
        if col_w:
            for i, cw in enumerate(col_w):
                t.columns[i].width = Inches(cw)
        for j, hd in enumerate(header):
            self._cell(t.cell(0, j), hd, size, True, WHITE, UR_BLUE)
        for i, row in enumerate(rows, 1):
            for j, v in enumerate(row):
                self._cell(t.cell(i, j), str(v), size, j == 0, TEXT, UR_LIGHT if i % 2 == 0 else WHITE)
        if takeaway:
            ty = Inches(1.65) + Inches(0.5) * (len(rows) + 1) + Inches(0.5)
            self._rect(s, Inches(0.5), ty, Inches(12.3), Inches(1.0), UR_LIGHT)
            self._rect(s, Inches(0.5), ty, Inches(0.12), Inches(1.0), ACCENT)
            s.shapes.add_picture(ICON("bolt"), Inches(0.85), ty + Inches(0.2), Inches(0.6), Inches(0.6))
            self._text(s, Inches(1.65), ty, Inches(11.0), Inches(1.0), takeaway, 20, UR_DARK, True, anchor=MSO_ANCHOR.MIDDLE)
        if caption:
            self._caption(s, Inches(0.5), Inches(6.5), Inches(12.3), caption, "Table")

    def _cell(self, c, text, size, bold, color, fill):
        c.fill.solid(); c.fill.fore_color.rgb = fill
        c.text = text
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        for para in c.text_frame.paragraphs:
            for r in para.runs:
                r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), bold, color

    def palette(self):
        s = self._slide()
        self._header(s, "Design: University of Rwanda colours", None, "target")
        x, y, w, h = self._pic(s, DIAG("ur_colour_wheel.png"), Inches(0.6), Inches(1.5), Inches(12.1), Inches(4.9))
        self._caption(s, Inches(0.6), y + h, Inches(12.1), "Colour wheel & palette. UR Blue #00628B and UR Dark from ur.ac.rw; amber accent = split-complement")

    def references(self, refs):
        s = self._slide()
        self._header(s, "References", None, "file-certificate")
        self._text(s, Inches(0.5), Inches(1.5), Inches(12.3), Inches(5.4), [f"[{i}] {r}" for i, r in enumerate(refs, 1)], 16, spacing=8)

    def closing(self, points, photo):
        s = self._slide(UR_DARK)
        self._cover(s, PHOTO(photo), Inches(8.8), 0, Inches(4.533), H)
        self._rect(s, Inches(8.8), 0, Inches(0.08), H, ACCENT)
        self._text(s, Inches(0.7), Inches(0.6), Inches(7.8), Inches(1.0), "Conclusions", 40, WHITE, True)
        self._rect(s, Inches(0.7), Inches(1.6), Inches(1.6), Inches(0.06), ACCENT)
        for i, (ic, p) in enumerate(points):
            y = Inches(2.0 + i * 1.0)
            s.shapes.add_picture(ICON(ic, "white"), Inches(0.75), y + Inches(0.08), Inches(0.55), Inches(0.55))
            self._text(s, Inches(1.55), y, Inches(7.0), Inches(0.75), p, 22, WHITE, anchor=MSO_ANCHOR.MIDDLE)
        self._text(s, Inches(0.7), Inches(6.35), Inches(7.8), Inches(0.7), "Thank you — questions?", 26, ACCENT, True)
        self._credit(s, Inches(8.88), Inches(4.45), PHOTO_CREDITS[photo])

    def save(self, path):
        self.p.save(path)
        print("saved", os.path.relpath(path, ROOT), "slides:", self.n)


# =====================================================================  MOBILE COMMS
def mc():
    b = os.path.join(ROOT, "MC_Mobile_Communications")
    f = lambda *a: os.path.join(b, *a)
    auth, ids, mat, prv = (f("mp5_1_auth_ids", "auth_sim.py"), f("mp5_1_auth_ids", "ids_sim.py"),
                           f("mp5_2_malware_matrix", "malware_matrix.py"), f("mp5_3_privacy_checklist", "privacy_checker.py"))
    d = Deck("Mobile Communications · Unit 5 Mini Projects")
    d.title("Securing the Mobile Network", "Mobile Communications — Unit 5 Mini Projects 5.1 · 5.2 · 5.3",
            "Can an eavesdropper who sees every message still not log in as you?", "cell_tower.jpg")
    d.icon_cards("Outline", [("shield-lock", "5.1 Authentication", "AKA-style challenge-response + signaling IDS"),
                             ("bug", "5.2 Malware", "Real cases mapped to OS / store / MDM controls"),
                             ("gavel", "5.3 Privacy", "Checklist tool: GDPR, CCPA, LGPD, DPDP"),
                             ("code", "Python 3", "Simulations, charts, reproducible outputs")], icon="checklist")
    # ---------------- 5.1
    d.section("5.1", "Mutual Authentication & Signaling IDS", "Why can't a captured challenge/response be reused?", "cell_tower.jpg", "shield-lock")
    d.diagram("How the protocol works", DIAG("mc_aka_sequence.png"), "Challenge-response modelled on GSM A3/A8 and AKA [1]. Source: authors",
              "5.1", "key", "K never crosses the air; a new RAND makes the old RES worthless")
    d.code("Core of the protocol", auth, ["compute_response", "derive_session_key"], [
        "HMAC-SHA256: keyed one-way function", "Separate label for session key", "RES and session key are independent", "Mirrors AKA's RES vs CK/IK [1]"], "5.1")
    d.code("Authentication check", auth, "verify", ["Network recomputes XRES locally", "compare_digest: constant-time compare",
                                                    "Session key only after success"], "5.1")
    d.table("Result: authentication & forgery", ["Scenario", "Outcome"],
            [["Legitimate RES vs XRES", "Match ✓ (compare_digest)"], ["Session keys on both sides", "Identical ✓, never on channel"],
             ["Replay old RES on RAND2", "Rejected ✗"], ["Guess K by inspection", "Rejected ✗"],
             ["Reused RAND (Lab 1)", "Rejected — RAND tracking (≈ SQN)"], ["Rogue base station (Lab 3)", "Device rejects bad network token"]],
            "5.1", "auth_sim.py console output", takeaway="Only the holder of K can answer a fresh challenge", col_w=[5.4, 6.9], size=19, icon="lock-access")
    d.bullets("Simplified vs real 5G AKA", ["No SUCI identity concealment", "No MILENAGE / TUAK algorithms",
                                           "No SQN, AK, re-sync (AUTS)", "No key hierarchy (KAUSF → KgNB)",
                                           "No ciphering of user traffic"], "5.1", "alert-triangle")
    d.diagram("Signaling-plane IDS pipeline", DIAG("mc_ids_pipeline.png"), "Rule-based detector over a synthetic signaling log. Source: authors",
              "5.1", "radar-2", "Telecom-aware rules: a subscriber can't be in Rwanda and the USA 20 minutes apart")
    d.code("Implausible-travel rule", ids, "travel_minutes", ["Same region: ≥ 120 min to travel", "Different continent: ≥ 480 min",
                                                             "Faster than this → flagged"], "5.1")
    d.table("IDS detections", ["Rule", "Injected anomaly", "Detected"],
            [["Implausible travel", "RW→US in 20 min; KE→FR in 300 min", "2 / 2"], ["Schema", "Missing country; 'sms_flood'", "2 / 2"],
             ["Auth rate (> 5 in 10 min)", "12 auth_request burst", "1 / 1"], ["Non-monotonic time", "Out-of-order timestamp", "1 / 1"],
             ["Total (620 events)", "6 injected", "TP 6 · FP 0 · FN 0"]], "5.1", "ids_sim.py, seed 7", takeaway="All 6 injected anomalies caught with zero false alarms", col_w=[3.7, 5.6, 3.0], size=19, icon="radar-2")
    d.figure("Tuning the travel threshold", f("mp5_1_auth_ids", "ids_threshold_tuning.png"),
             "Travel-rule FP/FN vs threshold factor, 5,000-event log. Source: ids_sim.py", "5.1", "chart-line",
             "Too strict → missed trips (FN); too loose → flagged travellers (FP)")
    # ---------------- 5.2
    d.section("5.2", "Malware Taxonomy & Control Matrix", "Which defence layer actually stops each malware type?", "smartphone.jpg", "bug")
    d.table("Case studies", ["Category", "Real case", "Vector"],
            [["Spyware", "Pegasus [2]", "Zero-click iMessage exploit"], ["Banking trojan", "Anatsa [3]", "Play-store dropper"],
             ["Ransomware", "Simplocker [4]", "Sideloaded apps"], ["SMS fraud", "Joker / Bread [5]", "Obfuscated Play apps"],
             ["Botnet", "BADBOX 2.0 [6]", "Backdoored firmware"], ["Adware", "HiddenAds [7]", "Icon-hiding games"]],
            "5.2", "Documented cases per Section 5.5 category", takeaway="Every category grounded in a real, publicly documented case", col_w=[3.0, 3.6, 5.7], size=19, icon="spy")
    d.diagram("Defence in depth", DIAG("mc_defence_layers.png"), "Three control layers around the device and the main layer per case. Source: authors",
              "5.2", "shield-lock")
    d.code("Matrix as data", mat, "main", ["Each case = one dict row", "Exports CSV + Markdown", "Draws the effectiveness heat-map"],
           "5.2", max_lines=14)
    d.figure("Control effectiveness by layer", f("mp5_2_malware_matrix", "control_effectiveness.png"),
             "Qualitative effectiveness 0–3 per layer. Source: malware_matrix.py", "5.2", "chart-dots",
             "No app-store control against zero-click spyware or firmware botnets")
    # ---------------- 5.3
    d.section("5.3", "Privacy-Compliance Checklist", "Does one app satisfy GDPR, CCPA/CPRA, LGPD and DPDP?", "smartphone.jpg", "gavel")
    d.diagram("How the checker works", DIAG("mc_privacy_flow.png"), "Declared practices → one rule function per framework [8]. Source: authors",
              "5.3", "checklist", "FitPulse: hypothetical fitness app with 7 data practices")
    d.code("GDPR rule set", prv, "check_gdpr", ["G1 affirmative lawful basis", "G2 explicit opt-in for sensitive data",
                                                "G3 storage limitation", "G4 sharing needs consent"], "5.3")
    d.figure("Gap analysis result", f("mp5_3_privacy_checklist", "compliance_chart.png"),
             "Gaps per framework for FitPulse. Source: privacy_checker.py", "5.3", "chart-line",
             "Bundled consent for location & biometrics fails every framework")
    d.bullets("Prioritised remediation", ["Separate opt-in before GPS + biometrics", "'Do Not Sell or Share' link",
                                         "Retention ≤ 365 days", "Name DPO / encarregado + grievance officer",
                                         "Plain-language notice"], "5.3", "checklist")
    d.closing([("key", "Secret never leaves the SIM"), ("radar-2", "Signaling IDS needs telecom-aware rules"),
               ("shield-lock", "Layered OS / store / MDM controls"), ("world", "One app ≠ one privacy rulebook")], "cell_tower.jpg")
    d.references(["University of Rwanda (2026) Mobile Communications Unit 5 Lecture Notes, §5.2–5.3.",
                  "Citizen Lab (2021) FORCEDENTRY: NSO Group iMessage zero-click exploit. https://citizenlab.ca/2021/09/forcedentry-nso-group-imessage-zero-click-exploit-captured-in-the-wild/",
                  "ThreatFabric (2023) Anatsa trojan returns. https://www.threatfabric.com/blogs/anatsa-trojan-returns-targeting-europe-and-expanding-its-reach",
                  "ESET WeLiveSecurity (2014) ESET analyzes Simplocker. https://www.welivesecurity.com/2014/06/04/simplocker/",
                  "Google Security Blog (2020) PHA family highlights: Bread (and friends). https://security.googleblog.com/2020/01/pha-family-highlights-bread-and-friends.html",
                  "HUMAN Satori Threat Intelligence (2025) BADBOX 2.0 disruption.",
                  "McAfee Mobile Research (2022) HiddenAds family reports.",
                  "University of Rwanda (2026) Mobile Communications Unit 5 Lecture Notes, §5.5–5.7.",
                  "Images: Wikimedia Commons (CC BY-SA, credited on slides); icons: Tabler Icons (MIT); logo & colours: ur.ac.rw."])
    d.save(f("MC_Unit5_Presentation.pptx"))


# =====================================================================  REAL-TIME SYSTEMS
def rts():
    b = os.path.join(ROOT, "RTS_Real_Time_Systems")
    f = lambda *a: os.path.join(b, *a)
    rel, nmr, cp = f("mp5_1_tmr_watchdog", "reliability_sim.py"), f("mp5_2_montecarlo_nmr", "nmr_sweep.py"), f("mp5_3_checkpointing", "checkpoint_sim.py")
    d = Deck("Real-Time Systems · Unit 5 Mini Projects")
    d.title("Surviving Faults on a Deadline", "Real-Time Systems — Unit 5 Mini Projects 5.1 · 5.2 · 5.3",
            "Is three times the hardware always three times safer?", "server_room.jpg")
    d.icon_cards("Outline", [("cpu", "5.1 TMR + watchdog", "MTBF vs MTTR: two independent levers"),
                             ("chart-dots", "5.2 Monte Carlo", "Simplex vs TMR / 5MR / 7MR sweep"),
                             ("device-floppy", "5.3 Checkpointing", "Best interval vs overhead and rework"),
                             ("code", "Python 3", "Seeded, reproducible simulations")], icon="checklist")
    # ---------------- 5.1
    d.section("5.1", "TMR, Reliability Metrics & Watchdog", "Raise MTBF or cut MTTR — which lever helps more?", "server_room.jpg", "cpu")
    d.diagram("Triple modular redundancy", DIAG("rts_tmr_block.png"), "TMR with majority voter, Section 5.1 [1]. Source: authors", "5.1", "cpu",
              "One faulty module is masked; two at once fail the system")
    d.code("Fault model: transient vs permanent", rel, "simulate_module", ["Hour-by-hour random draw",
                                                                          "Transient: down 1 h, self-clears", "Permanent: down until repair (48 h)"],
           "5.1", max_lines=17)
    d.code("Majority voter", rel, "tmr_trial", ["Three independently seeded modules", "System up if ≥ 2 of 3 up",
                                                "Counts up→down transitions = failures"], "5.1")
    d.table("Empirical vs analytical MTBF (λ = 0.001/h)", ["Config", "Fault", "Empirical", "Analytical", "Deviation"],
            [["Simplex", "transient", "996 h", "1,000 h", "−0.4 %"], ["TMR", "transient", "461,538 h*", "333,333 h", "+38 %"],
             ["Simplex", "permanent", "1,057 h", "1,000 h", "+5.7 %"], ["TMR", "permanent", "4,178 h", "3,509 h", "+19 %"]],
            "5.1", "reliability_sim.py, 200k h × 30 trials, seed 42. *only 13 failures → stochastic variance", takeaway="TMR multiplies MTBF ~4× (permanent faults) and >400× (transient faults)", size=19, icon="chart-dots")
    d.diagram("How the watchdog measures MTTR", DIAG("rts_watchdog_timeline.png"), "Missed heartbeat → forced restart (time redundancy). Source: authors",
              "5.1", "heartbeat")
    d.figure("Watchdog: the MTTR lever", f("mp5_1_tmr_watchdog", "watchdog_tradeoff.png"),
             "Availability and false-restart rate vs timeout. Source: reliability_sim.py", "5.1", "alarm",
             "Shorter timeout → higher availability, but more false restarts")
    d.bullets("Lab task findings", ["Diverse rates: two weakest modules dominate", "Unbounded voter: 1.8 % deadline misses",
                                    "False restarts: 22 % at 2, 0.5 % at 10", "Diminishing returns below MTTR ≈ 5–10 h"],
              "5.1", "bolt", image=f("mp5_1_tmr_watchdog", "availability_vs_mttr.png"), caption="Availability vs MTTR, MTBF = 1000 h. Source: simulation")
    # ---------------- 5.2
    d.section("5.2", "Monte Carlo NMR Sweep", "Where does extra redundancy stop paying off?", "server_room.jpg", "chart-dots")
    d.code("Generic K-of-N voter", nmr, "system_lifetime", ["Exponential permanent + Poisson transient faults",
                                                            "Events processed in time order", "Fails when < K modules correct"], "5.2", max_lines=17)
    d.code("Statistical rigour", nmr, "mean_ci", ["95 % CI = mean ± 1.96·s/√n", "Add 2,000 trials until CI < 3 % of mean",
                                                  "Trial count justified, not arbitrary"], "5.2")
    d.figure("Mission reliability across the sweep", f("mp5_2_montecarlo_nmr", "reliability_sweep.png"),
             "R(1000 h) vs per-module λ; dots = simulation, lines = model. Source: nmr_sweep.py", "5.2", "chart-line",
             "Crossover at R_module = 0.5: beyond it, NMR is worse than simplex [2]")
    d.figure("Cost vs benefit", DIAG("rts_nmr_cost.png"), "Failure probability vs hardware cost, worked values from lecture notes §5.10 [2]",
             "5.2", "target", "Each extra pair of modules buys less: 9.5 % → 2.5 % → 0.8 %")
    d.table("Recommended configuration", ["λ (/h)", "Simplex", "TMR", "5MR", "Recommendation"],
            [["1e-4", "0.906", "0.982", "0.998", "TMR (5MR if SIL needs < 1 %)"], ["5e-4", "0.607", "0.721", "0.800", "TMR + scheduled repair"],
             ["2e-3", "0.137", "0.085", "0.059", "No NMR — better parts / repair"]],
            "5.2", "Empirical mission reliability; hardware cost 1×, 3×, 5×", takeaway="More modules only pay off while each module is still reliable", col_w=[1.6, 1.8, 1.8, 1.8, 5.3], size=19, icon="git-compare")
    # ---------------- 5.3
    d.section("5.3", "Checkpoint & Rollback Recovery", "How often should a long task save its state?", "server_room.jpg", "device-floppy")
    d.diagram("Checkpoint trade-off", DIAG("rts_checkpoint_timeline.png"), "Checkpoint, fault, rollback and recovery on one timeline. Source: authors",
              "5.3", "refresh")
    d.code("Discrete-event simulator", cp, "run_with_checkpointing", ["Geometric time-to-fault (p = 1/MTBF)",
                                                                       "Segment + checkpoint or fault + rollback", "Returns completion time and faults"],
           "5.3", max_lines=17)
    d.figure("Completion time vs interval", f("mp5_3_checkpointing", "completion_vs_interval.png"),
             "Mean completion ±95 % CI; dotted = Young √(2CM) [3]. Source: checkpoint_sim.py", "5.3", "chart-line",
             "U-shaped cost: checkpoint overhead vs rework")
    d.table("Optimal interval vs MTBF", ["MTBF", "Empirical optimum", "Flat region", "Young √(2CM) [3]"],
            [["500", "60", "60–80", "71"], ["1,000", "100", "80–120", "100"], ["2,000", "120", "120–200", "141"], ["5,000", "200", "150–300", "224"]],
            "5.3", "checkpoint_sim.py, 400 trials per point", takeaway="Optimum shrinks with MTBF, close to Young’s √(2CM)", size=20, icon="clock")
    d.bullets("Recommendation memo", ["MTBF 1000 → checkpoint every 100 units", "Overhead budget 5 %, bounded [1]",
                                      "Mean finish ≈ 11,200 < 14,000 deadline", "Re-tune as √MTBF changes"], "5.3", "device-floppy")
    d.closing([("cpu", "TMR raises MTBF; watchdog cuts MTTR"), ("chart-dots", "NMR only helps while R_module > 0.5"),
               ("clock", "Redundancy overhead must be bounded"), ("device-floppy", "Checkpoint interval ≈ √(2·C·MTBF)")], "server_room.jpg")
    d.references(["University of Rwanda (2026) Real-Time Systems Unit 5 Lecture Notes, §5.1 Fault Tolerance, §5.2 Reliability Metrics.",
                  "University of Rwanda (2026) Real-Time Systems Unit 5 Lecture Notes, §5.10 Worked Reliability Calculations.",
                  "Young, J. W. (1974) A first order approximation to the optimum checkpoint interval. Communications of the ACM, 17(9), 530–531.",
                  "Koren, I. & Krishna, C. M. (2020) Fault-Tolerant Systems (2nd ed.). Morgan Kaufmann.",
                  "Images: Wikimedia Commons (CC BY-SA, credited on slides); icons: Tabler Icons (MIT); logo & colours: ur.ac.rw."])
    d.save(f("RTS_Unit5_Presentation.pptx"))


if __name__ == "__main__":
    # The long 24-slide decks above (mc/rts) were replaced by short demo decks (project_decks.py)
    # and full teaching decks (teach_decks.py). Running this file builds both.
    import project_decks
    import teach_decks
    project_decks.mc_project()
    project_decks.rts_project()
    teach_decks.mc_notes()
    teach_decks.rts_notes()
