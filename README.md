# Anchorlaw — Code Verification on DeepSeek Harness

**[English](README.md) | [中文](README_zh.md)**

> **"Any claim must have a verifiable practice anchor."**
>
> — First Law, Materialist Practice Theory

Anchorlaw is a **code verification toolchain for AI-assisted (vibe) coding**, maintained as a **DeepSeek Harness (DSH) host adaptation**: the `dsh/` subtree ships 11 protocol skills, 4 model tools, and the `anchorlaw` agent preset — install once, and every DSH session gets scan / report / noise-card / AI-context tooling. The underlying protocol (`spec/`, `python/`, `typescript/`) is language-neutral and drives the DSH tools. The Reasonix host format is **archived, not maintained** — see [Reasonix Version Archive](#reasonix-version-archive).

---

## Quick Start (DSH)

```powershell
# 1. install once (host-level default): preset + user skills + global tool mount
pwsh dsh/scripts/install.ps1
# 2. six-item self-check: toolchain / skill manifest / self-scan / installed artifacts / tool schemas / preset rows
pwsh dsh/scripts/selfcheck.ps1
# 3. open a NEW DSH session → 4 anchorlaw_* tools + 11 anchor-* skills in every session
```

Project-scoped skills need no installer: place them under `<projectRoot>/.dsh/skills/` (DSH's native project root, rank 100) and any preset discovers them. DSH has no project-level plugin/preset mechanism, so the `anchorlaw` preset and the 4 tools are host-level only.

> Tools appear in **new** sessions (session composition is fixed at creation). The global mount is gated by a tool-schema check (2026-08-13 incident guard) — a malformed schema can never be installed.

## What You Get (DSH)

### 4 model tools — global, every session

| Tool | What it does |
|------|--------------|
| `anchorlaw_scan` | Level-1 defensive-pattern scanner (P1-P6; `lang` cpp/go/java → annotation extraction) |
| `anchorlaw_report` | Health report (scan findings + noise backlog + verdict) |
| `anchorlaw_ai_context` | Noise cards + curriculum export for LLM context injection |
| `anchorlaw_status` | Toolchain versions + discovered `anchor-*` skills |

### 11 protocol skills (`anchor-*`, DSH format)

L0-L4 action skills + execution roles (scout/worker/judge), loaded per scenario; skill bodies live in `dsh/skills/` (single source of truth, protocol §14 is the host-neutral spec). Trigger index and tool-call conventions: `dsh/AGENTS.md`.

### anchorlaw agent preset

Judge-driven four-stage pipeline persona (protocol §15.4): input contract → implementation spec → plan → parallel implementation → delivery. Acceptance criteria first, 3-round hard stop, `confirmed` granted **only by the human**; scout/worker/judge delegated through isolated subagents.

---

## Protocol Core (language-neutral backend)

The protocol itself lives at the repo root and is host-neutral — the DSH tools drive its CLI:

| Component | Where | State |
|-----------|-------|-------|
| **Spec** | `spec/protocol-v1.0.md` | Language-agnostic code-verification protocol (current) |
| **Python** | `python/anchorlaw-scanner` + `python/anchorlaw` | Scanner (verified) + anchors/noise/CLI (experimental) — the DSH tool backend |
| **TypeScript** | `typescript/anchorlaw-scanner` | TS/JS scanner (in development) |

### Component Maturity

| Component | Python | TypeScript | Maturity |
|-----------|--------|-----------|----------|
| **Scanner** | ✅ [anchorlaw-scanner](python/anchorlaw-scanner/) | ✅ [anchorlaw-scanner](typescript/anchorlaw-scanner/) | **VERIFIED** — tested on real projects |
| **Anchors** | ✅ [anchorlaw](python/anchorlaw/) | — | **EXPERIMENTAL** — API stable, no efficacy data |
| **Source Provenance (v0.3/v0.7)** | ✅ `source` param + probe type (v0.7) | — | **SCOPED** — implemented in Python; 1 project (CoreSwap) produced sourced anchors |
| **Noise Cards** | ✅ [anchorlaw](python/anchorlaw/) | — | **UNVERIFIED** — schema defined, no accumulated data |
| **AI Context** | ✅ [anchorlaw](python/anchorlaw/) | — | **CONJECTURE** — format defined, no A/B test |
| **Degraded Verification (v0.3)** | — | — | **CONJECTURE** — modes defined, not exercised beyond the reference host |

> **Honesty notice**: Components marked EXPERIMENTAL, UNVERIFIED, or CONJECTURE are working hypotheses. Their value has not been demonstrated through practice. Use them to help us test the hypotheses — not because we claim they work.

### Changelog

> **Versioning.** `X.Y` is the protocol spec version — one frozen file per version under `spec/`, and it changes only when the normative text changes. A third digit `Z` is a **FIX release**: it ships fixes to the implementations or the host adaptation and never creates a new spec file. So `0.26.1` is a fix on top of `0.26`, and an upgrade in the protocol is `0.26` → `0.27`.

> **v1.0.1 (2026-12-23):** FIX release — checked DSH `0.4.0-alpha.1` (`~/work/deepseek-harness`, HEAD `e018ed8b99`) and widened `engines.dsh` to `>=0.2.0 <0.5.0`. `0.4.0-alpha.1` itself already matched the old range (prereleases participate in ranges; `evaluatePluginCompatibility()` returned `undefined`), but `0.4.0` final would not — the range now covers 0.4.x. All eleven 0.4.0-alpha.1 upgrade guides were reviewed: agent-carrier / subagent-parent-options (exports used by neither our plugin nor preset), cordis service-key colon + event-options (our plugin declares only `['tools','subprocess']`, no associations, no `ctx.on`), job-registry-detach (no JobRegistry subclass), workspace-environment / identity / client-environments, auxiliary-models, pi-ai-1-11 catalog, new-file-preview-removal — none touch this bundle. Contracts re-verified against the new checkout: 29 preset references resolve (one upstream packaging-gap WARN: `dsh-tool-document` built in the checkout but not installed — same gap as 0.3), prompt variables still `model`/`provider`, `ctx.tools.register()` unchanged, subagent config keys (`provider`/`toolName`/`modelSelection`/`modelDiscovery`/`agentPreset`/`allowedAgentPresets`/`maxDepth`) unchanged, skill view options (`cwd`/`scope`) and `customSkillDirs` unchanged, `subprocess.resolveExecutable` unchanged, CLI still refuses `desktop` and `dsh.profile.bundles` is unchanged. The anchorlaw preset was aligned to the 0.4 standard config for shared rows: `tool-subagent-control` `interrupt: false`, `tool-subagent` `modelSelection: true`/`modelDiscovery: true`, `tool-web` `fetch: true`. 142 tests, eight-segment self-check green.
>
> **v1.0.0 (2026-12-17):** Structural release — protocol `v1.0`. ① self-loop execution profile (§15.7): frozen acceptance criteria, append-only loop ledger, mechanical termination (satisfied→independent review, no-progress→escalate, expired preconditions suspend, budget halts); authority unchanged (`confirmed` human-only, independent review, 3-round halt). Reference: `anchorlaw loop start|record|check` (`python/anchorlaw/anchorlaw/loop.py`) + 18 tests (`python/tests/test_loop.py`); synthetic CLI pilot in `docs/assessments/2026-12-17-self-loop-pilot.md`. ② design-rationale audit (§15.8): stage-1 rationale + frozen digest, deviation disclosure, optional INFO hints (pass-through shell, single-implementation interface, zero-reference abstraction), optional deletion/inlining experiment; component necessity is explicitly a non-goal. ③ failure-impact assessment (§15.9): declared `failure_behavior`, five fault scenarios, six impact classes, isolated experiments only. ④ attention-budget discipline: root/dsh AGENTS.md trimmed to indexes, anchor-judge split (SKILL.md 8KB → 2.3KB + references), persona 2KB → ~0.7KB, protocol pointers synced to `spec/protocol-v1.0.md`. New clauses marked Scoped / Conjecture in §8 + §11. 142 tests, eight-segment self-check green.
>
> **v0.28.8 (2026-12-17):** FIX release — the regression gate now has a lifecycle, and its backlog was cut from 48 to 36. Structural guards had only ever been added: of 48, twelve were already pinned by behaviour tests or by the preset-row gate (`workflow-ptc`/`tool-workflow`/`tool-ralph` unresolvable packages are a row-gate FAIL; optional-import split, skipped generated dirs, shared iterator, fail-closed staleness, `NO_SCAN`, comment mask, `LANG_EXTENSIONS`, Rust registration and the relative hidden filter all have Python tests) — they are removed. Every remaining guard now carries an `added` date in `GUARD_ADDED`, enforced by the gate: missing metadata fails, a duplicate id fails, a stale metadata entry fails, and after 180 days a guard fails as `GUARD-EXPIRED` — the reviewer must either delete it (behaviour test/gate already covers the defect) or re-justify it with a fresh `added` date (an explicit review, not a silent renewal). Guards within 14 days of expiry are listed as `REVIEW SOON`. `ANCHORLAW_GUARD_TODAY` overrides today for testing the expiry path (set to 2027-12-01, the gate reports 35 expired guards and exits 1). 36 guards + 1 version-alignment check; 124 tests.
>
> **v0.28.7 (2026-12-17):** FIX release — DSH `0.3.0-rc.4` removed the workflow and Ralph tools. Upstream commit `cfe24186a1` deleted `@deepseek-ai/dsh-workflow-ptc`, `@deepseek-ai/dsh-tool-workflow`, `@deepseek-ai/dsh-tool-ralph`, the experimental Ralph bundle and the `workflowEngine` service; the upgrade guide (`v0.3.0-rc.3/workflow-ralph-removal`) says to remove those rows, overrides and any `workflowEngine` isolation from custom preset lists. A `disabled: true` row is not a fix — the row gate (correctly) still fails on unresolvable package names, which is why the manual disable left the self-check red. This preset now drops the three dead rows, drops the `delegation` group wrapper and its `isolate.workflowEngine`, and adds the new `progress-updates` row (`@deepseek-ai/dsh-progress-updates`, exposes the behavior-progress-updates prompt section) in the same position as `preset-standard` (28 rows vs standard 27: −plugin-manager/−plugin-market, +anchorlaw-tools, +two disabled external-provider rows). Prompt variables are still `model`/`provider`; `ctx.tools.register()` and the `tool-subagent` config keys are unchanged. Regressions locked by 5 new guards (3 absent references, absent `workflowEngine`, present `progress-updates`). 124 tests, 29 references resolvable.
>
> **v0.28.6 (2026-12-14):** FIX release — checked DSH `0.3.0-rc.2` and fixed the interpreter the plugin picked. rc.2 needed no adaptation: `engines.dsh` `>=0.2.0 <0.4.0` still matches; all eight gate segments pass (31 preset references, 0 unresolvable, 1 prompt variable, 43 regression guards); the four rc.2 upgrade guides (`agent-testing-register`, `cua-native-cleanup`, `pi-ai-1-10-model-catalog`, `pi-image-dimensions`) touch tests, experimental CUA build output, the model catalog and image limits — none of which this bundle uses; the base patch change was a comment; `ctx.tools.register()` and the subagent keys are unchanged. **What the review exposed was our own tooling**: `anchorlaw_status` failed with `ModuleNotFoundError: anchorlaw_scanner` because the plugin picked the first executable named `python` that merely *existed* and cached it, while the repo's working interpreter is `.venv/bin/python` (the self-check scripts already prefer it through `pick_python()`). Resolution is now per workspace, tries the workspace `.venv` first, and accepts a candidate only after a real `import anchorlaw_scanner, anchorlaw` probe; failures from every candidate are aggregated in the error. Two regression guards pin the probe and the venv candidate. 124 tests.
>
> **v0.28.5 (2026-12-13):** FIX release — checked DSH `0.3.0-rc.1` and fixed the false green it exposed. The rc.1 upgrade needed nothing: `>=0.2.0 <0.4.0` still matches, all eight gate segments pass (31 preset references, 0 unresolvable), `evaluatePluginCompatibility()` returns `undefined`, the shipped `preset-standard` still has the same 24 rows so this preset's 23 stay calibrated, and every contract this bundle leans on is present (`ctx.tools.register`, `anchorInsertedPluginNames`, the CLI's desktop refusal, `maxDepth`/`agentPreset`/`allowedAgentPresets`, both `tool-registry-*` packages). The one guide that 0.3 shipped covers `client-ui-rewind-removed`, and nothing here ever referenced `rewind`. A real boot's only unactivated entry is still upstream's `permission-presets`. **What rc.1 did expose was our own self-check lying about itself**: segment 3 runs `anchorlaw_scanner check`, whose CLI still derived "across N files" from `len(results)` — the number of files that *produced a finding*. A clean project therefore printed `across 0 files`, and the self-scan of this repository read exactly that, looking like an empty run rather than a clean one. The `anchorlaw` CLI was fixed in 0.27.2; the scanner package was missed. Both now count through the shared `iter_python_files`, so the two CLIs cannot disagree. Its `report` also printed `[PASS] Code healthy` on a scan range with nothing parsable; that now reads `[NO SCAN]`, and the PASS line states how many files were actually parsed. Five tests pin it, including "both CLIs must give the same count". 124 tests.
>
> **v0.28.4 (2026-12-12):** FIX release — record that the host now supplies `@deepseek-ai/dsh-tool-document`, and what that costs. The v0.28.3 entry said the package was built but not installed; the host has since declared it in `apps/cli` as `workspace:*` and linked it, so the `tool-document` row is live and the WARN is gone (31 references, 0 unresolvable). Checking the link for side effects found none: the four packages that were previously unresolvable from the app (`dsh-attachment`, `dsh-error`, `dsh-fs`, `dsh-office-kit`) now resolve to the **same** real paths every other consumer uses, so no duplicate class identities; `@deepseek-ai/cordis` and `@deepseek-ai/dsh-tools` are the same single instance, so no second context or tool registry; `evaluatePluginCompatibility()` returns `undefined`; and the row's Config validates empty, revealing its real gate — `activationSkills: ["office"]`, so the document tools only reach the model while the `office` skill is active (that skill's row and package are both present). The three `id: tool-document` occurrences in the composed tree sit in three different presets, which are separate scopes, so there is no duplicate-id conflict. The gate keeps its packaging-gap WARN for installs that lack the package, so the row still degrades to inert instead of breaking a preset.
>
> **v0.28.3 (2026-12-12):** FIX release — the anchorlaw preset now carries four rows it had never had. Comparing it against the shipped `preset-standard` on a live 0.3 install showed the preset was a strict subset: `time-context`, `tool-schedule`, `tool-cordis` and `tool-document` were missing, and `git log -S` finds no commit that ever added or removed them, with no note anywhere explaining the gap — so it was a miscopy at creation, not a decision. All four are now mounted in standard's relative positions (23 rows vs standard's 24). Still deliberately omitted, and now written down in `dsh/AGENTS.md`: `tool-plugin-manager` and `tool-plugin-market` (host operations and a marketplace that pulls in external sources — a Judge pipeline needs neither). One honest wrinkle: `@deepseek-ai/dsh-tool-document` is built in the checkout at `packages/document/tool-document` but is not a dependency of `apps/cli`, so it cannot resolve in this installation — and the shipped `preset-standard` carries that same dead row. The row gate now tells the two cases apart: a package that exists in the checkout but was never installed is an upstream packaging gap, reported as WARN with the row left inert, while a genuine rename or removal still fails closed. Proven both ways — `dsh-tool-document` warns, and a fabricated rename of `dsh-time-context` still reports BAD. Also verified on a real 0.3 boot (not just static parsing): our bundle's entries activate with zero warnings, and the single unactivated entry in `headless` is upstream's `permission-presets` — proven by booting a clean shipped template without this bundle and getting the identical warning. Guards 38 → 41; 119 tests; 31 preset references resolved.
>
> **v0.28.2 (2026-12-12):** FIX release — accept DSH 0.3. Checking against `0.3.0-alpha.1` found exactly one hard blocker: `engines.dsh` was `^0.2.0`, which does not match `0.3.0-alpha.1`, so 0.3 would have skipped this bundle outright. Proven with 0.3's own `evaluatePluginCompatibility()`: it returned `requirements: {"engines.dsh": "^0.2.0"}` with `exempted: false`; the range is now `>=0.2.0 <0.4.0` and the same call returns `undefined`. Everything else checked out unchanged — 27 preset rows resolve through 0.3's `parseEntryYaml`, the registered prompt variables are still `model`/`provider`, the `agent-preset` Config still has `id/name/description/order/plugins`, `anchorInsertedPluginNames` is intact, the CLI still refuses the `desktop` profile, `tool-subagent` keeps `maxDepth`/`agentPreset`/`allowedAgentPresets` (only `modelSelectionSettings` → `modelSelection`, which this preset never set), `ctx.tools.register()` survives the tool-registry rework, and the `subprocess` / `fs` / `sandbox-policy` services are all present. Recorded without action: the working-directory line moved into `@deepseek-ai/dsh-working-directory-context` mounted by `dsh-base` (this preset never mounted it, and the persona stopped stating `{{cwd}}` in 0.24); `tool-executor-*` became `tool-registry-*` (never referenced here); the new `upstream-skills` base row only warns when a composition disables `skill` (this one does not). Two limits stated plainly: no `upgrade-guide/v0.3*` exists yet — the newest guide is `v0.2.3-alpha.4` — so removals specific to 0.3 may still be undocumented; and no fully initialised 0.3 profile exists on this host, so a real 0.3 boot with this preset mounted remains unverified. Gates pass against both `0.3.0-alpha.1` and the installed `0.2.3-alpha.4`; 119 tests.
>
> **v0.28.1 (2026-12-08):** FIX release — the scanner used to skip whole projects that lived under a dot-directory. `scan_directory` and `_cpp_scan_dir` filtered hidden segments on the **absolute** path, so any project whose path contained a dot-directory (for example `TMPDIR=/home/x/.openclaw/tmp`) returned zero results while reporting nothing wrong — the same silent-green shape this repository keeps chasing. Filtering is now relative to the scan root, and it covers the filename too, so `.hidden.py` and `.hidden/` are still skipped while a dot-*ancestor* no longer hides the tree. Found by the workspace move: the temporary directory itself had moved under `.openclaw`, and five tests failed only because of where they ran. Also: the outer handler in `scan_directory` reported a tool-level scan failure as `swallowed-exception` (ERROR), inflating the ERR count with the tool's own failure; it is now `parse-error` (INFO) per §6.3, matching the v0.17 SyntaxError precedent. Verified: 119 tests (two pin the hidden-ancestor case), self-scan ERR=0, eight-segment self-check green, known-regression gate at 38.
>
> **v0.28.0 (2026-12-05):** Scanner honesty pass — the four defects the reference implementation reported against its own sources. ① **Staleness is fail-closed** (§5.3): an `@i_dont_know` whose age cannot be established — no `created_at`, or a value that does not parse — now counts as stale instead of fresh. The clause exists to escalate uncertainty, so treating missing data as "recently declared" let a rotted boundary keep reporting `healthy`. ② **Optional-dependency guards are not swallowed exceptions** (§6.3, §12 challenge accepted): `try: import x` + `except ImportError: pass` reports as `optional-import-guard` (INFO). The exemption is narrow on purpose — ImportError family only, the guarded block must start with an import, the body must be exactly `pass`; a `pass` that swallows anything else stays P1 at ERROR. ③ **Scan scope excludes generated directories** (`build`, `dist`, `__pycache__`, `node_modules`, `.venv`, `venv`, `.git`); a stale `build/lib` copy had doubled the self-scan ERR count, so a four-site backlog read as six, and the reporter now shares the same iterator so its "scanned N files" cannot drift from what was actually parsed. ④ The two remaining swallows in the reference implementation now report what they dropped (`_load_anchors_from_project`, `_collect_record_store`) instead of discarding it, because both changed a downstream verdict silently. The reference self-scan is now ERR=0 over its own sources (was 6, of which 2 were stale duplicates). Verified: 117 tests, five new cases pinning the narrow exemption plus two pinning fail-closed staleness, and the known-regression gate at 37 guards.
>
> **v0.27.3 (2026-12-05):** FIX release — let the POSIX gate find its interpreter. On a PEP 668 host (Debian/Ubuntu/Deepin) the system Python refuses `pip install`, so the previous workaround was to export `PYTHONPATH` by hand; a forgotten export silently turned segments 1–3 red for the wrong reason. Both POSIX scripts now call `pick_python()`, which prefers `$REPO/.venv/bin/python` when that interpreter can actually import `anchorlaw` and `anchorlaw_scanner`, and otherwise falls back to `python3`/`python` so a genuinely missing install still reports FAIL instead of hiding behind a broken venv. `python3-venv` is installed on the host, and the documented bootstrap is now `python3 -m venv .venv && .venv/bin/python -m pip install -e python/anchorlaw-scanner -e python/anchorlaw pytest`, after which `bash dsh/scripts/selfcheck.sh` is green with no environment variables at all (verified on this host: eight segments, 110 tests).
>
> **v0.27.2 (2026-12-05):** FIX release — POSIX twins for the gate chain and the installer, plus a false negative in the previous fix. The primary host moved to Linux, where `pwsh` no longer exists: `selfcheck.ps1` and `install.ps1` were the only implementations, so the entire self-verification chain and the installer went dead (the Python packages could not even be installed). ① `dsh/scripts/selfcheck.sh` reimplements the eight segments as a **dispatcher**: the enforcers stay `tests/*.mjs` and `tests/*.py`, with the same fail-closed contract (a gate exit 2 is FAIL), the same `DSH_SKIP_PRESET_AUDIT` / `DSH_SKIP_PROMPT_VAR_AUDIT` switches, exit codes 0/1/2, `--only N,N` for single-segment reruns, and `DSH_REQUIRE_USER_SKILLS=1` to turn the skills warning into a failure. Layout is judged by `app.asar` inside `DSH_INSTALL_DIR`, never by `DSH_NODE_EXECUTABLE` existing — a source-checkout session exports that too, so judging by it always mis-detects Desktop. ② `dsh/scripts/install.sh` mirrors the installer's six steps (schema gate → bundle verify → preset-row gate that refuses to install → skills → per-profile selection and global mount → summary), delegating all JSON/YAML surgery to `dsh_install_helper.py` so no shell quoting can corrupt a manifest; it writes the identity manifest without a BOM, stashes `!!js` before the patch round-trip, and falls back to writing the bundle triples plus a symlink when the `dsh` CLI is absent or the profile is `desktop`. ③ Both JavaScript gates no longer default to `D:\git\deepseek-harness`; they discover the checkout from `DSH_INSTALL_DIR`, `~/apps/dsh-src`, `~/git/deepseek-harness` and the sibling directory, and probe POSIX install paths. ④ `.gitattributes` now pins `*.py`, `*.mjs`, `*.js`, `*.json`, `*.md` to LF and `*.ps1` to CRLF — three files in the working tree had already been rewritten to CRLF with zero content difference. ⑤ **Bug in v0.26.2 fixed**: `[NO SCAN]` fired on a project whose files are all clean, because the count came from `scan_directory` results, which only holds files that produced a finding; the count is now derived independently, and `report`/`check` both report files actually parsed. Verified on Linux: eight segments green, 110 tests, `install.sh` writing 11 skills into `~/.dsh/skills` and mounting both profiles, and an injection test proving the new POSIX guard fires when `pwsh` is wired back in.
>
> **v0.27.1 (2026-11-28):** FIX release — turn the session's bug fixes into gates. Fourteen defects had been fixed across 0.24–0.27, but the only thing preventing their return was somebody remembering them. `dsh/tests/audit_known_regressions.mjs` now re-asserts each one structurally — a wrong construct must stay absent (`{{cwd}}` in the persona template, `backgroundMode` on the subagent rows, the removed `list-agents` subpath), a correct guard must stay present (`inject` declaring `subprocess`, the `python`→`python3` fallback, the no-BOM identity-manifest write, the `!!js` stash, the stderr-tolerant schema gate, `.gitattributes` LF, `NO_SCAN`, the comment mask, `LANG_EXTENSIONS`, the Rust extension) — and the protocol's X.Y must equal the release's X.Y. Each entry carries the incident it descends from, so a future cleanup cannot silently delete the reason. Wired as self-check item 8 (seven → eight), proven by injection: re-adding `backgroundMode` makes the gate fail with the 2026-10-17 incident quoted, and removing it passes again. Behavioural counterparts added where only structure existed: `python/tests/test_report_verdict.py` asserts a repository with no Python files reports `[NO SCAN]` and never `[PASS] Code healthy`, and that a real project still reports `across N files`.
>
> **v0.27.0 (2026-11-28):** Rust registered as a comment-form language. `// @anchor.test(…)` / `// @anchor.idk(…)` now sit at the same declaration site as C++/Go/Java, with a probe binary, a synthetic golden case, or a reference comparison as the validation carrier, and `--lang rust` selects the `.rs` files. The v0.16 not-supported decision is **corrected, not deleted** (it stays in the version history with a `SUPERSEDED IN PART` marker): its rationale — "an anchor layer would duplicate native guarantees" — holds for the arithmetic and ownership classes, where a Rust debug overflow panic acted as the free auditor that located three `wrapping_*` sites in a Java→Rust long-arithmetic port; it does not hold for the silent semantic classes the compiler cannot see: a bool field read through a numeric accessor stays `false` forever, a negative sentinel is clamped to `0` by an unsigned parse, an inline configured-feature object parsed as a string id becomes the empty id, an inclusive `for (l = top; l >= bottom; l -= step)` rewritten as a half-open `..` range shifts every sample by one, and a bit-packed `id == 0` test reads as "the whole word is zero". Five such defects in one port were each located by reference comparison or a synthetic golden case, never by the compiler, and a sixth case had an unverified naming inherited as an axiom across sessions, invalidating a five-ring mechanism chain. Registration is annotation-extraction only — P1-P6 is still not mapped to comment-form languages, and the proc-macros plan stays abandoned. `--lang` now selects that language's own extensions instead of "everything that is not python".
>
> **v0.26.2 (2026-11-25):** FIX release — stop reporting green on things the tool did not look at. ① `report` printed `[PASS] Code healthy — all public functions anchored` over a project it parsed nothing for: the defensive-pattern scanner reads `*.py` only, so a Rust/Tauri tree with 14 `.rs` files produced `0 findings` plus a health verdict. It now prints `[Scanner] N findings (across M files)` and, when M is 0, `[NO SCAN] no scannable files — the scanner parses .py only` with `(not a health verdict: nothing was analyzed)`. ② Comment-style anchor extraction matched `@anchor` anywhere on a line, so a string literal such as `line.contains("@anchor.test(")` paired with a later quote and fabricated an anchor whose description was `) || line.contains(`; a match now has to start inside a comment and outside a string literal (quotes with escapes, `//`, `/* */` tracked per line, block state carried across lines), which also drops quoted examples inside documentation comments. ③ The anchorlaw persona still cited `spec/protocol-v0.23` while the spec is v0.26 — corrected. ④ The tool plugin now warns instead of returning silently when the `subprocess` service is missing after activation, and resolves its optional services (`skills`, `fs`, `sandboxPolicy`) per call instead of capturing them during `apply()`, so a late-publishing service no longer degrades them permanently.
>
> **v0.26.1 (2026-11-17):** FIX release — installer and plugin robustness, no protocol text change. Carries the substance of two closed external PRs: the plugin's `inject` now declares `subprocess` as well as `tools` (it returns early without that service, and cordis does not order service readiness, so the four tools could silently fail to register); the interpreter lookup falls back from `python` to `python3`; the generated identity manifest is written without a BOM (PowerShell 5.1's `Set-Content -Encoding UTF8` emits one, and DSH's bare `JSON.parse` then fails every request with REQUEST_EXTENSION); the profile-patch merge stashes and restores `!!js` expressions instead of dying on them; the schema gate no longer aborts the install when Node writes a warning to stderr; `Join-Path` arguments use forward slashes so a Linux/macOS pwsh does not keep them literal; `.gitattributes` pins `*.sh` to LF; and both fail-closed gates prefer the harness's `parseEntryYaml` while falling back to `entryListSchema`, so they run against both the installed 0.2.2-rc.2 and a newer checkout. The comment claiming DSH reads only one patch layer is corrected: it reads the per-profile layer and then the home-level one, which outranks it. The installed identity version now follows this bundle's release version instead of the newest spec file, so a FIX digit reaches the profile.
>
> **v0.26 (2026-11-13):** DSH Desktop support — the DSH adaptation now maintains **two host surfaces at once** instead of trading one for the other. ① `install.ps1` installs into every profile in one run; the Electron-owned `desktop` profile is written directly (link dependency + `dsh.profile.bundles` entry + `node_modules` link) because the CLI refuses that profile name, so `web` and `desktop` stay in sync from the same command. ② Both fail-closed gates and the self-check now detect the harness layout: a source checkout keeps using `node`, while an asar install runs the **same** scripts under `ELECTRON_RUN_AS_NODE=1 "<app>.exe"` — plain Node's `fs` cannot read `app.asar`, so on a Desktop-only machine both gates would otherwise have reported themselves unrunnable. The row gate then resolves packages from `node_modules/@deepseek-ai/*` and the prompt-variable gate scans their compiled `lib/`. Verified the same day in **both** layouts: 27 preset rows, 0 unresolvable; registered variables `model`, `provider`; 102 baseline tests; both profiles selected with the bundle, the global tool row and the 11 user-global skills intact; `web` boots with zero warnings. The protocol core is unchanged — this is §16 host-adaptation scope.
>
> **v0.25 (2026-10-24):** DSH host-adaptation follow-ups for 0.2.1 — ① Upstream removed the `./list-agents` subpath export from `@deepseek-ai/dsh-tool-subagent-control` (it registered the shared control tools together in the package's main entry), so the preset's `tool-subagent-list-agents` row resolved to nothing (`ERR_PACKAGE_PATH_NOT_EXPORTED`). The row is gone; the `list_agents` tool stays available through the `tool-subagent-control` row, matching upstream's own preset. The fail-closed row gate caught this at maintenance time rather than at session mount — exactly why it exists. ② The DSH bundle now declares `engines.dsh` (`^0.2.0`): the runtime prefers an own `engines.dsh` over `peerDependencies`, so an incompatible harness fails closed instead of loading the bundle against silently wrong host APIs — the failure mode behind both the 0.1.7 and the 0.2.x incidents. (`^0.2.1` was rejected as a range: a `0.2.1-rc.N` prerelease sorts before its release and would not match.) The protocol core is unchanged — this is §16 host-adaptation scope.
>
> **v0.24 (2026-10-17):** DSH host-adaptation follow-ups for 0.2.x — two pieces of stale host configuration, both of which the existing gates reported as green. ① Upstream DSH 0.2.x deleted the `cwd` prompt variable, while persona templates interpolate **strictly at assembly**, so the `anchorlaw` preset failed on every request with `unknown prompt variable "{{cwd}}" in section "deployment:persona-prefix"`; the working directory now arrives as the `working-directory:current` runtime context, and a new fail-closed gate (`dsh/tests/audit_prompt_variables.mjs`, self-check item 7) requires every `{{variable}}` in a preset template to be registered by the running harness — the preset-row gate could not see this class, because rows resolved and packages mounted while the template variable was already dead. ② The `backgroundMode` key on the subagent rows no longer exists in `@deepseek-ai/dsh-tool-subagent`; Schemastery ignores unknown keys, so it was silently dropped and never had any effect — removed. The protocol core is unchanged — this is §16 host-adaptation scope.
>
> **v0.23 (2026-09-23):** DSH host-adaptation carrier migration — upstream DeepSeek Harness 0.1.7 replaced the agent-preset carrier: a preset is no longer a `$DSH_HOME/.agent-presets/<id>/` directory but a `@deepseek-ai/dsh-agent-preset` declaration row carried by a **bundle patch**, and nothing reads the legacy directory any more (sessions whose header recorded such a preset could no longer be resumed). The DSH adaptation (`dsh/`) therefore became a first-class bundle package; its preset's plugin row is addressed by **bare package subpath** (rows inside `config.plugins[]` are not path-anchored, and the preset subtree's `baseUrl` is the profile directory, not the bundle); and the 11 anchor-* skills install to the user-global root instead of being embedded in the preset. The project-level (Reasonix-style) install mode is **withdrawn** — DSH has no project-level plugin/preset mechanism, so a project-scoped install could deliver the skills but never the preset persona or the four tools; project-scoped skills remain available through DSH's own `<projectRoot>/.dsh/skills` root. The preset-row gate now walks the bundle-patch carrier and `config.plugins[]` (the previous walk missed 27 of 28 rows — the exact reason a green self-check coexisted with a failing resume). The protocol core is unchanged — this is §16 host-adaptation scope.
>
> **v0.22 (2026-09-15):** Verification temporality, criterion preconditions, equivalence tiers, process invariants — five clauses closing gaps practice had already paid for (CoreSwap #156/#160/#161/#162 + M11/M16): ① **§9.8 verification temporality** — a verification action's in-place side effects MUST carry an addressable inverse or an explicit irreversible declaration (registration only; automatic rollback is forbidden because failed-round evidence is the more valuable artifact); ② **criterion preconditions** — an acceptance criterion declares the external facts it depends on, and a lapsed premise **suspends** the criterion while never auto-changing any status; ③ **§9.7.1 equivalence tiers** — E1 same-carrier / E2 cross-carrier (compare only the mutually declared key set `S`) / E3 interleaving-unknown, plus the partial-equivalence honesty clause and an invalid-declaration list (named on its own axis, not reusing the §9.1 capability modes); ④ **§15.4 PI-1** — a halted pipeline is terminal and MUST NOT be silently inherited (PI-2 is registered unverified with its acyclicity premise stated); ⑤ **§14.7 reference integrity** — the protocol audits its own live citations at the decidable layer only. Evidence status is registered per clause in §8/§11 — most are `scoped` by design: the clause exists so hosts have one authoritative target to implement and to falsify.
>
> **v0.21 (2026-09-15):** DSH host-adaptation capability parity + fail-closed preset gate — the `anchorlaw` agent preset now tracks the upstream standard preset's row surface (`command-goal`, `tool-subagent-codex`, `tool-subagent-claude-code`, `tool-ralph`, `present`; the three optional external-agent/workflow rows stay `disabled: true` exactly as upstream ships them — enabling requires installing the matching Bundle). A composition `name:` that no longer resolves makes the whole preset fail to mount (sessions cannot be created/resumed), so preset-row resolvability is now a fail-closed self-check item (`dsh/tests/audit_preset_rows.mjs`, item 6) catching upstream renames/removals at maintenance time instead of at resume time; the outstanding rename (`dsh-workflow-worker-thread` → `dsh-workflow-ptc`) is closed. The protocol core is unchanged — this is §16 host-adaptation scope.
>
> **v0.20 (2026-09-01):** Evidence/conclusion continuity (from CoreSwap M11/M14/M16 practice) — three new clauses: ① **conclusion supersession chain** (§15.4): an overturned candidate+ conclusion is expressed as a supersession record (bidirectional links + reason; original text never rewritten), mechanically answering "what is the currently valid conclusion + its history"; ② **verification comparability statement** (§9.7): quantitative metrics MUST declare the comparison basis (carrier / coverage / comparability with prior metrics); ③ **host handover validation** (§16.3 checklist): handover items distinguish verified conclusions from unverified hypotheses, and the inheritor MUST run one cheap independent verification before using a direction-level conclusion as a premise. Evidence persistence and compaction process stay host/framework scope.
>
> **v0.19 (2026-08-15):** Verification-scope clarification — Anchorlaw is a VERIFICATION protocol, not a knowledge-accumulation protocol. The noise-card `discovery`/`curriculum` fields are reframed from "knowledge accumulation duty" to verification backtracking; §15.2 artifacts are the verification-reproducibility carrier (not "cross-session memory"); §14 is explicitly NOT the knowledge sink (that is a host / separate knowledge mechanism's job). The verification core (`@anchor.test` / `source` / staleness / health states / §9) is unchanged — it was the actual guard that let the seed contamination be traced, not misjudged as "Rust has no bug".
>
> **v0.18 (2026-08-13):** DSH host adaptation — DSH is the first host implementing the full §16 Host Integration Contract interface surface (11 skills, 4 tools, anchorlaw preset, host-level global tool mount, project-level install). Fix (2026-08-15): `anchorlaw noise resolve` accepts the short suffix id printed by `noise list`; 4 new unit tests. **v0.18 also archives the Reasonix host format** (`.reasonix/skills/` → `archive/reasonix/`); `dsh/skills/` became the single skill source of truth.
>
> **v0.17 (2026-08-12):** §12 challenge outcomes (Reasonix/Go audit) — parse-error marker (INFO, never a P1-P6 pattern); comment-form language claims downgraded (annotation-extraction ONLY); P7-P10 reliability-risk patterns defined.
>
> **v0.16 (2026-08-10):** Go/Java registered as comment-form languages; Rust declared not supported by design.
>
> **v0.15 (2026-08-10):** C-gate halted escalation — 3 unmet iterations on the same criterion MUST halt the pipeline; the Judge hands the full report to the human.
>
> **v0.14 (2026-08-10):** Input-contract layering — contract = confirmed requirements + technical constraints; architecture design is pipeline stage-1 output; §16.1 handover generalized to a protocol-neutral confirmation criterion.
>
> **v0.13 (2026-08-10):** §12 challenge outcome — constructiveness scoped to the input-contract domain (RE outside); §16.1 RE handover criterion; §9.4 retry cap → evidence saturation (3 rounds without new data-layer evidence).
>
> **v0.12 (2026-08-10):** C-gate mechanical fallback restored — iteration on the same criterion capped at 3, mechanical escalation to the human on iteration 4.
>
> **v0.11 (2026-08-10):** Input-contract boundary — requirements discovery removed from Anchorlaw (separate requirements protocol); four-stage Judge-driven pipeline.
>
> **v0.10 (2026-08-10):** Judge-driven programming — acceptance-criteria-first (§15.4); AGENTS.md became index-only.
>
> **v0.9 (2026-08-08):** Judge institutionalization — review gate mandatory at decision points; verification termination gates (external test set, three-tier opinions, 3-round cap).
>
> **v0.8 (2026-08-08):** Convergence-gate model — judge-only subagent role; `anchor.write`/`anchor.test` inline.
>
> **v0.7 (2026-08-08):** First-host practice feedback (CoreSwap 8576-24blocks) — source artifact + `probe` type (§5.5), retry-cap scope, executor separation, judge three-source baseline.
>
> **v0.6 (2026-08-08):** Agent Execution Topology (§15) + Host Integration Contract (§16).
>
> **v0.5 (2026-08-08):** Agent Skill Manifest (§14) — reference implementation then shipped in `.reasonix/skills/` (now archived).
>
> **v0.3 (2026-06-18):** Source Provenance, Degraded Verification modes, Verify retry cap. See [Protocol Spec v0.3](spec/protocol-v0.3.md).

---

## Reasonix Version Archive

The Reasonix host format (`.reasonix/skills/` — 11 `anchor.*` skills — and the Reasonix AGENTS.md) is **no longer maintained** since v0.18. It is archived under `archive/reasonix/`.

If you need to iterate on the Reasonix version: **fork this repository**, then run

```powershell
pwsh archive/reasonix/restore-reasonix.ps1
```

which restores `.reasonix/skills/` + the Reasonix `AGENTS.md` to the repo root — a complete Reasonix working copy to iterate from (see [`archive/reasonix/RESTORE.md`](archive/reasonix/RESTORE.md)). Upstream does not update it anymore.

---

## Project Structure

```
anchorlaw/
├── dsh/                           # DSH host adaptation (MAINTAINED)
│   ├── skills/                    # 11 anchor-* skills (single source of truth)
│   ├── plugins/                   # anchorlaw-tools.js — 4 model tools
│   ├── preset/                    # anchorlaw agent preset (Judge-driven pipeline)
│   ├── scripts/                   # install.ps1 / selfcheck.ps1
│   └── AGENTS.md                  # DSH maintenance entry
├── spec/
│   └── protocol-v1.0.md          # Language-neutral protocol (current)
├── python/                        # Protocol implementation (DSH tool backend)
│   ├── anchorlaw-scanner/         # Standalone scanner (Level 1, VERIFIED)
│   └── anchorlaw/                 # Anchors / noise / CLI (Level 2-4, EXPERIMENTAL)
├── typescript/
│   └── anchorlaw-scanner/         # TS/JS scanner (Level 1, IN DEVELOPMENT)
└── archive/
    └── reasonix/                  # Reasonix host format archive (unmaintained; fork & restore)
```

---

## Contributing

This project is actively seeking **practice data**, not pull request debates.

The most valuable contribution right now:
1. **Run the scanner** (`anchorlaw_scan` in DSH, or `anchorlaw-scanner check` from CLI) on your codebase. Report false positives.
2. **Use the anchors** on a real project for 2+ weeks. Tell us if they helped or hurt.
3. **Accumulate noise cards**. We need projects with 30+ cards to test AI context injection.

Start a discussion on [GitHub Discussions]() or open an issue with your findings.

---

## References

- [Protocol Specification v1.0](spec/protocol-v1.0.md)
- Degraded Verification: [§9 of the spec](spec/protocol-v1.0.md#9-degraded-verification-v03-draft)
- [Materialist Practice Theory](https://github.com/unknowbug/anchorlaw/wiki) — the philosophical foundation

---

> "This project does not promise eternal truth. It promises a set of tools forged in current historical conditions, open to being replaced by better ones. Its highest commitment is to make its users capable of questioning, improving, and ultimately transcending it."
>
> — First Law, Applied Reflexively

---

## License

MITNC-1.0 (MIT + NO CLAUDE, SPDX: LicenseRef-MITNC-1.0) with Addendum A. MIT-style terms for everyone except Anthropic, PBC and its Affiliates. See [LICENSE](LICENSE).
