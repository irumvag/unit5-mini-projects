# Recommendation Memo — Checkpoint Interval

**Mission:** W = 10,000 units of work, deadline 14,000 units, assumed MTBF = 1,000 units, checkpoint overhead C = 5, recovery overhead R = 10.

**Recommendation:** checkpoint every **100 units**. The empirical optimum is 100, the flat region is 80–120, and Young's √(2CM) = √(2·5·1000) = 100.

**Why**
- *Time redundancy (Sec 5.1).* Rollback re-executes only the work done since the last checkpoint, not the whole task. Expected rework per fault is about T/2 + R ≈ 60 units, compared with up to 10,000 with no checkpoints.
- *Bounded overhead (Sec 5.1).* Each checkpoint has a fixed cost of 5 units. At T = 100 the total budget is 100 × 5 = 500 units (5 %), and this must be counted in the worst-case analysis.
- *MTTR lever (Sec 5.2).* Checkpointing reduces the effective MTTR per fault, which raises availability. MTBF does not change.
- *Deadline margin.* Mean completion is about 11,200 units, and 0 of 400 runs missed the 14,000 deadline. Very large intervals (≥1,000) push completion past 12,000 and start to cause misses.

**Analytical vs empirical.** Young's formula ignores R, faults during the checkpoint itself, and multiple faults in one interval. At small MTBF (500) it gives about 71, while the simulation optimum is about 60. The cost curve is flat near the optimum, so any interval in 80–120 is within statistical noise.

**If MTBF changes.** The optimum scales with √MTBF: about 60 at MTBF 500, 120–150 at 2,000 and about 200 at 5,000. Re-tune the interval when field MTBF data comes in.
