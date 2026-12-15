<!-- ws:kit-readme -->
# generic-workspace

Kit genérico de **workspace multi-repositório** para humanos e o **Claude Code**. Você passa os
repositórios; o inicializador os **lê, entende e monta o workspace**: mapa (`AGENTS.md`),
manifesto, relações entre repos, checks, portas, permissões do agente e scripts de sessão. O
trabalho segue o **fluxo das skills do Matt Pocock** (`/grill-with-docs` → … → `/retro`).

```
projects/
├── meuproduto-workspace/   ← este kit
├── meuproduto-api/         ← Spring Boot / Go / Node / Python…
├── meuproduto-ui/          ← React / Angular / Vue / Expo…
└── meuproduto-infra/       ← Terraform / Helm / CDK…
```

## Um workspace = um produto

O workspace é sempre o contexto de um **produto inteiro**: o conjunto de repositórios que, juntos,
formam o produto. A sessão do Claude Code roda nele e enxerga todos de uma vez.

- **Um `init` só, com todos os repositórios.** Repositório novo depois: `ws add`, e
  `/workspace-init` de novo. Repositórios mudaram: `ws refresh`.
- **Cada repositório continua com o próprio contexto:** glossário e ADRs em
  `contexts/<alias>/`; decisões entre repositórios em `docs/adr/`; dentro de um repositório, o
  `AGENTS.md`/`README.md` dele prevalece.
- **Vários produtos, vários workspaces** (`acme-workspace`, `outro-workspace`). Um repositório
  compartilhado, como uma biblioteca, pode entrar em mais de um: o workspace só aponta para o
  caminho, não copia nada.
- **Produto de um repositório só?** O kit não acrescenta muito: abra o Claude Code no próprio
  repositório e rode `/setup-matt-pocock-skills` lá. O workspace vale a partir de dois
  repositórios que precisam conversar.

## Começar

```sh
# 1. copie o kit com o nome do seu produto (ou "Use this template" no GitHub)
git clone https://github.com/rodolfolubeck/generic-workspace meuproduto-workspace
cd meuproduto-workspace
rm -rf .git && git init

# 2. passe todos os repositórios do produto de uma vez — caminho local, URL git, owner/repo
./ws init ../meuproduto-api https://github.com/org/meuproduto-ui.git org/meuproduto-infra
# Windows: ws.cmd init ..\meuproduto-api ...

# 3. abra o Claude Code nesta pasta e aplique o workspace com o agente
claude            # depois: /workspace-init
```

O `init` clona o que faltar ao lado do workspace, detecta cada repositório e gera:

| Arquivo | Para quê |
|---|---|
| `workspace.json` | manifesto (fonte de verdade; reproduz o workspace em outra máquina com `ws.py clone`) |
| `AGENTS.md` | o mapa: repos, papéis, stacks, checks, portas, relações, regras e o fluxo de trabalho |
| `CLAUDE.md` | importa o `AGENTS.md`; recebe a seção `## Agent skills` no `/workspace-init` |
| `GLOSSARY-MAP.md` | índice de contextos das skills do Matt: um contexto por repositório |
| `OPS-QUEUE.md` | pendências humanas (env, conflitos de porta, relações a confirmar) |
| `.claude/settings.json` | repos liberados em `additionalDirectories` + segredos negados |

O `/workspace-init` é a aplicação com o agente: ele lê os repositórios, completa propósitos e
contratos entre eles e **configura as skills do Matt Pocock** — rastreador de issues de cada
repositório (`docs/agents/issue-tracker.md`), labels de triagem, documentos de domínio
(`docs/agents/domain.md`) e a seção `## Agent skills` do `CLAUDE.md`. Ele precisa do plugin
`mattpocock-skills` (`/plugin install mattpocock-skills@claude-plugins-official`).

## Dia a dia

Todo trabalho segue o fluxo principal do Matt; na dúvida, `/ask-matt`.

```text
/bootstrap                  início de sessão (ws status: fetch + branch/dirty de cada repo)
/grill-with-docs            afia a ideia; termos e ADRs ficam em contexts/<alias>/ e docs/adr/
/to-spec → /to-tickets      quando não cabe numa sessão
/implement                  ws worktree → /tdd → ws verify --full → /code-review
/pr                         um PR por repositório
/retro                      melhora o ambiente para a próxima vez
```

Entradas laterais: `/triage` (issues que chegaram de fora), `/diagnosing-bugs` (algo quebrado),
`/wayfinder` (esforço grande e nebuloso).

```sh
./ws status                      # fetch + branch/dirty de cada repo
./ws worktree api feat/login     # edita num worktree, não no checkout principal
./ws verify api --full           # roda os checks detectados; logs em evidence/
./ws add ../meuproduto-docs      # novo repositório
./ws refresh                     # re-detecta; seu texto fora dos blocos gerados fica
./ws doctor                      # ferramentas necessárias instaladas?
```

## Autocontido

O kit é um repositório de texto: `git clone` traz tudo e nada é baixado depois.

| Situação da máquina | Como roda |
|---|---|
| Tem Python 3.9+ | `./ws …` ou `ws.cmd …` rodam o `ws.py` (só biblioteca padrão) |
| Sem Python | o agente monta o workspace seguindo [`docs/agent-init.md`](docs/agent-init.md) |

Detalhes do que é detectado, do que é regenerado e do papel do agente:
[`docs/ws-kit.md`](docs/ws-kit.md). Para reconstruir este kit byte a byte a partir de um único
arquivo: [`docs/REBUILD.md`](docs/REBUILD.md).

## Desenvolver o kit

```sh
python -m unittest discover -s tests -v
python tools/gen_rebuild_md.py      # depois de commitar: regenera docs/REBUILD.md
```

Licença MIT.
