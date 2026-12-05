# DevOps, CI/CD and deployment

## Contents
- What "smooth deployment" means
- Repository hygiene
- CI pipeline
- CD and environments
- Containers and IaC
- Database migrations
- Rollback and release strategies
- Secrets and config in pipelines
- Minimal good pipeline for a solo developer
- Example GitHub Actions workflow

## What "smooth deployment" means
Anyone can ship a tested change to production in minutes, safely, with one action, and undo it just as fast. Manual FTP/SSH-and-pray deploys are the main thing to replace.

## Repository hygiene
- `.gitignore` correct (env files, build output, secrets, OS files); lockfile committed.
- README with setup in under 10 minutes; `.env.example`; `CONTRIBUTING`/dev scripts (`make dev`, `npm run dev`); LICENSE.
- Branching: trunk-based or simple feature branches + PR; protected main branch; required checks; conventional commits optional but helpful for changelogs.
- Pre-commit hooks for format/lint/secret scanning (gitleaks).
- No large binaries in git; use LFS or object storage.

## CI pipeline (runs on every push/PR)
Order from fast to slow so failures show early:
1. Install with cache (frozen lockfile). 2. Lint + format check. 3. Type check. 4. Unit tests. 5. Build. 6. Integration/e2e tests (service containers for DB). 7. Security: dependency audit, secret scan, SAST (CodeQL/semgrep), container scan. 8. Publish artifacts/images.
Flag: no CI at all; CI that is allowed to fail; flaky tests ignored; no caching (slow pipelines get skipped); tests that need real production services.

## CD and environments
- At least **dev/local, staging, production**; staging mirrors production (same DB engine/version, similar config, realistic data volume, anonymized).
- Automatic deploy to staging on merge; production deploy by approval or tag; deploys are the same artifact promoted, not rebuilt.
- Environment parity and config via env vars; no `if (env === 'prod')` scattered through code.
- Post-deploy smoke test and automatic rollback on failing health check.
- Preview deployments per PR (Vercel/Netlify/Render/Fly) are great for client review.

## Containers and IaC
- Dockerfile: multi-stage, pinned base image, non-root, `.dockerignore`, healthcheck, small image, no secrets baked in.
- `docker-compose` for local parity (app + DB + cache).
- Infrastructure as code (Terraform/Pulumi/CDK/Bicep) once there is more than one environment or more than a couple of resources, so infrastructure is reviewable and reproducible. For tiny projects, documented PaaS settings are acceptable; say so.
- Kubernetes only when you need it (many services, team scale, autoscaling complexity). Managed container platforms (Cloud Run, ECS Fargate, Fly, Render, Railway) cover most needs with far less ops.

## Database migrations
Versioned migration files in the repo, run automatically as a deploy step; never hand-edit prod schema. Use expand/contract: add nullable column -> deploy code that writes both -> backfill -> switch reads -> drop old. Avoid long table locks (concurrent index creation). Take a backup or snapshot before risky migrations. Test migrations on a copy of production-sized data.

## Rollback and release strategies
- Keep the previous version deployable; one-command rollback documented and rehearsed.
- Strategies by maturity: rolling update -> blue/green -> canary with automatic metrics checks. Feature flags decouple deploy from release.
- Zero-downtime requires: health checks/readiness, graceful shutdown, backward-compatible migrations, connection draining.

## Secrets and config in pipelines
Use the CI provider's encrypted secrets or OIDC federation to cloud (no long-lived cloud keys); least privilege deploy credentials; separate prod secrets; never echo secrets in logs; pin third-party actions by SHA for sensitive repos; require approval for prod environment.

## Minimal good pipeline for a solo developer
Lint + test + build on every PR; deploy to staging on merge to main; manual approve -> production; Sentry release tracking; uptime check; weekly dependency updates through Dependabot. That alone beats most projects.

## Example GitHub Actions workflow (adapt to the stack)
```yaml
name: ci
on:
  pull_request:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env: { POSTGRES_PASSWORD: test }
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready" --health-interval 5s --health-retries 10
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: 20, cache: npm }
      - run: npm ci
      - run: npm run lint
      - run: npm run typecheck
      - run: npm test
        env:
          DATABASE_URL: postgres://postgres:test@localhost:5432/postgres
      - run: npm run build
      - run: npm audit --audit-level=high
```
Pin action versions (ideally by commit SHA) and adjust runtime versions to the project.
