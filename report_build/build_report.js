// Builds Unit5_Mini_Projects_Report.docx: explains both courses, all six mini projects,
// the plan, the UR design palette, diagrams, results, lab answers and the full source code.
// Run from report_build/:  node build_report.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, ImageRun, Table, TableRow, TableCell,
  WidthType, ShadingType, AlignmentType, LevelFormat, PageBreak, BorderStyle, Header, Footer,
  PageNumber, TableOfContents,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const P = (...a) => path.join(ROOT, ...a);
const BLUE = "00628B", DARK = "202C45", TINT = "CFE3EC", LIGHT = "EEF5F8", AMBER = "E39B26";
const PAGE_W = 11906, MARGIN = 1134, CONTENT = PAGE_W - 2 * MARGIN; // A4, 2 cm margins

// ---------------------------------------------------------------- helpers
const t = (text, o = {}) => new TextRun({ text, font: "Arial", size: 22, ...o });
const para = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [t(runs)], spacing: { after: 120, line: 300 }, ...o });
const h1 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(s)] });
const h2 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(s)] });
const h3 = (s) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(s)] });
const bullet = (s, lvl = 0) => new Paragraph({ numbering: { reference: "bul", level: lvl }, spacing: { after: 60 },
  children: typeof s === "string" ? [t(s)] : s });
const num = (s) => new Paragraph({ numbering: { reference: "num", level: 0 }, spacing: { after: 60 }, children: [t(s)] });
const brk = () => new Paragraph({ children: [new PageBreak()] });
let figN = 0, tabN = 0, codeN = 0;

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), data: b };
}
function figure(file, caption, widthIn = 6.3) {
  if (!fs.existsSync(file)) return [];
  const { w, h, data } = pngSize(file);
  const W = Math.round(widthIn * 96), H = Math.round(W * h / w);
  figN++;
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120 }, keepNext: true,
      children: [new ImageRun({ type: "png", data, transformation: { width: W, height: H } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
      children: [t(`Figure ${figN}: ${caption}`, { size: 18, italics: true, color: "555555" })] }),
  ];
}
function table(header, rows, widths, caption) {
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BBBBBB" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (txt, w, head, shade) => new TableCell({
    width: { size: w, type: WidthType.DXA }, borders,
    shading: { type: ShadingType.CLEAR, color: "auto", fill: head ? BLUE : shade ? LIGHT : "FFFFFF" },
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ children: [t(String(txt), { size: 19, bold: head, color: head ? "FFFFFF" : "222222" })] })],
  });
  tabN++;
  return [
    new Paragraph({ spacing: { before: 120, after: 60 }, keepNext: true,
      children: [t(`Table ${tabN}: ${caption}`, { size: 18, italics: true, color: "555555" })] }),
    new Table({
      width: { size: total, type: WidthType.DXA }, columnWidths: widths,
      rows: [new TableRow({ tableHeader: true, children: header.map((x, i) => cell(x, widths[i], true)) }),
        ...rows.map((r, ri) => new TableRow({ children: r.map((x, i) => cell(x, widths[i], false, ri % 2 === 1)) }))],
    }),
    new Paragraph({ spacing: { after: 120 }, children: [] }),
  ];
}
// Code block: monospace, light shading, left accent border. Optional line range by function name.
function codeBlock(lines, title) {
  codeN++;
  const out = [new Paragraph({ spacing: { before: 120, after: 40 }, keepNext: true,
    children: [t(`Listing ${codeN}: ${title}`, { size: 18, bold: true, color: BLUE })] })];
  lines.forEach((ln, i) => out.push(new Paragraph({
    spacing: { after: 0, line: 240 }, keepLines: true,
    shading: { type: ShadingType.CLEAR, color: "auto", fill: "F4F6F8" },
    border: { left: { style: BorderStyle.SINGLE, size: 18, color: BLUE, space: 6 } },
    children: [new TextRun({ text: ln.replace(/\t/g, "    ") || " ", font: "Courier New", size: 16,
      color: ln.trim().startsWith("#") ? "2E7D5B" : "1F2937" })],
  })));
  out.push(new Paragraph({ spacing: { after: 160 }, children: [] }));
  return out;
}
function funcLines(file, name) {
  const src = fs.readFileSync(file, "utf8").split("\n");
  const start = src.findIndex((l) => l.startsWith(`def ${name}(`) || l.startsWith(`    def ${name}(`));
  if (start < 0) throw new Error(name + " not found in " + file);
  const indent = src[start].match(/^\s*/)[0].length;
  let end = start + 1;
  while (end < src.length && (src[end].trim() === "" || src[end].match(/^\s*/)[0].length > indent)) end++;
  while (src[end - 1].trim() === "") end--;
  return src.slice(start, end);
}
const fileLines = (f) => fs.readFileSync(f, "utf8").replace(/\s+$/, "").split("\n");
const outputExcerpt = (f, from, n) => { const L = fileLines(f); const i = Math.max(0, L.findIndex((l) => l.includes(from))); return L.slice(i, i + n); };

// ---------------------------------------------------------------- paths
const MC = (...a) => P("MC_Mobile_Communications", ...a);
const RT = (...a) => P("RTS_Real_Time_Systems", ...a);
const D = (n) => P("assets", "diagrams", n);
const auth = MC("mp5_1_auth_ids", "auth_sim.py"), ids = MC("mp5_1_auth_ids", "ids_sim.py");
const mat = MC("mp5_2_malware_matrix", "malware_matrix.py"), prv = MC("mp5_3_privacy_checklist", "privacy_checker.py");
const rel = RT("mp5_1_tmr_watchdog", "reliability_sim.py"), nmr = RT("mp5_2_montecarlo_nmr", "nmr_sweep.py");
const cp = RT("mp5_3_checkpointing", "checkpoint_sim.py");

// ---------------------------------------------------------------- content
const body = [];
const add = (...x) => x.flat().forEach((e) => body.push(e));

// Cover
add(new Paragraph({ spacing: { before: 1400 }, alignment: AlignmentType.LEFT,
  children: [t("UNIVERSITY OF RWANDA", { bold: true, size: 26, color: BLUE })] }));
add(new Paragraph({ spacing: { after: 200 }, border: { bottom: { style: BorderStyle.SINGLE, size: 18, color: AMBER, space: 4 } },
  children: [t("College of Science and Technology", { size: 22, color: "555555" })] }));
add(new Paragraph({ spacing: { before: 600, after: 200 }, children: [t("Unit 5 Mini Projects", { size: 56, bold: true, color: DARK })] }));
add(para([t("Mobile Communications (Security, Malware, Privacy) and Real-Time Systems (Fault Tolerance, Reliability, Checkpointing)", { size: 28, color: BLUE })]));
add(para([t("Technical report: plan, method, Python simulations, results and full source code", { size: 24, color: "555555" })], { spacing: { before: 300 } }));
add(para([t("November 2026", { size: 22, color: "555555" })], { spacing: { before: 400 } }));
add(brk());

// TOC
add(new Paragraph({ children: [t("Contents", { size: 32, bold: true, color: DARK })], spacing: { after: 200 } }));
add(new TableOfContents("Contents", { hyperlink: true, headingStyleRange: "1-2" }));
add(para([t("(Right-click → Update Field in Word to refresh page numbers.)", { size: 18, italics: true, color: "777777" })]));
add(brk());

// List of abbreviations
add(h1("List of abbreviations"));
add(...table(["Abbreviation", "Meaning"], [
  ["AKA", "Authentication and Key Agreement"],
  ["AK", "Anonymity Key"],
  ["AuC", "Authentication Centre"],
  ["AUTN", "Authentication Token"],
  ["AUTS", "Re-synchronisation Token"],
  ["CCPA", "California Consumer Privacy Act"],
  ["CPRA", "California Privacy Rights Act"],
  ["CI", "Confidence Interval"],
  ["CK / IK", "Cipher Key / Integrity Key"],
  ["CSV", "Comma-Separated Values"],
  ["DPDP", "Digital Personal Data Protection (Act, India)"],
  ["DPO", "Data Protection Officer"],
  ["FN / FP / TP", "False Negative / False Positive / True Positive"],
  ["GDPR", "General Data Protection Regulation (EU)"],
  ["GSM", "Global System for Mobile Communications"],
  ["GTP", "GPRS Tunnelling Protocol"],
  ["HMAC", "Hash-based Message Authentication Code"],
  ["HSS", "Home Subscriber Server"],
  ["IDS / IPS", "Intrusion Detection / Prevention System"],
  ["IMSI", "International Mobile Subscriber Identity"],
  ["Kc / Ki / K", "GSM cipher key / subscriber key / shared secret"],
  ["LGPD", "Lei Geral de Proteção de Dados (Brazil)"],
  ["LTE", "Long-Term Evolution (4G)"],
  ["MAM", "Mobile Application Management"],
  ["MDM", "Mobile Device Management"],
  ["MTBF", "Mean Time Between Failures"],
  ["MTD", "Mobile Threat Defence"],
  ["MTTF", "Mean Time To Failure"],
  ["MTTR", "Mean Time To Repair"],
  ["NMR", "N-Modular Redundancy (5MR, 7MR = 5- and 7-modular)"],
  ["OS", "Operating System"],
  ["PI / SPI", "Personal Information / Sensitive Personal Information"],
  ["PRF", "Pseudorandom Function"],
  ["RAND", "Random challenge"],
  ["RES / XRES", "Response / Expected Response"],
  ["RTS", "Real-Time Systems"],
  ["SEU", "Single-Event Upset"],
  ["SHA-256", "Secure Hash Algorithm, 256-bit"],
  ["SIL", "Safety Integrity Level"],
  ["SIM / USIM", "(Universal) Subscriber Identity Module"],
  ["SQN", "Sequence Number"],
  ["SRES", "Signed Response (GSM)"],
  ["SS7", "Signalling System No. 7"],
  ["SUCI", "Subscription Concealed Identifier"],
  ["TMR", "Triple Modular Redundancy"],
  ["UDM", "Unified Data Management"],
  ["UMTS", "Universal Mobile Telecommunications System (3G)"],
  ["UR", "University of Rwanda"],
  ["WCET", "Worst-Case Execution Time"]
], [2400, CONTENT - 2400], "Abbreviations used in this report"));
add(brk());

// 1 Introduction & plan
add(h1("1. Introduction and plan"));
add(para("This report documents two assignments from Unit 5. Each course lab manual contains three mini projects. All six were solved. Every coding project has a runnable Python 3 simulation (standard library; matplotlib only for charts), and each course has a PowerPoint deck in University of Rwanda colours."));
add(h2("1.1 Folder structure"));
add(...table(["Folder", "Contents"], [
  ["MC_Mobile_Communications/mp5_1_auth_ids", "auth_sim.py, ids_sim.py, console outputs, threshold chart"],
  ["MC_Mobile_Communications/mp5_2_malware_matrix", "malware_matrix.py, CSV/Markdown matrix, heat-map, report.md"],
  ["MC_Mobile_Communications/mp5_3_privacy_checklist", "privacy_checker.py, app_profile.json, gap report, remediation.md"],
  ["RTS_Real_Time_Systems/mp5_1_tmr_watchdog", "reliability_sim.py, output.txt, 3 charts"],
  ["RTS_Real_Time_Systems/mp5_2_montecarlo_nmr", "nmr_sweep.py, sweep_results.csv, 3 charts"],
  ["RTS_Real_Time_Systems/mp5_3_checkpointing", "checkpoint_sim.py, results.csv, 2 charts, memo.md"],
  ["assets/", "Diagrams, colour wheel, Tabler icons, Wikimedia photos, UR logo"],
  ["build_decks.py, make_visuals.py", "Generate the slides and explanatory diagrams"],
], [4300, CONTENT - 4300], "Project layout"));
add(h2("1.2 How we planned the work"));
["Read both lab manuals and the Unit 5 lecture notes (MC §5.1–5.7, RTS §5.1–5.2 and §5.10) to fix terminology and formulas.",
  "For each mini project, translate the Procedure / Suggested Approach steps into one Python function each, keeping names from the manual (e.g. compute_response, simulate_module, run_with_checkpointing).",
  "Fix random seeds so every number in the slides and this report is reproducible.",
  "Validate every simulation against the analytical formula from the notes and explain any deviation instead of hiding it.",
  "Produce charts and diagrams, then build the decks following the pptx-design rules (point form, ≤ 5 bullets, one visual per slide, numbered figures, reference slide).",
  "Write this report including the full code so the work can be assessed and re-run."].forEach((s) => add(num(s)));
add(h2("1.3 How to run"));
add(...codeBlock(["cd MC_Mobile_Communications/mp5_1_auth_ids && python3 auth_sim.py && python3 ids_sim.py",
  "cd MC_Mobile_Communications/mp5_2_malware_matrix && python3 malware_matrix.py",
  "cd MC_Mobile_Communications/mp5_3_privacy_checklist && python3 privacy_checker.py",
  "cd RTS_Real_Time_Systems/mp5_1_tmr_watchdog && python3 reliability_sim.py    # ~10 s",
  "cd RTS_Real_Time_Systems/mp5_2_montecarlo_nmr && python3 nmr_sweep.py",
  "cd RTS_Real_Time_Systems/mp5_3_checkpointing && python3 checkpoint_sim.py",
  "# regenerate diagrams and slides (needs matplotlib + python-pptx in .venv):",
  ".venv/bin/python make_visuals.py && .venv/bin/python build_decks.py"], "Commands to reproduce all results"));
add(h2("1.4 Presentation design"));
add(para("Both decks use the University of Rwanda palette. UR Blue (#00628B) and the dark navy (#202C45) were taken from the official ur.ac.rw stylesheet, and the white UR logo comes from the same site. An amber accent (#E39B26), the split-complement of UR Blue on the colour wheel, is used only for highlights. Fonts are Arial, plus Courier New for code. Icons are Tabler Icons (MIT licence), recoloured to UR Blue or white. Photos are from Wikimedia Commons under CC BY-SA and are credited on each slide."));
add(brk());

// ======================= MOBILE COMMUNICATIONS
add(h1("2. Mobile Communications"));
add(h2("2.1 Mini Project 5.1 — Mutual authentication and signaling IDS"));
add(h3("Objective"));
add(para("Part A implements a simplified challenge-response protocol modelled on GSM A3/A8 and 3G/4G/5G AKA. It shows that capturing one (RAND, RES) pair does not let an attacker recover K or answer a new challenge. Part B builds a small rule-based IDS over a synthetic signaling log."));
add(...figure(D("mc_aka_sequence.png"), "Protocol sequence: Device, Attacker and Home Network"));
add(h3("Approach — Part A"));
["Device and HomeNetwork objects hold the same 32-byte secret K, which is never placed on the Channel object.",
  "generate_rand() returns 16 fresh bytes from the secrets module.",
  "compute_response(K, RAND) = HMAC-SHA256(K, RAND): the A3-style response.",
  "derive_session_key(K, RAND) uses the label b\"SESSIONKEY\", so the response and the session key are independent outputs of the same secret (like RES vs CK/IK).",
  "HomeNetwork compares with hmac.compare_digest (constant time). The Attacker sees only what crossed the Channel."].forEach((s) => add(bullet(s)));
add(...codeBlock(funcLines(auth, "compute_response").concat([""], funcLines(auth, "derive_session_key")), "Response and session-key derivation (auth_sim.py)"));
add(...codeBlock(funcLines(auth, "verify"), "HomeNetwork.verify — constant-time comparison"));
add(h3("Results — Part A"));
add(...codeBlock(outputExcerpt(MC("mp5_1_auth_ids", "auth_output.txt"), "[1] Legitimate", 18), "Console output (hex values change every run)"));
add(h3("Lab tasks — Part A"));
add(bullet([t("Replay (Task 1): ", { bold: true }), t("an old RES against RAND2 is rejected. With used-RAND tracking the network also refuses a repeated RAND. Real AKA does this with the sequence number (SQN) inside AUTN, checked by the USIM.")]));
add(bullet([t("Mutual authentication (Task 3): ", { bold: true }), t("the network also sends HMAC(K, \"NETWORKAUTH\"+RAND). A rogue base station without K is rejected by the device. This closes GSM's one-way A3 weakness (IMSI-catchers), which UMTS AKA fixed with AUTN.")]));
add(bullet([t("Simplifications vs 5G AKA (Task 4): ", { bold: true }), t("no SUCI identity concealment; no MILENAGE/TUAK; no SQN, anonymity key or AUTS re-sync; no key hierarchy (KAUSF→KSEAF→KAMF→KgNB); no RES*/HXRES* serving-network binding; no ciphering of user traffic.")]));
add(h3("Approach — Part B (IDS)"));
add(...figure(D("mc_ids_pipeline.png"), "IDS pipeline"));
add(para("generate_signaling_log(n) creates plausible events where subscribers only change country when the time gap allows the trip. inject_anomalies() adds: two implausible trips, a missing field, an invalid event_type, a burst of 12 auth_request messages, and an out-of-order timestamp. detect() applies four rules: schema, implausible travel, auth-request rate, and non-monotonic timestamps."));
add(...codeBlock(funcLines(ids, "detect"), "detect() — the four rule checks (ids_sim.py)"));
add(...codeBlock(outputExcerpt(MC("mp5_1_auth_ids", "ids_output.txt"), "Events:", 18), "IDS console output"));
add(...figure(MC("mp5_1_auth_ids", "ids_threshold_tuning.png"), "Lab Task 5: false positives and negatives vs travel threshold factor (5,000 events)", 5.6));
add(para("With a factor below about 0.75 the subtle KE→FR trip is missed (false negative). Above about 1.5, legitimate travellers start being flagged (false positives). This illustrates the real-world tuning problem. Non-monotonic timestamps (Task 6) may indicate a replayed or spoofed signaling message, clock drift at a network element, or log tampering."));
add(brk());

add(h2("2.2 Mini Project 5.2 — Malware taxonomy and mitigation control matrix"));
add(para("This is a research project (no programming required). We encoded the findings as data in malware_matrix.py so that the matrix, CSV and heat-map are generated consistently. The six categories cover data theft (spyware, banking trojan), financial motivation (ransomware, SMS fraud) and infrastructure abuse (botnet), plus adware."));
add(...table(["Category", "Case", "Vector", "Source"], [
  ["Spyware", "Pegasus (2016–21)", "Zero-click iMessage exploit", "Citizen Lab 2021"],
  ["Banking trojan", "Anatsa/TeaBot", "Play-store dropper", "ThreatFabric 2023"],
  ["Ransomware", "Simplocker (2014)", "Sideloaded apps", "ESET 2014"],
  ["SMS fraud", "Joker/Bread", "Obfuscated Play apps", "Google 2020"],
  ["Botnet", "BADBOX 2.0", "Backdoored firmware", "HUMAN 2025"],
  ["Adware", "HiddenAds", "Icon-hiding games", "McAfee 2022"]], [1900, 2000, 3000, CONTENT - 6900], "Case studies"));
add(...figure(D("mc_defence_layers.png"), "Defence-in-depth layers and the most load-bearing control per case"));
add(...figure(MC("mp5_2_malware_matrix", "control_effectiveness.png"), "Control-effectiveness heat-map (0 = no plausible control)", 5.8));
add(para("Finding: app-store controls are not plausible against zero-click spyware or firmware-level botnets, because neither passes through a store. OS controls carry the most weight for exploit-delivered and data-destructive threats. The store matters most for mass-distributed families, and MDM matters most where the device supply chain or sideloading cannot be trusted. The full written discussion is in report.md."));
add(...codeBlock(funcLines(mat, "main").slice(0, 22), "malware_matrix.py — exporting the matrix (first lines)"));
add(brk());

add(h2("2.3 Mini Project 5.3 — Privacy-compliance checklist tool"));
add(...figure(D("mc_privacy_flow.png"), "Checker architecture"));
add(para("FitPulse is a hypothetical ad-supported fitness tracker with users in the EU, California, Brazil and India. It declares 7 practices in app_profile.json: precise location, heart rate, face-unlock biometric template, contacts, usage analytics, advertising ID and email. Each framework is one Python function with 4 concrete rules derived from §5.7."));
add(...table(["Framework", "Rules encoded"], [
  ["GDPR", "G1 affirmative lawful basis; G2 explicit opt-in for sensitive data; G3 storage limitation; G4 sharing needs consent"],
  ["CCPA/CPRA", "C1 'Do Not Sell or Share' opt-out; C2 limit use of Sensitive PI; C3 notice at collection; C4 retention disclosed"],
  ["LGPD", "L1 valid legal basis; L2 specific consent for sensitive data; L3 encarregado (DPO); L4 retention"],
  ["DPDP Act", "D1 Data Fiduciary needs Data Principal consent; D2 plain-language notice; D3 erase when purpose served; D4 grievance officer"],
], [1800, CONTENT - 1800], "Rule sets"));
add(...codeBlock(funcLines(prv, "check_gdpr"), "check_gdpr() (privacy_checker.py)"));
add(...codeBlock(outputExcerpt(MC("mp5_3_privacy_checklist", "checker_output.txt"), "ID  Practice", 10), "Compliance matrix output"));
add(...figure(MC("mp5_3_privacy_checklist", "compliance_chart.png"), "Gaps per framework", 5.2));
add(h3("Prioritised remediation"));
["P1 precise location: separate opt-in dialog, stop selling it to AdNetworkX, add 'Limit the Use of My Sensitive PI', and retention ≤ 365 days.",
  "P3 biometric template: explicit opt-in, keep it on the device only, delete it when face unlock is disabled.",
  "P6 advertising ID: add a 'Do Not Sell or Share' link; switch to opt-in in GDPR, LGPD and DPDP regions.",
  "P5 analytics: opt-in or a documented legitimate-interest assessment, plus a processor agreement.",
  "Governance: publish a DPO/encarregado and a grievance officer, and use a plain-language notice."].forEach((s) => add(num(s)));
add(brk());

// ======================= REAL-TIME SYSTEMS
add(h1("3. Real-Time Systems"));
add(h2("3.1 Mini Project 5.1 — TMR voting, reliability metrics and watchdog"));
add(...figure(D("rts_tmr_block.png"), "Triple modular redundancy with a majority voter"));
add(h3("Approach"));
["simulate_module() steps hour by hour. Below failure_rate it records a fault: a transient fault is down for 1 h and self-clears; a permanent fault stays down until a 48 h repair.",
  "Simplex = one module. TMR = three independently seeded modules; the system is down in any hour where 2 or more modules are down.",
  "200,000 h × 30 trials at λ = 0.001/h, seed 42. MTBF = total hours / failures; availability = up-hours / total hours.",
  "Analytical: simplex MTBF = 1/λ; TMR ≈ 1/(3(2r−1)λ²), the rate at which a second module fails inside the first one's r-hour down window."].forEach((s) => add(bullet(s)));
add(...codeBlock(funcLines(rel, "simulate_module"), "simulate_module() — transient vs permanent faults"));
add(...codeBlock(funcLines(rel, "tmr_trial"), "tmr_trial() — majority voter"));
add(...codeBlock(outputExcerpt(RT("mp5_1_tmr_watchdog", "output.txt"), "config", 7), "Empirical vs analytical MTBF"));
add(para("TMR's MTBF is about 4× (permanent) to more than 400× (transient) that of simplex. The TMR-transient case had only 13 failures in 6 million hours, so the +38 % deviation is normal stochastic variance (the manual says this should be discussed, not treated as a bug). The TMR-permanent deviation of +19 % comes from the first-order approximation: it ignores the fact that a module already down cannot fail again."));
add(h3("Watchdog and the MTTR lever"));
add(...figure(D("rts_watchdog_timeline.png"), "Watchdog: detection delay + restart = one MTTR sample"));
add(...codeBlock(funcLines(rel, "simulate_watchdog"), "simulate_watchdog()"));
add(...codeBlock(outputExcerpt(RT("mp5_1_tmr_watchdog", "output.txt"), "No watchdog", 7), "Availability across watchdog timeouts (MTBF fixed)"));
add(...figure(RT("mp5_1_tmr_watchdog", "watchdog_tradeoff.png"), "Availability and false-restart rate vs timeout", 5.6));
add(h3("Lab tasks"));
add(bullet("Diverse rates (0.0005/0.001/0.002): TMR's MTBF is set by the two weakest modules. The advantage over the weakest simplex stays large, but it shrinks relative to the best single module."));
add(bullet("Voter overhead: a bounded voter (0.05–0.10) gave 0 % deadline misses; an unbounded exponential voter gave 1.8 %. Per §5.1 the voter must run in bounded, deterministic time, or it becomes a timing-fault source."));
add(bullet("False positives: a healthy task with jittery heartbeats is needlessly restarted 22 % of the time at timeout 2, and 0.5 % at timeout 10."));
add(bullet("Availability vs MTTR: below about 5–10 h each further reduction buys less than 0.5 percentage points, which is the point of diminishing returns."));
add(...figure(RT("mp5_1_tmr_watchdog", "availability_vs_mttr.png"), "Availability vs MTTR (MTBF = 1000 h)", 5.2));
add(para([t("Conclusion: ", { bold: true }), t("a redundancy or recovery mechanism's timing overhead (voter latency, watchdog timeout, restart time) must be bounded and included in the worst-case execution-time analysis. Otherwise the mechanism that masks value faults creates timing faults.")]));
add(brk());

add(h2("3.2 Mini Project 5.2 — Monte Carlo sweep: Simplex vs TMR vs 5MR vs 7MR"));
add(h3("Approach"));
["Module class: permanent faults with an exponential lifetime (70 % of λ), and transient upsets as a Poisson process (30 % of λ, 36 s each).",
  "Generic k_of_n_voter(): the system is correct while at least K of N modules are healthy. Configurations: 1-of-1, 2-of-3, 3-of-5, 4-of-7.",
  "λ swept over 1e-4 … 1e-2 /h (two orders of magnitude), mission time 1000 h, MTTR 8 h for availability.",
  "Trials are added in batches of 2,000 until the 95 % CI half-width is under 3 % of the mean, so the trial count is justified rather than arbitrary.",
  "Two analytical references: the textbook R_NMR = Σ C(N,i)Rⁱ(1−R)ᴺ⁻ⁱ with MTTF = Σ 1/(iλ), and a transient-aware pure-death Markov chain."].forEach((s) => add(bullet(s)));
add(...codeBlock(funcLines(nmr, "system_lifetime"), "system_lifetime() — event-driven K-of-N simulation"));
add(...codeBlock(funcLines(nmr, "chain_rates").concat([""], funcLines(nmr, "mean_ci")), "Transient-aware model and confidence interval"));
add(...figure(RT("mp5_2_montecarlo_nmr", "reliability_sweep.png"), "Mission reliability vs per-module failure rate (dots = simulation, lines = model)", 6));
add(...figure(RT("mp5_2_montecarlo_nmr", "mtbf_sweep.png"), "MTBF/MTTF across the sweep", 5.6));
add(para("The simulation agrees with the transient-aware model within about 2 %, which validates the fault model and voter logic. It differs from the textbook formula by +15–30 % for NMR because the voter masks short transients that would kill a simplex. Every configuration crosses below simplex once R_module < 0.5 (λ ≥ about 7e-4 for 1000 h), exactly as §5.10 predicts."));
add(...table(["λ (/h)", "Simplex", "TMR", "5MR", "7MR", "Recommendation"], [
  ["1e-4", "0.906", "0.982", "0.998", "0.999", "TMR; 5MR only if a safety integrity level demands < 1 % failure"],
  ["5e-4", "0.607", "0.721", "0.800", "0.838", "TMR + scheduled repair (gains per extra module are small)"],
  ["2e-3", "0.137", "0.085", "0.059", "0.041", "No NMR: past the crossover. Use better parts, repair or a shorter mission"],
], [900, 1000, 900, 900, 900, CONTENT - 4600], "Recommended configuration at three operating points (empirical R(1000 h))"));
add(...figure(D("rts_nmr_cost.png"), "Failure probability vs hardware cost (lecture-note worked values)", 5));
add(brk());

add(h2("3.3 Mini Project 5.3 — Checkpoint and rollback-recovery simulator"));
add(...figure(D("rts_checkpoint_timeline.png"), "Checkpoint, fault, rollback and recovery"));
add(para("The task has W = 10,000 units of work and a deadline of 14,000. Each checkpoint costs C = 5, and each fault adds a recovery overhead R = 10. Faults occur with probability 1/MTBF per unit; we draw the equivalent geometric time-to-fault, which is statistically identical and much faster. On a fault the task returns to the last checkpoint. We swept 17 intervals for 4 MTBF values with 400 trials each."));
add(...codeBlock(funcLines(cp, "run_with_checkpointing"), "run_with_checkpointing()"));
add(h3("Analytical approximation"));
add(para("Expected time ≈ W + (W/T)·C + (W/MTBF)·(T/2 + R). The second term is checkpoint overhead and falls as T grows. The third term is expected rework: each fault loses on average half an interval. Setting the derivative to zero gives −WC/T² + W/(2·MTBF) = 0, so T_opt = √(2·C·MTBF), which is Young's approximation."));
add(...codeBlock(outputExcerpt(RT("mp5_3_checkpointing", "output.txt"), "Summary:", 6), "Empirical vs analytical optimum"));
add(...figure(RT("mp5_3_checkpointing", "completion_vs_interval.png"), "Completion time vs checkpoint interval (dotted = Young)", 6));
add(para("The optimum shifts to shorter intervals as MTBF falls, roughly in proportion to √MTBF. Young slightly overestimates at small MTBF because it ignores R, faults during the checkpoint itself and multiple faults per interval. The cost curve is flat near the optimum, so neighbouring intervals are statistically equivalent."));
add(h3("Recommendation memo (summary)"));
add(para("For W = 10,000, deadline 14,000, MTBF = 1,000, C = 5 and R = 10: checkpoint every 100 units. This costs a bounded 5 % overhead (§5.1, which says redundancy timing must be budgeted). It also lowers the effective MTTR per fault (§5.2), and gives a mean completion of about 11,200 with no deadline misses in 400 runs. The full memo is in memo.md."));
add(brk());

add(h1("4. Conclusions"));
["Challenge-response authentication keeps the secret on the SIM; fresh challenges defeat replay, and mutual authentication defeats fake base stations.",
  "Signaling-plane defence needs telecom-aware rules, and their thresholds always trade false positives against misses.",
  "No single control layer stops all mobile malware: OS, store and MDM must be layered.",
  "A global app must satisfy each privacy law separately (opt-in vs opt-out, DPO vs grievance officer).",
  "Redundancy raises MTBF, and fast automated recovery cuts MTTR: two independent levers for availability.",
  "NMR helps only while module reliability over the mission exceeds 0.5, and its timing overhead must be bounded.",
  "The best checkpoint interval is about √(2·C·MTBF); simulation confirms it and shows where it deviates."].forEach((s) => add(bullet(s)));
add(h1("5. References"));
["University of Rwanda (2026) Mobile Communications Unit 5 Lecture Notes and Lab Manual.",
  "University of Rwanda (2026) Real-Time Systems Unit 5 Lecture Notes and Lab Manual.",
  "Citizen Lab (2021) FORCEDENTRY: NSO Group iMessage zero-click exploit captured in the wild.",
  "ThreatFabric (2023) Anatsa trojan returns: targeting Europe and expanding its reach.",
  "ESET WeLiveSecurity (2014) ESET analyzes Simplocker.",
  "Google Security Blog (2020) PHA family highlights: Bread (and friends).",
  "HUMAN Satori Threat Intelligence (2025) BADBOX 2.0 disruption.",
  "Young, J. W. (1974) A first order approximation to the optimum checkpoint interval. Communications of the ACM, 17(9), 530–531.",
  "Koren, I. & Krishna, C. M. (2020) Fault-Tolerant Systems (2nd ed.). Morgan Kaufmann.",
  "Wikimedia Commons photos (CC BY-SA 2.5/3.0/4.0): J.smith, Florian Hirzinger, Gannu03. Tabler Icons (MIT). UR logo and colours: ur.ac.rw."].forEach((s, i) => add(para(`[${i + 1}] ${s}`)));
add(brk());

// Appendix: full code
add(h1("Appendix A — Full source code"));
[[auth, "MC 5.1 auth_sim.py"], [ids, "MC 5.1 ids_sim.py"], [mat, "MC 5.2 malware_matrix.py"], [prv, "MC 5.3 privacy_checker.py"],
  [MC("mp5_3_privacy_checklist", "app_profile.json"), "MC 5.3 app_profile.json"],
  [rel, "RTS 5.1 reliability_sim.py"], [nmr, "RTS 5.2 nmr_sweep.py"], [cp, "RTS 5.3 checkpoint_sim.py"]].forEach(([f, name]) => {
  add(h2(name));
  add(...codeBlock(fileLines(f), name));
});

// ---------------------------------------------------------------- document
const doc = new Document({
  creator: "Unit 5 project team", title: "Unit 5 Mini Projects Report",
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Arial", size: 34, bold: true, color: BLUE },
        paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: AMBER, space: 4 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Arial", size: 28, bold: true, color: DARK },
        paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: "Arial", size: 24, bold: true, color: BLUE },
        paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "bul", levels: [
      { level: 0, format: LevelFormat.BULLET, text: "▪", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 300 } }, run: { color: BLUE } } },
      { level: 1, format: LevelFormat.BULLET, text: "–", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1000, hanging: 300 } } } }] },
    { reference: "num", levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [t("University of Rwanda · Unit 5 Mini Projects", { size: 16, color: "888888" })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], font: "Arial", size: 18, color: "888888" })] })] }) },
    children: body,
  }],
});

const out = P("Unit5_Mini_Projects_Report.docx");
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(out, buf); console.log("saved", out, `figures=${figN} tables=${tabN} listings=${codeN}`); });
