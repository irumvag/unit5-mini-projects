"""Mini Project 5.3 - Privacy-compliance checklist tool (GDPR, CCPA/CPRA, LGPD, DPDP Act).

Reads app_profile.json (declared data practices), applies a small explicit rule set per
framework (Unit 5, Section 5.7), prints a gap report and writes:
  compliance_matrix.csv  - one row per practice, one column per framework
  gap_report.txt         - every gap with its rule and reason
  compliance_chart.png   - gaps per framework (if matplotlib is available)
Standard library only (matplotlib optional).  Educational model - not legal advice.
"""
import csv
import json
import sys

OK, GAP, NA = "COMPLIANT", "GAP", "N/A"
AFFIRMATIVE = {"opt_in_dialog"}            # freely given, specific, unambiguous consent
LAWFUL_NON_CONSENT = {"contract"}          # necessity for contract performance


def _retention(p, prof):
    r = p["retention_days"]
    if r is None:
        return "no defined retention period (storage limitation)"
    if r > prof["max_reasonable_retention_days"]:
        return f"retention {r} d exceeds {prof['max_reasonable_retention_days']} d policy"
    return None


# ---------------------------------------------------------------- rule sets
def check_gdpr(p, prof):
    """GDPR (EU): affirmative lawful basis; location/metadata & biometric/health = sensitive,
    need explicit opt-in; bundled consent invalid; storage limitation; sharing needs basis."""
    issues = []
    if p["consent"] not in AFFIRMATIVE | LAWFUL_NON_CONSENT:
        issues.append(f"G1 no affirmative lawful basis ('{p['consent']}' is not opt-in consent)")
    if p["sensitive"] and p["consent"] != "opt_in_dialog":
        issues.append("G2 sensitive data (location/health/biometric) without explicit opt-in")
    if (rr := _retention(p, prof)):
        issues.append("G3 " + rr)
    if p["shared_with"] and p["consent"] not in AFFIRMATIVE:
        issues.append(f"G4 third-party sharing {p['shared_with']} without consent")
    return issues


def check_ccpa(p, prof):
    """CCPA/CPRA (California): largely opt-out - sale/sharing needs a 'Do Not Sell or Share'
    mechanism; precise geolocation & biometrics are Sensitive Personal Information (right to
    limit use); notice at collection; retention must be disclosed/limited (CPRA)."""
    issues = []
    if (p["sold"] or p["shared_with"]) and not prof["notice"]["do_not_sell_link"]:
        issues.append("C1 sale/sharing without a 'Do Not Sell or Share My Personal Information' opt-out")
    if p["sensitive"] and p["consent"] == "bundled_terms":
        issues.append("C2 Sensitive Personal Information without 'Limit the Use' option")
    if not prof["notice"]["lists_purposes"]:
        issues.append("C3 no notice at collection of purposes")
    if p["retention_days"] is None:
        issues.append("C4 retention period not disclosed (CPRA)")
    return issues


def check_lgpd(p, prof):
    """LGPD (Brazil): valid legal basis analogous to GDPR (consent, legitimate interest,
    contract); sensitive data (health, biometric) needs specific, highlighted consent;
    controller must name an encarregado (DPO); necessity/retention."""
    issues = []
    if p["consent"] not in AFFIRMATIVE | LAWFUL_NON_CONSENT | {"opt_out_setting"}:
        issues.append("L1 no valid legal basis (bundled terms are not specific consent)")
    if p["consent"] == "opt_out_setting" and p["sold"]:
        issues.append("L1 legitimate interest cannot justify sale of data")
    if p["sensitive"] and p["consent"] != "opt_in_dialog":
        issues.append("L2 sensitive personal data without specific, highlighted consent")
    if not prof["notice"]["dpo_named"]:
        issues.append("L3 no encarregado (DPO) contact published")
    if (rr := _retention(p, prof)):
        issues.append("L4 " + rr)
    return issues


def check_dpdp(p, prof):
    """DPDP Act (India): Data Fiduciary needs free, specific, informed, unambiguous consent of
    the Data Principal via clear notice, or a defined 'legitimate use'; erase when purpose is
    served; publish grievance-redressal contact."""
    issues = []
    if p["consent"] not in AFFIRMATIVE | LAWFUL_NON_CONSENT:
        issues.append("D1 Data Fiduciary lacks clear affirmative consent of the Data Principal")
    if not prof["notice"]["plain_language"]:
        issues.append("D2 notice to Data Principal not in clear, plain language")
    if (rr := _retention(p, prof)):
        issues.append("D3 " + rr + " (erase once purpose served)")
    if not prof["notice"]["grievance_officer"]:
        issues.append("D4 no grievance-redressal contact for Data Principals")
    return issues


FRAMEWORKS = {"GDPR": check_gdpr, "CCPA/CPRA": check_ccpa, "LGPD": check_lgpd, "DPDP Act": check_dpdp}


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "app_profile.json"
    prof = json.load(open(path))
    results = {}
    for p in prof["practices"]:
        for fw, fn in FRAMEWORKS.items():
            iss = fn(p, prof)
            results[(p["id"], fw)] = (GAP if iss else OK, iss)

    print(f"App: {prof['app']}\n")
    hdr = f"{'ID':<3} {'Practice':<32}" + "".join(f"{fw:>12}" for fw in FRAMEWORKS)
    print(hdr + "\n" + "-" * len(hdr))
    for p in prof["practices"]:
        print(f"{p['id']:<3} {p['category']:<32}" + "".join(f"{results[(p['id'], fw)][0]:>12}" for fw in FRAMEWORKS))

    lines, counts = [], {}
    for fw in FRAMEWORKS:
        gaps = [(pid, i) for (pid, f), (s, iss) in results.items() if f == fw for i in iss]
        counts[fw] = len(gaps)
        lines.append(f"\n=== {fw}: {len(gaps)} gap(s)")
        lines += [f"  {pid}: {i}" for pid, i in gaps]
    report = "\n".join(lines)
    print(report)
    open("gap_report.txt", "w").write(report.strip() + "\n")
    with open("compliance_matrix.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "practice"] + list(FRAMEWORKS) + ["reasons"])
        for p in prof["practices"]:
            st = [results[(p["id"], fw)] for fw in FRAMEWORKS]
            w.writerow([p["id"], p["category"]] + [s for s, _ in st] + ["; ".join(i for _, iss in st for i in iss)])
    print("\nWrote compliance_matrix.csv, gap_report.txt")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.bar(list(counts), list(counts.values()), color=["#1f4e79", "#2e86c1", "#117a65", "#b9770e"])
        for i, v in enumerate(counts.values()):
            ax.text(i, v + 0.2, str(v), ha="center")
        ax.set_ylabel("Gaps found")
        ax.set_title("FitPulse compliance gaps per framework")
        fig.tight_layout()
        fig.savefig("compliance_chart.png", dpi=150)
        print("Wrote compliance_chart.png")
    except ImportError:
        pass


if __name__ == "__main__":
    main()
