# ws-kit — como o workspace funciona

Um **workspace** é um repositório só de configuração que fica **ao lado** dos repositórios de
produto e os explica para humanos e agentes (Claude Code, OpenCode, Codex). Ele não contém
código de produto: só o mapa, as regras e as ferramentas que amarram os repositórios.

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
| `AGENTS.md` | mapa: tabela de repos, relações, detalhes, contratos, regras de ouro, fluxo | só o bloco entre `<!-- ws:begin repos -->` e `<!-- ws:end repos -->` é reescrito |
| `CLAUDE.md` | `@AGENTS.md` + notas do Claude Code | criado uma vez |
| `GLOSSARY-MAP.md` | uma palavra por conceito entre os repos | criado uma vez |
| `OPS-QUEUE.md` | pendências humanas: `.env` a preencher, conflitos de porta, relações a confirmar | só o bloco `detected` |
| `README.md` | README do workspace | só o bloco `readme-repos` (o README do kit é substituído no `init`) |
| `opencode.jsonc` | `references` + permissões (segredos negados, checkouts principais edit-deny) | reescrito enquanto a 1ª linha for `// ws:managed` |
| `.claude/settings.json` | `additionalDirectories` com os repos + deny de segredos/force-push/merge | mesclado: suas regras ficam |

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
contratos finos entre eles. O comando `/workspace-init` (Claude Code em `.claude/commands/`,
OpenCode em `.opencode/command/`) manda o agente ler os repositórios e completar:

- o **propósito** de cada repo no `workspace.json`;
- **Contratos cross-repo** no `AGENTS.md` (endpoints, eventos, pacotes, variáveis, segredos, deploy);
- os termos do **GLOSSARY-MAP.md**;
- a confirmação das relações inferidas no **OPS-QUEUE.md**.

Ele nunca edita os repositórios de produto nem os blocos gerados.

## Segurança

- O `.env` real nunca é lido pela detecção — só os nomes das chaves dos arquivos de exemplo.
- `.claude/settings.json` e `opencode.jsonc` negam leitura de `.env`, `*.tfvars`, `*.pem`,
  `*.key`, e negam `git push --force` e `gh pr merge`; `terraform apply/destroy` pedem confirmação.
- `.worktrees/` e `evidence/` são ignorados pelo git.

## Requisitos

Só **git**. Os wrappers escolhem o melhor jeito de rodar:

1. `ws.cmd` (Windows) / `./ws` (Linux, macOS, Git Bash) usam Python 3.9+ se existir;
2. senão, o executável de `bin/` da plataforma — `ws.exe`, `ws-linux-x64`, `ws-macos-arm64` —
   que embute o Python (PyInstaller) e não precisa de instalação nem de rede;
3. se a máquina não puder rodar nem isso, o agente segue [`agent-init.md`](agent-init.md) e
   gera os mesmos arquivos à mão.

Os executáveis são reconstruídos pelo workflow `build-binaries` sempre que o `ws.py` muda em
`main`, testados (`--version` + um `init` de verdade) e commitados em `bin/` com
`SHA256SUMS`. Para conferir no Windows: `certutil -hashfile bin\ws.exe SHA256`.
O executável trata a pasta acima de `bin/` como o workspace (ou `WS_ROOT`, se definido).
