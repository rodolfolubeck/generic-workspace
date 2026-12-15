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
