# Mobile Communications — Unit 5 Mini Projects

| Folder | Project | Run |
|---|---|---|
| `mp5_1_auth_ids/` | 5.1 Challenge-response (AKA-style) auth + signaling IDS | `python3 auth_sim.py` · `python3 ids_sim.py` |
| `mp5_2_malware_matrix/` | 5.2 Malware taxonomy & mitigation control matrix | `python3 malware_matrix.py` (see `report.md`) |
| `mp5_3_privacy_checklist/` | 5.3 Privacy checklist (GDPR, CCPA/CPRA, LGPD, DPDP) | `python3 privacy_checker.py app_profile.json` |

Deck: `MC_Unit5_Presentation.pptx`. Rebuild with `../.venv/bin/python ../build_decks.py`.
Scripts use the standard library; matplotlib (optional) adds the PNG charts.

## How each project is solved
- **5.1 A** — Device and HomeNetwork share K. RES = HMAC-SHA256(K, RAND); session key = HMAC(K, "SESSIONKEY"+RAND). Attacker replay, key-guess and random guess all fail. Lab tasks: used-RAND tracking, network token for mutual auth, simplifications vs 5G AKA.
- **5.1 B** — Synthetic log plus 6 injected anomalies. Four rules (travel, schema, auth rate, non-monotonic timestamps) catch all 6 with 0 false positives. A threshold sweep shows the FP/FN trade-off.
- **5.2** — Six categories, each backed by a real case (Pegasus, Anatsa, Simplocker, Joker, BADBOX, HiddenAds). Controls listed at the OS, app-store and MDM layers, with a heat-map of how well each works.
- **5.3** — FitPulse is a made-up fitness app with 7 declared practices. The tool checks 4 rules per framework (GDPR, CCPA/CPRA, LGPD, DPDP) and writes a per-cell matrix plus a gap report. Fixes are in `remediation.md`.
