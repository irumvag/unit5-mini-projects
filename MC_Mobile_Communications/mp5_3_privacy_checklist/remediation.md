# Remediation Report — FitPulse (hypothetical)

**Method:** 7 declared practices were checked against 4 rules each for GDPR, CCPA/CPRA, LGPD and DPDP Act (Unit 5 §5.7) using `privacy_checker.py`. Total gaps: GDPR 11, CCPA/CPRA 6, LGPD 14, DPDP 20 (see `gap_report.txt`).

## Prioritised recommendations
1. **Precise location (P1), high priority.** Replace the bundled terms with a separate opt-in dialog before the first GPS use (GDPR, LGPD, DPDP). Stop selling location to AdNetworkX or put it behind explicit consent. Add a "Limit the Use of My Sensitive Personal Information" control (CPRA). Cut retention from 1,095 to 365 days or less.
2. **Biometric template (P3), high priority.** Get explicit opt-in. Keep the template on the device only (Secure Enclave / StrongBox). Set and disclose a retention rule: delete when face unlock is turned off.
3. **Advertising ID (P6) and sale.** Add a "Do Not Sell or Share My Personal Information" link (CCPA/CPRA). For EU, Brazil and India users, switch from opt-out to opt-in consent, and do not rely on legitimate interest for selling data (LGPD).
4. **Usage analytics (P5).** Make it opt-in for GDPR and DPDP regions, or pseudonymise it heavily and document the legitimate-interest balancing. Add a data-processing agreement with AnalyticsCo.
5. **Governance (all practices).** Publish a DPO / *encarregado* contact (GDPR, LGPD) and a grievance officer for Data Principals (DPDP). Rewrite the notice in plain language and make it available in local languages.
6. **Health data (P2).** Already opt-in. Add the DPDP notice and grievance items, and restate that it is processed with explicit consent.

**After the fixes:** re-running the checker with the updated profile should leave no gaps for P1–P7.
