---
name: officecli
description: Create, read, edit, and visually verify Office documents (.docx / .xlsx / .pptx) with the officecli CLI — no Microsoft Office needed. Use whenever the user asks to make / edit / convert / check a Word doc, Excel sheet, or PowerPoint deck (做PPT / 做表格 / 做Word / 写报告 / 改简历 / 季度汇报 / Excel公式 / 数据透视表 / 排版检查).
category: documents
allowed-tools: Bash
---

# officecli — Office documents for AI agents

`officecli` is a single self-contained binary (Apache-2.0, C#/.NET embedded) that reads,
creates, and edits `.docx` / `.xlsx` / `.pptx` — **no Microsoft Office, Python, or Node
runtime required**. Its killer feature: `view html` / `view screenshot` render the file
so you can **look at your own output and fix layout problems before delivering**. Never
deliver an Office file you haven't visually inspected when this tool is available.

## Step 0 — ensure installed (Windows + macOS)

Check first:

```bash
officecli --version
```

If missing (Windows: `'officecli' is not recognized` / macOS: `command not found`),
install it yourself — do NOT ask the user to type commands. Say one line ("我装一下
Office 文档工具,约 33MB,稍等"), then:

**Windows (PowerShell tool):**

```powershell
# Preferred: download the standalone binary into the user's local bin (no admin needed)
New-Item -ItemType Directory -Force "$env:LOCALAPPDATA\Programs\officecli" | Out-Null
Invoke-WebRequest "https://github.com/iOfficeAI/OfficeCLI/releases/latest/download/officecli-win-x64.exe" `
  -OutFile "$env:LOCALAPPDATA\Programs\officecli\officecli.exe"
# Put it on the USER PATH (persists; no admin). Skip if already present.
$p = [Environment]::GetEnvironmentVariable("Path", "User")
if ($p -notlike "*Programs\officecli*") {
  [Environment]::SetEnvironmentVariable("Path", "$p;$env:LOCALAPPDATA\Programs\officecli", "User")
}
```

The current shell won't see the new PATH entry — call it by full path for the rest of
this session (or `$env:Path += ";$env:LOCALAPPDATA\Programs\officecli"` in each
PowerShell call):

```powershell
& "$env:LOCALAPPDATA\Programs\officecli\officecli.exe" --version
```

Alternative if the GitHub download fails (network/proxy): `npm install -g @officecli/officecli`
(requires Node on PATH; downloads the same binary from the npm registry).

**macOS (Bash tool):**

```bash
curl -fsSL https://d.officecli.ai/install.sh | bash
# or, if Homebrew exists: brew install officecli
hash -r && officecli --version
```

On Apple Silicon the installer picks `officecli-darwin-arm64` automatically. If GitHub
is unreachable: `npm install -g @officecli/officecli`.

Verify with `officecli --version` before doing real work. If verification fails, tell
the user plainly and stop — don't fall back to blind python-docx/openpyxl generation
without saying so.

## Step 1 — the workflow (always this order)

1. **Learn the schema before writing.** Property names are not guessable. Run
   `officecli help`, `officecli help pptx`, `officecli help pptx shape` — one help call
   beats three guess-fail-retry loops.
2. **Load the right specialized skill** for the artifact (it prints extra rules):
   - Word: `officecli load_skill word` (reports/letters) or `academic-paper`
   - PPT: `officecli load_skill pptx` (generic decks), `pitch-deck` (fundraising only),
     `morph-ppt` / `morph-ppt-3d` (Morph animations)
   - Excel: `officecli load_skill excel`, `financial-model`, or `data-dashboard`
   - Load ONE skill per artifact, once — the rules persist.
3. **Create & edit** with L1 → L2 → L3 (see below). Quote paths: `'/slide[1]'`.
4. **Verify before delivering** (MANDATORY):
   ```bash
   officecli validate deck.pptx            # schema check
   officecli view deck.pptx issues         # formatting/content problems
   officecli view deck.pptx screenshot -o generated_images/deck-preview.png
   ```
   Then **look at the screenshot yourself** (Read the PNG) and fix what looks wrong.
5. **Flush & deliver**: run `officecli close <file>` (or `save`) before any
   non-officecli program touches the file, then hand the user the file link per the
   project's delivery rules (`generated_images/` + public URL on SmartJ).

## Command cheat sheet

```bash
# L1 — create / read / inspect
officecli create report.docx                       # type inferred from extension
officecli view <file> outline|stats|issues|text|html
officecli get <file> '/body/p[3]' --depth 2 --json
officecli query <file> 'shape[fill=FF0000]'

# L2 — DOM edits (all attrs via --prop key=value)
officecli add deck.pptx / --type slide --prop title="Q4 汇报"
officecli add deck.pptx '/slide[1]' --type shape --prop text="增长 25%" --prop x=2cm --prop y=5cm
officecli set data.xlsx /Sheet1/A1 --prop value="姓名" --prop bold=true
officecli set doc.docx / --find 草稿 --replace 终稿
officecli batch <file> --input ops.json --json      # atomic; rolls back if any item fails

# Excel extras: 350+ functions auto-evaluated, native pivot tables
officecli add data.xlsx /Sheet1 --type pivottable --prop source="Sheet1!A1:E100" \
  --prop rows=地区 --prop values="销售额:sum"

# L3 — raw XML escape hatch
officecli raw-set <file> <part> --xpath "..." --action replace --xml '<w:p>...</w:p>'

# Round-trip: dump a doc to replayable JSON, replay with batch
officecli dump template.docx > tpl.json
```

## Pitfalls that bite on Windows + Chinese users

- **Quote every `[N]` path** — `'/slide[1]'`, never bare `/slide[1]`.
- **`$` in text**: PowerShell eats `$15` inside double quotes. Use single quotes:
  `--prop text='$15M'`, or pipe JSON to `batch` via stdin.
- **Newlines in text**: use `\\n` inside `--prop text="..."`, not real line breaks.
- **cp949/GBK consoles**: if officecli output looks like mojibake, force UTF-8 first —
  PowerShell: `[Console]::OutputEncoding = [Text.Encoding]::UTF8`;
  bash: `export LANG=en_US.UTF-8`. Do this BEFORE deciding a command failed.
- **File locked**: the user has the file open in Office/WPS — ask them to close it.
- **`--name foo` is wrong** — everything goes through `--prop name=foo`.
- PPT content shapes usually start at `shape[2]` (`shape[1]` is the title placeholder).
- Every command supports `--json`; errors carry machine-readable `code` + hints — read
  them and self-correct instead of retrying the same call.

## Full reference

`references/officecli-upstream-SKILL.md` (vendored from the official repo) has the
complete command surface: resident mode, `watch` live preview, marks/selection,
`--after/--before` anchoring, clone, move/swap, sort, text-anchored insert, document-level
properties, and the full element-type tables per format. Read it when the cheat sheet
isn't enough — and prefer `officecli help <format> <element>` over even that file.
