# Handover mode: delivering a client project professionally

Goal: the client (or the next developer) can run, maintain, and own the project without the original developer. Inspect the repo for each item, generate what is missing, and give a pass/fail checklist. Generate files into the project (e.g. `docs/`) only after the user agrees.

## Contents
- Delivery pack
- Ownership and access checklist
- Acceptance checklist
- Maintenance and support
- Final go-live checklist

## Delivery pack (generate or verify)
1. **README.md**: what it is, features, tech stack, prerequisites, setup in numbered steps, run/test/build commands, folder map, troubleshooting.
2. **Environment variables**: `.env.example` listing every variable with description, example format, and required/optional; no real values.
3. **Architecture overview** (`docs/architecture.md`): diagram, components, data flow, third-party services, key decisions (link ADRs).
4. **Deployment guide and runbook**: how deploys happen, environments and URLs, rollback steps, who to contact, how to read logs, common incidents and fixes.
5. **Backup and recovery notes**: what is backed up, where, how often, how to restore, last restore test date.
6. **Credentials and accounts register** (without secrets in the repo): list every service (domain registrar, DNS, hosting, DB, email, payment, analytics, error tracking, app stores, CI), the account owner, and how access is transferred. Secrets transferred through a password manager share, never email or chat.
7. **Third-party notices/licenses** file and dependency list.
8. **API documentation** (OpenAPI/Postman) and admin/user guide where relevant.
9. **Test and quality summary**: what is tested, how to run, known issues list.
10. **Changelog and version tag** for the delivered release.
11. **Cost sheet**: monthly running costs per service, who pays, and how to set billing alerts.

## Ownership and access checklist
- Domain registered under the **client's** account (or transferred), with auto-renew and registrar lock.
- Hosting/cloud accounts owned by the client with the developer as an invited member, not the reverse.
- Git repository transferred or mirrored to the client's organization; branch protection set.
- App store developer accounts and signing keys/keystores handed over and backed up.
- Payment provider, email provider, analytics accounts in the client's name.
- Admin accounts created for the client; developer's temporary/test accounts removed or reduced.
- All shared secrets rotated after handover.
- IP/license terms confirmed in the contract (the repo does not decide ownership).

## Acceptance checklist (client signs off)
Functional: every agreed feature demonstrated against the written scope; test accounts and sample data removed or flagged. Quality: runs on agreed browsers/devices; main journeys verified; performance baseline recorded. Security: HTTPS, backups running, secrets rotated, admin 2FA on. Legal: privacy policy, terms, cookie consent in place as required (with client's legal review). Content: final copy/images, favicon, meta tags, 404 page, analytics tags, email templates. Operational: monitoring and alerts pointed at the right people, uptime check active, backup restore tested. Documentation delivered, training/walkthrough session held. Known issues and "phase 2" items listed and agreed.

## Maintenance and support
Offer a clear post-launch plan: warranty period for bugs, response times, monthly maintenance retainer (security patches, dependency updates, backup checks, monitoring review, small changes), and what is out of scope. Provide an update cadence suggestion and an incident contact.

## Final go-live checklist
DNS TTL lowered before cutover and rollback plan ready; SSL valid and auto-renewing; production env vars verified; migrations applied; smoke test of login/payments/email in production mode; search-engine indexing intentionally enabled or blocked; redirects from old site; analytics verified; monitoring and alerts live; backup taken immediately before launch; team knows who is watching for the first 24 hours.
