# Project Doctor

An AI skill for Claude that gives your whole project a check-up, from a single risky line of code up to architecture, scaling, deployment and UX, and **explains why each problem matters and what happens if you do not fix it**.

Built for solo developers and freelancers who want big-company standards without big-company experience.

## What it does

| Mode | Use it when | You get |
|---|---|---|
| **Audit** | You have an existing project | Technical report: findings with `file:line`, why it matters, consequences, fixes, effort |
| **Blueprint** | You are about to start a project | Stack, architecture, scaling plan and production checklist chosen for your stage |
| **Handover** | You are delivering to a client | README, env docs, runbook, ownership and acceptance checklists |
| **Client report** | The client is not technical | A 1-3 page plain-language summary framed as business risk |
| **Quick scan / Focus** | Short on time, or one topic | Top 10 findings, or only e.g. security + scaling |

It covers: bugs and code quality, security, performance, **scalability (1M+ users, traffic, sessions, load, capacity)**, reliability and crash recovery, architecture and patterns, CI/CD, observability, UX/UI and accessibility, privacy and licenses, cost estimates, and feature ideas.

### Principles
- **Stage-aware**: prototype, launch, growth or scale. It will not tell a weekend project to adopt Kubernetes, and it tells you what breaks first as you grow.
- **Evidence first**: every finding cites a file and line, and is labelled Confirmed, Risk or Suggestion.
- **Honest about scale**: capacity is estimated with stated assumptions, and a load-test script is generated so you can measure instead of guess.
- **Client-safe**: runs locally, never prints secrets (shows `sk_l****`), and says plainly when a professional security or legal review is needed.

See [`assets/example-report.md`](assets/example-report.md) for a real output.

## Install

### Claude Code (recommended: it can read your whole codebase)
```bash
# personal skill, available in every project
git clone https://github.com/<your-username>/project-doctor ~/.claude/skills/project-doctor

# or only for one project
git clone https://github.com/<your-username>/project-doctor .claude/skills/project-doctor
```
Restart Claude Code. Then, inside your project, just ask:

> Audit this project and tell me if it is ready for real users.

### claude.ai
Download the latest `project-doctor.skill` from the Releases page, then Settings > Capabilities > Skills > Upload. Upload your project files or a zip in the chat.

## Example prompts
- "Run a full audit of this project and give me the top 10 problems first."
- "Will this handle 1 million users? What breaks first and what do I do about it?"
- "Security and scaling only, this is a client project handling payments."
- "I'm starting a booking app for a client. Blueprint it for me."
- "Turn the audit into a summary my client can understand."
- "Prepare the handover pack for this project."
- "The site is slow or crashed, help me triage."
- "What features could make this product better?"

## What's inside
```
SKILL.md              workflow brain (short; loads references on demand)
references/           deep checklists per domain, loaded only when relevant
scripts/scan_project.py   read-only local scanner (stack, hygiene, secret and risk leads)
scripts/gen_loadtest.py   generates k6 load tests for staging
examples/make_fixture.py  builds a flawed sample project to try the skill on
evals/                test cases with graders
assets/example-report.md  sample output
```

## Try it on the sample project
```bash
python examples/make_fixture.py /tmp/flawed-shop-api
python scripts/scan_project.py /tmp/flawed-shop-api
```
Then ask Claude to audit `/tmp/flawed-shop-api`.

## Scanner
```bash
python scripts/scan_project.py <path> [--json] [--max-files N]
```
Read-only, offline, Python 3.8+ standard library only. Findings are *leads* that Claude verifies in the code. Secret values are always redacted.

## Load tests
```bash
python scripts/gen_loadtest.py --base-url https://staging.example.com --routes /,/api/items --type load --peak-vus 100
k6 run loadtest.js
```
Only test systems you own or are authorized to test, preferably staging.

## Limits
Project Doctor reads code and configuration; it cannot see production traffic, your cloud console, or secrets stored elsewhere. It is **not** a penetration test, legal advice or compliance certification. For payments, health data, children's data or regulated industries, get professional review.

## Contributing
Issues and pull requests are welcome, especially new stack checklists in `references/stacks.md` and new eval cases.

## License
MIT
