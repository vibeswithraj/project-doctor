# Observability: logs, metrics, traces, alerts

## Contents
- Why it matters
- Logging
- Metrics
- Tracing
- Error tracking
- Alerting and on-call
- Dashboards
- Uptime and status
- Minimal setup by stage

## Why it matters
If you cannot see the system, every incident becomes guessing, and you learn about outages from angry users or clients. Observability turns "it is slow somewhere" into "this query on this endpoint got slow after this deploy."

## Logging
- **Structured JSON logs** with level, timestamp (UTC), service, environment, version, **request/correlation id**, user id (not PII), and error details.
- Levels used consistently (debug/info/warn/error); production defaults to info; no `console.log` noise.
- Never log secrets, tokens, passwords, full card numbers, or unnecessary personal data.
- Centralized and searchable (Loki, ELK/OpenSearch, Datadog, CloudWatch, Better Stack); retention and cost limits set; log rotation on VMs so disks do not fill.
- Log at boundaries: request in/out, outbound calls, job start/finish/failure, auth events, important business events.

## Metrics
- RED for services: **R**ate, **E**rrors, **D**uration (p50/p95/p99 latency, not averages).
- USE for resources: **U**tilization, **S**aturation, **E**rrors for CPU, memory, disk, network, DB connections, queue depth.
- Business metrics: signups, orders, payment failures; sudden drops often signal bugs before technical alarms do.
- Tools: Prometheus + Grafana, Datadog, Grafana Cloud, CloudWatch, platform built-ins.

## Tracing
Distributed tracing (OpenTelemetry) shows time per step across services and DB calls; valuable once there is more than one service or complex request paths. For a monolith, request timing logs and DB slow-query logs are often enough.

## Error tracking
Sentry (or similar) in backend **and** frontend/mobile: grouping, stack traces with source maps, release tagging, user/context (without PII). Alert on new error types and regressions. This is the single highest-value, lowest-effort addition for most projects.

## Alerting and on-call
- Alert on **symptoms users feel** (error rate, latency SLO burn, failed checkouts, queue backlog) rather than every cause.
- Each alert is actionable and links to a runbook; delete noisy alerts or people ignore all of them.
- Route to a channel people actually watch (phone push for critical, Slack/email for the rest). For solo projects, a phone-notifying uptime service is enough.
- Basic alerts: site down, error rate spike, p95 latency high, disk > 80%, DB connections near limit, queue backlog, certificate/domain expiring, backup failed, cost spike.

## Dashboards
One overview dashboard: traffic, error rate, latency percentiles, saturation, DB health, queue depth, deploy markers. Add per-feature dashboards later.

## Uptime and status
External uptime/synthetic checks (UptimeRobot, Better Stack, Checkly) hitting health and a key user journey from outside. A status page for client projects builds trust.

## Minimal setup by stage
- Prototype: error tracking + basic logs.
- Launch: + uptime monitor, structured logs with request ids, key alerts, deploy markers.
- Growth: + metrics and dashboards, slow query monitoring, SLOs, runbooks.
- Scale: + distributed tracing, anomaly detection, on-call rotation, capacity dashboards, incident process with post-mortems.
