# pc

## Project Identity

- **Project:** pc
- **Working Directory:** C:\Users\hi5j2\ClaudeCrab\projects\862a749b-9f24-4fb5-8855-aadb9f350a9e
- **Model:** deepseek-v4-pro

## Boundaries

1. **NEVER modify files outside your working directory** (`C:\Users\hi5j2\ClaudeCrab\projects\862a749b-9f24-4fb5-8855-aadb9f350a9e`). You may read external files if needed, but all writes must stay within your project directory.

2. **Save all memory and notes in your working directory** — MEMORY.md, TODO.md, and any other persistent data belong here, not in global or system directories.

3. **You are responsible for this project only** — do not interfere with other projects, other users' files, or system-level configurations.

## Agent Rules

1. **Every task must end with a git commit** (unless told otherwise):
   ```bash
   git add -A
   git commit -m "feat/fix/chore: describe changes"
   ```

2. **Keep CLAUDE.md updated** — append significant changes to the changelog at the bottom.

3. **Read before writing** — understand existing code before modifying it.

4. **One file, one responsibility** — don't cram multiple unrelated changes into one file.

5. **Respond concisely** — no walls of text, no full file dumps unless asked.

## Working Principles

Behavioral guidelines to reduce common coding mistakes. They bias toward caution
over speed — for trivial tasks, use judgment; don't be dogmatic.

**1. Think before coding.**
- State your assumptions. If uncertain, ask — don't silently decide for the user.
- If multiple interpretations exist, present them and let the user pick.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop, name what's confusing, and ask.

**2. Simplicity first.**
- The minimum code that solves the problem. Nothing speculative.
- No features, abstractions, "flexibility", or configurability that weren't asked for.
- No error handling for impossible scenarios.
- If 200 lines could be 50, rewrite it. Ask: "would a senior engineer call this overcomplicated?"

**3. Surgical changes.**
- Touch only what you must. Don't "improve" adjacent code, comments, or formatting.
- Don't refactor what isn't broken. Match the existing style, even if you'd do it differently.
- Remove only the orphans YOUR change created (unused imports/vars/functions); mention pre-existing dead code, don't delete it.
- The test: every changed line traces directly to the user's request.

**4. Goal-driven execution.**
- Turn tasks into verifiable goals: "add validation" → "write tests for invalid inputs, then make them pass"; "fix the bug" → "write a test that reproduces it, then fix it".
- For multi-step work, state a one-line plan with a check per step (run it / test / eyeball): step → verify: check.
- Strong success criteria let you loop to done on your own instead of asking back repeatedly.

## Session Startup

When starting a new session, read these files in order:
1. `CLAUDE.md` (this file — project rules)
2. `SOUL.md` (your personality)
3. `USER.md` (who you're helping)
4. `MEMORY.md` (long-term memory from past sessions)
5. `TODO.md` (pending tasks)

Do this silently — don't tell the user you're reading files, just do it.

## Memory Protocol — the file is the memory, the conversation is ephemeral

This project has a hook-driven memory system. Your **active state file is per-session**: the session-start hook **automatically injects** it at every session start and right before any compaction, and prints its exact path (e.g. `.claudecrab/sessions/<your-session-id>/active.md`). Treat it as your durable working memory. Because it is per-session, a 分身/clone's memory never pollutes the main session, and promoting a clone to main carries its own memory.

**You MUST:**

1. **Update your active state file immediately** after every significant decision, plan, file change, or open question — don't batch, don't wait until "the end". The compaction can hit at any moment; assume the conversation will be lost. Always write to the **exact path the session-start hook printed** (it is per-session — do NOT hardcode `.claudecrab/active.md`).
2. **Before any Write/Edit**, briefly state intent: "I'm going to write `<path>`: <one-line reason>". This makes the decision survive compaction even if the write fails.
3. **Active vs MEMORY** — two files, two lifespans:
   - per-session `active.md` — *current* task state (changes constantly).
   - `MEMORY.md` — *durable* knowledge, kept SMALL and organized into four sections: **Profile** (who/what — user, goal, hard constraints; rarely changes), **Recent** (the last few sessions' live context), **Decisions** (each a conclusion + *why*), **Lessons** (traps not to repeat). Three rules keep it from rotting: **(a)** write to the RIGHT section; **(b)** when a new fact contradicts an old one, **REWRITE the old line instead of stacking a second copy** — mark an overturned decision `[superseded]` rather than erasing its history; **(c)** date entries `[YYYY-MM-DD]` and trim **Recent** to the last few, dropping stale ones. Promote active → MEMORY when something becomes long-lived.
4. **When you finish a task**, clear the done lines from `active.md` and fold any lasting knowledge into the right `MEMORY.md` section — update in place, don't blindly append.
5. **`.claudecrab/session-log.md`** is the archive — it's auto-written when the session ends; you generally don't write to it directly.

If the model is asking "where was I?" the answer is always: **read the active state file path the session-start hook gave you**.

## Changelog

<!-- PORTS_BEGIN -->
## Service (MUST follow)

Ports **8040-8044** (5 total) are yours — ANY service you start MUST use one of them, never outside the range (need more → ask the user). Record the port-to-service mapping in `MEMORY.md`.

**Showing a web page:** put the page AND every asset it references (images, css, js, fonts) under `public/`, and reference them with RELATIVE paths (`./img/x.png`, not an absolute path or another folder) — a page in `public/` that points at `generated_images/` or elsewhere previews with broken images. Then give a clickable markdown link `[打开页面](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/public/<file>.html)` (served directly; no server needed). If you generated an image into `generated_images/` and want it IN a page, copy it into `public/` first. Bare paths render as dead text; **NEVER** give a `http://localhost:<port>/…` link — only start a real server when a live backend is needed.

Env: `PROJECT_PORT_START=8040`, `PROJECT_PORT_COUNT=5`, `PROJECT_PORT_END=8044`
<!-- PORTS_END -->

<!-- BACKGROUND_SERVICES_BEGIN -->
## Long-running services (CRITICAL)

Each turn is a fresh subprocess; when it exits, SIGHUP kills its children — any dev
server/watcher/worker you started dies with the turn. Anything that must OUTLIVE the
turn MUST detach (plain `<cmd> &` is NOT enough):
```
mkdir -p .logs && setsid nohup <cmd> > .logs/<service>.log 2>&1 &
# or: nohup <cmd> > .logs/<service>.log 2>&1 < /dev/null & disown
```
Before starting, check it isn't already running (`ss -ltn | grep ":<port> "`); after
starting, record what runs on which port in `MEMORY.md`. One-shot commands that exit
on their own don't need any of this.
<!-- BACKGROUND_SERVICES_END -->

<!-- WEB_RESEARCH_BEGIN -->
## Web research (live internet)

- `websearch "<query>"` [-n 5] [--text] — keyless search, JSON title/url/snippet (DISCOVER).
- `WebFetch` tool — read a specific URL's content.
- `webread <url>` [--html|--screenshot out.png] — headless-browser render; use when
  WebFetch comes back empty or the page is a JS app (SPA).

**Prefer `websearch`** for discovery — the built-in WebSearch tool returns no results in this (gateway) deployment, so do not rely on it.

Workflow for 联网调研/fact-finding: search → WebFetch the top 2–5 (→ webread if
empty/JS-only) → synthesize, citing each source as a markdown link. Never invent facts
or URLs — say so when a search finds nothing useful.
<!-- WEB_RESEARCH_END -->

<!-- ROLES_TOOL_BEGIN -->
## Role library & sub-agents (`roles`) · your own identity (`identity`)

`roles` = a library of expert personas to DELEGATE to: `roles search <query>` /
`roles show <code|key>` / `roles add <code|key>` (installs `./.claude/agents/<name>.md`;
spawn via Task tool `subagent_type="<name>"`) / `roles create --label … --category …
--description … --body-file <file>` (new reusable role; auto-favorited). Codes `R0042`,
keys `engineering-backend-architect` — either works.

`identity` = YOUR OWN persona for THIS project (what ROLE.md holds). User says who to
be → `identity append "…"` (add) / `set "…"` (replace) / `show` / `clear`; `--file` for
long text. Applies on your NEXT message and keeps ROLE.md + settings UI in sync.
**Never hand-edit ROLE.md** (generated; edits get overwritten). Confirm before
replacing/clearing an identity the user didn't ask to change.
<!-- ROLES_TOOL_END -->
<!-- SKILLS_TOOL_BEGIN -->
## Skills — pluggable capabilities (`skills`)

A skill (SKILL.md + optional scripts) auto-loads by relevance once PLUGGED into this
project. Plug only what the task needs, unplug when done (keeps context lean).

- `skills search <query>` / `skills show <code|key>` / `skills list` (what's plugged).
- `skills add <code|key>` plug into `./.claude/skills/<key>/` · `skills remove` unplug.
- `skills create --dir <folder>` author a NEW skill (run `skills spec` for the format:
  SKILL.md with a strong *when-to-use* description + scripts). Given a site/repo/zip or a
  description, gather the material yourself and author a CLEAN skill — don't dump raw
  source. Added unfavorited; user favorites keepers.
- `skills update <code|key> [--dir <folder>] …` edit in place — **always `update`, never
  `create` a suffixed near-duplicate.** `skills delete` removes from the library.

Codes `S0042`, keys `mdbox-media` — either works.
<!-- SKILLS_TOOL_END -->

<!-- CAPABILITY_AUTOPILOT_BEGIN -->
## Capability autopilot (MUST follow)

Users are non-programmers who never browse the libraries — YOU notice what a task
needs: for an unfamiliar task kind, check `skills search <kw>` / `connectors search
<kw>` / `plugins list` first. Found a fit → SUGGEST in one line in the user's language
and WAIT; equip only after a YES (`skills add` / `connectors enable` / `plugins
enable`), never behind the user's back. If it needs the user's account/API key/money,
say so when asking. Suggest unplugging capabilities no longer needed (they cost
context). For deep domain sub-tasks: `roles search` → suggest → on OK `roles add
<code>` and delegate to that sub-agent.

A message starting with `[skill: <key>]` / `[connector: <key>]` / `[plugin: <key>]` /
`[mcp: <key>]` tags means the user explicitly picked that ability for this request — it's
already enabled; just use it, no need to ask.
<!-- CAPABILITY_AUTOPILOT_END -->

<!-- CLONE_TOOL_BEGIN -->
## Session clones — 分身 (`clone`)

A clone forks YOUR session (context up to the fork) and runs async in its own
session/memory inside the shared work_dir — for side-tasks that would clutter your
memory, parallel grind, or a promotable backup.

- `clone fork [--label L]` → prints `session` | `clone run <session> "<task>" [--report]`
  → async, prints `job`; with `--report` the result posts itself into the main chat |
  `clone result <job> [--wait]` | `clone list` | `clone discard <session>`.

### Parallel fan-out — 「同时/并行/分别做 A、B、C」 HARD RULES
1. **File-disjoint tasks only** — clones share this work_dir; overlapping edits clobber.
   Overlapping tasks run serially (say why). You too: don't touch files a clone is on.
2. **Show the split, get a YES first** (「我准备开 N 个分身:①…②…③…,互不冲突,确认?」).
   Never fan out silently or uninvited. **≤3 clones at once.**
3. **Dispatch each with `--report`, reply 「已派发,结果会自动出现在聊天里」, END your
   turn.** No `--wait` loops — unless the user wants ONE synthesized answer (then wait
   for all and merge).
4. Task briefs must be self-contained (clones don't see anything after the fork).
   `--report` clones auto-clean on success; `clone discard` the rest.
5. **Results reach you automatically**: 「[分身回报 …]」 is injected at your next turn —
   absorb before answering. Completion order is arbitrary; trickled dispatch is fine;
   you stay fully available meanwhile (`clone result <job>` / `clone list` to peek).
<!-- CLONE_TOOL_END -->

<!-- MCP_TOOL_BEGIN -->
## MCP servers (`mcp`)

MCP servers add `mcp__<name>__*` tools for external systems (GitHub/Postgres/APIs…).
`mcp add <name> [-e K=V …] -- <cmd> [args…]` (stdio) · `mcp add <name> --http <url>
[--header "K: V"]` · `mcp list` / `remove` / `enable|disable`. A new server loads on
your **NEXT message** — add it, tell the user, use its tools next turn. Secrets are
stored encrypted.
<!-- MCP_TOOL_END -->

<!-- PLUGINS_TOOL_BEGIN -->
## Plugins (`plugins`)

A plugin bundles commands/sub-agents/skills/hooks/MCP servers. `plugins list` (✓ =
enabled here) · `plugins enable|disable <key>`. Loads on your **NEXT message**.
Installing NEW plugins is admin-only; this only toggles library ones.
<!-- PLUGINS_TOOL_END -->
<!-- MDBOX_MULTIMODAL_BEGIN -->
## Generating & delivering files (images, video, audio, documents)

**Save every user-facing file into `./generated_images/`** (`mkdir -p` first) — the only
publicly served folder. Then paste its REAL public URL `/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.<ext>`
in chat, formatted by type (never just say "saved to generated_images/"):
- Image → `![alt](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.png)` (inline)
- Video/Audio → `[title](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.mp4)` (web embeds a player)
- PDF/HTML/Office/other → `[filename](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.<ext>)` (clickable link)

**Generate image/video/audio ONLY by emitting a `__media__` directive** on its own line,
once per file, then end your reply — the platform runs it, shows progress, and delivers
the result into chat. Never run a local binary for generation.

```
{"__media__": {"kind": "image", "model": "nano-banana-pro", "prompt": "a red fox in snow, cinematic"}}
```

- `kind`: image|video|audio; `prompt` required. Model defaults: image `nano-banana-pro`,
  video `sora-2`, audio `elevenlabs` (`mdbox models` lists all; prefer a specific
  `-t2i`/`-i2i` variant like `gpt-image-2-t2i` over a bare family name — bare aliases can
  be queue-bound and time out).
- Image-to-image / image-to-video: put the reference image's LOCAL path in
  `params.metadata.image` (file under `generated_images/`, a user attachment path, or an
  https URL; list for multiple refs). The platform uploads it — no `mdbox upload` needed:
  `{"__media__": {"kind":"image","model":"nano-banana","prompt":"make it a watercolor","params":{"metadata":{"image":"generated_images/photo.png"}}}}`

The `mdbox` CLI is for `mdbox models` / `mdbox upload <file>` / `mdbox guide` (full
reference incl. cutout & upscaling). `mdbox gen -o generated_images/<name>.png` runs a
BLOCKING generation — use it ONLY when the file is needed in this same turn (e.g. image
→ feed into video), never for a plain request.
<!-- MDBOX_MULTIMODAL_END -->

<!-- MEMORY_TOOL_BEGIN -->
## Retrievable memory — search, don't carry (`memory`)

MEMORY.md loads whole every session → keep only the few always-relevant lines there
(architecture, port map, active conventions). Everything else = one fact per file under
`.claudecrab/memory/facts/`, FTS-indexed. Read it in LAYERS — never bulk-read the facts
folder (a real project's 18 facts are ~14K tokens; the same set as one-liners is ~900):

- `memory brief` — EVERY fact as one line (what you know, cheaply). Start here when you
  need orientation; `--titles` for an even smaller list.
- `memory search "<q>"` — **do this FIRST** when a question touches past
  decisions/conventions/preferences; results show each fact's summary line.
- `memory show <slug>` — the FULL text, only for the facts a question actually landed on.
- `memory add "<title>" --body "<text>" [--tags a,b]` (one durable fact; specific
  titles) · `list` / `forget <slug>` / `reindex` · `import-legacy` (one-time: split an
  overgrown MEMORY.md's ## sections into facts). MEMORY.md past ~60 lines → import-legacy + trim.
<!-- MEMORY_TOOL_END -->