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
