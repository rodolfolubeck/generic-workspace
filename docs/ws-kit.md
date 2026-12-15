# ws-kit — como o workspace funciona

Um **workspace** é um repositório só de configuração que fica **ao lado** dos repositórios de
produto e os explica para humanos e para o Claude Code. Ele não contém código de produto: só o
mapa, as regras e as ferramentas que amarram os repositórios. O trabalho segue o fluxo principal
das skills do Matt Pocock (plugin `mattpocock-skills`).

```
projects/
├── meuproduto-workspace/   (este kit, renomeado)
├── meuproduto-api/
├── meuproduto-ui/
└── meuproduto-infra/
```

## O que o inicializador entende de cada repositório

| Item | Como detecta |
|---|---|
| **Stack e ferramenta** | `package.json` (npm/pnpm/yarn/bun), `pom.xml`/`build.gradle(.kts)` (Java/Kotlin, wrapper `mvnw`/`gradlew`), `go.mod`, `pyproject.toml`/`requirements.txt` (pip/uv/poetry/pipenv), `Cargo.toml`, `*.csproj`/`*.sln`, `pubspec.yaml`, `*.tf` |
| **Frameworks** | dependências declaradas (Spring Boot, Kafka, NestJS, Next.js, React, Angular, Vue, Expo, FastAPI, Django, Gin, Terraform providers…) |
| **Monorepo / multi-módulo** | `workspaces`, `pnpm-workspace.yaml`, `turbo.json`, `<modules>`, `include(...)` no Gradle, módulos Terraform — viram *membros* do projeto pai |
| **Papel** | frontend, backend, fullstack, infra, library, docs, assets — por frameworks, tipo de arquivo e dicas no nome (`-ui`, `-api`, `-infra`, `-logo`, `-plano`…) |
| **Checks** | scripts `typecheck`/`lint`/`test`/`build`, `mvn test`/`verify`, `gradlew test`/`build`, `go vet/test/build`, `ruff`/`mypy`/`pytest`, `cargo`, `terraform fmt/init/validate` |
| **Portas** | `server.port` do Spring, `--port`/`PORT=` nos scripts, `EXPOSE` do Dockerfile, `ports:` do compose; senão a porta padrão do framework |
| **Variáveis** | só os **nomes** em `.env.example`/`.env.sample`/`.env.template` (o `.env` real nunca é lido) |
| **Docker, CI, deploy** | Dockerfiles, serviços do compose, GitHub Actions/GitLab/Azure/Jenkins, Helm/K8s/CDK/Serverless |
| **Contratos de API** | `openapi*`/`swagger*`/`asyncapi*`, arquivos `.proto` |
| **Docs de agente** | `AGENTS.md`, `CLAUDE.md`, `.agents/`, `.cursorrules`, `copilot-instructions.md` |
| **Relações entre repos** | pacote de um repo usado por outro; `build: ../outro` no compose; nome de um repo citado em README/CI/Terraform/compose; frontend com `*_API_URL` e um único backend (inferido); infra única + repos com Dockerfile (inferido) |

Relações **inferidas** aparecem marcadas e vão para o `OPS-QUEUE.md` para você confirmar.

## O que é gerado

| Arquivo | Conteúdo | Ao rodar `refresh` |
|---|---|---|
| `workspace.json` | manifesto: alias, caminho, remoto, branch base, propósito, detecção | `detect` é refeito; `alias`, `purpose`, `path`, `remote`, `base` são seus e ficam |
| `AGENTS.md` | mapa: tabela de repos, relações, detalhes, contratos, regras de ouro, fluxo do Matt, contexto e tokens | só o bloco entre `<!-- ws:begin repos -->` e `<!-- ws:end repos -->` é reescrito |
| `CLAUDE.md` | `@AGENTS.md` + notas do Claude Code; o `/workspace-init` acrescenta `## Agent skills` | criado uma vez |
| `GLOSSARY-MAP.md` | índice de contextos no formato das skills do Matt: `## Contexts` (um por repo, apontando para `contexts/<alias>/GLOSSARY.md`) e `## Relationships` (as relações detectadas) | só o bloco `contexts` |
| `OPS-QUEUE.md` | pendências humanas: `.env` a preencher, conflitos de porta, relações a confirmar | só o bloco `detected` |
| `README.md` | README do workspace | só o bloco `readme-repos` (o README do kit é substituído no `init`) |
| `.claude/settings.json` | `additionalDirectories` com os repos + deny de segredos/force-push/merge | mesclado: suas regras ficam |

Criados depois, pelo agente:

| Arquivo | Quem cria |
|---|---|
| `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, `docs/agents/triage-labels.md` | `/workspace-init` (configuração das skills do Matt) |
| `contexts/<alias>/GLOSSARY.md`, `contexts/<alias>/docs/adr/` | `/domain-modeling`, via `/grill-with-docs`, quando o primeiro termo ou decisão de um repo é resolvido |
| `docs/adr/` | idem, para decisões que cruzam repositórios |

Glossários e ADRs moram **no workspace**, nunca nos repositórios de produto.

## Comandos

```sh
python ws.py init <repo>...            # cria (clona o que faltar, detecta, gera)
python ws.py init --file repos.txt     # um repo por linha
python ws.py add <repo>...             # adiciona
python ws.py remove <alias>            # remove do workspace (não apaga o checkout)
python ws.py refresh                   # re-detecta e regenera os blocos
python ws.py clone                     # máquina nova: clona o que falta, a partir do workspace.json
python ws.py status [--no-fetch]       # início de sessão
python ws.py verify <alias|pasta> [--full]   # roda os checks; logs em evidence/
python ws.py worktree <alias> <branch> [--base main]   # .worktrees/<alias>/<slug>
python ws.py doctor                    # ferramentas necessárias instaladas?
python ws.py show [alias]              # imprime a detecção
```

Formas de informar um repositório:

- caminho local: `../lumer-ui`, `C:\projects\lumer-ui`, `~/projects/lumer-ui`
- URL git de qualquer host: `https://github.com/org/repo.git`, `git@gitlab.com:org/repo.git`, URL do Entire/Azure DevOps
- `owner/repo` (GitHub)
- nome solto (`lumer-ui`) — se já existir ao lado do workspace, ou com `--owner <org>`

Opções úteis: `--parent <pasta>` (onde ficam/clonam os repos; padrão: pasta-mãe do workspace),
`--depth 1`, `--no-clone`, `--dry-run`, `--project "Nome do produto"`.

## O papel do agente (`/workspace-init`)

A detecção é determinística: ela sabe *o que* cada repo é, mas não *por que* ele existe nem os
contratos finos entre eles. O comando `/workspace-init` (em `.claude/commands/`) aplica o
workspace com o agente:

- o **propósito** de cada repo no `workspace.json`;
- **Contratos cross-repo** no `AGENTS.md` (endpoints, eventos, pacotes, variáveis, segredos, deploy);
- a confirmação das relações inferidas no **OPS-QUEUE.md**;
- a **configuração das skills do Matt Pocock**, no lugar do `/setup-matt-pocock-skills` (que
  assume um repositório só): confere o plugin, pergunta o rastreador de issues (por padrão, as
  issues de cada repositório de produto, com `gh -R <owner/repo>`), grava
  `docs/agents/issue-tracker.md`, `docs/agents/domain.md` (multi-contexto, `contexts/<alias>/`) e,
  se a skill `triage` existir, `docs/agents/triage-labels.md`; por fim, a seção `## Agent skills`
  do `CLAUDE.md`.

Ele nunca edita os repositórios de produto nem os blocos gerados, e não cria glossários nem ADRs
antecipadamente.

## O fluxo de trabalho

Depois do `/workspace-init`, o `AGENTS.md` conduz todo trabalho pelo fluxo principal do Matt:
`/grill-with-docs` → (`/to-spec` → `/to-tickets`, se não couber numa sessão) → `/implement`
(`ws worktree` → `/tdd` → `ws verify --full` → `/code-review`) → `/pr` → `/retro`. Entradas
laterais: `/triage`, `/diagnosing-bugs`, `/wayfinder`. O `/ask-matt` é o roteador quando não está
claro qual skill usar. O `ws` entra onde o Matt não chega: um worktree por repositório e o gate
de checks antes da revisão.

## Segurança

- O `.env` real nunca é lido pela detecção — só os nomes das chaves dos arquivos de exemplo.
- `.claude/settings.json` nega leitura de `.env`, `*.tfvars`, `*.pem` e `*.key`, e nega
  `git push --force` e `gh pr merge`; `terraform apply/destroy` e `git push` pedem confirmação.
- `.worktrees/` e `evidence/` são ignorados pelo git.

## Requisitos

O kit é autocontido: só texto, nada pré-compilado e nada a baixar depois do `git clone`.

1. **git**, sempre.
2. **Python 3.9+** para o `ws.py` (só biblioteca padrão): `ws.cmd` (Windows) e `./ws` (Linux,
   macOS, Git Bash) o encontram (`py -3`, `python3` ou `python`).
3. Sem Python, o agente segue [`agent-init.md`](agent-init.md) e gera os mesmos arquivos à mão.
4. Claude Code com o plugin `mattpocock-skills`, para o fluxo de trabalho.

`WS_ROOT` faz um `ws.py` copiado para outro lugar agir sobre a pasta indicada.
