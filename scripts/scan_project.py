#!/usr/bin/env python3
"""
scan_project.py - read-only project reconnaissance for Project Doctor.

What it does (all local, nothing is uploaded, no code is executed):
  * detects languages, frameworks, databases, infra and CI
  * measures size, largest files, test presence
  * checks for missing project hygiene files (README, .gitignore, lockfile, CI, ...)
  * flags risky patterns with file:line (secrets are REDACTED, never printed)
  * lists dependency manifests and basic license hints

It produces LEADS for the reviewer to verify in the code, not final findings.

Usage:
  python scan_project.py <project-path> [--json] [--max-files N]
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", ".next", ".nuxt", "out",
    "__pycache__", ".venv", "venv", "env", ".tox", ".mypy_cache", ".pytest_cache",
    "target", "bin", "obj", ".gradle", ".idea", ".vscode", "coverage", ".cache",
    "Pods", ".dart_tool", ".terraform", "site-packages", "bower_components",
}
BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg", ".pdf", ".zip", ".gz",
    ".tar", ".woff", ".woff2", ".ttf", ".eot", ".mp4", ".mp3", ".mov", ".lock",
    ".class", ".jar", ".so", ".dll", ".exe", ".pyc", ".map", ".min.js", ".bin",
    ".sqlite", ".db", ".psd", ".ai", ".otf", ".avif", ".wasm",
}
LANG_BY_EXT = {
    ".py": "Python", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
    ".cjs": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java",
    ".kt": "Kotlin", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".cs": "C#", ".swift": "Swift", ".dart": "Dart", ".c": "C", ".cpp": "C++",
    ".vue": "Vue", ".svelte": "Svelte", ".sql": "SQL", ".sh": "Shell",
    ".html": "HTML", ".css": "CSS", ".scss": "CSS",
}
CODE_LANGS = {v for v in LANG_BY_EXT.values()} - {"HTML", "CSS", "SQL", "Shell"}

# (regex, label, severity-hint). Secret patterns are redacted on output.
SECRET_PATTERNS = [
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key id"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"), "Private key block"),
    (re.compile(r"ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"), "GitHub token"),
    (re.compile(r"sk_live_[A-Za-z0-9]{16,}"), "Stripe live secret key"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"AIza[0-9A-Za-z_\-]{35}"), "Google API key"),
    (re.compile(r"sk-[A-Za-z0-9]{32,}"), "API secret key (sk-...)"),
    (re.compile(r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|token|auth)\b\s*[:=]\s*['\"]([^'\"\s]{6,})['\"]"),
     "Hard-coded credential-like value"),
    (re.compile(r"(?i)(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp)://[^:\s/]+:([^@\s]{3,})@"),
     "Credentials inside connection string"),
]
ENV_SECRET = re.compile(r"^\s*[A-Za-z0-9_]*(?:PASSWORD|PASSWD|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY)[A-Za-z0-9_]*\s*=\s*['\"]?([^'\"\s#]{6,})", re.I)
PLACEHOLDER = re.compile(r"(?i)(example|changeme|your[_-]?|xxx|<.*>|\$\{|process\.env|os\.environ|getenv|dummy|placeholder|test|sample|\*\*\*)")

# (regex, label, why, applies-to-extensions or None)
RISK_PATTERNS = [
    (re.compile(r"\beval\s*\("), "eval() usage", "Executing dynamic code can allow code injection.", {".js", ".ts", ".jsx", ".tsx", ".py", ".php"}),
    (re.compile(r"dangerouslySetInnerHTML|\.innerHTML\s*=|v-html"), "Raw HTML injection point", "XSS risk if the value includes user input.", {".js", ".ts", ".jsx", ".tsx", ".vue", ".svelte"}),
    (re.compile(r"(?i)(?:execute|query|raw)\s*\(\s*[f\"'`].*(?:\+|\$\{|%s|\{).*(?:select|insert|update|delete)\b"), "Possible SQL built by string concatenation", "SQL injection risk; use parameterized queries.", None),
    (re.compile(r"(?i)(?:select|insert|update|delete)\b[^;\n]{0,80}[\"'`]\s*\+\s*\w+"), "SQL string concatenation", "SQL injection risk; use parameterized queries.", None),
    (re.compile(r"(?i)\b(?:md5|sha1)\s*\(|createHash\(\s*['\"](?:md5|sha1)['\"]|hashlib\.(?:md5|sha1)"), "Weak hash function", "Not safe for passwords; use argon2/bcrypt/scrypt.", None),
    (re.compile(r"(?i)cors\s*\(\s*\)|origin\s*:\s*['\"]\*['\"]|Access-Control-Allow-Origin['\"]?\s*[:,]\s*['\"]\*"), "Wide-open CORS", "Any website can call the API from a browser.", None),
    (re.compile(r"(?i)verify\s*=\s*False|rejectUnauthorized\s*:\s*false|InsecureSkipVerify\s*:\s*true"), "TLS verification disabled", "Allows man-in-the-middle attacks.", None),
    (re.compile(r"(?i)\bDEBUG\s*=\s*True\b|app\.run\([^)]*debug\s*=\s*True"), "Debug mode enabled", "Leaks internals and may allow code execution if it reaches production.", {".py", ".env"}),
    (re.compile(r"catch\s*\([^)]*\)\s*\{\s*\}|except\s*(?:\w+\s*)?:\s*pass\b|\.catch\(\s*\(\s*\)\s*=>\s*\{\s*\}\s*\)"), "Swallowed error (empty catch/except)", "Failures are silently hidden; bugs become hard to find.", None),
    (re.compile(r"(?i)select\s+\*\s+from"), "SELECT * query", "Over-fetching; breaks when schema grows.", None),
    (re.compile(r"\b(?:TODO|FIXME|HACK|XXX)\b"), "TODO/FIXME marker", "Known unfinished work.", None),
    (re.compile(r"console\.log\("), "console.log in code", "Noisy logs / potential data leakage in production.", {".js", ".ts", ".jsx", ".tsx"}),
    (re.compile(r"(?i)localStorage\.setItem\([^)]*(?:token|jwt|password|secret)"), "Token stored in localStorage", "Readable by any XSS; prefer HttpOnly cookies.", None),
    (re.compile(r"(?i)\bchmod\s+(?:-R\s+)?777\b"), "chmod 777", "World-writable permissions.", None),
    (re.compile(r"(?i)\.forEach\(\s*async"), "async callback inside forEach", "Promises are not awaited; errors and ordering are lost.", {".js", ".ts", ".jsx", ".tsx"}),
]

STACK_MARKERS = {
    "package.json": "Node.js", "requirements.txt": "Python", "pyproject.toml": "Python",
    "Pipfile": "Python", "go.mod": "Go", "Cargo.toml": "Rust", "pom.xml": "Java (Maven)",
    "build.gradle": "Java/Kotlin (Gradle)", "build.gradle.kts": "Java/Kotlin (Gradle)",
    "composer.json": "PHP", "Gemfile": "Ruby", "pubspec.yaml": "Dart/Flutter",
    "Package.swift": "Swift", "mix.exs": "Elixir",
}
DEP_HINTS = {
    "express": "Express", "next": "Next.js", "react": "React", "vue": "Vue", "svelte": "Svelte",
    "@nestjs/core": "NestJS", "fastify": "Fastify", "koa": "Koa", "react-native": "React Native",
    "django": "Django", "fastapi": "FastAPI", "flask": "Flask", "celery": "Celery",
    "spring-boot": "Spring Boot", "laravel/framework": "Laravel", "rails": "Rails",
    "prisma": "Prisma", "@prisma/client": "Prisma", "sequelize": "Sequelize", "typeorm": "TypeORM",
    "mongoose": "MongoDB (Mongoose)", "pg": "PostgreSQL", "psycopg2": "PostgreSQL", "asyncpg": "PostgreSQL",
    "mysql": "MySQL", "mysql2": "MySQL", "pymysql": "MySQL", "redis": "Redis", "ioredis": "Redis",
    "pymongo": "MongoDB", "sqlalchemy": "SQLAlchemy", "firebase": "Firebase", "@supabase/supabase-js": "Supabase",
    "stripe": "Stripe", "socket.io": "Socket.IO", "bullmq": "BullMQ", "bull": "Bull",
    "@sentry/node": "Sentry", "@sentry/react": "Sentry", "@sentry/nextjs": "Sentry", "sentry-sdk": "Sentry",
    "jest": "Jest", "vitest": "Vitest", "mocha": "Mocha", "pytest": "pytest", "cypress": "Cypress",
    "playwright": "Playwright", "@playwright/test": "Playwright", "helmet": "helmet",
    "express-rate-limit": "express-rate-limit", "zod": "zod", "joi": "joi", "pydantic": "pydantic",
    "winston": "winston", "pino": "pino", "bcrypt": "bcrypt", "argon2": "argon2", "jsonwebtoken": "JWT",
}

HYGIENE = [
    ("README", lambda f, d: any(n.lower().startswith("readme") for n in f), "No README: nobody can set up or understand the project."),
    ("LICENSE", lambda f, d: any(n.lower().startswith(("license", "licence", "copying")) for n in f), "No LICENSE file: usage rights are unclear."),
    (".gitignore", lambda f, d: ".gitignore" in f, "No .gitignore: secrets and build output may be committed."),
    (".env.example", lambda f, d: any(n in f for n in (".env.example", ".env.sample", ".env.template", "env.example")), "No .env.example: required configuration is undocumented."),
    ("CI config", lambda f, d: ".github/workflows" in d or ".gitlab-ci.yml" in f or "Jenkinsfile" in f or ".circleci" in d or "azure-pipelines.yml" in f or "bitbucket-pipelines.yml" in f, "No CI pipeline: nothing automatically tests or checks changes."),
    ("Dockerfile", lambda f, d: any(n.lower().startswith("dockerfile") for n in f), "No Dockerfile (optional; helps reproducible deploys)."),
    ("Tests", None, "No tests detected."),
    ("Lockfile", None, "No dependency lockfile: builds are not reproducible."),
]
LOCKFILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "poetry.lock", "Pipfile.lock",
             "uv.lock", "Cargo.lock", "go.sum", "composer.lock", "Gemfile.lock", "pubspec.lock"}


def redact(s: str) -> str:
    s = s.strip()
    return (s[:4] + "****") if len(s) > 4 else "****"


def iter_files(root: Path, max_files: int):
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            p = Path(dirpath) / fn
            yield p
            count += 1
            if count >= max_files:
                return


def is_text(p: Path) -> bool:
    if p.suffix.lower() in BINARY_EXT:
        return False
    try:
        with open(p, "rb") as fh:
            return b"\0" not in fh.read(2048)
    except OSError:
        return False


def parse_deps(root: Path):
    deps = set()
    pj = root / "package.json"
    if pj.exists():
        try:
            data = json.loads(pj.read_text("utf-8", "ignore"))
            for k in ("dependencies", "devDependencies"):
                deps.update((data.get(k) or {}).keys())
        except Exception:
            pass
    for name in ("requirements.txt",):
        rp = root / name
        if rp.exists():
            for line in rp.read_text("utf-8", "ignore").splitlines():
                m = re.match(r"\s*([A-Za-z0-9_.\-]+)", line)
                if m and not line.strip().startswith("#"):
                    deps.add(m.group(1).lower())
    pp = root / "pyproject.toml"
    if pp.exists():
        txt = pp.read_text("utf-8", "ignore")
        for m in re.finditer(r'["\']([A-Za-z0-9_.\-]+)\s*(?:[<>=!~\[].*?)?["\']', txt):
            deps.add(m.group(1).lower())
    for name in ("composer.json",):
        cp = root / name
        if cp.exists():
            try:
                data = json.loads(cp.read_text("utf-8", "ignore"))
                deps.update((data.get("require") or {}).keys())
            except Exception:
                pass
    return deps


def scan(root: Path, max_files: int):
    langs = Counter()
    loc = Counter()
    files_total = 0
    sizes = []
    top_names, top_dirs = set(), set()
    markers = []
    test_files = 0
    lockfiles = []
    findings = defaultdict(list)
    secrets = []
    env_files_tracked = []
    infra = []
    long_files = []

    for p in iter_files(root, max_files):
        rel = p.relative_to(root)
        files_total += 1
        parts = rel.parts
        if len(parts) == 1:
            top_names.add(parts[0])
        else:
            top_dirs.add(parts[0])
            if parts[0] == ".github" and len(parts) > 1 and parts[1] == "workflows":
                top_dirs.add(".github/workflows")
        name = p.name
        if name in STACK_MARKERS:
            markers.append(STACK_MARKERS[name])
        if name in LOCKFILES:
            lockfiles.append(name)
        low = name.lower()
        if low.startswith("dockerfile") or low in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"):
            infra.append(str(rel))
        if p.suffix in (".tf", ".tfvars") or name in ("serverless.yml", "serverless.yaml", "vercel.json", "netlify.toml", "fly.toml", "render.yaml", "Procfile", "app.yaml", "nginx.conf"):
            infra.append(str(rel))
        if re.search(r"(^|/)(__tests__|tests?|spec|e2e|cypress)(/|$)", str(rel).replace(os.sep, "/")) or re.search(r"(\.test\.|\.spec\.|_test\.|test_)", low):
            test_files += 1
        if name.startswith(".env") and name not in (".env.example", ".env.sample", ".env.template"):
            env_files_tracked.append(str(rel))
        try:
            size = p.stat().st_size
        except OSError:
            continue
        sizes.append((size, str(rel)))
        ext = p.suffix.lower()
        lang = LANG_BY_EXT.get(ext)
        if not is_text(p) or size > 1_500_000:
            continue
        try:
            text = p.read_text("utf-8", "ignore")
        except OSError:
            continue
        lines = text.splitlines()
        if lang:
            langs[lang] += 1
            loc[lang] += len(lines)
            if lang in CODE_LANGS and len(lines) > 500:
                long_files.append((len(lines), str(rel)))
        is_test_path = bool(re.search(r"(test|spec|mock|fixture|example|sample)", str(rel).lower()))
        for i, line in enumerate(lines, 1):
            if len(line) > 600:
                continue
            if name.startswith(".env") and name not in (".env.example", ".env.sample", ".env.template"):
                em = ENV_SECRET.match(line)
                if em and not PLACEHOLDER.search(em.group(1)):
                    secrets.append({"file": str(rel), "line": i, "type": "Secret-like value in .env file (must be git-ignored)",
                                    "preview": redact(em.group(1)), "in_test_or_example_path": is_test_path})
                    continue
            for rx, label in SECRET_PATTERNS:
                m = rx.search(line)
                if m:
                    value = m.group(1) if m.groups() else m.group(0)
                    if PLACEHOLDER.search(line) or PLACEHOLDER.search(value):
                        continue
                    secrets.append({"file": str(rel), "line": i, "type": label,
                                    "preview": redact(value),
                                    "in_test_or_example_path": is_test_path})
                    break
            if lang or ext in (".env", ".yml", ".yaml", ".json", ".toml") or name.startswith(".env"):
                for rx, label, why, exts in RISK_PATTERNS:
                    if exts is not None and ext not in exts and not name.startswith(".env"):
                        continue
                    if rx.search(line):
                        findings[label].append({"file": str(rel), "line": i, "why": why})

    # detect frameworks / libs
    deps = parse_deps(root)
    detected = sorted({DEP_HINTS[d] for d in deps if d in DEP_HINTS})
    stack_markers = sorted(set(markers))

    hygiene = []
    for label, fn, msg in HYGIENE:
        if label == "Tests":
            ok = test_files > 0
        elif label == "Lockfile":
            ok = bool(lockfiles) or not stack_markers
        else:
            ok = fn(top_names, top_dirs)
        hygiene.append({"item": label, "present": ok, "note": None if ok else msg})

    # security/ops capability hints from dependencies
    hints = []
    web = {"Express", "Fastify", "Koa", "NestJS", "Next.js", "Django", "FastAPI", "Flask", "Laravel", "Rails", "Spring Boot"}
    if web & set(detected):
        if not ({"helmet"} & set(detected)) and "Node.js" in stack_markers:
            hints.append("Node web framework without `helmet` (security headers) in dependencies.")
        if "express-rate-limit" not in detected:
            hints.append("No rate-limiting library detected in dependencies (verify in code/infra).")
        if "Sentry" not in detected:
            hints.append("No error-tracking SDK (e.g. Sentry) detected.")
        if not ({"winston", "pino"} & set(detected)) and "Node.js" in stack_markers:
            hints.append("No structured logger (pino/winston) detected.")
        if not ({"zod", "joi", "pydantic"} & set(detected)):
            hints.append("No schema validation library detected (zod/joi/pydantic); verify input validation.")
    git_info = {"is_git_repo": (root / ".git").exists()}
    if git_info["is_git_repo"]:
        git_info["hint"] = "Check history for secrets (e.g. `git log -p -S password`) and bus factor (`git shortlog -sn`)."

    sizes.sort(reverse=True)
    long_files.sort(reverse=True)
    return {
        "root": str(root),
        "files_scanned": files_total,
        "truncated": files_total >= max_files,
        "languages": {k: {"files": langs[k], "lines": loc[k]} for k, _ in langs.most_common()},
        "stack_markers": stack_markers,
        "detected_libraries": detected,
        "infra_files": sorted(set(infra)),
        "lockfiles": sorted(set(lockfiles)),
        "test_files": test_files,
        "hygiene": hygiene,
        "env_files_in_tree": env_files_tracked,
        "secret_leads": secrets[:60],
        "risk_leads": {k: v[:15] for k, v in findings.items()},
        "risk_lead_counts": {k: len(v) for k, v in findings.items()},
        "long_files": [{"lines": n, "file": f} for n, f in long_files[:10]],
        "largest_files": [{"kb": round(s / 1024), "file": f} for s, f in sizes[:8]],
        "ecosystem_hints": hints,
        "git": git_info,
        "note": "These are leads to verify in the code, not confirmed findings. Secret values are redacted.",
    }


def render_text(r):
    out = []
    A = out.append
    A(f"PROJECT SCAN: {r['root']}")
    A(f"Files scanned: {r['files_scanned']}{' (truncated)' if r['truncated'] else ''}")
    A("")
    A("Languages: " + (", ".join(f"{k} ({v['files']} files, {v['lines']} lines)" for k, v in r["languages"].items()) or "none detected"))
    A("Stack markers: " + (", ".join(r["stack_markers"]) or "none"))
    A("Libraries detected: " + (", ".join(r["detected_libraries"]) or "none"))
    A("Infra files: " + (", ".join(r["infra_files"]) or "none"))
    A(f"Test files: {r['test_files']}   Lockfiles: {', '.join(r['lockfiles']) or 'none'}")
    A("")
    A("HYGIENE")
    for h in r["hygiene"]:
        A(f"  [{'ok' if h['present'] else 'MISSING'}] {h['item']}" + ("" if h["present"] else f" - {h['note']}"))
    if r["env_files_in_tree"]:
        A("")
        A("ENV FILES IN TREE (check they are git-ignored): " + ", ".join(r["env_files_in_tree"]))
    A("")
    A(f"SECRET LEADS ({len(r['secret_leads'])}) - values redacted; rotate any real ones")
    for s in r["secret_leads"][:25]:
        A(f"  {s['file']}:{s['line']}  {s['type']}  {s['preview']}")
    A("")
    A("RISK LEADS (counts)")
    for k, v in sorted(r["risk_lead_counts"].items(), key=lambda kv: -kv[1]):
        A(f"  {v:4d}  {k}")
    A("")
    if r["long_files"]:
        A("LONG FILES: " + ", ".join(f"{x['file']} ({x['lines']})" for x in r["long_files"][:5]))
    if r["ecosystem_hints"]:
        A("")
        A("HINTS")
        for h in r["ecosystem_hints"]:
            A("  - " + h)
    A("")
    A(r["note"])
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Read-only project scan for Project Doctor")
    ap.add_argument("path", help="project directory")
    ap.add_argument("--json", action="store_true", help="output JSON")
    ap.add_argument("--max-files", type=int, default=20000)
    args = ap.parse_args()
    root = Path(args.path).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        sys.exit(2)
    result = scan(root, args.max_files)
    print(json.dumps(result, indent=2) if args.json else render_text(result))


if __name__ == "__main__":
    main()
