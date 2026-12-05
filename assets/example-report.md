# Example output: Project Health Report

> This is a real run of Project Doctor on a small deliberately flawed Node/Express sample ("shop-api", 5 files).
> It shows the format you get. Secret values are redacted exactly as the skill does.

**Stage assumed:** Prototype heading to Launch · **Stack:** Node.js, Express, MySQL, Stripe · **Mode:** Full audit
**Not reviewed:** production infrastructure, git history, real traffic data.

## Verdict
**Score: 14/100. Not ready for real users.** Live payment and database credentials are committed in the code, any visitor can read any customer's order, and the login route cannot work at all. Fix the three Critical items first; each takes under an hour.

## Fix these first
1. **SEC-01** Rotate and remove committed secrets (Stripe live key, AWS key, DB password).
2. **SEC-02** Close the SQL injection and missing authorization on `/orders/:id`.
3. **BUG-01** Repair `/login` (it crashes, never responds, and logs passwords).

## What is done well
- Clear separation of the DB module from the routes (`src/db.js`).
- Uses a managed payment provider (Stripe) instead of handling card data.

## Findings (excerpt)

```
[SEC-01] Live secrets committed to the repository      Severity: Critical   Tag: Must-fix-before-launch
Kind: Confirmed        Where: src/config.js:1-2, src/db.js:2, .env:1
What's wrong:      A Stripe live key (sk_l****), an AWS key id (AKIA****) and the production DB password (Sup3****) are hard-coded; .env exists and there is no .gitignore.
Why it matters:    Anything in a repository is readable by everyone who ever gets a copy: collaborators, leaked laptops, backups, CI logs. Deleting the line later does not remove it from git history.
If you ignore it:  Someone can charge or refund through your Stripe account, read or delete the whole database, and run up cloud bills. For a client this is a breach you are responsible for.
How to fix:        1) Rotate all three credentials now. 2) Read them from environment variables. 3) Add .gitignore with .env. 4) Add .env.example. 5) Add gitleaks as a pre-commit hook.
Effort: S
```

```
[SEC-02] Any visitor can read any order, and the query is injectable   Severity: Critical   Tag: Must-fix-before-launch
Kind: Confirmed        Where: src/routes/orders.js:7-12
What's wrong:      No login or ownership check, and the id is concatenated into SQL ("... WHERE id = " + req.params.id).
Why it matters:    (a) Without an ownership check, changing 123 to 124 in the URL shows another customer's order (an "IDOR"). (b) Concatenated SQL lets an attacker append their own SQL (e.g. dump the users table).
If you ignore it:  Customer names, addresses and order history can be downloaded by a script in minutes.
How to fix:        db.query('SELECT id,total,status FROM orders WHERE id = ? AND user_id = ?', [id, req.user.id]); require authentication middleware on the route; handle `err`.
Effort: S
```

```
[BUG-01] Login route crashes and never responds   Severity: High   Tag: Must-fix-before-launch
Kind: Confirmed        Where: src/routes/orders.js:20-25
What's wrong:      `localStorage` does not exist on a server (ReferenceError), no body parser is registered so req.body is undefined, no response is ever sent, the MD5 hash is computed but never compared, an empty catch hides errors, and line 24 logs the plaintext password.
Why it matters:    Login is the front door. MD5 is trivially reversible for passwords; logs are copied to many systems, so logged passwords leak widely.
If you ignore it:  Nobody can log in; once "fixed" naively, passwords remain crackable and sit in your logs.
How to fix:        app.use(express.json()); verify with argon2/bcrypt; issue an HttpOnly Secure cookie session; remove the log line; return proper 401/200 responses.
Effort: M
```

```
[PERF-01] N+1 queries and unbounded user list    Severity: High   Tag: Should-fix-soon
Kind: Confirmed        Where: src/routes/orders.js:13-19      Breaks first at: ~a few hundred users
What's wrong:      One query for all users, then one more per user for their orders; no auth, no pagination, SELECT * (may include password hashes).
Why it matters:    1,000 users means 1,001 queries per page view; latency grows with your data and one request can lock the DB.
If you ignore it:  The page that works with 10 test users times out at a few thousand, and also exposes every customer record publicly.
How to fix:        Require admin auth, paginate (LIMIT/cursor), select only needed columns, fetch orders with one JOIN or `WHERE user_id IN (...)`.
Effort: M
```

```
[REL-01] Single DB connection, no pool, connecting as root     Severity: High   Tag: Should-fix-soon
Kind: Confirmed        Where: src/db.js:2
What's wrong:      `createConnection` (one connection, despite the variable name `pool`) as the root user; if it drops, the app stays broken.
If you ignore it:  One dropped connection takes the whole API down until restart, and a SQL injection runs with full root power.
How to fix:        mysql.createPool({ connectionLimit: 10, ... }) with a least-privilege DB user.
Effort: S
```

Remaining findings in the full report: wide-open CORS (SEC-03), no rate limiting on login (SEC-04), no security headers (SEC-05), async `forEach` fires a DB update at import time (BUG-02), no tests, CI, lockfile, README or health check (OPS-01..05), no error tracking or structured logging (OBS-01).

## Scale analysis (assumption table abbreviated)
Target "1M users" interpreted as ~150K daily active, ~50 requests/user/day, peak factor x5: **about 430 requests/second at peak**. Today: one DB connection serialises queries, so a realistic ceiling is roughly 50-100 rps before queueing, and the N+1 route is far worse. **What breaks first:** (1) the single DB connection, (2) N+1 queries, (3) no indexes verified, (4) single server, (5) no rate limiting. None of the 1M-scale tools (queues, replicas, CDN) are needed yet; fix the basics first. Run `python scripts/gen_loadtest.py` against staging to measure, since real capacity is measured, not computed.

## Not needed yet
Kubernetes, microservices, sharding, multi-region. Add a Redis cache and read replica only once p95 latency or DB CPU shows the need (trigger: sustained DB CPU > 60% or p95 > 500 ms).

## Feature ideas (excerpt)
Order status emails (M, high value) · customer order history page with pagination (S) · admin dashboard (M) · Stripe webhook handling for failed payments (M).

## Roadmap
**This week:** SEC-01, SEC-02, BUG-01, add .gitignore. **This month:** pool + least-privilege DB user, pagination/N+1, CI + tests for orders/login, error tracking, rate limiting, helmet. **Later:** caching, CDN, load tests, staging environment.

## Limits of this review
Based on static reading of the repository. Not a penetration test; because this handles payments, get a professional security review before launch.

---

# Client summary (what you would hand to the client)

## Project Health Summary: Shop API  ·  Overall health: RED (14/100)
**In plain words:** the shop is not safe to open to real customers yet. The problems are fixable and mostly quick, but they must be done first.

**Working well:** payments go through a trusted provider, and the code is small and easy to change.

| Issue | Business risk | Urgency | Effort |
|---|---|---|---|
| Payment and database passwords are visible in the code | Someone could charge or refund through your payment account or copy your customer data | Before launch | Small |
| Anyone can view any customer's order by editing a number in the web address | Customer privacy breach; legal and reputation damage | Before launch | Small |
| Customers cannot currently log in | No customer can use the shop | Before launch | Medium |
| The customer list gets slower with each new customer | Site becomes slow or unavailable as you grow | Soon | Medium |
| Everything depends on one connection and one server | One hiccup takes the shop offline | Soon | Small |

**Ready for growth?** Today it would struggle beyond a few dozen simultaneous visitors. Reaching thousands is realistic after the fixes above; reaching hundreds of thousands needs additional steps we can plan once real usage appears.

**Next decisions for you:** approve the pre-launch fixes (about 2-3 days of work), and whether to add a monthly maintenance plan (updates, backups, monitoring).
