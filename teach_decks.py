"""Teaching (lesson) decks for Unit 5 — Mobile Communications and Real-Time Systems.

Built to TEACH, not only present:
  * every slide carries speaker notes: a plain-language teaching script for the presenter,
  * each section has an everyday analogy, a 'Check your understanding' quiz (answer on click),
    worked examples with step-by-step numbers, and a 'Key takeaways' recap,
  * abbreviations are spelled out in glossary slides (glossary_terms.py),
  * Fade transitions and click-by-click Appear animations (deck_kit.py).
Content follows Unit5_MC.pdf (§5.1–5.7) and Unit5_RTS.pdf (§5.1–5.15).

Run: .venv/bin/python teach_decks.py   (after make_visuals.py and the simulations)"""
import os

import glossary_terms as G
from build_decks import DIAG, ROOT
from deck_kit import AnimDeck
from team_members import PRESENTERS_NOTE, PRESENTERS_TITLE, TEAM

MC_DIR = os.path.join(ROOT, "MC_Mobile_Communications")
RTS_DIR = os.path.join(ROOT, "RTS_Real_Time_Systems")


# =====================================================================  MOBILE COMMUNICATIONS
def mc_notes():
    d = AnimDeck("Mobile Communications · Unit 5 Teaching Notes", teaching=True)
    d.title("Mobile Network Security and Applications", "CE80762 Mobile Communications — Unit 5 lesson",
            "Who can listen to your phone, and how does the network stop them?", "cell_tower.jpg")
    d.note("Open with the hook question. Ask the class: when you make a call, who could be listening? "
           "Collect a few answers (a neighbour, the operator, a hacker). This unit explains every place an attacker "
           "can strike a mobile network, and the defence each generation added.")
    d.presenters(PRESENTERS_TITLE, TEAM)
    d.note(PRESENTERS_NOTE)
    d.grid("What you will learn", [
        ("alert-triangle", "Threats", "Attacks on radio, device, core network and apps"),
        ("key", "Authentication", "How 2G → 5G prove identity and encrypt"),
        ("server-2", "Core & SIM", "Firewalls, IDS, zero trust, eSIM provisioning"),
        ("gavel", "Apps & privacy", "Malware, MDM, GDPR / CCPA / LGPD / DPDP")], icon="target")
    d.note("These are the four parts of the lesson. Reveal each card and say one sentence about it. "
           "Tell students the next three slides are a glossary they can come back to whenever a short form appears.")
    d.glossary("Short forms (1/3): radio & identity", G.MC1, icon="file-certificate")
    d.note("Do not read the whole table. Point out the pattern: almost every term is either an identity (IMSI, SUPI, SUCI), "
           "a secret (Ki, Kc, CK, IK) or a message in the login exchange (RAND, SRES, RES, AUTN). Students should keep this slide open.")
    d.glossary("Short forms (2/3): network & crypto", G.MC2, icon="file-certificate")
    d.note("Network parts (AuC, HLR, MSC/VLR, BTS) are the places where checks happen. Protocols (SS7, Diameter, GTP) are "
           "the languages operators speak to each other. We will meet each one again in context.")
    d.glossary("Short forms (3/3): SIM, apps & privacy", G.MC3, icon="file-certificate")
    d.note("These appear in the second half of the lesson: eSIM, enterprise device management and privacy laws.")

    # ---------------- 5.1
    d.section("5.1", "Security Threats and Attacks", "Where can an attacker strike a mobile network?", "cell_tower.jpg", "alert-triangle")
    d.note("Section 5.1. Key idea: a mobile network has four attack surfaces — the radio link, the phone, the operator's core "
           "network and the apps. Keep these four in mind; every threat on the next slide fits into one of them.")
    d.grid("Threat landscape", [
        ("radar-2", "Eavesdropping", "Intercepting weakly encrypted radio (A5/1 broken)"),
        ("building-broadcast-tower", "IMSI catcher", "Fake base station grabs identity and location"),
        ("bolt", "Denial of service", "Flood radio channels or signaling capacity"),
        ("device-mobile", "SIM cloning / swap", "Copy SIM keys, or trick operator into moving your number"),
        ("users", "Man-in-the-middle", "Relay and alter traffic; easy on 2G"),
        ("bug", "Malware", "Apps that steal, track or charge you"),
        ("world", "Signaling abuse", "SS7 / Diameter assume a trusted club of operators"),
        ("lock-access", "Lesson", "Attackers hit the weakest link, not the cipher")], section="5.1", icon="alert-triangle")
    d.note("Reveal one card at a time and ask students which attack surface it belongs to. Eavesdropping and IMSI catchers: radio. "
           "SIM cloning and malware: device. Signaling abuse: core. SIM swap is special — it attacks a human process at the "
           "operator, not technology. The last card is the lesson of the whole section.")
    d.analogy("Think of it like…", [
        ("IMSI catcher (fake base station)", "A fake bank branch: you hand your card to the wrong counter"),
        ("Eavesdropping on 2G radio", "Talking through a thin wall: anyone next door can listen"),
        ("SIM swap", "Convincing a locksmith you own the house, so he gives you new keys"),
        ("SS7 signaling abuse", "Forged letters between post offices that trust each other blindly")], section="5.1", icon="users")
    d.note("Analogies help students remember the mechanism. Stress the SIM-swap one: the locksmith (operator) is tricked; "
           "the lock (encryption) is never broken. That is why stronger crypto does not stop SIM swaps.")
    d.flow("How SIM-swap fraud works", [
        ("Impersonate", "Attacker calls operator pretending to be the victim"),
        ("Number moved", "Operator activates victim's number on attacker's SIM"),
        ("OTP received", "SMS one-time codes now go to the attacker"),
        ("Account takeover", "Email, bank and crypto accounts reset")], section="5.1", icon="device-mobile",
        takeaway="Defence: strong ID checks, account PIN, app-based or hardware authenticators instead of SMS")
    d.note("Walk through the four steps slowly. Ask: at which step could we stop it? Step 1 (better identity checks at the operator) "
           "and step 3 (do not use SMS codes for important accounts — use an authenticator app). This is why banks are moving away from SMS.")
    d.table("Real-world case studies", ["Case", "What happened", "Weak link"], [
        ["SS7 account takeover", "SMS one-time passwords intercepted via signaling access", "Legacy signaling protocol"],
        ["IMSI-catcher demos", "Cheap software radios capture IMSIs, intercept calls", "No network authentication (2G)"],
        ["SIM-swap rings", "Numbers hijacked to defeat SMS 2FA", "Customer-service process"],
        ["Signaling storms", "Faulty IoT devices attach/detach repeatedly", "Control-plane capacity"]],
        "5.1", "Section 5.1 notable case studies [1]", col_w=[3.0, 5.6, 3.7], size=18, icon="file-certificate",
        takeaway="Most damage comes from processes and legacy protocols, not broken crypto")
    d.note("Read the 'weak link' column out loud. None of these broke modern encryption. This is the single most important "
           "message of 5.1: defend the whole system, not only the radio link.")
    d.grid("Physical-layer attacks: jamming", [
        ("antenna-bars-5", "Barrage jamming", "Noise across a whole band: cheap, obvious"),
        ("target", "Spot jamming", "Targets one control/sync channel with little power"),
        ("radar-2", "Reactive jamming", "Listens, then jams only key messages: stealthy"),
        ("world", "GNSS spoofing", "Fake GPS timing degrades base-station sync")], section="5.1", icon="antenna-bars-5",
        takeaway="Crypto cannot help: fixes are physical (frequency hopping, smart antennas, RF monitoring)")
    d.note("Jamming happens before any message is even received, so encryption cannot help — you cannot decrypt a message "
           "you never got. Defences are radio techniques: frequency hopping, directional antennas and finding the jammer.")
    d.quiz("Why does SIM-swap fraud still work even though 4G/5G encryption is strong?",
           ["The attacker breaks AES", "It tricks the operator's customer process, not the crypto",
            "It jams the radio channel", "It clones the SIM chip"], 1,
           "SIM swapping is social engineering: the operator is convinced to move the number. The encryption is never attacked, "
           "so only better identity checks and non-SMS authentication stop it.", section="5.1")
    d.note("Give students 30 seconds to choose, ask for a show of hands, then click to reveal. Discuss why A and D are wrong.")
    d.recap("Key takeaways: threats", [
        "Four attack surfaces: radio, device, core network, apps",
        "Fake base stations exploit one-way authentication in 2G",
        "SIM swap and SS7 abuse beat SMS codes without breaking crypto",
        "Jamming is physical: only radio techniques defend against it"], section="5.1")
    d.note("Ask a student to summarise 5.1 in one sentence before revealing the points.")

    # ---------------- 5.2
    d.section("5.2", "Authentication and Encryption Across Generations", "How did 2G → 5G learn from each other's mistakes?",
              "cell_tower.jpg", "key")
    d.note("Section 5.2 is the heart of the unit. Two questions every generation answers: how does the phone prove who it is "
           "(authentication), and how is the conversation hidden (encryption)?")
    d.analogy("The idea behind challenge-response", [
        ("Shared secret key Ki", "A secret recipe only you and your bank know"),
        ("RAND challenge", "The bank names random ingredients: 'make it with these'"),
        ("SRES / RES response", "You cook the dish; only someone with the recipe gets the same taste"),
        ("Session key Kc / CK", "Today's padlock code, made from the recipe; changes every visit")],
        section="5.2", icon="key", intro="You prove you know a secret without ever saying it")
    d.note("This is the most important analogy of the unit. The secret (recipe) never travels. Only the result travels, "
           "and because the ingredients (RAND) change every time, copying yesterday's dish is useless today.")
    d.flow("GSM (2G): A3, A8 and A5", [
        ("Challenge", "AuC sends random RAND to the phone"),
        ("A3", "SIM and AuC each compute SRES from Ki + RAND"),
        ("Compare", "Network checks SRES match"),
        ("A8 → A5", "Both derive Kc; A5 encrypts the radio link")], section="5.2", icon="key",
        takeaway="Weakness: phone never checks the network → fake base stations; A5/1, A5/2 breakable")
    d.note("Four steps of a GSM login. A3 is the 'authentication' algorithm (makes SRES), A8 the 'key' algorithm (makes Kc), "
           "A5 the cipher that uses Kc. Point out the missing step: the phone never checks the network. Remember this.")
    d.diagram("GSM in detail: A3, A8 and A5 on both sides", DIAG("mc_gsm_a3a8a5.png"),
              "SIM and AuC compute independently; matching SRES authenticates, Kc feeds A5 [1]. Source: team whiteboard",
              "5.2", "key", "Only the network checks the phone: one-way authentication")
    d.note("Trace the diagram with your finger. Left and right sides are mirror images: both compute the same thing from the same Ki "
           "and RAND. Only RAND and SRES cross the air. Ki and Kc never do. The diamond in the middle is the only check — and it is done by the network.")
    d.diagram("3G UMTS AKA: network proves itself too", DIAG("mc_umts_aka.png"),
              "Amber = what 3G added: AUTN with SQN and MAC checked by the USIM [1]. Source: team whiteboard",
              "5.2", "shield-lock", "Mutual authentication: fake base stations fail the MAC check")
    d.note("Compare with the GSM picture. The amber parts are new. The network now sends AUTN, which contains a MAC that only "
           "the real network can compute, and a sequence number SQN so old messages cannot be replayed. The phone checks these "
           "first — a fake base station fails here. Then the usual response check happens.")
    d.glossary("Key to the GSM and UMTS diagrams", G.GSMKEY, "5.2", icon="key", note="Every short form in the two diagrams above")
    d.note("Use this slide to answer 'what does this letter mean?' questions while looking at the two diagrams.")
    d.table("What 3G added over 2G", ["Feature", "GSM (2G)", "UMTS (3G)"], [
        ["Authentication", "One-way: network checks phone", "Mutual: both sides check"],
        ["Replay protection", "None, RAND can be reused", "SQN freshness check"],
        ["Cipher key", "Kc, 64-bit", "CK, 128-bit"],
        ["Integrity", "None", "IK with f9"],
        ["Algorithms", "A3/A8 (COMP128), A5", "f1–f5, KASUMI (f8/f9)"],
        ["Fake base station", "Possible", "Blocked by MAC check"],
        ["Encryption ends at", "BTS", "RNC (deeper in network)"]],
        "5.2", "GSM vs UMTS security, from the team whiteboard and Section 5.2 [1]", col_w=[3.0, 4.6, 4.7], size=18,
        icon="git-compare")
    d.note("Each row is a weakness of 2G and its fix in 3G. Integrity (IK) is new: it detects if someone changes a message, "
           "not only reads it. Longer keys (128-bit) make brute force impossible.")
    d.flow("Evolution: each generation fixes the last", [
        ("2G GSM", "One-way authentication; radio-only encryption"),
        ("3G UMTS AKA", "Mutual authentication (AUTN, SQN); integrity f9"),
        ("4G EPS-AKA", "Key hierarchy; keys bound to serving network"),
        ("5G", "SUCI hides identity; SEPP; user-plane integrity")], section="5.2", icon="chart-line")
    d.note("Tell it as a story: 2G could be fooled by fake masts, so 3G added mutual authentication. 4G made separate keys for "
           "separate jobs, so one stolen key does not unlock everything. 5G finally hid the subscriber identity itself.")
    d.flow("5G SUCI: closing the IMSI-catcher gap", [
        ("SUPI", "Permanent subscriber ID (was the IMSI)"),
        ("Encrypt", "Phone encrypts SUPI with home network's public key"),
        ("SUCI over air", "Only the concealed ID is transmitted"),
        ("Home network", "Decrypts SUCI, runs 5G-AKA")], section="5.2", icon="lock-access",
        takeaway="A fake base station now sees only an encrypted, changing identifier")
    d.note("Analogy: before 5G your name was written on the outside of the envelope. With SUCI it is inside a sealed envelope "
           "only your home operator can open. IMSI catchers collect only useless sealed envelopes.")
    d.flow("AES in LTE and 5G (128-EEA2 / NEA2)", [
        ("Session key", "Derived from the key hierarchy, never Ki itself"),
        ("Counter", "Bearer + direction + COUNT form a unique counter"),
        ("AES-CTR", "AES turns counter into a keystream"),
        ("XOR", "Keystream ⊕ plaintext = ciphertext")], section="5.2", icon="lock-access",
        takeaway="Integrity: AES-CMAC (EIA2 / NIA2) adds a MAC to each message · alternatives: SNOW 3G, ZUC")
    d.note("AES itself encrypts fixed-size blocks. In counter mode we encrypt a counter instead of the message, and XOR the "
           "result with the message. The next slide shows the XOR with real bits.")
    d.worked("Worked example: XOR encryption in AES-CTR", [
        "Plaintext bits P = 1011", "AES keystream K = 0110 (from the counter)", "XOR rule: same bits → 0, different → 1"], [
        ("Encrypt", "C = P ⊕ K = 1011 ⊕ 0110 = 1101"),
        ("Send over air", "Eavesdropper sees only 1101"),
        ("Decrypt", "P = C ⊕ K = 1101 ⊕ 0110 = 1011")],
        "XOR with the same keystream twice gives the message back; without K, 1101 reveals nothing", section="5.2", icon="lock-access")
    d.note("Do this on the board with the class. Then ask: why must the counter never repeat? Because the same keystream twice "
           "lets an attacker XOR two ciphertexts and cancel the key. That is why COUNT and direction are part of the counter.")
    d.table("Generations compared", ["Feature", "GSM 2G", "UMTS 3G", "LTE 4G", "5G"], [
        ["Mutual authentication", "No", "Yes", "Yes", "Yes"],
        ["Identity concealment", "No (IMSI in clear)", "Partial", "Partial", "Yes (SUCI)"],
        ["Integrity protection", "No", "Signaling", "Signaling; UP optional", "Signaling + user plane"],
        ["Inter-operator signaling", "SS7, unprotected", "SS7", "Diameter, limited", "SEPP-protected"],
        ["Core security model", "Trusted closed network", "Perimeter", "Perimeter", "API-based, zero trust"]],
        "5.2", "Summary comparison, Section 5.2 [1]", col_w=[2.8, 2.3, 2.1, 2.5, 2.6], size=16, icon="git-compare")
    d.note("A good revision slide. Ask students to read each row left to right and say what improved.")
    d.quiz("Which GSM weakness does UMTS AKA fix?",
           ["Kc is too long", "The phone could not check that the network is genuine",
            "RAND was sent encrypted", "The SIM stored Ki"], 1,
           "In GSM only the network authenticates the phone, so a fake base station is accepted. UMTS adds AUTN (with a MAC and "
           "a fresh SQN) so the USIM authenticates the network too: mutual authentication.", section="5.2")
    d.note("Click to reveal after a vote. Follow-up question: what does SQN add? (Replay protection.)")
    d.quiz("Why is LTE/5G traffic encrypted with a session key instead of the long-term key Ki?",
           ["Session keys are shorter and faster", "So that losing one session's key does not expose Ki or other sessions",
            "Ki cannot be used with AES", "The base station chooses the key"], 1,
           "This is key separation: each session gets a key derived through the key hierarchy. If one session key leaks, the "
           "long-term subscriber key and every other session stay safe.", section="5.2")
    d.recap("Key takeaways: authentication & encryption", [
        "Challenge-response proves a secret without sending it",
        "GSM: A3 → SRES, A8 → Kc, A5 encrypts; network-only check",
        "3G adds mutual authentication (AUTN, SQN) and integrity",
        "4G key hierarchy; 5G hides identity with SUCI",
        "LTE/5G use AES: CTR for secrecy, CMAC for integrity"], section="5.2")

    # ---------------- 5.3
    d.section("5.3", "Core Network Security", "What protects the network behind the radio link?", "server_room.jpg", "server-2")
    d.note("Section 5.3. Radio security protects one phone. The core network serves millions, so one break there hurts everyone. "
           "Three strategies: perimeter firewalls, telecom-aware monitoring, and zero trust.")
    d.analogy("Core defences in everyday terms", [
        ("Signaling firewall", "Post office rejects a letter claiming to come from a town it has no route to"),
        ("Network segmentation", "Fire doors: a fire in one wing cannot spread to the others"),
        ("IDS / IPS", "Security cameras (IDS) plus a guard who can lock the door (IPS)"),
        ("Zero trust", "Every office door needs your badge, not just the front gate")], section="5.3", icon="shield-lock")
    d.note("The post-office example is exactly how SS7 firewalls block location requests from operators with no roaming agreement.")
    d.grid("Protocol-aware firewalls", [
        ("shield-lock", "SS7 / Diameter firewall", "Blocks implausible location or subscriber requests"),
        ("database", "GTP firewall", "Filters malformed user-plane tunnel messages"),
        ("world", "SEPP (5G)", "Authenticates and filters roaming-partner API traffic"),
        ("server-2", "Segmentation", "VLAN, VRF and slice isolation contain a breach")], section="5.3", icon="shield-lock",
        takeaway="Generic IP firewalls can't read SS7 / Diameter / GTP, so filters must understand telecom")
    d.note("A normal firewall looks at IP addresses and ports. Telecom attacks hide inside valid-looking signaling messages, "
           "so the firewall must understand what the message means.")
    d.flow("Telecom-aware IDS / IPS", [
        ("Parse", "Decode SS7, Diameter, GTP, SBI messages"),
        ("Detect", "Rate thresholds + protocol conformance"),
        ("Correlate", "Combine with roaming and account-change logs"),
        ("Respond", "IDS alerts; IPS blocks or rate-limits")], section="5.3", icon="radar-2",
        takeaway="Our MP 5.1 Part B builds a mini version: travel, schema, rate and time-order rules")
    d.note("Link to our project: our ids_sim.py does steps 1, 2 and 4 on a synthetic log. Example rule: a subscriber cannot be "
           "in Rwanda and the USA 20 minutes apart.")
    d.flow("Zero trust inside the 5G core", [
        ("Request", "Network function wants a service"),
        ("mTLS", "Both NFs authenticate each other"),
        ("OAuth token", "NRF issues a scoped access token"),
        ("Policy check", "Least privilege, per request")],
        section="5.3", icon="lock-access", branches=[("Allowed", "only this operation", "good"),
                                                      ("Denied", "location ≠ trust", "bad")],
        takeaway="Never trust by network location; verify every request, every time")
    d.note("Old model: inside the network = trusted. Zero trust: every request proves identity (mTLS) and permission "
           "(a token for exactly that operation), every time. A hacked component inside cannot freely talk to everything.")
    d.points("Virtualization (NFV / SDN) risks", [
        "Many NFs share hypervisors and containers",
        "Harden hypervisor and container runtime",
        "Attest NF images before they run",
        "Strict tenant and slice isolation",
        "Vet multi-vendor supply chain"], section="5.3", icon="server-2", side_icon="cpu")
    d.note("Core functions now run as software on shared servers. If the shared layer is weak, every function on it is exposed.")
    d.quiz("Under zero trust, a request that comes from INSIDE the operator's network is…",
           ["Trusted automatically", "Authenticated and authorised like any other request",
            "Blocked always", "Only logged"], 1,
           "Zero trust removes 'trust by location'. 5G network functions use mutual TLS and OAuth 2.0 tokens from the NRF for "
           "every request, wherever it comes from.", section="5.3")
    d.recap("Key takeaways: core network", [
        "The core serves millions, so a breach there is large-scale",
        "Firewalls must understand SS7, Diameter, GTP and SBI",
        "IDS detects, IPS blocks; rules need tuning",
        "Zero trust: verify every request, not every location"], section="5.3")

    # ---------------- 5.4
    d.section("5.4", "SIM and eSIM Security", "If the SIM is a chip, who delivers your profile?", "smartphone.jpg", "device-mobile")
    d.note("The SIM is a tiny tamper-resistant computer that keeps Ki and does the A3/AKA maths inside, so Ki never leaves it. "
           "An eSIM is the same thing soldered into the phone; the operator profile is downloaded instead of inserted.")
    d.analogy("eSIM provisioning as a parcel delivery", [
        ("SM-DP+", "A factory that seals your key in a lockbox only your phone can open"),
        ("SM-DS", "A notice telling your phone which depot holds its parcel"),
        ("LPA", "You scanning the delivery code and signing for the parcel"),
        ("eUICC", "A safe built into the phone where the key is stored")], section="5.4", icon="device-mobile")
    d.flow("eSIM remote provisioning (GSMA RSP)", [
        ("LPA", "User scans QR / activation code on the device"),
        ("SM-DS", "Discovery service points to the right SM-DP+"),
        ("SM-DP+", "Prepares profile encrypted for this eUICC only"),
        ("Secure channel", "Mutually authenticated, certificate chain (GSMA CI)"),
        ("eUICC", "Tamper-resistant chip installs and runs profile")], section="5.4", icon="device-mobile",
        takeaway="Risk shifts from stealing a card to tricking the provisioning process → ID checks matter")
    d.note("Each profile is encrypted for exactly one chip, so intercepting it is useless. The new weak point is the human step: "
           "convincing the operator to send a profile to the attacker's phone — eSIM swap.")
    d.quiz("With eSIM, where does the main SIM-swap risk move to?",
           ["Physically stealing the SIM card", "The remote provisioning process and the operator's identity checks",
            "Breaking the eUICC encryption", "Jamming the download"], 1,
           "No card can be stolen, and each profile is encrypted for one eUICC. The attacker instead tricks the operator into "
           "provisioning a profile to their own device, so identity verification is the key control.", section="5.4")

    # ---------------- 5.5 / 5.6
    d.section("5.5", "Mobile Apps, m-Commerce and Malware", "What happens after a malicious app gets in?", "smartphone.jpg", "bug")
    d.note("Networks are also platforms for apps and payments. Malware is grouped by what it wants after it gets in.")
    d.analogy("Malware in everyday terms", [
        ("Trojan", "The wooden horse: a 'gift' with soldiers hidden inside"),
        ("Banking overlay", "A fake shop counter placed in front of the real one"),
        ("Botnet", "A zombie army: your phone obeys someone else's orders"),
        ("MDM work container", "A locked company drawer inside your personal desk")], section="5.5", icon="bug")
    d.flow("Malware: one door, many payloads", [("Trojan", "Fake useful app; sideloaded or slips past review")],
           section="5.5", icon="bug",
           branches=[("Spyware", "steals data, mic, camera", "bad"), ("Banking / overlay", "fake login screens", "bad"),
                     ("Ransomware", "locks or encrypts", "bad"), ("Botnet / SMS fraud", "DDoS, premium SMS", "bad")],
           takeaway="Mitigate at every layer: OS sandbox, app-store vetting, MDM, updates, no sideloading")
    d.note("Most malware enters as a Trojan. What happens next depends on the payload. Ask: which of these steals money "
           "directly? (Banking overlay and premium-SMS fraud.)")
    d.grid("m-Commerce security", [
        ("lock-access", "Tokenization", "Card number replaced by a token"),
        ("shield-lock", "Biometrics", "Fingerprint / face on the device"),
        ("key", "TLS", "Encrypted app-to-server traffic"),
        ("device-mobile", "NFC / QR / carrier billing", "Payment channels to protect")], section="5.5", icon="lock-access")
    d.note("Apps add their own protection on top of the network's: a token instead of the real card number, biometrics to "
           "unlock, and TLS so the app's traffic is encrypted end to end.")
    d.grid("MDM / EMM capabilities", [
        ("checklist", "Policy enforcement", "Passcode, encryption, minimum OS version"),
        ("lock-access", "App allow-listing", "Only approved apps; push business apps"),
        ("alert-triangle", "Remote lock / wipe", "Whole device or only the work container"),
        ("device-mobile", "Containerization (MAM)", "Work profile apart from personal data"),
        ("shield-lock", "Conditional access", "Non-compliant device loses access"),
        ("radar-2", "Mobile threat defense", "Detects bad apps, rogue Wi-Fi, fake base stations")],
        section="5.6", icon="checklist", cols=3)
    d.note("MDM is how a company manages its staff's phones. Containerization makes BYOD fair: the company controls and can "
           "wipe only its own drawer, not your photos.")
    d.table("Ownership models", ["Model", "Owner", "Personal use", "IT control", "Approach"], [
        ["BYOD", "Employee", "Unrestricted", "Managed container only", "MAM / containerization"],
        ["COPE", "Organization", "Permitted", "High, full enrollment", "Full MDM + personal profile"],
        ["COBO", "Organization", "No", "Full", "Full MDM, personal use blocked"]],
        "5.6", "Device ownership and deployment models [1]", col_w=[1.6, 2.0, 2.1, 3.1, 3.5], size=18, icon="users",
        takeaway="MDM adds organizational control on top of OS and app-store protections, not instead")
    d.quiz("A banking-overlay trojan and premium-SMS fraud malware both make money. What does each take?",
           ["Both steal photos", "Overlay steals login credentials; SMS fraud charges the victim's phone bill",
            "Overlay encrypts files; SMS fraud sends spam", "Both mine cryptocurrency"], 1,
           "The overlay shows a fake login screen over the real banking app to harvest credentials. Premium-SMS malware silently "
           "texts paid numbers, so the money comes from the phone bill.", section="5.5")
    d.recap("Key takeaways: apps, malware & MDM", [
        "Trojans are the door; payloads differ by goal",
        "m-Commerce adds tokens, biometrics and TLS",
        "MDM adds company policy, wipe and containers",
        "Defence in depth: OS + app store + MDM + updates"], section="5.6")

    # ---------------- 5.7
    d.section("5.7", "Mobile Privacy", "Who may know where you are, and why?", "smartphone.jpg", "gavel")
    d.note("The network must know roughly where you are to deliver calls. Privacy asks: who else may know, and under what rules?")
    d.analogy("Privacy rules in everyday terms", [
        ("Opt-in (GDPR)", "Knocking and waiting to be invited in"),
        ("Opt-out (CCPA)", "Walking in until someone says 'please leave'"),
        ("Data minimisation", "Taking only the ingredients you need from the fridge"),
        ("Metadata", "The outside of an envelope: who, when, how often — no letter needed")], section="5.7", icon="gavel")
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
    d.note("Link to our MP 5.3 project: our checker found 11 GDPR, 6 CCPA, 14 LGPD and 20 DPDP gaps in a made-up fitness app, "
           "mostly because location and face data were collected with consent hidden in the terms.")
    d.quiz("Under CCPA/CPRA, precise geolocation is treated as…",
           ["Not personal data", "Sensitive Personal Information, with a right to limit its use",
            "Allowed to sell without notice", "Only covered by GDPR"], 1,
           "The CPRA amendment created 'sensitive personal information' and explicitly includes precise geolocation, giving users "
           "the right to limit how it is used.", section="5.7")
    d.recap("Key takeaways: privacy", [
        "Location and metadata are sensitive even without content",
        "GDPR is opt-in; CCPA/CPRA is mostly opt-out",
        "LGPD and DPDP add their own terms and authorities",
        "Design privacy in from the start"], section="5.7")
    d.closing([("alert-triangle", "Attacks hit the weakest link"), ("key", "2G → 5G: mutual auth, SUCI, AES"),
               ("server-2", "Core: firewalls, IDS, zero trust"), ("gavel", "Layered app, MDM and privacy controls")],
              "cell_tower.jpg")
    d.note("Close by returning to the opening question: who can listen to your phone? Today: very few, if every layer is "
           "configured well, but the weakest link (people, legacy protocols, apps) is where attacks go.")
    d.questions("Review questions", [
        "Why are GSM phones vulnerable to IMSI catchers, and how does 5G SUCI fix it?",
        "Which GSM weakness does UMTS AKA correct?",
        "What does the SEPP do in 5G security?",
        "What is SIM swapping and why does it defeat SMS-based 2FA? Give two mitigations.",
        "Explain AES-CTR in LTE/5G and why session keys are used instead of Ki.",
        "Compare GDPR's opt-in model with CCPA/CPRA's opt-out model."])
    d.note("Use these as homework or a quick oral test. Each question maps to one section of the lesson.")
    d.references(["University of Rwanda (2026) CE80762 Mobile Communications, Unit 5 Lecture Notes.",
                  "Liyanage, M. et al. (2018) A Comprehensive Guide to 5G Security. Wiley.",
                  "3GPP TS 33.501 Security architecture and procedures for 5G System. www.3gpp.org",
                  "GSMA SGP.21 / SGP.22 Remote SIM Provisioning architecture and specification.",
                  "Images: Wikimedia Commons (CC BY-SA, credited on slides); icons: Tabler Icons (MIT)."])
    d.save(os.path.join(MC_DIR, "MC_Unit5_Teaching_Notes.pptx"))


# =====================================================================  REAL-TIME SYSTEMS
def rts_notes():
    d = AnimDeck("Real-Time Systems · Unit 5 Teaching Notes", teaching=True)
    d.title("Fault Tolerance, Safety and Security", "Real-Time Systems — Unit 5 lesson",
            "Correct is not enough: it must be correct on time, even when things break", "server_room.jpg")
    d.note("Hook: an airbag that inflates correctly but 2 seconds late has failed. In real-time systems, a late answer is a wrong "
           "answer. This unit is about keeping answers correct AND on time when hardware breaks or attackers interfere.")
    d.presenters(PRESENTERS_TITLE, TEAM)
    d.note(PRESENTERS_NOTE)
    d.grid("What you will learn", [
        ("cpu", "Fault tolerance", "Faults, redundancy, TMR, MTBF / MTTR"),
        ("file-certificate", "Safety standards", "SIL, ASIL, DAL and a braking case study"),
        ("shield-lock", "Security", "Timing attacks, Stuxnet, TrustZone, secure boot"),
        ("checklist", "Assurance & trends", "Model checking, ML, edge, Byzantine faults")], icon="target")
    d.glossary("Short forms (1/2): reliability & safety", G.RTS1, icon="file-certificate")
    d.note("Keep this slide handy. The most used ones: MTBF, MTTR, TMR, WCET and the three integrity scales SIL, ASIL, DAL.")
    d.glossary("Short forms (2/2): security, verification & ML", G.RTS2, icon="file-certificate")

    # ---------------- 5.1
    d.section("5.1", "Fault Tolerance in Real-Time Systems", "How do we stay correct and on time when parts fail?",
              "server_room.jpg", "cpu")
    d.note("A fault is the cause (a flipped bit); a failure is what the user sees (a wrong or late output). Fault tolerance stops "
           "faults from becoming failures.")
    d.grid("Fault classes", [
        ("bolt", "Transient", "Appears once, disappears (cosmic-ray bit flip, SEU). Most common."),
        ("refresh", "Intermittent", "Recurs under a condition (heat, loose joint). Warns of wear-out."),
        ("alert-triangle", "Permanent", "Stays until repair (burnt transistor, stuck-at fault).")], section="5.1", icon="bolt")
    d.analogy("Faults and fixes in everyday terms", [
        ("Transient fault", "A hiccup: it passes on its own"),
        ("Intermittent fault", "A car that won't start only on cold mornings"),
        ("Permanent fault", "A flat tyre: it stays flat until you change it"),
        ("TMR voting", "Three judges: the majority decision wins"),
        ("Checkpointing", "Saving a video game so you restart from the last save")], section="5.1", icon="users")
    d.note("The analogies also tell you the fix: a hiccup needs nothing but a retry; a flat tyre needs a spare (redundant unit).")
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
    d.note("Important: three identical copies of buggy software fail identically. Hardware redundancy protects against hardware "
           "faults only; software diversity is needed for bugs.")
    d.diagram("Triple modular redundancy", DIAG("rts_tmr_block.png"),
              "Three modules and a majority voter mask any single fault [1]. Source: authors", "5.1", "cpu",
              "TMR helps only while each module's reliability stays above 0.5")
    d.note("Module B is wrong, A and C agree, so the voter outputs the right answer. The voter itself must be fast and "
           "deterministic, or we have traded a value fault for a timing fault.")
    d.quiz("A cosmic ray flips one bit in a register (a transient fault). What is the cheapest correct response?",
           ["Replace the processor", "Re-execute the computation", "Shut the system down", "Ignore it"], 1,
           "A transient fault disappears on its own, so simply running the computation again usually gives the right answer. "
           "Reconfiguring to a spare is only needed if the fault persists (permanent).", section="5.1")
    d.recap("Key takeaways: fault tolerance", [
        "Transient, intermittent, permanent faults need different fixes",
        "Redundancy: hardware, software or time",
        "TMR masks one faulty module by majority vote",
        "Redundancy's own time cost must be bounded"], section="5.1")

    # ---------------- 5.2
    d.section("5.2", "Reliability and Availability Metrics", "How do we measure 'how much can we trust it'?",
              "server_room.jpg", "chart-line")
    d.formulas("The core metrics", [
        ("MTBF ≈ 1/λ", "Mean Time Between Failures: higher = fails less often"),
        ("MTTR", "Mean Time To Repair: detect + diagnose + restore"),
        ("A = MTBF / (MTBF + MTTR)", "Availability: fraction of time the system works"),
        ("R(t) = e^(−λt)", "Reliability: chance of surviving to time t (constant λ)")], section="5.2", icon="chart-line",
        takeaway="Two independent levers: raise MTBF (redundancy) or cut MTTR (fast recovery)")
    d.note("Explain each with a phone: MTBF is how long it usually works before crashing; MTTR how long a restart takes. "
           "Availability is the share of the day it is usable.")
    d.worked("Worked example: pulling the MTTR lever", [
        "MTBF = 1,000 h", "Manual repair: MTTR = 10 h", "Watchdog restart: MTTR = 1 h", "1 year = 8,760 h"], [
        ("Manual repair", "A = 1000 / (1000 + 10) = 0.9901 → 99.0 %"),
        ("Downtime / year", "(1 − 0.9901) × 8760 ≈ 87 h"),
        ("With watchdog", "A = 1000 / (1000 + 1) = 0.9990 → 99.9 %"),
        ("Downtime / year", "(1 − 0.9990) × 8760 ≈ 8.8 h")],
        "Same MTBF, 10× faster recovery: downtime falls from ~87 h to ~9 h a year", section="5.2", icon="chart-line")
    d.note("Work it out with the class before clicking each step. This is exactly what our MP 5.1 watchdog simulation measures.")
    d.table("The 'nines' of availability", ["Availability", "Nines", "Downtime / year", "Downtime / month"], [
        ["99 %", "two", "≈ 3.65 days", "≈ 7.2 hours"], ["99.9 %", "three", "≈ 8.76 hours", "≈ 43.2 minutes"],
        ["99.99 %", "four", "≈ 52.6 minutes", "≈ 4.3 minutes"], ["99.999 %", "five", "≈ 5.26 minutes", "≈ 25.9 seconds"],
        ["99.9999 %", "six", "≈ 31.5 seconds", "≈ 2.6 seconds"]], "5.2", "Section 5.2 [1]", size=19, icon="clock",
        takeaway="Available is not the same as safe: a brake that fails safe can still be ASIL D compliant")
    d.quiz("Which change raises availability WITHOUT changing how often the system fails?",
           ["Adding a third redundant module", "Using a watchdog that restarts a hung task faster",
            "Buying more reliable parts", "Lowering the failure rate λ"], 1,
           "Availability = MTBF / (MTBF + MTTR). A faster watchdog lowers MTTR while MTBF stays the same. The other options all "
           "raise MTBF instead.", section="5.2")
    d.recap("Key takeaways: metrics", [
        "MTBF ≈ 1/λ; MTTR = time to recover",
        "A = MTBF / (MTBF + MTTR); two independent levers",
        "R(t) = e^(−λt) for a constant failure rate",
        "Each extra 'nine' cuts downtime by 10×"], section="5.2")

    # ---------------- 5.3
    d.section("5.3", "Functional Safety Standards", "How does 'reliable enough' become a certifiable requirement?",
              "server_room.jpg", "file-certificate")
    d.analogy("Integrity levels are like building codes", [
        ("SIL / ASIL / DAL level", "How strict the building code is"),
        ("QM / DAL E (no safety need)", "A garden shed: normal quality is enough"),
        ("ASIL D / SIL 4 / DAL A", "A hospital: strongest materials, most inspections"),
        ("Verification rigor", "Number of inspectors and how closely they check")], section="5.3", icon="file-certificate")
    d.note("The level does not grade the code's quality; it sets how much rigor the process must show, depending on how bad "
           "a failure would be.")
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
    d.note("Watch the direction: SIL and ASIL go UP in strictness (4, D highest) but DAL goes DOWN the alphabet (A is highest).")
    d.worked("Worked example: ASIL for braking", [
        "Hazard: loss of braking force", "Severity S0–S3", "Exposure E0–E4", "Controllability C0–C3"], [
        ("Severity", "Fatal crash possible → S3"),
        ("Exposure", "Braking on every drive → E4"),
        ("Controllability", "Driver can hardly compensate → C3"),
        ("Combine", "S3 + E4 + C3 → ASIL D"),
        ("Decompose", "ASIL B(D) + ASIL B(D) channels")],
        "ASIL D → two independent MCUs + comparator + hydraulic fail-safe", section="5.11", icon="alert-triangle")
    d.note("Each factor is at its worst, so the result is the strictest level. Decomposition lets two simpler, independent "
           "channels together meet ASIL D, as long as no common fault can break both.")
    d.quiz("Which of these is the MOST stringent level?",
           ["ASIL A", "QM", "ASIL D", "DAL D"], 2,
           "In ISO 26262 the scale runs QM, A, B, C, D, with D the strictest. In DO-178C the order is reversed: DAL A is the "
           "strictest and DAL D is a low level.", section="5.3")
    d.recap("Key takeaways: safety standards", [
        "Classify hazard → assign level → scale rigor",
        "SIL 1–4, ASIL A–D (+QM), DAL E–A",
        "S × E × C decides the ASIL",
        "The level drives the architecture and the process"], section="5.3")

    # ---------------- 5.4 / 5.5
    d.section("5.4", "Security Threats and Mechanisms", "Why is securing a real-time system different?", "server_room.jpg", "shield-lock")
    d.grid("Why embedded systems are exposed", [
        ("cpu", "Little headroom", "Crypto competes with control loops for cycles"),
        ("world", "Legacy protocols", "Modbus, DNP3: no authentication"),
        ("users", "Physical access", "Debug ports, buses, removable storage"),
        ("clock", "15–30 year lifetimes", "Crypto ages out before the device does")], section="5.4", icon="shield-lock")
    d.analogy("Security ideas in everyday terms", [
        ("Timing side channel", "Guessing a PIN from how long the guard pauses before answering"),
        ("DoS on deadlines", "Flooding a receptionist with fake calls so the urgent one waits"),
        ("Secure boot chain", "Relay runners: each checks the next runner's ID before passing the baton"),
        ("TrustZone (TEE)", "A vault room inside the bank that normal staff cannot enter")], section="5.4", icon="users")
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
    d.note("Stuxnet combined everything on the previous slide: legacy control protocols, a long-lived plant, and fake sensor "
           "feedback so the humans in the loop saw nothing wrong.")
    d.stack("Defence in depth (bottom-up)", [
        ("key", "Hardware root of trust", "Immutable ROM bootloader"),
        ("refresh", "Secure boot chain", "Each stage verifies the next signature"),
        ("shield-lock", "TEE (ARM TrustZone)", "Secure world vs normal world"),
        ("cpu", "RTOS kernel security", "Isolation and access control"),
        ("device-mobile", "Application security", "Authenticated, encrypted messages")], section="5.5", icon="shield-lock",
        takeaway="Every layer costs time: keep secure-world calls off the hard real-time path, count them in WCET")
    d.note("Build it from the bottom: each layer trusts only the layer below, which was verified first. Trust starts in ROM "
           "that cannot be changed.")
    d.flow("Cache-timing attack on table-based AES", [
        ("T-table lookups", "Index depends on key + plaintext"),
        ("Cache effect", "Cached entries are faster"),
        ("Measure", "Attacker times many encryptions"),
        ("Recover key", "Statistics reveal key bytes")], section="5.12", icon="chart-dots",
        takeaway="Fix: constant-time code or AES hardware; cache partitioning; bounded jitter only")
    d.note("Surprise for students: a very predictable real-time system makes this attack EASIER, because there is no random "
           "noise hiding the tiny key-dependent timing differences.")
    d.quiz("Why can't a hard real-time system simply add random timing jitter to hide a side channel?",
           ["Jitter makes encryption weaker", "Unbounded jitter breaks worst-case timing (WCET) guarantees",
            "Jitter is illegal", "Attackers can't measure jitter"], 1,
           "Hard real-time needs a provable worst-case response time. Random delay is allowed only if its maximum is bounded "
           "and added to the WCET budget; constant-time code or crypto hardware is the better fix.", section="5.12")
    d.recap("Key takeaways: real-time security", [
        "Limited headroom, legacy protocols, long lifetimes",
        "Attacks can target timing, not just data",
        "Root of trust → secure boot → TEE → RTOS → app",
        "Every defence must stay time-bounded"], section="5.5")

    # ---------------- 5.6 / 5.13
    d.section("5.6", "Formal Verification and Model Checking", "Testing finds bugs, but can it prove there are none?",
              "server_room.jpg", "checklist")
    d.analogy("Testing vs model checking", [
        ("Testing", "Driving some roads on a map to look for potholes"),
        ("Model checking", "Inspecting every road on the map, automatically"),
        ("Counterexample", "Directions to the exact pothole you missed"),
        ("State-space explosion", "A map so large there isn't time to check every road")], section="5.6", icon="checklist")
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
    d.note("Read A[] as 'on All paths, Always'. So A[] not DeadlineMiss means: whatever happens, we never reach the miss state. "
           "A<> means 'eventually', which gives no time bound — useless as a deadline guarantee.")
    d.quiz("UPPAAL reports a counterexample for A[] not DeadlineMiss. What does that mean?",
           ["The model is proven safe", "The deadline CAN be missed, and the trace shows how",
            "The model checker crashed", "Testing is now unnecessary"], 1,
           "A counterexample is a concrete sequence of releases, preemptions and delays that reaches DeadlineMiss. It is "
           "direct evidence of a schedulability bug, and tells you exactly how to reproduce it.", section="5.13")

    # ---------------- 5.7 / 5.8 / 5.14 / 5.15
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
    d.note("Quantization stores numbers with fewer bits: less memory moved, faster maths, slightly less accuracy. The real "
           "question is not 'how accurate' but 'does the worst case now fit inside the deadline?'")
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
    d.note("Byzantine generals: some generals are traitors who send different messages to different allies. To still agree "
           "you need more than three times as many nodes as traitors.")
    d.quiz("How many nodes are needed to tolerate f = 1 Byzantine (lying) node?",
           ["2", "3", "4", "5"], 2,
           "Byzantine agreement needs N ≥ 3f + 1 = 3 × 1 + 1 = 4 nodes. Plain TMR with 3 modules (2f + 1) is enough only for "
           "fail-silent faults, where a faulty module cannot tell different lies to different voters.", section="5.15")
    d.grid("Trends and open challenges (2026)", [
        ("server-2", "Mixed criticality", "Safety + infotainment on one multicore chip"),
        ("lock-access", "Long-lived security", "Crypto agility, secure update, post-quantum"),
        ("file-certificate", "Certifying ML", "Standards still evolving")], section="5.9", icon="world")

    # ---------------- 5.10 worked numbers
    d.section("5.10", "Worked Reliability Calculations", "Let's put numbers on simplex, TMR and checkpoints",
              "server_room.jpg", "chart-line")
    d.worked("Worked example: simplex vs TMR", [
        "λ = 0.0001 per hour (MTBF 10,000 h)", "Mission t = 1,000 h", "TMR survives if ≥ 2 of 3 work"], [
        ("Simplex R", "R = e^(−λt) = e^(−0.1) ≈ 0.9048"),
        ("TMR formula", "R_TMR = 3R² − 2R³"),
        ("Substitute", "3(0.8187) − 2(0.7408) ≈ 0.9747"),
        ("Failure prob.", "simplex 9.5 %  →  TMR 2.5 %")],
        "TMR cuts mission failure from 9.5 % to 2.5 % for 3× hardware", section="5.10", icon="cpu")
    d.note("Have students do the arithmetic on calculators. 3R² counts 'exactly two survive' plus 'all three'; the formula is "
           "the binomial sum simplified.")
    d.formulas("When does TMR stop helping?", [
        ("TMR > simplex ⇔ R > 0.5", "Majority voting needs each module to be right more often than wrong"),
        ("R = 0.5 at t = ln2 / λ", "≈ 6,931 h for λ = 0.0001/h"),
        ("R_5MR ≈ 0.9922", "5MR: 0.8 % failure at 5× hardware — diminishing returns")], section="5.10", icon="chart-line",
        takeaway="Redundancy needs repair and replacement, not 'fit and forget'")
    d.figure("The crossover in our simulation", os.path.join(RTS_DIR, "mp5_2_montecarlo_nmr", "reliability_sweep.png"),
             "Mission reliability vs module failure rate (MP 5.2 simulation)", "5.10", "chart-line",
             "Past R_module = 0.5, more modules make things worse")
    d.note("Point at where the coloured lines cross the grey simplex line: that is R = 0.5. To the right, adding modules hurts.")
    d.worked("Worked example: optimal checkpoint interval", [
        "MTBF M = 1,000 h = 3,600,000 s", "Checkpoint cost C = 2 s", "Young: T_opt ≈ √(2·C·M)"], [
        ("Multiply", "2 × 2 × 3,600,000 = 14,400,000"),
        ("Square root", "√14,400,000 ≈ 3,795 s"),
        ("Convert", "3,795 s ≈ 63 minutes"),
        ("Sanity check", "C ↑ → T ↑ ;  M ↓ → T ↓")],
        "Checkpoint about once an hour", section="5.10", icon="device-floppy")
    d.diagram("Checkpoint, fault, rollback", DIAG("rts_checkpoint_timeline.png"),
              "Overhead vs rework on one timeline. Source: authors", "5.10", "refresh",
              "Time spent on a reliability mechanism must be justified by the time it saves")
    d.quiz("If checkpoints become MORE expensive (C doubles), the optimal interval…",
           ["Gets shorter", "Gets longer (by √2)", "Stays the same", "Becomes zero"], 1,
           "T_opt ≈ √(2·C·M). Doubling C multiplies T by √2 ≈ 1.41: expensive checkpoints should be taken less often.",
           section="5.10")
    d.recap("Key takeaways: worked calculations", [
        "R_TMR = 3R² − 2R³ beats simplex only while R > 0.5",
        "More modules give diminishing returns",
        "Checkpoint interval T ≈ √(2·C·MTBF)",
        "Always check the answer's direction makes sense"], section="5.10")
    d.closing([("cpu", "Redundancy raises MTBF, recovery cuts MTTR"), ("file-certificate", "Integrity level drives design"),
               ("shield-lock", "Security must stay time-bounded"), ("checklist", "Prove timing, don't just test")],
              "server_room.jpg")
    d.note("Return to the airbag: correct, on time, even when parts fail or attackers interfere. Every technique today "
           "costs time, and time is the one resource a real-time system cannot add later.")
    d.references(["University of Rwanda (2026) Real-Time Systems, Unit 5 Lecture Notes (§5.1–5.15).",
                  "IEC 61508; ISO 26262; RTCA DO-178C functional safety standards.",
                  "Young, J. W. (1974) A first order approximation to the optimum checkpoint interval. CACM 17(9).",
                  "Koren, I. & Krishna, C. M. (2020) Fault-Tolerant Systems (2nd ed.). Morgan Kaufmann.",
                  "Images: Wikimedia Commons (CC BY-SA, credited on slides); icons: Tabler Icons (MIT)."])
    d.save(os.path.join(RTS_DIR, "RTS_Unit5_Teaching_Notes.pptx"))


if __name__ == "__main__":
    mc_notes()
    rts_notes()
