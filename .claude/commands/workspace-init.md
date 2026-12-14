---
description: Read every repository of this workspace and complete the parts the detector cannot know (purposes, cross-repo contracts, glossary, pending decisions).
---

You are completing a multi-repo workspace that `ws.py` already scaffolded. Extra
instructions from the user, if any: $ARGUMENTS

1. Run `python ws.py refresh` (or `python ws.py init ...` if `workspace.json` is missing and the
   user named repositories), then `python ws.py show`. Read `AGENTS.md`, `workspace.json` and
   `OPS-QUEUE.md`.
2. For each repository in `workspace.json`, read — in a bounded way, grep first, never the whole
   tree — its `AGENTS.md`/`CLAUDE.md`/`README.md`, its entry points, routes/controllers, API
   clients, message topics/queues, shared packages, `.env.example` key names, Dockerfiles, CI and
   Terraform. Never open a real `.env`, `*.tfvars` or key file.
3. Fill, in pt-BR:
   - `purpose` of each repo in `workspace.json` (one sentence: what it is for, who uses it);
   - **Contratos cross-repo** in `AGENTS.md`: who exposes what to whom (HTTP endpoints and base
     URL variables, events/topics, shared packages, database ownership), where each secret lives
     and who injects it, who deploys what. Cite file paths. Replace the `_(a preencher)_` bullets;
   - a short ASCII flow diagram under **Contratos cross-repo** (browser → ui → api → db…);
   - **GLOSSARY-MAP.md**: the domain terms that appear in more than one repo, with canonical source
     paths; remove the example row;
   - **OPS-QUEUE.md** "Itens manuais": decisions/credentials a human must provide. Confirm or
     reject each inferred relation listed in the `detected` block.
4. Run `python ws.py refresh` again so purposes flow into the generated blocks.
5. Never edit text between `<!-- ws:begin ... -->` and `<!-- ws:end ... -->` (it is regenerated),
   and never edit, commit or push inside the product repositories.
6. Finish with a short report: what each repo is, the contracts you found, and what you could not
   determine (put those in OPS-QUEUE.md).
