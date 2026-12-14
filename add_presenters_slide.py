"""Insert the 'Presented by' slide as slide 2 of the existing Unit 5 decks (MC and RTS), in place.

The RTS decks were edited by hand in PowerPoint after they were generated (demo screenshots, extra
results slides), so rebuilding them with build_decks.py would lose that work. This script opens
each saved deck, adds the team slide with the same AnimDeck layout the generators use, moves it
to position 2 and renumbers the slide-number footers. Decks that already have the slide are skipped.

Run: .venv/bin/python add_presenters_slide.py
"""
import copy
import os

from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.util import Inches

from build_decks import ROOT
from deck_kit import AnimDeck
from team_members import PRESENTERS_NOTE, PRESENTERS_TITLE, TEAM

MC = os.path.join(ROOT, "MC_Mobile_Communications")
RTS = os.path.join(ROOT, "RTS_Real_Time_Systems")
DECKS = [
    (os.path.join(MC, "MC_Unit5_Teaching_Notes.pptx"), "Mobile Communications · Unit 5 Teaching Notes", True),
    (os.path.join(MC, "MC_Unit5_Presentation.pptx"), "Mobile Communications · Unit 5 Mini Projects", False),
    (os.path.join(RTS, "RTS_Unit5_Teaching_Notes.pptx"), "Real-Time Systems · Unit 5 Teaching Notes", True),
    (os.path.join(RTS, "RTS_Unit5_Presentation.pptx"), "Real-Time Systems · Unit 5 Mini Projects", False),
]


def slide_texts(slide: object) -> list[str]:
    """Return the stripped text of every text shape on a slide."""
    return [sh.text_frame.text.strip() for sh in slide.shapes if sh.has_text_frame]


def has_presenters(prs: Presentation) -> bool:
    """True if the deck already contains the 'Presented by' slide."""
    return any(PRESENTERS_TITLE in slide_texts(s) for s in prs.slides)


def move_slide(prs: Presentation, old: int, new: int) -> None:
    """Move the slide at index `old` to index `new` (0-based)."""
    ids = prs.slides._sldIdLst
    entry = list(ids)[old]
    ids.remove(entry)
    ids.insert(new, entry)


def is_page_number(shape: object) -> bool:
    """True for the bottom-right slide-number textbox written by Deck._header."""
    return (shape.has_text_frame and shape.text_frame.text.strip().isdigit()
            and abs(shape.left - Inches(12.1)) < Inches(0.05)
            and abs(shape.top - Inches(7.05)) < Inches(0.05))


def renumber(prs: Presentation) -> int:
    """Set every slide-number footer to the slide's real position; return how many changed."""
    changed = 0
    for pos, slide in enumerate(prs.slides, 1):
        for shape in filter(is_page_number, slide.shapes):
            para = shape.text_frame.paragraphs[0]
            if para.runs[0].text != str(pos):
                para.runs[0].text = str(pos)
                changed += 1
            for extra in para.runs[1:]:
                extra.text = ""
    return changed


def set_notes(prs: Presentation, slide: object, text: str) -> None:
    """Write speaker notes, copying the notes placeholders from slide 2 if the new notes page has none.

    The PowerPoint-saved notes master has no placeholders, so python-pptx creates an empty notes page."""
    notes = slide.notes_slide
    if notes.notes_text_frame is None:
        template = prs.slides[1].notes_slide.shapes._spTree
        for sp in template.iterchildren(qn("p:sp")):
            notes.shapes._spTree.append(copy.deepcopy(sp))
    notes.notes_text_frame.text = text


def add_to_deck(path: str, course: str, teaching: bool) -> None:
    """Add the presenter slide at position 2 of one deck and save it in place."""
    prs = Presentation(path)
    if has_presenters(prs):
        print(f"skip   {os.path.relpath(path, ROOT)}: already has '{PRESENTERS_TITLE}'")
        return
    deck = AnimDeck(course, teaching=teaching)
    deck.p, deck.n = prs, 1
    slide = deck.presenters(PRESENTERS_TITLE, TEAM)
    deck._write_anim(slide, [])          # Fade transition like every other slide, no click animations
    if teaching:
        set_notes(prs, slide, PRESENTERS_NOTE)
    move_slide(prs, len(prs.slides) - 1, 1)
    fixed = renumber(prs)
    prs.save(path)
    print(f"saved  {os.path.relpath(path, ROOT)}: {len(prs.slides)} slides, {fixed} slide numbers updated")


if __name__ == "__main__":
    for deck_path, deck_course, is_teaching in DECKS:
        add_to_deck(deck_path, deck_course, is_teaching)
