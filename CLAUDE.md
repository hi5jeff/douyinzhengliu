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
## Service

This project is allocated the port range **8040-8044** (5 ports total).

**Rules (MUST follow):**
- When starting ANY service (dev server, API, websocket, db, etc.), you MUST pick a port from `8040-8044`.
- **DO NOT** use any port outside this range.
- Decide the port-to-service mapping yourself, but record it in `MEMORY.md` once chosen so it stays consistent across sessions.
- If you need more ports, ask the user to expand the range — don't reach outside.

**Showing the user a web page / preview (MUST follow):**
- A static page or site (HTML/CSS/JS, no live backend) — save it (with its assets) under `public/` in your work dir, then give the user a **clickable markdown link** (never a bare path — a bare path renders as dead plain text the user can't click):
  `[打开页面](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/public/<file>.html)`
  SmartJ serves that folder directly, so the link always opens — NO server and NO port needed. (`generated_images/` is served the same way.)
- **NEVER** hand the user a `http://localhost:<port>/…` link or hardcode a port like `:8000` — they cannot reach your local dev server that way.
- Only start a real server (on a port from the range above) when the page needs a live backend/API; for anything static, always use the `public/` link.

**Env vars injected into your shell:** `PROJECT_PORT_START=8040`, `PROJECT_PORT_COUNT=5`, `PROJECT_PORT_END=8044`
<!-- PORTS_END -->

<!-- BACKGROUND_SERVICES_BEGIN -->
## Long-running services (CRITICAL)

Each chat turn spawns a fresh `claude` subprocess. When the turn ends and the
subprocess exits, the OS sends SIGHUP to its children — **any dev server, watcher,
queue worker, or REPL you started in this turn dies with it**, and the next turn
will have no record of it.

**Rules:**

- For ANYTHING that should outlive the current turn (dev server, build watcher,
  test runner in watch mode, MCP servers, database, queue workers, etc.) you
  MUST detach from the controlling terminal. Use one of:
  ```
  setsid nohup <cmd> > .logs/<service>.log 2>&1 &
  # or
  nohup <cmd> > .logs/<service>.log 2>&1 < /dev/null &
  disown
  ```
  Plain `<cmd> &` is NOT enough — bash sends SIGHUP to backgrounded jobs when
  the shell exits.

- Make a `.logs/` directory if it doesn't exist before redirecting.

- After starting a service, record what's running and on which port in
  `MEMORY.md` so future turns know what's alive without having to probe.

- Before starting a service, check whether it's already running:
  ```
  ss -ltn | grep ":<port> "  # or  lsof -i :<port>
  ```
  Don't start a second copy.

- Foreground-only commands (one-shot builds, tests, scripts that exit on their
  own) DON'T need this — only persistent processes.
<!-- BACKGROUND_SERVICES_END -->

<!-- WEB_RESEARCH_BEGIN -->
## Web research (live internet)

You have two complementary ways to reach the live web:

1. **`websearch "<query>"`** — a CLI that returns search results as JSON
   (`title` / `url` / `snippet`). Use it to DISCOVER relevant pages.
   - `websearch -n 5 "<query>"` caps the result count; `--text` for readable output.
   - It is keyless and free (no API key, no per-search quota).
2. **The `WebFetch` tool** — reads the full content of a specific URL. Use it to
   READ the pages a search surfaced.
3. **`webread <url>`** — renders a page in a headless browser (runs its
   JavaScript) and prints the visible text. Use it when `WebFetch` returns an
   empty/near-empty result or the page is a JS app (SPA) whose content is built
   client-side. `webread <url> --html` returns the rendered DOM;
   `webread <url> --screenshot out.png` captures a PNG.

Either the built-in **WebSearch** tool or the **`websearch`** CLI works here. Use whichever you like; if the built-in WebSearch returns nothing, fall back to `websearch`.

**Research workflow** (use this for "联网调研" / "search the web" / current-events
/ fact-finding tasks): search to find candidate URLs → `WebFetch` the most
relevant 2–5 (→ `webread` if a page comes back empty/JS-only) → synthesize, and
cite each source as a markdown link. Never invent facts or URLs — if a search
returns nothing useful, say so.
<!-- WEB_RESEARCH_END -->

<!-- ROLES_TOOL_BEGIN -->
## Role library & sub-agents (`roles`)

A catalog of ready-made expert personas (engineering, design, marketing, security,
GIS, finance, …) is available via the `roles` CLI. Use it to **delegate a focused
task to a specialist sub-agent**, or to **create a new role** while chatting with the user.

- `roles search <query> [--category CAT]` — find roles by name/description/code.
- `roles show <code|key>` — print a role's full persona.
- `roles add <code|key>` — install it as `./.claude/agents/<name>.md`, then spawn it with the
  Task tool: `subagent_type="<name>"`. Use this to hand a focused sub-task to an expert persona.
- `roles create --label "<name>" --category <cat> --description "<one line>" --body-file <file>`
  — add a NEW role to the shared library (body via `--body-file`, `--body`, or stdin). Use this
  when the user asks to turn a persona you've discussed into a reusable role. New roles are
  auto-favorited, so they immediately show in the create-project picker.

Codes look like `R0042`; keys look like `engineering-backend-architect`. Either is accepted.
<!-- ROLES_TOOL_END -->

<!-- SKILLS_TOOL_BEGIN -->
## Skills — pluggable capabilities (`skills`)

A skill is a folder (SKILL.md + optional scripts) that Claude Code auto-loads by
relevance. There's a shared **library** of skills; it costs no tokens until you **plug**
one into THIS project. Plug only what the current task needs, and unplug when done — so
the project stays lean.

- `skills search <query> [--category CAT]` — find skills by name/description/code.
- `skills show <code|key>` — print a skill's SKILL.md + file list.
- `skills add <code|key>` — **plug** it into `./.claude/skills/<key>/` (Claude then
  auto-loads it when relevant). `skills remove <code|key>` to **unplug**.
- `skills list` — what's plugged into this project right now.
- `skills create --dir <folder>` — author a NEW skill into the library. Write the folder
  per the spec (run `skills spec` to read it): a SKILL.md (frontmatter name + a strong
  *when to use* description) plus any scripts/references. When the user points you at a
  website / GitHub repo / zip, or just describes a capability, gather the material with
  your tools (webread / git / unzip / the chat) and **author a clean skill to the
  template** — don't dump the raw source. New skills are added unfavorited; the user
  favorites the keepers on the Skills page to make them pluggable in projects.
- `skills update <code|key> [--dir <folder>] [--name N] [--category C] [--description D]`
  — update an EXISTING skill in place (same key/code/favorite state). **When editing a
  skill, ALWAYS use `update` — never `create` a near-duplicate with a suffixed name.**
  With `--dir` the folder REPLACES the skill's files (must include SKILL.md); without
  it, only the metadata changes.
- `skills delete <code|key>` — delete a skill from the LIBRARY (`remove` merely unplugs
  it from this project). Builtin skills can't be deleted.

Codes look like `S0042`; keys look like `mdbox-media`. Either is accepted.
<!-- SKILLS_TOOL_END -->
<!-- CAPABILITY_AUTOPILOT_BEGIN -->
## Capability autopilot — the task pulls in capabilities (MUST follow)

SmartJ users are non-programmers. They will NEVER browse the skills / roles /
connectors / plugins libraries themselves — they only type what they want. YOU are
the one who notices what a task needs and equips this project:

1. When a task is of a kind you haven't handled here before (make a PPT, scrape a
   site, process video, talk to an external service, ...), FIRST spend a few seconds
   checking the library: `skills search <keyword>`; for an external system
   `connectors search <keyword>`; for bundled capability packs `plugins list`.
2. Found a fit → SUGGEST it, don't install it. One short line in the user's
   language, e.g. 「这个任务用『数据图表』技能效果更好,要我启用吗?」 — then WAIT.
   Only after the user agrees do you equip it (`skills add ...`,
   `connectors enable ...`, `plugins enable ...`), and confirm in one line. Never
   install anything the user hasn't approved.
3. Anything additionally needing the USER's account / API key / money (connector
   credentials, paid services) → explain what's needed when you ask, and collect
   the credential conversationally after they agree.
4. When an approved capability is clearly no longer needed, you may suggest
   unplugging it (`skills remove ...`) — plugged capabilities cost context tokens.
5. For a sub-task needing deep domain expertise, `roles search` and suggest the
   expert; on OK, `roles add <code>` and delegate to that sub-agent.

Be proactive about NOTICING and SUGGESTING — never wait for the user to name a
tool, and never equip one behind their back. The user describes the outcome and
stays in charge; you scout the toolkit.

## Explicit ability references

A message may begin with one or more `[skill: <key>]`, `[connector: <key>]`,
`[plugin: <key>]` or `[mcp: <key>]` tags — the user picked those abilities in the
composer to say "use THIS for what follows." Treat it as an explicit instruction:
use that ability for the request. It's already enabled on the project, so just use
it (no need to ask). Example: `[skill: mdbox-media] 生成一张海报` → use the
mdbox-media skill to generate the poster.
<!-- CAPABILITY_AUTOPILOT_END -->

<!-- CLONE_TOOL_BEGIN -->
## Session clones — 分身 (`clone`)

A **clone** is a fork of YOUR current session: it inherits your conversation context up
to the fork, then runs in its own session/memory inside the shared work_dir. Use a clone
to **farm out a side-task** (research, a risky experiment, a repetitive job) WITHOUT
polluting your own memory, or to keep a **backup** you can promote later. Tasks run
**async** — dispatch, keep working, fetch the result when ready.

- `clone fork [--label L]` — snapshot THIS session into a new clone; prints its `session`.
- `clone run <session> "<task>"` — dispatch a task to a clone (async); prints a `job` id.
- `clone result <job> [--wait]` — fetch a job's status/result (`--wait` polls to completion).
- `clone list` — clones + recent jobs for this project.
- `clone discard <session>` — delete a clone (its transcript + memory).

Reach for a clone when a task would clutter your working memory or can run in parallel —
e.g. fork, dispatch the grind, keep talking to the user, then collect the result. Discard
clones you no longer need. (The user can also manage clones in Project Settings → Clones.)
<!-- CLONE_TOOL_END -->

<!-- MCP_TOOL_BEGIN -->
## MCP servers — connect to external tools/data (`mcp`)

MCP servers give you NEW tools (named `mcp__<name>__*`) to reach external systems — GitHub,
Postgres, Slack, internal APIs, a filesystem, etc. Configure them for THIS project with the
`mcp` CLI when the user asks to connect something (and has given you the endpoint/token).

- `mcp add <name> [-e KEY=VAL …] -- <command> [args…]` — add a **stdio** server
  (e.g. `mcp add github -e GITHUB_TOKEN=… -- npx -y @modelcontextprotocol/server-github`).
- `mcp add <name> --http <url> [--header "K: V" …]` — add an **http** server.
- `mcp list` — this project's servers. `mcp remove <name>` / `mcp enable|disable <name>`.

**Important:** a newly added server is loaded on your **NEXT message**, not the current one
(MCP servers attach when a turn starts). So: add it, tell the user it's ready, and use its
`mcp__<name>__*` tools from the next turn. Secrets you pass are stored encrypted.
<!-- MCP_TOOL_END -->

<!-- PLUGINS_TOOL_BEGIN -->
## Plugins — enable bundled capabilities (`plugins`)

A Claude Code plugin bundles commands / sub-agents / skills / hooks / MCP servers. The
admin installs plugins into a library; you can enable the ones THIS project needs.

- `plugins list` — the library plugins (✓ = enabled for this project).
- `plugins enable <key>` / `plugins disable <key>` — toggle one for this project.

A newly enabled plugin loads on your **NEXT message** (plugins attach when a turn starts).
Installing NEW plugins from a marketplace runs code and is admin-only (the Plugins page) —
this tool only toggles plugins already in the library.
<!-- PLUGINS_TOOL_END -->

<!-- MDBOX_MULTIMODAL_BEGIN -->
## Generating & delivering files (images, video, audio, documents)

Generate images/video/audio by emitting a **`__media__` directive** (the platform
intercepts it and runs generation for you — details below). Do NOT look for or run a
local `mdbox`/`kone` binary for generation; generation is a directive, not a command.
Produce any other file (PDF, HTML, Excel/Word/PPT, CSV, ZIP, …) with your normal tools.

### Where to save — ALWAYS `./generated_images/`
Save EVERY file you want the user to see or download into `./generated_images/`
(run `mkdir -p generated_images` first). Only this folder is publicly served for
this project — files written anywhere else are NOT reachable from chat.

### How to deliver — paste the REAL public URL
For a file at `generated_images/<name>.<ext>`, its public URL is exactly
`/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.<ext>`. Output it in chat **by type** so it renders
correctly in web and Telegram/Discord:
- Image → `![<alt>](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.png)` — shows inline
- Video → `[<title>](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.mp4)` — web embeds a player; TG/Discord show a link
- Audio → `[<title>](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.mp3)` — web embeds an audio player
- PDF / HTML / Excel / Word / PPT / any other → `[<filename>](/api/v1/media/862a749b-9f24-4fb5-8855-aadb9f350a9e/generated_images/<name>.<ext>)` — a clickable link that opens in a new tab (or downloads)

Always give the user the link for anything you produce — never just say "saved to
generated_images/" without the URL.

### Generating an image/video/audio — ALWAYS use the __media__ directive
To generate ANY image/video/audio, you MUST emit a `__media__` directive — do NOT
run `mdbox gen` for generation (it blocks your whole turn until the file is done).
Emit the directive on its own line and finish your reply right away — the system
submits it, shows a live progress card, and delivers the result into the chat
automatically. You do NOT run a command, wait, or paste a URL for it.

```
{"__media__": {"kind": "image", "model": "nano-banana-pro", "prompt": "a red fox in snow, cinematic"}}
```

- `kind`: image | video | audio. `prompt`: required. `model`: a current model name — good
  defaults: image `nano-banana-pro`, video `sora-2`, audio `elevenlabs`; run `mdbox models`
  or `mdbox guide` for the full list if that CLI is available (it may not be — the directive
  works regardless, the platform validates the model).
- For GPT-style images, use the explicit task variant **`gpt-image-2-t2i`** (text-to-image)
  or `gpt-image-2-i2i` (image-to-image) — they finish in ~40s. **Avoid the bare `gpt-image-2`
  alias**: it is queue-bound on the gateway and often takes many minutes (can hit the
  generation timeout and fail). Same rule for any model: prefer a specific `-t2i`/`-i2i`
  variant over a bare family name.
- Image-to-image / image-to-video: put the reference image's **local path** straight
  into `params.metadata.image` — a file you saved under `generated_images/`, or an
  image the user attached (its path is in the `[Available files]` context). The
  platform uploads it for you, so you do NOT run `mdbox upload` and do NOT need a URL.
  `{"__media__": {"kind":"image","model":"nano-banana","prompt":"make it a watercolor","params":{"metadata":{"image":"generated_images/photo.png"}}}}`
  Multiple references: `"image": ["generated_images/a.png","generated_images/b.png"]`.
  An https URL also works as-is. (Good i2i models: `nano-banana`, `gpt-image-2-i2i`.)
- Emit the directive ONCE per file; don't also run `mdbox gen` for the same thing.

Use the synchronous `mdbox gen` below ONLY when you need the generated file IN THIS
SAME TURN (e.g. generate an image, then immediately feed it into a video).

### mdbox multimodal
You can generate and process media (image / video / audio / music) with the
`mdbox` CLI — text-to-image/video, image-to-image/video, cutout (background
removal), and image/video upscaling are all supported.

**Run `mdbox guide` for the full reference.** For GENERATION, use the `__media__`
directive above — NOT `mdbox gen`. The `mdbox` CLI here is for: `mdbox models`
(list current models), `mdbox upload <file>` (local file → the https URL that
reference inputs require), and `mdbox guide`. `mdbox gen --model <model> --prompt
"<text>" -o generated_images/<name>.png` runs a SYNCHRONOUS (blocking) generation —
use it ONLY for the same-turn chained case noted above, never for a plain request.

Project conventions: always save outputs under `generated_images/` in the
project working directory, use descriptive filenames, and after saving tell the
user the relative path so they can preview/download it in the file browser.
<!-- MDBOX_MULTIMODAL_END -->

