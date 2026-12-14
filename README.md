# Unit 5 Mini Projects — Mobile Communications & Real-Time Systems

University of Rwanda · Unit 5 lab manuals (`MC_MP_Unit5.pdf`, `RTS_MP_Unit5.pdf`) with lecture notes (`Unit5_MC.pdf`, `Unit5_RTS.pdf`).
All six mini projects are solved as Python simulations. There is a PowerPoint deck per course and one Word report covering everything.

## Quick start

```bash
git clone <this repo> && cd <repo>
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt      # only needed for charts / decks
```

Every simulation runs with plain `python3` (standard library only); it skips the charts if matplotlib isn't installed.

```bash
cd MC_Mobile_Communications/mp5_1_auth_ids     && python3 auth_sim.py && python3 ids_sim.py
cd MC_Mobile_Communications/mp5_2_malware_matrix && python3 malware_matrix.py
cd MC_Mobile_Communications/mp5_3_privacy_checklist && python3 privacy_checker.py app_profile.json
cd RTS_Real_Time_Systems/mp5_1_tmr_watchdog     && python3 reliability_sim.py   # ~10 s
cd RTS_Real_Time_Systems/mp5_2_montecarlo_nmr   && python3 nmr_sweep.py
cd RTS_Real_Time_Systems/mp5_3_checkpointing    && python3 checkpoint_sim.py
```

Rebuild the diagrams, decks and Word report (from the repo root):

```bash
.venv/bin/python make_visuals.py && .venv/bin/python build_decks.py
cd report_build && npm install docx@9 && node build_report.js
```

## Team

Who presents what: see [TEAM_PLAN.md](TEAM_PLAN.md) (8 members; everyone teaches part of both lessons and has a role in both project decks).

## Presenting

- **Teaching decks** (`*_Teaching_Notes.pptx`): lessons, not just slides. Each section follows: section question → content → *Think of it like…* analogy → worked example → *Check your understanding* quiz (vote, then click to reveal the answer and why) → *Key takeaways*. Open **Presenter View** to read the teaching script in the speaker notes.
- Also: these cover the Unit 5 lecture notes section by section. Every slide fades in. Flow steps, cards and bullet points appear one at a time as you click, so explain each one before clicking to the next.
- **Project decks** (`*_Presentation.pptx`): 11 slides for MC, 13 for RTS; slide 2 lists the presenters. Each project has a "How it works" slide, then a **LIVE DEMO** slide showing the exact command. On the demo slide, switch to a terminal opened at the repo root and run the command (`cd <folder>` first). Then come back for the results slide.

## Repository map

| Path | What it is |
|---|---|
| `MC_Mobile_Communications/` | MC projects · `MC_Unit5_Teaching_Notes.pptx` (58-slide lesson: presenters, analogies, quizzes, worked examples, recaps, speaker notes on every slide) · `MC_Unit5_Presentation.pptx` (11-slide project deck with presenters and live demos) |
| `RTS_Real_Time_Systems/` | RTS projects · `RTS_Unit5_Teaching_Notes.pptx` (57-slide lesson: presenters, analogies, quizzes, worked examples, recaps, speaker notes on every slide) · `RTS_Unit5_Presentation.pptx` (13-slide project deck with presenters, live demos and result screenshots) |
| `Unit5_Mini_Projects_Report.docx` | Full write-up: plan, method, results, lab answers, all code |
| `make_visuals.py` | Draws the explanatory diagrams in `assets/diagrams/` |
| `build_decks.py` | Builds all four decks (calls `project_decks.py` + `teach_decks.py`) |
| `deck_kit.py` | Slide toolkit: Fade transitions, click-by-click Appear animations, flows, grids, demo slides |
| `report_build/build_report.js` | Builds the Word report |
| `assets/` | Diagrams, Tabler icons (MIT), Wikimedia photos (CC BY-SA), UR logo |

## Where each step happens (matches the team whiteboard)

### MC 5.1 — Authentication + signaling IDS · `MC_Mobile_Communications/mp5_1_auth_ids/`
| Step | File → function |
|---|---|
| 1 Setup: shared key K | `auth_sim.py` → `Device`, `HomeNetwork`, `main()` (`K = secrets.token_bytes(32)`) |
| 2 Challenge RAND | `auth_sim.py` → `generate_rand()`, `HomeNetwork.challenge()` |
| 3 Response RES | `auth_sim.py` → `compute_response()`, `Device.respond()` |
| 4 Check + session key | `auth_sim.py` → `HomeNetwork.verify()`, `derive_session_key()` |
| 5 Attack test | `auth_sim.py` → `Attacker.replay()`, `Attacker.guess_key_by_inspection()`; Lab 1/3 in `main()` |
| 6 Build log | `ids_sim.py` → `generate_signaling_log()` |
| 7 Plant attacks | `ids_sim.py` → `inject_anomalies()` |
| 8 Run 4 rules | `ids_sim.py` → `detect()`, `travel_minutes()`, `score()` |

### MC 5.2 — Malware control matrix · `MC_Mobile_Communications/mp5_2_malware_matrix/`
| Step | File → function |
|---|---|
| 1–3 Types, real cases, vector/objective | `malware_matrix.py` → `MATRIX` (`category`, `case`, `vector`, `objective`, `source`) |
| 4 Controls per layer | `malware_matrix.py` → `MATRIX` keys `OS-level`, `App-store-level`, `MDM/enterprise-level` |
| 5 Build matrix + scores | `malware_matrix.py` → `main()` → `malware_matrix.csv`, `.md`, `control_effectiveness.png`; `score` field |
| 6 Empty cells = findings | `malware_matrix.py` → entries marked `(FINDING)` |
| 7 Most load-bearing layer | `main()` printout; discussion in `report.md` |

### MC 5.3 — Privacy checklist · `MC_Mobile_Communications/mp5_3_privacy_checklist/`
| Step | File → function |
|---|---|
| 1 Describe the app | `app_profile.json` |
| 2 Laws → rules | `privacy_checker.py` → `check_gdpr()`, `check_ccpa()`, `check_lgpd()`, `check_dpdp()`, `FRAMEWORKS` |
| 3–4 Check every item, mark GAP/COMPLIANT | `privacy_checker.py` → `main()` loop → `compliance_matrix.csv` |
| 5 Gap report | `main()` → `gap_report.txt` |
| 6 Fixes | `remediation.md` |

### RTS 5.1 — TMR + watchdog · `RTS_Real_Time_Systems/mp5_1_tmr_watchdog/reliability_sim.py`
`simulate_module()` (transient vs permanent faults) · `simplex_trial()` / `tmr_trial()` (2-of-3 voter) · `run()` + `analytical()` (MTBF) · `simulate_watchdog()` (MTTR) · `watchdog_false_positive_rate()` · `voter_overhead_trial()`

### RTS 5.2 — Monte Carlo NMR sweep · `RTS_Real_Time_Systems/mp5_2_montecarlo_nmr/nmr_sweep.py`
`Module.sample()` · `k_of_n_voter()` · `system_lifetime()` · `analytical_R()` / `analytical_mttf()` · `chain_rates()` (transient-aware model) · `mean_ci()` (95 % CI, adaptive trials) · `sweep()` → `sweep_results.csv`

### RTS 5.3 — Checkpointing · `RTS_Real_Time_Systems/mp5_3_checkpointing/checkpoint_sim.py`
`next_fault()` · `run_with_checkpointing()` · `young()` (√(2·C·MTBF)) · `sweep()` → `results.csv`; recommendation in `memo.md`

## Notes
- Seeds are fixed, so your numbers will match the slides and the report.
- Photos are from Wikimedia Commons under CC BY-SA and are credited on the slides. The icons are Tabler Icons (MIT licence).
- The malware case studies come from the cited public sources. Check the links before you submit.
