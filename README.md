<!-- ws:kit-readme -->
# generic-workspace

Kit genérico de **workspace multi-repositório** para humanos e agentes de código
(Claude Code, OpenCode, Codex). Você passa os repositórios; o inicializador os **lê, entende
e monta o workspace**: mapa (`AGENTS.md`), manifesto, relações entre repos, checks, portas,
permissões do agente e scripts de sessão.

```
projects/
├── meuproduto-workspace/   ← este kit
├── meuproduto-api/         ← Spring Boot / Go / Node / Python…
├── meuproduto-ui/          ← React / Angular / Vue / Expo…
└── meuproduto-infra/       ← Terraform / Helm / CDK…
```

## Começar

```sh
# 1. copie o kit com o nome do seu produto (ou "Use this template" no GitHub)
git clone https://github.com/rodolfolubeck/generic-workspace meuproduto-workspace
cd meuproduto-workspace
rm -rf .git && git init

# 2. passe os repositórios — caminho local, URL git (GitHub, GitLab, Entire…), owner/repo
./ws init ../meuproduto-api https://github.com/org/meuproduto-ui.git org/meuproduto-infra
# Windows: ws.cmd init ..\meuproduto-api ...

# 3. abra o agente nesta pasta e deixe-o completar contratos e glossário
claude            # depois: /workspace-init
```

O `init` clona o que faltar ao lado do workspace, detecta cada repositório e gera:

| Arquivo | Para quê |
|---|---|
| `workspace.json` | manifesto (fonte de verdade; reproduz o workspace em outra máquina com `ws.py clone`) |
| `AGENTS.md` | o mapa que os agentes leem: repos, papéis, stacks, checks, portas, relações, regras |
| `CLAUDE.md` | importa o `AGENTS.md` no Claude Code |
| `GLOSSARY-MAP.md` | uma palavra por conceito entre os repos |
| `OPS-QUEUE.md` | pendências humanas (env, conflitos de porta, relações a confirmar) |
| `opencode.jsonc` | `references` + permissões para o OpenCode |
| `.claude/settings.json` | repos liberados em `additionalDirectories` + segredos negados |

## Dia a dia

```sh
python ws.py status                      # início de sessão: fetch + branch/dirty de cada repo
python ws.py worktree api feat/login     # edita num worktree, não no checkout principal
python ws.py verify api --full           # roda os checks detectados; logs em evidence/
python ws.py add ../meuproduto-docs      # novo repositório
python ws.py refresh                     # re-detecta; seu texto fora dos blocos gerados fica
python ws.py doctor                      # ferramentas necessárias instaladas?
```

## Roda em qualquer máquina, sem instalar nada

O kit é autocontido no próprio repositório — um `git clone` traz tudo:

| Situação da máquina | Como roda |
|---|---|
| Tem Python 3.9+ | `ws.cmd …` (Windows) ou `./ws …` usam o `ws.py` (só biblioteca padrão) |
| Sem Python | os mesmos `ws.cmd`/`./ws` caem nos executáveis de `bin/` (`ws.exe`, `ws-linux-x64`, `ws-macos-arm64`), com o Python embutido |
| Não pode rodar nada | o agente monta o workspace seguindo [`docs/agent-init.md`](docs/agent-init.md) |

Só o `git` é necessário (e, no `init`, acesso aos repositórios). Os executáveis são gerados pelo
GitHub Actions a cada mudança no `ws.py` e conferidos em `bin/SHA256SUMS`.

Detalhes do que é detectado, do que é regenerado e do papel do agente:
[`docs/ws-kit.md`](docs/ws-kit.md).

## Desenvolver o kit

```sh
python -m unittest discover -s tests -v
```

Licença MIT.
