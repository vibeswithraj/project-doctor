# Stack-specific checks

Use after detecting the stack. Read only the sections that apply.

## Contents
Node/Express/Nest · Next.js/React · Python (Django/FastAPI/Flask) · Java/Spring · .NET · Go · PHP/Laravel · Ruby/Rails · Mobile (React Native/Flutter/native) · Databases · Docker/Kubernetes · Serverless/BaaS

## Node.js / Express / NestJS
Single-threaded event loop: no CPU-heavy or sync fs/crypto work in handlers; use worker threads/queues. `helmet`, `cors` allow-list, `express-rate-limit`, body size limits, central error middleware, async error handling (Express 4 does not catch async rejections without a wrapper), graceful shutdown on SIGTERM, `NODE_ENV=production`, `process.on('unhandledRejection')` policy, cluster/PM2 or containers for multi-core, pino for logging, validation via zod/class-validator, ORM pooling configured.

## React / Next.js
Hooks: dependency arrays, stale closures, effects that should be derived state, key props, avoid fetch-in-effect waterfalls (use React Query/SWR/server components). Next.js: server vs client component boundaries, secrets never in `NEXT_PUBLIC_*`, `next/image`, caching and revalidation strategy, route handlers authorization, middleware auth not the only check, ISR/SSG where possible, error.tsx/loading.tsx, bundle analysis, security headers in config. State management proportional to need.

## Python: Django / FastAPI / Flask
Django: `DEBUG=False`, `ALLOWED_HOSTS`, `SECRET_KEY` from env, `select_related/prefetch_related`, migrations, CSRF, `CONN_MAX_AGE`/pooling, Celery for background, DRF permissions and throttling, admin exposure, static files via CDN/whitenoise. FastAPI: async correctness (no blocking calls in async def), Pydantic validation, dependency injection for auth/DB sessions, session lifecycle, uvicorn/gunicorn workers sizing, CORS config. Flask: app factory, blueprints, production WSGI server, no debug mode, SQLAlchemy session scoping.

## Java / Spring Boot
Actuator health endpoints secured, connection pool (HikariCP) sizing, N+1 from JPA lazy loading, `@Transactional` boundaries and self-invocation pitfalls, DTOs not entities in APIs, profiles per environment, thread pool/virtual threads, JVM memory flags and GC in containers, Spring Security config reviewed (CSRF, CORS, method security), Flyway/Liquibase.

## .NET
Async all the way (no `.Result`/`.Wait()`), EF Core N+1 and tracking (`AsNoTracking`), DI lifetimes, middleware ordering, configuration/user-secrets, health checks, rate limiting middleware, minimal APIs authorization, HttpClientFactory.

## Go
Always handle `err`; `context` propagation and cancellation; goroutine leak and race checks (`go test -race`); `http.Server` timeouts set (default has none); DB pool settings; graceful shutdown; structured logging; avoid global state.

## PHP / Laravel
Prepared statements/Eloquent, mass-assignment guards, `APP_DEBUG=false`, `APP_KEY` secret, queues and horizon, `php artisan optimize` caches, N+1 via `with()`, policies/gates for authorization, validation with Form Requests, storage permissions, opcache.

## Ruby / Rails
Strong parameters, N+1 (Bullet gem), background jobs (Sidekiq) idempotency, `force_ssl`, credentials management, Brakeman scan, db indexes on foreign keys, caching fragments.

## Mobile (React Native, Flutter, native iOS/Android)
Secure storage for tokens (Keychain/Keystore, not AsyncStorage), certificate pinning where warranted, offline and flaky-network handling, API version compatibility and force-update path, deep link validation, crash reporting, app size, startup time, permissions requested minimally with rationale, store policy and privacy labels, push notification setup, staged rollout, obfuscation settings, backwards compatible APIs because old app versions live for years.

## Databases
PostgreSQL: indexes, `EXPLAIN`, vacuum/bloat, pooling (PgBouncer), `pg_stat_statements`, PITR backups. MySQL: engine/charset (utf8mb4), indexes, slow query log. MongoDB: schema design for access patterns, indexes, unbounded arrays, auth + network exposure. Redis: eviction policy, persistence expectations, not a primary store by accident, auth, memory limits. SQLite: great for small apps, single writer, WAL mode, backups; not for multi-instance writes.

## Docker / Kubernetes
Resource requests/limits, liveness/readiness probes, rolling update strategy, PodDisruptionBudgets, HPA, secrets management (not plain ConfigMaps), network policies, image provenance, namespaces per env, avoid `latest` tags. Recommend managed container platforms before self-managed clusters for small teams.

## Serverless / BaaS (Lambda, Vercel functions, Firebase, Supabase)
Cold starts, execution time limits, DB connection exhaustion (use pooler/proxy/HTTP drivers), per-invocation cost surprises, vendor lock-in and exit plan, security rules (Firebase rules / Supabase RLS **must** be configured; default-open rules are a Critical finding), function timeouts and idempotency, local dev parity, observability across functions.
