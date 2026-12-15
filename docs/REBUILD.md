# REBUILD — generic-workspace (reconstrução exata, byte a byte)

> Documento autossuficiente para **outro agente** reconstruir o repositório
> `rodolfolubeck/generic-workspace` exatamente como está no GitHub no commit
> `96e64dced5643e314d096a4e23e9e6e3945b0a7a` (`96e64dc`), sem nenhuma diferença.
> Gerado por `tools/gen_rebuild_md.py` a partir do próprio repositório: todo conteúdo abaixo é a
> cópia literal dos arquivos versionados, com hashes para prova.

## 0. Contrato (inegociável)

1. O resultado é **idêntico ao repositório publicado**: os mesmos 16 arquivos + este documento,
   mesmos caminhos, mesmos bytes, mesmos modos (`100644`/`100755`), nada a mais, nada a menos.
2. A prova de identidade é o **tree git**: com os 16 arquivos, `git write-tree` tem de dar
   **`b8f9b7da1cd0fc12dd9cc4d6605b13d62111f3b7`**. Esse hash é calculado sobre caminhos + modos + conteúdo de todos os arquivos; se
   ele bate, não existe diferença possível. Se não bate, a reconstrução **falhou** — não entregue,
   ache o arquivo divergente pela tabela da seção 3.
3. **Proibido** interpretar, resumir, traduzir, "melhorar", reformatar, reindentar, trocar aspas,
   corrigir "erros", reordenar, completar ou remover qualquer coisa dos arquivos. Cada arquivo é
   copiado **caractere por caractere** do seu bloco na seção 5, incluindo acentos (ou a falta
   deles), comentários, linhas em branco, espaços e a presença ou ausência de quebra de linha final.
4. Codificação: **UTF-8 sem BOM**. Quebra de linha: **LF (`\n`) em todos os arquivos**, inclusive
   `ws.cmd` (no repositório ele é guardado com LF; o `.gitattributes` só o converte para CRLF ao
   fazer checkout no Windows — o blob continua LF). Nenhum `\r` em lugar nenhum.
5. O kit é **autocontido**: só texto, nada pré-compilado, nada a baixar. Não crie binários, não
   adicione dependências.
6. Os marcadores `<!-- ws:begin ... -->` / `<!-- ws:end ... -->` e `<!-- ws:kit-readme -->` citados
   no código fazem parte do comportamento — copie como estão.
7. O histórico de commits **não** faz parte do contrato (hashes de commit dependem de autor e data
   e não podem ser reproduzidos honestamente). O que é idêntico é o conteúdo (tree).
8. **Este próprio documento** também é versionado, em `docs/REBUILD.md`. Ele não pode conter o próprio hash,
   então a verificação é em duas etapas: (a) os 16 arquivos do kit dão exatamente o tree
   `b8f9b7da1cd0fc12dd9cc4d6605b13d62111f3b7`; (b) depois, este arquivo é copiado **byte a byte** (o mesmo arquivo que você está
   lendo, sem nenhuma alteração) para `docs/REBUILD.md`, e o tree final tem de ser igual ao de `main` no
   GitHub do commit que publicou este documento
   (`git ls-remote https://github.com/rodolfolubeck/generic-workspace.git main` → `git rev-parse <commit>^{tree}`).

## 1. Como reconstruir

### Caminho A — automático (recomendado; exige Python 3.9+ e `git`, nada a baixar)

1. Salve este arquivo como `REBUILD.md` **fora** da pasta alvo.
2. Extraia a ferramenta embutida (seção 7) para `rebuild_ws.py`, também fora da pasta alvo
   (o mesmo comando funciona em sh/bash e no PowerShell):

   ```sh
   python -c "import re,sys;t=open(sys.argv[1],encoding='utf-8').read();m=re.search(r'<!-- ws-rebuild-tool -->\n(\x60{4,})python\n(.*?)\n\1\n',t,re.S);open('rebuild_ws.py','w',encoding='utf-8',newline='\n').write(m.group(2)+'\n')" REBUILD.md
   ```

3. Rode, apontando para uma pasta **vazia** (ela vira o repositório):

   ```sh
   python rebuild_ws.py REBUILD.md ../generic-workspace
   ```

   A ferramenta escreve cada arquivo, confere tamanho + SHA-256 + SHA-1 de blob de cada um, faz
   `git init -b main`, `git add -A`, aplica `--chmod=+x` nos arquivos `100755` e compara
   `git write-tree` com `b8f9b7da1cd0fc12dd9cc4d6605b13d62111f3b7`. Ela imprime `IDENTICO: tree ...` ou aborta mostrando o primeiro
   arquivo divergente. Por fim copia este documento para `docs/REBUILD.md` e imprime o tree final
   (seção 0, item 8). Opções: `--no-git`, `--no-self`.

### Caminho B — manual (sem Python; só `git`)

1. Crie a pasta alvo e rode `git init -b main` e `git config core.autocrlf false` nela.
2. Crie as pastas: `.claude/commands/`, `.github/workflows/`, `docs/`, `tests/`, `tools/`.
3. Para **cada** marcador `ws-rebuild:file` da seção 5, crie o arquivo em `path` com o conteúdo
   **exato** entre a linha de abertura do bloco (a linha de crases logo após o marcador, que tem um
   rótulo de linguagem) e a linha de fechamento (a mesma quantidade de crases, sozinha na linha).
   As linhas de crases **não** fazem parte do arquivo. Se `trailing-newline="yes"`, o arquivo
   termina com exatamente um `\n` depois da última linha do bloco; se `"no"`, termina sem ele.
   Use uma ferramenta de escrita que grave UTF-8 sem BOM e LF.
4. `git add -A`; para cada arquivo de modo `100755` (`ws`, `ws.py`):
   `git update-index --chmod=+x <path>`.
5. Confira cada arquivo: `git hash-object <path>` tem de ser igual à coluna `git blob SHA-1`.
6. Confira o todo: `git write-tree` tem de imprimir `b8f9b7da1cd0fc12dd9cc4d6605b13d62111f3b7`.
7. Copie este documento, sem alterar nenhum byte, para `docs/REBUILD.md` e rode `git add -A` (seção 0, item 8).
8. Opcional: `git commit` (seção 6) e `git remote add origin ...`.

### Verificação de comportamento (depois que o tree bate)

- `python -m unittest discover -s tests -v` → os 18 testes passam.
- `python ws.py --version` → imprime `1.2.0`.
- `./ws --version` (Linux/macOS/Git Bash) e `ws.cmd --version` (Windows) → a mesma versão.

## 2. Estrutura final (exatamente estes 16 arquivos + `docs/REBUILD.md`, e nenhum outro)

Não crie `__pycache__`, `.worktrees/`, `evidence/`, `workspace.json`, `AGENTS.md`, `CLAUDE.md`,
`GLOSSARY-MAP.md`, `OPS-QUEUE.md`, `contexts/`, `docs/agents/`, `docs/adr/` nem nenhum outro
arquivo: eles **não** estão no kit — só aparecem quando o usuário roda `ws init` e
`/workspace-init` num projeto real.

```text
generic-workspace/
    .claude/
        commands/
            bootstrap.md
            workspace-init.md
    .gitattributes
    .github/
        workflows/
            ci.yml
    .gitignore
    LICENSE
    README.md
    docs/
        agent-init.md
        ws-kit.md
    repos.example.txt
    tests/
        test_ws.py
    tools/
        gen_rebuild_md.py
        rebuild_ws.py
    ws
    ws.cmd
    ws.py
```

Modos: `ws`, `ws.py` são `100755` (executáveis); todos os outros são `100644`.

## 3. Manifesto de verificação

Tree esperado (sem `docs/REBUILD.md`): `b8f9b7da1cd0fc12dd9cc4d6605b13d62111f3b7` · Commit de referência: `96e64dced5643e314d096a4e23e9e6e3945b0a7a`

| # | Caminho | Modo | Bytes | git blob SHA-1 | SHA-256 |
|---|---|---|---|---|---|
| 1 | `.claude/commands/bootstrap.md` | `100644` | 369 | `afafa75cd84f984d9bcccf5a74fb7b823ca3e491` | `b78a8d815f896baf355fa2cabe2ef48db5d64bd9e40892bf039518f2a17667f3` |
| 2 | `.claude/commands/workspace-init.md` | `100644` | 5127 | `0f56098d3fdc56f009bbfbe15de6823bdbe8cef2` | `e91bb1fe2f7105c6c323a96167b35672187b11b7beb87196377e4432a9e406e9` |
| 3 | `.gitattributes` | `100644` | 39 | `4b887bf0f0d287bea91fabb7e143fe0b4ca46a20` | `61ed2c4effbbe5060e2a745e9e8416080aa5cc7bc0e3eda2cd1bc7feefc994ff` |
| 4 | `.github/workflows/ci.yml` | `100644` | 794 | `ba7b52dd752d7cc9ce5047b45c4b9b50b4503c5c` | `c6271be198daab352e2a9c07cc13d8dfaa9ccdfa55f638599b603c76e7e0c440` |
| 5 | `.gitignore` | `100644` | 239 | `d77f376e15a74e6ae52c134ca1347e6f2bc9c387` | `0404e8f685d6354991f80feaa73916e481fbd3548067ca6ff5ae9743a3fd791c` |
| 6 | `LICENSE` | `100644` | 1071 | `cc4e72fbabd2a14dd74d57d5f1c438b8ebeb282f` | `a59addca8a064e9ef77d997443fab073963ad2afc397b029536897e11f47ad63` |
| 7 | `README.md` | `100644` | 5359 | `ea99e119f6bb64986da609d358529082f3a10eba` | `0b0ea8cf15efc618294b32a8dd9217ed79ec84e49571740a480b69b122eaa9e7` |
| 8 | `docs/agent-init.md` | `100644` | 9062 | `45381adf7073442bc133e9dba63b74fe35d7a578` | `73cad071c5d918cf700039d9e5858f7cf0be31ae567da6fce6ec14e53cf2f775` |
| 9 | `docs/ws-kit.md` | `100644` | 8140 | `dd49bda18a30c543fb87b7be984171a3107443f5` | `92ea74b631dd972650bcf9b2e30e0ca88bedd38fc60d389acb97581525a480f1` |
| 10 | `repos.example.txt` | `100644` | 221 | `10220c1f43b6316606db7b2aa728a7350562dc31` | `20cccfa1bc1e51acd05ab9c7c69a5efa244f09276c4840d979a803b4cd085072` |
| 11 | `tests/test_ws.py` | `100644` | 14680 | `f7f474a799cdb35b2e46dee6264c5d1decd0ce1d` | `1632f924dc2ec62576b361f75519d1a24654d914b96b9676c9282aafa13dff46` |
| 12 | `tools/gen_rebuild_md.py` | `100644` | 18038 | `819cbf59e94a326be10d34762afb9850b48370ae` | `29ecfef36a2df76b9c914d4dae22fa8e537fbf8f6206611c9aab05d4255bbf94` |
| 13 | `tools/rebuild_ws.py` | `100644` | 4445 | `c01e4849184fb467192226676afb56f6be9a53fc` | `e24529d8aa18edb77e3e5e86959efb00301508e160d1834ca22a911fadeee09e` |
| 14 | `ws` | `100755` | 496 | `24d5d8f302fa9e2dbe0765cf2dbd9efeb3ce3e44` | `21796c9062e79ed3a6455eaaa2b8a7b5096dfc8d2143af4edb88729b91d095da` |
| 15 | `ws.cmd` | `100644` | 581 | `cb8f79cef3cbb69a477433bdd7830dc2adb12d4e` | `a0a8b11b4e317d18636688e4c207b46de8c62be5f5abe7170ceffbbc3d4f9633` |
| 16 | `ws.py` | `100755` | 73362 | `bc0380abfc8d4014ce1d5644278710d9c76b51bd` | `9185347750321fbd1655569fe339831410695ced097f6c03cdfc32fe3dda2374` |
| 17 | `docs/REBUILD.md` | `100644` | — | — | — (este documento, seção 0, item 8) |

<!-- ws-rebuild:tree sha1="b8f9b7da1cd0fc12dd9cc4d6605b13d62111f3b7" commit="96e64dced5643e314d096a4e23e9e6e3945b0a7a" files="16" self="docs/REBUILD.md" -->

## 4. DNA do workspace (o que cada peça faz e por que existe)

Esta seção explica o comportamento para que o agente entenda o que está reconstruindo. Ela **não
substitui** os arquivos: em qualquer dúvida, o conteúdo literal da seção 5 vence.

### 4.1 O que é

Um kit **genérico de workspace multi-repositório** para humanos e o **Claude Code**. O workspace é
um repositório **só de configuração** que fica **ao lado** dos repositórios de produto
(`projects/meuproduto-workspace/`, `projects/meuproduto-api/`, ...) e os explica: mapa, regras,
relações, checks, portas, permissões e scripts de sessão. Ele nunca contém código de produto e
nunca edita os repositórios de produto. Todo o trabalho segue o **fluxo principal das skills do
Matt Pocock** (plugin `mattpocock-skills@claude-plugins-official`). Não há suporte a OpenCode nem
Codex.

### 4.2 Núcleo: `ws.py` (versão `1.2.0`, só biblioteca padrão, Python 3.9+)

- **Raiz do workspace**: a pasta do `ws.py`, ou `WS_ROOT` se definido. Manifesto: `workspace.json`.
- **Subcomandos**: `init` (clona o que faltar, detecta, gera), `add`, `remove` (tira do manifesto,
  não apaga checkout), `refresh` (re-detecta e regenera só os blocos gerados), `clone` (máquina
  nova, a partir do `workspace.json`), `status [--no-fetch]` (fetch + branch/dirty), `verify
  <alias|pasta> [--full]` (roda checks; logs em `evidence/`), `worktree <alias> <branch> [--base
  main]` (cria em `.worktrees/<alias>/<slug>`), `doctor`, `show [alias]`, `--version`.
- **Formas de apontar um repo**: caminho local, URL git de qualquer host, `owner/repo` (GitHub),
  nome solto ao lado do workspace ou com `--owner`. Opções: `--parent`, `--depth`, `--no-clone`,
  `--dry-run`, `--project`, `--file repos.txt`.
- **Detecção determinística por repo**: stack/ferramenta (npm/pnpm/yarn/bun, Maven/Gradle com
  wrappers, Go, pip/uv/poetry/pipenv, Cargo, .NET, Flutter, Terraform), frameworks, monorepos como
  membros, papel (frontend/backend/fullstack/infra/library/docs/assets), checks rápidos e
  completos, portas, **só os nomes** das variáveis dos `.env.example` (o `.env` real nunca é lido),
  Docker/CI/deploy, contratos (OpenAPI/AsyncAPI/proto), docs de agente do próprio repo.
- **Relações entre repos**: pacote usado por outro, `build: ../outro` no compose, nome citado em
  README/CI/Terraform/compose, frontend com `*_API_URL` e um único backend (inferida), infra única +
  repos com Dockerfile (inferida). Inferidas vão marcadas e caem no `OPS-QUEUE.md`.
- **Arquivos gerados num workspace real** (não versionados neste kit): `workspace.json`, `AGENTS.md`
  (mapa + regras de ouro + **Como o trabalho flui** com o fluxo do Matt + **Contexto e tokens**),
  `CLAUDE.md` (`@AGENTS.md` + aponta o `/workspace-init`), `GLOSSARY-MAP.md` (índice de contextos no
  formato das skills do Matt: `## Contexts` com um contexto por repo apontando para
  `contexts/<alias>/GLOSSARY.md`, e `## Relationships` com as relações detectadas), `OPS-QUEUE.md`,
  `README.md` (substitui o do kit, que começa com `<!-- ws:kit-readme -->`), `.claude/settings.json`
  (mesclado, preserva regras do usuário).
- **Regra de ouro do `refresh`**: só reescreve o texto entre `<!-- ws:begin NOME -->` e
  `<!-- ws:end NOME -->` (`repos`, `contexts`, `detected`, `readme-repos`); o resto é preservado.
  No manifesto, `detect` é refeito; `alias`, `purpose`, `path`, `remote`, `base` são do usuário.
- **Segurança embutida**: o settings nega leitura de `.env`, `*.tfvars`, `*.pem`, `*.key`, nega
  `git push --force`/`-f` e `gh pr merge`; `terraform apply/destroy` e `git push` pedem
  confirmação. `.worktrees/` e `evidence/` são ignorados pelo git.

### 4.3 Wrappers: autocontido, sem nada a baixar

- `ws` (sh, `100755`): tenta `python3` e depois `python` com versão ≥ 3.9 → `exec` no `ws.py`;
  senão erro apontando para `docs/agent-init.md`, saída 1.
- `ws.cmd` (Windows): tenta `py -3`, depois `python` (≥ 3.9); senão erro e `exit /b 1`.
- Sem Python: `docs/agent-init.md`, roteiro para o Claude Code gerar os mesmos arquivos à mão,
  copiando os templates literais do `ws.py`.

### 4.4 Claude Code e as skills do Matt Pocock

- `/bootstrap`: roda `ws status`, reporta literalmente e para.
- `/workspace-init` (a aplicação com o agente): roda `ws refresh`/`init` e `show`, lê os repos de
  forma limitada, completa `purpose`, **Contratos cross-repo** com diagrama ASCII e o
  `OPS-QUEUE.md`; depois **configura as skills do Matt** no lugar do `/setup-matt-pocock-skills`:
  confere o plugin, pergunta o rastreador de issues (padrão: as issues de cada repositório de
  produto, com `gh -R <owner/repo>`), escreve `docs/agents/issue-tracker.md`,
  `docs/agents/domain.md` (multi-contexto: `contexts/<alias>/` no workspace, decisões entre repos
  em `docs/adr/`), `docs/agents/triage-labels.md` se a skill `triage` existir, e a seção
  `## Agent skills` do `CLAUDE.md`. Nunca cria glossário nem ADR antecipadamente (são criados sob
  demanda por `/domain-modeling`).
- **Fluxo principal** gravado no `AGENTS.md`: `/grill-with-docs` → (`/to-spec` → `/to-tickets` se
  não couber numa sessão) → `/implement` (`ws worktree` → `/tdd` → `ws verify --full` →
  `/code-review`) → `/pr` (um PR por repositório) → `/retro`. Entradas laterais: `/triage`,
  `/diagnosing-bugs`, `/wayfinder`; `/wizard` para passos humanos; `/ask-matt` como roteador.

### 4.5 CI

`ci.yml`: `python -m unittest discover -s tests -v` em ubuntu/windows/macos com Python 3.13, mais
ubuntu-22.04 com 3.9 e windows com 3.10; macOS não bloqueia (`continue-on-error`).

### 4.6 Testes

`tests/test_ws.py` (unittest, sem dependências), 18 testes: `test_roles`, `test_node_details`, `test_kotlin_spring`, `test_terraform_modules_are_members`, `test_monorepo_members`, `test_go`, `test_relations`, `test_generated_files`, `test_refresh_keeps_manual_text`, `test_no_other_agents_mentioned`, `test_glossary_map_is_a_matt_context_index`, `test_agents_md_follows_matt_main_flow`, `test_refresh_keeps_manual_text_in_glossary_map`, `test_refresh_leaves_glossary_map_without_block_alone`, `test_status_and_worktree`, `test_no_prebuilt_binaries_or_other_agents`, `test_workspace_init_sets_up_matt_skills`, `test_ws_root_env`.

### 4.7 Ferramentas do próprio kit

`tools/gen_rebuild_md.py` gera este documento a partir do commit atual; `tools/rebuild_ws.py` é a
ferramenta de reconstrução embutida na seção 7.

### 4.8 Convenções do repositório

`.gitattributes`: tudo `text=auto eol=lf`, `*.cmd` com CRLF no checkout. `.gitignore`: worktrees,
evidence, `.env*` (exceto `.env.example`), `*.tfvars` (exceto `.example`), caches Python, arquivos
de SO/editor e `.claude/settings.local.json`. Licença MIT. README, docs e templates gerados em
português (pt-BR); comandos de agente, workflows e ajuda do CLI em inglês — mantenha cada idioma
onde está.

## 5. Conteúdo literal de cada arquivo

Formato de cada entrada: um marcador HTML `ws-rebuild:file` com os metadados, a linha de abertura
(4+ crases + linguagem), o conteúdo exato, a linha de fechamento (mesmas crases) e o marcador
`ws-rebuild:end`. O número de crases de cada bloco é maior que qualquer sequência de crases dentro
do arquivo, então nada dentro do conteúdo fecha o bloco.

### `.claude/commands/bootstrap.md`

Modo `100644` · 369 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path=".claude/commands/bootstrap.md" mode="100644" bytes="369" git-blob-sha1="afafa75cd84f984d9bcccf5a74fb7b823ca3e491" sha256="b78a8d815f896baf355fa2cabe2ef48db5d64bd9e40892bf039518f2a17667f3" trailing-newline="yes" -->
````markdown
---
description: Sync the workspace and every repository (session start).
---

Run `ws.cmd status` on Windows or `./ws status` elsewhere and report its output verbatim, then stop. Do not edit files or start
other work. If a repository is MISSING, dirty or behind, quote that line and ask whether the
session should proceed (missing ones can be cloned with `ws clone`).
````
<!-- ws-rebuild:end -->

### `.claude/commands/workspace-init.md`

Modo `100644` · 5127 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path=".claude/commands/workspace-init.md" mode="100644" bytes="5127" git-blob-sha1="0f56098d3fdc56f009bbfbe15de6823bdbe8cef2" sha256="e91bb1fe2f7105c6c323a96167b35672187b11b7beb87196377e4432a9e406e9" trailing-newline="yes" -->
````markdown
---
description: Apply the workspace with the agent - read every repository, complete what the detector cannot know (purposes, cross-repo contracts, pending decisions) and set up the Matt Pocock skills flow.
---

You are applying a multi-repo workspace that `ws.py` scaffolds. Extra instructions from the
user, if any: $ARGUMENTS

0. Run the kit through its wrapper: `ws.cmd` on Windows, `./ws` elsewhere. It only needs
   Python 3.9+ (standard library; nothing to install or download). If the machine has no
   Python, follow `docs/agent-init.md` instead of steps 1 and 5 and write the files yourself.
1. Run `ws refresh` (or `ws init ...` if `workspace.json` is missing and the user named
   repositories), then `ws show`. Read `AGENTS.md`, `workspace.json`, `GLOSSARY-MAP.md` and
   `OPS-QUEUE.md`.
2. For each repository in `workspace.json`, read - in a bounded way, grep first, never the whole
   tree - its `AGENTS.md`/`CLAUDE.md`/`README.md`, its entry points, routes/controllers, API
   clients, message topics/queues, shared packages, `.env.example` key names, Dockerfiles, CI and
   Terraform. Never open a real `.env`, `*.tfvars` or key file.
3. Fill, in pt-BR:
   - `purpose` of each repo in `workspace.json` (one sentence: what it is for, who uses it);
   - **Contratos cross-repo** in `AGENTS.md`: who exposes what to whom (HTTP endpoints and base
     URL variables, events/topics, shared packages, database ownership), where each secret lives
     and who injects it, who deploys what. Cite file paths. Replace the `_(a preencher)_` bullets;
   - a short ASCII flow diagram under **Contratos cross-repo** (browser -> ui -> api -> db...);
   - **OPS-QUEUE.md** "Itens manuais": decisions/credentials a human must provide. Confirm or
     reject each inferred relation listed in the `detected` block.
4. Set up the Matt Pocock skills. This step replaces `/setup-matt-pocock-skills` for a multi-repo
   workspace; do not run that skill here. Ask one question at a time, recommended answer first.
   a. **Plugin.** Check that the `mattpocock-skills` plugin is installed (its skills, such as
      `grill-with-docs`, `tdd` and `code-review`, are available to you). If it is not, stop this
      step and ask the user to run `/plugin install mattpocock-skills@claude-plugins-official`,
      then `/workspace-init` again. Its seed templates live in the plugin's
      `setup-matt-pocock-skills` skill folder (find it under `~/.claude/plugins/`); read them.
   b. **Issue tracker.** This workspace holds no product code, so issues belong to the product
      repositories. Recommend each repository's own GitHub Issues when its `remote` is on GitHub
      (GitLab Issues via `glab` when it is on GitLab); the alternatives are local markdown under
      `.scratch/<feature>/` in this workspace, or another tracker the user describes in one
      paragraph. Write `docs/agents/issue-tracker.md` from the matching seed template, adapted:
      a table `alias | tracker | target` (`owner/repo` derived from each repo's `remote` URL in
      `workspace.json`); every
      `gh`/`glab` command carries `-R <owner/repo>` of the repository the work is about; work that
      spans repositories is one issue per repository, each linking the others.
   c. **Triage labels.** Only if the `triage` skill is installed: ask whether to keep the default
      labels (recommended: yes). Write `docs/agents/triage-labels.md` from the seed and create
      the labels missing in each repository's tracker (`gh label create -R <owner/repo>`, or
      `glab label create -R <owner/repo>` on GitLab).
   d. **Domain docs.** Multi-context, fixed, no question: write `docs/agents/domain.md` from the
      seed `domain.md`, adapted: `GLOSSARY-MAP.md` at the workspace root lists one context per
      repository; each context's `GLOSSARY.md` and ADRs live in this workspace under
      `contexts/<alias>/` (`GLOSSARY.md`, `docs/adr/`), never inside the product repositories;
      decisions that span repositories go in `docs/adr/` at the workspace root. They are created
      lazily by `/domain-modeling`: do not create any glossary or ADR now.
   e. **`## Agent skills`** block in `CLAUDE.md`: add it, or update it in place if it exists, with
      one line each for `### Issue tracker`, `### Triage labels` (only when step c ran) and
      `### Domain docs` ("multi-context: one context per repository, under `contexts/<alias>/`"),
      each pointing at its `docs/agents/*.md` file. End the block with: "Never run
      `/setup-matt-pocock-skills` in this workspace, even when a skill asks for it; re-run
      `/workspace-init` instead."
5. Run `ws refresh` again so purposes flow into the generated blocks.
6. Never edit text between `<!-- ws:begin ... -->` and `<!-- ws:end ... -->` (it is regenerated),
   and never edit, commit or push inside the product repositories.
7. Finish with a short report: what each repo is, the contracts you found, what you could not
   determine (put those in OPS-QUEUE.md), and how work starts from now on: `/grill-with-docs`
   for the next idea or change, `/ask-matt` when unsure which skill fits.
````
<!-- ws-rebuild:end -->

### `.gitattributes`

Modo `100644` · 39 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path=".gitattributes" mode="100644" bytes="39" git-blob-sha1="4b887bf0f0d287bea91fabb7e143fe0b4ca46a20" sha256="61ed2c4effbbe5060e2a745e9e8416080aa5cc7bc0e3eda2cd1bc7feefc994ff" trailing-newline="yes" -->
````text
* text=auto eol=lf
*.cmd text eol=crlf
````
<!-- ws-rebuild:end -->

### `.github/workflows/ci.yml`

Modo `100644` · 794 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path=".github/workflows/ci.yml" mode="100644" bytes="794" git-blob-sha1="ba7b52dd752d7cc9ce5047b45c4b9b50b4503c5c" sha256="c6271be198daab352e2a9c07cc13d8dfaa9ccdfa55f638599b603c76e7e0c440" trailing-newline="yes" -->
````yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
jobs:
  test:
    strategy:
      fail-fast: false
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
        python: ["3.13"]
        include:
          - os: ubuntu-22.04 # oldest supported Python still published for this runner
            python: "3.9"
          - os: windows-latest
            python: "3.10"
    runs-on: ${{ matrix.os }}
    timeout-minutes: 15
    # macOS runner queues are flaky; a stuck macOS job must not mark the kit as broken.
    continue-on-error: ${{ startsWith(matrix.os, 'macos') }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
      - run: python -m unittest discover -s tests -v
````
<!-- ws-rebuild:end -->

### `.gitignore`

Modo `100644` · 239 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path=".gitignore" mode="100644" bytes="239" git-blob-sha1="d77f376e15a74e6ae52c134ca1347e6f2bc9c387" sha256="0404e8f685d6354991f80feaa73916e481fbd3548067ca6ff5ae9743a3fd791c" trailing-newline="yes" -->
````text
# worktrees and per-session evidence are local
.worktrees/
evidence/
# secrets
.env
.env.*
!.env.example
*.tfvars
!*.tfvars.example
# python
__pycache__/
*.pyc
# OS / editors
.DS_Store
Thumbs.db
.idea/
.vscode/
.claude/settings.local.json
````
<!-- ws-rebuild:end -->

### `LICENSE`

Modo `100644` · 1071 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="LICENSE" mode="100644" bytes="1071" git-blob-sha1="cc4e72fbabd2a14dd74d57d5f1c438b8ebeb282f" sha256="a59addca8a064e9ef77d997443fab073963ad2afc397b029536897e11f47ad63" trailing-newline="yes" -->
````text
MIT License

Copyright (c) 2026 Rodolfo Lubeck

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
````
<!-- ws-rebuild:end -->

### `README.md`

Modo `100644` · 5359 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="README.md" mode="100644" bytes="5359" git-blob-sha1="ea99e119f6bb64986da609d358529082f3a10eba" sha256="0b0ea8cf15efc618294b32a8dd9217ed79ec84e49571740a480b69b122eaa9e7" trailing-newline="yes" -->
````markdown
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
````
<!-- ws-rebuild:end -->

### `docs/agent-init.md`

Modo `100644` · 9062 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="docs/agent-init.md" mode="100644" bytes="9062" git-blob-sha1="45381adf7073442bc133e9dba63b74fe35d7a578" sha256="73cad071c5d918cf700039d9e5858f7cf0be31ae567da6fce6ec14e53cf2f775" trailing-newline="yes" -->
````markdown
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
````
<!-- ws-rebuild:end -->

### `docs/ws-kit.md`

Modo `100644` · 8140 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="docs/ws-kit.md" mode="100644" bytes="8140" git-blob-sha1="dd49bda18a30c543fb87b7be984171a3107443f5" sha256="92ea74b631dd972650bcf9b2e30e0ca88bedd38fc60d389acb97581525a480f1" trailing-newline="yes" -->
````markdown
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
````
<!-- ws-rebuild:end -->

### `repos.example.txt`

Modo `100644` · 221 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="repos.example.txt" mode="100644" bytes="221" git-blob-sha1="10220c1f43b6316606db7b2aa728a7350562dc31" sha256="20cccfa1bc1e51acd05ab9c7c69a5efa244f09276c4840d979a803b4cd085072" trailing-newline="yes" -->
````text
# One repository per line: local path, git URL (any host), owner/repo, or a name next to the workspace.
# python ws.py init --file repos.txt
../meuproduto-api
https://github.com/org/meuproduto-ui.git
org/meuproduto-infra
````
<!-- ws-rebuild:end -->

### `tests/test_ws.py`

Modo `100644` · 14680 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="tests/test_ws.py" mode="100644" bytes="14680" git-blob-sha1="f7f474a799cdb35b2e46dee6264c5d1decd0ce1d" sha256="1632f924dc2ec62576b361f75519d1a24654d914b96b9676c9282aafa13dff46" trailing-newline="yes" -->
````python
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
````
<!-- ws-rebuild:end -->

### `tools/gen_rebuild_md.py`

Modo `100644` · 18038 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="tools/gen_rebuild_md.py" mode="100644" bytes="18038" git-blob-sha1="819cbf59e94a326be10d34762afb9850b48370ae" sha256="29ecfef36a2df76b9c914d4dae22fa8e537fbf8f6206611c9aab05d4255bbf94" trailing-newline="yes" -->
````python
#!/usr/bin/env python3
"""Gera docs/REBUILD.md a partir do commit HEAD: um unico arquivo que reconstroi o kit byte a byte.

Uso (na raiz do kit, depois de commitar):  python tools/gen_rebuild_md.py [saida.md]

Cada arquivo versionado (menos o proprio docs/REBUILD.md) entra literalmente, com tamanho,
SHA-256 e SHA-1 de blob git; o tree esperado e calculado sem o proprio documento. A ferramenta
tools/rebuild_ws.py vai embutida no fim. So biblioteca padrao.
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
SELF = "docs/REBUILD.md"   # este documento, versionado no proprio repositorio
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / SELF
TOOL = KIT / "tools" / "rebuild_ws.py"
SLUG = "rodolfolubeck/generic-workspace"


def git(*a, env=None) -> bytes:
    return subprocess.run(["git", "-C", str(KIT), *a], capture_output=True, check=True, env=env).stdout


dirty = [ln for ln in git("status", "--porcelain").decode().splitlines() if not ln.endswith(SELF)]
if dirty:
    sys.exit("gen_rebuild_md: commit first; uncommitted changes:\n" + "\n".join(dirty))
HEAD = git("rev-parse", "HEAD").decode().strip()
SHORT = HEAD[:7]
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
    git("read-tree", "HEAD", env=env)
    git("rm", "--cached", "-q", "--ignore-unmatch", SELF, env=env)
    TREE = git("write-tree", env=env).decode().strip()

entries = []
for rec in git("ls-tree", "-r", "-l", "-z", "HEAD").split(b"\0"):
    if not rec:
        continue
    meta, path = rec.split(b"\t", 1)
    mode, _typ, sha, size = meta.decode().split()
    path = path.decode()
    if path == SELF:
        continue
    data = git("cat-file", "blob", sha)
    assert len(data) == int(size) and hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == sha, path
    text = data.decode("utf-8")  # o kit e so texto: um arquivo nao-UTF-8 aborta aqui
    assert "\r" not in text and not text.startswith("﻿"), f"{path}: CR ou BOM no blob"
    entries.append(dict(path=path, mode=mode, sha=sha, size=int(size), text=text,
                        sha256=hashlib.sha256(data).hexdigest()))

total = len(entries)
dirs = sorted({str(Path(e["path"]).parent).replace("\\", "/") for e in entries} - {"."})
by_path = {e["path"]: e for e in entries}
version = re.search(r'^VERSION = "([^"]+)"', by_path["ws.py"]["text"], re.M).group(1)
tests = re.findall(r"^    def (test_\w+)", by_path["tests/test_ws.py"]["text"], re.M)
execs = [e["path"] for e in entries if e["mode"] == "100755"]


def fence_for(text: str) -> str:
    runs = [len(m) for m in re.findall(r"`+", text)] or [0]
    return "`" * max(4, max(runs) + 1)


LANG = {".py": "python", ".md": "markdown", ".yml": "yaml", ".cmd": "bat", ".txt": "text"}


def lang(p: str) -> str:
    return "sh" if p == "ws" else LANG.get(Path(p).suffix, "text")


def tree_view() -> str:
    lines, seen = ["generic-workspace/"], set()
    for p in sorted(e["path"] for e in entries):
        parts = p.split("/")
        for d in range(1, len(parts)):
            key = "/".join(parts[:d])
            if key not in seen:
                seen.add(key)
                lines.append("    " * d + parts[d - 1] + "/")
        lines.append("    " * len(parts) + parts[-1])
    return "\n".join(lines)


out = []
w = out.append

w(f"""# REBUILD — generic-workspace (reconstrução exata, byte a byte)

> Documento autossuficiente para **outro agente** reconstruir o repositório
> `{SLUG}` exatamente como está no GitHub no commit
> `{HEAD}` (`{SHORT}`), sem nenhuma diferença.
> Gerado por `tools/gen_rebuild_md.py` a partir do próprio repositório: todo conteúdo abaixo é a
> cópia literal dos arquivos versionados, com hashes para prova.

## 0. Contrato (inegociável)

1. O resultado é **idêntico ao repositório publicado**: os mesmos {total} arquivos + este documento,
   mesmos caminhos, mesmos bytes, mesmos modos (`100644`/`100755`), nada a mais, nada a menos.
2. A prova de identidade é o **tree git**: com os {total} arquivos, `git write-tree` tem de dar
   **`{TREE}`**. Esse hash é calculado sobre caminhos + modos + conteúdo de todos os arquivos; se
   ele bate, não existe diferença possível. Se não bate, a reconstrução **falhou** — não entregue,
   ache o arquivo divergente pela tabela da seção 3.
3. **Proibido** interpretar, resumir, traduzir, "melhorar", reformatar, reindentar, trocar aspas,
   corrigir "erros", reordenar, completar ou remover qualquer coisa dos arquivos. Cada arquivo é
   copiado **caractere por caractere** do seu bloco na seção 5, incluindo acentos (ou a falta
   deles), comentários, linhas em branco, espaços e a presença ou ausência de quebra de linha final.
4. Codificação: **UTF-8 sem BOM**. Quebra de linha: **LF (`\\n`) em todos os arquivos**, inclusive
   `ws.cmd` (no repositório ele é guardado com LF; o `.gitattributes` só o converte para CRLF ao
   fazer checkout no Windows — o blob continua LF). Nenhum `\\r` em lugar nenhum.
5. O kit é **autocontido**: só texto, nada pré-compilado, nada a baixar. Não crie binários, não
   adicione dependências.
6. Os marcadores `<!-- ws:begin ... -->` / `<!-- ws:end ... -->` e `<!-- ws:kit-readme -->` citados
   no código fazem parte do comportamento — copie como estão.
7. O histórico de commits **não** faz parte do contrato (hashes de commit dependem de autor e data
   e não podem ser reproduzidos honestamente). O que é idêntico é o conteúdo (tree).
8. **Este próprio documento** também é versionado, em `{SELF}`. Ele não pode conter o próprio hash,
   então a verificação é em duas etapas: (a) os {total} arquivos do kit dão exatamente o tree
   `{TREE}`; (b) depois, este arquivo é copiado **byte a byte** (o mesmo arquivo que você está
   lendo, sem nenhuma alteração) para `{SELF}`, e o tree final tem de ser igual ao de `main` no
   GitHub do commit que publicou este documento
   (`git ls-remote https://github.com/{SLUG}.git main` → `git rev-parse <commit>^{{tree}}`).

## 1. Como reconstruir

### Caminho A — automático (recomendado; exige Python 3.9+ e `git`, nada a baixar)

1. Salve este arquivo como `REBUILD.md` **fora** da pasta alvo.
2. Extraia a ferramenta embutida (seção 7) para `rebuild_ws.py`, também fora da pasta alvo
   (o mesmo comando funciona em sh/bash e no PowerShell):

   ```sh
   python -c "import re,sys;t=open(sys.argv[1],encoding='utf-8').read();m=re.search(r'<!-- ws-rebuild-tool -->\\n(\\x60{{4,}})python\\n(.*?)\\n\\1\\n',t,re.S);open('rebuild_ws.py','w',encoding='utf-8',newline='\\n').write(m.group(2)+'\\n')" REBUILD.md
   ```

3. Rode, apontando para uma pasta **vazia** (ela vira o repositório):

   ```sh
   python rebuild_ws.py REBUILD.md ../generic-workspace
   ```

   A ferramenta escreve cada arquivo, confere tamanho + SHA-256 + SHA-1 de blob de cada um, faz
   `git init -b main`, `git add -A`, aplica `--chmod=+x` nos arquivos `100755` e compara
   `git write-tree` com `{TREE}`. Ela imprime `IDENTICO: tree ...` ou aborta mostrando o primeiro
   arquivo divergente. Por fim copia este documento para `{SELF}` e imprime o tree final
   (seção 0, item 8). Opções: `--no-git`, `--no-self`.

### Caminho B — manual (sem Python; só `git`)

1. Crie a pasta alvo e rode `git init -b main` e `git config core.autocrlf false` nela.
2. Crie as pastas: {", ".join(f"`{d}/`" for d in dirs)}.
3. Para **cada** marcador `ws-rebuild:file` da seção 5, crie o arquivo em `path` com o conteúdo
   **exato** entre a linha de abertura do bloco (a linha de crases logo após o marcador, que tem um
   rótulo de linguagem) e a linha de fechamento (a mesma quantidade de crases, sozinha na linha).
   As linhas de crases **não** fazem parte do arquivo. Se `trailing-newline="yes"`, o arquivo
   termina com exatamente um `\\n` depois da última linha do bloco; se `"no"`, termina sem ele.
   Use uma ferramenta de escrita que grave UTF-8 sem BOM e LF.
4. `git add -A`; para cada arquivo de modo `100755` ({", ".join(f"`{p}`" for p in execs)}):
   `git update-index --chmod=+x <path>`.
5. Confira cada arquivo: `git hash-object <path>` tem de ser igual à coluna `git blob SHA-1`.
6. Confira o todo: `git write-tree` tem de imprimir `{TREE}`.
7. Copie este documento, sem alterar nenhum byte, para `{SELF}` e rode `git add -A` (seção 0, item 8).
8. Opcional: `git commit` (seção 6) e `git remote add origin ...`.

### Verificação de comportamento (depois que o tree bate)

- `python -m unittest discover -s tests -v` → os {len(tests)} testes passam.
- `python ws.py --version` → imprime `{version}`.
- `./ws --version` (Linux/macOS/Git Bash) e `ws.cmd --version` (Windows) → a mesma versão.

## 2. Estrutura final (exatamente estes {total} arquivos + `{SELF}`, e nenhum outro)

Não crie `__pycache__`, `.worktrees/`, `evidence/`, `workspace.json`, `AGENTS.md`, `CLAUDE.md`,
`GLOSSARY-MAP.md`, `OPS-QUEUE.md`, `contexts/`, `docs/agents/`, `docs/adr/` nem nenhum outro
arquivo: eles **não** estão no kit — só aparecem quando o usuário roda `ws init` e
`/workspace-init` num projeto real.

```text
{tree_view()}
```

Modos: {", ".join(f"`{p}`" for p in execs)} são `100755` (executáveis); todos os outros são `100644`.

## 3. Manifesto de verificação

Tree esperado (sem `{SELF}`): `{TREE}` · Commit de referência: `{HEAD}`

| # | Caminho | Modo | Bytes | git blob SHA-1 | SHA-256 |
|---|---|---|---|---|---|
""")
for i, e in enumerate(entries, 1):
    w(f"| {i} | `{e['path']}` | `{e['mode']}` | {e['size']} | `{e['sha']}` | `{e['sha256']}` |\n")
w(f"| {total + 1} | `{SELF}` | `100644` | — | — | — (este documento, seção 0, item 8) |\n")
w(f"\n{'<!-- '}ws-rebuild:tree sha1=\"{TREE}\" commit=\"{HEAD}\" files=\"{total}\" self=\"{SELF}\" -->\n\n")

w(f"""## 4. DNA do workspace (o que cada peça faz e por que existe)

Esta seção explica o comportamento para que o agente entenda o que está reconstruindo. Ela **não
substitui** os arquivos: em qualquer dúvida, o conteúdo literal da seção 5 vence.

### 4.1 O que é

Um kit **genérico de workspace multi-repositório** para humanos e o **Claude Code**. O workspace é
um repositório **só de configuração** que fica **ao lado** dos repositórios de produto
(`projects/meuproduto-workspace/`, `projects/meuproduto-api/`, ...) e os explica: mapa, regras,
relações, checks, portas, permissões e scripts de sessão. Ele nunca contém código de produto e
nunca edita os repositórios de produto. Todo o trabalho segue o **fluxo principal das skills do
Matt Pocock** (plugin `mattpocock-skills@claude-plugins-official`). Não há suporte a OpenCode nem
Codex.

### 4.2 Núcleo: `ws.py` (versão `{version}`, só biblioteca padrão, Python 3.9+)

- **Raiz do workspace**: a pasta do `ws.py`, ou `WS_ROOT` se definido. Manifesto: `workspace.json`.
- **Subcomandos**: `init` (clona o que faltar, detecta, gera), `add`, `remove` (tira do manifesto,
  não apaga checkout), `refresh` (re-detecta e regenera só os blocos gerados), `clone` (máquina
  nova, a partir do `workspace.json`), `status [--no-fetch]` (fetch + branch/dirty), `verify
  <alias|pasta> [--full]` (roda checks; logs em `evidence/`), `worktree <alias> <branch> [--base
  main]` (cria em `.worktrees/<alias>/<slug>`), `doctor`, `show [alias]`, `--version`.
- **Formas de apontar um repo**: caminho local, URL git de qualquer host, `owner/repo` (GitHub),
  nome solto ao lado do workspace ou com `--owner`. Opções: `--parent`, `--depth`, `--no-clone`,
  `--dry-run`, `--project`, `--file repos.txt`.
- **Detecção determinística por repo**: stack/ferramenta (npm/pnpm/yarn/bun, Maven/Gradle com
  wrappers, Go, pip/uv/poetry/pipenv, Cargo, .NET, Flutter, Terraform), frameworks, monorepos como
  membros, papel (frontend/backend/fullstack/infra/library/docs/assets), checks rápidos e
  completos, portas, **só os nomes** das variáveis dos `.env.example` (o `.env` real nunca é lido),
  Docker/CI/deploy, contratos (OpenAPI/AsyncAPI/proto), docs de agente do próprio repo.
- **Relações entre repos**: pacote usado por outro, `build: ../outro` no compose, nome citado em
  README/CI/Terraform/compose, frontend com `*_API_URL` e um único backend (inferida), infra única +
  repos com Dockerfile (inferida). Inferidas vão marcadas e caem no `OPS-QUEUE.md`.
- **Arquivos gerados num workspace real** (não versionados neste kit): `workspace.json`, `AGENTS.md`
  (mapa + regras de ouro + **Como o trabalho flui** com o fluxo do Matt + **Contexto e tokens**),
  `CLAUDE.md` (`@AGENTS.md` + aponta o `/workspace-init`), `GLOSSARY-MAP.md` (índice de contextos no
  formato das skills do Matt: `## Contexts` com um contexto por repo apontando para
  `contexts/<alias>/GLOSSARY.md`, e `## Relationships` com as relações detectadas), `OPS-QUEUE.md`,
  `README.md` (substitui o do kit, que começa com `<!-- ws:kit-readme -->`), `.claude/settings.json`
  (mesclado, preserva regras do usuário).
- **Regra de ouro do `refresh`**: só reescreve o texto entre `<!-- ws:begin NOME -->` e
  `<!-- ws:end NOME -->` (`repos`, `contexts`, `detected`, `readme-repos`); o resto é preservado.
  No manifesto, `detect` é refeito; `alias`, `purpose`, `path`, `remote`, `base` são do usuário.
- **Segurança embutida**: o settings nega leitura de `.env`, `*.tfvars`, `*.pem`, `*.key`, nega
  `git push --force`/`-f` e `gh pr merge`; `terraform apply/destroy` e `git push` pedem
  confirmação. `.worktrees/` e `evidence/` são ignorados pelo git.

### 4.3 Wrappers: autocontido, sem nada a baixar

- `ws` (sh, `100755`): tenta `python3` e depois `python` com versão ≥ 3.9 → `exec` no `ws.py`;
  senão erro apontando para `docs/agent-init.md`, saída 1.
- `ws.cmd` (Windows): tenta `py -3`, depois `python` (≥ 3.9); senão erro e `exit /b 1`.
- Sem Python: `docs/agent-init.md`, roteiro para o Claude Code gerar os mesmos arquivos à mão,
  copiando os templates literais do `ws.py`.

### 4.4 Claude Code e as skills do Matt Pocock

- `/bootstrap`: roda `ws status`, reporta literalmente e para.
- `/workspace-init` (a aplicação com o agente): roda `ws refresh`/`init` e `show`, lê os repos de
  forma limitada, completa `purpose`, **Contratos cross-repo** com diagrama ASCII e o
  `OPS-QUEUE.md`; depois **configura as skills do Matt** no lugar do `/setup-matt-pocock-skills`:
  confere o plugin, pergunta o rastreador de issues (padrão: as issues de cada repositório de
  produto, com `gh -R <owner/repo>`), escreve `docs/agents/issue-tracker.md`,
  `docs/agents/domain.md` (multi-contexto: `contexts/<alias>/` no workspace, decisões entre repos
  em `docs/adr/`), `docs/agents/triage-labels.md` se a skill `triage` existir, e a seção
  `## Agent skills` do `CLAUDE.md`. Nunca cria glossário nem ADR antecipadamente (são criados sob
  demanda por `/domain-modeling`).
- **Fluxo principal** gravado no `AGENTS.md`: `/grill-with-docs` → (`/to-spec` → `/to-tickets` se
  não couber numa sessão) → `/implement` (`ws worktree` → `/tdd` → `ws verify --full` →
  `/code-review`) → `/pr` (um PR por repositório) → `/retro`. Entradas laterais: `/triage`,
  `/diagnosing-bugs`, `/wayfinder`; `/wizard` para passos humanos; `/ask-matt` como roteador.

### 4.5 CI

`ci.yml`: `python -m unittest discover -s tests -v` em ubuntu/windows/macos com Python 3.13, mais
ubuntu-22.04 com 3.9 e windows com 3.10; macOS não bloqueia (`continue-on-error`).

### 4.6 Testes

`tests/test_ws.py` (unittest, sem dependências), {len(tests)} testes: {", ".join(f"`{t}`" for t in tests)}.

### 4.7 Ferramentas do próprio kit

`tools/gen_rebuild_md.py` gera este documento a partir do commit atual; `tools/rebuild_ws.py` é a
ferramenta de reconstrução embutida na seção 7.

### 4.8 Convenções do repositório

`.gitattributes`: tudo `text=auto eol=lf`, `*.cmd` com CRLF no checkout. `.gitignore`: worktrees,
evidence, `.env*` (exceto `.env.example`), `*.tfvars` (exceto `.example`), caches Python, arquivos
de SO/editor e `.claude/settings.local.json`. Licença MIT. README, docs e templates gerados em
português (pt-BR); comandos de agente, workflows e ajuda do CLI em inglês — mantenha cada idioma
onde está.

## 5. Conteúdo literal de cada arquivo

Formato de cada entrada: um marcador HTML `ws-rebuild:file` com os metadados, a linha de abertura
(4+ crases + linguagem), o conteúdo exato, a linha de fechamento (mesmas crases) e o marcador
`ws-rebuild:end`. O número de crases de cada bloco é maior que qualquer sequência de crases dentro
do arquivo, então nada dentro do conteúdo fecha o bloco.

""")
for e in entries:
    text = e["text"]
    trailing = text.endswith("\n")
    body = text[:-1] if trailing else text
    f = fence_for(text)
    w(f"### `{e['path']}`\n\nModo `{e['mode']}` · {e['size']} bytes · termina com quebra de linha: "
      f"{'sim' if trailing else 'não'}.\n\n")
    w(f"{'<!-- '}ws-rebuild:file path=\"{e['path']}\" mode=\"{e['mode']}\" bytes=\"{e['size']}\" "
      f"git-blob-sha1=\"{e['sha']}\" sha256=\"{e['sha256']}\" trailing-newline=\"{'yes' if trailing else 'no'}\" -->\n")
    w(f"{f}{lang(e['path'])}\n{body}\n{f}\n{'<!-- '}ws-rebuild:end -->\n\n")

w(f"""## 6. Commit sugerido (opcional)

O histórico original não é reproduzível (seção 0, item 7). Para um commit único com o mesmo
conteúdo:

```sh
git add -A
git commit -m "feat: generic multi-repo workspace kit (rebuilt from REBUILD.md, tree {TREE[:12]})"
```

""")

tool = TOOL.read_text(encoding="utf-8")
tf = fence_for(tool)
w(f"""## 7. Ferramenta de reconstrução (`rebuild_ws.py`)

Extraia com o comando da seção 1 (ou copie o bloco literalmente). Só biblioteca padrão.

<!-- ws-rebuild-tool -->
{tf}python
{tool.rstrip(chr(10))}
{tf}
""")

data = "".join(out).encode("utf-8")
assert b"\r" not in data
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(data)
print(f"{OUT}: {len(data)} bytes, {total} arquivos, tree {TREE}")
````
<!-- ws-rebuild:end -->

### `tools/rebuild_ws.py`

Modo `100644` · 4445 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="tools/rebuild_ws.py" mode="100644" bytes="4445" git-blob-sha1="c01e4849184fb467192226676afb56f6be9a53fc" sha256="e24529d8aa18edb77e3e5e86959efb00301508e160d1834ca22a911fadeee09e" trailing-newline="yes" -->
````python
#!/usr/bin/env python3
"""Reconstroi o generic-workspace a partir do REBUILD.md, byte a byte, e prova a igualdade.

Uso:  python rebuild_ws.py <REBUILD.md> <pasta-alvo-vazia> [--no-git] [--no-self]

- Escreve cada arquivo embutido exatamente como esta no bloco (UTF-8, LF, sem BOM).
- Confere tamanho, SHA-256 e SHA-1 de blob git de cada arquivo; aborta na primeira diferenca.
- Com git disponivel: git init -b main, git add, aplica os modos 100755 e compara o
  git write-tree com o tree esperado. Igual = nenhuma diferenca com o GitHub.
- Por fim copia o proprio REBUILD.md para o caminho em que ele e versionado (docs/REBUILD.md),
  completando o repositorio publicado (--no-self para nao copiar).
So biblioteca padrao, nada a baixar. Python 3.9+.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

MARK = "<!-- " + "ws-rebuild:"          # montado em partes para este arquivo nao casar consigo mesmo
LINE = re.compile("^" + re.escape(MARK) + r"(file|tree) (.*) -->$")
ATTR = re.compile(r'([a-z0-9-]+)="([^"]*)"')


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def check(path: str, data: bytes, a: dict) -> None:
    got = (len(data), hashlib.sha256(data).hexdigest(), blob_sha1(data))
    want = (int(a["bytes"]), a["sha256"], a["git-blob-sha1"])
    if got != want:
        sys.exit(f"DIFERENCA em {path}: obtido {got}, esperado {want}")


def parse(md_text: str):
    lines = md_text.split("\n")
    i, files, tree = 0, [], None
    while i < len(lines):
        m = LINE.match(lines[i])
        if not m:
            i += 1
            continue
        kind, a = m.group(1), dict(ATTR.findall(m.group(2)))
        if kind == "tree":
            tree = a
        else:
            opening = lines[i + 1]
            fence = opening[: len(opening) - len(opening.lstrip("`"))]
            if len(fence) < 4:
                sys.exit(f"bloco mal formado para {a['path']}")
            j = i + 2
            while lines[j] != fence:
                j += 1
            body = "\n".join(lines[i + 2 : j])
            if a["trailing-newline"] == "yes":
                body += "\n"
            files.append((a, body.encode("utf-8")))
            i = j
        i += 1
    return files, tree


def main() -> None:
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    flags = {x for x in sys.argv[1:] if x.startswith("--")}
    if len(args) != 2:
        sys.exit(__doc__)
    md, dest = Path(args[0]), Path(args[1]).resolve()
    if dest.exists() and any(p.name != ".git" for p in dest.iterdir()):
        sys.exit(f"{dest} precisa estar vazia")
    raw = md.read_bytes()
    if b"\r" in raw:
        sys.exit(f"{md} tem CR (CRLF): salve-o de novo com LF, sem alterar nenhum outro byte")
    files, tree = parse(raw.decode("utf-8"))
    if tree is None or int(tree["files"]) != len(files):
        sys.exit("contagem de arquivos nao confere com o tree esperado")

    for a, data in files:
        check(a["path"], data, a)
        out = dest / a["path"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        if a["mode"] == "100755":
            out.chmod(0o755)
        print(f"ok   {a['mode']}  {a['path']}")

    if "--no-git" in flags:
        print("arquivos conferidos; comparacao de tree nao executada")
        return

    def g(*c):
        return subprocess.run(["git", "-C", str(dest), *c], check=True, capture_output=True, text=True).stdout.strip()

    if not (dest / ".git").exists():
        g("init", "-q", "-b", "main")
    g("config", "core.autocrlf", "false")
    g("add", "-A")
    for a, _ in files:
        if a["mode"] == "100755":
            g("update-index", "--chmod=+x", a["path"])
    got = g("write-tree")
    if got != tree["sha1"]:
        sys.exit(f"TREE DIFERENTE: obtido {got}, esperado {tree['sha1']}")
    print(f"IDENTICO: tree {got} == {tree['sha1']} (conteudo do commit {tree['commit']}, sem {tree['self']})")
    if "--no-self" in flags:
        return
    selfp = dest / tree["self"]
    selfp.parent.mkdir(parents=True, exist_ok=True)
    selfp.write_bytes(md.read_bytes())
    g("add", "-A")
    final = g("write-tree")
    print(f"+ {tree['self']} (este documento, copiado byte a byte)")
    print(f"tree final {final}: tem de ser igual a `git rev-parse origin/main^{{tree}}` do commit que publicou este documento")


if __name__ == "__main__":
    main()
````
<!-- ws-rebuild:end -->

### `ws`

Modo `100755` · 496 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="ws" mode="100755" bytes="496" git-blob-sha1="24d5d8f302fa9e2dbe0765cf2dbd9efeb3ce3e44" sha256="21796c9062e79ed3a6455eaaa2b8a7b5096dfc8d2143af4edb88729b91d095da" trailing-newline="yes" -->
````sh
#!/usr/bin/env sh
# ./ws <command> ...  — runs ws.py with Python 3.9+ (standard library only; nothing to download).
DIR="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
    exec "$py" "$DIR/ws.py" "$@"
  fi
done
echo "ws: Python 3.9+ not found." >&2
echo "ws: see docs/agent-init.md to build the workspace with your coding agent instead." >&2
exit 1
````
<!-- ws-rebuild:end -->

### `ws.cmd`

Modo `100644` · 581 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="ws.cmd" mode="100644" bytes="581" git-blob-sha1="cb8f79cef3cbb69a477433bdd7830dc2adb12d4e" sha256="a0a8b11b4e317d18636688e4c207b46de8c62be5f5abe7170ceffbbc3d4f9633" trailing-newline="yes" -->
````bat
@echo off
rem ws <command> ...  - runs ws.py with Python 3.9+ (standard library only; nothing to download).
setlocal
set "WS_DIR=%~dp0"
py -3 -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if not errorlevel 1 goto :py
python -c "import sys; sys.exit(0 if sys.version_info>=(3,9) else 1)" >nul 2>nul
if not errorlevel 1 goto :python
echo ws: Python 3.9+ not found. See docs\agent-init.md to build the workspace with your coding agent. 1>&2
exit /b 1
:py
py -3 "%WS_DIR%ws.py" %*
exit /b %ERRORLEVEL%
:python
python "%WS_DIR%ws.py" %*
exit /b %ERRORLEVEL%
````
<!-- ws-rebuild:end -->

### `ws.py`

Modo `100755` · 73362 bytes · termina com quebra de linha: sim.

<!-- ws-rebuild:file path="ws.py" mode="100755" bytes="73362" git-blob-sha1="bc0380abfc8d4014ce1d5644278710d9c76b51bd" sha256="9185347750321fbd1655569fe339831410695ced097f6c03cdfc32fe3dda2374" trailing-newline="yes" -->
````python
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
````
<!-- ws-rebuild:end -->

## 6. Commit sugerido (opcional)

O histórico original não é reproduzível (seção 0, item 7). Para um commit único com o mesmo
conteúdo:

```sh
git add -A
git commit -m "feat: generic multi-repo workspace kit (rebuilt from REBUILD.md, tree b8f9b7da1cd0)"
```

## 7. Ferramenta de reconstrução (`rebuild_ws.py`)

Extraia com o comando da seção 1 (ou copie o bloco literalmente). Só biblioteca padrão.

<!-- ws-rebuild-tool -->
````python
#!/usr/bin/env python3
"""Reconstroi o generic-workspace a partir do REBUILD.md, byte a byte, e prova a igualdade.

Uso:  python rebuild_ws.py <REBUILD.md> <pasta-alvo-vazia> [--no-git] [--no-self]

- Escreve cada arquivo embutido exatamente como esta no bloco (UTF-8, LF, sem BOM).
- Confere tamanho, SHA-256 e SHA-1 de blob git de cada arquivo; aborta na primeira diferenca.
- Com git disponivel: git init -b main, git add, aplica os modos 100755 e compara o
  git write-tree com o tree esperado. Igual = nenhuma diferenca com o GitHub.
- Por fim copia o proprio REBUILD.md para o caminho em que ele e versionado (docs/REBUILD.md),
  completando o repositorio publicado (--no-self para nao copiar).
So biblioteca padrao, nada a baixar. Python 3.9+.
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

MARK = "<!-- " + "ws-rebuild:"          # montado em partes para este arquivo nao casar consigo mesmo
LINE = re.compile("^" + re.escape(MARK) + r"(file|tree) (.*) -->$")
ATTR = re.compile(r'([a-z0-9-]+)="([^"]*)"')


def blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def check(path: str, data: bytes, a: dict) -> None:
    got = (len(data), hashlib.sha256(data).hexdigest(), blob_sha1(data))
    want = (int(a["bytes"]), a["sha256"], a["git-blob-sha1"])
    if got != want:
        sys.exit(f"DIFERENCA em {path}: obtido {got}, esperado {want}")


def parse(md_text: str):
    lines = md_text.split("\n")
    i, files, tree = 0, [], None
    while i < len(lines):
        m = LINE.match(lines[i])
        if not m:
            i += 1
            continue
        kind, a = m.group(1), dict(ATTR.findall(m.group(2)))
        if kind == "tree":
            tree = a
        else:
            opening = lines[i + 1]
            fence = opening[: len(opening) - len(opening.lstrip("`"))]
            if len(fence) < 4:
                sys.exit(f"bloco mal formado para {a['path']}")
            j = i + 2
            while lines[j] != fence:
                j += 1
            body = "\n".join(lines[i + 2 : j])
            if a["trailing-newline"] == "yes":
                body += "\n"
            files.append((a, body.encode("utf-8")))
            i = j
        i += 1
    return files, tree


def main() -> None:
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    flags = {x for x in sys.argv[1:] if x.startswith("--")}
    if len(args) != 2:
        sys.exit(__doc__)
    md, dest = Path(args[0]), Path(args[1]).resolve()
    if dest.exists() and any(p.name != ".git" for p in dest.iterdir()):
        sys.exit(f"{dest} precisa estar vazia")
    raw = md.read_bytes()
    if b"\r" in raw:
        sys.exit(f"{md} tem CR (CRLF): salve-o de novo com LF, sem alterar nenhum outro byte")
    files, tree = parse(raw.decode("utf-8"))
    if tree is None or int(tree["files"]) != len(files):
        sys.exit("contagem de arquivos nao confere com o tree esperado")

    for a, data in files:
        check(a["path"], data, a)
        out = dest / a["path"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        if a["mode"] == "100755":
            out.chmod(0o755)
        print(f"ok   {a['mode']}  {a['path']}")

    if "--no-git" in flags:
        print("arquivos conferidos; comparacao de tree nao executada")
        return

    def g(*c):
        return subprocess.run(["git", "-C", str(dest), *c], check=True, capture_output=True, text=True).stdout.strip()

    if not (dest / ".git").exists():
        g("init", "-q", "-b", "main")
    g("config", "core.autocrlf", "false")
    g("add", "-A")
    for a, _ in files:
        if a["mode"] == "100755":
            g("update-index", "--chmod=+x", a["path"])
    got = g("write-tree")
    if got != tree["sha1"]:
        sys.exit(f"TREE DIFERENTE: obtido {got}, esperado {tree['sha1']}")
    print(f"IDENTICO: tree {got} == {tree['sha1']} (conteudo do commit {tree['commit']}, sem {tree['self']})")
    if "--no-self" in flags:
        return
    selfp = dest / tree["self"]
    selfp.parent.mkdir(parents=True, exist_ok=True)
    selfp.write_bytes(md.read_bytes())
    g("add", "-A")
    final = g("write-tree")
    print(f"+ {tree['self']} (este documento, copiado byte a byte)")
    print(f"tree final {final}: tem de ser igual a `git rev-parse origin/main^{{tree}}` do commit que publicou este documento")


if __name__ == "__main__":
    main()
````
