"""Mini Project 5.1 Part B - Telecom-aware rule-based IDS over a synthetic signaling log.

Conceptual, software-only model of Section 5.3 signaling-plane monitoring.
Rules: (1) implausible travel, (2) schema/conformance, (3) auth_request burst rate,
(4) non-monotonic timestamps per subscriber.  matplotlib optional (for the threshold plot).

Run:  python3 ids_sim.py [seed]
"""
import random
import sys
from collections import defaultdict

ALLOWED = {"attach", "location_update", "auth_request", "detach"}
FIELDS = ("timestamp", "subscriber_id", "event_type", "country")
# Approx. minimum plausible travel time between countries, minutes (flight + transfers)
COUNTRIES = ["RW", "KE", "UG", "TZ", "FR", "US", "CN"]
REGION = {"RW": 0, "KE": 0, "UG": 0, "TZ": 0, "FR": 1, "US": 2, "CN": 3}


def travel_minutes(a, b):
    if a == b:
        return 0
    return 120 if REGION[a] == REGION[b] else 480   # neighbour vs intercontinental


# ---------------------------------------------------------------- log generation
def generate_signaling_log(n, rng, n_subs=40):
    """Mostly plausible events. Each subscriber has a home country and occasionally
    travels, with enough time between events for the trip to be physically possible."""
    events, state = [], {}
    t = 0
    for _ in range(n):
        t += rng.randint(1, 6)
        sid = f"IMSI{rng.randint(1, n_subs):03d}"
        if sid not in state:
            state[sid] = {"country": rng.choice(COUNTRIES[:4]), "last": t}
        s = state[sid]
        gap = t - s["last"]
        if rng.random() < 0.05:  # try to roam, only if physically plausible
            dest = rng.choice(COUNTRIES)
            if gap >= travel_minutes(s["country"], dest) * 1.5:
                s["country"] = dest
        s["last"] = t
        events.append({"timestamp": t, "subscriber_id": sid,
                       "event_type": rng.choice(["attach", "location_update", "location_update",
                                                 "auth_request", "detach"]),
                       "country": s["country"]})
    return events


def inject_anomalies(events, rng):
    """Inject known anomalies; returns ground-truth list of (rule, event_id)."""
    truth = []
    tmax = events[-1]["timestamp"]

    def add(e, rule):
        e["_id"] = f"INJ{len(truth)+1}"
        events.append(e)
        truth.append((rule, e["_id"]))

    # 1. implausible roaming: same subscriber in RW then US 20 minutes later
    t0 = tmax // 2
    events.append({"timestamp": t0, "subscriber_id": "IMSI900", "event_type": "attach", "country": "RW"})
    add({"timestamp": t0 + 20, "subscriber_id": "IMSI900", "event_type": "location_update", "country": "US"}, "travel")
    # second, subtler one: RW then FR after 300 min (still < 480)
    events.append({"timestamp": t0 + 50, "subscriber_id": "IMSI901", "event_type": "attach", "country": "KE"})
    add({"timestamp": t0 + 350, "subscriber_id": "IMSI901", "event_type": "attach", "country": "FR"}, "travel")
    # 2. malformed: missing country, invalid event type
    add({"timestamp": t0 + 5, "subscriber_id": "IMSI902", "event_type": "attach"}, "schema")
    add({"timestamp": t0 + 7, "subscriber_id": "IMSI903", "event_type": "sms_flood", "country": "RW"}, "schema")
    # 3. burst of auth_requests (e.g. brute-force / signaling storm)
    for k in range(12):
        e = {"timestamp": t0 + 100 + k, "subscriber_id": "IMSI904", "event_type": "auth_request", "country": "UG"}
        if k == 0:
            add(e, "rate")
        else:
            events.append(e)
    # 4. non-monotonic timestamp (log stored out of order for one sub -> injected at end)
    events.append({"timestamp": t0 + 200, "subscriber_id": "IMSI905", "event_type": "attach", "country": "TZ"})
    add({"timestamp": t0 + 150, "subscriber_id": "IMSI905", "event_type": "detach", "country": "TZ"}, "monotonic")
    return truth


# ---------------------------------------------------------------- detector
def detect(events, travel_factor=1.0, rate_window=10, rate_limit=5):
    """Returns list of (rule, event, reason)."""
    flags = []
    by_sub = defaultdict(list)
    for idx, e in enumerate(events):            # arrival (log) order
        missing = [f for f in FIELDS if f not in e]
        if missing:
            flags.append(("schema", e, f"missing field(s) {missing}"))
            continue
        if e["event_type"] not in ALLOWED:
            flags.append(("schema", e, f"invalid event_type '{e['event_type']}'"))
            continue
        by_sub[e["subscriber_id"]].append(e)

    for sid, evs in by_sub.items():
        # Rule 4: non-monotonic timestamps in arrival order
        for a, b in zip(evs, evs[1:]):
            if b["timestamp"] < a["timestamp"]:
                flags.append(("monotonic", b, f"t={b['timestamp']} < previous {a['timestamp']}"))
        s = sorted(evs, key=lambda e: e["timestamp"])
        # Rule 1: implausible travel
        for a, b in zip(s, s[1:]):
            if a["country"] != b["country"]:
                need = travel_minutes(a["country"], b["country"]) * travel_factor
                gap = b["timestamp"] - a["timestamp"]
                if gap < need:
                    flags.append(("travel", b, f"{a['country']}->{b['country']} in {gap} min (< {need:.0f})"))
        # Rule 3: auth_request burst
        auths = [e for e in s if e["event_type"] == "auth_request"]
        i = 0
        for j in range(len(auths)):
            while auths[j]["timestamp"] - auths[i]["timestamp"] > rate_window:
                i += 1
            if j - i + 1 > rate_limit:
                flags.append(("rate", auths[i], f">{rate_limit} auth_request in {rate_window} min"))
                break
    return flags


def score(flags, truth):
    found = {e.get("_id") for _, e, _ in flags}
    tp = sum(1 for _, i in truth if i in found)
    fn = len(truth) - tp
    fp = sum(1 for _, e, _ in flags if "_id" not in e)
    return tp, fp, fn


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    rng = random.Random(seed)
    print("=" * 70)
    print(f"MP 5.1 PART B - Signaling-plane IDS (seed={seed})")
    print("=" * 70)
    log = generate_signaling_log(600, rng)
    truth = inject_anomalies(log, rng)
    flags = detect(log)
    print(f"Events: {len(log)}   injected anomalies: {len(truth)}   flags raised: {len(flags)}\n")
    for rule, e, why in flags:
        tag = e.get("_id", "-- (not injected)")
        print(f"  [{rule:9s}] {tag:18s} {e.get('subscriber_id')} t={e.get('timestamp')}  {why}")
    tp, fp, fn = score(flags, truth)
    print(f"\nSummary vs ground truth: TP={tp}  FP={fp}  FN={fn}")
    for rule, i in truth:
        print(f"  {i} ({rule}) -> {'DETECTED' if any(e.get('_id') == i for _, e, _ in flags) else 'MISSED'}")

    # Lab Task 5: larger log, tune travel threshold
    print("\n[Lab 5] Travel-threshold tuning on a 5,000-event log")
    rng = random.Random(seed + 1)
    big = generate_signaling_log(5000, rng)
    truth = inject_anomalies(big, rng)
    travel_truth = [t for t in truth if t[0] == "travel"]
    rows = []
    print(f"  {'factor':>6} {'travel flags':>12} {'TP':>3} {'FP':>3} {'FN':>3}")
    for f in [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0]:
        fl = [x for x in detect(big, travel_factor=f) if x[0] == "travel"]
        tp, fp, fn = score(fl, travel_truth)
        rows.append((f, tp, fp, fn))
        print(f"  {f:>6} {len(fl):>12} {tp:>3} {fp:>3} {fn:>3}")
    print("  Low factor -> misses subtle trips (FN); high factor -> flags legitimate travellers (FP).")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 4))
        x = [r[0] for r in rows]
        ax.plot(x, [r[2] for r in rows], "o-", label="False positives", color="#c0392b")
        ax.plot(x, [r[3] for r in rows], "s-", label="False negatives", color="#2471a3")
        ax.axvline(1.0, ls="--", color="grey")
        ax.set_xlabel("Travel-time threshold factor (x minimum plausible time)")
        ax.set_ylabel("Count")
        ax.set_title("IDS travel-rule threshold tuning")
        ax.legend()
        fig.tight_layout()
        fig.savefig("ids_threshold_tuning.png", dpi=150)
        print("  plot saved: ids_threshold_tuning.png")
    except ImportError:
        pass


if __name__ == "__main__":
    main()
