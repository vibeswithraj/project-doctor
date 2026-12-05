# Code quality, bugs and tests

## Contents
- How to hunt bugs
- Checklist
- Complexity and structure
- Testing strategy
- Common bug patterns by language family

## How to hunt bugs
Reading every line is wasteful. Prioritize where bugs concentrate:
1. Money, auth, permissions, and data deletion code.
2. Code touching the network, disk, or database (anything that can fail).
3. Boundaries: user input, API responses, file parsing, date/time, currency, encoding.
4. Concurrency: shared mutable state, async without await, race conditions, double-submit.
5. Code that changes a lot (`git log --stat`, most-edited files) and code with no tests.

For each suspected bug, trace inputs to the failure. If you cannot construct a triggering input, label it Risk, not Confirmed.

## Checklist
- **Error handling**: empty catch blocks, swallowed promises (`.catch(()=>{})`), errors returned as success, generic 500s leaking stack traces, missing handling of timeouts/network failure.
- **Null and undefined**: unchecked optional values, array index assumptions, `.find()` result used without check.
- **Async**: missing `await`, `forEach` with async callbacks, unhandled promise rejections, fire-and-forget that should be awaited.
- **Resource leaks**: unclosed files/DB connections/streams, listeners and timers never removed, unbounded caches or arrays.
- **Input validation**: no schema validation at the boundary (use zod/pydantic/joi/class-validator), trusting client-side validation.
- **Time**: local time vs UTC, DST, `new Date()` parsing, timezone stored without zone, expiry computed in wrong unit.
- **Money and numbers**: floats for currency (use integer minor units or decimal), rounding, integer overflow, division by zero.
- **Idempotency**: payment/webhook/email handlers that cause duplicates on retry.
- **Dead code and duplication**: unused exports, copy-pasted logic that will diverge, commented-out blocks.
- **Magic values**: hard-coded URLs, IDs, limits, and secrets that belong in config.
- **Dependencies**: unused, duplicated, abandoned (no release in 2+ years), pinned to `latest`, no lockfile committed.

## Complexity and structure
Flag, with evidence: functions over ~50 lines or with deeply nested branching, files over ~500 lines mixing concerns, circular imports, "god" classes/modules, business logic inside route handlers or UI components, and global mutable state. Explain the cost: each one makes the next bug harder to find and the next feature slower. Recommend extracting by responsibility, not by line count alone.

## Testing strategy
Evaluate the existing tests for value, not just count.
- Is the **core business logic** covered (pricing, permissions, state transitions)?
- Are there tests for the failure paths, not only the happy path?
- Is there at least one end-to-end test of the main user journey?
- Do tests run in CI and block merges?
- Are tests deterministic (no real network, fixed clocks)?

Recommended shape for solo projects: many fast unit tests on logic, a moderate number of integration tests (API + real test DB), and a few end-to-end tests (Playwright/Cypress) for the money paths. Coverage percent is a weak signal; untested payment code at 90% overall coverage is still a gap. Suggest characterization tests before refactoring untested code.

## Common bug patterns by language family
- **JavaScript/TypeScript**: `==` coercion, `parseInt` without radix, mutation of props/state, stale closures in React hooks, missing dependency arrays, `any` spreading, unhandled rejections, prototype pollution via merge.
- **Python**: mutable default arguments, bare `except:`, late-binding closures in loops, naive datetimes, blocking calls inside async code, `==` vs `is`.
- **Java/Kotlin/C#**: unclosed resources (use try-with-resources/using), null returns, equals/hashCode mismatch, thread-unsafe singletons, N+1 from lazy loading.
- **Go**: ignored `err`, goroutine leaks, loop variable capture (pre-1.22), data races on maps, missing `context` cancellation.
- **PHP**: loose comparison, unescaped output, `include` of user input, missing prepared statements.
- **SQL (any)**: missing transactions around multi-step writes, `SELECT *`, missing `LIMIT`, implicit type casts defeating indexes.
