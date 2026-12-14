"""Create a DOCX guide for the Unit 5 real-time systems projects."""
from pathlib import Path
from typing import Iterable, Sequence

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent
RTS = ROOT / "RTS_Real_Time_Systems"
OUT = ROOT / "RTS_Unit5_Real_Time_Systems_Explainer.docx"
NAVY = RGBColor(31, 78, 121)
TEAL = RGBColor(17, 122, 101)
DARK = RGBColor(38, 50, 56)
LIGHT_BLUE = "D9EAF7"
LIGHT_TEAL = "DDF2EC"
LIGHT_YELLOW = "FFF2CC"
LIGHT_GREY = "F2F2F2"


def set_cell_shading(cell: object, fill: str) -> None:
    """Set the background color of a table cell."""
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell: object, top: int = 90, start: int = 110,
                     bottom: int = 90, end: int = 110) -> None:
    """Set readable inner margins for one table cell."""
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    margins = tc_pr.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        tc_pr.append(margins)
    for side, value in (("top", top), ("start", start),
                        ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_text(cell: object, text: str, bold: bool = False,
                  color: RGBColor = DARK, size: int = 9) -> None:
    """Replace a cell's content with consistently styled text."""
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.color.rgb = color
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell)


def add_table(doc: Document, headers: Sequence[str], rows: Sequence[Sequence[str]],
              widths: Sequence[float] | None = None,
              header_fill: str = LIGHT_BLUE) -> object:
    """Add a formatted table with a colored header row."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        set_cell_text(cell, header, bold=True, color=NAVY, size=9)
        set_cell_shading(cell, header_fill)
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            set_cell_text(cells[index], str(value), size=8.5)
            if len(table.rows) % 2 == 0:
                set_cell_shading(cells[index], "FAFAFA")
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_bullets(doc: Document, items: Iterable[str], level: int = 0) -> None:
    """Add a short list using the document's bullet style."""
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
        paragraph.paragraph_format.space_after = Pt(3)
        paragraph.add_run(item)


def add_numbered(doc: Document, items: Iterable[str]) -> None:
    """Add a numbered list using the document's numbering style."""
    for item in items:
        paragraph = doc.add_paragraph(style="List Number")
        paragraph.paragraph_format.space_after = Pt(3)
        paragraph.add_run(item)


def add_callout(doc: Document, title: str, text: str, fill: str = LIGHT_YELLOW) -> None:
    """Add a highlighted explanation box with a title and body text."""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    set_cell_margins(cell, top=130, start=150, bottom=130, end=150)
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(3)
    title_run = paragraph.add_run(title)
    title_run.bold = True
    title_run.font.color.rgb = NAVY
    title_run.font.size = Pt(10)
    body = cell.add_paragraph(text)
    body.paragraph_format.space_after = Pt(0)
    for run in body.runs:
        run.font.size = Pt(9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_figure(doc: Document, path: Path, caption: str, explanation: str) -> None:
    """Insert a centered project image with a caption and reading note."""
    if not path.exists():
        raise FileNotFoundError(path)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(str(path), width=Inches(6.15))
    caption_paragraph = doc.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_run = caption_paragraph.add_run(caption)
    caption_run.italic = True
    caption_run.font.size = Pt(8.5)
    caption_run.font.color.rgb = NAVY
    note = doc.add_paragraph()
    note.paragraph_format.left_indent = Inches(0.25)
    note.paragraph_format.right_indent = Inches(0.25)
    note.paragraph_format.space_after = Pt(6)
    note_run = note.add_run("How to read it: ")
    note_run.bold = True
    note_run.font.color.rgb = TEAL
    note.add_run(explanation)


def add_page_number(paragraph: object) -> None:
    """Add a PAGE field to a footer paragraph."""
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("Page ")
    run.font.size = Pt(8)
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def configure_document(doc: Document) -> None:
    """Configure page layout, fonts, colors, and header/footer."""
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = DARK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.08
    for name, size, color in (("Title", 27, NAVY), ("Heading 1", 18, NAVY),
                              ("Heading 2", 13, TEAL), ("Heading 3", 11, NAVY)):
        style = doc.styles[name]
        style.font.name = "Aptos Display" if name == "Title" else "Aptos"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(12 if name != "Title" else 0)
        style.paragraph_format.space_after = Pt(6)
    header = section.header.paragraphs[0]
    header.text = "REAL-TIME SYSTEMS | UNIT 5 EXPLAINER"
    header.runs[0].font.size = Pt(8)
    header.runs[0].font.color.rgb = NAVY
    add_page_number(section.footer.paragraphs[0])


def add_title_page(doc: Document) -> None:
    """Create the title page and a short reader guide."""
    doc.add_paragraph().paragraph_format.space_after = Pt(25)
    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Real-Time Systems")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Unit 5 notes and mini-projects explained")
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = TEAL
    guide = doc.add_paragraph()
    guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    guide.add_run("A clear guide for team discussion").italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(12)
    add_callout(doc, "Main idea", "A real-time system must produce the correct result before its deadline. The three projects show how hardware redundancy, fast recovery, and checkpointing can help when faults happen.", LIGHT_BLUE)
    doc.add_paragraph().paragraph_format.space_after = Pt(10)
    add_table(doc, ["Project", "Main question", "Main tool"], [
        ("5.1", "How can copies and a watchdog improve reliability?", "TMR voting, MTBF, MTTR, availability"),
        ("5.2", "When is more redundancy worth its cost?", "Monte Carlo NMR sweep"),
        ("5.3", "How often should a task save its progress?", "Checkpoint and rollback simulation"),
    ], widths=[0.7, 3.1, 2.25], header_fill=LIGHT_TEAL)
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.add_run("Prepared from the Unit 5 real-time systems materials and generated project results.\n").font.size = Pt(9)
    note.add_run("December 2026").font.size = Pt(9)
    doc.add_page_break()


def add_contents(doc: Document) -> None:
    """Add a simple contents page that helps a teammate navigate the guide."""
    doc.add_heading("How to use this guide", level=1)
    doc.add_paragraph("Read Sections 1–3 first. They explain the vocabulary and formulas. Then use the project sections to understand what the Python programs do, why the results matter, and what limits the conclusions.")
    add_numbered(doc, [
        "Real-time systems in simple words",
        "Important fault-tolerance ideas and formulas",
        "The three ways these projects recover from faults",
        "Project 5.1: TMR, MTBF, MTTR, and watchdog recovery",
        "Project 5.2: Monte Carlo comparison of Simplex, TMR, 5MR, and 7MR",
        "Project 5.3: Checkpointing and rollback recovery",
        "Comparing the projects and explaining them to a teammate",
        "Limitations, glossary, and source files",
    ])
    add_callout(doc, "A useful sentence for discussion", "The design goal is not simply to stop every fault. The goal is to keep giving a correct answer on time, or to recover before the deadline is missed.", LIGHT_YELLOW)


def add_foundations(doc: Document) -> None:
    """Add definitions and formulas needed for the project sections."""
    doc.add_heading("1. Real-time systems in simple words", level=1)
    doc.add_paragraph("A real-time system is a computer system that must respond within a time limit. The result must be correct, but it must also arrive on time. A late answer may be as harmful as a wrong answer.")
    add_bullets(doc, [
        "A car braking controller must react before the car reaches an obstacle.",
        "An aircraft control computer must calculate control actions at regular times.",
        "A robot controller must send motor commands before the next movement step.",
        "An industrial protection system may need to shut down a machine quickly after a dangerous reading.",
    ])
    add_callout(doc, "Remember", "Correctness has two parts: the value is right, and the value is ready before the deadline.", LIGHT_TEAL)
    doc.add_heading("2. Faults, failures, and recovery", level=1)
    doc.add_paragraph("A fault is a problem inside a component. A failure happens when the system can no longer provide the service it promises. These terms are related, but they are not identical.")
    add_table(doc, ["Term", "Meaning", "Example in this unit"], [
        ("Transient fault", "A short problem that clears by itself.", "A bit flip or short upset."),
        ("Intermittent fault", "A problem that appears again under some conditions.", "A fault caused by heat or vibration."),
        ("Permanent fault", "A problem that continues until repair or replacement.", "A failed module stays down."),
        ("Redundancy", "Extra copies or resources that can continue the work.", "Three modules with a majority voter."),
        ("Recovery", "Actions that return the system to useful service.", "Restarting a hung task or rolling back."),
    ], widths=[1.25, 3.0, 1.8])
    doc.add_heading("3. The main measures", level=1)
    add_table(doc, ["Measure", "Plain meaning", "Formula or unit"], [
        ("Reliability R(t)", "Probability that the system works without failure until time t.", "R(t) = e^(-λt) for a simple constant-rate model."),
        ("MTBF", "Mean Time Between Failures. It describes how often failures occur.", "Approximately 1 / λ; measured in hours or work units."),
        ("MTTR", "Mean Time To Repair or Recover. It describes how long recovery takes.", "Detection + diagnosis + restart/repair time."),
        ("Availability A", "The fraction of time the system is working.", "A = MTBF / (MTBF + MTTR)."),
        ("λ (lambda)", "The failure rate of one module.", "Failures per hour or failures per work unit."),
    ], widths=[1.25, 3.0, 1.8])
    doc.add_paragraph("The formulas are simple models. For example, an MTBF of 1,000 hours does not mean the next failure will happen exactly after 1,000 hours. It means that 1,000 hours is the average scale in this model.")
    add_callout(doc, "Two different improvement levers", "Redundancy mainly increases MTBF because the system can tolerate some failed parts. Faster detection and repair mainly reduce MTTR, so the system stays unavailable for less time.", LIGHT_BLUE)


def add_project_51(doc: Document) -> None:
    """Add the explanation and results for Project 5.1."""
    doc.add_page_break()
    doc.add_heading("4. Project 5.1: TMR, reliability, and watchdog recovery", level=1)
    doc.add_paragraph("This project demonstrates two ways to improve a real-time system. First, it adds three modules and a majority voter. Second, it adds a software watchdog that detects a hung task and restarts it.")
    doc.add_heading("4.1 What the simulation models", level=2)
    add_table(doc, ["Input", "Value", "Meaning"], [
        ("Simulation length", "200,000 hours", "Long run used to collect failure statistics."),
        ("Trials", "30", "Repeated runs with a fixed random seed."),
        ("Module failure rate", "0.001 per hour", "Average rate used for the main comparison."),
        ("Transient fault", "1 hour down", "The module returns without repair."),
        ("Permanent fault", "48 hours down", "The module stays down until repair."),
    ], widths=[1.5, 1.4, 3.15])
    doc.add_paragraph("A simplex system has one module. A TMR system has three modules. TMR means Triple Modular Redundancy. The voter accepts the majority result, so the system can hide one bad module as long as the other two agree.")
    add_callout(doc, "Small TMR example", "Module A says 20, Module B says 20, and Module C says 35. The voter outputs 20 because two modules agree. TMR cannot hide two failed modules at the same time.", LIGHT_TEAL)
    doc.add_paragraph("In the Python model, a TMR system is up when at least two of its three modules are up during the same hour. The code compares this result with an analytical formula. The simulation also checks a watchdog and the timing of the voter.")
    add_figure(doc, RTS / "mp5_1_tmr_watchdog" / "mtbf_comparison.png", "Figure 1. Empirical and analytical MTBF for simplex and TMR at λ = 0.001 per hour.", "The vertical axis is logarithmic. TMR is much better than simplex for transient faults because two modules must be affected during the same short period. The bars are model results, not measurements from real hardware.")
    doc.add_heading("4.2 Main reliability results", level=2)
    add_table(doc, ["Configuration", "Fault type", "Empirical MTBF", "Availability", "Meaning"], [
        ("Simplex", "Transient", "996 h", "0.998995", "One module has no backup."),
        ("TMR", "Transient", "461,538 h", "0.999998", "Short faults are usually masked."),
        ("Simplex", "Permanent", "1,057 h", "0.954498", "A failed module stays down 48 h."),
        ("TMR", "Permanent", "4,178 h", "0.994126", "One failed module can be tolerated."),
    ], widths=[1.0, 1.1, 1.25, 1.15, 1.5])
    doc.add_paragraph("The transient TMR result has high random variation. Eighteen of the 30 transient TMR trials had no system failure. This is expected because the predicted MTBF is longer than the 200,000-hour simulation. The result shows the behavior of the model; it is not a precise field prediction.")
    doc.add_heading("4.3 The watchdog changes recovery time", level=2)
    doc.add_paragraph("A watchdog monitors a periodic task. The task sends a heartbeat. If no heartbeat arrives before the timeout, the watchdog assumes that the task has hung and restarts it. The watchdog does not stop the hang from happening. It reduces the time that the system remains unavailable, so it improves MTTR and availability.")
    add_figure(doc, RTS / "mp5_1_tmr_watchdog" / "watchdog_tradeoff.png", "Figure 2. Watchdog timeout: availability versus false-positive restarts.", "A timeout of 1 gives very fast recovery but about 50% false positives. A timeout of 10 gives about 0.5% false positives but leaves a real hang active for longer. The correct choice depends on the task's normal heartbeat variation.")
    add_table(doc, ["Timeout", "Empirical MTTR", "Availability", "False-positive rate"], [
        ("No watchdog", "120.0", "0.898037", "Not applicable"),
        ("1", "2.49", "0.997646", "50.10%"),
        ("2", "3.49", "0.996706", "21.93%"),
        ("5", "6.51", "0.993882", "3.60%"),
        ("10", "11.51", "0.989225", "0.50%"),
        ("20", "21.50", "0.980066", "0.03%"),
    ], widths=[1.25, 1.3, 1.3, 1.7], header_fill=LIGHT_TEAL)
    doc.add_paragraph("This is a clear trade-off: a short timeout recovers quickly but may restart a healthy task; a long timeout avoids false restarts but reacts slowly to a real failure.")
    add_figure(doc, RTS / "mp5_1_tmr_watchdog" / "availability_vs_mttr.png", "Figure 3. Availability falls as MTTR increases while MTBF stays at 1,000 hours.", "Reducing MTTR from 100 hours to 10 hours gives a large availability improvement. Reducing MTTR below about 5–10 hours still helps, but each extra improvement is smaller.")
    doc.add_heading("4.4 Extra lab checks", level=2)
    add_bullets(doc, [
        "Unequal module rates reduce TMR MTBF from 4,178 hours to 3,519 hours. The two weakest modules dominate the result.",
        "A bounded voter had a 0% deadline-miss rate. An unbounded voter had a 1.831% miss rate. A voter must not become a new timing fault.",
        "At a 2-unit watchdog timeout, healthy tasks were restarted unnecessarily about 21.93% of the time. At 10 units, this fell to about 0.50%.",
    ])


def add_project_52(doc: Document) -> None:
    """Add the explanation and results for Project 5.2."""
    doc.add_page_break()
    doc.add_heading("5. Project 5.2: Monte Carlo N-modular redundancy", level=1)
    doc.add_paragraph("Project 5.2 asks a practical question: when does adding more modules improve reliability enough to justify the extra cost? It compares one module, TMR, 5MR, and 7MR over a 1,000-hour mission.")
    doc.add_heading("5.1 Simplex, TMR, 5MR, and 7MR", level=2)
    add_table(doc, ["Configuration", "Healthy outputs needed", "Modules", "Hardware cost"], [
        ("Simplex", "1 of 1", "1", "1×"),
        ("TMR", "2 of 3", "3", "3×"),
        ("5MR", "3 of 5", "5", "5×"),
        ("7MR", "4 of 7", "7", "7×"),
    ], widths=[1.5, 1.7, 1.2, 1.3], header_fill=LIGHT_TEAL)
    doc.add_paragraph("The voter is a K-of-N voter. It gives a correct output when at least K of N modules are healthy. For example, TMR uses K = 2 and N = 3. More modules give more possible protection, but they also add hardware, power, weight, and more parts that can fail.")
    doc.add_heading("5.2 How Monte Carlo works", level=2)
    doc.add_paragraph("The program repeats the same experiment many times with different random fault times. It then uses the average result instead of trusting one random run. The program stops when its 95% confidence interval is small enough, or when it reaches the maximum trial count.")
    add_table(doc, ["Model setting", "Value"], [
        ("Mission time", "1,000 hours"),
        ("Failure rates tested", "0.0001 to 0.01 per hour"),
        ("Transient fault share", "30%"),
        ("Transient duration", "0.01 hour = 36 seconds"),
        ("MTTR for availability", "8 hours"),
        ("Random seed", "2026"),
        ("Confidence target", "95% interval under 3% of the mean when possible"),
    ], widths=[2.8, 2.9])
    doc.add_paragraph("The program also compares the simulation with two calculations. The textbook calculation uses the full module failure rate. The transient-aware calculation knows that a short transient can be hidden while extra healthy modules are available. The output reports that the simulation agrees with the transient-aware model within the confidence interval.")
    add_figure(doc, RTS / "mp5_2_montecarlo_nmr" / "reliability_sweep.png", "Figure 4. Reliability at 1,000 hours across per-module failure rates.", "At low failure rates, extra redundancy raises reliability. At λ = 0.002 per hour, the redundant systems are below simplex. Each curve must be read together with its hardware cost and the possibility of repair.")
    doc.add_heading("5.3 Results at three useful operating points", level=2)
    add_table(doc, ["Failure rate λ", "Simplex", "TMR", "5MR", "7MR", "Interpretation"], [
        ("0.0001/h", "0.9055", "0.9818", "0.9975", "0.9985", "Redundancy helps strongly."),
        ("0.0005/h", "0.6067", "0.7210", "0.8000", "0.8380", "Higher N helps, but cost matters."),
        ("0.002/h", "0.1372", "0.0848", "0.0585", "0.0405", "More modules are worse without repair."),
    ], widths=[1.0, 0.8, 0.8, 0.8, 0.8, 1.85], header_fill=LIGHT_TEAL)
    add_callout(doc, "Most important lesson", "Redundancy is not automatically helpful. It works best when each module is reliable enough. If each module is more likely to fail than to survive the mission, a majority of modules can also fail.", LIGHT_YELLOW)
    add_bullets(doc, [
        "At 0.0001 per hour, TMR gives a large improvement for three times the hardware cost. 5MR is reasonable only when the safety requirement justifies the extra cost.",
        "At 0.0005 per hour, TMR plus scheduled repair is a balanced choice. Larger NMR systems improve the number, but the gain per extra module is smaller.",
        "At 0.002 per hour, improve the parts, shorten the mission, or add repair. Adding more unmaintained modules is the wrong solution in this model.",
    ])


def add_project_53(doc: Document) -> None:
    """Add the explanation and results for Project 5.3."""
    doc.add_page_break()
    doc.add_heading("6. Project 5.3: Checkpointing and rollback recovery", level=1)
    doc.add_paragraph("Checkpointing is a form of time redundancy. A task saves its progress at regular intervals. If a fault happens, the task returns to the latest saved point. It repeats only the work since that checkpoint instead of starting from zero.")
    add_callout(doc, "Simple analogy", "Checkpointing is like saving a video game. After a failure, you lose the progress since the last save, but you do not lose the whole game.", LIGHT_TEAL)
    doc.add_heading("6.1 Model and trade-off", level=2)
    add_table(doc, ["Setting", "Value", "Why it matters"], [
        ("Useful work W", "10,000 units", "The task must complete this work."),
        ("Deadline", "14,000 units", "Completion after this point is a miss."),
        ("Checkpoint cost C", "5 units", "Every saved checkpoint consumes time."),
        ("Recovery cost R", "10 units", "Restart and state reload after a fault."),
        ("MTBF values", "500, 1,000, 2,000, 5,000", "Different fault frequencies."),
        ("Trials per point", "400", "Random runs for each interval."),
    ], widths=[1.45, 1.45, 3.05])
    doc.add_paragraph("Very frequent checkpoints waste time because each checkpoint has a cost. Very rare checkpoints lose a large amount of work after a fault. These two costs create a U-shaped curve. The best interval is near the bottom of the curve, where the total completion time is smallest.")
    doc.add_paragraph("The project compares its simulation with Young's approximation: T_opt ≈ √(2CM). Here, T_opt is the suggested checkpoint interval, C is checkpoint cost, and M is MTBF. The formula is useful for a first estimate, but the final choice should be checked with a simulation and deadline analysis.")
    add_figure(doc, RTS / "mp5_3_checkpointing" / "completion_vs_interval.png", "Figure 5. Completion time versus checkpoint interval.", "Short intervals waste time on checkpoints. Long intervals lose more work after faults. The dashed horizontal line is the 14,000-unit deadline. The best region is near the bottom of each curve.")
    doc.add_heading("6.2 Results and recommendation", level=2)
    add_table(doc, ["MTBF", "Empirical optimum", "Flat acceptable range", "Young estimate", "Mean time at optimum"], [
        ("500", "60", "60–80", "71", "11,799"),
        ("1,000", "100", "80–120", "100", "11,194"),
        ("2,000", "120", "120–200", "141", "10,802"),
        ("5,000", "200", "150–300", "224", "10,485"),
    ], widths=[0.8, 1.25, 1.55, 1.15, 1.55], header_fill=LIGHT_TEAL)
    doc.add_paragraph("For the main case, MTBF = 1,000 units, the recommendation is to checkpoint every 100 units. This matches Young's estimate. The safe region is fairly wide: intervals from 80 to 120 units have statistically similar results. At interval 100, the checkpoint cost is about 500 units, or 5% of the 10,000-unit work target.")
    add_figure(doc, RTS / "mp5_3_checkpointing" / "optimum_vs_mtbf.png", "Figure 6. The best checkpoint interval increases as MTBF increases.", "When faults become more frequent, shorter intervals are better. When faults become less frequent, longer intervals are acceptable. The empirical points follow the square-root trend of Young's approximation.")
    add_callout(doc, "Deadline warning", "At MTBF = 1,000, an interval of 600 had a mean completion time of about 13,983 units and missed the deadline in 45.3% of trials. An interval of 1,000 missed it in 85.3% of trials. Less checkpoint overhead does not always mean a safer schedule.", LIGHT_YELLOW)
    doc.add_paragraph("The simulation and formula are close but not identical. Young's formula does not fully include recovery overhead, faults during checkpoints, multiple faults in one interval, or discrete random fault timing. The project therefore uses the formula as a starting point and the simulation as a decision check.")


def add_comparison(doc: Document) -> None:
    """Add a comparison and a short explanation plan for team discussion."""
    doc.add_page_break()
    doc.add_heading("7. Comparing the three projects", level=1)
    add_table(doc, ["Project idea", "What it improves", "Cost or risk", "Best lesson"], [
        ("TMR / NMR", "Mainly MTBF: the system can mask some failed modules.", "Extra hardware, power, cost, and voter timing.", "Use redundancy when individual modules are reliable enough."),
        ("Watchdog", "Mainly MTTR and availability: it detects hangs quickly.", "False-positive restarts if the timeout is too short.", "Measure normal timing variation before choosing a timeout."),
        ("Checkpointing", "Recovery work and effective recovery time.", "Checkpoint time and lost work between saves.", "Balance save overhead with expected rollback work."),
    ], widths=[1.2, 2.1, 1.8, 1.6], header_fill=LIGHT_TEAL)
    doc.add_heading("7.1 A simple decision guide", level=2)
    add_numbered(doc, [
        "If a single module may fail but the deadline is strict, consider TMR. Check that the modules fail independently and that the voter has bounded timing.",
        "If the main problem is a task that can hang, use a watchdog. Choose a timeout that is short enough for recovery but long enough to avoid normal heartbeat delays.",
        "If the task can save state and repeat work, use checkpointing. Start with Young's formula, then sweep intervals and test the deadline miss rate.",
        "If failures are frequent, do not assume more copies will solve the problem. Improve module quality, add repair, shorten the mission, or combine methods.",
    ])
    doc.add_heading("7.2 A short explanation for a teammate", level=2)
    add_callout(doc, "One-minute summary", "Real-time systems must be correct and on time. Project 5.1 uses three modules to mask one failure and a watchdog to reduce recovery time. Project 5.2 shows that more modules help only when each module is reliable enough and the cost is acceptable. Project 5.3 saves progress so a failed task can roll back only a small amount of work. All three methods need timing analysis.", LIGHT_BLUE)
    doc.add_heading("7.3 Questions to ask when reading the code", level=2)
    add_bullets(doc, [
        "What is the fault model? Is the fault transient, permanent, independent, or repaired?",
        "What is the system's failure condition? For TMR, when are two modules down at the same time?",
        "Which measure changes: MTBF, MTTR, reliability, availability, or deadline-miss probability?",
        "What random seed, number of trials, and confidence interval were used?",
        "What extra cost does the protection add in hardware or execution time?",
        "Are the results simulation evidence or real measurements? In this work, they are simulation evidence.",
    ])


def add_limitations_and_glossary(doc: Document) -> None:
    """Add limitations, glossary, and traceable project source files."""
    doc.add_page_break()
    doc.add_heading("8. Limitations and responsible interpretation", level=1)
    doc.add_paragraph("The numbers in this guide come from simulations. They are useful for learning and comparing design choices, but they are not field guarantees or safety certification evidence.")
    add_bullets(doc, [
        "No real hardware traces, field failure records, or deployment measurements were included in the reviewed files.",
        "Project 5.1 uses one-hour steps, one-hour transient faults, and 48-hour repair. A real system may have different distributions.",
        "Project 5.2 assumes independent modules, exponential permanent lifetimes, Poisson transient faults, 36-second transient duration, and an 8-hour MTTR for availability.",
        "Project 5.3 uses discrete work units and geometric fault timing. Young's formula is an approximation.",
        "Fixed random seeds make the runs reproducible, but they do not remove uncertainty in the model assumptions.",
    ])
    add_callout(doc, "How to report the results", "Say “the simulation estimates” or “the model predicts” rather than saying “the system guarantees.” Before deployment, validate the assumptions with hardware tests, fault-injection tests, timing analysis, and real operating data.", LIGHT_YELLOW)
    doc.add_heading("9. Glossary", level=1)
    add_table(doc, ["Term", "Meaning in this document"], [
        ("Availability", "The percentage or fraction of time the system is ready to provide service."),
        ("Checkpoint", "A saved copy of a task's progress or state."),
        ("Deadline", "The latest acceptable time for a result."),
        ("Failure rate λ", "The rate at which a module experiences faults."),
        ("Fault masking", "Continuing with a correct result even though one component is wrong."),
        ("K-of-N voter", "A voter that needs at least K healthy or agreeing modules out of N."),
        ("MTBF", "Mean Time Between Failures."),
        ("MTTR", "Mean Time To Repair or Recover."),
        ("Monte Carlo", "Repeated random experiments used to estimate a result."),
        ("Rollback", "Returning to the latest checkpoint after a fault."),
        ("Simplex", "A system with one active module and no redundant copy."),
        ("TMR", "Triple Modular Redundancy: three modules and a 2-of-3 majority voter."),
        ("Watchdog", "A monitor that restarts a task when its heartbeat is missing too long."),
    ], widths=[1.6, 4.1], header_fill=LIGHT_TEAL)
    doc.add_heading("10. Source files used", level=1)
    doc.add_paragraph("The explanations and figures were prepared from the following workspace files:")
    add_bullets(doc, [
        "RTS_Real_Time_Systems/README.md",
        "RTS_Real_Time_Systems/mp5_1_tmr_watchdog/reliability_sim.py and output.txt",
        "RTS_Real_Time_Systems/mp5_1_tmr_watchdog/mtbf_comparison.png",
        "RTS_Real_Time_Systems/mp5_1_tmr_watchdog/watchdog_tradeoff.png",
        "RTS_Real_Time_Systems/mp5_1_tmr_watchdog/availability_vs_mttr.png",
        "RTS_Real_Time_Systems/mp5_2_montecarlo_nmr/nmr_sweep.py, output.txt, and sweep_results.csv",
        "RTS_Real_Time_Systems/mp5_2_montecarlo_nmr/reliability_sweep.png",
        "RTS_Real_Time_Systems/mp5_3_checkpointing/checkpoint_sim.py, output.txt, results.csv, and memo.md",
        "RTS_Real_Time_Systems/mp5_3_checkpointing/completion_vs_interval.png",
        "RTS_Real_Time_Systems/mp5_3_checkpointing/optimum_vs_mtbf.png",
    ])
    doc.add_paragraph("The project images are included in this document so the reader can connect each explanation to the generated evidence.")


def build_document() -> Path:
    """Build the complete explainer document and return its output path."""
    doc = Document()
    configure_document(doc)
    core_properties = doc.core_properties
    core_properties.title = "Real-Time Systems: Unit 5 Notes and Mini-Projects Explained"
    core_properties.subject = "Guide to real-time systems and reliability simulations"
    core_properties.author = "Prepared for team study"
    add_title_page(doc)
    add_contents(doc)
    add_foundations(doc)
    add_project_51(doc)
    add_project_52(doc)
    add_project_53(doc)
    add_comparison(doc)
    add_limitations_and_glossary(doc)
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build_document())
