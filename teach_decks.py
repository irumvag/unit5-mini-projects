"""Teaching (lecture-notes) decks for Unit 5 — Mobile Communications and Real-Time Systems.
Content follows Unit5_MC.pdf (§5.1–5.7) and Unit5_RTS.pdf (§5.1–5.15). Every slide has a visual,
a Fade transition, and its steps/points appear one click at a time.

Run: .venv/bin/python teach_decks.py   (after make_visuals.py and the simulations)"""
import os

from build_decks import DIAG, ROOT
from deck_kit import AnimDeck

MC_DIR = os.path.join(ROOT, "MC_Mobile_Communications")
RTS_DIR = os.path.join(ROOT, "RTS_Real_Time_Systems")


# =====================================================================  MOBILE COMMUNICATIONS
def mc_notes():
    d = AnimDeck("Mobile Communications · Unit 5 Teaching Notes", teaching=True)
    d.title("Mobile Network Security and Applications", "CE80762 Mobile Communications — Unit 5 teaching notes",
            "Who can listen to your phone, and how does the network stop them?", "cell_tower.jpg")
    d.grid("What you will learn", [
        ("alert-triangle", "Threats", "Attacks on radio, device, core network and apps"),
        ("key", "Authentication", "How 2G → 5G prove identity and encrypt"),
        ("server-2", "Core & SIM", "Firewalls, IDS, zero trust, eSIM provisioning"),
        ("gavel", "Apps & privacy", "Malware, MDM, GDPR / CCPA / LGPD / DPDP")], icon="target")

    # ---------------- 5.1
    d.section("5.1", "Security Threats and Attacks", "Where can an attacker strike a mobile network?", "cell_tower.jpg", "alert-triangle")
    d.grid("Threat landscape", [
        ("radar-2", "Eavesdropping", "Intercepting weakly encrypted radio (A5/1 broken)"),
        ("building-broadcast-tower", "IMSI catcher", "Fake base station grabs identity and location"),
        ("bolt", "Denial of service", "Flood radio channels or signaling capacity"),
        ("device-mobile", "SIM cloning / swap", "Copy SIM keys, or trick operator into moving your number"),
        ("users", "Man-in-the-middle", "Relay and alter traffic; easy on 2G"),
        ("bug", "Malware", "Apps that steal, track or charge you"),
        ("world", "Signaling abuse", "SS7 / Diameter assume a trusted club of operators"),
        ("lock-access", "Lesson", "Attackers hit the weakest link, not the cipher")], section="5.1", icon="alert-triangle")
    d.flow("How SIM-swap fraud works", [
        ("Impersonate", "Attacker calls operator pretending to be the victim"),
        ("Number moved", "Operator activates victim's number on attacker's SIM"),
        ("OTP received", "SMS one-time codes now go to the attacker"),
        ("Account takeover", "Email, bank and crypto accounts reset")], section="5.1", icon="device-mobile",
        takeaway="Defence: strong ID checks, account PIN, app-based or hardware authenticators instead of SMS")
    d.table("Real-world case studies", ["Case", "What happened", "Weak link"], [
        ["SS7 account takeover", "SMS one-time passwords intercepted via signaling access", "Legacy signaling protocol"],
        ["IMSI-catcher demos", "Cheap software radios capture IMSIs, intercept calls", "No network authentication (2G)"],
        ["SIM-swap rings", "Numbers hijacked to defeat SMS 2FA", "Customer-service process"],
        ["Signaling storms", "Faulty IoT devices attach/detach repeatedly", "Control-plane capacity"]],
        "5.1", "Section 5.1 notable case studies [1]", col_w=[3.0, 5.6, 3.7], size=18, icon="file-certificate",
        takeaway="Most damage comes from processes and legacy protocols, not broken crypto")
    d.grid("Physical-layer attacks: jamming", [
        ("antenna-bars-5", "Barrage jamming", "Noise across a whole band: cheap, obvious"),
        ("target", "Spot jamming", "Targets one control/sync channel with little power"),
        ("radar-2", "Reactive jamming", "Listens, then jams only key messages: stealthy"),
        ("world", "GNSS spoofing", "Fake GPS timing degrades base-station sync")], section="5.1", icon="antenna-bars-5",
        takeaway="Crypto cannot help: fixes are physical (frequency hopping, smart antennas, RF monitoring)")

    # ---------------- 5.2
    d.section("5.2", "Authentication and Encryption Across Generations", "How did 2G → 5G learn from each other's mistakes?",
              "cell_tower.jpg", "key")
    d.flow("GSM (2G): A3, A8 and A5", [
        ("Challenge", "AuC sends random RAND to the phone"),
        ("A3", "SIM and AuC each compute SRES from Ki + RAND"),
        ("Compare", "Network checks SRES match"),
        ("A8 → A5", "Both derive Kc; A5 encrypts the radio link")], section="5.2", icon="key",
        takeaway="Weakness: phone never checks the network → fake base stations; A5/1, A5/2 breakable")
    d.flow("Evolution: each generation fixes the last", [
        ("2G GSM", "One-way authentication; radio-only encryption"),
        ("3G UMTS AKA", "Mutual authentication (AUTN, SQN); integrity f9"),
        ("4G EPS-AKA", "Key hierarchy; keys bound to serving network"),
        ("5G", "SUCI hides identity; SEPP; user-plane integrity")], section="5.2", icon="chart-line")
    d.diagram("Mutual authentication (AKA) idea", DIAG("mc_aka_sequence.png"),
              "Challenge-response: both sides prove knowledge of K without sending it. Source: authors", "5.2", "shield-lock",
              "Fresh RAND each time → a copied response is useless next time")
    d.flow("5G SUCI: closing the IMSI-catcher gap", [
        ("SUPI", "Permanent subscriber ID (was the IMSI)"),
        ("Encrypt", "Phone encrypts SUPI with home network's public key"),
        ("SUCI over air", "Only the concealed ID is transmitted"),
        ("Home network", "Decrypts SUCI, runs 5G-AKA")], section="5.2", icon="lock-access",
        takeaway="A fake base station now sees only an encrypted, changing identifier")
    d.flow("AES in LTE and 5G (128-EEA2 / NEA2)", [
        ("Session key", "Derived from the key hierarchy, never Ki itself"),
        ("Counter", "Bearer + direction + COUNT form a unique counter"),
        ("AES-CTR", "AES turns counter into a keystream"),
        ("XOR", "Keystream ⊕ plaintext = ciphertext")], section="5.2", icon="lock-access",
        takeaway="Integrity: AES-CMAC (EIA2 / NIA2) adds a MAC to each message · alternatives: SNOW 3G, ZUC")
    d.table("Generations compared", ["Feature", "GSM 2G", "UMTS 3G", "LTE 4G", "5G"], [
        ["Mutual authentication", "No", "Yes", "Yes", "Yes"],
        ["Identity concealment", "No (IMSI in clear)", "Partial", "Partial", "Yes (SUCI)"],
        ["Integrity protection", "No", "Signaling", "Signaling; UP optional", "Signaling + user plane"],
        ["Inter-operator signaling", "SS7, unprotected", "SS7", "Diameter, limited", "SEPP-protected"],
        ["Core security model", "Trusted closed network", "Perimeter", "Perimeter", "API-based, zero trust"]],
        "5.2", "Summary comparison, Section 5.2 [1]", col_w=[2.8, 2.3, 2.1, 2.5, 2.6], size=16, icon="git-compare")

    # ---------------- 5.3
    d.section("5.3", "Core Network Security", "What protects the network behind the radio link?", "server_room.jpg", "server-2")
    d.grid("Protocol-aware firewalls", [
        ("shield-lock", "SS7 / Diameter firewall", "Blocks implausible location or subscriber requests"),
        ("database", "GTP firewall", "Filters malformed user-plane tunnel messages"),
        ("world", "SEPP (5G)", "Authenticates and filters roaming-partner API traffic"),
        ("server-2", "Segmentation", "VLAN, VRF and slice isolation contain a breach")], section="5.3", icon="shield-lock",
        takeaway="Generic IP firewalls can't read SS7 / Diameter / GTP, so filters must understand telecom")
    d.flow("Telecom-aware IDS / IPS", [
        ("Parse", "Decode SS7, Diameter, GTP, SBI messages"),
        ("Detect", "Rate thresholds + protocol conformance"),
        ("Correlate", "Combine with roaming and account-change logs"),
        ("Respond", "IDS alerts; IPS blocks or rate-limits")], section="5.3", icon="radar-2",
        takeaway="Our MP 5.1 Part B builds a mini version: travel, schema, rate and time-order rules")
    d.flow("Zero trust inside the 5G core", [
        ("Request", "Network function wants a service"),
        ("mTLS", "Both NFs authenticate each other"),
        ("OAuth token", "NRF issues a scoped access token"),
        ("Policy check", "Least privilege, per request")],
        section="5.3", icon="lock-access", branches=[("Allowed", "only this operation", "good"),
                                                      ("Denied", "location ≠ trust", "bad")],
        takeaway="Never trust by network location; verify every request, every time")
    d.points("Virtualization (NFV / SDN) risks", [
        "Many NFs share hypervisors and containers",
        "Harden hypervisor and container runtime",
        "Attest NF images before they run",
        "Strict tenant and slice isolation",
        "Vet multi-vendor supply chain"], section="5.3", icon="server-2", side_icon="cpu")

    # ---------------- 5.4
    d.section("5.4", "SIM and eSIM Security", "If the SIM is a chip, who delivers your profile?", "smartphone.jpg", "device-mobile")
    d.flow("eSIM remote provisioning (GSMA RSP)", [
        ("LPA", "User scans QR / activation code on the device"),
        ("SM-DS", "Discovery service points to the right SM-DP+"),
        ("SM-DP+", "Prepares profile encrypted for this eUICC only"),
        ("Secure channel", "Mutually authenticated, certificate chain (GSMA CI)"),
        ("eUICC", "Tamper-resistant chip installs and runs profile")], section="5.4", icon="device-mobile",
        takeaway="Risk shifts from stealing a card to tricking the provisioning process → ID checks matter")

    # ---------------- 5.5 / 5.6
    d.section("5.5", "Mobile Apps, m-Commerce and Malware", "What happens after a malicious app gets in?", "smartphone.jpg", "bug")
    d.flow("Malware: one door, many payloads", [("Trojan", "Fake useful app; sideloaded or slips past review")],
           section="5.5", icon="bug",
           branches=[("Spyware", "steals data, mic, camera", "bad"), ("Banking / overlay", "fake login screens", "bad"),
                     ("Ransomware", "locks or encrypts", "bad"), ("Botnet / SMS fraud", "DDoS, premium SMS", "bad")],
           takeaway="Mitigate at every layer: OS sandbox, app-store vetting, MDM, updates, no sideloading")
    d.grid("m-Commerce security", [
        ("lock-access", "Tokenization", "Card number replaced by a token"),
        ("shield-lock", "Biometrics", "Fingerprint / face on the device"),
        ("key", "TLS", "Encrypted app-to-server traffic"),
        ("device-mobile", "NFC / QR / carrier billing", "Payment channels to protect")], section="5.5", icon="lock-access")
    d.grid("MDM / EMM capabilities", [
        ("checklist", "Policy enforcement", "Passcode, encryption, minimum OS version"),
        ("lock-access", "App allow-listing", "Only approved apps; push business apps"),
        ("alert-triangle", "Remote lock / wipe", "Whole device or only the work container"),
        ("device-mobile", "Containerization (MAM)", "Work profile apart from personal data"),
        ("shield-lock", "Conditional access", "Non-compliant device loses access"),
        ("radar-2", "Mobile threat defense", "Detects bad apps, rogue Wi-Fi, fake base stations")],
        section="5.6", icon="checklist", cols=3)
    d.table("Ownership models", ["Model", "Owner", "Personal use", "IT control", "Approach"], [
        ["BYOD", "Employee", "Unrestricted", "Managed container only", "MAM / containerization"],
        ["COPE", "Organization", "Permitted", "High, full enrollment", "Full MDM + personal profile"],
        ["COBO", "Organization", "No", "Full", "Full MDM, personal use blocked"]],
        "5.6", "Device ownership and deployment models [1]", col_w=[1.6, 2.0, 2.1, 3.1, 3.5], size=18, icon="users",
        takeaway="MDM adds organizational control on top of OS and app-store protections, not instead")

    # ---------------- 5.7
    d.section("5.7", "Mobile Privacy", "Who may know where you are, and why?", "smartphone.jpg", "gavel")
    d.grid("Privacy considerations", [
        ("world", "Location", "Network must know your cell for paging and handover"),
        ("chart-dots", "Metadata", "Who, when, how often reveals relationships"),
        ("checklist", "Permissions", "Granular consent; collect only what is needed"),
        ("gavel", "Regulation", "Consent, retention, breach notification")], section="5.7", icon="gavel")
    d.table("Privacy laws compared", ["Law", "Where", "Model", "Key terms and duties"], [
        ["GDPR", "EU", "Opt-in, lawful basis", "Data minimisation; erase, portability; breach ≤ 72 h; fines ≤ 4 %"],
        ["CCPA / CPRA", "California", "Opt-out of sale/sharing", "Right to know, delete, correct; precise geolocation = SPI"],
        ["LGPD", "Brazil", "Legal basis (GDPR-like)", "Rights to access, delete; ANPD authority"],
        ["DPDP Act", "India", "Notice + consent", "Data Fiduciary / Data Principal; grievance redressal"]],
        "5.7", "Regional frameworks, Section 5.7 [1]", col_w=[1.9, 1.7, 2.9, 5.8], size=17, icon="gavel",
        takeaway="Global apps need region-aware design: 'privacy by design', not afterthought")
    d.closing([("alert-triangle", "Attacks hit the weakest link"), ("key", "2G → 5G: mutual auth, SUCI, AES"),
               ("server-2", "Core: firewalls, IDS, zero trust"), ("gavel", "Layered app, MDM and privacy controls")],
              "cell_tower.jpg")
    d.questions("Review questions", [
        "Why are GSM phones vulnerable to IMSI catchers, and how does 5G SUCI fix it?",
        "Which GSM weakness does UMTS AKA correct?",
        "What does the SEPP do in 5G security?",
        "What is SIM swapping and why does it defeat SMS-based 2FA? Give two mitigations.",
        "Explain AES-CTR in LTE/5G and why session keys are used instead of Ki.",
        "Compare GDPR's opt-in model with CCPA/CPRA's opt-out model."])
    d.references(["University of Rwanda (2026) CE80762 Mobile Communications, Unit 5 Lecture Notes.",
                  "Liyanage, M. et al. (2018) A Comprehensive Guide to 5G Security. Wiley.",
                  "3GPP TS 33.501 Security architecture and procedures for 5G System. www.3gpp.org",
                  "GSMA SGP.21 / SGP.22 Remote SIM Provisioning architecture and specification.",
                  "Images: Wikimedia Commons (CC BY-SA, credited on slides); icons: Tabler Icons (MIT)."])
    d.save(os.path.join(MC_DIR, "MC_Unit5_Teaching_Notes.pptx"))


# =====================================================================  REAL-TIME SYSTEMS
def rts_notes():
    d = AnimDeck("Real-Time Systems · Unit 5 Teaching Notes", teaching=True)
    d.title("Fault Tolerance, Safety and Security", "Real-Time Systems — Unit 5 teaching notes",
            "Correct is not enough: it must be correct on time, even when things break", "server_room.jpg")
    d.grid("What you will learn", [
        ("cpu", "Fault tolerance", "Faults, redundancy, TMR, MTBF / MTTR"),
        ("file-certificate", "Safety standards", "SIL, ASIL, DAL and a braking case study"),
        ("shield-lock", "Security", "Timing attacks, Stuxnet, TrustZone, secure boot"),
        ("checklist", "Assurance & trends", "Model checking, ML, edge, Byzantine faults")], icon="target")

    # ---------------- 5.1
    d.section("5.1", "Fault Tolerance in Real-Time Systems", "How do we stay correct and on time when parts fail?",
              "server_room.jpg", "cpu")
    d.grid("Fault classes", [
        ("bolt", "Transient", "Appears once, disappears (cosmic-ray bit flip, SEU). Most common."),
        ("refresh", "Intermittent", "Recurs under a condition (heat, loose joint). Warns of wear-out."),
        ("alert-triangle", "Permanent", "Stays until repair (burnt transistor, stuck-at fault).")], section="5.1", icon="bolt")
    d.flow("Cheapest remedy first", [
        ("Fault detected", "Output wrong or missing"),
        ("Re-execute", "Assume transient; run again"),
        ("Still failing?", "Fault persists across retries")], section="5.1", icon="refresh",
        branches=[("Recovered", "it was transient", "good"), ("Reconfigure", "switch to redundant unit", "bad")],
        takeaway="Re-running on faulty hardware fails again: permanent faults need a different unit")
    d.grid("Three kinds of redundancy", [
        ("cpu", "Hardware (TMR / NMR)", "Copies + voter. Costs silicon, power, weight. Fast fixed voting."),
        ("code", "Software (N-version)", "Different teams, same spec; recovery blocks. Catches bugs."),
        ("clock", "Time (re-execution)", "Cheapest hardware, but spends the scarcest resource: time.")],
        section="5.1", icon="git-compare",
        takeaway="Every redundancy costs something; in real time that cost must be bounded and budgeted")
    d.diagram("Triple modular redundancy", DIAG("rts_tmr_block.png"),
              "Three modules and a majority voter mask any single fault [1]. Source: authors", "5.1", "cpu",
              "TMR helps only while each module's reliability stays above 0.5")

    # ---------------- 5.2
    d.section("5.2", "Reliability and Availability Metrics", "How do we measure 'how much can we trust it'?",
              "server_room.jpg", "chart-line")
    d.formulas("The core metrics", [
        ("MTBF ≈ 1/λ", "Mean Time Between Failures: higher = fails less often"),
        ("MTTR", "Mean Time To Repair: detect + diagnose + restore"),
        ("A = MTBF / (MTBF + MTTR)", "Availability: fraction of time the system works"),
        ("R(t) = e^(−λt)", "Reliability: chance of surviving to time t (constant λ)")], section="5.2", icon="chart-line",
        takeaway="Two independent levers: raise MTBF (redundancy) or cut MTTR (fast recovery)")
    d.table("The 'nines' of availability", ["Availability", "Nines", "Downtime / year", "Downtime / month"], [
        ["99 %", "two", "≈ 3.65 days", "≈ 7.2 hours"], ["99.9 %", "three", "≈ 8.76 hours", "≈ 43.2 minutes"],
        ["99.99 %", "four", "≈ 52.6 minutes", "≈ 4.3 minutes"], ["99.999 %", "five", "≈ 5.26 minutes", "≈ 25.9 seconds"],
        ["99.9999 %", "six", "≈ 31.5 seconds", "≈ 2.6 seconds"]], "5.2", "Section 5.2 [1]", size=19, icon="clock",
        takeaway="Available is not the same as safe: a brake that fails safe can still be ASIL D compliant")

    # ---------------- 5.3
    d.section("5.3", "Functional Safety Standards", "How does 'reliable enough' become a certifiable requirement?",
              "server_room.jpg", "file-certificate")
    d.flow("Same logic in every safety standard", [
        ("Classify hazard", "Severity of possible harm"),
        ("Assign level", "SIL / ASIL / DAL per function"),
        ("Scale rigor", "Redundancy, testing, formal methods, process")], section="5.3", icon="file-certificate")
    d.table("Integrity levels side by side", ["Stringency", "IEC 61508", "ISO 26262", "DO-178C", "Typical rigor"], [
        ["No safety need", "—", "QM", "DAL E", "Normal quality process"],
        ["Lowest", "SIL 1", "ASIL A", "DAL D", "Basic hazard mitigation"],
        ["Low-moderate", "SIL 2", "ASIL B", "DAL C", "More structural test coverage"],
        ["Moderate-high", "SIL 3", "ASIL C", "DAL B", "Independent verification"],
        ["Highest", "SIL 4", "ASIL D", "DAL A", "MC/DC coverage, formal methods"]],
        "5.3", "Industrial · automotive · airborne software [1]", col_w=[2.2, 1.7, 1.8, 1.7, 4.9], size=18, icon="file-certificate")
    d.flow("Case study: braking control unit (ISO 26262)", [
        ("Hazard", "Loss of braking force"),
        ("S3 · E4 · C3", "Fatal, very frequent, hard to control"),
        ("ASIL D", "Highest automotive level"),
        ("Decompose", "ASIL B(D) + ASIL B(D) channels"),
        ("Architecture", "2 MCUs + comparator + hydraulic fail-safe")], section="5.11", icon="alert-triangle",
        takeaway="The integrity level drives the architecture, and the comparator must run in bounded time")

    # ---------------- 5.4 / 5.5
    d.section("5.4", "Security Threats and Mechanisms", "Why is securing a real-time system different?", "server_room.jpg", "shield-lock")
    d.grid("Why embedded systems are exposed", [
        ("cpu", "Little headroom", "Crypto competes with control loops for cycles"),
        ("world", "Legacy protocols", "Modbus, DNP3: no authentication"),
        ("users", "Physical access", "Debug ports, buses, removable storage"),
        ("clock", "15–30 year lifetimes", "Crypto ages out before the device does")], section="5.4", icon="shield-lock")
    d.grid("Attacks on timing itself", [
        ("chart-dots", "Timing side channel", "Execution time or cache leaks secret keys"),
        ("alarm", "DoS on deadlines", "Task flooding starves high-priority tasks"),
        ("code", "Firmware tampering", "Malicious code persists across reboots")], section="5.4", icon="alarm",
        takeaway="System can stay 'up' while silently missing deadlines")
    d.flow("Stuxnet (2010): the landmark ICS attack", [
        ("USB + zero-days", "Spreads into air-gapped Windows PCs"),
        ("Step7 workstations", "Reaches Siemens engineering software"),
        ("Reprogram PLCs", "S7 controllers vary centrifuge speeds"),
        ("Fake readings", "Operators see 'normal' while damage happens")], section="5.4", icon="bug",
        takeaway="First cyberweapon to cause physical damage through a real-time control loop")
    d.stack("Defence in depth (bottom-up)", [
        ("key", "Hardware root of trust", "Immutable ROM bootloader"),
        ("refresh", "Secure boot chain", "Each stage verifies the next signature"),
        ("shield-lock", "TEE (ARM TrustZone)", "Secure world vs normal world"),
        ("cpu", "RTOS kernel security", "Isolation and access control"),
        ("device-mobile", "Application security", "Authenticated, encrypted messages")], section="5.5", icon="shield-lock",
        takeaway="Every layer costs time: keep secure-world calls off the hard real-time path, count them in WCET")
    d.flow("Cache-timing attack on table-based AES", [
        ("T-table lookups", "Index depends on key + plaintext"),
        ("Cache effect", "Cached entries are faster"),
        ("Measure", "Attacker times many encryptions"),
        ("Recover key", "Statistics reveal key bytes")], section="5.12", icon="chart-dots",
        takeaway="Fix: constant-time code or AES hardware; cache partitioning; bounded jitter only")

    # ---------------- 5.6 / 5.13
    d.section("5.6", "Formal Verification and Model Checking", "Testing finds bugs, but can it prove there are none?",
              "server_room.jpg", "checklist")
    d.flow("Model checking", [
        ("Model", "Timed automaton of scheduler / protocol"),
        ("Property", "e.g. A[] not DeadlineMiss"),
        ("Model checker", "Explores every reachable state (UPPAAL)")], section="5.6", icon="checklist",
        branches=[("Property holds", "for all paths", "good"), ("Counterexample", "exact failing trace", "bad")],
        takeaway="Limit: state-space explosion → abstraction and symbolic techniques")
    d.flow("Timed automaton: a task deadline", [
        ("Idle", "Waiting for release"),
        ("Waiting", "Clock x reset; invariant x ≤ D")], section="5.13", icon="clock",
        branches=[("Completed", "finished with x ≤ D", "good"), ("DeadlineMiss", "x = D, not finished", "bad")],
        takeaway="Safety property: A[] not DeadlineMiss · liveness A<> alone is not a real-time guarantee")

    # ---------------- 5.7 / 5.14
    d.section("5.7", "AI / ML, Edge and Emerging Trends", "Can a neural network sit inside a hard deadline?",
              "server_room.jpg", "chart-dots")
    d.compare("Why ML and hard real time clash",
              ("ML inference is built for", "chart-line", ["Average throughput", "Data-dependent paths", "Shared GPUs / NPUs",
                                                          "Statistical latency, long tail"], "bad"),
              ("Hard real time needs", "clock", ["Proven worst case (WCET)", "One analyzable path", "Temporal isolation",
                                                 "Bounded latency every time"], "good"), section="5.7", icon="git-compare",
              takeaway="Practice today: classical controller keeps authority; ML runs under a runtime safety monitor")
    d.table("Quantization: trading precision for WCET", ["Precision", "Memory", "Latency", "Accuracy impact"], [
        ["FP32", "1×", "1×", "None (reference)"], ["FP16", "0.5×", "≈ 0.4–0.6×", "Usually negligible"],
        ["INT8", "0.25×", "≈ 0.2–0.35×", "Small, needs calibration"], ["INT4", "0.125×", "≈ 0.1–0.2×", "Noticeable unless mitigated"]],
        "5.14", "Illustrative orders of magnitude, Section 5.14 [1]", size=19, icon="cpu",
        takeaway="Judge quantization by whether the tighter latency bound fits the deadline")
    d.flow("Edge, 5G URLLC and real time", [
        ("Device", "Hard deadline loop, fully bounded"),
        ("Edge server", "Time-sensitive coordination; 5G URLLC ≈ 1 ms"),
        ("Cloud", "Training and analytics; seconds+")], section="5.8", icon="antenna-bars-5",
        takeaway="Keep the hard real-time guarantee in the tier that can actually support it")
    d.compare("Byzantine vs fail-silent faults",
              ("Fail-silent (TMR)", "cpu", ["Faulty module is wrong or silent", "Same value seen by all", "Majority vote: N ≥ 2f + 1"], None),
              ("Byzantine", "alert-triangle", ["Faulty node may lie differently to each", "Cross-checking needed",
                                               "Agreement needs N ≥ 3f + 1"], "bad"), section="5.15", icon="users",
              takeaway="Synchronous (bounded-delay) systems make bounded-time Byzantine agreement possible (FLP does not apply)")
    d.grid("Trends and open challenges (2026)", [
        ("server-2", "Mixed criticality", "Safety + infotainment on one multicore chip"),
        ("lock-access", "Long-lived security", "Crypto agility, secure update, post-quantum"),
        ("file-certificate", "Certifying ML", "Standards still evolving")], section="5.9", icon="world")

    # ---------------- 5.10 worked numbers
    d.section("5.10", "Worked Reliability Calculations", "Let's put numbers on simplex, TMR and checkpoints",
              "server_room.jpg", "chart-line")
    d.formulas("Simplex vs TMR vs 5MR (λ = 0.0001/h, t = 1000 h)", [
        ("R = e^(−0.1) ≈ 0.9048", "Simplex: 9.5 % chance of failure"),
        ("R_TMR = 3R² − 2R³ ≈ 0.9747", "TMR: failure drops to 2.5 %, at 3× hardware"),
        ("R_5MR ≈ 0.9922", "5MR: 0.8 %, at 5× hardware"),
        ("TMR > simplex ⇔ R > 0.5", "Crossover at t = ln2/λ ≈ 6,931 h")], section="5.10", icon="chart-line",
        takeaway="Diminishing returns: redundancy needs repair, not 'fit and forget'")
    d.figure("The crossover in our simulation", os.path.join(RTS_DIR, "mp5_2_montecarlo_nmr", "reliability_sweep.png"),
             "Mission reliability vs module failure rate (MP 5.2 simulation)", "5.10", "chart-line",
             "Past R_module = 0.5, more modules make things worse")
    d.formulas("Optimal checkpoint interval (Young)", [
        ("T_opt ≈ √(2·C·M)", "C = checkpoint cost, M = MTBF"),
        ("√(2 × 2 s × 3.6 M s) ≈ 3,795 s", "Example: M = 1000 h, C = 2 s → checkpoint ≈ every 63 min"),
        ("C ↑ ⇒ T ↑ ;  M ↓ ⇒ T ↓", "Expensive checkpoints: less often · unreliable system: more often")],
        section="5.10", icon="device-floppy")
    d.diagram("Checkpoint, fault, rollback", DIAG("rts_checkpoint_timeline.png"),
              "Overhead vs rework on one timeline. Source: authors", "5.10", "refresh",
              "Time spent on a reliability mechanism must be justified by the time it saves")
    d.closing([("cpu", "Redundancy raises MTBF, recovery cuts MTTR"), ("file-certificate", "Integrity level drives design"),
               ("shield-lock", "Security must stay time-bounded"), ("checklist", "Prove timing, don't just test")],
              "server_room.jpg")
    d.references(["University of Rwanda (2026) Real-Time Systems, Unit 5 Lecture Notes (§5.1–5.15).",
                  "IEC 61508; ISO 26262; RTCA DO-178C functional safety standards.",
                  "Young, J. W. (1974) A first order approximation to the optimum checkpoint interval. CACM 17(9).",
                  "Koren, I. & Krishna, C. M. (2020) Fault-Tolerant Systems (2nd ed.). Morgan Kaufmann.",
                  "Images: Wikimedia Commons (CC BY-SA, credited on slides); icons: Tabler Icons (MIT)."])
    d.save(os.path.join(RTS_DIR, "RTS_Unit5_Teaching_Notes.pptx"))


if __name__ == "__main__":
    mc_notes()
    rts_notes()
