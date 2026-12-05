# Performance

## Contents
- Method: measure, find the bottleneck, fix
- Database
- Backend/API
- Frontend and Core Web Vitals
- Caching
- Quick wins ranked

## Method
Performance work without measurement is guessing. Order: (1) find what is slow with evidence (profiler, slow-query log, `EXPLAIN ANALYZE`, browser Performance/Lighthouse), (2) fix the biggest bottleneck, (3) measure again. When you can only read code, say which patterns are *likely* slow and label them Risk, and tell the user how to measure.

## Database (where most slowness lives)
- **N+1 queries**: a loop that runs one query per item. Look for queries inside loops, ORM lazy loading in serializers. Fix with joins, eager loading (`include`, `select_related`, `joinedload`), or batch `IN (...)` queries. Why it matters: 100 items = 101 round trips; latency grows linearly with data.
- **Missing indexes**: columns used in `WHERE`, `JOIN`, `ORDER BY` on large tables. Check foreign keys, lookup fields (email, slug, user_id, status, created_at). Composite index order matters (equality columns first, range last). Verify with `EXPLAIN` showing seq scan on big tables. Warn about over-indexing (slows writes).
- **Unbounded queries**: no `LIMIT`, `SELECT *` of wide rows, returning whole tables to the client. Require pagination (cursor/keyset beats OFFSET at depth).
- **Transactions**: long-held transactions block others; missing transactions cause partial writes. Keep short; no network calls inside them.
- **Connection management**: no pooling, or pool too large (each Postgres connection costs memory; use PgBouncer at scale). Serverless + direct DB connections exhausts connections.
- **Heavy reports on the primary DB**: move to a read replica, materialized view, or precomputed table.
- **Data types and schema**: text where enum/int fits, missing constraints, JSON blobs used as relational data, no migrations tracked.
- **Full-text search via `LIKE '%x%'`**: use DB full-text or a search engine when data grows.
- **Write amplification**: updating counters on hot rows (lock contention); use batched or async counters.

## Backend/API
- Synchronous slow work in the request path (sending email, image processing, PDF, third-party calls) belongs in a background queue; the user gets a fast response.
- Sequential awaits that could run in parallel (`Promise.all`, `asyncio.gather`).
- Missing timeouts on outbound calls (one slow dependency stalls all workers).
- Large payloads: no compression (gzip/brotli), over-fetching fields, no ETag/conditional requests.
- CPU-bound work on the main event loop (Node) or in async handlers (Python): offload to workers.
- Memory: loading entire files/result sets into memory; stream instead.
- Cold starts and serverless limits when relevant.
- Regex with catastrophic backtracking on user input.

## Frontend and Core Web Vitals
Targets (good): LCP under 2.5 s, INP under 200 ms, CLS under 0.1. Check:
- Bundle size: whole-library imports (lodash, moment, icon packs), no code splitting/lazy routes, duplicate dependencies. Suggest bundle analyzer.
- Images: unoptimized sizes, no modern formats (WebP/AVIF), missing `width/height` (causes layout shift), no lazy loading below the fold, no responsive `srcset`.
- Render blocking: large CSS/JS in head, third-party scripts (analytics, chat widgets) loaded eagerly, web fonts without `font-display: swap`.
- Rendering: unnecessary re-renders (React: unstable props, missing memoization only where measured), huge lists without virtualization, layout thrash.
- Network: no CDN, no HTTP caching headers on static assets (fingerprinted files should be `immutable` long-cache), too many sequential requests (waterfalls), no preconnect to critical origins.
- SSR/SSG/ISR where content is mostly static and SEO matters.

## Caching (layered)
1. Browser/HTTP cache headers. 2. CDN for static assets and cacheable pages. 3. Application cache (Redis/memory) for expensive reads. 4. DB query cache/materialized views.
Rules: cache what is read often and changes rarely; define invalidation up front (TTL is the simplest); beware caching per-user data in shared caches; protect against cache stampede (locking or jittered TTL); never cache errors blindly. Say that cache invalidation is the hard part, so start with short TTLs.

## Quick wins ranked (typical value/effort)
1. Add missing DB indexes. 2. Fix N+1. 3. Paginate every list endpoint. 4. Compress and cache static assets via CDN. 5. Move slow work to a queue. 6. Optimize images. 7. Add timeouts. 8. Cache hot reads.
