# Privacy, licenses, compliance and cost

Mostly for client work and anything handling personal data or payments. State clearly that this is a checklist for awareness, **not legal advice**; recommend a qualified lawyer for contracts, regulated industries, and cross-border data questions. Ask the client's region first, because rules differ.

## Contents
- Privacy and data protection
- Region notes
- Payments
- Open-source license check
- Content and third-party terms
- Cost estimation
- Maintainability and bus factor

## Privacy and data protection
- **Inventory personal data**: what is collected, why, where it is stored, who can access it, which third parties receive it (analytics, email, error tracking, payment, AI APIs).
- **Data minimization**: collect only what is needed; no unnecessary sensitive data.
- **Lawful basis and consent**: cookie/tracking consent banner where required (non-essential cookies blocked until consent), consent records, easy withdrawal.
- **User rights**: ability to export and delete a user's data; deletion also reaches backups/logs/third parties on a defined schedule; process for access requests.
- **Policies**: privacy policy and terms that match actual behavior; cookie policy; contact for privacy requests.
- **Security of data**: encryption, access control, audit logs, breach response plan (notification windows can be as short as 72 hours under GDPR).
- **Processors**: data processing agreements with vendors; know where data is hosted (data residency); international transfer mechanisms.
- **Children**: if minors may use the product, special rules apply (COPPA, GDPR age limits, age-appropriate design); flag as high-risk and recommend legal review.
- **Logs and analytics**: IP addresses and identifiers count as personal data in many regions; consider privacy-friendly analytics.
- **AI features**: disclose use, avoid sending sensitive personal data to third-party models without a basis, set retention rules.

## Region notes (awareness only)
EU/EEA/UK: GDPR/UK GDPR, ePrivacy cookie rules, accessibility act (EAA). USA: state laws (CCPA/CPRA and others), COPPA, HIPAA for health data, ADA for accessibility. India: DPDP Act. Brazil: LGPD. Canada: PIPEDA. Many others exist; check the client's market and where their users live, not only where the developer lives.

## Payments
Use a certified provider (Stripe, Adyen, Razorpay, PayPal, etc.) with hosted fields so card data never touches your servers (keeps PCI scope minimal, SAQ A). Verify webhook signatures, handle duplicates and failed/disputed payments, store only tokens and last 4, keep an audit trail, handle taxes/VAT/invoicing requirements, refunds, and currency rounding. Recommend professional review for anything beyond the simple hosted-checkout case.

## Open-source license check
Why it matters: a dependency's license can force obligations on a commercial client product, and the developer is often the one blamed.
- Permissive (MIT, BSD, Apache-2.0, ISC): generally fine; keep notices (attribution file).
- Weak copyleft (LGPL, MPL): usually fine with care about linking/modification.
- Strong copyleft (GPL, AGPL): may require releasing source of the combined work; **AGPL** also triggers for network use. Flag prominently for closed-source client products.
- No license or "non-commercial"/"source available" licenses (e.g. some BSL, SSPL, Commons Clause): flag; usually not usable freely in commercial products.
- Fonts, icons, images, templates, stock media, and AI-generated assets also have licenses; check them.
Tools: `license-checker` (npm), `pip-licenses`, `cargo-license`, `go-licenses`, FOSSA/Snyk. Recommend generating a third-party notices file. Confirm the project's own LICENSE and who owns the IP after handover (the contract decides, not the repo).

## Content and third-party terms
API terms of service (rate limits, caching and storage restrictions, branding), map/tile providers, social login rules, app-store review guidelines, email deliverability rules (SPF, DKIM, DMARC, unsubscribe), SMS opt-in laws.

## Cost estimation
Provide a monthly infrastructure estimate per stage as **ranges with stated assumptions** and a note that prices change; check current vendor pricing pages before quoting a client. Structure:

| Item | Prototype | Launch | Growth | Scale |
|---|---|---|---|---|
| Compute (app) | | | | |
| Database | | | | |
| Cache/queue | | | | |
| Storage + CDN/bandwidth | | | | |
| Monitoring/logs/error tracking | | | | |
| Email/SMS/payment fees | | | | |
| Domain/DNS/SSL/WAF | | | | |
| Backups | | | | |
Call out what grows linearly with usage (bandwidth, compute, third-party per-message fees, AI API calls) versus in steps (DB tier, replicas), and the cheapest levers (caching, CDN, right-sizing, reserved/committed discounts, removing unused resources). Recommend budget alerts. Also estimate **ongoing human cost**: monitoring, updates, security patches, which supports proposing a maintenance retainer.

## Maintainability and bus factor
Ask: could a competent developer take over this project and ship a change within a week? Check README/setup docs, architecture notes, consistent conventions, tests as living documentation, dependency health, reproducible environment, documented credentials and ownership, no knowledge only in one head. For client work this is a major source of value and trust; low maintainability creates vendor lock-in on the developer, which can look bad as well as being a risk to the client.
