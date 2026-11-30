"""Mini Project 5.3 - Checkpoint and rollback-recovery simulator.

A long-running real-time task with W units of work saves a checkpoint every `interval`
units of progress (cost C each). Faults arrive with per-unit probability 1/MTBF; on a fault
the task rolls back to the last checkpoint and pays a recovery overhead R. We sweep the
interval for several MTBF values, find the empirical optimum and compare it with Young's
approximation T_opt ~ sqrt(2*C*MTBF) (Unit 5, Section 5.10).

Discrete-event implementation: instead of drawing a Bernoulli every time unit we draw the
number of units until the next fault from the equivalent geometric distribution - same
statistics, ~1000x faster.

Run: python3 checkpoint_sim.py      (stdlib; matplotlib optional)
"""
import csv
import math
import random
import statistics

SEED = 7
WORK = 10_000          # units of useful work
C = 5                  # checkpoint overhead (units)
R = 10                 # recovery (restart + state reload) overhead per fault
DEADLINE = 14_000      # mission deadline (units)
MTBFS = [500, 1000, 2000, 5000]
INTERVALS = [10, 20, 30, 40, 50, 60, 70, 80, 100, 120, 150, 200, 250, 300, 400, 600, 1000]
TRIALS = 400


def next_fault(rng, p):
    """Units until the next fault, geometric with per-unit probability p."""
    return int(math.log(1 - rng.random()) / math.log(1 - p)) + 1


def run_with_checkpointing(interval, mtbf, rng):
    p = 1 / mtbf
    t = 0                      # wall clock
    saved = 0                  # progress at last checkpoint
    faults = 0
    until_fault = next_fault(rng, p)
    while saved < WORK:
        seg = min(interval, WORK - saved)
        cost = seg + (C if saved + seg < WORK else 0)  # no checkpoint needed after the last segment
        if until_fault > cost:          # segment + checkpoint complete
            t += cost
            until_fault -= cost
            saved += seg
        else:                           # fault mid-segment: lose the work, roll back
            t += until_fault + R
            faults += 1
            until_fault = next_fault(rng, p)
    return t, faults


def young(mtbf):
    return math.sqrt(2 * C * mtbf)


def sweep():
    rng = random.Random(SEED)
    rows = []
    for m in MTBFS:
        for iv in INTERVALS:
            res = [run_with_checkpointing(iv, m, rng) for _ in range(TRIALS)]
            times = [r[0] for r in res]
            mean = statistics.fmean(times)
            hw = 1.96 * statistics.stdev(times) / math.sqrt(TRIALS)
            miss = sum(1 for x in times if x > DEADLINE) / TRIALS
            # first-order analytic expected time: overhead W*C/T + rework (T/2 + R) per fault
            analytic = WORK + WORK * C / iv + (WORK / m) * (iv / 2 + R) * (1 + (C / iv))
            rows.append({"mtbf": m, "interval": iv, "mean_time": mean, "ci95": hw,
                         "mean_faults": statistics.fmean(r[1] for r in res),
                         "deadline_miss": miss, "analytic_time": analytic})
    return rows


def main():
    rows = sweep()
    with open("results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"W={WORK}  C={C}  R={R}  deadline={DEADLINE}  trials/point={TRIALS}  seed={SEED}\n")
    summary = []
    for m in MTBFS:
        pts = [r for r in rows if r["mtbf"] == m]
        print(f"MTBF={m}")
        print(f"  {'interval':>8} {'mean time':>10} {'+-CI':>6} {'analytic':>9} {'faults':>7} {'P(miss)':>8}")
        for r in pts:
            print(f"  {r['interval']:>8} {r['mean_time']:>10.0f} {r['ci95']:>6.0f} {r['analytic_time']:>9.0f}"
                  f" {r['mean_faults']:>7.1f} {r['deadline_miss']:>8.3f}")
        best = min(pts, key=lambda r: r["mean_time"])
        # "flat region": intervals whose mean is within the CI of the best
        flat = [r["interval"] for r in pts if r["mean_time"] - best["mean_time"] <= best["ci95"] + r["ci95"]]
        y = young(m)
        summary.append((m, best["interval"], best["mean_time"], y, min(flat), max(flat)))
        print(f"  -> empirical optimum {best['interval']} (flat {min(flat)}-{max(flat)}),"
              f" Young sqrt(2CM) = {y:.0f}\n")
    print("Summary: optimal interval vs MTBF")
    print(f"  {'MTBF':>6} {'emp opt':>8} {'flat range':>12} {'Young':>6} {'time@opt':>9}")
    for m, b, t, y, lo, hi in summary:
        print(f"  {m:>6} {b:>8} {f'{lo}-{hi}':>12} {y:>6.0f} {t:>9.0f}")
    print("Shorter MTBF -> shorter optimal interval (~sqrt(MTBF)), as Young predicts. Young slightly"
          "\noverestimates when MTBF is small because it ignores recovery overhead R, faults during"
          "\ncheckpoints and multiple faults per interval (discrete, random fault timing).")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7.5, 4.3))
        cols = ["#c0392b", "#b9770e", "#1f4e79", "#117a65"]
        for c, (m, b, t, y, lo, hi) in zip(cols, summary):
            pts = [r for r in rows if r["mtbf"] == m]
            ax.errorbar([p["interval"] for p in pts], [p["mean_time"] for p in pts],
                        yerr=[p["ci95"] for p in pts], fmt="o-", ms=3, color=c, label=f"MTBF={m}")
            ax.axvline(y, color=c, ls=":", alpha=0.7)
        ax.axhline(DEADLINE, color="k", ls="--", lw=1, label="deadline")
        ax.set_xscale("log")
        ax.set_xlabel("Checkpoint interval (units, log)   dotted = Young sqrt(2CM)")
        ax.set_ylabel("Mean completion time")
        ax.set_ylim(WORK * 0.98, DEADLINE * 1.15)
        ax.set_title("Completion time vs checkpoint interval")
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig("completion_vs_interval.png", dpi=150)

        fig, ax = plt.subplots(figsize=(6.5, 4))
        ms = [s[0] for s in summary]
        ax.plot(ms, [s[1] for s in summary], "o-", label="Empirical optimum", color="#1f4e79")
        ax.plot(ms, [s[3] for s in summary], "s--", label="Young sqrt(2CM)", color="#c0392b")
        ax.set_xlabel("MTBF (units)")
        ax.set_ylabel("Optimal interval")
        ax.set_title("Optimal checkpoint interval vs MTBF")
        ax.legend()
        fig.tight_layout()
        fig.savefig("optimum_vs_mtbf.png", dpi=150)
        print("\nPlots: completion_vs_interval.png, optimum_vs_mtbf.png")
    except ImportError:
        print("\n(matplotlib not installed - tables only)")


if __name__ == "__main__":
    main()
