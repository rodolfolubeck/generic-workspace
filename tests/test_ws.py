"""End-to-end tests for ws.py using synthetic repositories (stdlib unittest only).

    python -m unittest discover -s tests -v
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def sh(*args, cwd):
    return subprocess.run(list(args), cwd=cwd, text=True, capture_output=True, encoding="utf-8", errors="replace")


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_repo(root: Path, files: dict):
    root.mkdir(parents=True)
    for rel, text in files.items():
        write(root / rel, text)
    sh("git", "init", "-q", "-b", "main", cwd=root)
    sh("git", "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A", cwd=root)
    sh("git", "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-q", "-m", "init", cwd=root)
    return root


class WorkspaceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="ws-test-"))
        make_repo(cls.tmp / "shop-web", {
            "README.md": "# Shop Web\n\nStorefront where customers browse products and pay for orders.\n\n## Dev\n\nrun it",
            "package.json": json.dumps({
                "name": "@shop/web", "scripts": {"dev": "vite --port 5100", "build": "vite build",
                                                  "typecheck": "tsc --noEmit", "test": "vitest run"},
                "dependencies": {"react": "19", "@shop/contracts": "1.0.0"},
                "devDependencies": {"vite": "6", "typescript": "5", "vitest": "2"}}),
            "pnpm-lock.yaml": "lockfileVersion: 9\n",
            ".env.example": "VITE_API_URL=http://localhost:8080\nVITE_SENTRY_DSN=\n",
        })
        make_repo(cls.tmp / "shop-api", {
            "README.md": "# Shop API\n\nREST API for catalog, orders and payments.\n",
            "settings.gradle.kts": 'rootProject.name = "shop-api"\n',
            "build.gradle.kts": 'plugins { kotlin("jvm"); id("org.springframework.boot") version "3.3.0" }\n'
                                'group = "com.shop"\njava { toolchain { languageVersion.set(JavaLanguageVersion.of(21)) } }\n',
            "gradlew": "#!/bin/sh\n",
            "src/main/kotlin/App.kt": "fun main() {}\n",
            "src/main/resources/application.yml": "server:\n  port: 8080\n",
            "Dockerfile": "FROM eclipse-temurin:21\nEXPOSE 8080\n",
            "openapi.yaml": "openapi: 3.0.0\n",
        })
        make_repo(cls.tmp / "shop-contracts", {
            "package.json": json.dumps({"name": "@shop/contracts", "main": "index.js",
                                        "scripts": {"test": "node --test"}}),
        })
        make_repo(cls.tmp / "shop-infra", {
            "main.tf": 'provider "aws" { region = "us-east-1" }\n# deploys shop-api image\n',
            "modules/net/main.tf": 'resource "aws_vpc" "x" {}\n',
        })
        make_repo(cls.tmp / "shop-worker", {
            "go.mod": "module github.com/shop/worker\n\ngo 1.22\n\nrequire github.com/segmentio/kafka-go v0.4.47\n",
            "main.go": "package main\nfunc main() {}\n",
        })
        make_repo(cls.tmp / "platform", {
            "package.json": json.dumps({"name": "platform", "private": True, "workspaces": ["apps/*"],
                                        "scripts": {"test": "turbo test", "build": "turbo build"}}),
            "apps/admin/package.json": json.dumps({"name": "admin", "dependencies": {"next": "15", "react": "19"}}),
            "apps/gateway/package.json": json.dumps({"name": "gateway", "dependencies": {"@nestjs/core": "10"}}),
        })
        cls.ws = cls.tmp / "shop-workspace"
        cls.ws.mkdir()
        shutil.copy(KIT / "ws.py", cls.ws / "ws.py")
        res = sh(sys.executable, "ws.py", "init", "shop-web", "../shop-api", str(cls.tmp / "shop-contracts"),
                 "shop-infra", "shop-worker", "platform", "--no-clone", cwd=cls.ws)
        assert res.returncode == 0, res.stdout + res.stderr
        cls.manifest = json.loads((cls.ws / "workspace.json").read_text(encoding="utf-8"))
        cls.repos = {r["alias"]: r for r in cls.manifest["repos"]}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_roles(self):
        roles = {a: r["detect"]["role"] for a, r in self.repos.items()}
        self.assertEqual(roles["shop-web"], "frontend")
        self.assertEqual(roles["shop-api"], "backend")
        self.assertEqual(roles["shop-contracts"], "library")
        self.assertEqual(roles["shop-infra"], "infra")
        self.assertEqual(roles["shop-worker"], "backend")
        self.assertEqual(roles["platform"], "fullstack")

    def test_node_details(self):
        p = self.repos["shop-web"]["detect"]["projects"][0]
        self.assertEqual(p["tool"], "pnpm")
        self.assertEqual(p["fast"], ["pnpm run typecheck", "pnpm run test"])
        self.assertIn("pnpm run build", p["full"])
        self.assertIn("React", p["frameworks"])
        self.assertEqual(self.repos["shop-web"]["detect"]["ports"][0]["port"], 5100)
        self.assertIn("VITE_API_URL", self.repos["shop-web"]["detect"]["env_keys"])
        self.assertTrue(self.repos["shop-web"]["detect"]["description"].startswith("Storefront"))

    def test_kotlin_spring(self):
        p = self.repos["shop-api"]["detect"]["projects"][0]
        self.assertEqual((p["kind"], p["tool"]), ("kotlin", "gradle"))
        self.assertIn("Spring Boot", p["frameworks"])
        self.assertEqual(p["fast"], ["./gradlew test"])
        self.assertEqual(p["runtime"], "Java 21")
        self.assertIn(8080, [x["port"] for x in self.repos["shop-api"]["detect"]["ports"]])
        self.assertEqual(self.repos["shop-api"]["detect"]["api_specs"], ["openapi.yaml"])

    def test_terraform_modules_are_members(self):
        projects = self.repos["shop-infra"]["detect"]["projects"]
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0]["members"], ["modules/net"])
        self.assertIn("provider:aws", projects[0]["frameworks"])

    def test_monorepo_members(self):
        projects = self.repos["platform"]["detect"]["projects"]
        self.assertEqual(len(projects), 1)
        self.assertEqual(sorted(projects[0]["members"]), ["apps/admin", "apps/gateway"])
        self.assertTrue({"Next.js", "NestJS"} <= set(projects[0]["frameworks"]))

    def test_go(self):
        p = self.repos["shop-worker"]["detect"]["projects"][0]
        self.assertEqual(p["fast"], ["go vet ./...", "go test ./..."])
        self.assertIn("Kafka", p["frameworks"])

    def test_relations(self):
        rels = {(x["from"], x["to"], x["kind"]) for x in self.manifest["relations"]}
        self.assertIn(("shop-web", "shop-contracts", "depende"), rels)
        self.assertIn(("shop-infra", "shop-api", "menciona"), rels)

    def test_generated_files(self):
        for f in ("AGENTS.md", "CLAUDE.md", "GLOSSARY-MAP.md", "OPS-QUEUE.md", "README.md",
                  ".claude/settings.json"):
            self.assertTrue((self.ws / f).exists(), f)
        self.assertFalse((self.ws / "opencode.jsonc").exists(), "Claude Code only: no OpenCode config")
        settings = json.loads((self.ws / ".claude/settings.json").read_text(encoding="utf-8"))
        self.assertIn("../shop-api", settings["permissions"]["additionalDirectories"])
        self.assertIn("Read(**/.env)", settings["permissions"]["deny"])
        agents = (self.ws / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("| `shop-api` | `../shop-api` | Backend / API |", agents)
        self.assertIn("@AGENTS.md", (self.ws / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_refresh_keeps_manual_text(self):
        agents = self.ws / "AGENTS.md"
        text = agents.read_text(encoding="utf-8")
        agents.write_text(text.replace("_(a preencher)_ Quem faz o deploy de quê.", "Deploy: pipeline X."),
                          encoding="utf-8")
        m = json.loads((self.ws / "workspace.json").read_text(encoding="utf-8"))
        m["repos"][0]["purpose"] = "Loja online (propósito manual)"
        (self.ws / "workspace.json").write_text(json.dumps(m), encoding="utf-8")
        res = sh(sys.executable, "ws.py", "refresh", cwd=self.ws)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        text = agents.read_text(encoding="utf-8")
        self.assertIn("Deploy: pipeline X.", text)
        self.assertIn("Loja online (propósito manual)", text)
        self.assertEqual(text.count("<!-- ws:begin repos -->"), 1)

    def generated_text(self):
        return {f: (self.ws / f).read_text(encoding="utf-8")
                for f in ("AGENTS.md", "CLAUDE.md", "GLOSSARY-MAP.md", "OPS-QUEUE.md", "README.md")}

    def test_no_other_agents_mentioned(self):
        for name, text in self.generated_text().items():
            for other in ("OpenCode", "opencode", "Codex"):
                self.assertNotIn(other, text, f"{name} mentions {other}")
            self.assertNotIn("bin/", text, f"{name} still points at prebuilt binaries")

    def test_glossary_map_is_a_matt_context_index(self):
        text = (self.ws / "GLOSSARY-MAP.md").read_text(encoding="utf-8")
        self.assertIn("<!-- ws:begin contexts -->", text)
        self.assertIn("## Contexts", text)
        self.assertIn("- [shop-api](./contexts/shop-api/GLOSSARY.md):", text)
        self.assertIn("## Relationships", text)
        self.assertIn("- **shop-web → shop-contracts**:", text)
        self.assertNotIn("| Termo |", text)  # the old term table conflicts with /domain-modeling
        # Glossaries and ADRs are created lazily by /domain-modeling, never up front.
        self.assertFalse((self.ws / "contexts").exists())
        self.assertFalse((self.ws / "docs" / "adr").exists())

    def test_agents_md_follows_matt_main_flow(self):
        agents = (self.ws / "AGENTS.md").read_text(encoding="utf-8")
        flow = agents[agents.index("## Como o trabalho flui"):]
        # The main-flow steps are bold, in the order the work travels.
        order = ["**`/grill-with-docs`**", "**`/to-spec`**", "**`/to-tickets`**", "**`/implement`**",
                 "**`ws worktree", "**`/tdd`**", "**`ws verify", "**`/code-review`**", "**`/pr`**", "**`/retro`**"]
        positions = [flow.find(s) for s in order]
        self.assertNotIn(-1, positions, dict(zip(order, positions)))
        self.assertEqual(positions, sorted(positions), dict(zip(order, positions)))
        for s in ("/ask-matt", "/triage", "/diagnosing-bugs", "/wayfinder", "contexts/<alias>/", "docs/adr/"):
            self.assertIn(s, agents)
        self.assertIn("/workspace-init", (self.ws / "CLAUDE.md").read_text(encoding="utf-8"))

    def test_refresh_keeps_manual_text_in_glossary_map(self):
        gm = self.ws / "GLOSSARY-MAP.md"
        gm.write_text(gm.read_text(encoding="utf-8") + "\nNota manual do time.\n", encoding="utf-8")
        res = sh(sys.executable, "ws.py", "refresh", cwd=self.ws)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        text = gm.read_text(encoding="utf-8")
        self.assertIn("Nota manual do time.", text)
        self.assertEqual(text.count("<!-- ws:begin contexts -->"), 1)

    def test_refresh_leaves_glossary_map_without_block_alone(self):
        gm = self.ws / "GLOSSARY-MAP.md"
        original = gm.read_text(encoding="utf-8")
        old = "# GLOSSARY-MAP — uma palavra por conceito\n\n| Termo | Significa |\n|---|---|\n| pedido | compra |\n"
        gm.write_text(old, encoding="utf-8")
        try:
            res = sh(sys.executable, "ws.py", "refresh", cwd=self.ws)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(gm.read_text(encoding="utf-8"), old)
            self.assertIn("GLOSSARY-MAP.md", res.stdout + res.stderr)
        finally:
            gm.write_text(original, encoding="utf-8")

    def test_status_and_worktree(self):
        res = sh(sys.executable, "ws.py", "status", "--no-fetch", cwd=self.ws)
        self.assertIn("STATUS_", res.stdout)
        res = sh(sys.executable, "ws.py", "worktree", "shop-contracts", "feat/x", cwd=self.ws)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue((self.ws / ".worktrees" / "shop-contracts" / "x" / "package.json").exists())


class KitContractTest(unittest.TestCase):
    """The kit is Claude Code only and self-contained: git + Python stdlib, nothing prebuilt."""

    def test_no_prebuilt_binaries_or_other_agents(self):
        self.assertFalse((KIT / "bin").exists())
        self.assertFalse((KIT / ".opencode").exists())
        self.assertFalse((KIT / ".github" / "workflows" / "build-binaries.yml").exists())
        for wrapper in ("ws", "ws.cmd"):
            text = (KIT / wrapper).read_text(encoding="utf-8")
            self.assertNotIn("bin", text.replace("/usr/bin/env", ""), wrapper)
            self.assertIn("docs/agent-init.md".replace("/", "\\" if wrapper == "ws.cmd" else "/"), text)

    def test_workspace_init_sets_up_matt_skills(self):
        text = (KIT / ".claude" / "commands" / "workspace-init.md").read_text(encoding="utf-8")
        for s in ("mattpocock-skills@claude-plugins-official", "docs/agents/issue-tracker.md",
                  "docs/agents/domain.md", "docs/agents/triage-labels.md", "## Agent skills",
                  "contexts/<alias>/", "/grill-with-docs", "/ask-matt"):
            self.assertIn(s, text)


class RootOverrideTest(unittest.TestCase):
    """WS_ROOT lets a copied ws.py act on another workspace folder."""

    def test_ws_root_env(self):
        tmp = Path(tempfile.mkdtemp(prefix="ws-root-"))
        try:
            make_repo(tmp / "lib-a", {"package.json": json.dumps({"name": "lib-a", "main": "i.js"})})
            ws = tmp / "x-workspace"
            ws.mkdir()
            tool = tmp / "tool"
            tool.mkdir()
            shutil.copy(KIT / "ws.py", tool / "ws.py")
            env = dict(os.environ, WS_ROOT=str(ws))
            res = subprocess.run([sys.executable, str(tool / "ws.py"), "init", "../lib-a", "--no-clone"],
                                 cwd=ws, env=env, text=True, capture_output=True, encoding="utf-8",
                                 errors="replace")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertTrue((ws / "AGENTS.md").exists())
            self.assertFalse((tool / "AGENTS.md").exists())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
