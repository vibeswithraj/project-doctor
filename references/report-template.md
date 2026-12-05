# Report template and scoring

## Contents
- Technical report layout
- Severity definitions
- Production-readiness score
- Example finding

## Technical report layout

```
# Project Health Report: <name>
Date · Stage assumed · Stack · Mode · Files reviewed (count) · What was NOT reviewed

## Verdict (3-5 sentences)
Overall state in plain words. Score x/100. The single biggest risk.

## Fix these first (top 3)
One line each with finding IDs.

## What is done well
3-6 bullets, specific (cite files).

## Findings
Grouped by Tag: Must-fix-before-launch, Should-fix-soon, Nice-to-have.
Each finding in the standard shape from SKILL.md.

## Scale analysis (if applicable)
Assumptions table, estimates, ordered bottleneck list, load-test plan.

## Not needed yet
Things that are good practice but premature at this stage, with the trigger to adopt each.

## Feature and improvement ideas
Ranked by value/effort.

## Roadmap
Fix now (this week) · This month · Later (with growth triggers)

## Limits of this review
What could not be verified (prod config, real traffic, secrets in other systems). Not a replacement for professional pen-test or legal review where relevant.
```

## Severity definitions
- **Critical**: exploitable now, data loss, or total outage risk. Secrets committed, SQL injection, missing auth on sensitive route, no backups for irreplaceable data.
- **High**: serious failure under normal conditions or modest load. Unbounded queries, missing indexes on hot queries, no error handling on payment flow, no HTTPS.
- **Medium**: causes pain over time or at growth. No tests on core logic, no CI, no logging, large untyped modules.
- **Low**: polish, consistency, minor inefficiency.

Tags are about timing, severity is about impact. A Low-severity item can be Must-fix-before-launch (e.g. missing privacy policy page) and a Critical can be Nice-to-have in a throwaway prototype with no real data.

## Production-readiness score (0-100)
Score each area, weight, then sum. Be strict: 100 is rare. Show the table in the report.

| Area | Weight | Looks at |
|---|---|---|
| Security | 20 | secrets, auth, input validation, dependencies, headers |
| Correctness and code quality | 15 | bugs, error handling, tests, complexity |
| Reliability and data safety | 15 | backups, retries, timeouts, health checks, recovery |
| Performance and scalability | 15 | queries, indexes, caching, statelessness, limits |
| Deployment and CI/CD | 10 | pipeline, env separation, rollback, migrations |
| Observability | 10 | logs, metrics, error tracking, alerts |
| Architecture and maintainability | 10 | structure, docs, onboarding ease |
| UX and accessibility | 5 | loading/error states, a11y, vitals |

Each area: 0 = absent or dangerous, half = present but gaps, full = solid for the assumed stage. Score against the stage: a prototype is not penalized for lacking multi-region.

Bands: 90+ production-grade · 75-89 launch-ready with known gaps · 55-74 risky, fix Must-fix items first · below 55 not ready for real users.

## Example finding

```
[SEC-01] Database password committed to git        Severity: Critical   Tag: Must-fix-before-launch
Kind: Confirmed          Where: config/db.js:4
What's wrong:      The production DB password is hard-coded (pa55****) and is in git history.
Why it matters:    Anyone with repo access, now or via a leak, can read and delete all data. Deleting the line does not remove it from history.
If you ignore it:  A leaked repo or a collaborator's laptop compromise becomes a full customer-data breach; with a client project that is a contractual and legal problem for you.
How to fix:        1) Rotate the password now. 2) Move to env var DB_PASSWORD and a secrets manager. 3) Add .env to .gitignore. 4) Optionally purge history with git filter-repo.
Effort: S
```
