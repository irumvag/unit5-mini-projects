# Team plan — 8 members

Each member teaches one part of a **teaching deck**. They also present the matching part of a **project deck**, including its **live demo**.
Slide numbers refer to the current decks in this repo. Write your name in the table and commit.

| # | Name | Teaching (lesson deck) | Project (demo deck) | Live demo command |
|---|---|---|---|---|
| 1 | _______ | **MC** slides 1–13: intro, short forms, §5.1 threats | **MC** slides 1–2 + 9–10: opening, results, conclusions | — (hosts the MC demo session) |
| 2 | _______ | **MC** slides 14–28: §5.2 authentication & encryption (GSM, UMTS, 5G, AES) | **MC** slides 3–4: MP 5.1 auth + IDS | `cd MC_Mobile_Communications/mp5_1_auth_ids && python3 auth_sim.py && python3 ids_sim.py` |
| 3 | _______ | **MC** slides 29–40: §5.3 core network, §5.4 SIM/eSIM | **MC** slides 5–6: MP 5.2 malware matrix | `cd MC_Mobile_Communications/mp5_2_malware_matrix && python3 malware_matrix.py` |
| 4 | _______ | **MC** slides 41–57: §5.5–5.6 apps, malware, MDM; §5.7 privacy; close | **MC** slides 7–8: MP 5.3 privacy checker | `cd MC_Mobile_Communications/mp5_3_privacy_checklist && python3 privacy_checker.py app_profile.json` |
| 5 | _______ | **RTS** slides 1–12: intro, short forms, §5.1 fault tolerance | **RTS** slides 1–2 + 9–10: opening, results, conclusions | — (hosts the RTS demo session) |
| 6 | _______ | **RTS** slides 13–25: §5.2 metrics, §5.3 safety standards | **RTS** slides 3–4: MP 5.1 TMR + watchdog | `cd RTS_Real_Time_Systems/mp5_1_tmr_watchdog && python3 reliability_sim.py` |
| 7 | _______ | **RTS** slides 26–39: §5.4–5.5 security, §5.6 formal verification | **RTS** slides 5–6: MP 5.2 Monte Carlo NMR | `cd RTS_Real_Time_Systems/mp5_2_montecarlo_nmr && python3 nmr_sweep.py` |
| 8 | _______ | **RTS** slides 40–56: §5.7 ML / edge / Byzantine, §5.10 worked calculations, close | **RTS** slides 7–8: MP 5.3 checkpointing | `cd RTS_Real_Time_Systems/mp5_3_checkpointing && python3 checkpoint_sim.py` |

Decks:
- MC lesson: `MC_Mobile_Communications/MC_Unit5_Teaching_Notes.pptx`
- MC project: `MC_Mobile_Communications/MC_Unit5_Presentation.pptx`
- RTS lesson: `RTS_Real_Time_Systems/RTS_Unit5_Teaching_Notes.pptx`
- RTS project: `RTS_Real_Time_Systems/RTS_Unit5_Presentation.pptx`

## Why this split
- Each lesson part is one or two whole sections, so nobody stops in the middle of a topic.
- Each person's demo matches what they teach:
  - #2 teaches authentication, then runs the authentication demo.
  - #6 teaches MTBF/MTTR, then runs the watchdog demo.
  - #8 teaches the checkpoint formula, then runs the checkpoint demo.
- #1 and #5 are the hosts. They open and close each deck and keep time. During demos they hand the laptop over.

## Before the presentation (everyone)
1. Clone the repo and run your demo once (see README → Quick start). Make sure the numbers match your "Results" slide.
2. Open your slides in **Presenter View** and read the **speaker notes**: they are your teaching script.
3. Rehearse your **analogy** slide and your **"Check your understanding"** quiz. Ask the class to vote, then click to reveal.
4. Learn the short forms in your part (glossary slides 3–5 in the MC deck, 3–4 in the RTS deck).
5. Prepare one example of your own that is not on the slides.

## Timing guide (1–2 slides per minute, per pptx-design)
- Lesson part: about 10–14 minutes per person (each lesson ≈ 50 min for 4 people).
- Project deck: about 2 minutes per "How it works" slide, about 3 minutes per live demo, about 2 minutes for intro and results. That is ≈ 15 min per course.

## Contact / repo
- Repo: https://github.com/irumvag/unit5-mini-projects (private)
- Team whiteboard: https://claude.ai/artifact/T5yeAT4vqH7Jebf9F3nfQK
