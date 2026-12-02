# Team plan: 8 members, everyone works on both courses

Each member has **four parts**:
- one part of the **MC lesson**
- one part of the **RTS lesson**
- one role in the **MC project deck**
- one role in the **RTS project deck**

Slide numbers refer to the current decks. Write your name in the table and commit.

## Who does what

| # | Name | MC lesson | RTS lesson | MC project | RTS project |
|---|---|---|---|---|---|
| 1 | _______ | 1–8: intro, short forms, §5.1 threats + analogy | 47–56: §5.10 worked calculations, conclusions | 1–2: opening (host) | 8: **demo** MP 5.3 checkpointing |
| 2 | _______ | 9–13: SIM swap, case studies, jamming, quiz, recap | 40–46: ML, quantization, edge, Byzantine | 3: MP 5.1 how it works | 9–10: results + conclusions (host) |
| 3 | _______ | 14–20: challenge-response, GSM A3/A8/A5, UMTS AKA, 3G additions | 35–39: §5.6 formal verification, timed automata | 4: **demo** MP 5.1 auth + IDS | 7: MP 5.3 how it works |
| 4 | _______ | 21–28: evolution, 5G SUCI, AES-CTR, XOR example, quizzes | 26–34: §5.4–5.5 security, Stuxnet, defence in depth | 9–10: results + conclusions (host) | 6: **demo** MP 5.2 NMR sweep |
| 5 | _______ | 29–36: §5.3 core network, firewalls, IDS, zero trust | 19–25: §5.3 safety standards, ASIL example | 5: MP 5.2 how it works | 3: MP 5.1 how it works |
| 6 | _______ | 37–44: §5.4 eSIM, §5.5 malware, m-commerce | 13–18: §5.2 metrics, availability example | 6: **demo** MP 5.2 malware matrix | 4: **demo** MP 5.1 TMR + watchdog |
| 7 | _______ | 45–50: MDM, ownership models, quiz, recap, §5.7 intro | 8–12: redundancy, TMR, quiz, recap | 7: MP 5.3 how it works | 5: MP 5.2 how it works |
| 8 | _______ | 51–57: privacy laws, quiz, recap, conclusions, review | 1–7: intro, short forms, §5.1 fault classes | 8: **demo** MP 5.3 privacy checker | 1–2: opening (host) |

**Why this split:**
- **Balanced load.** Everyone teaches in both lessons and presents in both project decks. Hosting, "How it works" slides and demos are spread out, so nobody does two demos in the same deck.
- **Demos match teaching where possible:**
  - #3 teaches GSM/UMTS authentication and demos MP 5.1 auth.
  - #6 teaches availability/MTTR and demos the watchdog.
  - #1 teaches the checkpoint formula and demos checkpointing.
  - #8 teaches privacy laws and demos the privacy checker.
- **Lesson parts end on section boundaries**, so nobody stops in the middle of a topic.

## Live demo commands

| Deck | Slide | Presenter | Command (from repo root) |
|---|---|---|---|
| MC | 4 | #3 | `cd MC_Mobile_Communications/mp5_1_auth_ids && python3 auth_sim.py && python3 ids_sim.py` |
| MC | 6 | #6 | `cd MC_Mobile_Communications/mp5_2_malware_matrix && python3 malware_matrix.py` |
| MC | 8 | #8 | `cd MC_Mobile_Communications/mp5_3_privacy_checklist && python3 privacy_checker.py app_profile.json` |
| RTS | 4 | #6 | `cd RTS_Real_Time_Systems/mp5_1_tmr_watchdog && python3 reliability_sim.py` |
| RTS | 6 | #4 | `cd RTS_Real_Time_Systems/mp5_2_montecarlo_nmr && python3 nmr_sweep.py` |
| RTS | 8 | #1 | `cd RTS_Real_Time_Systems/mp5_3_checkpointing && python3 checkpoint_sim.py` |

Whoever presents the "How it works" slide hands over to the demo presenter on the next slide. Agree in advance whose laptop runs the demos.

## Decks
- MC lesson: `MC_Mobile_Communications/MC_Unit5_Teaching_Notes.pptx` (57 slides)
- RTS lesson: `RTS_Real_Time_Systems/RTS_Unit5_Teaching_Notes.pptx` (56 slides)
- MC project: `MC_Mobile_Communications/MC_Unit5_Presentation.pptx` (10 slides)
- RTS project: `RTS_Real_Time_Systems/RTS_Unit5_Presentation.pptx` (10 slides)

## Before the presentation (everyone)
1. Clone the repo and run **both** demos you are linked to: your own, and the one right after your "How it works" slide. Check that the numbers match the "Results at a glance" slide.
2. Read the **speaker notes** for your slides in Presenter View. They are your teaching script.
3. Rehearse your **analogy** and **"Check your understanding"** slides. Ask the class to vote, then click to reveal.
4. Learn the short forms in your parts (MC glossary slides 3–5, RTS 3–4).
5. Learn the slide just before yours, so the handover is smooth.

## Timing guide
- MC lesson ≈ 50–55 min and RTS lesson ≈ 50–55 min: about 6–7 minutes per person in each.
- Each project deck ≈ 15 min: host 2 min, "How it works" 2 min each, demo 3 min each, results 2 min.

## Links
- Repo: https://github.com/irumvag/unit5-mini-projects (private)
- Team whiteboard: https://claude.ai/artifact/T5yeAT4vqH7Jebf9F3nfQK
