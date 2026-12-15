# Montar o workspace só com o agente (sem rodar nenhum script)

Use este roteiro quando a máquina não tiver Python 3.9+ para rodar o `ws.py`. O Claude Code
lê os arquivos, roda `git` e escreve o resultado. O resultado tem o mesmo formato do que o
`ws.py init` gera, então dá para rodar `ws.py refresh` depois, numa máquina que tenha Python, e
ele continua de onde o agente parou.

## Como pedir

Abra o Claude Code na pasta do workspace e mande:

> Siga `docs/agent-init.md` para montar este workspace com os repositórios: `<lista>`.

Depois, rode `/workspace-init`: ele pula a parte do script e configura as skills do Matt Pocock.

## Roteiro para o agente

**Regras:** não instale nada; não rode scripts deste kit; nunca abra `.env`, `*.tfvars`,
`*.pem` ou `*.key` (só os `*.example`); não edite, commite nem dê push nos repositórios de
produto; leia de forma limitada (liste e dê grep antes de abrir; nunca a árvore inteira).

### 1. Obter os repositórios

Para cada item da lista: se for um caminho que existe, use-o. Senão, clone ao lado do
workspace (`git clone <url> ../<nome>`). `owner/nome` vira `https://github.com/owner/nome.git`.

### 2. Entender cada repositório

Para cada um, descubra e anote:

| O quê | Onde olhar |
|---|---|
| Remoto e branch base | `git -C <repo> remote get-url origin`; `git -C <repo> symbolic-ref --short refs/remotes/origin/HEAD` (senão `main`/`master`) |
| Projetos e ferramenta | `package.json` (lockfile define npm/pnpm/yarn/bun), `pom.xml` (`mvnw`?), `build.gradle(.kts)` (`gradlew`?), `go.mod`, `pyproject.toml`/`requirements.txt`, `Cargo.toml`, `*.csproj`, `pubspec.yaml`, `*.tf` — na raiz e até 3 níveis (ignore `node_modules`, `target`, `build`, `dist`, `.venv`, `vendor`) |
| Monorepo | `workspaces`, `pnpm-workspace.yaml`, `turbo.json`, `<modules>` no POM, `include(...)` no Gradle: os subprojetos são *membros* do projeto raiz |
| Frameworks | dependências declaradas: Spring Boot, Kafka, Flyway, NestJS, Express, Fastify, Next.js, React, Angular, Vue, Expo, FastAPI, Django, Flask, Gin, Echo, providers do Terraform… |
| Papel | **frontend** (React/Angular/Vue/Next/Expo…), **backend** (Spring/Nest/Express/Go/FastAPI…, ou Java/Go/Rust com `main`), **fullstack** (os dois), **infra** (só Terraform/Helm/K8s/CDK), **library** (pacote sem app), **docs** (maioria Markdown), **assets** (maioria imagens). O nome ajuda a desempatar: `-ui/-web/-app` → frontend, `-api/-service/-backend` → backend, `-infra/-iac` → infra, `-docs/-plano` → docs, `-logo/-brand` → assets |
| Checks | scripts `typecheck`/`lint`/`test` (rápidos) e `build`/`test:e2e` (completos); `mvn -B -q test` / `mvn -B verify` (ou `./mvnw`); `./gradlew test` / `./gradlew build`; `go vet ./...` + `go test ./...` / `go build ./...`; `ruff check .`, `mypy .`, `pytest -q` (prefixe `uv run`/`poetry run` se houver lockfile); `cargo check` + `cargo test`; `terraform fmt -check -recursive` + `terraform init -backend=false -input=false` + `terraform validate` |
| Instalar e rodar | `npm ci` / `pnpm install --frozen-lockfile`; `mvn ... dependency:go-offline`; script `dev`/`start`; `spring-boot:run`/`bootRun`; `go run .` |
| Portas | `server.port` em `src/main/resources/application*`, `--port`/`PORT=` nos scripts, `EXPOSE` nos Dockerfiles, `ports:` do compose; senão a porta padrão do framework (Spring 8080, Next 3000, Vite 5173, Angular 4200, Expo 8081, FastAPI/Django 8000) marcada como "(padrão)" |
| Variáveis | **só os nomes** das chaves em `.env.example`/`.env.sample`/`.env.template` |
| Docker, CI, deploy | Dockerfiles, serviços do compose e seus `build:`/`context:`, `.github/workflows/*`, `.gitlab-ci.yml`, `azure-pipelines.yml`, `Jenkinsfile`, `Chart.yaml`, manifests K8s, `cdk.json`, `serverless.yml` |
| Contratos de API | `openapi*`/`swagger*`/`asyncapi*`, `*.proto`, clientes HTTP no frontend, tópicos/filas |
| Docs de agente | `AGENTS.md`, `CLAUDE.md`, `.agents/`, `.cursorrules`, `.github/copilot-instructions.md` |
| Propósito | uma frase: para que serve e quem usa (do README e do código, não invente) |

### 3. Relações entre os repositórios

Registre `A → B` quando: A depende de um pacote/módulo publicado por B; o compose de A
faz build de `../B`; A cita B no README/CI/compose/Terraform; o frontend tem uma variável
`*_API_URL` e há um único backend; a infra provisiona serviços de B. Marque como
**(inferido — confirme)** tudo que não estiver explícito no código.

### 4. Escrever os arquivos

Crie na raiz do workspace (substitua o README do kit se ele começar com `<!-- ws:kit-readme -->`):

1. **`workspace.json`** — o manifesto, neste formato (o `ws.py` lê o mesmo arquivo):

   ```json
   {
     "version": 1,
     "name": "<pasta do workspace>",
     "project": "<nome do produto>",
     "parent": "..",
     "repos": [
       {
         "alias": "<nome>", "name": "<nome>", "path": "../<nome>",
         "remote": "<url>", "base": "main", "purpose": "<uma frase>",
         "detect": {
           "role": "backend", "languages": ["Java"], "frameworks": ["Spring Boot"],
           "description": "<do README>",
           "projects": [{"path": ".", "kind": "java", "tool": "maven", "frameworks": ["Spring Boot"],
                         "fast": ["./mvnw -B -q test"], "full": ["./mvnw -B verify"], "ports": [8080],
                         "run": ["./mvnw spring-boot:run"], "install": "./mvnw -B -q -DskipTests dependency:go-offline",
                         "ids": ["<artifactId>"], "deps": [], "description": "", "monorepo": false, "library": false}],
           "ports": [{"port": 8080, "source": "application.yml"}],
           "env_files": [".env.example"], "env_keys": ["DATABASE_URL"],
           "docker": {"dockerfiles": ["Dockerfile"], "compose_services": [], "compose_contexts": []},
           "ci": ["GitHub Actions: ci.yml"], "api_specs": [], "proto_files": 0, "deploy": [],
           "agent_docs": [], "files": 0
         }
       }
     ],
     "relations": [{"from": "ui", "to": "api", "kind": "http", "detail": "consome a API via `VITE_API_URL`", "inferred": true}]
   }
   ```

2. **`AGENTS.md`** — siga a estrutura de um workspace gerado: título, parágrafo "Um mapa, não
   um manual", depois um bloco entre `<!-- ws:begin repos -->` e `<!-- ws:end repos -->` com
   **Repositórios** (tabela `Alias | Caminho | Papel | Stack | Checks rápidos`), **Relações
   detectadas** e **Detalhes por repositório**; fora do bloco: **Contratos cross-repo**
   (preenchidos de verdade, citando arquivos, com um diagrama ASCII do fluxo), **Regras de
   ouro**, **Como o trabalho flui** e **Contexto e tokens**. As seções fixas (do parágrafo de
   abertura às **Regras de ouro**, **Como o trabalho flui** — o fluxo principal do Matt Pocock — e
   **Contexto e tokens**) são copiadas **literalmente** do `AGENTS_TEMPLATE` em `ws.py`: leia o
   arquivo, não precisa rodá-lo.
3. **`CLAUDE.md`** — copie o `CLAUDE_MD` de `ws.py` (`@AGENTS.md` e notas do Claude Code).
4. **`GLOSSARY-MAP.md`** — copie o `GLOSSARY_TEMPLATE` de `ws.py` e, entre
   `<!-- ws:begin contexts -->` e `<!-- ws:end contexts -->`, escreva `## Contexts` com uma linha
   por repo (`- [<alias>](./contexts/<alias>/GLOSSARY.md): <propósito>`) e `## Relationships`
   com uma linha por relação (`- **<de> → <para>**: <detalhe>`, com _(inferido — confirme)_
   quando for o caso). Não crie `contexts/` nem `docs/adr/`: as skills do Matt os criam sob
   demanda.
5. **`OPS-QUEUE.md`** — bloco `<!-- ws:begin detected -->…<!-- ws:end detected -->` com `.env` a
   preencher, conflitos de porta, relações inferidas e repos sem `AGENTS.md`; depois
   `## Itens manuais` com o que só um humano decide.
6. **`.claude/settings.json`** — `permissions.additionalDirectories` com os caminhos dos repos;
   `deny`: `Read(**/.env)`, `Read(**/.env.local)`, `Read(**/.env.*.local)`, `Read(**/.env.production)`,
   `Read(**/*.tfvars)`, `Read(**/*.pem)`, `Read(**/*.key)`, `Edit(**/.env)`, `Edit(**/*.tfvars)`,
   `Bash(git push --force:*)`, `Bash(git push -f:*)`, `Bash(gh pr merge:*)`; `ask`:
   `Bash(terraform apply:*)`, `Bash(terraform destroy:*)`, `Bash(git push:*)`.

### 5. Sem script para o dia a dia

| Comando do kit | Equivalente manual |
|---|---|
| `ws status` | para cada repo: `git -C <repo> fetch --prune` e `git -C <repo> status -sb` |
| `ws worktree <alias> <branch>` | `git -C <repo> fetch origin <base>` e `git -C <repo> worktree add -b <branch> .worktrees/<alias>/<slug> origin/<base>` (caminho absoluto do workspace) |
| `ws verify <alias>` | rode os comandos `fast` (e `full`) do repo no `workspace.json`, salvando a saída em `evidence/verify/<alias>-<data>/` |
| `ws clone` | `git clone <remote> <path>` para cada repo que faltar |

### 6. Relatório final

Liste o que cada repo é, os contratos encontrados e o que não deu para determinar (isso vai
para o `OPS-QUEUE.md`). Termine pedindo ao usuário para rodar `/workspace-init`, que configura
as skills do Matt Pocock (o passo 4 dele não depende de Python).
