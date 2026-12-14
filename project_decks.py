"""Short project-presentation decks (≈10 slides each) built around live demos.
For each mini project: one 'how it works' slide, then a LIVE DEMO slide with the exact command
and what to watch for (right side left free for the terminal), then one results slide.

Run: .venv/bin/python project_decks.py   (after the simulations and make_visuals.py)"""
import os

from build_decks import DIAG, ROOT
from deck_kit import AnimDeck
from team_members import PRESENTERS_TITLE, TEAM

MC = os.path.join(ROOT, "MC_Mobile_Communications")
RTS = os.path.join(ROOT, "RTS_Real_Time_Systems")


def mc_project():
    d = AnimDeck("Mobile Communications · Unit 5 Mini Projects")
    d.title("Securing the Mobile Network", "Mobile Communications — Mini Projects 5.1 · 5.2 · 5.3",
            "Three labs, three live demos", "cell_tower.jpg")
    d.presenters(PRESENTERS_TITLE, TEAM)
    d.grid("What we built", [
        ("shield-lock", "5.1 Auth + IDS", "AKA-style login and a signaling attack detector"),
        ("bug", "5.2 Malware matrix", "6 real cases × OS / store / MDM controls"),
        ("gavel", "5.3 Privacy checker", "One app checked against 4 privacy laws")], icon="checklist")
    # 5.1
    d.flow("5.1 How it works", [
        ("Shared key K", "SIM and network; never sent"),
        ("RAND → RES", "RES = HMAC-SHA256(K, RAND)"),
        ("Verify", "Network compares; same session key"),
        ("IDS rules", "Travel · schema · rate · time order")], section="5.1", icon="shield-lock",
        takeaway="Attacker with a copied RAND + RES still fails on a new RAND")
    d.demo("Authentication + IDS", "python3 auth_sim.py && python3 ids_sim.py", [
        "RES matches XRES; same session key",
        "Replay and key-guess both rejected",
        "Rogue base station rejected (Lab 3)",
        "6 / 6 anomalies flagged, 0 false alarms"], "5.1", "MC_Mobile_Communications/mp5_1_auth_ids")
    # 5.2
    d.diagram("5.2 How it works", DIAG("mc_defence_layers.png"), "Real malware cases mapped to three control layers. Source: authors",
              "5.2", "bug", "Each malware type is stopped mostly by one layer")
    d.demo("Malware control matrix", "python3 malware_matrix.py", [
        "Most load-bearing layer per type",
        "malware_matrix.csv / .md written",
        "Heat-map: control_effectiveness.png",
        "Gaps: no store control for zero-click or firmware malware"], "5.2", "MC_Mobile_Communications/mp5_2_malware_matrix")
    # 5.3
    d.diagram("5.3 How it works", DIAG("mc_privacy_flow.png"), "Declared data practices → one rule set per law. Source: authors",
              "5.3", "gavel", "FitPulse: 7 data practices × GDPR, CCPA/CPRA, LGPD, DPDP")
    d.demo("Privacy compliance checker", "python3 privacy_checker.py app_profile.json", [
        "COMPLIANT / GAP matrix per law",
        "Gap reasons, e.g. G2 sensitive data without opt-in",
        "Edit app_profile.json live and re-run",
        "Outputs: compliance_matrix.csv, gap_report.txt"], "5.3", "MC_Mobile_Communications/mp5_3_privacy_checklist")
    d.table("Results at a glance", ["Project", "Key result"], [
        ["5.1 Authentication", "Forgery, replay and rogue base station all rejected"],
        ["5.1 IDS", "6 / 6 planted anomalies detected, 0 false positives"],
        ["5.2 Malware", "Defence in depth needed; app-store controls miss Pegasus and BADBOX"],
        ["5.3 Privacy", "Gaps: GDPR 11 · CCPA 6 · LGPD 14 · DPDP 20; fix consent for location and biometrics first"]],
        None, "Console outputs of the three demos", col_w=[3.2, 9.1], size=18, icon="chart-dots")
    d.closing([("shield-lock", "Secret never leaves the SIM"), ("radar-2", "Telecom-aware rules catch attacks"),
               ("bug", "Layer OS, store and MDM"), ("gavel", "One app, four rulebooks")], "smartphone.jpg")
    d.save(os.path.join(MC, "MC_Unit5_Presentation.pptx"))


def rts_project():
    d = AnimDeck("Real-Time Systems · Unit 5 Mini Projects")
    d.title("Surviving Faults on a Deadline", "Real-Time Systems — Mini Projects 5.1 · 5.2 · 5.3",
            "Three simulations, three live demos", "server_room.jpg")
    d.presenters(PRESENTERS_TITLE, TEAM)
    d.grid("What we built", [
        ("cpu", "5.1 TMR + watchdog", "MTBF lever (redundancy) vs MTTR lever (recovery)"),
        ("chart-dots", "5.2 Monte Carlo NMR", "Simplex vs TMR / 5MR / 7MR across failure rates"),
        ("device-floppy", "5.3 Checkpointing", "Find the interval that finishes fastest")], icon="checklist")
    # 5.1
    d.diagram("5.1 How it works", DIAG("rts_tmr_block.png"), "Three modules + majority voter; watchdog for hangs. Source: authors",
              "5.1", "cpu", "Transient (1 h) and permanent (48 h repair) faults injected hour by hour")
    d.demo("TMR + watchdog simulation", "python3 reliability_sim.py", [
        "TMR MTBF ≫ simplex MTBF",
        "Empirical vs analytical columns",
        "Shorter watchdog timeout → higher availability",
        "…but more false restarts (22 % at timeout 2)"], "5.1", "RTS_Real_Time_Systems/mp5_1_tmr_watchdog")
    # 5.2
    d.flow("5.2 How it works", [
        ("Sweep λ", "1e-4 … 1e-2 per hour"),
        ("K-of-N voter", "Simplex, TMR, 5MR, 7MR"),
        ("Adaptive trials", "Until 95 % CI < 3 % of mean"),
        ("Compare", "Textbook + Markov model")], section="5.2", icon="chart-dots",
        takeaway="Simulation agrees with the transient-aware model within ~2 %")
    d.demo("Monte Carlo NMR sweep", "python3 nmr_sweep.py", [
        "Trials column grows until CI is tight",
        "Crossover: past R_module = 0.5 NMR loses",
        "Recommendation at 3 operating points",
        "sweep_results.csv + 3 plots"], "5.2", "RTS_Real_Time_Systems/mp5_2_montecarlo_nmr")
    # 5.3
    d.diagram("5.3 How it works", DIAG("rts_checkpoint_timeline.png"), "Checkpoint, fault, rollback, recovery. Source: authors",
              "5.3", "refresh", "Sweep 17 intervals × 4 MTBF values; compare with Young √(2·C·MTBF)")
    d.demo("Checkpoint interval sweep", "python3 checkpoint_sim.py", [
        "U-shaped completion time per MTBF",
        "Empirical optimum ≈ Young (100 at MTBF 1000)",
        "Optimum shrinks as MTBF falls",
        "results.csv + plots; memo.md"], "5.3", "RTS_Real_Time_Systems/mp5_3_checkpointing")
    d.table("Results at a glance", ["Project", "Key result"], [
        ["5.1 TMR", "MTBF ≈ 4× simplex (permanent), ≫ 100× (transient); bounded voter = 0 deadline misses"],
        ["5.1 Watchdog", "Timeout 1 → A = 0.9976 but 50 % false restarts; timeout 10 → 0.5 %"],
        ["5.2 NMR", "TMR at λ = 1e-4: R 0.906 → 0.982; at λ = 2e-3 NMR is worse than simplex"],
        ["5.3 Checkpoint", "MTBF 1000: checkpoint every 100 units, ≈ 11,200 < 14,000 deadline"]],
        None, "Console outputs of the three demos", col_w=[2.6, 9.7], size=18, icon="chart-dots")
    d.closing([("cpu", "Redundancy raises MTBF"), ("alarm", "Fast recovery cuts MTTR"),
               ("chart-dots", "NMR helps only while R > 0.5"), ("device-floppy", "Checkpoint ≈ √(2·C·MTBF)")], "server_room.jpg")
    d.save(os.path.join(RTS, "RTS_Unit5_Presentation.pptx"))


if __name__ == "__main__":
    mc_project()
    rts_project()
