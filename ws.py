#!/usr/bin/env python3
"""ws.py — generic multi-repo workspace kit.

A workspace is a configuration-only repository that sits *next to* the product
repositories and explains them to humans and to Claude Code. This script reads the
repositories you give it, works out what each one is (stack, role, checks, ports, env
vars, CI, docs) and how they relate, and writes the workspace files: workspace.json,
AGENTS.md, CLAUDE.md, GLOSSARY-MAP.md, OPS-QUEUE.md and .claude/settings.json.

Pure Python 3.9+ standard library: nothing to install or download. Works on Linux,
macOS and Windows.

    python ws.py init <repo> [<repo> ...]   # clone (if needed), detect, generate
    python ws.py add <repo> [...]           # add repositories to an existing workspace
    python ws.py remove <alias>             # drop a repository from the workspace
    python ws.py refresh                    # re-detect every repo, regenerate files
    python ws.py clone                      # clone missing repos (new machine)
    python ws.py status                     # session start: fetch + branch/dirty report
    python ws.py verify <alias|path> [--full]
    python ws.py worktree <alias> <branch> [--base <branch>]
    python ws.py doctor                     # manifest + required tools check
    python ws.py show [alias]               # print what was detected

A <repo> can be a local path, a git URL (GitHub, GitLab, Entire, Azure DevOps...),
`owner/name` (GitHub) or a bare name that already exists next to the workspace.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

VERSION = "1.2.0"


def _workspace_root() -> Path:
    """The workspace is the folder holding ws.py; WS_ROOT overrides it."""
    if os.environ.get("WS_ROOT"):
        return Path(os.environ["WS_ROOT"]).resolve()
    return Path(__file__).resolve().parent


WS = _workspace_root()
MANIFEST = WS / "workspace.json"
IS_WINDOWS = os.name == "nt"

SKIP_DIRS = {
    ".git", "node_modules", "vendor", "dist", "build", "target", ".venv", "venv", "env",
    "__pycache__", ".terraform", ".next", ".nuxt", ".svelte-kit", "out", "coverage",
    ".gradle", ".idea", ".vscode", ".worktrees", "graphify-out", "bin", "obj", ".expo",
    ".turbo", ".cache", "tmp", ".mypy_cache", ".pytest_cache", ".ruff_cache", "Pods",
}
MAX_FILES = 25000
MAX_READ = 512 * 1024


# --------------------------------------------------------------------------- utils
def say(msg: str = "") -> None:
    print(msg, flush=True)


def warn(msg: str) -> None:
    print(f"ws: {msg}", file=sys.stderr, flush=True)


def run(cmd, cwd=None, check=False, capture=True, shell=False):
    try:
        p = subprocess.run(
            cmd, cwd=cwd, shell=shell, text=True,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.STDOUT if capture else None,
            encoding="utf-8", errors="replace",
        )
    except FileNotFoundError as exc:
        if check:
            raise SystemExit(f"ws: command not found: {exc}")
        return 127, str(exc)
    if check and p.returncode != 0:
        raise SystemExit(f"ws: command failed ({p.returncode}): {cmd}\n{p.stdout or ''}")
    return p.returncode, (p.stdout or "").strip()


def git(repo: Path, *args: str):
    return run(["git", "-C", str(repo), *args])


def read(path: Path) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read(MAX_READ)
    except OSError:
        return ""


def read_json(path: Path):
    try:
        return json.loads(read(path) or "null")
    except json.JSONDecodeError:
        return None


def rel_to_ws(path: Path) -> str:
    path = path.resolve()
    try:
        rel = os.path.relpath(path, WS)
    except ValueError:  # different drive on Windows
        return path.as_posix()
    return Path(rel).as_posix()


def resolve_path(p: str) -> Path:
    q = Path(p)
    return (q if q.is_absolute() else WS / q).resolve()


def uniq(items):
    seen, out = set(), []
    for i in items:
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def now_stamp() -> str:
    return _dt.datetime.now().strftime("%Y%m%d-%H%M%S")


# ----------------------------------------------------------------- repo resolution
def parse_spec(spec: str, owner: str | None):
    """Return (name, url or None, local Path or None) for a repo spec."""
    spec = spec.strip().rstrip("/")
    p = Path(os.path.expanduser(spec))
    if p.exists() and p.is_dir():
        p = p.resolve()
        _, url = git(p, "remote", "get-url", "origin")
        url = url if url and "fatal" not in url and "error" not in url else None
        return p.name, url, p
    if re.match(r"^(https?://|ssh://|git@|file://)", spec) or spec.endswith(".git"):
        name = re.split(r"[/:]", spec)[-1]
        name = name[:-4] if name.endswith(".git") else name
        return name, spec, None
    if re.match(r"^[\w.-]+/[\w.-]+$", spec):
        return spec.split("/")[1], f"https://github.com/{spec}.git", None
    if re.match(r"^[\w.-]+$", spec):
        if owner:
            return spec, f"https://github.com/{owner}/{spec}.git", None
        return spec, None, None
    raise SystemExit(f"ws: cannot understand repository '{spec}'")


def default_parent(manifest: dict | None) -> Path:
    if manifest and manifest.get("parent"):
        return resolve_path(manifest["parent"])
    return WS.parent


def clone(url: str, dest: Path, depth: int | None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["git", "clone", url, str(dest)]
    if depth:
        cmd[2:2] = ["--depth", str(depth)]
    say(f"  clone {url} -> {dest}")
    code, out = run(cmd)
    if code != 0:
        raise SystemExit(f"ws: clone failed for {url}:\n{out}")


# ------------------------------------------------------------------- file walking
def walk(root: Path, max_depth: int = 6):
    """Yield (relative_dir, dirnames, filenames) pruning heavy/irrelevant dirs."""
    count = 0
    root_depth = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        d = Path(dirpath)
        depth = len(d.parts) - root_depth
        dirnames[:] = sorted(
            n for n in dirnames
            if n not in SKIP_DIRS and not (n.startswith(".") and n not in {".github", ".agents", ".claude", ".opencode"})
        )
        if depth >= max_depth:
            dirnames[:] = []
        count += len(filenames)
        yield d.relative_to(root), dirnames, filenames
        if count > MAX_FILES:
            return


LANG_BY_EXT = {
    ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript",
    ".mjs": "JavaScript", ".vue": "Vue", ".svelte": "Svelte", ".java": "Java", ".kt": "Kotlin",
    ".kts": "Kotlin", ".go": "Go", ".py": "Python", ".rs": "Rust", ".cs": "C#", ".rb": "Ruby",
    ".php": "PHP", ".dart": "Dart", ".swift": "Swift", ".scala": "Scala", ".tf": "Terraform",
    ".sql": "SQL", ".sh": "Shell", ".c": "C", ".cpp": "C++", ".ex": "Elixir", ".exs": "Elixir",
}

NODE_FRAMEWORKS = {
    "next": "Next.js", "react": "React", "vue": "Vue", "nuxt": "Nuxt", "@angular/core": "Angular",
    "svelte": "Svelte", "@sveltejs/kit": "SvelteKit", "expo": "Expo", "react-native": "React Native",
    "vite": "Vite", "astro": "Astro", "@remix-run/react": "Remix", "electron": "Electron",
    "@nestjs/core": "NestJS", "express": "Express", "fastify": "Fastify", "koa": "Koa", "hono": "Hono",
    "prisma": "Prisma", "@prisma/client": "Prisma", "typeorm": "TypeORM", "kysely": "Kysely",
    "drizzle-orm": "Drizzle", "mongoose": "Mongoose", "sequelize": "Sequelize", "tailwindcss": "Tailwind",
    "typescript": "TypeScript", "jest": "Jest", "vitest": "Vitest", "@playwright/test": "Playwright",
    "cypress": "Cypress", "graphql": "GraphQL", "@apollo/server": "Apollo", "socket.io": "Socket.IO",
    "aws-cdk-lib": "AWS CDK", "serverless": "Serverless", "@modelcontextprotocol/sdk": "MCP SDK",
    "@anthropic-ai/sdk": "Anthropic SDK", "openai": "OpenAI SDK", "zod": "Zod", "stripe": "Stripe",
}
FRONTEND_FW = {"Next.js", "React", "Vue", "Nuxt", "Angular", "Svelte", "SvelteKit", "Expo",
               "React Native", "Astro", "Remix", "Flutter", "Electron"}
BACKEND_FW = {"NestJS", "Express", "Fastify", "Koa", "Hono", "Spring Boot", "Quarkus", "Micronaut",
              "Ktor", "Gin", "Echo", "Fiber", "Chi", "gRPC", "Django", "FastAPI", "Flask", "Axum",
              "Actix", "Rocket", "ASP.NET", "Apollo", "Prisma", "TypeORM", "Kysely", "Drizzle",
              "Mongoose", "Sequelize", "Spring", "SQLAlchemy", "GORM"}
FW_DEFAULT_PORT = {"Next.js": 3000, "Vite": 5173, "Expo": 8081, "Spring Boot": 8080, "Django": 8000,
                   "FastAPI": 8000, "Flask": 5000, "NestJS": 3000, "Astro": 4321, "Angular": 4200,
                   "Quarkus": 8080, "Micronaut": 8080}


# ------------------------------------------------------------- project detectors
def _node(d: Path):
    pkg = read_json(d / "package.json") or {}
    deps = {}
    for k in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        deps.update(pkg.get(k) or {})
    if (d / "pnpm-lock.yaml").exists():
        pm = "pnpm"
    elif (d / "yarn.lock").exists():
        pm = "yarn"
    elif (d / "bun.lockb").exists() or (d / "bun.lock").exists():
        pm = "bun"
    else:
        pm = "npm"
    scripts = {k: v for k, v in (pkg.get("scripts") or {}).items()
               if "no test specified" not in str(v)}
    fast, full = [], []
    for group in (("typecheck", "type-check", "tsc", "check-types"), ("lint",), ("test", "test:unit")):
        for s in group:
            if s in scripts:
                fast.append(f"{pm} run {s}")
                break
    if "build" in scripts:
        full.append(f"{pm} run build")
    for s in ("test:e2e", "e2e"):
        if s in scripts:
            full.append(f"{pm} run {s}")
            break
    fws = uniq(label for dep, label in NODE_FRAMEWORKS.items() if dep in deps)
    ports = []
    blob = " ".join(map(str, scripts.values()))
    for m in re.finditer(r"(?:--port[ =]|-p\s+|PORT=)(\d{2,5})", blob):
        ports.append(int(m.group(1)))
    run_cmd = [f"{pm} run {s}" for s in ("dev", "start") if s in scripts][:1]
    install = {"npm": "npm ci" if (d / "package-lock.json").exists() else "npm install",
               "pnpm": "pnpm install --frozen-lockfile", "yarn": "yarn install --frozen-lockfile",
               "bun": "bun install"}[pm]
    return {
        "kind": "node", "tool": pm, "frameworks": fws, "fast": fast, "full": full, "ports": ports,
        "run": run_cmd, "install": install, "ids": [pkg["name"]] if pkg.get("name") else [],
        "deps": sorted(deps), "description": pkg.get("description") or "",
        "monorepo": bool(pkg.get("workspaces")) or (d / "pnpm-workspace.yaml").exists()
        or (d / "turbo.json").exists() or (d / "nx.json").exists(),
        "library": not (set(fws) & (FRONTEND_FW | BACKEND_FW))
        and (bool(pkg.get("main") or pkg.get("exports")) or not (scripts.get("start") or scripts.get("dev"))),
    }


def _spring_ports(d: Path):
    ports = []
    res = d / "src" / "main" / "resources"
    if res.is_dir():
        for f in sorted(res.glob("application*.*")):
            t = read(f)
            ports += [int(x) for x in re.findall(r"server\.port\s*[=:]\s*\$?\{?[^}\d]*?(\d{2,5})", t)]
            ports += [int(x) for x in re.findall(r"(?m)^server:\s*\n(?:[ \t]+.*\n)*?[ \t]+port:\s*\$?\{?[^}\d\n]*?(\d{2,5})", t)]
    return ports


def _jvm_frameworks(text: str):
    fws = []
    if "spring-boot" in text or "org.springframework.boot" in text:
        fws.append("Spring Boot")
    elif "springframework" in text:
        fws.append("Spring")
    for key, label in (("quarkus", "Quarkus"), ("micronaut", "Micronaut"), ("ktor", "Ktor"),
                       ("kafka", "Kafka"), ("flyway", "Flyway"), ("liquibase", "Liquibase"),
                       ("hibernate", "Hibernate"), ("spring-boot-starter-data-jpa", "JPA"),
                       ("junit", "JUnit"), ("mockk", "MockK"), ("testcontainers", "Testcontainers"),
                       ("aws-sdk", "AWS SDK"), ("software.amazon.awssdk", "AWS SDK"),
                       ("grpc", "gRPC"), ("graphql", "GraphQL")):
        if key in text.lower() and label not in fws:
            fws.append(label)
    return fws


def _maven(d: Path):
    t = read(d / "pom.xml")
    body = re.sub(r"<parent>.*?</parent>", "", t, flags=re.S)
    body_nodeps = re.sub(r"<dependencies>.*", "", body, flags=re.S)
    gid = re.search(r"<groupId>([^<]+)</groupId>", body_nodeps)
    aid = re.search(r"<artifactId>([^<]+)</artifactId>", body_nodeps)
    desc = re.search(r"<description>([^<]+)</description>", body_nodeps)
    mvn = "./mvnw" if (d / "mvnw").exists() else "mvn"
    kotlin = "kotlin" in t or (d / "src" / "main" / "kotlin").is_dir()
    java_v = re.search(r"<(?:java\.version|maven\.compiler\.release|maven\.compiler\.source)>([\d.]+)<", t)
    fws = _jvm_frameworks(t)
    ports = _spring_ports(d)
    ids = []
    if aid:
        ids.append(aid.group(1))
        if gid:
            ids.append(f"{gid.group(1)}:{aid.group(1)}")
    return {
        "kind": "kotlin" if kotlin else "java", "tool": "maven", "frameworks": fws,
        "fast": [f"{mvn} -B -q test"], "full": [f"{mvn} -B verify"], "ports": ports,
        "run": [f"{mvn} spring-boot:run"] if "Spring Boot" in fws else [],
        "install": f"{mvn} -B -q -DskipTests dependency:go-offline", "ids": ids,
        "deps": sorted(set(re.findall(r"<artifactId>([^<]+)</artifactId>", t))),
        "description": desc.group(1).strip() if desc else "",
        "runtime": f"Java {java_v.group(1)}" if java_v else "",
        "monorepo": "<modules>" in t, "library": not fws,
    }


def _gradle(d: Path):
    f = d / "build.gradle.kts" if (d / "build.gradle.kts").exists() else d / "build.gradle"
    t = read(f)
    settings = read(d / "settings.gradle.kts") + read(d / "settings.gradle")
    gw = "./gradlew" if (d / "gradlew").exists() else "gradle"
    kotlin = f.suffix == ".kts" and ("kotlin(" in t or "org.jetbrains.kotlin" in t) \
        or "org.jetbrains.kotlin" in t or (d / "src" / "main" / "kotlin").is_dir()
    fws = _jvm_frameworks(t + settings)
    name = re.search(r"rootProject\.name\s*=\s*['\"]([^'\"]+)", settings)
    group = re.search(r"(?m)^group\s*=\s*['\"]([^'\"]+)", t)
    jv = re.search(r"(?:languageVersion\.set\(JavaLanguageVersion\.of\(|jvmToolchain\(|JavaVersion\.VERSION_)(\d+)", t)
    ids = [name.group(1)] if name else []
    if name and group:
        ids.append(f"{group.group(1)}:{name.group(1)}")
    deps = re.findall(r"['\"]([\w.\-]+):([\w.\-]+)(?::[^'\"]*)?['\"]", t)
    return {
        "kind": "kotlin" if kotlin else "java", "tool": "gradle", "frameworks": fws,
        "fast": [f"{gw} test"], "full": [f"{gw} build"], "ports": _spring_ports(d),
        "run": [f"{gw} bootRun"] if "Spring Boot" in fws else [],
        "install": f"{gw} dependencies --quiet", "ids": ids,
        "deps": sorted({a for _, a in deps} | {f"{g}:{a}" for g, a in deps}), "description": "",
        "runtime": f"Java {jv.group(1)}" if jv else "",
        "monorepo": "include(" in settings or re.search(r"(?m)^include\s", settings) is not None,
        "library": not fws,
    }


def _go(d: Path):
    t = read(d / "go.mod")
    mod = re.search(r"(?m)^module\s+(\S+)", t)
    gov = re.search(r"(?m)^go\s+([\d.]+)", t)
    req = re.findall(r"(?m)^\s*(?:require\s+)?([\w.\-]+\.[\w.\-/]+)\s+v[\d.]", t)
    fwmap = {"gin-gonic/gin": "Gin", "labstack/echo": "Echo", "gofiber/fiber": "Fiber",
             "go-chi/chi": "Chi", "google.golang.org/grpc": "gRPC", "gorm.io/gorm": "GORM",
             "jmoiron/sqlx": "sqlx", "jackc/pgx": "pgx", "aws/aws-sdk-go": "AWS SDK",
             "spf13/cobra": "Cobra", "segmentio/kafka-go": "Kafka", "IBM/sarama": "Kafka"}
    fws = uniq(label for key, label in fwmap.items() if any(key in r for r in req))
    is_cmd = (d / "main.go").exists() or (d / "cmd").is_dir()
    return {
        "kind": "go", "tool": "go", "frameworks": fws,
        "fast": ["go vet ./...", "go test ./..."], "full": ["go build ./..."], "ports": [],
        "run": ["go run ."] if (d / "main.go").exists() else [], "install": "go mod download",
        "ids": [mod.group(1)] if mod else [], "deps": req, "description": "",
        "runtime": f"Go {gov.group(1)}" if gov else "", "monorepo": False, "library": not is_cmd,
    }


def _python(d: Path):
    t = read(d / "pyproject.toml")
    reqs = "".join(read(f) for f in sorted(d.glob("requirements*.txt")))
    t_all = (t + reqs + read(d / "setup.py") + read(d / "setup.cfg") + read(d / "Pipfile")).lower()
    if (d / "uv.lock").exists():
        tool, prefix, install = "uv", "uv run ", "uv sync"
    elif (d / "poetry.lock").exists() or "[tool.poetry]" in t:
        tool, prefix, install = "poetry", "poetry run ", "poetry install"
    elif (d / "Pipfile").exists():
        tool, prefix, install = "pipenv", "pipenv run ", "pipenv install --dev"
    else:
        tool, prefix = "pip", ""
        install = "pip install -r requirements.txt" if reqs else "pip install -e ."
    fwmap = {"django": "Django", "fastapi": "FastAPI", "flask": "Flask", "sqlalchemy": "SQLAlchemy",
             "pydantic": "Pydantic", "celery": "Celery", "pytest": "pytest", "pandas": "pandas",
             "torch": "PyTorch", "langchain": "LangChain", "anthropic": "Anthropic SDK", "boto3": "boto3",
             "streamlit": "Streamlit", "airflow": "Airflow", "alembic": "Alembic"}
    fws = [label for key, label in fwmap.items() if re.search(rf"(?<![\w-]){re.escape(key)}(?![\w-])", t_all)]
    fast = []
    if "ruff" in t_all or (d / "ruff.toml").exists():
        fast.append(f"{prefix}ruff check .")
    if "mypy" in t_all:
        fast.append(f"{prefix}mypy .")
    if "pytest" in t_all or (d / "tests").is_dir() or (d / "pytest.ini").exists():
        fast.append(f"{prefix}pytest -q")
    elif (d / "tests").is_dir():
        fast.append(f"{prefix}python -m unittest discover -s tests")
    if not fast:
        fast.append(f"{prefix}python -m compileall -q .")
    name = re.search(r"(?m)^name\s*=\s*['\"]([^'\"]+)", t)
    run_cmd = []
    if (d / "manage.py").exists():
        run_cmd = [f"{prefix}python manage.py runserver"]
    return {
        "kind": "python", "tool": tool, "frameworks": fws, "fast": fast, "full": [], "ports": [],
        "run": run_cmd, "install": install, "ids": [name.group(1)] if name else [],
        "deps": sorted(set(re.findall(r"(?m)^([A-Za-z0-9_.\-]+)", reqs))), "description": "",
        "monorepo": False,
        "library": not any(f in BACKEND_FW for f in fws) and not (d / "manage.py").exists(),
    }


def _rust(d: Path):
    t = read(d / "Cargo.toml")
    name = re.search(r"(?m)^name\s*=\s*\"([^\"]+)", t)
    fws = [label for key, label in (("axum", "Axum"), ("actix-web", "Actix"), ("rocket", "Rocket"),
                                    ("tokio", "Tokio"), ("tonic", "gRPC"), ("sqlx", "sqlx")) if key in t]
    return {"kind": "rust", "tool": "cargo", "frameworks": fws, "fast": ["cargo check", "cargo test"],
            "full": ["cargo clippy --all-targets -- -D warnings"], "ports": [], "run": ["cargo run"],
            "install": "cargo fetch", "ids": [name.group(1)] if name else [], "deps": [],
            "description": "", "monorepo": "[workspace]" in t, "library": (d / "src" / "lib.rs").exists()}


def _dotnet(d: Path):
    projs = sorted(d.glob("*.csproj")) + sorted(d.glob("*.sln"))
    t = "".join(read(p) for p in projs)
    fws = ["ASP.NET"] if "Microsoft.NET.Sdk.Web" in t or "AspNetCore" in t else []
    return {"kind": "dotnet", "tool": "dotnet", "frameworks": fws, "fast": ["dotnet build", "dotnet test"],
            "full": [], "ports": [], "run": ["dotnet run"], "install": "dotnet restore",
            "ids": [p.stem for p in projs], "deps": re.findall(r'PackageReference Include="([^"]+)"', t),
            "description": "", "monorepo": any(p.suffix == ".sln" for p in projs), "library": not fws}


def _flutter(d: Path):
    t = read(d / "pubspec.yaml")
    name = re.search(r"(?m)^name:\s*(\S+)", t)
    return {"kind": "dart", "tool": "flutter", "frameworks": ["Flutter"],
            "fast": ["flutter analyze", "flutter test"], "full": [], "ports": [], "run": ["flutter run"],
            "install": "flutter pub get", "ids": [name.group(1)] if name else [], "deps": [],
            "description": "", "monorepo": False, "library": False}


def _terraform(d: Path):
    t = "".join(read(f) for f in sorted(d.glob("*.tf")))
    providers = uniq(re.findall(r'(?m)^\s*provider\s+"([\w-]+)"', t)
                     + re.findall(r'source\s*=\s*"(?:hashicorp|[\w-]+)/([\w-]+)"', t))
    fast = ["terraform fmt -check -recursive", "terraform init -backend=false -input=false",
            "terraform validate"]
    full = ["tflint"] if (d / ".tflint.hcl").exists() else []
    return {"kind": "terraform", "tool": "terraform", "frameworks": [f"provider:{p}" for p in providers],
            "fast": fast, "full": full, "ports": [], "run": [], "install": "terraform init -backend=false",
            "ids": [], "deps": [], "description": "", "monorepo": False, "library": False}


PROJECT_MARKERS = [
    ("package.json", _node),
    ("pom.xml", _maven),
    ("build.gradle.kts", _gradle),
    ("build.gradle", _gradle),
    ("go.mod", _go),
    ("pyproject.toml", _python),
    ("requirements.txt", _python),
    ("setup.py", _python),
    ("Pipfile", _python),
    ("Cargo.toml", _rust),
    ("pubspec.yaml", _flutter),
]


def find_projects(root: Path):
    projects = []
    for rel, _dirs, files in walk(root, max_depth=4):
        fileset = set(files)
        found_kinds = set()
        for marker, fn in PROJECT_MARKERS:
            if marker in fileset:
                try:
                    info = fn(root / rel)
                except Exception as exc:  # detection must never kill init
                    warn(f"detector {fn.__name__} failed on {root / rel}: {exc}")
                    continue
                if info["kind"] in found_kinds or (info["kind"] in {"java", "kotlin"} and found_kinds & {"java", "kotlin"}):
                    continue
                found_kinds.add(info["kind"])
                info["path"] = rel.as_posix() if str(rel) != "." else "."
                projects.append(info)
        if any(f.endswith((".csproj", ".sln")) for f in files) and "dotnet" not in found_kinds:
            info = _dotnet(root / rel)
            info["path"] = rel.as_posix() if str(rel) != "." else "."
            projects.append(info)
        if any(f.endswith(".tf") for f in files):
            info = _terraform(root / rel)
            info["path"] = rel.as_posix() if str(rel) != "." else "."
            projects.append(info)

    # A project nested under another of the same family is a module/member, not its own
    # project: its checks run from the parent (monorepo, multi-module build, TF modules).
    def family(k):
        return "jvm" if k in {"java", "kotlin"} else k

    accepted = []
    for p in sorted(projects, key=lambda x: (x["path"] != ".", x["path"].count("/"), x["path"])):
        parent = next((a for a in accepted if family(a["kind"]) == family(p["kind"]) and
                       (a["path"] == "." or p["path"].startswith(a["path"] + "/"))), None)
        if parent and p["path"] != parent["path"]:
            parent.setdefault("members", []).append(p["path"])
            parent["frameworks"] = uniq(parent["frameworks"] + p["frameworks"])
            parent["ids"] = uniq(parent["ids"] + p["ids"])
            parent["deps"] = sorted(set(parent["deps"]) | set(p["deps"]))
            if not parent.get("monorepo") and p["kind"] != "terraform":
                # sibling apps in a non-declared monorepo: keep them as projects
                accepted.append(p)
                parent["members"].pop()
            continue
        accepted.append(p)
    # Python "requirements.txt in a docs folder" style false positives: drop projects with
    # nothing runnable and no frameworks when they are nested.
    return [p for p in accepted if p["path"] == "." or p["fast"] or p["frameworks"] or p["ids"]]


# ---------------------------------------------------------------- repo detection
ENV_EXAMPLES = (".env.example", ".env.sample", ".env.template", ".env.dist", "example.env", ".env.local.example")
NAME_HINTS = [
    (r"(^|[-_])(ui|web|front|frontend|site|app|mobile|portal|dashboard|landing)([-_]|$)", "frontend"),
    (r"(^|[-_])(api|backend|back|service|server|svc|core|engine|worker|gateway|bff)([-_]|$)", "backend"),
    (r"(^|[-_])(infra|iac|terraform|deploy|platform|ops|devops|k8s|helm|pipeline)([-_]|$)", "infra"),
    (r"(^|[-_])(docs?|plano|plan|spec|specs|wiki|notes|adr)([-_]|$)", "docs"),
    (r"(^|[-_])(logo|brand|design|assets|branding|identity)([-_]|$)", "assets"),
    (r"(^|[-_])(lib|sdk|shared|common|commons|utils|kit|package)([-_]|$)", "library"),
    (r"(^|[-_])(workspace|umbrella|meta)([-_]|$)", "workspace"),
]


BOILERPLATE = re.compile(
    r"(generated (with|using|by)|bootstrapped with|this (project|template) (was|is) (generated|created)|"
    r"getting started|table of contents|license|installation|instala[çc][ãa]o|pr[ée]-?requisitos|requirements)", re.I)


def readme_summary(root: Path) -> str:
    """First real paragraph of the README's opening section (before the 2nd heading)."""
    for name in ("README.md", "README.MD", "readme.md", "Readme.md", "README.rst", "README.txt", "README"):
        t = read(root / name)
        if not t:
            continue
        t = re.sub(r"```.*?```", "", t, flags=re.S)
        t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
        headings = 0
        for para in re.split(r"\n\s*\n", t):
            line = " ".join(para.split())
            if not line:
                continue
            if line.startswith("#") or re.match(r"^[^\n]+\n[=-]{3,}$", para.strip()):
                headings += 1
                if headings >= 2:
                    break
                # "# Title\nText" in the same paragraph
                rest = para.strip().split("\n", 1)
                if len(rest) == 2 and not rest[1].lstrip().startswith(("#", "=", "-")):
                    line = " ".join(rest[1].split())
                else:
                    continue
            if line.startswith(("!", "[!", "<", "|", "---", "===", ">", "- ", "* ", "1.", "[")):
                continue
            line = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)
            line = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", line).replace("**", "").replace("`", "").strip()
            if len(line) < 25 or line.endswith(":") or BOILERPLATE.search(line):
                continue
            return (line[:277] + "...") if len(line) > 280 else line
    return ""


def compose_info(root: Path):
    services, ports, contexts = [], [], []
    for rel, _dirs, files in walk(root, max_depth=2):
        for f in files:
            if re.match(r"^(docker-)?compose(\.[\w-]+)?\.ya?ml$", f):
                t = read(root / rel / f)
                m = re.search(r"(?m)^services:\s*\n((?:[ \t]+.*\n?|\s*\n)*)", t)
                if m:
                    services += re.findall(r"(?m)^  ([\w.-]+):\s*$", m.group(1))
                ports += [int(x) for x in re.findall(r"[\"'\s-](\d{2,5}):\d{2,5}(?:/\w+)?[\"']?", t)]
                contexts += re.findall(r"(?m)(?:context|build):\s*['\"]?([.\w/\\-]+)", t)
    return uniq(services), sorted(set(ports)), uniq(contexts)


def detect_repo(root: Path) -> dict:
    root = root.resolve()
    ext_count, md, img, dockerfiles, expose, ci, specs, protos = {}, 0, 0, [], [], [], [], 0
    helm = k8s = False
    serverless = cdk = False
    total = 0
    for rel, _dirs, files in walk(root, max_depth=6):
        for f in files:
            total += 1
            ext = os.path.splitext(f)[1].lower()
            ext_count[ext] = ext_count.get(ext, 0) + 1
            if ext in {".md", ".mdx", ".rst", ".txt", ".pdf", ".docx"}:
                md += 1
            if ext in {".svg", ".png", ".jpg", ".jpeg", ".ai", ".psd", ".fig", ".ico", ".webp"}:
                img += 1
            if ext == ".proto":
                protos += 1
            p = (rel / f).as_posix()
            if f == "Dockerfile" or f.startswith("Dockerfile.") or f.endswith(".Dockerfile"):
                dockerfiles.append(p)
                expose += [int(x) for x in re.findall(r"(?mi)^EXPOSE\s+(\d{2,5})", read(root / rel / f))]
            if re.match(r"^(openapi|swagger|asyncapi)[\w.-]*\.(ya?ml|json)$", f, re.I):
                specs.append(p)
            if f == "Chart.yaml":
                helm = True
            if f in {"serverless.yml", "serverless.yaml"}:
                serverless = True
            if f == "cdk.json":
                cdk = True
            if ext in {".yaml", ".yml"} and ("k8s" in p.lower() or "kubernetes" in p.lower()):
                k8s = True
    wf_dir = root / ".github" / "workflows"
    if wf_dir.is_dir():
        ci.append("GitHub Actions: " + ", ".join(sorted(f.name for f in wf_dir.glob("*.y*ml"))))
    for f, label in ((".gitlab-ci.yml", "GitLab CI"), ("azure-pipelines.yml", "Azure Pipelines"),
                     ("Jenkinsfile", "Jenkins"), ("bitbucket-pipelines.yml", "Bitbucket Pipelines"),
                     (".circleci/config.yml", "CircleCI")):
        if (root / f).exists():
            ci.append(label)

    projects = find_projects(root)
    services, compose_ports, contexts = compose_info(root)

    env_keys = []
    env_files = []
    for rel, _dirs, files in walk(root, max_depth=3):
        for f in files:
            if f in ENV_EXAMPLES:
                env_files.append((rel / f).as_posix())
                env_keys += re.findall(r"(?m)^\s*(?:export\s+)?([A-Z][A-Z0-9_]+)\s*=", read(root / rel / f))
    env_keys = uniq(env_keys)

    agent_docs = [p for p in ("AGENTS.md", "CLAUDE.md", ".agents", ".claude", ".cursorrules",
                              ".cursor/rules", ".github/copilot-instructions.md", ".opencode")
                  if (root / p).exists()]

    langs = {}
    for ext, n in ext_count.items():
        if ext in LANG_BY_EXT:
            langs[LANG_BY_EXT[ext]] = langs.get(LANG_BY_EXT[ext], 0) + n
    languages = [k for k, _ in sorted(langs.items(), key=lambda kv: -kv[1])][:4]

    frameworks = uniq(f for p in projects for f in p["frameworks"])
    ports = []
    for p in projects:
        ports += [{"port": x, "source": f"{p['path']}"} for x in p["ports"]]
    ports += [{"port": x, "source": "Dockerfile EXPOSE"} for x in expose]
    ports += [{"port": x, "source": "docker-compose"} for x in compose_ports]
    if not ports:
        for f in frameworks:
            if f in FW_DEFAULT_PORT:
                ports.append({"port": FW_DEFAULT_PORT[f], "source": f"{f} (padrão)"})
                break
    seen, port_list = set(), []
    for p in ports:
        if p["port"] not in seen:
            seen.add(p["port"])
            port_list.append(p)

    name = root.name
    description = readme_summary(root) or next((p["description"] for p in projects if p.get("description")), "")

    return {
        "projects": projects,
        "languages": languages,
        "frameworks": frameworks,
        "role": classify(name, projects, frameworks, md, img, total, helm, k8s, serverless, cdk),
        "description": description,
        "ports": port_list,
        "env_files": env_files,
        "env_keys": env_keys[:60],
        "docker": {"dockerfiles": dockerfiles[:10], "compose_services": services, "compose_contexts": contexts},
        "ci": ci,
        "api_specs": specs[:10],
        "proto_files": protos,
        "deploy": [x for x, on in (("Helm", helm), ("Kubernetes", k8s), ("Serverless", serverless),
                                   ("AWS CDK", cdk)) if on],
        "agent_docs": agent_docs,
        "files": total,
    }


def classify(name, projects, frameworks, md, img, total, helm, k8s, serverless, cdk) -> str:
    lname = name.lower()
    hint = next((role for rx, role in NAME_HINTS if re.search(rx, lname)), None)
    kinds = {p["kind"] for p in projects}
    fw = set(frameworks)
    fe = bool(fw & FRONTEND_FW)
    be = bool(fw & BACKEND_FW) or any(p["kind"] in {"java", "kotlin", "go", "rust", "dotnet"} and not p["library"] for p in projects)
    infra_only = (kinds <= {"terraform"} and "terraform" in kinds) or ((helm or k8s or cdk or serverless) and not (fe or be))
    if hint == "workspace":
        return "workspace"
    if not projects:
        if total and img / total > 0.4:
            return "assets"
        if total and md / max(total, 1) > 0.4:
            return "docs"
        return hint or "outro"
    if infra_only:
        return "infra"
    if fe and be:
        if hint in {"frontend", "backend"}:
            return hint
        return "fullstack"
    if fe:
        return "frontend"
    if be:
        return "backend"
    if all(p["library"] for p in projects):
        return hint if hint in {"frontend", "backend", "infra"} else "library"
    return hint or "outro"


ROLE_LABEL = {"frontend": "Frontend", "backend": "Backend / API", "fullstack": "Fullstack", "infra": "Infraestrutura",
              "docs": "Documentação / plano", "assets": "Assets / marca", "library": "Biblioteca compartilhada",
              "workspace": "Workspace", "outro": "Outro"}


def git_info(root: Path) -> dict:
    _, remote = git(root, "remote", "get-url", "origin")
    code, head = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    base = head.split("/", 1)[1] if code == 0 and "/" in head else ""
    _, cur = git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if not base:
        for cand in ("main", "master", "develop"):
            if git(root, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{cand}")[0] == 0 or \
               git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{cand}")[0] == 0:
                base = cand
                break
    return {
        "remote": remote if remote and not remote.startswith(("fatal", "error")) else "",
        "base": base or (cur if cur and cur != "HEAD" else "main"),
    }


# --------------------------------------------------------------- relationships
API_ENV = re.compile(r"(API|BACKEND|SERVER|SERVICE|GATEWAY|BFF)[_A-Z]*_(URL|URI|HOST|ORIGIN|BASE|ENDPOINT)$|^(NEXT_PUBLIC|VITE|EXPO_PUBLIC|REACT_APP|NUXT_PUBLIC)_.*(URL|API)")


def relations(repos: list[dict]) -> list[dict]:
    rels = []
    by_alias = {r["alias"]: r for r in repos}

    def add(a, b, kind, detail, inferred=False):
        if a != b and not any(x["from"] == a and x["to"] == b and x["kind"] == kind for x in rels):
            rels.append({"from": a, "to": b, "kind": kind, "detail": detail, "inferred": inferred})

    for a in repos:
        a_deps = set(d for p in a["detect"]["projects"] for d in p["deps"])
        a_root = resolve_path(a["path"])
        texts = []
        for f in ["README.md", "AGENTS.md"] + a["detect"]["env_files"]:
            texts.append(read(a_root / f))
        for f in a["detect"]["docker"]["dockerfiles"]:
            texts.append(read(a_root / f))
        wf = a_root / ".github" / "workflows"
        if wf.is_dir():
            texts += [read(f) for f in sorted(wf.glob("*.y*ml"))]
        for rel, _d, files in walk(a_root, max_depth=3):
            for f in files:
                if f.endswith(".tf") or re.match(r"^(docker-)?compose.*\.ya?ml$", f):
                    texts.append(read(a_root / rel / f))
        blob = "\n".join(texts)
        for b in repos:
            if a is b:
                continue
            b_ids = set(i for p in b["detect"]["projects"] for i in p["ids"])
            shared = sorted(a_deps & b_ids)
            if shared:
                add(a["alias"], b["alias"], "depende", f"usa o pacote/módulo `{shared[0]}`")
            for ctx in a["detect"]["docker"]["compose_contexts"]:
                if Path(ctx.replace("\\", "/")).name == b["name"]:
                    add(a["alias"], b["alias"], "compose", f"build do serviço aponta para `{ctx}`")
            if b["name"] and re.search(rf"(?<![\w-]){re.escape(b['name'])}(?![\w-])", blob):
                add(a["alias"], b["alias"], "menciona", "citado em README/CI/compose/Terraform")

    backends = [r for r in repos if r["detect"]["role"] in {"backend", "fullstack"}]
    infras = [r for r in repos if r["detect"]["role"] == "infra"]
    for a in repos:
        if a["detect"]["role"] not in {"frontend", "fullstack"}:
            continue
        keys = [k for k in a["detect"]["env_keys"] if API_ENV.search(k)]
        if keys and len(backends) == 1 and backends[0] is not a:
            add(a["alias"], backends[0]["alias"], "http", f"consome a API via `{keys[0]}`", inferred=True)
        elif len(backends) == 1 and backends[0] is not a and not any(x["from"] == a["alias"] for x in rels):
            add(a["alias"], backends[0]["alias"], "http", "provável consumidor da API (único backend)", inferred=True)
    if len(infras) == 1:
        for r in repos:
            if r is not infras[0] and r["detect"]["docker"]["dockerfiles"] and not any(
                    x["from"] == infras[0]["alias"] and x["to"] == r["alias"] for x in rels):
                add(infras[0]["alias"], r["alias"], "deploy", "provável alvo de provisionamento/deploy", inferred=True)
    _ = by_alias
    return rels


def port_conflicts(repos):
    owners = {}
    for r in repos:
        for p in r["detect"]["ports"]:
            owners.setdefault(p["port"], []).append(r["alias"])
    return {port: names for port, names in owners.items() if len(set(names)) > 1}


# ------------------------------------------------------------------- generators
def mark(name, body):
    return f"<!-- ws:begin {name} -->\n{body.rstrip()}\n<!-- ws:end {name} -->"


def replace_blocks(existing: str, blocks: dict) -> str:
    for name, body in blocks.items():
        rx = re.compile(rf"<!-- ws:begin {re.escape(name)} -->.*?<!-- ws:end {re.escape(name)} -->", re.S)
        new = mark(name, body)
        if rx.search(existing):
            existing = rx.sub(lambda _m: new, existing)
        else:
            existing = existing.rstrip() + "\n\n" + new + "\n"
    return existing


def write(path: Path, text: str, dry: bool):
    if dry:
        say(f"  (dry-run) {rel_to_ws(path)}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")
    say(f"  wrote {rel_to_ws(path)}")


def stack_line(r):
    d = r["detect"]
    parts = []
    for p in d["projects"]:
        fw = [f for f in p["frameworks"] if not f.startswith("provider:")][:5]
        prov = [f.split(":", 1)[1] for f in p["frameworks"] if f.startswith("provider:")]
        label = {"node": "Node", "java": "Java", "kotlin": "Kotlin", "go": "Go", "python": "Python",
                 "rust": "Rust", "dotnet": ".NET", "dart": "Dart", "terraform": "Terraform"}[p["kind"]]
        if p.get("runtime"):
            label = p["runtime"].replace("Java", "Java" if p["kind"] == "java" else "Kotlin/JVM")
        extra = ", ".join(fw + prov)
        where = "" if p["path"] == "." else f" `{p['path']}/`"
        parts.append(f"{label} ({p['tool']}{': ' + extra if extra else ''}){where}")
    if not parts:
        parts = [", ".join(d["languages"]) or "—"]
    return "; ".join(parts)


def checks_of(r, full=False):
    out = []
    for p in r["detect"]["projects"]:
        cmds = p["fast"] + (p["full"] if full else [])
        prefix = "" if p["path"] == "." else f"(cd {p['path']}) "
        out += [prefix + c for c in cmds]
    return out


def gen_agents_blocks(m):
    repos = m["repos"]
    rows = ["| Alias | Caminho | Papel | Stack | Checks rápidos |", "|---|---|---|---|---|"]
    for r in repos:
        checks = ", ".join(f"`{c}`" for c in checks_of(r)) or "—"
        rows.append(f"| `{r['alias']}` | `{r['path']}` | {ROLE_LABEL.get(r['detect']['role'], r['detect']['role'])} "
                    f"| {stack_line(r)} | {checks} |")
    details = []
    for r in repos:
        d = r["detect"]
        lines = [f"### `{r['alias']}`", ""]
        if r.get("purpose") or d["description"]:
            lines.append(f"> {r.get('purpose') or d['description']}")
            lines.append("")
        lines.append(f"- **Remoto:** {r.get('remote') or '— (só local)'} · **branch base:** `{r.get('base', 'main')}`")
        if d["languages"]:
            lines.append(f"- **Linguagens:** {', '.join(d['languages'])}")
        for p in d["projects"]:
            where = "raiz" if p["path"] == "." else f"`{p['path']}/`"
            lines.append(f"- **Projeto {where}:** {p['kind']} via {p['tool']}"
                         + (f" — {', '.join(p['frameworks'])}" if p["frameworks"] else "")
                         + (f" (módulos: {', '.join(p['members'][:6])})" if p.get("members") else ""))
            if p.get("install"):
                lines.append(f"  - instalar: `{p['install']}`"
                             + (f" · rodar: `{p['run'][0]}`" if p.get("run") else ""))
            if p["fast"] or p["full"]:
                lines.append(f"  - checks: {', '.join('`'+c+'`' for c in p['fast']) or '—'}"
                             + (f"; completos: {', '.join('`'+c+'`' for c in p['full'])}" if p["full"] else ""))
        if d["ports"]:
            lines.append("- **Portas:** " + ", ".join(f"{p['port']} ({p['source']})" for p in d["ports"]))
        if d["env_keys"]:
            keys = d["env_keys"][:15]
            lines.append(f"- **Variáveis** ({', '.join(d['env_files'])}): " + ", ".join(f"`{k}`" for k in keys)
                         + (" …" if len(d["env_keys"]) > 15 else ""))
        dk = d["docker"]
        if dk["dockerfiles"] or dk["compose_services"]:
            parts = []
            if dk["dockerfiles"]:
                parts.append(", ".join(f"`{x}`" for x in dk["dockerfiles"][:4]))
            if dk["compose_services"]:
                parts.append("compose: " + ", ".join(dk["compose_services"]))
            lines.append("- **Docker:** " + "; ".join(parts))
        if d["deploy"]:
            lines.append(f"- **Deploy:** {', '.join(d['deploy'])}")
        if d["ci"]:
            lines.append(f"- **CI:** {'; '.join(d['ci'])}")
        if d["api_specs"] or d["proto_files"]:
            lines.append("- **Contratos de API:** " + ", ".join(f"`{s}`" for s in d["api_specs"])
                         + (f" {d['proto_files']} arquivo(s) .proto" if d["proto_files"] else ""))
        if d["agent_docs"]:
            lines.append(f"- **Docs de agente no repo:** {', '.join(d['agent_docs'])} — prevalecem dentro do repo.")
        else:
            lines.append("- **Docs de agente no repo:** nenhum (o README é o contrato).")
        details.append("\n".join(lines))

    rels = m.get("relations", [])
    if rels:
        rel_lines = [f"- `{x['from']}` → `{x['to']}` — {x['detail']}" + (" _(inferido — confirme)_" if x["inferred"] else "")
                     for x in rels]
    else:
        rel_lines = ["- Nenhuma relação detectada automaticamente. Descreva-as em **Contratos cross-repo**."]
    conflicts = port_conflicts(repos)
    if conflicts:
        rel_lines.append("")
        rel_lines.append("**Conflitos de porta:** " + "; ".join(
            f"{p} em {', '.join(sorted(set(n)))}" for p, n in sorted(conflicts.items())))

    repo_block = "## Repositórios\n\n" + "\n".join(rows) + "\n\n" + \
        "## Relações detectadas\n\n" + "\n".join(rel_lines) + "\n\n" + \
        "## Detalhes por repositório\n\n" + "\n\n".join(details) + \
        f"\n\n_Gerado por `ws.py` v{VERSION} em {m.get('generated', '')}. Rode `python ws.py refresh` " \
        "para atualizar; o que está fora destes marcadores é seu e nunca é sobrescrito._"
    return {"repos": repo_block}


AGENTS_TEMPLATE = """# AGENTS.md — {ws_name}

Um mapa, não um manual. Este repositório agrupa os repositórios de **{project}** para que uma
sessão enxergue todos de uma vez. Ele não contém código de produto. Cada repositório mantém o
seu próprio `AGENTS.md`/`README.md`, que prevalece quando se trabalha dentro dele.

{repos_block}

## Contratos cross-repo

<!-- Mudados pelo dono, lidos pela review. Preencha à mão ou rode /workspace-init no agente. -->
- _(a preencher)_ Quem expõe o quê, para quem (endpoints, eventos, pacotes, variáveis).
- _(a preencher)_ Onde mora cada segredo e quem o injeta (nunca em commit/imagem).
- _(a preencher)_ Quem faz o deploy de quê.

## Regras de ouro

1. **Nunca ler ou editar segredos** (`.env`, `*.tfvars`, chaves). Os `*.example` podem ser lidos.
2. **Leia o contrato do repo antes de editá-lo** (`<repo>/AGENTS.md`; senão o `README.md`).
3. **Uma mudança por repo.** A mudança correspondente em outro repo é o seu próprio PR.
4. **Código, commits e títulos de PR em inglês** (`type(scope): description`); conversa e corpo do PR podem ser em pt-BR.
5. **Sem commit/push direto em `main`/`master`, sem `--force` e sem merge pelo agente.**
6. **Deploy, `terraform apply/destroy` e migrações em produção são decisão humana.**
7. **Rode os checks do repo antes de declarar pronto:** `ws verify <alias> --full`.

## Como o trabalho flui

O trabalho segue o **fluxo principal das skills do Matt Pocock** (plugin `mattpocock-skills`,
configurado pelo `/workspace-init`). Na dúvida sobre qual skill usar, digite `/ask-matt`.

**Início de sessão:** `/bootstrap` — roda `ws status` (`ws.cmd` no Windows, `./ws` nos demais):
fetch de todos os repositórios e branch/dirty/behind de cada um.

**Fluxo principal — da ideia à entrega:**

1. **`/grill-with-docs`** — afia a ideia em entrevista antes de qualquer código. O que se decide
   fica registrado: termos no glossário do repositório afetado (`contexts/<alias>/GLOSSARY.md`,
   indexado pelo `GLOSSARY-MAP.md`) e decisões difíceis de reverter em ADR — `docs/adr/` quando
   cruzam repositórios, `contexts/<alias>/docs/adr/` quando são de um só.
   Pergunta que só se responde rodando código → `/handoff`, `/prototype` numa sessão nova e
   `/handoff` de volta com o que se aprendeu.
2. **Cabe numa sessão?** Sim → `/implement` aqui mesmo. Não → **`/to-spec`** e **`/to-tickets`**
   (tickets com bloqueios, no rastreador de `docs/agents/issue-tracker.md`) → **`/implement`**
   por ticket, com `/clear` entre eles.
3. **Dentro do `/implement`**, em cada repositório tocado:
   - **`ws worktree <alias> feat/<slug>`** antes da primeira edição: o trabalho acontece em
     `.worktrees/<alias>/<slug>`, nunca no checkout principal. A sessão roda no workspace, então
     edições, commits e diffs são feitos **no worktree** (`git -C .worktrees/<alias>/<slug> ...`),
     nunca no próprio workspace;
   - **`/tdd`** — uma fatia vermelho → verde por vez;
   - **`ws verify <caminho-do-worktree> --full`** é o gate: só segue com os checks verdes
     (logs em `evidence/`);
   - **`/code-review`** — Standards + Spec, sobre o diff do worktree contra `origin/<base>`.
4. **`/pr`** — monta o corpo do PR. Um PR por repositório; a mudança correspondente em outro
   repositório é outro PR, citando o primeiro.
5. **`/retro`** — fecha o ciclo melhorando o ambiente (este `AGENTS.md`, checks, padrões), não o
   código.

**Entradas laterais:** issue ou pedido que chegou de fora → `/triage`; algo quebrado →
`/diagnosing-bugs` (depois `/retro`); esforço grande e nebuloso, que não cabe numa sessão →
`/wayfinder` e depois `/to-spec`. Passo que só um humano faz (credencial, painel, migração) →
`/wizard`; decisões e credenciais pendentes → `OPS-QUEUE.md`.

## Contexto e tokens

- Do `/grill-with-docs` ao `/to-tickets`, uma janela só: não limpe no meio. Se a sessão se
  aproximar de ~150k tokens antes do `/to-tickets`, `/compact` na troca de fase mais próxima.
  Cada `/implement` começa limpo (`/clear`), a partir do ticket.
- Na troca de fase, escolha entre continuar, `/clear`, subagente, `/handoff` (para outro
  diretório, ferramenta ou pessoa, ou para separar uma tarefa lateral) e `/compact` — o
  `/ask-matt` explica quando usar cada um.
- Leia de forma limitada (grep antes de abrir, nunca a árvore inteira); saída longa vai para
  arquivo em `evidence/`, não para a conversa.
"""

CLAUDE_MD = """# CLAUDE.md

@AGENTS.md

<!-- O mapa do workspace mora no AGENTS.md. Coloque aqui apenas o que for específico do
     Claude Code. -->
- Os repositórios ficam fora desta pasta; `.claude/settings.json` já os libera em
  `additionalDirectories`.
- Workspace recém-criado? Rode `/workspace-init`: ele completa os contratos entre os
  repositórios e configura as skills do Matt Pocock (a seção `## Agent skills`).
- **Nunca rode `/setup-matt-pocock-skills` aqui**, mesmo que uma skill peça: ele assume um
  repositório só e sobrescreveria a configuração multi-repositório. Para reconfigurar, rode
  `/workspace-init` de novo.
"""

GLOSSARY_TEMPLATE = """# Glossary Map — {project}

Cada repositório é um **contexto**, com a própria linguagem. Este mapa é o índice que as skills
do Matt Pocock (`/domain-modeling`, `/grill-with-docs`) leem para achar o glossário certo.

- Os glossários e as ADRs de cada contexto moram **neste workspace**, em `contexts/<alias>/`
  (`GLOSSARY.md` e `docs/adr/`), nunca dentro dos repositórios de produto. Decisões que cruzam
  repositórios vão em `docs/adr/`.
- São criados sob demanda, quando o primeiro termo ou decisão é resolvido: um link para um
  arquivo que ainda não existe é normal.
- O bloco abaixo é regenerado pelo `ws refresh` (contextos e relações detectadas); escreva
  fora dele.

{block}
"""

OPS_TEMPLATE = """# OPS-QUEUE — decisões que não são código

O que depende de uma decisão humana ou de uma credencial. Cada item registra o que já se sabe,
para não ter de ser re-derivado.

{items}
"""

KIT_README_MARK = "<!-- ws:kit-readme -->"


def gen_readme(m):
    n = len(m["repos"])
    tree = "\n".join(f"{'└──' if i == n - 1 else '├──'} {r['name']}/{' ' * max(1, 28 - len(r['name']))}({r['path']})"
                     for i, r in enumerate(m["repos"]))
    return f"""# {m['name']}

Workspace (repositório só de configuração) de **{m['project']}**. Não contém código de produto —
apenas o mapa e as ferramentas que amarram os repositórios para humanos e agentes.

```
{default_parent(m).name}/
├── {WS.name}/{' ' * max(1, 28 - len(WS.name))}(este repo)
{tree}
```

{mark('readme-repos', chr(10).join(f"- **`{r['alias']}`** — {ROLE_LABEL.get(r['detect']['role'], '')}: {r.get('purpose') or r['detect']['description'] or stack_line(r)}" for r in m['repos']))}

## Uso

`./ws` (Linux/macOS) ou `ws.cmd` (Windows) — rodam o `ws.py` com o Python 3.9+ da máquina
(só biblioteca padrão; nada a instalar ou baixar).

```sh
./ws clone      # máquina nova: clona os repositórios que faltam
./ws status     # início de sessão
./ws verify <alias> --full
./ws worktree <alias> feat/minha-tarefa
./ws add <url-ou-caminho>   # novo repositório
./ws refresh    # re-detecta tudo e regenera os blocos gerados
```

Sem Python na máquina? O agente monta tudo seguindo `docs/agent-init.md`.

Abra o Claude Code **nesta pasta**: o mapa é o [`AGENTS.md`](AGENTS.md). Na primeira vez, rode
`/workspace-init` (completa os contratos e configura as skills do Matt Pocock). Depois, todo
trabalho começa com `/grill-with-docs`; na dúvida, `/ask-matt`.

Documentação do kit: [`docs/ws-kit.md`](docs/ws-kit.md).
"""


def gen_ops(m):
    items = []
    n = 1
    missing_env = [r for r in m["repos"] if r["detect"]["env_files"]]
    if missing_env:
        body = "\n".join(f"- `{r['alias']}`: copie {', '.join('`'+f+'`' for f in r['detect']['env_files'])} para `.env` "
                         f"e preencha ({len(r['detect']['env_keys'])} variáveis)." for r in missing_env)
        items.append(f"## {n}. Variáveis de ambiente locais\n\n{body}")
        n += 1
    conflicts = port_conflicts(m["repos"])
    if conflicts:
        body = "\n".join(f"- Porta {p}: {', '.join(sorted(set(v)))} — decidir quem muda." for p, v in sorted(conflicts.items()))
        items.append(f"## {n}. Conflitos de porta\n\n{body}")
        n += 1
    inferred = [x for x in m.get("relations", []) if x["inferred"]]
    if inferred:
        body = "\n".join(f"- `{x['from']}` → `{x['to']}`: {x['detail']}" for x in inferred)
        items.append(f"## {n}. Relações inferidas a confirmar\n\n{body}\n\nConfirme e mova para **Contratos cross-repo** no `AGENTS.md`.")
        n += 1
    nodocs = [r["alias"] for r in m["repos"] if not r["detect"]["agent_docs"]]
    if nodocs:
        items.append(f"## {n}. Repositórios sem AGENTS.md\n\n" + "\n".join(f"- `{a}`" for a in nodocs)
                     + "\n\nSem contrato próprio, o agente usa o README. Considere criar um `AGENTS.md` em cada.")
        n += 1
    return "\n\n---\n\n".join(items) or "_(nada pendente detectado)_"


def gen_glossary_block(m):
    """Contexts + Relationships in the GLOSSARY-MAP.md format the Matt Pocock skills read:
    one context per repository, its glossary under contexts/<alias>/ in this workspace."""
    contexts = [f"- [{r['alias']}](./contexts/{r['alias']}/GLOSSARY.md): "
                f"{r.get('purpose') or r['detect']['description'] or ROLE_LABEL.get(r['detect']['role'], '') + ' — ' + stack_line(r)}"
                for r in m["repos"]]
    rels = [f"- **{x['from']} → {x['to']}**: {x['detail']}" + (" _(inferido — confirme)_" if x["inferred"] else "")
            for x in m.get("relations", [])] or ["- _(nenhuma relação detectada; descreva-as em **Contratos cross-repo** no `AGENTS.md`)_"]
    return "## Contexts\n\n" + "\n".join(contexts) + "\n\n## Relationships\n\n" + "\n".join(rels)


def merge_claude_settings(path: Path, m) -> str:
    cur = read_json(path) or {}
    perms = cur.setdefault("permissions", {})
    dirs = perms.get("additionalDirectories", [])
    managed = [r["path"] for r in m["repos"]]
    old_managed = m.get("managed_dirs", [])
    dirs = [d for d in dirs if d not in old_managed] + managed
    perms["additionalDirectories"] = uniq(dirs)
    cur.pop("_wsManagedDirs", None)
    m["managed_dirs"] = managed
    deny = perms.setdefault("deny", [])
    for rule in ("Read(**/.env)", "Read(**/.env.local)", "Read(**/.env.*.local)", "Read(**/.env.production)",
                 "Read(**/*.tfvars)", "Read(**/*.pem)", "Read(**/*.key)", "Edit(**/.env)", "Edit(**/*.tfvars)",
                 "Bash(git push --force:*)", "Bash(git push -f:*)", "Bash(gh pr merge:*)"):
        if rule not in deny:
            deny.append(rule)
    ask = perms.setdefault("ask", [])
    for rule in ("Bash(terraform apply:*)", "Bash(terraform destroy:*)", "Bash(git push:*)"):
        if rule not in ask:
            ask.append(rule)
    return json.dumps(cur, indent=2, ensure_ascii=False)


def generate(m, dry=False):
    m["generated"] = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    blocks = gen_agents_blocks(m)
    agents = WS / "AGENTS.md"
    cur = read(agents)
    if "<!-- ws:begin repos -->" in cur:
        text = replace_blocks(cur, blocks)
    else:
        text = AGENTS_TEMPLATE.format(ws_name=m["name"], project=m["project"], repos_block=mark("repos", blocks["repos"]))
    write(agents, text, dry)

    if not (WS / "CLAUDE.md").exists():
        write(WS / "CLAUDE.md", CLAUDE_MD, dry)
    gmap = WS / "GLOSSARY-MAP.md"
    cur_gmap = read(gmap)
    if not cur_gmap:
        write(gmap, GLOSSARY_TEMPLATE.format(project=m["project"], block=mark("contexts", gen_glossary_block(m))), dry)
    elif "<!-- ws:begin contexts -->" in cur_gmap:
        write(gmap, replace_blocks(cur_gmap, {"contexts": gen_glossary_block(m)}), dry)
    else:
        warn("GLOSSARY-MAP.md has no `ws:begin contexts` block, so it was left untouched. The Matt Pocock "
             "skills read it as an index of contexts: move its terms to contexts/<alias>/GLOSSARY.md, "
             "delete the file and run `ws refresh` to regenerate it.")
    ops = WS / "OPS-QUEUE.md"
    ops_text = gen_ops(m)
    cur_ops = read(ops)
    if not cur_ops:
        write(ops, OPS_TEMPLATE.format(items=mark("detected", ops_text)) + "\n---\n\n## Itens manuais\n\n_(adicione aqui)_\n", dry)
    elif "<!-- ws:begin detected -->" in cur_ops:
        write(ops, replace_blocks(cur_ops, {"detected": ops_text}), dry)

    readme = WS / "README.md"
    cur_readme = read(readme)
    if not cur_readme or KIT_README_MARK in cur_readme:
        write(readme, gen_readme(m), dry)
    elif "<!-- ws:begin readme-repos -->" in cur_readme:
        new = gen_readme(m)
        body = re.search(r"<!-- ws:begin readme-repos -->\n(.*?)\n<!-- ws:end readme-repos -->", new, re.S).group(1)
        write(readme, replace_blocks(cur_readme, {"readme-repos": body}), dry)

    write(WS / ".claude" / "settings.json", merge_claude_settings(WS / ".claude" / "settings.json", m), dry)
    save_manifest(m, dry)


# --------------------------------------------------------------------- manifest
def load_manifest(required=True) -> dict | None:
    if not MANIFEST.exists():
        if required:
            raise SystemExit("ws: no workspace.json yet — run `python ws.py init <repos...>` first")
        return None
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def save_manifest(m, dry=False):
    out = dict(m)
    out["$comment"] = "Fonte de verdade do workspace. 'detect' é regenerado por `ws.py refresh`; 'alias', 'purpose', 'remote', 'path' e 'base' são seus."
    write(MANIFEST, json.dumps(out, indent=2, ensure_ascii=False), dry)


def find_repo(m, alias):
    for r in m["repos"]:
        if r["alias"] == alias or r["name"] == alias:
            return r
    raise SystemExit(f"ws: unknown repository '{alias}' (known: {', '.join(r['alias'] for r in m['repos'])})")


def describe(root: Path, name: str, url: str | None, prev: dict | None = None) -> dict:
    gi = git_info(root)
    prev = prev or {}
    return {
        "alias": prev.get("alias") or name,
        "name": name,
        "path": prev.get("path") or rel_to_ws(root),
        "remote": prev.get("remote") or url or gi["remote"],
        "base": prev.get("base") or gi["base"],
        "purpose": prev.get("purpose", ""),
        "detect": detect_repo(root),
    }


def collect(specs, m, args):
    parent = Path(args.parent).resolve() if getattr(args, "parent", None) else default_parent(m)
    out = []
    for spec in specs:
        name, url, local = parse_spec(spec, getattr(args, "owner", None))
        if local is None:
            dest = parent / name
            if dest.is_dir():
                local = dest
            elif url and not args.no_clone:
                if args.dry_run:
                    say(f"  (dry-run) would clone {url} -> {dest}")
                    continue
                clone(url, dest, args.depth)
                local = dest
            else:
                raise SystemExit(f"ws: '{spec}' not found at {dest} and no URL to clone it from "
                                 "(pass owner/name, a URL, or --owner)")
        if local.resolve() == WS:
            warn(f"skipping {spec}: that is this workspace")
            continue
        say(f"  detect {name}")
        out.append((local, name, url))
    return out


# --------------------------------------------------------------------- commands
def cmd_init(args, adding=False):
    m = load_manifest(required=False)
    if m and not adding and not args.force:
        say("ws: workspace.json already exists — adding to it (use `refresh` to re-detect, `--force` to start over)")
        adding = True
    if not m or (args.force and not adding):
        base = WS.name[:-len("-workspace")] if WS.name.endswith("-workspace") else WS.name
        m = {"version": 1, "name": args.name or WS.name, "project": args.project or base,
             "parent": rel_to_ws(Path(args.parent).resolve()) if args.parent else "..", "repos": []}
    specs = list(args.repos)
    if args.file:
        specs += [l.strip() for l in Path(args.file).read_text(encoding="utf-8").splitlines()
                  if l.strip() and not l.strip().startswith("#")]
    if not specs:
        raise SystemExit("ws: give at least one repository (path, URL, owner/name) or --file repos.txt")
    say("repositories:")
    for root, name, url in collect(specs, m, args):
        prev = next((r for r in m["repos"] if r["name"] == name), None)
        info = describe(root, name, url, prev)
        if prev:
            m["repos"][m["repos"].index(prev)] = info
        else:
            if any(r["alias"] == info["alias"] for r in m["repos"]):
                info["alias"] = f"{info['alias']}-{len(m['repos'])}"
            m["repos"].append(info)
    m["relations"] = relations(m["repos"])
    say("\nfiles:")
    generate(m, args.dry_run)
    say("")
    summarize(m)
    say("\nnext: review AGENTS.md, then run /workspace-init in your agent to fill the cross-repo contracts.")


def cmd_refresh(args):
    m = load_manifest()
    say("repositories:")
    fresh = []
    for r in m["repos"]:
        root = resolve_path(r["path"])
        if not root.is_dir():
            warn(f"{r['alias']}: missing at {root} — keeping old detection (run `ws.py clone`)")
            fresh.append(r)
            continue
        say(f"  detect {r['alias']}")
        fresh.append(describe(root, r["name"], r.get("remote"), r))
    m["repos"] = fresh
    m["relations"] = relations([r for r in m["repos"] if resolve_path(r["path"]).is_dir()])
    say("\nfiles:")
    generate(m, args.dry_run)
    say("")
    summarize(m)


def cmd_remove(args):
    m = load_manifest()
    r = find_repo(m, args.alias)
    m["repos"].remove(r)
    m["relations"] = [x for x in m.get("relations", []) if r["alias"] not in (x["from"], x["to"])]
    generate(m, args.dry_run)
    say(f"removed {r['alias']} from the workspace (its checkout at {r['path']} was not touched)")


def cmd_clone(args):
    m = load_manifest()
    for r in m["repos"]:
        root = resolve_path(r["path"])
        if root.is_dir():
            say(f"  ok    {r['alias']} ({r['path']})")
        elif r.get("remote"):
            clone(r["remote"], root, args.depth)
        else:
            warn(f"{r['alias']}: missing and has no remote; clone it by hand into {root}")


def summarize(m):
    say(f"workspace: {m['name']} ({len(m['repos'])} repositórios)")
    for r in m["repos"]:
        say(f"  {r['alias']:<28} {ROLE_LABEL.get(r['detect']['role'], r['detect']['role']):<24} {stack_line(r)}")
    for x in m.get("relations", []):
        say(f"  rel  {x['from']} -> {x['to']}: {x['detail']}{' (inferido)' if x['inferred'] else ''}")


def cmd_show(args):
    m = load_manifest()
    if args.alias:
        print(json.dumps(find_repo(m, args.alias), indent=2, ensure_ascii=False))
    else:
        summarize(m)


def cmd_status(args):
    m = load_manifest()
    say(f"workspace: {WS}")
    if (WS / ".git").is_dir():
        _, dirty = git(WS, "status", "--porcelain")
        if dirty:
            say("  workspace: tree dirty, skipped pull")
        elif not args.no_fetch:
            git(WS, "fetch", "--quiet", "origin")
            code, _ = git(WS, "merge", "--ff-only", "--quiet", "@{u}")
            say("  workspace: up to date" if code == 0 else "  workspace: no upstream / fast-forward failed")
    say("\nrepositories:")
    problems = 0
    for r in m["repos"]:
        root = resolve_path(r["path"])
        if not (root / ".git").exists():
            say(f"  {r['alias']:<26} MISSING at {root} (python ws.py clone)")
            problems += 1
            continue
        if not args.no_fetch:
            git(root, "fetch", "--prune", "--quiet", "origin")
        _, branch = git(root, "rev-parse", "--abbrev-ref", "HEAD")
        code, counts = git(root, "rev-list", "--left-right", "--count", "@{u}...HEAD")
        behind, ahead = (counts.split() + ["-", "-"])[:2] if code == 0 else ("-", "-")
        _, porcelain = git(root, "status", "--porcelain")
        dirty = len([l for l in porcelain.splitlines() if l.strip()])
        notes = "".join([f"  dirty:{dirty}" if dirty else "", f"  behind:{behind}" if behind not in ("0", "-") else "",
                         f"  ahead:{ahead}" if ahead not in ("0", "-") else ""])
        problems += bool(notes)
        say(f"  {r['alias']:<26} {branch:<32} b={behind} a={ahead}{notes}")
    wt = WS / ".worktrees"
    if wt.is_dir():
        claims = [p for p in wt.glob("*/*") if p.is_dir()]
        if claims:
            say("\nworktrees:")
            for p in sorted(claims):
                _, b = git(p, "rev-parse", "--abbrev-ref", "HEAD")
                say(f"  {p.relative_to(WS).as_posix():<40} {b}")
    say(f"\n{'STATUS_OK' if not problems else f'STATUS_ATTENTION ({problems})'}")


def adapt_cmd(cmd: str) -> str:
    if IS_WINDOWS:
        cmd = re.sub(r"^\./(mvnw|gradlew)\b", r".\\\1.cmd", cmd)
    return cmd


def target_for(arg, m):
    p = Path(arg)
    if p.is_dir():
        return p.resolve(), None
    if m:
        r = find_repo(m, arg)
        return resolve_path(r["path"]), r
    raise SystemExit(f"ws: {arg} is not a directory and there is no workspace.json")


def cmd_verify(args):
    m = load_manifest(required=False)
    root, r = target_for(args.target, m)
    projects = find_projects(root)  # always re-detect: a worktree may differ from main
    label = r["alias"] if r else root.name
    wt = WS / ".worktrees"
    if not r and wt in root.parents:
        label = "-".join(root.relative_to(wt).parts[:2])
    ev = WS / "evidence" / "verify" / f"{label}-{now_stamp()}"
    ev.mkdir(parents=True, exist_ok=True)
    results = []
    for p in projects:
        cwd = root if p["path"] == "." else root / p["path"]
        for c in p["fast"] + (p["full"] if args.full else []):
            c2 = adapt_cmd(c)
            tool = c2.split()[0].lstrip(".\\/").removesuffix(".cmd")
            if tool not in {"mvnw", "gradlew"} and not shutil.which(tool):
                results.append(("SKIP", p["path"], c2, f"{tool} not on PATH"))
                continue
            where = "root" if p["path"] == "." else p["path"]
            logf = ev / (re.sub(r"[^\w-]+", "_", f"{where}_{c2}").strip("_")[:80] + ".log")
            say(f"  run  [{p['path']}] {c2}")
            code, out = run(c2, cwd=cwd, shell=True)
            logf.write_text(out, encoding="utf-8")
            results.append(("PASS" if code == 0 else "FAIL", p["path"], c2, logf.relative_to(WS).as_posix()))
    if not results:
        say("verify: no checks detected for this repository")
    say("")
    for st, path, c, info in results:
        say(f"{st:<5} [{path}] {c}  ({info})")
    failed = sum(1 for s in results if s[0] == "FAIL")
    ran = sum(1 for s in results if s[0] in {"PASS", "FAIL"})
    skipped = len(results) - ran
    verdict = f"VERIFY_FAILED ({failed})" if failed else ("VERIFY_INCOMPLETE (nothing ran)" if not ran else
                                                         f"VERIFY_OK{f' ({skipped} skipped)' if skipped else ''}")
    say(f"\n{verdict} evidence={ev.relative_to(WS).as_posix()}")
    sys.exit(1 if failed else (2 if not ran else 0))


def cmd_worktree(args):
    m = load_manifest()
    r = find_repo(m, args.alias)
    root = resolve_path(r["path"])
    base = args.base or r.get("base") or "main"
    slug = re.sub(r"[^\w.-]+", "-", args.branch.split("/")[-1]).strip("-")
    dest = WS / ".worktrees" / r["alias"] / slug
    if dest.exists():
        say(f"WORKTREE={dest}\n(already exists)")
        return
    git(root, "fetch", "--quiet", "origin", base)
    start = f"origin/{base}" if git(root, "rev-parse", "--verify", "--quiet", f"origin/{base}")[0] == 0 else base
    code, out = git(root, "worktree", "add", "-b", args.branch, str(dest), start)
    if code != 0:
        code, out = git(root, "worktree", "add", str(dest), args.branch)
    if code != 0:
        raise SystemExit(f"ws: worktree add failed:\n{out}")
    ev = WS / "evidence" / r["alias"] / slug
    ev.mkdir(parents=True, exist_ok=True)
    say(f"WORKTREE={dest}\nBRANCH={args.branch}\nBASE={start}\nEVIDENCE_DIR={ev}")
    for p in find_projects(dest):
        if p.get("install"):
            say(f"provision: (cd {(dest / p['path']).as_posix()} && {p['install']})")


TOOL_FOR_KIND = {"node": None, "java": "java", "kotlin": "java", "go": "go", "python": "python3",
                 "rust": "cargo", "dotnet": "dotnet", "dart": "flutter", "terraform": "terraform"}


def cmd_doctor(args):
    m = load_manifest()
    issues = 0
    need = set(["git"])
    for r in m["repos"]:
        root = resolve_path(r["path"])
        if not root.is_dir():
            say(f"  MISSING  {r['alias']} at {root}")
            issues += 1
        for p in r["detect"]["projects"]:
            need.add(p["tool"] if p["kind"] == "node" else TOOL_FOR_KIND.get(p["kind"]) or p["tool"])
            if p["tool"] in {"maven", "gradle"} and not any(c.startswith("./") for c in p["fast"]):
                need.add("mvn" if p["tool"] == "maven" else "gradle")
        if r["detect"]["docker"]["dockerfiles"] or r["detect"]["docker"]["compose_services"]:
            need.add("docker")
    need.discard(None)
    for t in sorted(need):
        alt = {"python3": ["python3", "python", "py"]}.get(t, [t])
        ok = any(shutil.which(a) for a in alt)
        say(f"  {'ok  ' if ok else 'MISS'}  {t}")
        issues += 0 if ok else 1
    for k in ("AGENTS.md", "CLAUDE.md", ".claude/settings.json"):
        if not (WS / k).exists():
            say(f"  MISS  {k} (run `python ws.py refresh`)")
            issues += 1
    say(f"\n{'DOCTOR_OK' if not issues else f'DOCTOR_ISSUES ({issues})'}")
    sys.exit(1 if issues else 0)


def _utf8_stdio():
    # Windows consoles/pipes default to a legacy code page; keep output UTF-8 and never crash on it.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main(argv=None):
    _utf8_stdio()
    ap = argparse.ArgumentParser(prog="ws.py", description="Generic multi-repo workspace kit.")
    ap.add_argument("--version", action="version", version=VERSION)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def repo_args(p):
        p.add_argument("repos", nargs="*", help="paths, URLs, owner/name, or names next to the workspace")
        p.add_argument("--file", help="text file with one repository per line")
        p.add_argument("--owner", help="GitHub owner for bare names")
        p.add_argument("--parent", help="where repositories live / are cloned (default: the workspace's parent dir)")
        p.add_argument("--depth", type=int, help="shallow clone depth")
        p.add_argument("--no-clone", action="store_true", help="never clone; repositories must exist")
        p.add_argument("--dry-run", action="store_true")

    p = sub.add_parser("init", help="create the workspace from repositories")
    repo_args(p)
    p.add_argument("--name", help="workspace name (default: folder name)")
    p.add_argument("--project", help="product name used in the docs")
    p.add_argument("--force", action="store_true", help="start a new manifest")
    p.set_defaults(fn=lambda a: cmd_init(a))
    p = sub.add_parser("add", help="add repositories")
    repo_args(p)
    p.add_argument("--name"); p.add_argument("--project"); p.add_argument("--force", action="store_true")
    p.set_defaults(fn=lambda a: cmd_init(a, adding=True))
    p = sub.add_parser("remove", help="remove a repository from the workspace")
    p.add_argument("alias"); p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_remove)
    p = sub.add_parser("refresh", help="re-detect all repositories and regenerate")
    p.add_argument("--dry-run", action="store_true")
    p.set_defaults(fn=cmd_refresh)
    p = sub.add_parser("clone", help="clone repositories missing on this machine")
    p.add_argument("--depth", type=int)
    p.set_defaults(fn=cmd_clone)
    p = sub.add_parser("status", help="session start: fetch and report each repository")
    p.add_argument("--no-fetch", action="store_true")
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("verify", help="run a repository's checks")
    p.add_argument("target", help="alias or path (e.g. a worktree)")
    p.add_argument("--full", action="store_true")
    p.set_defaults(fn=cmd_verify)
    p = sub.add_parser("worktree", help="create a worktree under .worktrees/")
    p.add_argument("alias"); p.add_argument("branch"); p.add_argument("--base")
    p.set_defaults(fn=cmd_worktree)
    p = sub.add_parser("doctor", help="check manifest and required tools")
    p.set_defaults(fn=cmd_doctor)
    p = sub.add_parser("show", help="print detection results")
    p.add_argument("alias", nargs="?")
    p.set_defaults(fn=cmd_show)
    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
