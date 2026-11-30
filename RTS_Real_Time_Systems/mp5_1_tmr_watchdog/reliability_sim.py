"""Mini Project 5.1 - TMR voting, reliability metrics and watchdog-based recovery.

Hour-by-hour Monte Carlo of simplex vs TMR (2-of-3 voter) with distinct transient and
permanent faults, plus a software watchdog that turns hangs into bounded MTTR samples.
Unit 5 Sections 5.1 (fault classes, TMR, time redundancy) and 5.2 (MTBF, MTTR, A).

Run: python3 reliability_sim.py        (stdlib only; matplotlib optional for plots)
"""
import math
import random
import statistics

random.seed(42)

HOURS = 200_000
TRIALS = 30
RATE = 0.001                    # per-module failure probability per hour
REPAIR = {"transient": 1, "permanent": 48}   # hours down per fault


# ---------------------------------------------------------------- module model
def simulate_module(hours, failure_rate, fault_type, rng, repair_delay=None):
    """Return a list of booleans 'up' per hour.
    transient: module fails this hour and self-clears on the next hour (e.g. SEU bit-flip).
    permanent: module stays down until an explicit repair delay elapses."""
    if repair_delay is None:
        repair_delay = REPAIR[fault_type]
    up = [True] * hours
    h = 0
    rand = rng.random
    while h < hours:
        if rand() < failure_rate:
            if fault_type == "transient":
                up[h] = False             # bad output this hour only
                h += 1
            elif fault_type == "permanent":
                end = min(hours, h + repair_delay)
                for k in range(h, end):
                    up[k] = False         # stays failed until repaired
                h = end
            else:
                raise ValueError(fault_type)
        else:
            h += 1
    return up


def count_failures(sys_up):
    """Number of up->down transitions and number of down hours."""
    fails, prev, down = 0, True, 0
    for u in sys_up:
        if not u:
            down += 1
            if prev:
                fails += 1
        prev = u
    return fails, down


def simplex_trial(rate, fault_type, rng, hours=HOURS):
    return count_failures(simulate_module(hours, rate, fault_type, rng))


def tmr_trial(rates, fault_type, rng, hours=HOURS, repair=None):
    mods = [simulate_module(hours, r, fault_type, random.Random(rng.random()), repair) for r in rates]
    # majority voter: system fails when >= 2 of 3 modules are down in the same hour
    sys_up = [(a + b + c) >= 2 for a, b, c in zip(*mods)]
    return count_failures(sys_up)


def run(config, fault_type, rates=(RATE,) * 3, trials=TRIALS, hours=HOURS):
    rng = random.Random(f"42-{config}-{fault_type}-{rates}")  # deterministic (hash() is salted per process)
    tot_f = tot_d = 0
    per_trial = []
    for _ in range(trials):
        f, d = simplex_trial(rates[0], fault_type, rng, hours) if config == "simplex" else tmr_trial(rates, fault_type, rng, hours)
        tot_f += f
        tot_d += d
        per_trial.append(f)
    mtbf = trials * hours / tot_f if tot_f else math.inf
    avail = 1 - tot_d / (trials * hours)
    return mtbf, avail, per_trial


def analytical(config, fault_type, rate=RATE):
    r = REPAIR[fault_type]
    if config == "simplex":
        return 1 / rate
    # pair of modules overlaps if the 2nd fails within the 1st's down window (2r-1 hours)
    return 1 / (3 * (2 * r - 1) * rate ** 2)


# ---------------------------------------------------------------- watchdog
def simulate_watchdog(num_hangs, timeout, restart_time, rng, period=1.0):
    """Inject randomly timed hangs in a periodic task (heartbeat every `period`).
    The watchdog fires once `timeout` passes with no heartbeat; MTTR sample =
    actual detection delay + restart_time (<= timeout + restart_time)."""
    samples = []
    for _ in range(num_hangs):
        since_last_beat = rng.uniform(0, period)          # hang occurs mid-period
        detect = max(0.0, timeout - since_last_beat)
        samples.append(detect + restart_time)
    return samples


def watchdog_false_positive_rate(timeout, rng, n=100_000, period=1.0):
    """Healthy task whose heartbeat interval jitters (lognormal, heavy right tail, e.g.
    cache misses / preemption). A late-but-alive heartbeat beyond timeout = false positive."""
    fp = sum(1 for _ in range(n) if period * rng.lognormvariate(0, 0.9) > timeout)
    return fp / n


# ---------------------------------------------------------------- voter overhead
def voter_overhead_trial(bounded, rng, n_jobs=100_000, compute=0.80, deadline=1.0):
    """Each job: compute time + voter time must fit in the deadline.
    bounded: voter takes 0.05..0.10 (deterministic bound).  unbounded: exponential mean 0.05."""
    miss = 0
    for _ in range(n_jobs):
        v = rng.uniform(0.05, 0.10) if bounded else rng.expovariate(1 / 0.05)
        if compute + v > deadline:
            miss += 1
    return miss / n_jobs


def main():
    rows = []
    print("=" * 78)
    print(f"Simplex vs TMR  |  rate={RATE}/h  hours={HOURS:,}  trials={TRIALS}  seed=42")
    print("=" * 78)
    print(f"{'config':8} {'fault':10} {'emp MTBF (h)':>14} {'analyt MTBF':>12} {'dev %':>7} {'emp A':>10} {'trials w/0 fails':>16}")
    res = {}
    for ft in ("transient", "permanent"):
        for cfg in ("simplex", "tmr"):
            mtbf, a, per = run(cfg, ft)
            an = analytical(cfg, ft)
            dev = (mtbf - an) / an * 100 if math.isfinite(mtbf) else float("nan")
            res[(cfg, ft)] = (mtbf, a)
            zero = sum(1 for p in per if p == 0)
            print(f"{cfg:8} {ft:10} {mtbf:>14,.0f} {an:>12,.0f} {dev:>7.1f} {a:>10.6f} {zero:>16}")
            rows.append((cfg, ft, mtbf, an, a))
    print("Note: TMR transient MTBF ~ 1/(3 lambda^2) exceeds the 200k-h run, so most trials see 0 failures"
          "\n      and the few that fail are normal stochastic variance (pooled MTBF over all trials).")

    # -------- watchdog / MTTR lever
    print("\n" + "=" * 78)
    print("Watchdog: MTTR lever (MTBF fixed = empirical simplex permanent MTBF)")
    print("=" * 78)
    mtbf_fixed = res[("simplex", "permanent")][0]
    rng = random.Random(42)
    no_wd_mttr = 120.0  # manual detection + operator restart, hours-equivalent units
    print(f"No watchdog (manual recovery) MTTR={no_wd_mttr:.1f}  A={mtbf_fixed / (mtbf_fixed + no_wd_mttr):.6f}")
    print(f"{'timeout':>8} {'emp MTTR':>9} {'A emp':>10} {'A analyt':>10} {'FP rate':>9}")
    restart = 2.0
    wd_rows = []
    for to in (1, 2, 5, 10, 20):
        mttr = statistics.mean(simulate_watchdog(2000, to, restart, rng))
        a_emp = mtbf_fixed / (mtbf_fixed + mttr)
        a_an = (1 / RATE) / (1 / RATE + to + restart - 0.5)   # mean detection = timeout - period/2
        fp = watchdog_false_positive_rate(to, rng)
        wd_rows.append((to, mttr, a_emp, fp))
        print(f"{to:>8} {mttr:>9.2f} {a_emp:>10.6f} {a_an:>10.6f} {fp:>9.4f}")
    print("Lower timeout -> lower MTTR -> higher availability with MTBF unchanged (independent lever),"
          "\nbut the false-positive (needless restart) rate rises sharply at small timeouts.")

    # -------- Lab tasks
    print("\n[Lab 1] Diverse module failure rates (permanent faults)")
    rng_rates = (0.0005, 0.001, 0.002)
    m_div, a_div, _ = run("tmr", "permanent", rates=rng_rates)
    print(f"  TMR identical (0.001 x3): MTBF={res[('tmr','permanent')][0]:,.0f} h")
    print(f"  TMR diverse {rng_rates}: MTBF={m_div:,.0f} h  (dominated by the two weakest modules)")
    m_s2, _, _ = run("simplex", "permanent", rates=(0.002,) * 3)
    print(f"  Simplex at weakest 0.002: MTBF={m_s2:,.0f} h -> TMR advantage remains large but shrinks"
          " relative to the best single module")

    print("\n[Lab 2] Voter overhead (compute 0.80 of a 1.0 deadline)")
    rng = random.Random(42)
    b = voter_overhead_trial(True, rng)
    u = voter_overhead_trial(False, rng)
    print(f"  bounded voter (0.05-0.10): deadline-miss rate = {b:.4%}")
    print(f"  unbounded voter (exp, mean 0.05): deadline-miss rate = {u:.4%}")
    print("  -> an unbounded voter turns a fault-masking mechanism into a timing-fault source (Sec 5.1).")

    print("\n[Lab 3] Watchdog false positives at two timeouts")
    for to, _, _, fp in wd_rows:
        if to in (2, 10):
            print(f"  timeout={to:>2}: FP rate {fp:.4%} (healthy task restarted needlessly)")

    print("\n[Lab 4] Availability vs MTTR (MTBF fixed = 1000 h)")
    mt = [1, 2, 5, 10, 20, 50, 100]
    prev = None
    for m in mt:
        a = 1000 / (1000 + m)
        gain = "" if prev is None else f"  A lost vs previous {(prev - a) * 100:.3f} pp"
        print(f"  MTTR={m:>4}: A={a:.5f}{gain}")
        prev = a
    print("  Diminishing returns below ~5-10 h: cutting MTTR further buys <0.5 pp of availability each step.")

    # -------- plots
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        labels = ["Simplex\ntransient", "TMR\ntransient", "Simplex\npermanent", "TMR\npermanent"]
        emp = [res[("simplex", "transient")][0], res[("tmr", "transient")][0],
               res[("simplex", "permanent")][0], res[("tmr", "permanent")][0]]
        an = [analytical("simplex", "transient"), analytical("tmr", "transient"),
              analytical("simplex", "permanent"), analytical("tmr", "permanent")]
        x = range(4)
        ax.bar([i - 0.2 for i in x], emp, 0.4, label="Empirical", color="#1f4e79")
        ax.bar([i + 0.2 for i in x], an, 0.4, label="Analytical", color="#85c1e9")
        ax.set_yscale("log")
        ax.set_xticks(list(x), labels)
        ax.set_ylabel("MTBF (hours, log scale)")
        ax.set_title("Empirical vs analytical MTBF (lambda = 0.001/h)")
        ax.legend()
        fig.tight_layout()
        fig.savefig("mtbf_comparison.png", dpi=150)

        fig, ax1 = plt.subplots(figsize=(7, 4))
        t = [r[0] for r in wd_rows]
        ax1.plot(t, [r[2] for r in wd_rows], "o-", color="#1f4e79", label="Availability")
        ax1.set_xlabel("Watchdog timeout (units)")
        ax1.set_ylabel("Availability", color="#1f4e79")
        ax2 = ax1.twinx()
        ax2.plot(t, [r[3] for r in wd_rows], "s--", color="#c0392b", label="False-positive rate")
        ax2.set_ylabel("False-positive rate", color="#c0392b")
        ax1.set_title("Watchdog timeout: availability vs false restarts")
        fig.tight_layout()
        fig.savefig("watchdog_tradeoff.png", dpi=150)

        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(mt, [1000 / (1000 + m) for m in mt], "o-", color="#117a65")
        ax.set_xscale("log")
        ax.set_xlabel("MTTR (h, log)")
        ax.set_ylabel("Availability")
        ax.set_title("Availability vs MTTR (MTBF = 1000 h)")
        fig.tight_layout()
        fig.savefig("availability_vs_mttr.png", dpi=150)
        print("\nPlots: mtbf_comparison.png, watchdog_tradeoff.png, availability_vs_mttr.png")
    except ImportError:
        print("\n(matplotlib not installed - tables only)")


if __name__ == "__main__":
    main()
