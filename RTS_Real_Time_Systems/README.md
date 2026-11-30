# Real-Time Systems — Unit 5 Mini Projects

| Folder | Project | Run |
|---|---|---|
| `mp5_1_tmr_watchdog/` | 5.1 TMR voting, MTBF/MTTR, watchdog | `python3 reliability_sim.py` (~10 s) |
| `mp5_2_montecarlo_nmr/` | 5.2 Monte Carlo sweep Simplex/TMR/5MR/7MR | `python3 nmr_sweep.py` → `sweep_results.csv` |
| `mp5_3_checkpointing/` | 5.3 Checkpoint/rollback interval optimisation | `python3 checkpoint_sim.py` → `results.csv`, `memo.md` |

Deck: `RTS_Unit5_Presentation.pptx`. Scripts use the standard library with fixed seeds; matplotlib (optional) adds the plots.

## How each project is solved
- **5.1** — Steps hour by hour over 200k h × 30 trials with λ=0.001. Transient faults last 1 h; permanent ones are down until a 48 h repair. TMR fails when 2 or more modules are down at once. The watchdog adds MTTR = detection + restart, tested at timeouts 1–20. Lab tasks: diverse failure rates, bounded vs unbounded voter time, false-positive rate, and availability vs MTTR.
- **5.2** — Event-driven simulation with a K-of-N voter. Faults are 30 % transient, each lasting 36 s. Trials keep running until the 95 % CI is under 3 % of the mean. Results are checked against the textbook formula and a transient-aware Markov model; they match within about 2 %.
- **5.3** — W=10 000, C=5, R=10. Faults follow a geometric distribution with p=1/MTBF. The checkpoint interval is swept for 4 MTBF values and compared with Young's √(2CM).
