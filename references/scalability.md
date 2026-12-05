# Scalability and the "1M users" question

## Contents
- Principles and honesty
- Back-of-envelope capacity math
- What usually breaks first (in order)
- Scaling playbook by stage
- Stateless design and sessions
- Database scaling ladder
- Traffic, network, load balancing, CDN
- Rate limiting and protecting the system
- Server load, resources and capacity planning
- Load testing
- Cost at scale

## Principles
- Scale by **removing bottlenecks in order**, not by adopting a big architecture. A well-indexed Postgres on a good VM serves far more than most people expect (thousands of requests/second for typical CRUD).
- Complexity is a cost. Microservices, Kubernetes, sharding and multi-region are late-stage tools. Recommend them only with a concrete trigger.
- Real capacity is **measured**, not computed. Give estimates as ranges with assumptions, then recommend a load test.
- "1M users" is ambiguous. Always clarify: registered, monthly active, daily active, or **concurrent**? Those differ by 100-1000x.

## Back-of-envelope capacity math
State every assumption in a table. Template:

```
Registered users:            1,000,000
Daily active (DAU) ~ 10-20%: 150,000
Requests per active user/day: 50 (adjust per app type)
Requests/day:                7,500,000
Average RPS = /86,400:       ~87 rps
Peak factor (x3 to x10):     ~260-870 rps  <- design for peak
Concurrent users (rough):    DAU x 5-10% = 7,500-15,000
Read:write ratio:            e.g. 90:10 -> 780 read rps, 90 write rps at peak
Avg response size:           50 KB -> bandwidth = rps x size = ~13-43 MB/s at peak
DB queries per request:      5 -> 1,300-4,300 queries/s at peak (before caching)
Storage growth:              rows/day x row size x retention
```
Then compare to known orders of magnitude: one well-tuned app instance handles roughly 100-1,000+ simple rps depending on stack and work per request; one Postgres primary handles a few thousand simple queries/s, far fewer for heavy ones; Redis handles 50k+ ops/s. Present these as rough rules of thumb to verify, never as guarantees.

Real-time apps (chat, games, live feeds) differ: size by **concurrent connections** (WebSockets: memory per connection, fan-out cost), not requests/day.

## What usually breaks first (check in this order)
1. **Database**: missing indexes, N+1, connection exhaustion, slow queries, lock contention.
2. **Single instance**: one server = single point of failure and a ceiling; app holds state in memory/local disk.
3. **Synchronous slow work** in requests: email, uploads, third-party APIs; thread/worker starvation.
4. **Third-party limits**: payment/email/SMS/API rate limits and quotas.
5. **Unbounded growth**: logs filling disk, tables without retention, caches without eviction, queues without limits.
6. **Hot spots**: one popular row/key/endpoint (counters, "trending", leaderboards).
7. **Network and bandwidth**: large payloads, no CDN.
8. **Thundering herd**: cache expiry or deploy restart causing a stampede on the DB.
9. **Observability gap**: you cannot find the bottleneck because nothing is measured.

## Scaling playbook by stage
| Stage | Do | Do not yet |
|---|---|---|
| Prototype <100 | Correct code, indexes on key lookups, one small VM or PaaS, backups | Microservices, queues, caches |
| Launch ~1K | Monitoring, error tracking, CI/CD, daily backups tested, health checks, HTTPS, rate limit auth routes | Sharding, multi-region |
| Growth ~100K | Run 2+ app instances behind a load balancer, managed DB with pooling, Redis cache, background job queue, CDN, read replica for heavy reads, autoscaling, load tests, slow-query review | Premature service splitting |
| Scale 1M+ | Horizontal autoscaling, replicas + partitioning, queues/event streams for async flows, rate limiting and load shedding, multi-AZ, caching tiers, DB sharding only if a single primary truly cannot cope, capacity planning, SLOs, chaos/failure testing, cost controls, maybe multi-region | Rewriting for fashion |

For every scaling finding, include "breaks first at ~N users" with the reasoning (e.g. "pool of 20 connections, 50 ms queries: ~400 queries/s ceiling -> roughly 100 rps at 4 queries per request").

## Stateless design and sessions
- Instances must be interchangeable: no user state in process memory, no uploads on local disk, no in-process cron that would run N times.
- **Sessions**: options are signed JWT/stateless tokens (scales easily, harder to revoke) or server-side sessions in Redis/DB (easy revoke, adds a lookup). Do not use in-memory sessions or sticky sessions as the scaling plan. Plan Redis HA or fallback behavior; decide what happens to logged-in users if Redis dies.
- Files: object storage (S3/GCS/R2) + CDN. Config via env. Scheduled jobs: one scheduler or distributed lock.
- WebSockets: shared pub/sub backplane (Redis/NATS) so any instance can reach any user.

## Database scaling ladder (climb only when measured need)
1. Fix queries and indexes. 2. Connection pooling. 3. Bigger machine (vertical, cheap and effective). 4. Cache reads. 5. Read replicas (mind replication lag: read-your-own-writes). 6. Move heavy analytics off the primary. 7. Partition big tables (time-based). 8. Archive/delete old data. 9. Shard or move hot domains to specialized stores. Also: schema migrations that lock big tables, online migration patterns (add nullable column, backfill, then constrain).
Pick SQL by default; choose NoSQL for a stated access pattern, not fashion.

## Traffic, network, load balancing, CDN
- Load balancer (managed ALB/Cloudflare/nginx) with health checks, connection draining, and timeouts; TLS terminated at the edge.
- CDN in front of static assets and, where possible, cacheable HTML/API responses; reduces origin load dramatically.
- Autoscaling on CPU/RPS/queue depth with min instances >= 2 (multi-AZ) and sane max (cost cap). Warm-up time matters for spikes.
- Network: keep app and DB in the same region/zone; avoid chatty cross-region calls; keep-alive and HTTP/2; compression.
- DNS: low TTL before migrations; DDoS protection (Cloudflare/Shield) and WAF for public apps.

## Rate limiting and protecting the system
- Limit per IP and per user/API key; stricter on login/signup/reset/search/expensive endpoints; return 429 with `Retry-After`.
- Backpressure and **load shedding**: reject early with a clear error rather than melt down; bounded queues; request timeouts.
- Circuit breakers and bulkheads around third-party dependencies; fallback or degraded mode.
- Idempotency keys for retried writes. Exponential backoff with jitter for retries (without it, retries become a DDoS on yourself).
- Queue consumers sized to downstream limits; dead-letter queues.

## Server load, resources and capacity planning
- Watch the four golden resources per instance: CPU, memory, disk I/O, network; plus saturation signals (load average, queue depth, GC pauses, event-loop lag, connection pool wait).
- Keep steady-state CPU around 40-60% so spikes have headroom; memory leaks show as a sawtooth that climbs.
- Define SLOs (e.g. 99.9% of requests under 500 ms, 99.9% availability) and an error budget; alert on SLO burn, not on every blip.
- Capacity plan: current peak x growth x safety factor (1.5-2x); revisit quarterly or before launches/marketing campaigns.

## Load testing
Generate scripts with `python scripts/gen_loadtest.py --base-url <url> --routes <paths>` (k6). Test types: smoke (works at all), load (expected peak), stress (find the breaking point), spike (sudden surge), soak (hours, finds leaks). Test a **staging** environment with production-like data volume, never production without care, and never someone else's system. Record p50/p95/p99 latency, error rate, and resource usage at each step; the first resource to saturate is the bottleneck.

## Cost at scale
Estimate monthly infra cost per stage (see `compliance-cost.md`) and show where cost grows linearly (compute, bandwidth) versus stepwise (DB tier, replicas). Recommend cost alarms.
