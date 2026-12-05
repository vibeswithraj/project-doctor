# Architecture, patterns and system design

## Contents
- Review approach
- Right-sizing architecture
- Structure and boundaries
- Patterns and when to use them
- Anti-patterns
- API design
- Data design
- Architecture decision records
- Blueprint defaults

## Review approach
Draw the system from the code: clients, entry points, services, data stores, queues, third parties, and the arrows between them. Present a short text or Mermaid diagram in the report. Then ask: where does data flow, where does state live, what depends on what, what is the blast radius of each failure?

## Right-sizing architecture
Default recommendation for most solo and small-team projects is a **well-structured modular monolith**: one deployable, clear internal module boundaries, one primary database. It is simpler to build, test, debug, deploy, and cheaper to run. Split into services only when there is a concrete reason: independent scaling needs, separate team ownership, different tech requirements, or fault isolation. A distributed system multiplies failure modes (network, versioning, tracing, data consistency). Say so plainly.

## Structure and boundaries
- Separate by **feature/domain**, with layers inside: transport (routes/controllers) -> service/use-case (business rules) -> data access (repositories). Business logic must not live in controllers or UI components.
- Dependencies point inward: domain logic does not import framework or DB specifics.
- No circular dependencies; clear public interface per module.
- Config, secrets, and environment differences isolated in one place; 12-factor style.
- Shared code limited and deliberate; avoid a dumping-ground `utils`.
- Folder structure that a new developer can navigate in 10 minutes; README explains it.

## Patterns and when to use them
Only recommend a pattern if it solves a problem visible in the code.
- **Layered/Clean/Hexagonal**: when business rules must be testable apart from frameworks.
- **Repository**: when swapping or mocking data access matters; skip if the ORM already gives this.
- **Dependency injection**: testability and replaceable parts.
- **Queue + worker**: slow or retryable work (email, media, webhooks, reports).
- **Event-driven / pub-sub**: decoupled reactions to events; adds eventual consistency, use deliberately.
- **CQRS / event sourcing**: rarely justified for small projects; mention as late-stage option.
- **Saga/outbox**: multi-step workflows across services or "write DB then publish event" reliably (outbox).
- **Strategy/Adapter**: wrap third-party providers (payments, email, storage) so they can be swapped.
- **Cache-aside**, **circuit breaker**, **retry with backoff**, **bulkhead**, **idempotency key**, **feature flags**.
- **BFF / API gateway**: when multiple clients need different shapes, or to centralize auth/rate limiting.
- **Multi-tenancy**: choose shared-schema with tenant_id (cheap, needs strict scoping), schema-per-tenant, or DB-per-tenant (strong isolation, costly), based on client requirements.

## Anti-patterns to flag
God object/module; business logic in views; shared database between services; distributed monolith (services that must deploy together); premature microservices; "golden hammer" (one tool for everything); leaky abstractions; hard-coded dependencies; copy-paste configuration per environment; synchronous chains of many services; no versioning on public APIs; tight coupling to one vendor with no exit path (note, do not overreact); reinventing auth/crypto/queue/search.

## API design
Consistent resource naming and verbs; correct HTTP status codes; uniform error shape (`code`, `message`, `details`, request id); pagination, filtering, sorting standards; idempotency for POST that must not duplicate; versioning strategy; input/output schemas (OpenAPI) generated and published; consistent date/time (ISO 8601 UTC); backward-compatible changes; webhooks signed and retried; rate-limit headers.

## Data design
Normalize first, denormalize with evidence; constraints and foreign keys in the DB; migrations versioned in repo; soft delete vs hard delete decided consciously (privacy deletion requirements); audit trail for important changes; IDs that do not leak counts or enable guessing where it matters (UUIDv7/ULID); timestamps (`created_at`, `updated_at`); plan for data retention and archiving.

## Architecture decision records
Recommend a lightweight `docs/adr/` folder: one short file per significant decision (context, options, decision, consequences). It makes handover and future-you much easier.

## Blueprint defaults (adjust to constraints; explain reasons and alternatives)
- Web SaaS, solo/small team: modular monolith + PostgreSQL + managed hosting (PaaS or container platform) + managed auth + object storage + CDN + background jobs (when needed) + Sentry + CI/CD from day one.
- Content/marketing sites: static/SSG + headless CMS + CDN; no server to maintain.
- Mobile app: thin API + managed backend options (Supabase/Firebase) for MVP, with a plan for data export; push notifications, offline behavior, app store rules.
- Real-time: WebSockets/SSE with pub/sub backplane; consider managed realtime service first.
- Data/AI features: isolate behind a service boundary, queue long jobs, cache results, control per-user cost and abuse, log inputs/outputs carefully for privacy.
