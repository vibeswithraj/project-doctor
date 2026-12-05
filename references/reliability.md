# Reliability, failure and recovery

## Contents
- Mindset
- Failure checklist
- Slow or crashing: triage runbook
- Backups and disaster recovery
- Graceful degradation
- Release safety

## Mindset
Everything fails: disks, networks, third parties, deployments, and people. Reliability is deciding in advance what happens when each fails. For each critical dependency ask: "If this is down or slow for an hour, what does the user see, and what data is lost?"

## Failure checklist
- **Timeouts** on every outbound call (HTTP, DB, cache) with sane values; default "no timeout" is a bug waiting to happen.
- **Retries** only for idempotent or idempotency-keyed operations; exponential backoff + jitter + max attempts.
- **Circuit breaker / fallback** around flaky dependencies (payment, email, maps, AI APIs).
- **Health checks**: liveness (process up) vs readiness (can serve; DB reachable). Load balancer uses readiness.
- **Graceful shutdown**: handle SIGTERM, finish in-flight requests, close connections; otherwise every deploy drops requests.
- **Crash recovery**: process supervisor/orchestrator restarts (systemd, Docker restart policy, PaaS), crash loops detected, jobs are resumable.
- **Queues**: dead-letter queue, poison-message handling, at-least-once delivery means handlers must be idempotent.
- **Single points of failure**: single app instance, single DB without failover, single region, one person with the only credentials.
- **Resource limits**: memory/CPU limits, file descriptor limits, disk space alerts, log rotation.
- **Data integrity**: transactions, unique constraints and foreign keys enforced in the DB (not only app code), safe migrations with rollback plan.
- **Config safety**: missing env var fails fast at startup with a clear message instead of failing at 3 a.m.
- **Time-based failures**: expiring certificates (auto-renew + alert), expiring API keys, domain renewal, quota/limit resets.

## Slow or crashing: triage runbook (put a version of this in the project's docs)
1. **Confirm and scope**: who is affected, since when, what changed (deploy, config, traffic spike, dependency outage)? Check status pages of providers.
2. **Stabilize first**: roll back the last deploy, scale out, disable the expensive feature (feature flag), enable maintenance/degraded mode. Diagnose after users are safe.
3. **Find the bottleneck**: error rate and latency dashboards -> which endpoint -> app CPU/memory vs DB (slow queries, locks, connections) vs external dependency vs network.
4. **Typical causes**: DB connections exhausted; a slow query or missing index after data growth; memory leak causing restarts; thread/worker pool starvation by a slow dependency; disk full; cache stampede; traffic spike or bot; expired cert/key; bad deploy; third-party outage.
5. **Fix and verify**, then write a short post-mortem: timeline, root cause, what detected it, what to change so it cannot recur (blameless).

## Backups and disaster recovery
- 3-2-1 rule: 3 copies, 2 media/places, 1 off-site (different account/region).
- Automated, encrypted, retention policy defined, **restore tested** on a schedule. An untested backup is a hope, not a backup.
- Define **RPO** (how much data can be lost) and **RTO** (how long recovery may take); match backup frequency and architecture to them. Point-in-time recovery for production databases.
- Cover: database, uploaded files, secrets/config (recoverable), infrastructure definitions (IaC), DNS/domain access.
- Protect from accidental deletion and ransomware: versioning, delete protection, separate credentials for backups.

## Graceful degradation
Decide which features are essential. When a non-essential dependency fails (recommendations, analytics, email), the core flow keeps working and the user sees a friendly message. Serve stale cache over errors where safe. Show clear status and retry guidance; never show raw stack traces.

## Release safety
Feature flags, canary/blue-green deploys, automatic rollback on error spike, backward-compatible DB migrations (expand/contract), no deploys on Friday evening without monitoring. See `devops-cicd.md`.
