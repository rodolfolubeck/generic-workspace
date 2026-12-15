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
