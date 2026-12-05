# Security

## Contents
- Mindset and priorities
- Secrets
- Authentication and sessions
- Authorization
- Injection and input handling
- Web-specific
- API and infra
- Dependencies and supply chain
- Data protection
- Severity guidance

## Mindset
Think like an attacker with a browser and curiosity, not a nation-state. Most real breaches of small projects come from: leaked secrets, missing authorization checks, injection, unpatched dependencies, and misconfigured storage/databases exposed to the internet. Check those first. State clearly that this review is not a penetration test.

## Secrets
- Search for keys, tokens, passwords, private keys in code, config, `.env` committed, Docker files, CI files, and **git history** (`git log -p -S 'password'` style spot-checks).
- `.env` must be git-ignored; provide `.env.example` without values.
- Fix = rotate first, then relocate (env vars, platform secret store, Vault/Secrets Manager). Deleting from the latest commit does not un-leak.
- Frontend bundles must never contain server secrets; only public keys.

## Authentication and sessions
- Passwords hashed with argon2id, bcrypt, or scrypt. Never MD5/SHA1/plain SHA256, never reversible encryption.
- Login rate limiting and lockout/backoff; generic error messages (no user enumeration).
- Session/JWT: short-lived access tokens, refresh rotation, `HttpOnly; Secure; SameSite` cookies, server-side revocation path, no JWT in localStorage for sensitive apps, algorithm pinned (reject `none`), strong secret, expiry validated.
- Password reset: single-use, expiring, unguessable tokens; no account-existence leak.
- MFA available for admin accounts at least. Prefer a proven auth provider (Auth0, Clerk, Supabase Auth, Cognito, Keycloak) over hand-rolled auth for most projects; say why: auth is easy to get subtly wrong.

## Authorization (most common serious flaw)
- Every endpoint: authenticated? authorized for **this specific object**? Look for IDOR: `GET /orders/123` returning someone else's order because only login is checked.
- Check authorization on the server for every action, not by hiding buttons in the UI.
- Admin routes separated and protected; default deny.
- Multi-tenant apps: every query scoped by tenant; consider DB row-level security.

## Injection and input handling
- SQL: parameterized queries or ORM; flag string concatenation into queries.
- NoSQL operators injection (`{"$ne": null}`), command injection (`exec` with user input), path traversal (`../`), SSRF (server fetching user-supplied URLs), template injection, unsafe deserialization, XXE.
- File uploads: validate type by content, size limits, random filenames, store outside web root or in object storage, never execute.
- Validate with a schema at every trust boundary.

## Web-specific
- XSS: escape output; flag `dangerouslySetInnerHTML`, `innerHTML`, `v-html`, `|safe` with user data; add a Content-Security-Policy.
- CSRF: tokens or SameSite cookies for cookie-auth state changes.
- CORS: no `*` with credentials; allow-list origins.
- Headers: HSTS, X-Content-Type-Options, frame-ancestors/X-Frame-Options, Referrer-Policy. (helmet or equivalent)
- HTTPS everywhere, redirect HTTP, valid certs, secure cookie flags.
- Open redirects, clickjacking, subresource integrity for third-party scripts.

## API and infra
- Rate limiting and request size limits on all public endpoints, stricter on login, signup, password reset, search, and expensive operations.
- Pagination caps so one request cannot dump a table.
- Databases and caches (Postgres, Redis, Mongo, Elasticsearch) must not be open to the public internet; private network or allow-list, auth enabled.
- Cloud: no public storage buckets with private data, least-privilege IAM roles, no root keys, separate prod and dev credentials.
- Containers: non-root user, pinned base image, no secrets in image layers, minimal image.
- Error messages and debug mode: no stack traces or debug flags in production.
- Logging: no passwords, tokens, full card numbers, or personal data in logs.

## Dependencies and supply chain
- Run the ecosystem audit (`npm audit`, `pip-audit`, `cargo audit`, `govulncheck`, `bundler-audit`, OWASP dependency-check) and report only real, reachable issues, not noise.
- Lockfile committed; automated updates (Dependabot/Renovate); avoid abandoned packages and typosquat-looking names; pin CI actions to a commit SHA for sensitive pipelines.
- Beware of `postinstall` scripts from unknown packages.

## Data protection
- Encrypt in transit (TLS) and at rest (managed DB/disk encryption); encrypt especially sensitive fields.
- Minimize what is collected; define retention and deletion.
- Backups encrypted and access-controlled.
- Payments: use the provider's hosted fields (Stripe Elements etc.) so card numbers never touch your server; verify webhook signatures.

## Severity guidance
Critical: committed live secrets, auth bypass, SQL injection, public DB, remote code execution paths. High: IDOR, stored XSS, missing rate limit on login, weak password hashing, vulnerable dependency that is reachable. Medium: missing headers, verbose errors, weak session config. Low: hardening extras.
For anything involving payments, health, children, or other regulated data, recommend a professional security audit in the report.
