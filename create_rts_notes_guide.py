"""Create a standalone guide explaining the Unit 5 real-time systems notes."""
from pathlib import Path
from typing import Sequence

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

from create_rts_explainer import (
    DARK,
    LIGHT_BLUE,
    LIGHT_TEAL,
    LIGHT_YELLOW,
    NAVY,
    ROOT,
    RTS,
    TEAL,
    add_bullets,
    add_callout,
    add_figure,
    add_numbered,
    add_table,
    configure_document,
)


OUT = ROOT / "RTS_Unit5_Lecture_Notes_Explained.docx"
RENDER = ROOT / "_render"


def add_notes_title(doc: Document) -> None:
    """Create a title page for the lecture-notes guide."""
    doc.add_paragraph().paragraph_format.space_after = Pt(10)
    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Real-Time Systems")
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Unit 5 lecture notes explained")
    run.bold = True
    run.font.size = Pt(18)
    run.font.color.rgb = TEAL
    intro = doc.add_paragraph()
    intro.alignment = WD_ALIGN_PARAGRAPH.CENTER
    intro.add_run("Fault tolerance, safety, security, verification, and emerging systems").italic = True
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-01.jpg", "Figure 1. The lesson starts with a real computing environment and a central rule: correct is not enough; the answer must also be on time.", "The server-room photograph represents the hardware and software environment in which real-time decisions are made. The notes apply the same ideas to vehicles, robots, aircraft, factories, and other systems.")
    add_callout(doc, "The central question", "How can a system stay correct and meet its deadline when hardware, software, timing, or security problems occur?", LIGHT_BLUE)
    doc.add_paragraph().paragraph_format.space_after = Pt(5)
    doc.add_paragraph("This guide follows the sections of the RTS Unit 5 teaching notes. It explains the ideas before connecting them to the three Python projects in the repository.")
    doc.add_page_break()


def add_notes_map(doc: Document) -> None:
    """Add a contents map and the lesson's main argument."""
    doc.add_heading("How the notes fit together", level=1)
    doc.add_paragraph("The lesson moves from the basic problem to increasingly stronger ways of building trust in a real-time system.")
    add_table(doc, ["Section", "Question answered", "Main idea"], [
        ("5.1 Fault tolerance", "What happens when parts fail?", "Detect, retry, mask, or reconfigure the fault."),
        ("5.2 Metrics", "How do we measure trust?", "MTBF, MTTR, reliability, and availability describe different things."),
        ("5.3 Safety standards", "How does a risk become a requirement?", "Classify the hazard, assign a level, and apply the required rigor."),
        ("5.4–5.5 Security", "Can an attacker break timing or safety?", "Protect the timing path and use defence in depth."),
        ("5.6 Verification", "Can we prove that deadlines are met?", "Model the system, state a property, and search for counterexamples."),
        ("5.7–5.9 New challenges", "Can ML, edge devices, and distributed nodes be trusted?", "Bound the timing, protect the model, and handle different fault behaviors."),
        ("5.10–5.11 Calculations", "How do we choose a design?", "Use reliability equations, safety decomposition, and checkpoint calculations."),
    ], widths=[1.35, 2.25, 2.4], header_fill=LIGHT_TEAL)
    add_callout(doc, "Main argument", "A dependable real-time system combines several controls. Redundancy can mask faults, recovery can reduce downtime, safety analysis can set the required rigor, security can protect the timing path, and verification can find missed deadlines before deployment.", LIGHT_YELLOW)


def add_intro_and_terms(doc: Document) -> None:
    """Explain the real-time idea, timing terms, and lesson abbreviations."""
    doc.add_heading("1. What makes a system real-time?", level=1)
    doc.add_paragraph("A real-time system must produce a result within a required time. The result can be logically correct and still be a system failure if it arrives after the deadline. The deadline may be a few microseconds, milliseconds, or seconds, depending on the application.")
    add_table(doc, ["Timing term", "Meaning", "Example"], [
        ("Deadline", "Latest acceptable time for a result.", "Brake command must arrive before the next control cycle."),
        ("WCET", "Worst-Case Execution Time: the longest allowed execution estimate.", "A task must finish within 2 ms in the worst case."),
        ("Jitter", "Variation in when an event or task starts or finishes.", "A heartbeat arrives at different times from one cycle to the next."),
        ("Hard real-time", "Missing a deadline is unacceptable or dangerous.", "A protection or braking action."),
        ("Soft real-time", "A late result is harmful or less useful, but not always catastrophic.", "A video frame or monitoring update."),
    ], widths=[1.25, 3.15, 1.6])
    doc.add_heading("2. Short forms used in the notes", level=1)
    add_table(doc, ["Short form", "Full meaning", "Why it matters"], [
        ("RTS", "Real-Time System", "A system with timing requirements."),
        ("SEU", "Single-Event Upset", "A transient radiation-related bit flip."),
        ("TMR", "Triple Modular Redundancy", "Three modules with a 2-of-3 vote."),
        ("NMR", "N-Modular Redundancy", "Several modules with a K-of-N vote."),
        ("MTBF / MTTF", "Mean Time Between / To Failure", "Average failure-time measures."),
        ("MTTR", "Mean Time To Repair or Recover", "Average time to restore service."),
        ("λ", "Failure rate per hour or work unit", "Used in reliability calculations."),
        ("R(t)", "Reliability at time t", "Chance of surviving to time t."),
        ("A", "Availability", "Fraction of time the service works."),
        ("SIL / ASIL / DAL", "Safety Integrity / Automotive Safety Integrity / Design Assurance Level", "Safety or assurance levels used by different industries."),
        ("TEE", "Trusted Execution Environment", "A protected area for sensitive operations."),
        ("UPPAAL", "A timed-automata model-checking tool", "Can search for deadline-miss traces."),
    ], widths=[1.25, 2.45, 2.3], header_fill=LIGHT_TEAL)
    doc.add_paragraph("Learn the short form only after understanding the full meaning. For example, MTTR is not a reliability score by itself; it describes the time needed to recover after a failure.")


def add_fault_tolerance(doc: Document) -> None:
    """Explain fault classes, basic fixes, and redundancy types."""
    doc.add_page_break()
    doc.add_heading("3. Section 5.1: Fault tolerance in real-time systems", level=1)
    doc.add_paragraph("Fault tolerance means that the system continues to provide its required service even when a component has a problem. The design must consider the fault type because one fix cannot solve every fault.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-06.jpg", "Figure 2. The notes divide faults into transient, intermittent, and permanent classes.", "A transient fault disappears by itself. An intermittent fault returns under a condition such as heat or vibration. A permanent fault remains until repair or replacement.")
    add_table(doc, ["Fault class", "Behavior", "Typical response"], [
        ("Transient", "Appears once and disappears. Examples include a bit flip or SEU.", "Re-execute the operation, if the deadline allows."),
        ("Intermittent", "Returns under a condition such as heat, load, or vibration.", "Diagnose the condition, isolate the part, or use monitoring."),
        ("Permanent", "Stays until the component is repaired or replaced.", "Reconfigure to a spare, use redundancy, or enter a safe state."),
    ], widths=[1.2, 3.0, 1.8])
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-07.jpg", "Figure 3. Everyday analogies used by the notes to make fault behavior easier to remember.", "A hiccup represents a transient fault, a cold-start problem represents an intermittent fault, and a flat tyre represents a permanent fault. Three judges choosing the majority represents TMR. Saving a video game represents checkpointing.")
    doc.add_heading("3.1 Start with the cheapest correct remedy", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-08.jpg", "Figure 4. A fault-handling path: detect, re-execute, check again, then recover or reconfigure.", "Re-execution is useful for a transient fault. If the fault persists, running the same operation again will not help. The system then needs another unit, a redundant path, or a safe shutdown.")
    doc.add_heading("3.2 Three forms of redundancy", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-09.jpg", "Figure 5. Hardware, software, and time redundancy use different resources.", "Hardware redundancy adds copies and a voter. Software redundancy uses different implementations, but common design mistakes can affect all copies. Time redundancy repeats work and saves hardware, but it consumes deadline margin.")
    doc.add_heading("3.3 TMR: majority voting", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-10.jpg", "Figure 6. Three modules feed a majority voter; one faulty module can be masked.", "The voter chooses the value agreed by at least two modules. TMR fails when two modules are wrong or unavailable at the same time. The voter itself must be reliable and fast enough for the deadline.")
    add_bullets(doc, [
        "TMR uses three modules and a 2-of-3 vote.",
        "Fail-silent behavior is easier to vote on because a failed module stops producing a misleading result.",
        "A voter with unbounded execution time can turn fault tolerance into a timing fault.",
        "Redundancy has a cost: hardware, power, software complexity, or execution time.",
    ])
    add_callout(doc, "Fault-tolerance rule", "The protection mechanism must have a bounded cost. In a hard real-time system, an unbounded retry, voter, encryption step, or recovery action cannot be treated as free.", LIGHT_YELLOW)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-12.jpg", "Figure 7. Key takeaways from the fault-tolerance section.", "Different fault classes need different fixes. TMR can mask one faulty module, but the added timing cost must be measured and included in the design budget.")


def add_metrics(doc: Document) -> None:
    """Explain MTBF, MTTR, reliability, and availability with examples."""
    doc.add_page_break()
    doc.add_heading("4. Section 5.2: Reliability and availability metrics", level=1)
    doc.add_paragraph("The notes separate two questions. How often does the system fail? How long does it stay failed? MTBF mainly answers the first question. MTTR mainly answers the second.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-14.jpg", "Figure 8. The main equations used in the notes.", "MTBF is approximately 1/λ for a constant failure rate. Availability is MTBF divided by MTBF plus MTTR. Reliability R(t) is the chance of surviving to a chosen time without failure.")
    add_table(doc, ["Metric", "What it answers", "Important warning"], [
        ("MTBF", "How often failures occur on average.", "It does not predict the exact time of the next failure."),
        ("MTTR", "How long detection, diagnosis, and recovery take.", "A slow human response can dominate the value."),
        ("Availability", "How much of the total time the service is working.", "High availability can hide poor reliability if recovery is very fast."),
        ("Reliability R(t)", "Whether the system survives an entire mission.", "A mission time must be specified."),
        ("MTTF", "Average time to the first failure for a non-repaired item.", "It is often used for a component rather than a repairable system."),
    ], widths=[1.25, 3.0, 1.75], header_fill=LIGHT_TEAL)
    add_heading = doc.add_heading
    add_heading("4.1 Two independent improvement levers", level=2)
    add_bullets(doc, [
        "Increase MTBF by using better parts, reducing the failure rate, or adding redundancy.",
        "Reduce MTTR by detecting failures quickly, restarting automatically, or keeping a spare ready.",
        "Do not confuse a watchdog with redundancy. A watchdog usually changes MTTR, not how often the original fault occurs.",
    ])
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-15.jpg", "Figure 9. Worked example: the MTTR lever.", "With MTBF fixed at 1,000 hours, reducing MTTR from 10 hours to 1 hour raises availability. The system still fails about as often, but each failure causes much less downtime.")
    add_callout(doc, "Useful interpretation", "If the system fails once per 1,000 hours on average, a watchdog cannot change that failure rate by itself. It can change how many hours are lost after each failure.", LIGHT_BLUE)


def add_safety(doc: Document) -> None:
    """Explain functional-safety standards and ASIL reasoning."""
    doc.add_page_break()
    doc.add_heading("5. Section 5.3: Functional safety standards", level=1)
    doc.add_paragraph("Functional safety asks whether a system can avoid unreasonable risk when functions fail or behave incorrectly. “Reliable enough” becomes a documented requirement with analysis, testing, architecture rules, and evidence.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-19.jpg", "Figure 10. The safety process used across different standards.", "First classify the possible harm. Then assign a safety level. Finally scale the architecture, testing, formal methods, independence, and process rigor to that level.")
    add_table(doc, ["Standard or level", "Where it is used", "What the label does"], [
        ("IEC 61508 / SIL 1–4", "General functional safety.", "Ranks the required integrity of a safety function."),
        ("ISO 26262 / ASIL A–D", "Road vehicles.", "Ranks automotive hazards and required controls."),
        ("DO-178C / DAL A–E", "Airborne software.", "Ranks software assurance objectives."),
        ("HARA", "Hazard Analysis and Risk Assessment.", "Identifies hazards and estimates risk."),
    ], widths=[1.55, 2.25, 2.2], header_fill=LIGHT_TEAL)
    doc.add_heading("5.1 ASIL example: a braking unit", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-23.jpg", "Figure 11. The notes combine severity, exposure, and controllability to reach ASIL D.", "Loss of braking force can be fatal, braking is common during driving, and the driver has little ability to compensate. The result is a high requirement. The example decomposes the function into independent channels, a comparator, and a safe hydraulic fallback.")
    add_bullets(doc, [
        "Severity asks how serious the harm could be.",
        "Exposure asks how often people are in the situation.",
        "Controllability asks whether people can avoid or control the harm.",
        "The assigned level drives both the architecture and the development process.",
    ])
    add_callout(doc, "Safety is more than a good MTBF", "A component can be reliable and still be unsafe if its failure is not detected, if the system has no safe state, or if the timing behavior is not proven.", LIGHT_YELLOW)


def add_security(doc: Document) -> None:
    """Explain timing attacks, secure boot, trusted execution, and layered defense."""
    doc.add_page_break()
    doc.add_heading("6. Sections 5.4–5.5: Security threats and mechanisms", level=1)
    doc.add_paragraph("Security in a real-time system is different from security in an ordinary application because an attack can break timing as well as confidentiality or integrity. A system can remain powered and still be unsafe if it silently misses important deadlines.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-29.jpg", "Figure 12. Security attacks can target timing, availability, or firmware integrity.", "A timing side channel can reveal secrets from execution time. A denial-of-service attack can flood a task and make high-priority work miss its deadline. Firmware tampering can make malicious behavior survive across reboots.")
    add_table(doc, ["Threat", "What happens", "Useful protection"], [
        ("Timing side channel", "Execution time or cache behavior leaks information.", "Constant-time code, isolation, and controlled access."),
        ("DoS on deadlines", "The attacker consumes CPU, network, or memory so urgent tasks wait.", "Admission control, priority protection, quotas, and monitoring."),
        ("Firmware tampering", "Modified code runs after reboot or update.", "Secure boot, signed updates, and rollback protection."),
        ("Fault injection", "An attacker causes a fault to skip a check or change state.", "Tamper resistance, detection, redundant checks, and safe recovery."),
    ], widths=[1.35, 2.8, 1.8])
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-31.jpg", "Figure 13. Defence in depth from the hardware root of trust to the application.", "Each layer adds a barrier. The hardware root of trust protects the first boot step. Secure boot verifies later stages. TrustZone separates secure and normal worlds. The RTOS controls isolation and access. The application authenticates and encrypts messages.")
    doc.add_heading("6.1 Why timing must be part of security", level=2)
    add_bullets(doc, [
        "Encryption or security checks must have a known worst-case cost.",
        "Random timing jitter is not automatically safe. If its maximum is not bounded, it makes WCET analysis harder.",
        "A secure-world call should be kept off the hard real-time path when possible, or its worst-case cost must be included.",
        "A secure system must preserve confidentiality, integrity, availability, and timing behavior.",
    ])
    add_callout(doc, "Defence-in-depth picture", "Do not depend on one perfect control. If one layer is bypassed, another layer should detect, limit, or recover from the attack.", LIGHT_BLUE)


def add_verification(doc: Document) -> None:
    """Explain formal verification, model checking, and counterexamples."""
    doc.add_page_break()
    doc.add_heading("7. Section 5.6: Formal verification and model checking", level=1)
    doc.add_paragraph("Testing runs selected scenarios and can find bugs. Formal verification describes a model and checks a property over all states that the model can reach. It can therefore find a timing path that ordinary testing did not exercise.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-35.jpg", "Figure 14. Model checking follows a model → property → checker process.", "The model represents the scheduler, protocol, or timed automaton. The property can say that a deadline miss is never reachable. The checker either proves the property for the model or returns a counterexample trace.")
    add_table(doc, ["Step", "Question", "Example"], [
        ("1. Model", "What states and timing transitions are possible?", "Tasks, releases, preemptions, and delays."),
        ("2. Property", "What must always be true?", "DeadlineMiss is never reachable."),
        ("3. Check", "Does every reachable path satisfy it?", "UPPAAL explores the timed state space."),
        ("4. Result", "Proof or counterexample?", "A trace shows the exact release and delay sequence that misses."),
    ], widths=[1.0, 2.8, 2.15], header_fill=LIGHT_TEAL)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-37.jpg", "Figure 15. A model checker explores every reachable state in the model.", "The useful result is not only a pass. If the property fails, the tool provides a concrete trace. Developers can replay that trace, find the scheduling mistake, and improve the design.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-39.jpg", "Figure 16. A counterexample means that a deadline can be missed in the model.", "A counterexample is evidence, not a software crash. It is a sequence of releases, preemptions, and delays that reaches DeadlineMiss. The model may still need validation against the real implementation.")
    add_callout(doc, "Important limit", "Formal verification proves the model, not automatically the physical system. If the model leaves out a task, interrupt, hardware delay, or attacker action, the proof does not cover that missing behavior.", LIGHT_YELLOW)


def add_emerging(doc: Document) -> None:
    """Explain ML timing, quantization, edge deployment, and Byzantine faults."""
    doc.add_page_break()
    doc.add_heading("8. Sections 5.7–5.9: AI, edge systems, and new challenges", level=1)
    doc.add_paragraph("Machine learning can help a real-time system make predictions, but a neural network adds timing and assurance questions. A model that is accurate on average may still be unsuitable if its worst-case inference time is unknown or too long.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-40.jpg", "Figure 17. The lesson asks whether a neural network can fit inside a hard deadline.", "The answer depends on the model, hardware, input size, accelerator, memory behavior, and worst-case execution analysis. Average latency is not enough for a hard deadline.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-42.jpg", "Figure 18. Quantization trades numerical precision for memory and latency.", "FP32 is the reference. FP16, INT8, and INT4 use fewer bits and often run faster, but accuracy can change. The choice is safe only when the tighter timing bound still meets the deadline and the accuracy remains acceptable.")
    add_table(doc, ["Representation", "Memory order", "Latency order", "Accuracy concern"], [
        ("FP32", "1×", "1×", "Reference."),
        ("FP16", "0.5×", "About 0.4–0.6×", "Usually small impact, but test it."),
        ("INT8", "0.25×", "About 0.2–0.35×", "Needs calibration."),
        ("INT4", "0.125×", "About 0.1–0.2×", "Noticeable unless carefully mitigated."),
    ], widths=[1.35, 1.3, 1.5, 2.0], header_fill=LIGHT_TEAL)
    doc.add_paragraph("Edge deployment keeps data and computation near the sensor or actuator. This can reduce network delay and improve privacy, but edge devices have limited power, memory, and compute. Security updates and long-term maintenance also matter.")
    doc.add_heading("8.1 Fail-silent and Byzantine faults", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-44.jpg", "Figure 19. Fail-silent and Byzantine faults require different redundancy levels.", "A fail-silent module is wrong or quiet in a way that the system can see. A Byzantine module may send different wrong values to different receivers, so the system needs cross-checking. Under the stated assumptions, fail-silent agreement needs N ≥ 2f + 1, while Byzantine agreement needs N ≥ 3f + 1.")
    add_table(doc, ["Fault behavior", "Example", "Agreement requirement"], [
        ("Fail-silent", "A failed module stops or gives one visible wrong value.", "Majority logic can tolerate f faults with about 2f + 1 nodes."),
        ("Byzantine", "A malicious or faulty node tells different stories to different nodes.", "Stronger cross-checking; under standard assumptions, about 3f + 1 nodes."),
    ], widths=[1.4, 2.8, 1.95])
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-46.jpg", "Figure 20. Open challenges include mixed criticality, long-lived security, and certifying ML.", "Future systems may run safety-critical and ordinary workloads on one chip, need security updates for many years, and need standards that can justify machine-learning behavior.")


def add_calculations(doc: Document) -> None:
    """Explain the worked calculations in the final notes section."""
    doc.add_page_break()
    doc.add_heading("9. Section 5.10: Worked calculations", level=1)
    doc.add_paragraph("The calculations turn the concepts into design decisions. They are simplified models, but they show how to reason about reliability and time cost before writing or testing the full system.")
    doc.add_heading("9.1 Simplex versus TMR reliability", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-48.jpg", "Figure 21. A worked comparison of a single module and a 2-of-3 TMR system.", "For λ = 0.0001 per hour and a 1,000-hour mission, one module survives with R = e^(-λt) = e^(-0.1) ≈ 0.9048. TMR survives when at least two modules survive: R_TMR = 3R² − 2R³ ≈ 0.9747.")
    add_bullets(doc, [
        "Simplex failure probability is about 1 − 0.9048 = 9.5%.",
        "TMR failure probability is about 1 − 0.9747 = 2.5%.",
        "The improvement costs three modules instead of one, so the design must compare reliability, cost, power, and timing.",
    ])
    doc.add_heading("9.2 Safety calculation: ASIL for braking", level=2)
    doc.add_paragraph("The ASIL example combines severity, exposure, and controllability. Loss of braking force can be fatal, braking is a common driving situation, and a driver may not be able to compensate. The example reaches ASIL D and proposes independent microcontrollers, a comparator, and a hydraulic fallback.")
    add_callout(doc, "Do not read ASIL as a component quality score", "ASIL describes the required integrity of a safety function. The level influences architecture, independence, diagnostics, testing, traceability, and evidence.", LIGHT_TEAL)
    doc.add_heading("9.3 Optimal checkpoint interval", level=2)
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-51.jpg", "Figure 22. Young's approximation estimates a checkpoint interval of about 3,795 seconds, or 63 minutes, for the lecture example.", "The lecture example uses MTBF = 1,000 hours, checkpoint cost C = 2 seconds, and T_opt ≈ √(2CM). The square-root rule says that more frequent failures require shorter intervals, while more expensive checkpoints require longer intervals.")
    add_figure(doc, RENDER / "RTS_Unit5_Teaching_Notes-52.jpg", "Figure 23. A checkpoint saves work, a fault causes rollback, and recovery restarts from the latest saved point.", "A short interval means many checkpoint costs. A long interval means more lost work after a fault. The best interval balances both costs and must leave enough time before the deadline.")
    doc.add_paragraph("The checkpoint mini-project uses different units and costs: W = 10,000 work units, C = 5, R = 10, and MTBF = 1,000 units. Its empirical optimum is 100 units, which agrees with Young's formula √(2 × 5 × 1,000) = 100. The lecture example and the project use the same idea but different numerical assumptions.")


def add_notes_to_projects(doc: Document) -> None:
    """Connect each lecture-note idea to the three repository projects."""
    doc.add_page_break()
    doc.add_heading("10. How the notes connect to the mini-projects", level=1)
    add_table(doc, ["Lecture idea", "Project connection", "What to look for"], [
        ("Transient and permanent faults", "Project 5.1 models both types.", "A transient lasts briefly; a permanent fault uses a repair delay."),
        ("TMR and majority voting", "Project 5.1 compares simplex and TMR.", "The system fails when two of three modules are down."),
        ("MTBF, MTTR, availability", "Project 5.1 measures the reliability and watchdog trade-off.", "TMR raises MTBF; a watchdog lowers MTTR."),
        ("K-of-N redundancy", "Project 5.2 compares Simplex, TMR, 5MR, and 7MR.", "Higher N helps only when the individual modules are reliable enough."),
        ("Monte Carlo and confidence", "Project 5.2 repeats random trials.", "The result includes a confidence interval and a transient-aware model."),
        ("Time redundancy and rollback", "Project 5.3 simulates checkpoints.", "The interval balances checkpoint overhead against lost work."),
        ("Bounded timing", "All projects include timing or deadline considerations.", "A voter, watchdog, or checkpoint must not consume unplanned time."),
    ], widths=[1.65, 2.45, 2.05], header_fill=LIGHT_TEAL)
    doc.add_heading("A complete mental model", level=2)
    add_numbered(doc, [
        "Identify what can go wrong: hardware fault, software bug, timing overload, or attack.",
        "Describe the timing requirement: deadline, WCET, jitter, and recovery budget.",
        "Choose the protection: retry, redundancy, watchdog, checkpoint, safe state, or a combination.",
        "Measure the right result: reliability, MTBF, MTTR, availability, or deadline-miss probability.",
        "Verify the assumptions with tests, model checking, fault injection, and real measurements before deployment.",
    ])
    add_callout(doc, "The project lesson", "The simulations do not say that one method is always best. They show how to choose a method after considering fault type, timing, cost, repair, and the required safety level.", LIGHT_BLUE)


def add_revision_section(doc: Document) -> None:
    """Add review questions and a glossary for team study."""
    doc.add_page_break()
    doc.add_heading("11. Review questions", level=1)
    add_table(doc, ["Question", "Answer to remember"], [
        ("Why is a late answer a failure?", "Because a real-time system promises both a correct value and a time limit."),
        ("What is the difference between MTBF and MTTR?", "MTBF describes how often failures happen; MTTR describes recovery time."),
        ("What can TMR mask?", "One failed or wrong module, if two modules still agree and the voter is timely."),
        ("Why can more redundancy become worse?", "If each module is unreliable enough, a majority can fail too; cost and common faults also grow."),
        ("Why is a watchdog not a reliability increase by itself?", "It reduces the downtime after a hang; it does not necessarily reduce how often the hang occurs."),
        ("What does a counterexample show?", "A concrete path in the model that reaches an unwanted state, such as a missed deadline."),
        ("What is the checkpoint trade-off?", "Short intervals cost more checkpoint time; long intervals lose more work after a fault."),
        ("Why is security part of real-time design?", "An attack can change results, stop service, or make urgent tasks miss deadlines."),
    ], widths=[2.65, 3.5], header_fill=LIGHT_TEAL)
    doc.add_heading("12. Final summary", level=1)
    add_bullets(doc, [
        "Real-time correctness includes value correctness and timing correctness.",
        "Transient, intermittent, and permanent faults require different responses.",
        "Redundancy improves fault tolerance, but its timing and resource cost must be bounded.",
        "MTBF and MTTR are different levers. Availability depends on both.",
        "Safety levels turn hazard analysis into architecture and process requirements.",
        "Security controls must protect the timing path as well as data and code.",
        "Formal methods can find deadline-miss paths, but only for a valid model.",
        "ML and distributed systems need explicit treatment of worst-case timing and fault behavior.",
        "Checkpointing is useful when the cost of saving progress is lower than the cost of repeating lost work.",
    ])
    doc.add_heading("13. Image and source credits", level=1)
    doc.add_paragraph("The conceptual figures in this guide are rendered pages from RTS_Real_Time_Systems/RTS_Unit5_Teaching_Notes.pptx. The data-center photograph appears on the teaching-notes title slide and is credited there to Florian Henzler, Wikimedia Commons, CC BY-SA 3.0. The numerical project results are explained in the separate project guide and come from the repository's Python scripts and output files.")
    add_bullets(doc, [
        "RTS_Real_Time_Systems/RTS_Unit5_Teaching_Notes.pptx",
        "RTS_Real_Time_Systems/RTS_Unit5_Presentation.pptx",
        "RTS_Real_Time_Systems/README.md",
        "RTS_Real_Time_Systems/mp5_1_tmr_watchdog/",
        "RTS_Real_Time_Systems/mp5_2_montecarlo_nmr/",
        "RTS_Real_Time_Systems/mp5_3_checkpointing/",
        "_render/RTS_Unit5_Teaching_Notes-01.jpg through -52.jpg",
    ])


def build_notes_document() -> Path:
    """Build and save the lecture-notes explainer document."""
    doc = Document()
    configure_document(doc)
    properties = doc.core_properties
    properties.title = "Real-Time Systems: Unit 5 Lecture Notes Explained"
    properties.subject = "Fault tolerance, safety, security, verification, and real-time systems"
    properties.author = "Prepared for team study"
    add_notes_title(doc)
    add_notes_map(doc)
    add_intro_and_terms(doc)
    add_fault_tolerance(doc)
    add_metrics(doc)
    add_safety(doc)
    add_security(doc)
    add_verification(doc)
    add_emerging(doc)
    add_calculations(doc)
    add_notes_to_projects(doc)
    add_revision_section(doc)
    doc.save(OUT)
    return OUT


if __name__ == "__main__":
    print(build_notes_document())
