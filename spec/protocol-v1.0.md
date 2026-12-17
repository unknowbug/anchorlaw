# Anchorlaw Protocol v1.0

> v1.0: structural revision — autonomous execution and design governance (2026-12-17). The core is unchanged: the three laws, anchor semantics (§5), scanner patterns (§6) and the authority structure (§15.4: criteria first, independent review, `confirmed` human-only, 3-round halt) stand. The pipeline's *shape* changes: ① **§15.7 Self-loop execution profile** — an executor may iterate action→verification→evidence→verdict inside one approved stage against frozen criteria with an append-only loop ledger and mechanical termination rules; `confirmed` and criteria amendments stay outside the loop. ② **§15.8 Design-rationale audit** — stage 1 declares a design rationale per component and freezes its digest; changes outside it MUST be surfaced as deviation records; INFO hints and the deletion/inlining experiment are evidence, never a verdict; proving a component "necessary" is an explicit non-goal. ③ **§15.9 Failure-impact assessment** — an optional isolated fault-injection experiment recording how a component's total failure affects the project. ④ Attention-budget discipline in the skill/prompt layer: heavy skill checklists move to references, AGENTS.md files become indexes, the persona shrinks to role + authority. ⑤ Reference implementation: `anchorlaw loop start|record|check` + `python/tests/test_loop.py`. Status: §15.7 Scoped (validator tested; host trial pending); §15.8/§15.9 Conjecture (defined, no checker/trial yet).

> **语言无关的代码验证协议规范**
>
> "任何声称都必须有可验证的实践锚点。"
>
> Status: **Working Draft**. Components are at different maturity levels — see [Maturity](#maturity).
>
> v0.28: scanner honesty pass — four defects the reference implementation reported
> against itself (2026-12-05). ① **Staleness is fail-closed** (§5.3): an `@i_dont_know`
> whose age cannot be established — no `created_at`, or a value that does not parse —
> counts as stale instead of fresh. The clause exists to escalate uncertainty; treating
> missing data as "recently declared" let a rotted boundary keep the `healthy` state,
> which is the opposite of what the Second Law asks for. ② **Optional-dependency guards
> are not swallowed exceptions** (§6.3, §12 challenge accepted): `try: import x` +
> `except ImportError: pass` reports as `optional-import-guard` (INFO). The signature is
> deliberately narrow — ImportError family only, the guarded block must start with an
> import, the body must be exactly `pass`; every other `pass` handler stays a swallowed
> exception at ERROR. ③ **Scan scope excludes generated directories** (`build`, `dist`,
> `__pycache__`, `node_modules`, `.venv`, `venv`, `.git`): a stale `build/lib` copy of a
> module had doubled the self-scan ERR count, so a four-site backlog read as six, and
> stale copies are a standing source of phantom findings. ④ The two remaining swallows
> the self-scan found in the reference implementation now report what they dropped
> (`_load_anchors_from_project`, `_collect_record_store`) instead of discarding it,
> because both changed a downstream verdict silently. The reference self-scan is now
> ERR=0 over its own sources.
>
> v0.27: Rust registered as a comment-form language; the v0.16 not-supported
> rationale is corrected rather than deleted (2026-11-28). v0.16 declared Rust
> unsupported because "its compiler, borrow checker, and test framework already
> provide the verification this protocol adds elsewhere — an anchor layer would
> duplicate native guarantees". Practice evidence narrows that claim: the
> rationale holds for the **arithmetic and ownership** classes (a Rust debug
> overflow panic was the free auditor that located the three `wrapping_*` sites in
> a Java→Rust long-arithmetic port) but not for the **silent semantic classes**,
> where the compiler sees nothing and no diagnostic appears: bool fields read
> through a numeric accessor evaluate to `false` forever, a negative sentinel is
> clamped to `0` by an unsigned parse, an inline configured-feature object parsed
> as a string id becomes the empty id, an inclusive `for (l = top; l >= bottom;
> l -= step)` rewritten as a half-open `..` range shifts every sample by one, and a
> bit-packed scalar tested field-by-field treats `id == 0` as "whole word is zero".
> Five such defects in a single Java→Rust port were each located by reference
> comparison or a synthetic golden case, never by the compiler; a sixth case had an
> unverified naming inherited as an axiom across sessions, invalidating a five-ring
> mechanism chain — the Second-Law failure the anchor form exists to prevent.
> Rust therefore gains the same line-comment declaration site as C++/Go/Java
> (`// @anchor.test(…)` / `// @anchor.idk(…)`), with an independent probe, golden
> case, or reference comparison as the validation carrier. Registration is
> **annotation-extraction only**: P1-P6 defensive-pattern detection is not mapped to
> comment-form languages, and the v0.16 "proc macros" plan stays abandoned.
>
> v0.26: DSH Desktop support (2026-11-13) — **§16 host-adaptation scope; the
> protocol core is unchanged.** The DSH adaptation now maintains **two host
> surfaces at once** rather than trading one for the other: the `web` profile
> (driven from a source checkout) and the Electron **Desktop** profile whose
> runtime is packed into `resources/app.asar`. ① `install.ps1` installs into
> every profile in one run; the Electron-owned `desktop` profile is installed
> directly, because the CLI refuses that profile name
> (`apps/cli/src/args.ts` `rejectElectronProfile`), by writing the same three
> things the CLI would: the `link:` dependency, the `dsh.profile.bundles` entry,
> and the `node_modules` link. ② Both fail-closed gates and the self-check now
> detect the harness layout: a source checkout keeps using `node`, while an asar
> install runs the **same** scripts under
> `ELECTRON_RUN_AS_NODE=1 "<app>.exe"`, because plain Node's `fs` cannot read
> `app.asar` (Electron's patched `fs` can). The preset-row gate then resolves
> packages from `node_modules/@deepseek-ai/*` instead of the workspace
> `packages/`, and the prompt-variable gate scans their compiled `lib/` instead
> of `src/`. Both layouts were verified green the same day: 27 preset rows, 0
> unresolvable; registered variables `model`, `provider`; 102 baseline tests;
> `web` and `desktop` both selected with the bundle, the global tool row and the
> 11 user-global skills intact.
>
> v0.25: DSH host-adaptation follow-ups for 0.2.1 (2026-10-24) — **§16
> host-adaptation scope; the protocol core is unchanged.** ① Upstream removed the
> `./list-agents` subpath export from `@deepseek-ai/dsh-tool-subagent-control`
> (commit `4df09d37d5` registered the shared control tools together in the
> package's main entry), so the preset's `tool-subagent-list-agents` row resolved
> to nothing (`ERR_PACKAGE_PATH_NOT_EXPORTED`). The row is removed and the tool
> stays available through the `tool-subagent-control` row, matching upstream's
> own preset. The fail-closed row gate caught this at maintenance time instead of
> at session mount — exactly why it exists. ② The bundle now declares
> `engines.dsh` (`^0.2.0`). The runtime prefers an own `engines.dsh` over
> `peerDependencies`, so an incompatible harness now fails closed instead of
> loading this bundle against silently wrong host APIs — the failure mode behind
> both the 0.1.7 and the 0.2.x incidents. Range note: `^0.2.1` would **not** match
> a `0.2.1-rc.N` runtime (a prerelease sorts before its release), so the range is
> `^0.2.0`, which still excludes 0.1.x and 0.3.x.
>
> v0.24: DSH host-adaptation follow-ups for 0.2.x (2026-10-17) — **§16
> host-adaptation scope; the protocol core is unchanged.** Two pieces of stale
> host configuration were removed, both of which the existing gates reported as
> green: ① upstream DSH 0.2.x deleted the `cwd` prompt variable
> (`packages/core/agent-loop/src/index.ts`), while persona templates interpolate
> **strictly at assembly**, so the `anchorlaw` preset failed on every request
> with `unknown prompt variable "{{cwd}}" in section
> "deployment:persona-prefix"`; the working directory now arrives as the
> `working-directory:current` runtime context, and a new fail-closed gate
> (`tests/audit_prompt_variables.mjs`, self-check item 7) requires every
> `{{variable}}` in a preset template to be registered by the running harness —
> the preset-row gate cannot see this class, because rows resolve and packages
> mount while the template variable is already dead. ② the `backgroundMode` key
> on the subagent rows no longer exists in `@deepseek-ai/dsh-tool-subagent`;
> Schemastery ignores unknown keys, so the key was silently dropped and never
> had any effect — removed. Neither change alters a protocol clause: §14 Skill
> Manifest, §15 Execution Topology and §16 Host Integration Contract stand.
>
> v0.23: DSH host-adaptation carrier migration (2026-09-23) — **§16
> host-adaptation scope; the protocol core is unchanged.** Upstream DeepSeek
> Harness 0.1.7 replaced the agent-preset carrier: a preset is no longer a
> `$DSH_HOME/.agent-presets/<id>/` directory but a
> `@deepseek-ai/dsh-agent-preset` declaration row carried by a **bundle patch**,
> and nothing reads the legacy directory any more. The DSH adaptation (`dsh/`)
> therefore became a first-class bundle package (`package.json` +
> `cordis.patch.yml`); the preset's own plugin row is addressed by **bare package
> subpath** (rows inside `config.plugins[]` are not path-anchored, and the preset
> subtree's `baseUrl` is the profile directory, not the bundle); and the 11
> anchor-* skills are installed to the user-global root instead of being embedded
> in the preset. The **project-level (Reasonix-style) install mode is withdrawn**
> (see the supersession note on the v0.18 entry below): DSH has no project-level
> plugin/preset mechanism, so a project-scoped install could deliver the skills
> but never the preset persona or the four tools; project-scoped skills remain
> available through DSH's own `<projectRoot>/.dsh/skills` root, which needs no
> installer. The preset-row gate now walks the bundle-patch carrier and
> `config.plugins[]`. §8 maturity and §11 audit rows carry the updated DSH
> evidence.
>
> v0.22: verification temporality, criterion preconditions, equivalence
> tiers, process invariants (2026-09-15) — five clauses closing gaps that
> practice had already paid for (CoreSwap #156/#160/#161/#162 + M11/M16),
> derived from an external study of the spatiotemporal-composability paper
> (paper 2608.25512):
> ① **§9.8 Verification Temporality** — a verification action's file-system
> side effects MUST be registered with an addressable inverse (in-place) or
> declared irreversible with a reason; registration only, never automatic
> rollback (failed-round evidence is the more valuable artifact).
> ② **§15.1/§15.4 criterion preconditions** — an acceptance criterion
> carries the external facts it depends on; when one lapses the criterion is
> suspended and its dependents are marked premise-expired, and status is
> NEVER auto-changed. ③ **§9.7 equivalence tiers** — declares *under what
> conditions two executions may be judged observationally equivalent*,
> including the partial-equivalence honesty clause and an invalid-declaration
> list; the axis is named separately from the §9.1 capability modes to avoid
> key collision. ④ **§15.4 PI-1** — a halted pipeline is terminal and MUST
> NOT be continued as if its state were valid (PI-2 remains unverified and
> is labeled as such). ⑤ **§14 reference-integrity check** — the protocol
> applies §6.6's interface-drift analysis to its own citations, at the
> decidable layer only (version + clause-number existence + anchor
> resolution; semantic compatibility is undecidable and explicitly out of
> scope). Evidence status per clause is registered honestly in
> [§8](#8-maturity) / [§11](#11-universal-claim-audit-v04) — most are
> `scoped (no practice data yet)` by design: the clause exists so that hosts
> have one authoritative target to implement and to falsify.
>
> v0.21: DSH host adaptation capability parity + fail-closed preset gate
> (2026-09-15) — two host-adaptation gaps found by an upstream-drift audit
> (2026-09-09): ① the anchorlaw agent preset had silently fallen behind the
> upstream standard preset's capability surface; five rows are now tracked
> (`command-goal`, `tool-subagent-codex`, `tool-subagent-claude-code`,
> `tool-ralph`, `present`), with the three optional external-agent/workflow
> rows kept `disabled: true` exactly as upstream ships them (enabling
> requires installing the matching Bundle — host availability alone grants
> no tool). ② a `name:` in the composition that no longer resolves makes the
> whole preset fail to mount, and that surfaced only when a user tried to
> resume a session; preset-row resolvability is now a fail-closed selfcheck
> item (`dsh/tests/audit_preset_rows.mjs`, item 6), so an upstream rename or
> removal is caught at maintenance time instead. The protocol core is
> UNCHANGED — this is host-adaptation scope (§16), and it also closes the
> outstanding rename (`dsh-workflow-worker-thread` → `dsh-workflow-ptc`).
>
> v0.20: evidence/conclusion continuity (CoreSwap M11/M14/M16 proposal,
> 2026-09-01) — three gaps exposed by cross-session practice: ① conclusion
> supersession chain (§15.4 extension): a candidate+ conclusion overturned by
> later evidence MUST be expressed as a supersession record
> (`superseded_by`/`supersedes` + one-line reason); the original text is never
> deleted or rewritten, and the chain MUST mechanically answer "what is the
> currently valid conclusion about X, and its history". ② verification
> comparability statement (§9.7): any quantitative alignment/consistency
> metric MUST declare the comparison basis (carrier, coverage, comparability
> with prior metrics). ③ host handover validation (§16.3 checklist):
> handover items that are mechanism-directions/unverified hypotheses MUST be
> labeled with verification status, and the inheritor MUST run one cheap
> independent verification before using them as premises. Evidence
> persistence and compaction process remain host/framework scope (§16 hosts
> MAY) — the protocol defines semantics only.
>
> v0.19: verification-scope clarification (CoreSwap record-effectiveness
> assessment, 2026-08-15) — Anchorlaw is a VERIFICATION protocol, not a
> knowledge-accumulation protocol. The noise-card `discovery` / `curriculum`
> fields are reframed from "knowledge accumulation duty" to verification
> backtracking (evidence for why a claim/assertion mismatched), §15.2
> artifacts are stated as the verification-reproducibility carrier rather than
> "cross-session memory", and §14 is explicitly declared NOT the knowledge
> sink (that is the host / a separate knowledge mechanism's job). The
> verification core — `@anchor.test` / `source` / staleness / health states /
> §9 degraded — is UNCHANGED (it was the actual guard that let the seed
> contamination be traced, not misjudged as "Rust has no bug").
>
> v0.18: DSH host adaptation — DeepSeek Harness (DSH) is the first host
> implementing the full §16 Host Integration Contract interface surface
> (all four interface points): the `dsh/` subtree ships 11 anchor-* skills
> (§14 manifest, DSH format kebab-case + whenToUse), 4 model tools
> (anchorlaw_scan / anchorlaw_report / anchorlaw_ai_context /
> anchorlaw_status) with a host-level global tool mount through the profile
> patch layer, the anchorlaw agent preset (Judge-driven pipeline persona,
> §15.4), and a project-level (Reasonix-style) install mode for per-project
> skill scoping. §8 maturity and §11 audit rows updated from "no host has
> implemented the contract yet" to DSH evidence; DSH-side consistency is
> guarded by scripts/selfcheck.ps1 (6 items) and the manifest/schema tests.
> **SUPERSEDED IN PART (v0.23, 2026-09-23):** the project-level
> (Reasonix-style) install mode named above is withdrawn — DSH has no
> project-level plugin/preset mechanism. The original text is retained
> unmodified per the §15.4 supersession discipline; the other capabilities
> listed in this entry still hold.
>
> v0.17: §12 challenge outcomes (Reasonix/Go audit) — ① parse-error
> marker: an unparseable source file is a tool-level `parse-error` (INFO),
> never a P1-P6 defensive pattern (SyntaxError was misclassified as
> swallowed-exception, producing false ERROR counts); ② comment-form
> language claims downgraded: Go/Java registration means annotation-
> extraction ONLY — P1-P6 defensive-pattern detection is NOT mapped to
> comment-form languages (no false "registered = fully supported" claim);
> ③ four new language-agnostic reliability-risk patterns P7-P10 defined
> (LIFECYCLE / STATE_MACHINE / PATH-COORDINATION / COMPLEXITY), driven by
> the Go audit's real defect classes; implementations map them per
> language, Level 1 does not require them.
>
> v0.16: Go/Java language registration + Rust not-supported decision —
> Go and Java are registered as comment-form languages (line comments
> `// @anchor.*`, same declaration site as C++; independent probe/test
> binary as validation carrier) and wired into the reference extractor
> (annotation-extraction, same regex as C++). Rust is declared not
> supported by design: its compiler, borrow checker, and test framework
> already provide the verification this protocol adds elsewhere — an
> anchor layer would duplicate native guarantees; the earlier proc-macros
> plan is abandoned.
>
> v0.15: C-gate halted escalation — after 3 iterations on the same
> acceptance criterion without it being met (the review is still reporting
> unresolved issues), the pipeline MUST halt entirely: the Judge submits a
> detailed report of the review situation and unresolved issues to the
> human, who decides (criterion wrong → §12/amendment, approach wrong →
> planning, or otherwise). The Judge's own round-4 classification is
> removed — it is itself a convergence judgment that can keep failing. No
> further iteration, fix, or re-review without the human's decision.
>
> v0.14: input-contract layering + de-RE generalization — the input
> contract is clarified as a confirmed requirements document plus
> technical-constraint specification (customer-confirmable facts: claims,
> boundaries, terminology, technical constraints); architecture design
> (modularization, dependency direction, interfaces) is produced at pipeline
> stage 1, not carried in the input — closing the stage-0/stage-1 overlap.
> §16.1's RE handover criterion is generalized to a protocol-neutral
> input-contract confirmation criterion (semantic convergence), removing
> RE-specific adaptation: the three protocols (requirements, Anchorlaw,
> reverse-engineering) are independently operable frameworks — Anchorlaw
> consumes Scout's output, a discovery framework references Anchorlaw, and
> Anchorlaw adapts to no upstream beyond the interfaces it must provide.
>
> v0.13: §12 challenge outcome (RE report: "programming is constructive"
> was an unregistered universal claim) — the claim is now SCOPED to the
> input-contract domain and registered in the §11 audit; reverse
> engineering is explicitly OUTSIDE the domain (exploratory, unbounded
> verification), the two modes are complementary, and §16.1 defines the RE
> handover criterion (a contract counts as confirmed only when the
> vanilla-behavior model has converged; mixed tasks enter Anchorlaw only
> for determined sub-portions). §9.4 retry cap upgraded from "3 rounds" to
> "3 rounds WITHOUT new data-layer evidence" (evidence saturation) — an
> exploration acquiring new evidence each round is never cut off; the gate
> stays mechanical because the presence of new evidence is mechanically
> decidable. AGENTS.md residual assertion cleaned (index-only discipline).
>
> v0.12: C-gate mechanical fallback restored — criteria-first remains the
> core (acceptance criteria determined before implementation, Judge-nod
> termination per stage), and the v0.9 3-round cap is restored in adapted
> form: iteration on the SAME acceptance criterion is tracked in the plan
> and capped at 3; iteration 4 MUST mechanically escalate to the human
> (criterion wrong → §12/amendment; approach wrong → planning). The v0.10
> Judge-nod-only form relied on the Judge recognizing persistent failure —
> the exact failure mode (repeated rounds without realizing) the gates
> exist to prevent; the mechanical count is the fallback for wrongly-defined
> criteria. Acceptance criteria must also be persisted as an artifact
> (v0.11 amend) for delivery-acceptance traceability.
>
> v0.11: input-contract boundary — requirements discovery is REMOVED from
> Anchorlaw. The protocol now covers only the programming-execution part:
> a four-stage Judge-driven pipeline (input contract → implementation spec →
> plan → parallel implementation → delivery). Requirements discovery belongs
> to a separate requirements protocol (Scout-driven, human-dialogue based,
> Judge does technical review); its output — confirmed requirements +
> software specification — is Anchorlaw's stage-0 input contract. The human
> authorization gate moved out with it (§16.1: one confirm point left, the
> delivery `confirmed` grant; the host handover IS the implementation
> authorization). Scout narrows to spec drafting. Three-protocol closure:
> requirements protocol → Anchorlaw → RE framework (reverse-engineering
> exploration calls Anchorlaw for its determined implementation work).
>
> v0.10: Judge-driven programming — programming is not reverse engineering:
> the workflow is restructured from "write first, review at the end" (v0.8
> convergence-gate) into a six-stage Judge-driven pipeline (§15.1):
> requirements discovery (Judge↔Scout) → human authorization gate →
> implementation spec → plan → parallel Worker implementation (Judge nod per
> module) → delivery (isolated judge acceptance). Acceptance criteria are
> determined before implementation and submitted to the human with the
> requirements (§15.4). The v0.9 "3-round cap" is replaced by Judge-nod
> termination: criteria satisfied = done; unmet criteria escalate to the human
> (§12 or amendment). Scout/Worker roles, removed in v0.8, are reinstated as
> general-protocol programming roles (not RE-derived). The main session
> embodies the Judge role; isolated judge subprocesses perform key-checkpoint
> acceptance.
>
> v0.9: judge institutionalization + verification termination gates —
> the review gate is a mandatory checkpoint at specific decision points,
> not only a closing gate. `confirmed` requires a prior judge opinion;
> major redirections (case reopening, root-cause determination, scope
> decisions) require judge review; self-review does not constitute the
> review gate; plans must pre-place judge steps at trigger points;
> the convergence gate terminates on mechanical criteria — external test
> set, three-tier review opinions (blocking limited to mechanical
> criteria), and a verification round cap (§15.4).
>
> v0.8: convergence-gate model — programming is linear convergence: the main
> agent holds full context and writes; the only sanctioned subagent role is
> the review gate (judge). Execution-mode selection principle added (§15.3):
> convergent tasks default to `inline`, divergent tasks MAY use `subprocess`.
> `anchor.write`/`anchor.test` are `inline`. Reverse-engineering terminology
> removed from the current-version surface (Lift→Verify, A-layer/B1, RE-only
> roles); CoreSwap is kept as first-host practice evidence, described in
> language-agnostic terms.
>
> v0.7: first-host practice feedback absorbed — CoreSwap 8576-24blocks task
> (2026-08-08) exercised the execution topology and produced five protocol
> patches: source artifact requirement (§5.5, incl. new `probe` source type),
> retry-cap scope clarification (§9.4), verification executor separation
> (§9.6), order-dependent semantic equivalence (§13), and judge three-source
> review baseline (§15.4).
>
> v0.6: completed the four-layer interface surface — added Agent Execution
> Topology (§15, execution isolation with skill coupling) and the Host
> Integration Contract (§16, hosts implement interface points without
> restructuring their own framework). Interface-surface audit (§15.5).
>
> v0.5: added the Anchor Skill Manifest (§14) — a language-agnostic, layered
> skill catalog that moves protocol knowledge from always-loaded context to
> on-demand playbooks, fixing agent-side attention dilution.
>
> v0.4: protocol renamed from Practify to Anchorlaw; added C++ comment-form
> annotations, universal-claim audit (§11), rule challenge process (§12),
> and the language-agnostic anchor abstraction (§13).

---

## Changelog from v0.1

| Change | Trigger | Section |
|--------|---------|---------|
| **Stub-based uninstall** — zero-dependency removal via `anchorlaw_stub.py` | photo_screener trial: "卸载后代码还能跑吗?" | [2. Uninstall Guarantee](#2-uninstall-guarantee) |
| **Missing anchor severity layering** — I/O functions get INFO, not WARNING | photo_screener trial: 21 warnings, many on `load_and_preprocess` etc. | [6.1 Severity Layering](#61-severity-layering) |
| **Anchor registry interop** — scanner recognizes out-of-line anchors | photo_screener trial: `pract_anchors.py` invisible to scanner | [6.2 Registry-Aware Scanning](#62-registry-aware-scanning) |
| **@i_dont_know staleness** — auto-escalate after 90 days | 待补充260607: 噪声即课题; unverified unknowns rot | [5.3 Staleness Detection](#53-staleness-detection) |

## Changelog from v0.21

| Change | Trigger | Section |
|--------|---------|---------|
| **Self-loop execution profile** — §15.7: an executor iterates action→verification→evidence→verdict inside one approved stage against frozen criteria; append-only loop ledger; mechanical termination rules; authority boundaries unchanged | Model/host capabilities now support autonomous iteration; human-paced per-turn relay was an artifact of older hosts | [§15.7](#157-self-loop-execution-profile-v10) |
| **Design-rationale audit** — §15.8: stage 1 declares a rationale per component and freezes its digest; implementation deviations must be disclosed; INFO hints and deletion/inlining experiment are evidence only; necessity of a component is an explicit non-goal | "Whether a component should exist" is not mechanically decidable; audit deviation from an approved rationale instead | [§15.8](#158-design-rationale-audit-v10) |
| **Failure-impact assessment** — §15.9: optional isolated fault injection records the impact of a component's total failure (`failure_behavior`, five scenarios, six impact classes) | Reviewers need to know whether failure is contained and loud or becomes silent-wrong/cascade/data loss | [§15.9](#159-failure-impact-assessment-v10) |
| **Attention-budget discipline** — skill checklists split into references, AGENTS.md files reduced to indexes, persona reduced to role + authority (DSH adaptation layer; §14 unchanged) | Protocol §14's own trigger: attention dilution by always-on text | DSH adaptation (`dsh/skills`, `dsh/cordis.patch.yml`, `AGENTS.md`); §14 text unchanged |
| **Version bump** v0.28 → v1.0 | structural revision: self-loop execution profile + design rationale audit + failure-impact assessment | [§10](#10-versioning) |
| **Verification Temporality** — a verification action's file-system side effects MUST be registered: `in-place` effects (overwriting a log, rebuilding an index, changing a gate default) MUST carry an addressable inverse or an explicit irreversible declaration with a reason; `derived` effects (a newly named artifact, a fresh temp dir) are compliant by construction. Registration only — automatic rollback is explicitly forbidden (it would destroy failed-round evidence). | CoreSwap: three real evidence losses on record — 260913-05 A2 first-round log overwritten by a same-label rerun (judge MUST-1 could only close with an honesty statement), 260917-03 K2-D5 half log, 260913-06 failed first run; `#144`/`#146` exist as project discipline but live in handover docs, not in the protocol; `merge_index.py` rebuild-style writes silently drop non-whitelisted fields (live data-loss risk). External study: the source paper explicitly places the inverse's correctness on the component author, NOT on the runtime — so a declaration guarantee is the accurate claim, not a structural one. | [§9.8](#98-verification-temporality-v022) |
| **Criterion preconditions** — an acceptance criterion carries the external facts it depends on (`key` / `expected` / `check`); when a precondition lapses the criterion is **suspended** and its dependents are marked premise-expired. Status is NEVER auto-changed (§15.4 one-way transitions, §16.1 confirm hook). | CoreSwap #161: a criterion's observation object (world identity) had silently lapsed — the mechanical read still produced a "normal-looking" number, and the judge three-source cross-check did not catch it; #156 (whole arm VOID: a master switch was lost in the rerun basis), M11 seed mismatch (three occurrences). The §15.4 C gate counts *rounds* and cannot detect "the premise quietly expired". | [§15.1](#151-definition) / [§15.4](#154-consistency-contract) |
| **Equivalence tiers** — declares under what conditions two executions may be judged observationally equivalent: `E1 same-carrier single-variable` / `E2 cross-carrier or cross-form` (compare only the mutually declared observation-key set `S`) / `E3 interleaving-unknown` (equivalence is undecidable; only "no difference observed under the recorded interleaving"). Includes the partial-equivalence honesty clause (prove no branching outside `S` before declaring equivalence) and an invalid-declaration list. Named on its own axis to avoid collision with the §9.1 capability modes. | CoreSwap #162: the main session's "46/46 = ABI switch" comparability *explanation* looked reasonable and was refuted by a 10-line log sample — §9.7 requires declaring a basis but nothing intercepts a wrong declaration; #115 (content-fingerprint gate with an explicit "does not cover write-back/concurrency" boundary) is the practice this clause generalizes; concurrency/interleaving was never covered by §9.7 (MT8/9/10, #107, #113). External study: `≃_S` is only a *partial* equivalence on functions and iterators — reflexivity is not preserved, so "looks the same" is not a licence to compare. | [§9.7](#97-verification-comparability-statement-v020) |
| **Process invariant PI-1 (halt is terminal)** — a halted pipeline MUST NOT be continued as if its state were valid. PI-2 (unique adjudication endpoint for fan-out candidates) is registered as an unverified direction, pending a criterion-dependency acyclicity check. | CoreSwap #160: the gate only printed instead of exiting, so a VOID boot's contaminated artifacts became the next boot's `prev` — the halt never became a quiescent state; §15.4 says halt-and-human-decides but has no clause forbidding silent inheritance. External study: the paper's Progress/Confluence theorems *assume* acyclicity (stated as an assumption, not a theorem) — the honest move is to carry that premise over and register it, not to pretend it holds. | [§15.4](#154-consistency-contract) / [§11](#11-universal-claim-audit-v04) |
| **Reference-integrity check (decidable layer only)** — the protocol applies §6.6's interface-drift/key-collision analysis to its own citations: live reference version numbers, cited clause-number existence (same number, changed meaning = the clause-level form of key collision), and anchor resolvability. Historical archives are excluded; semantic compatibility is undecidable and explicitly out of scope. | External study of the paper's §6.6 (interface drift: a consumer's declared `k` is satisfied at the coeffect layer while the runtime value no longer matches); CoreSwap #156 (a citation lost its semantic premise in transit), #13 (transcription distortion), #90 (handover-item drift). §15.4 has been amended repeatedly (v0.13→v0.20) while citing text stayed put. | [§14](#14-agent-skills-anchor-skill-manifest-v05) / [§11](#11-universal-claim-audit-v04) |
| **Version bump** v0.21 → v0.22 | Five clauses absorbing CoreSwap practice evidence (verification temporality / criterion preconditions / equivalence tiers / PI-1 / reference integrity) | [§10](#10-versioning) |

## Changelog from v0.20

| Change | Trigger | Section |
|--------|---------|---------|
| **DSH preset capability parity** — the anchorlaw preset now tracks the upstream standard preset's row surface: `command-goal`, `tool-subagent-codex`, `tool-subagent-claude-code`, `tool-ralph`, `present` added; the three optional external-agent/workflow rows stay `disabled: true` exactly as upstream ships them (enabling requires installing the matching Bundle in the Profile) | upstream-drift audit (2026-09-09 + 2026-09-15 re-check): the preset had silently fallen behind the standard preset's capability surface while a plugin rename was also outstanding | [§8](#8-maturity) / [§16](#16-host-integration-contract-v06) |
| **Fail-closed preset-row resolvability gate** — `dsh/tests/audit_preset_rows.mjs` checks that every composition `name:` resolves against the harness package set (package + `exports` subpath) and that the installed copy's local `./` files exist; wired as `selfcheck.ps1` item 6; any unresolvable row exits non-zero | 2026-09-09 incident: an upstream rename left a stale package reference in the source composition — preset mount failed and sessions could not be created/resumed; the failure surfaced only at user resume time, never at maintenance time | [§8](#8-maturity) / [§14](#14-agent-skills-anchor-skill-manifest-v05) |
| **Fail-closed prompt-variable gate** — `dsh/tests/audit_prompt_variables.mjs` requires every `{{variable}}` in a preset template to be one the running harness registers (discovered from production `systemPrompt.variable(...)` call sites; test fixtures skipped so they cannot loosen the whitelist); wired as `selfcheck.ps1` item 7; any unregistered or malformed reference exits non-zero | 2026-10-17 incident: upstream DSH 0.2.x deleted the `cwd` prompt variable while persona templates interpolate **strictly at assembly** — the preset failed on every request (`unknown prompt variable "{{cwd}}" in section "deployment:persona-prefix"`), and the preset-row gate could not see it: rows resolved and packages mounted while the template variable was already dead | [§8](#8-maturity) / [§14](#14-agent-skills-anchor-skill-manifest-v05) |
| **Stale preset config removed** — `backgroundMode` dropped from the four subagent rows; the key no longer exists in `@deepseek-ai/dsh-tool-subagent`, and Schemastery silently ignores unknown keys, so it never had any effect | 2026-10-17 config audit against the 0.2.x schema | [§8](#8-maturity) / [§16](#16-host-integration-contract-v06) |
| **Version bump** v0.23 → v0.24 | DSH host-adaptation follow-ups for 0.2.x (prompt-variable gate + stale preset config removal) | [§10](#10-versioning) |
| **Subagent control row followed upstream** — the `tool-subagent-list-agents` row (`@deepseek-ai/dsh-tool-subagent-control/list-agents`) is removed: upstream dropped that subpath export when it registered the shared control tools together in the package's main entry, so the row resolved to nothing (`ERR_PACKAGE_PATH_NOT_EXPORTED`). The `list_agents` tool remains available through the `tool-subagent-control` row, matching upstream's own preset | 2026-10-24 upstream drift (DSH 0.2.1-rc.3, commit `4df09d37d5`); caught by the fail-closed row gate at maintenance time rather than at session mount | [§8](#8-maturity) / [§16](#16-host-integration-contract-v06) |
| **Bundle declares `engines.dsh`** — `^0.2.0` on the DSH adaptation bundle, so an incompatible harness fails closed instead of loading the bundle against silently wrong host APIs. The runtime prefers an own `engines.dsh` over `peerDependencies`; `^0.2.1` was rejected as a range because it does not match a `0.2.1-rc.N` runtime (a prerelease sorts before its release) | 2026-10-24: the 0.1.7 and 0.2.x incidents both surfaced as silent host/mismatch rather than a start-up refusal | [§8](#8-maturity) / [§16](#16-host-integration-contract-v06) |
| **Version bump** v0.24 → v0.25 | Upstream subpath removal (list-agents row) + `engines.dsh` adoption | [§10](#10-versioning) |
| **DSH Desktop surface supported alongside Web** — the Electron-owned `desktop` profile is installed and maintained in the same `install.ps1` run as `web`; because the CLI refuses that profile name, its bundle is written directly (link dependency + `dsh.profile.bundles` entry + `node_modules` link) | 2026-11-13: the runtime moved to the Electron Desktop build, whose profile is a separate npm project packed into `app.asar` and named by no `PROFILE_TEMPLATES` entry | [§8](#8-maturity) / [§16](#16-host-integration-contract-v06) |
| **Layout-aware maintenance gates** — the preset-row and prompt-variable gates detect a source checkout versus an asar install and choose the runtime accordingly (`node` versus `ELECTRON_RUN_AS_NODE=1 "<app>.exe"`); the asar branch resolves packages from `node_modules/@deepseek-ai/*` and scans their compiled `lib/` | 2026-11-13: plain Node's `fs` cannot read `app.asar`, so on a Desktop-only machine both gates would have reported themselves unrunnable | [§8](#8-maturity) / [§14](#14-agent-skills-anchor-skill-manifest-v05) |
| **Version bump** v0.25 → v0.26 | DSH Desktop surface + layout-aware maintenance gates | [§10](#10-versioning) |
| **Rust registered as a comment-form language** — `// @anchor.test(…)` / `// @anchor.idk(…)` at the same declaration site as C++/Go/Java; reference extractor wired; annotation-extraction only | practice evidence from a Java→Rust port: v0.16's "duplicate native guarantees" rationale holds for the arithmetic/ownership classes but not for five silent-semantic classes the compiler cannot see, plus one cross-session unverified-inheritance failure that invalidated a five-ring mechanism chain (§2.4 records the classes) | [§2.4](#24-cross-language-notes) / [§13](#13-protocol-generality-anchor-abstraction-v04) / [§8](#8-maturity) |
| **v0.16 Rust decision corrected, not deleted** — the not-supported entry stays in the version history; §2.4 registers Rust and states which part of the original rationale still holds | §15.4 supersession discipline: history is annotated, never rewritten | [§2.4](#24-cross-language-notes) / [§11](#11-universal-claim-audit-v04) |
| **Version bump** v0.26 → v0.27 | Rust registration + v0.16 correction | [§10](#10-versioning) |
| **Staleness fail-closed** — an `@i_dont_know` whose age cannot be established counts as stale, not fresh | self-scan + review: a missing or unparsable `created_at` silently kept `healthy`, so a rotted boundary read as current | [§5.3](#53-staleness-detection) / [§11](#11-universal-claim-audit-v04) |
| **Optional-dependency guard separated from P1** — `try: import …` + `except ImportError: pass` reports `optional-import-guard` (INFO); the exemption is narrow | §12 challenge: the reference scanner flagged its own optional scanner-import guard as a swallowed exception | [§6](#6-scanner-pattern-catalog) / reference scanner |
| **Scan scope excludes generated directories** — `build`, `dist`, `__pycache__`, `node_modules`, `.venv`, `venv`, `.git` | self-scan: a stale `build/lib` copy doubled the ERR count (4 sites read as 6), and stale copies are a standing source of phantom findings | [§6](#6-scanner-pattern-catalog) / reference scanner |
| **Version bump** v0.27 → v0.28 | staleness fail-closed + optional-import-guard + scan scope | [§10](#10-versioning) |
| **Upstream plugin rename followed** — `@deepseek-ai/dsh-workflow-worker-thread` → `@deepseek-ai/dsh-workflow-ptc` (`id` + `name`; `config.provider: spawn` unchanged, matching the official assembly) | 2026-09-09 upstream drift report; verified against harness `0d1f50007f` (`dsh-v0.1.6-alpha.1`) | [§8](#8-maturity) / [§16](#16-host-integration-contract-v06) |
| **Version bump** v0.20 → v0.21 | DSH host adaptation capability parity + fail-closed preset-row gate | [§10](#10-versioning) |

## Changelog from v0.19

| Change | Trigger | Section |
|--------|---------|---------|
| **Conclusion supersession chain** — a candidate+ conclusion overturned by later evidence MUST be expressed as a supersession record (bidirectional `superseded_by`/`supersedes` links + one-line reason); the original text is never deleted or rewritten; the chain MUST mechanically answer "currently valid conclusion + history"; staleness is one trigger, carrier is host scope | CoreSwap M14/M16: a handover "mechanism direction (candidate, unverified)" was treated as an axiom by the next session (wasted round); its overturning had no supersession expression (only a hand-written voided marker) | [§15.4](#154-consistency-contract) |
| **Verification comparability statement** — any quantitative alignment/consistency metric MUST declare the comparison basis: carrier, coverage, comparability with prior metrics (non-comparable → one-line difference statement) | CoreSwap M16: probe-domain 96.06% vs archive-write 82.16% nearly compared directly, misread as a "14pp regression" — different carriers, no comparability | [§9.7](#97-verification-comparability-statement-v020) |
| **Host handover validation** — handover documents distinguish verified conclusions from mechanism-directions/unverified hypotheses (labeled with verification status); the inheritor MUST run one cheap independent verification (≤1 round) before using a direction-level conclusion as a premise | CoreSwap M11/M14 common root cause: an unverified hypothesis crossed a session boundary and was promoted to an axiom; the checklist covered "what was handed over" but not "which parts are axioms vs assumptions" | [§16.3](#163-integration-checklist) |
| **Version bump** v0.19 → v0.20 | Evidence/conclusion continuity (supersession + comparability + handover validation) | [§10](#10-versioning) |

## Changelog from v0.18

| Change | Trigger | Section |
|--------|---------|---------|
| **Verification-scope clarification** — Anchorlaw is a VERIFICATION protocol, not a knowledge-accumulation protocol: §3 noise-card `discovery`/`curriculum` reframed from "knowledge accumulation duty" to verification backtracking; §15.2 artifacts stated as the verification-reproducibility carrier (not "cross-session memory"); §14 explicitly declared NOT the knowledge sink | CoreSwap record-effectiveness assessment (2026-08-15): users' record burden came from Anchorlaw's fields overlapping knowledge accumulation (which is a host / separate knowledge mechanism's job), not from the verification core itself — the verification traceability (source/staleness/health states/§9) was what actually let the seed contamination be traced | [§3](#3-noise-card-json-schema) / [§15.2](#152-isolation-semantics) / [§14](#14-agent-skills-anchor-skill-manifest-v05) |
| **Version bump** v0.18 → v0.19 | Verification-scope clarification | [§10](#10-versioning) |

## Changelog from v0.17

| Change | Trigger | Section |
|--------|---------|---------|
| **DSH host adaptation** — DeepSeek Harness (DSH) host adaptation layer (`dsh/` subtree) ships 11 anchor-* skills (DSH format, kebab-case + whenToUse), 4 model tools (anchorlaw_scan/report/ai_context/status), the anchorlaw agent preset (Judge-driven pipeline persona), a host-level global tool mount (profile `cordis.patch.yml` insert). **v0.23: the preset carrier is a bundle-patch `@deepseek-ai/dsh-agent-preset` declaration row; the project-level (Reasonix-style) install mode is withdrawn** | First full §16 Host Integration Contract implementation: DSH implements all four interface points (execution / artifact paths / confirm hook / trigger point); §11 audit rows updated from "no host has implemented the contract yet" | [§16](#16-host-integration-contract-v06) / [§8](#8-maturity) / [§11](#11-universal-claim-audit-v04) |
| **Version bump** v0.17 → v0.18 | DSH host adaptation registered | [§10](#10-versioning) |
| **noise resolve suffix matching fixed (post-release, 2026-08-15)** — `anchorlaw noise resolve` accepts the short display suffix printed by `noise list` (the last 8 chars of the full id, via `ai_context_entry`) and the hex part without the `noise-` prefix, honoring the CLI help contract "Noise ID (or suffix)"; a suffix matching several cards is refused as ambiguous; 4 new unit tests (suite 102 green) | DSH maintenance session live check: `NoiseStore.resolve` did exact-match lookups only, so the id shown by `noise list` could never be used to resolve — reproduced (`resolve <suffix>` → FAIL), fixed with `_find()` suffix matching, e2e re-verified (`resolve <suffix>` → PASS) | [§3](#3-noise-card-json-schema) / noise CLI |

## Changelog from v0.16

| Change | Trigger | Section |
|--------|---------|---------|
| **parse-error marker** — an unparseable source file is a tool-level `parse-error` (INFO), never a P1-P6 pattern; reference scanner implements it | §12 challenge (Reasonix/Go audit): SyntaxError fallback was misclassified as swallowed-exception, producing false ERROR counts | [§6](#6-scanner-pattern-catalog) / reference scanner |
| **Comment-form claims downgraded** — Go/Java (and C++) registration means annotation-extraction ONLY; P1-P6 detection is not mapped to comment-form languages | Reasonix/Go audit: "registered = fully supported" impression vs. zero defect detection on a 2441-file Go project | [§2.4](#24-cross-language-notes) / [§13](#13-protocol-generality-anchor-abstraction-v04) / [§8](#8-maturity) / [§11](#11-universal-claim-audit-v04) |
| **P7-P10 reliability-risk patterns** — LIFECYCLE / STATE_MACHINE / PATH-COORDINATION / COMPLEXITY defined language-agnostically | Reasonix/Go audit: real defect classes (shutdown hang, session stuck, silent no-op, repeated full scans) are outside P1-P6; language-agnostic definitions, implementations map per language, Level 1 does not require them | [§6](#6-scanner-pattern-catalog) / [§7](#7-implementation-compliance-levels) |
| **Version bump** v0.16 → v0.17 | §12 challenge outcomes | [§10](#10-versioning) |

## Changelog from v0.15

| Change | Trigger | Section |
|--------|---------|---------|
| **Go/Java language registration** — Go and Java registered as comment-form languages (line comments, same declaration site as C++; independent probe/test binary as validation carrier); reference extractor wired (annotation-extraction) | cross-language support request: the anchor abstraction is language-agnostic (§13); Go/Java share the C++ line-comment form, so registration + extractor wiring is minimal | [§2.4](#24-cross-language-notes) / [§13](#13-protocol-generality-anchor-abstraction-v04) / [§8](#8-maturity) |
| **Rust not supported by design** — Rust's compiler, borrow checker, and test framework already provide the verification this protocol adds elsewhere; the proc-macros plan is abandoned **SUPERSEDED IN PART (v0.27)**: Rust is registered as a comment-form language, and the rationale below holds only for the arithmetic/ownership classes — see [§2.4](#24-cross-language-notes) | design decision: an anchor layer would duplicate native Rust guarantees (narrowed in v0.27) | [§2.4](#24-cross-language-notes) / [§11](#11-universal-claim-audit-v04) |
| **Version bump** v0.15 → v0.16 | Go/Java registration + Rust decision | [§10](#10-versioning) |

## Changelog from v0.14

| Change | Trigger | Section |
|--------|---------|---------|
| **C-gate halted escalation** — after 3 iterations on the same acceptance criterion without it being met, the pipeline MUST halt entirely; the Judge submits a detailed report of the review situation and unresolved issues to the human, who decides — no Judge pre-classification at round 4 | Practice: a round-3 review still reporting unresolved issues must not continue as a Judge-classified escalation — the classification itself (criterion-wrong vs approach-wrong) is a convergence judgment that can keep failing | [§15.4](#154-consistency-contract) / [§11](#11-universal-claim-audit-v04) |
| **Version bump** v0.14 → v0.15 | C-gate escalation hardened | [§10](#10-versioning) |

## Changelog from v0.13

| Change | Trigger | Section |
|--------|---------|---------|
| **Input-contract layering** — input contract = confirmed requirements + technical-constraint specification (customer-confirmable facts); architecture design (modularization, dependency direction, interfaces) is produced at pipeline stage 1 | req-scout design review: "software specification" in the input contract overlapped stage-1 spec drafting; Scout cannot write design judgments (role rules) — the contract must carry facts, not design | [§15.1](#151-definition) / [§11](#11-universal-claim-audit-v04) |
| **§16.1 generalized — de-RE** — RE handover criterion becomes a protocol-neutral input-contract confirmation criterion (semantic convergence); no upstream framework named | Three-protocol independence: Anchorlaw must not adapt to any upstream; the interface it must provide is "what counts as a confirmed contract", stated without naming the RE framework | [§16.1](#161-definition) |
| **Version bump** v0.13 → v0.14 | input-contract boundary clarified | [§10](#10-versioning) |

## Changelog from v0.12

| Change | Trigger | Section |
|--------|---------|---------|
| **Domain-scoped constructiveness claim** — "programming is constructive" narrowed to the input-contract domain and registered in the §11 audit | §12 challenge (RE report: unregistered universal claim; CoreSwap SearchTree/biome tie-break as mixed-task counter-evidence) | [§15.1](#151-definition) / [§11](#11-universal-claim-audit-v04) |
| **RE handover criterion** — the input contract counts as *confirmed* only when the vanilla-behavior model has converged; mixed exploratory-constructive tasks MUST NOT enter the pipeline until the exploratory portion converges | RE report: RE programming collides with acceptance-criteria-first when the contract is unconverged | [§16.1](#161-definition) |
| **§9.4 evidence saturation** — retry cap counts 3 rounds WITHOUT new data-layer evidence, not 3 rounds; evidence-producing rounds reset the streak | RE report: "3-round cap cuts off an exploration that converges on round-5 trace evidence"; same anti-entropy motivation, precise criterion | [§9.4](#94-retry-cap-anti-entropy) |
| **AGENTS.md residual assertion cleaned** — "not reverse engineering" constructiveness assertion removed from the index | Mirroring discipline: index must not carry protocol assertions | [AGENTS.md](../AGENTS.md) |

## Changelog from v0.11

| Change | Trigger | Section |
|--------|---------|---------|
| **C-gate mechanical fallback restored (v0.12)** — iteration on the same acceptance criterion is capped at 3 in the plan; iteration 4 MUST mechanically escalate to the human; Judge-nod termination retained as the normal completion path | protocol-layer audit (v0.8→v0.11): the v0.10 Judge-nod-only form relied on the Judge recognizing persistent failure — the exact failure mode (repeated rounds without realizing) the gates exist to prevent; criteria-first removes criteria-appearing-after-the-fact but not wrongly-defined criteria; the mechanical count is the fallback | [§15.4](#154-consistency-contract) |
| **Acceptance-criteria artifact (v0.11 amend, carried into v0.12)** — derived acceptance criteria MUST be persisted under the artifact store (default `.artifacts/`) for delivery-acceptance traceability | post-release amend: acceptance was checkable only against memory; the criteria artifact makes the delivery gate auditable, consistent with §5.5 source artifact | [§15.1](#151-definition) |
| **Version bump** v0.11 → v0.12 | C-gate mechanical fallback restored | [§10](#10-versioning) |

## Changelog from v0.10

| Change | Trigger | Section |
|--------|---------|---------|
| **Requirements discovery removed — input contract added** — the six-stage pipeline is cut to four stages (input contract → spec → plan → parallel implementation → delivery); Anchorlaw consumes already-confirmed requirements + software specification from an external requirements protocol and never re-discovers requirements | user structural insight: requirements discovery is exploratory and human-dialogue based — a subagent Scout cannot talk to the human, so it must live in a separate protocol (Scout-driven, Judge technical review); forcing it into the Judge-driven execution pipeline inverted the structure | [§15.1](#151-definition) |
| **Human authorization gate moved out** — requirements confirmation happens in the requirements protocol; the host handover of confirmed requirements IS the implementation authorization; confirm hook is single-point inside Anchorlaw (delivery `confirmed`) | same insight: the gate was an artifact of in-protocol requirements discovery | [§16.1](#161-definition) |
| **Acceptance criteria derived from input contract** — criteria-first retained, but criteria derive from the external input, not from in-protocol discovery | corollary of the input contract | [§15.4](#154-consistency-contract) |
| **Scout narrowed to spec drafting** — requirements analysis is no longer a Scout duty | input contract removes the requirements-analysis role | [§15.1](#151-definition), [§15.3](#153-skill-execution-coupling) |
| **Three-protocol closure** — requirements protocol → Anchorlaw → RE framework; Anchorlaw is the programming-execution layer callable by both | business-logic closure: each framework owns one phase (discover → implement/verify → reverse-explore) | [§15](#15-agent-execution-topology-v06), [§16](#16-host-integration-contract-v06) |
| **Acceptance-criteria artifact (v0.11 amend)** — derived acceptance criteria MUST be persisted under the artifact store (default `.artifacts/`) for delivery-acceptance traceability | post-release amend: acceptance was checkable only against memory; the criteria artifact makes the delivery gate auditable, consistent with §5.5 source artifact | [§15.1](#151-definition) |
| **Version bump** v0.10 → v0.11 | input-contract boundary | [§10](#10-versioning) |

## Changelog from v0.9

| Change | Trigger | Section |
|--------|---------|---------|
| **Judge-driven pipeline** — programming restructured into a six-stage pipeline (requirements discovery → human authorization gate → implementation spec → plan → parallel implementation → delivery); every stage terminates on the Judge's nod | user paradigm insight: the v0.9 review loop was patched (round cap) instead of fixed — review-at-the-end is the reverse of how programming converges; programming is constructive and Judge-driven, not exploratory like reverse engineering | [§15.1](#151-definition) |
| **Human authorization gate** — the Judge MUST submit the complete requirements document + acceptance criteria to the human; implementation MUST NOT begin before human confirmation | user decision: the requirements→implementation boundary is an authorization point, not a recommendation | [§15.1](#151-definition), [§16.1](#161-definition) |
| **Acceptance criteria first** — criteria determined during requirements discovery, before implementation; review opinions judged against them | TDD-style corollary of the Judge-driven model | [§15.4](#154-consistency-contract) |
| **Judge-nod termination replaces the 3-round cap** — criteria satisfied = done; unmet criteria escalate to the human (§12 or amendment) | the round cap patched a symptom; criteria-first removes the cause | [§15.4](#154-consistency-contract) |
| **Scout/Worker reinstated as general-protocol roles** — removed in v0.8 as RE-derived, reinstated in v0.10 as programming-pipeline roles (requirements analysis / module implementation) | the v0.8 removal conflated RE-scoped exploration with general programming execution; the six-stage pipeline needs them | [§15.1](#151-definition) |
| **Key-checkpoint isolated acceptance** — module integration and delivery MUST be preceded by an isolated judge subprocess verdict | "self-review ≠ review gate" instantiated at the two highest-risk checkpoints | [§15.4](#154-consistency-contract) |
| **Version bump** v0.9 → v0.10 | Judge-driven programming model | [§10](#10-versioning) |

## Changelog from v0.8

| Change | Trigger | Section |
|--------|---------|---------|
| **Judge trigger points** — review gate is a mandatory checkpoint: `confirmed` requires a prior judge opinion; major redirections (case reopening, root-cause determination, scope decisions) MUST be judge-reviewed; stage-conclusion promotion to `candidate` SHOULD be judge-reviewed | cross-project practice review: judge was absent because nothing forced it — the main agent self-assessed, presented to the human, and `confirmed` was granted without any independent review; the review gate only existed as a closing step and was skipped | [§15.4](#154-consistency-contract) |
| **Self-review ≠ review gate** — producer self-check is evidence, not review; the review gate MUST be performed by an independent reviewer (isolated subprocess or external human) | same review: "the main agent wrote and verified it" was being treated as the review itself | [§15.4](#154-consistency-contract) |
| **Plan-time judge placement** — workflow plans MUST pre-place judge steps at trigger points, not add them after the fact | same review: judge was only added when the user reminded the agent — it must be a planned step, not a reactive one | [§15.4](#154-consistency-contract) |
| **Version bump** v0.8 → v0.9 | judge institutionalization (normative review-gate obligations) | [§10](#10-versioning) |
| **Verification termination gates** — convergence gate terminates on mechanical criteria: external test set (no in-place test additions), three-tier review opinions (blocking limited to test failure / compile failure / claim-vs-implementation contradiction), verification round cap (3 rounds, counted in the plan), evidence-conflict channel via §12 | v0.9 practice review: the main agent ran endless review rounds on non-blocking opinions, added a self-imposed assertion outside the approved plan, and burned 30+ minutes on a single encoding false positive — the very failure mode the gates exist to prevent | [§15.4](#154-consistency-contract) |

## Changelog from v0.7

| Change | Trigger | Section |
|--------|---------|---------|
| **Convergence-gate model** — programming is linear convergence; the main agent writes with full context; the only sanctioned subagent role is the review gate | practice finding: subagent-izing writing/verification fragments context and breaks linear convergence — programming needs convergence, subagents diverge | [§14.6](#146-skill-catalog-v06), [§15.3](#153-skill-execution-coupling) |
| **Execution-mode selection principle** — convergent tasks (writing, verification, single-threaded progress) default to `inline`; divergent tasks (survey, multi-hypothesis, large scans) MAY use `subprocess` | same finding: subprocess was being treated as the default for all actions; it is a divergent-work optimization, not a programming default | [§15.3](#153-skill-execution-coupling) |
| **`anchor.write` / `anchor.test` are `inline`** — the main agent writes annotations and runs verification itself | same finding: writing and verifying are convergent actions | [§14.6](#146-skill-catalog-v06) |
| **Reference roles reduced to judge** — `anchor.scout`/`anchor.worker` removed from the reference implementation; hosts MAY supply their own executors per §16 | RE-derived roles are not general-protocol content; hosts implement interface points instead of inheriting workflow roles | [§15](#15-agent-execution-topology-v06) |
| **Reverse-engineering terminology removed from the current-version surface** — `Lift→Verify` → implement→verify, `A-layer`/`B1` → data-layer/hypothesis, RE-only roles/scenes removed; CoreSwap kept as first-host evidence in language-agnostic terms | Anchorlaw borrows mechanisms, not identity: the protocol is language-agnostic, not RE-scoped | throughout |
| **Version bump** v0.7 → v0.8 | convergence-gate model + de-RE surface | [§10](#10-versioning) |

## Changelog from v0.6

| Change | Trigger | Section |
|--------|---------|---------|
| **Source artifact requirement + `probe` source type** — `source` MUST have an on-disk evidence artifact (command + output summary in `.investigations/`/`.artifacts/`); scan gate checks existence (WARN); `probe:<binary>!<entry>#<id>` added as a source type | CoreSwap 8576-24blocks: judge challenged "did the probe actually run?" — source was format-valid but no mechanism required the verification record to be findable; `probe:` was in practice but undefined in §5.5 | [§5.5](#55-source-provenance-v03) |
| **Retry-cap scope clarification** — the 3-attempt cap counts *hypothesis verification rounds*, NOT engineering bug fixes | CoreSwap SearchTree port: 3 iterations all crashed (null pointer → C++ exception → MSVC long 32-bit truncation), all engineering fixes — miscounting the cap would force abandoning a fixable port | [§9.4](#94-retry-cap-anti-entropy) |
| **Verification executor separation** — analysis (static) and verification (runtime, tool-requiring) may be performed by different executors; layered labels reflect actual execution; handoff = command template + criteria → executor runs + persists raw output → analyst interprets | CoreSwap: analysis subagent sandbox could not run block_probe/gradle; runtime verification was done by the main session | [§9.6](#96-verification-executor-separation-v07) |
| **Order-dependent semantic equivalence** — result equivalence is insufficient for order-dependent semantics (tie-break, cache order, traversal order, query-sequence dependence) | CoreSwap biome tie-break: C++ linear find `<` picks forest, vanilla SearchTree tree-order picks badlands; Java `previousResultNode` cache makes tie results depend on query sequence — static result-equivalence check cannot detect it | [§13](#13-protocol-generality-anchor-abstraction-v04) |
| **Judge three-source review baseline** — review MUST cross-check artifact snapshot vs git HEAD/working-tree diff vs verification records; working tree wins | CoreSwap judge read only the `.artifacts` snapshot and mis-reported "32-bit unfixed" after the 64-bit fix was applied by the main session | [§15.4](#154-consistency-contract) |
| **Version bump** v0.6 → v0.7 | five normative patches from first-host practice | [§10](#10-versioning) |

## Changelog from v0.6 (post-release fixes)

| Change | Trigger | Section |
|--------|---------|---------|
| **Source provenance implemented** — `@anchor.test`/`@anchor.idk` accept `source`; test anchors with missing/static source are INVALID (queryable, not crashing) | third-party engineering assessment: §5.5 was paper-only — README example crashed (`TypeError: test() got an unexpected keyword argument 'source'`) | [§5.5](#55-source-provenance-v03) |
| **Stub generation fixed + naming unified** — `init` generates `anchorlaw_stub.py` from `anchorlaw_stub_template.py`; default store `.anchorlaw/`; scanner recognizes `anchorlaw_anchors.py`; docs/examples updated to `@anchor.*` | assessment: `init` silently failed (looked for `pract_stub_template.py`, Practify-rename residue); `pract_*` naming split across CLI/scanner/docs | [§2](#2-uninstall-guarantee), [§6.2](#62-registry-aware-scanning) |
| **Summarize severity fix** — `by_severity` uses `effective_severity` | assessment: I/O missing-anchor displayed INFO but was summed as WARNING | [§6.1](#61-severity-layering) |

## Changelog from v0.5

| Change | Trigger | Section |
|--------|---------|---------|
| **Agent Execution Topology** — main-session/subprocess split, artifact contract, consistency contract, skill-execution coupling | agent-side execution pollution: skills (v0.5) fix knowledge dilution but not execution-process dilution; subprocess isolation keeps the main session clean and consistent | [§15](#15-agent-execution-topology-v06) |
| **Host Integration Contract** — hosts implement interface points (execution point, artifact paths, confirm hook, trigger point) without restructuring their framework | two-way adapter friction: every host (e.g. RE-Framework) re-invented integration glue; protocol must be an installable interface, not a framework to adapt to | [§16](#16-host-integration-contract-v06) |
| **Interface-surface audit** — every protocol-facing contract classified as interface definition vs implementation detail | protocol was a spec + scattered tools, not a coherent interface surface | [§15.5](#155-interface-surface-audit) |
| **Version bump** v0.5 → v0.6 | two new normative sections (§15, §16) | [§10](#10-versioning) |

## Changelog from v0.4

| Change | Trigger | Section |
|--------|---------|---------|
| **Anchor Skill Manifest** — layered, single-responsibility skills move protocol knowledge from always-loaded context to on-demand playbooks | agent-side attention dilution: protocol efficacy failed not in code but in agent context; full 13-section protocol + project rules diluted attention; users need only subsets (testing only, review only) | [§14](#14-agent-skills-anchor-skill-manifest-v05) |
| **CLI binding contract** — agents MUST operate via CLI, never internal imports | library API surface (~27 exports) would re-dilute attention exactly like the full protocol text | [§14.4](#144-cli-binding-contract) |
| **Version bump** v0.4 → v0.5 | new normative section (§14) added | [§10](#10-versioning) |

## Changelog from v0.3

| Change | Trigger | Section |
|--------|---------|---------|
| **Protocol rename** Practify → Anchorlaw (repo, packages, CLI) | generic-name collision risk; 10 same-name GitHub repos | §0 |
| **C++ support** — comment-form `@anchor.test` / `@anchor.idk` annotations | CoreSwap integration: header-inline worldgen + probe binaries | [§2.4](#24-cross-language-notes), [§13](#13-protocol-generality-anchor-abstraction-v04) |
| **Key Words (RFC 2119)** + universal quantifier discipline | unverified universal claims violate the Second Law | [§0](#0-key-words-and-universal-quantifier-discipline) |
| **Universal claim audit** — every MUST/guarantee carries evidence or is scoped | audit found 'All languages' claim exceeded Rust implementation | [§11](#11-universal-claim-audit-v04) |
| **Rule challenge process (Third Law)** — FP evidence forces rule downgrade/removal | protocol had no path to challenge its own rules | [§12](#12-rule-challenge-process-third-law-v04) |
| **Unit tests for scanner/anchors/noise** (55 tests) + CI self-scan | First Law applied reflexively: a verification protocol must verify itself | [§8](#8-maturity) |
| **Anchor execution tracking** — run_count / never_ran in health report | registered-but-never-run anchors are degraded anchors | [§5.4](#54-anchor-health-states) |
| **Severity layering actually applied** — P3 I/O functions now report INFO | implementation fixed severity to WARNING regardless of classification | [§6.1](#61-severity-layering) |

## Changelog from v0.2

| Change | Trigger | Section |
|--------|---------|---------|
| **Source provenance** — @pt anchors MUST carry source field | Practice feedback: anchors without trace provenance are unfalsifiable | [5.1 Test Anchor](#51-test-anchor), [5.5 Source Provenance](#55-source-provenance) |
| **Degraded verification** — three operating modes (full/partial/degraded) | Practice feedback: generated code often can't compile standalone | [9. Degraded Verification](#9-degraded-verification) |
| **Uncompilable anchor state** — honest declaration when code can't run | Practice feedback: binary-internal deps prevent anchorlaw test | [5.4 Anchor Health States](#54-anchor-health-states) |
| **Verify retry cap** — max 3 implement→verify cycles before going back to data collection | Practice feedback: prevent process entropy in unfalsifiable loops | [9. Degraded Verification](#9-degraded-verification) |

---

## 0. Key Words and Universal Quantifier Discipline

The key words "MUST", "MUST NOT", "SHOULD", "SHOULD NOT", and "MAY" in this
document are to be interpreted as described in **RFC 2119**.

**Universal quantifier discipline** (唯物实践论第五版 §6.2): every universal claim
in this protocol ("any", "all", "every", "never") MUST either
(a) carry a verification record in [Maturity](#8-maturity), or
(b) be explicitly scoped to its current implementation.
An unverified universal claim is a closed-framework language form — it violates
the Second Law (framework reflexivity). Every universal claim is audited in
[§11](#11-universal-claim-audit-v04).

---

## 1. Protocol Overview

Anchorlaw is a **three-layer code verification protocol** for vibe coding workflows:

| Layer | What it does | When it runs | Maturity |
|-------|-------------|-------------|----------|
| **Scanner** | Detects defensive code patterns via AST analysis | Compile-time (static) | **Verified** — Python: 38 findings 0 FP. TypeScript: validated on test files. |
| **Anchors** | Binds verifiable tests to function declarations | Compile-time (declarative) + Runtime (validation) | **Experimental** — 18/18 tests passed in photo_screener trial. |
| **Noise Cards** | Accumulates runtime failures as structured knowledge | Runtime (continuous) | **Unverified** — schema defined, no project has accumulated >0 cards. |

### Core Principle (First Law)

> Any claim must be convertible to a verifiable practice test, executable in finite steps with observable results. Otherwise it is invalid for the purpose of pursuing effectiveness.

### "Only Offense, No Defense"

The protocol does not prohibit. It demands proof.
- Traditional: "You cannot divide by zero." (defensive)
- Anchorlaw: "Prove the divisor is non-zero, or handle the zero case." (offensive)

The single allowed defense is `i_dont_know` — an honest declaration that opens the battlefield for practice feedback.

---

## 2. Uninstall Guarantee

> **A protocol must not become a new form of technical debt.**

The Anchorlaw Protocol guarantees that removing it from a project requires deleting at most **two files** and optionally **one line per source file**. Source files with residual anchor lines MUST continue to function correctly after removal.

### 2.1 Mechanism: `anchorlaw_stub.py`

Each anchorlaw-instrumented project contains a single stub file at the project root:

```python
# anchorlaw_stub.py
# Generated by `anchorlaw init`. Delete this file to disable all anchors.
# Keep this file without anchorlaw installed: decorators degrade to no-ops.

try:
    from anchorlaw import test as _anchor_test, i_dont_know as _anchor_idk
except ImportError:
    # anchorlaw not installed — anchors silently become no-ops.
    # Code continues to run without modification.
    def _anchor_test(description, test_fn, source=""):
        return lambda f: f

    def _anchor_idk(what, source=""):
        return lambda f: f

# Public names
test = _anchor_test
i_dont_know = _anchor_idk
```

Source files import from the stub:

```python
from anchorlaw_stub import test as pt, i_dont_know as idk

# @anchor: anchors auto-degrade if anchorlaw_stub.py or anchorlaw/ is removed.
# @pt lines can remain in source — they become dead imports (harmless).

@pt("empty list", lambda: process([]) == [])
@idk("behavior with large files not yet verified")
def process(data):
    ...
```

### 2.2 Three Operating States

| State | `anchorlaw_stub.py` | `anchorlaw/` | Behavior |
|-------|:---:|:---:|------|
| **Full** | Yes | Yes | Anchors register and validate. `anchorlaw test` works. |
| **Silent** | Yes | No | Decorators are no-ops. Code runs. Anchors don't register. |
| **Clean** | No | No | `from anchorlaw_stub import` fails. Remove that line. Code is pristine. |

### 2.3 Removal Procedure

```
1. Delete anchorlaw_stub.py
2. Delete anchorlaw/ directory (or uninstall anchorlaw pip package)
3. (Optional) Remove `from anchorlaw_stub import ...` lines from source files.
   These lines will cause ImportError if not removed, but:
   - A single sed/grep fixes all files: grep -rl "anchorlaw_stub" . | xargs sed -i '/anchorlaw_stub/d'
   - Or leave them — the ImportError is clean and explicit.
```

**No AST-level code rewriting is required. No scanning the entire project to strip decorators.**

### 2.4 Cross-Language Notes

- **Python**: Decorator-based no-op (as above)
- **TypeScript**: JSDoc annotations (`/** @anchor.test ... */`) are comments — removing anchorlaw requires zero code changes. The annotations become inert documentation. (Verified)
- **C++ (v0.4)**: line comments `// @anchor.test("description", source="...")` and `// @anchor.idk("description")`. Comments are inert by construction — removing anchorlaw requires zero code changes. The validation carrier is typically an independent probe binary (e.g. `block_probe.cpp` comparing against a reference implementation). Validated against a real header-inline project (CoreSwap density.h, 842 lines): annotations extracted correctly, zero false positives.
- **Rust (v0.27; supersedes the v0.16 not-supported decision)**: line comments
  `// @anchor.test("description", source="...")` — same declaration site as C++;
  comments are inert by construction; the validation carrier is typically a
  reference comparison (hash/dump against the ported-from implementation) or a
  synthetic golden case. **Correction of v0.16**: the earlier rationale ("an
  anchor layer would duplicate native guarantees") holds only for the arithmetic
  and ownership classes — Rust's debug overflow checks and borrow checker do catch
  those. It does not hold for the **silent semantic classes**, which the compiler
  cannot see: scalar narrowing (a bool read through a numeric accessor; a negative
  sentinel clamped by an unsigned parse), field-shape enumeration (an inline object
  parsed as a string id), half-open range porting (an inclusive `for … >=` loop
  rewritten as `..`, shifting every sample by one), and bit-packed field-versus-word
  confusion. Five such defects in one Java→Rust port were each found by reference
  comparison or a synthetic golden case — never by the compiler — and a sixth case
  had an unverified naming inherited as an axiom, invalidating a five-ring
  mechanism chain across sessions. Recording a claim together with its declared
  carrier is exactly what the anchor form does, so Rust is registered as a
  comment-form language. **Scope**: annotation-extraction ONLY, as for C++/Go/Java
  — P1-P6 defensive-pattern detection is not mapped.
- **Go (v0.16; v0.17 scoped)**: line comments `// @anchor.test("description", source="...")`
  — same declaration site as C++; comments are inert by construction; the
  validation carrier is an independent probe/test binary. Implemented in the
  reference extractor. **Scope (v0.17)**: registration means
  annotation-extraction ONLY — P1-P6 defensive-pattern detection is NOT
  mapped to comment-form languages (no defect detection until implemented).
- **Java (v0.16; v0.17 scoped)**: line comments `// @anchor.test("description", source="...")`
  — same declaration site as C++; comments are inert by construction; the
  validation carrier is an independent probe/JUnit binary. Implemented in the
  reference extractor. **Scope (v0.17)**: annotation-extraction ONLY — P1-P6
  not mapped (no defect detection until implemented).
- **All languages (scoped)**: For implemented languages (Python, TypeScript, C++, Go, Java, Rust), anchors MUST be removable by deleting a single dependency declaration, and annotations in source MUST be inert when the dependency is absent. Rust was excluded in v0.16 and is registered as a comment-form language from v0.27 (§2.4 records the correction).

---

## 3. Noise Card JSON Schema

(Unchanged from v0.1 — minor field clarifications)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://anchorlaw.dev/noise-card-v0.2.json",
  "type": "object",
  "required": ["noise_id", "timestamp", "trigger", "function_name", "observed", "expected"],
  "properties": {
    "noise_id": {
      "type": "string",
      "description": "Globally unique identifier"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time",
      "description": "ISO 8601 UTC timestamp of failure observation"
    },
    "trigger": {
      "type": "string",
      "description": "Exact input or condition that triggered the failure"
    },
    "function_name": {
      "type": "string",
      "description": "Fully qualified function name"
    },
    "observed": {
      "type": "string",
      "description": "What actually happened. Specific — stack traces, return values, error messages."
    },
    "expected": {
      "type": "string",
      "description": "What should have happened per the function's claimed behavior."
    },
    "anchor_violated": {
      "type": "string",
      "description": "Which anchor (test description) was violated, if any."
    },
    "discovery": {
      "type": "string",
      "description": "Verification backtracking: which claim/assertion did this failure reveal as mismatched, and what evidence contradicts it (records WHY we now judge differently — it does not accumulate generalizable knowledge; that is a host / separate knowledge mechanism's job, not Anchorlaw's)."
    },
    "curriculum": {
      "type": "string",
      "description": "Optional, verification-backtracking lesson for AI context injection — an actionable note on how this failure should adjust a verification claim. NOT a knowledge-base entry; reusable knowledge accumulation is a host / separate mechanism responsibility."
    },
    "converted_to_test": {
      "type": "string",
      "description": "Description of the regression test created from this noise card."
    },
    "resolved": {
      "type": "boolean",
      "default": false
    },
    "resolved_at": {
      "type": "string",
      "format": "date-time"
    },
    "tags": {
      "type": "array",
      "items": {"type": "string"},
      "description": "Classification tags"
    },
    "context_snippet": {
      "type": "string",
      "description": "Code snippet surrounding the failure point (max 500 chars)"
    },
    "language": {
      "type": "string",
      "description": "Origin language — enables cross-language curriculum"
    }
  }
}
```

---

## 4. AI Context Format

(Unchanged from v0.1)

---

## 5. Anchor Semantics

### 5.1 Test Anchor

| Property | Description |
|----------|-------------|
| **Purpose** | A verifiable practice test bound to a function declaration |
| **Semantics** | "I claim this function behaves correctly under condition X, and here is a reproducible test." |
| **Required fields** | `description` (human-readable), `test_fn` (executable predicate returning boolean) |
| **Required field (v0.3)** | `source` (provenance string): MUST record where the test vector data came from — trace_id, register/memory snapshot, observation timestamp. See [5.5 Source Provenance](#55-source-provenance). |
| **Compile-time check** | Every public function MUST have at least one test anchor OR one i_dont_know anchor |
| **Runtime check** | Test anchors SHOULD be executable via `anchorlaw test`. If code cannot be independently compiled (e.g., generated code with internal binary dependencies), see [9. Degraded Verification](#9-degraded-verification). |

### 5.2 I-Don't-Know Anchor

| Property | Description |
|----------|-------------|
| **Purpose** | Honest declaration of a cognitive boundary |
| **Semantics** | "This function has edge cases I haven't verified yet. I am actively inviting practice feedback." |
| **Required fields** | `what` (specific description of what is unknown) |
| **Optional field (v0.3)** | `source` (provenance string): for deferred-verification use cases, records what static analysis prompted this unknown — F5 output, missing trace coverage, etc. Helps distinguish "I don't know because I haven't looked" from "I looked and genuinely can't determine." |
| **Difference from TODO** | TODO = "I know what to do but haven't done it." I-don't-know = "I don't yet know what the correct behavior is." |

### 5.3 Staleness Detection

@i_dont_know anchors created more than 90 days ago, on functions that have been modified since the anchor was created, MUST be escalated:
- Scanner severity: INFO → WARNING
- Message: "This cognitive boundary was declared N days ago. Has sufficient practice data accumulated to convert it to a @anchor.test?"

Implementations SHOULD record the creation date of each @i_dont_know anchor. The `anchorlaw_stub.py`-based approach records this in the anchor file itself.

**Fail-closed (v0.28)**: an anchor whose age cannot be established MUST be treated as
stale, not fresh. "I do not know how old this is" is not evidence of recency — the
clause exists to escalate uncertainty, so a missing or unparsable timestamp escalates
rather than exempts. (2026-12-05: the reference implementation returned "not stale" on
both cases, so a rotted boundary kept reporting `healthy`.)

### 5.4 Anchor Health States

| State | Condition | Meaning |
|-------|----------|---------|
| `healthy` | All tests pass | Function's claimed behavior is verified |
| `unverified` | Only i_dont_know anchors, no tests | Exploration zone |
| `degrading` | Has tests but some fail | Previously verified behavior is now broken |
| `stale_unknown` | i_dont_know > 90 days, function modified | Cognitive boundary overdue for resolution |
| `skeleton` | No anchors at all | Violation of First Law |
| `uncompilable` (v0.3) | Has anchors but code cannot be independently compiled | Anchors carry source provenance but anchorlaw test cannot execute. Verification deferred to runtime trace comparison. Common when code depends on internal binary symbols. |

### 5.5 Source Provenance (v0.3)

> **Each test anchor must answer: "Where did this data come from?"**

Without source provenance, a test anchor is unfalsifiable — it could be derived from the same hypothesis it claims to verify (circular reasoning), or fabricated entirely. Source provenance is the data-layer anchor point that breaks this circle.

**Source string format:**

```
source="<source_type>:<binary_or_file>!<function>#<id>, offset=<addr>, <key_observations> observed <ISO8601_timestamp>"
```

**Source types:**

| Type | Meaning | Allowed for @pt | Allowed for @idk |
|------|---------|:--:|:--:|
| `trace` | Dynamic debugging: register/memory snapshot from Frida/x64dbg/etc. | ✅ | ✅ |
| `memory` | Memory dump: extracted constant tables, vtables, string tables | ✅ | ✅ |
| `probe` (v0.7) | Independent probe binary: compiled test harness whose parseable output asserts the behavior (e.g. `block_probe` for biome checks) | ✅ | ✅ |
| `static` | Static analysis inference (F5 output, IDA disassembly, Ghidra decompiler) | ❌ | ✅ |

**Rule:** @pt MUST use `trace` or `memory` source. @pt with `static` source or without source → INVALID (rejected at review).

**Rule:** @idk MAY use `static` source — honestly stating "this unknown was inferred from static analysis, not observed in trace."

**Examples:**

```
# Valid @pt — trace-based source
@pt("volume=5 → eax=1",
    lambda: speak(Animal(), 5) == 1,
    source="trace:foo.dll!speak#002, offset=0x1A, edx=5 eax=1 observed 2026-06-18T10:00:05Z")

# Valid @idk — static-based source, honest about origin
@idk("volume=100 时是否会溢出？",
     source="static:foo.dll!speak@0x1400077c0, F5 shows cmp edx,64h but trace never hit edx≥100")

# INVALID — @pt has no source
@pt("volume=5 → eax=1", lambda: speak(Animal(), 5) == 1)  # ← rejected
```

**Implementation note:** The `source` parameter is a string. Implementations MAY validate its format but MUST preserve it verbatim. The `anchorlaw_stub.py`-based approach passes `source` as an additional keyword argument to the decorator; when anchorlaw is not installed, the stub silently discards it (the anchor degrades to no-op but the source string remains in source code for audit).

**Rule (v0.7): Source Artifact Requirement.** `source` MUST be more than format-valid — the verification record it references MUST be findable on disk: the command that produced it and an output summary, stored under `.investigations/` or `.artifacts/` (e.g. a `regression-record.md` entry). The scan gate MUST check existence of the referenced record (at least WARN level: when a `source` references a probe/record with no on-disk artifact, warn — do not allow a silent PASS). Scope: this requirement applies to runtime-derived sources (`trace`, `memory`, `probe`); a `static` source (allowed only for `@anchor.idk`) is an inference without a run record and is exempt.

Rationale (CoreSwap 8576-24blocks): after adding `@anchor.test(..., source="probe:block_probe!SURFBIOME#003")`, the scan validated only the format; the judge challenged "did the probe actually run?" — it had run (`-biomeDump 812 73 -337 = badlands`) but the protocol had no mechanism requiring the verification record to be persisted, so `regression-record.md` had to be written afterwards. The value of `source` is reproducibility, and reproducibility presupposes the verification record can be found.

---

## 6. Scanner Pattern Catalog

### 6.1 Severity Layering

The `missing-anchor` pattern (P3) MUST be severity-layered based on function characteristics:

| Function Category | Severity | Rationale |
|-------------------|----------|-----------|
| Pure logic, no I/O calls | **WARNING** | High anchor value — easy to test, high regression risk |
| Contains I/O calls (`open`, `requests`, `Image.open`, etc.) | **INFO** | Low anchor value — test requires mocking or real resources. Suggest `@i_dont_know`. |
| Name starts with `test_` | **SKIP** | Already a test function. Don't flag. |
| Name starts with `_` | **SKIP** | Private/internal. Don't flag. |

I/O detection keywords (language-agnostic):
- File: `open`, `read`, `write`, `Path`, `fs`, `file`
- Network: `requests`, `fetch`, `http`, `curl`, `socket`, `connect`
- Image: `Image`, `PIL`, `imread`, `imwrite`, `decode`, `encode`
- Database: `execute`, `query`, `cursor`, `connect`, `collection`

Functions matching ≥2 I/O keywords are classified as I/O-heavy.

### 6.2 Registry-Aware Scanning

The scanner MUST consult the runtime anchor registry before reporting `missing-anchor`.

When `anchorlaw test` is run, all decorated functions register their anchors. The scanner checks this registry:
- Function found in registry with ≥1 test anchor → **do not report**
- Function found in registry with only `i_dont_know` → **do not report** (it's in honest exploration state)
- Function found in registry with no anchors → **report MISSING_ANCHOR**

This enables **out-of-line anchor files** (`anchorlaw_anchors.py`) — anchors registered on wrapper functions whose names follow the convention `_anchor_{function_name}` are associated with the target function.

### 6.3 Pattern Definitions

#### P3: Missing Practice Anchor (REVISED)

| Property | Value |
|----------|-------|
| **Severity** | WARNING (pure logic) / INFO (I/O-heavy) / SKIP (test_ prefix or private) |
| **Definition** | A public function without a test anchor or i_dont_know declaration, **and** not found in the anchor registry |
| **Cross-language** | Same severity layering applies in all implementations |

#### P1, P2, P4-P6

(Unchanged from v0.1: Swallowed Exception, Bare Exception Handler, Defensive Null Propagation, Trivially True Test, Vague TODO)

**Parse errors are NOT patterns (v0.17)** — an unparseable source file is a
tool-level `parse-error` marker (INFO severity), never classified as any
P1-P6 defensive pattern. A §12 challenge (Reasonix/Go audit) found the
SyntaxError fallback misclassified as swallowed-exception, producing false
ERROR counts; the reference scanner now emits `parse-error` (INFO).

**Optional-dependency guards are not P1 (v0.28, §12 challenge accepted)** — a `try`
whose guarded block starts with an import, caught only by `ImportError` /
`ModuleNotFoundError`, and handled with exactly `pass`, is the documented
optional-dependency pattern: nothing was attempted and there is no failure to handle.
The reference scanner reports it as `optional-import-guard` (INFO) instead of
`swallowed-exception` (ERROR). The exemption is narrow on purpose: a `pass` that
swallows any other exception, or an ImportError handler over a guarded block that does
not start with an import, remains P1 at ERROR. Evidence: the reference scanner flagged
its own `_notify_scanner` optional scanner-import guard, and five unit cases pin the
narrow signature.

#### P7-P10: Reliability-risk patterns (v0.17, language-agnostic)

Driven by the Reasonix/Go practice audit — real defect classes that P1-P6
(defensive-coding signals) do not cover. Defined language-agnostically
(§6 catalog extension); implementations map them per language (§13) and
Level 1 does not require them (§7).

| Pattern | Severity | Definition (language-agnostic) | Signal |
|---------|----------|-------------------------------|--------|
| **P7 LIFECYCLE** | WARNING | A resource is acquired with a release path, but the release has no timeout and no fallback — shutdown/cleanup can hang or block indefinitely | resource-recovery hang (e.g. shutdown without timeout) |
| **P8 STATE_MACHINE** | WARNING | A state can be entered with no corresponding exit event and no timeout fallback — the machine can remain in the state forever | permanent-state rotation (e.g. session stuck in a loop) |
| **P9 PATH-COORDINATION** | WARNING | An entry point short-circuits on an empty path, so the downstream flow silently does not execute | silent no-op on empty input (e.g. reconcile skips a directory) |
| **P10 COMPLEXITY** | INFO | The same data is fully traversed multiple times (repeated O(n) full scans) — latency risk on large inputs | repeated full scans (e.g. long-session load) |

---

## 7. Implementation Compliance Levels

| Level | Requirements |
|-------|-------------|
| **Level 1 — Scanner** | Implements P1-P6 with severity layering (6.1) and registry awareness (6.2). CLI. P7-P10 (v0.17 reliability-risk patterns) are language-agnostic definitions — implementations map them per language and Level 1 does NOT require them. |
| **Level 2 — Anchors** | Level 1 + stub-based anchor system (Section 2) with test/i_dont_know decorators. |
| **Level 3 — Noise** | Level 2 + noise card creation and AI context export. Staleness detection (5.3). |
| **Level 4 — Full Protocol** | Level 3 + runtime noise card accumulation integrated with test runner. |

---

## 8. Maturity

| Component | Python | TypeScript | C++ / Go / Java / Rust (comment-form) | Maturity | Latest Evidence |
|-----------|--------|-----------|-----------|----------|----------------|
| Scanner | ✅ | ✅ | annotation-extraction | **Verified** | photo_screener: 38 findings 0 FP; 55 unit tests (v0.4); severity layering verified by tests. **v0.17**: comment-form languages (C++/Go/Java/Rust) are annotation-extraction ONLY — P1-P6 detection is not mapped to them; P7-P10 reliability-risk patterns defined (implementation pending) |
| Anchors | ✅ | — | — | **Experimental** | photo_screener: 18/18 tests passed, 0 bugs found, 0 regressions |
| Source Provenance (v0.3) | — | — | — | **Scoped (first-host practice)** | Implemented in Python (v0.6 post-release + v0.7): `source` param accepted, INVALID when missing/static for `@anchor.test`; `probe:` type added v0.7. CoreSwap 8576-24blocks produced `probe:block_probe!SURFBIOME#003` anchors + regression records. |
| Noise Cards | ✅ | — | — | **Unverified** | 0 cards accumulated |
| AI Context | ✅ | — | — | **Conjecture** | 0 injection cycles run |
| Stub Uninstall | ✅ | ✅ (comment-form) | ✅ (comment-form) | **Verified** | Tested: delete stub + anchorlaw, code still runs via no-op fallback; comment-form inert by construction |
| Degraded Verification (v0.3) | — | — | — | **Conjecture** | Modes defined. No project beyond the reference host has exercised Partial/Degraded paths. |
| Agent Skills (v0.5) | — | — | — | **Conjecture** | §14 manifest defined. Reasonix reference implementation ships with manifest conformance tests (v0.5). No third-party agent trial yet. |
| Execution Topology (v0.6) | — | — | — | **Scoped (first-host trial)** | §15 contracts defined. CoreSwap 8576-24blocks (2026-08-08) exercised subprocess executor/judge/artifact chain; produced 5 patches (absorbed v0.7: §9.6 executor separation, §15.4 judge baseline). Reference conformance tests ship. |
| Host Integration Contract (v0.6) | — | — | — | **Scoped (DSH implements all four points; practice pending)** | §16 interface points defined. CoreSwap acted as first practice host (boundary clauses held; no framework restructuring). **v0.18: DSH (dsh/ subtree, 2026-08-13) is the first host implementing all four interface points** — trigger point: 11 anchor-* skills (§14 manifest, DSH format); execution point: 4 anchorlaw_* tools driving the anchorlaw CLI; confirm hook: anchorlaw preset Judge persona (`confirmed` granted only by the human, §15.4); artifact paths: `.artifacts/`/`.investigations/` conventions. Guarded by scripts/selfcheck.ps1 (7 items) + tests/test_manifest.py + tests/check_plugin_schema.mjs + tests/audit_preset_rows.mjs + tests/audit_prompt_variables.mjs. **v0.21: preset capability parity with the upstream standard preset** (5 rows tracked; the three optional external-agent/workflow rows stay `disabled: true` as upstream ships them) **+ fail-closed preset-row resolvability gate** (selfcheck item 6). **v0.23: the preset carrier migrated from the `$DSH_HOME/.agent-presets/<id>/` directory to a bundle-patch `@deepseek-ai/dsh-agent-preset` declaration row (upstream DSH 0.1.7); the gate now walks the bundle patch and `config.plugins[]`.** **v0.24: a second fail-closed gate covers preset template variables (self-check item 7), and stale `backgroundMode` config was removed.** **v0.25: a stale subagent-control row was dropped after upstream removed its subpath export, and the bundle now declares `engines.dsh` so an incompatible harness fails closed.** **v0.26: the same four interface points are now implemented on two host surfaces at once — the `web` profile and the Electron Desktop profile — with layout-aware gates; the Desktop surface is installed but its pipeline practice data is pending.** Pipeline trial data pending. |
| Review Gate Institutionalization (v0.9) | — | — | — | **Conjecture** | §15.4 trigger points defined (confirmed gating, major redirections, plan-time placement) + verification termination gates (external test set, three-tier opinions, round cap); cross-project practice review evidence (judge absence cost; v0.9's own review loop consumed 30+ minutes on a non-blocking encoding false positive). No host has exercised the mandatory checkpoint yet. Conformance tests ship with v0.9. |
| Judge-Driven Pipeline (v0.10; v0.11 amended; v0.13 scoped; v0.14 layered) | — | — | — | **Conjecture** | §15.1 four-stage pipeline defined (input contract → implementation spec → plan → parallel Workers → delivery); requirements discovery moved to a separate requirements protocol (Scout-driven, human-dialogue), Anchorlaw consumes its output; §15.4 acceptance-criteria-first (derived from input) + Judge-nod termination with mechanical fallback; v0.13: constructiveness claim scoped to the input-contract domain (registered in §11 after a §12 challenge), §9.4 retry cap upgraded to evidence saturation; v0.14: input contract layered (customer-confirmable facts only — architecture design produced at stage 1), §16.1 handover criterion generalized to a protocol-neutral input-contract confirmation criterion; v0.15: C-gate escalation hardened — 3 iterations on the same acceptance criterion unmet → the pipeline MUST halt entirely, the Judge submits a detailed report of the review situation and unresolved issues, and the human decides (no Judge pre-classification). Protocol-level design; no host has exercised the pipeline yet. Conformance tests ship with v0.15. |
| Verification Temporality (v0.22) | — | — | — | **Scoped (practice evidence exists; no compliant implementation yet)** | §9.8 defined. Trigger evidence is first-hand and recorded (CoreSwap three evidence losses: 260913-05 A2 overwritten first-round log, 260917-03 K2-D5 half log, 260913-06 lost failed first run; #144/#146 as project-only discipline). Two practice-side precedents already exist and are the shape the clause generalizes: unique temp zone for one-shot scripts, and "archive before same-label rerun". Not yet implemented: no host registers inverses per §9.8, and no scan gate checks §9.8 compliance. |
| Criterion Preconditions (v0.22) | — | — | — | **Scoped (trigger evidence exists; mechanism is a lift, not an invention)** | §15.1/§15.4 precondition set defined (`key`/`expected`/`check`), suspension semantics defined, status-immunity boundary stated. Trigger evidence: CoreSwap #161 (world-identity premise lapsed; judge three-source also missed it), #156 (master switch lost in rerun basis → whole arm VOID), M11 seed mismatch (three occurrences). Adoption path already exists in practice: the collection pipeline's self-certification gate is already a satisfaction check that voids a round — the clause lifts it into the criteria artifact. No host has implemented the artifact field yet. |
| Equivalence Tiers (v0.22) | — | — | — | **Scoped (practice precedents exist; tier adoption pending)** | §9.7.1 defined: E1/E2/E3 tier axis (named separately from §9.1 capability modes to avoid key collision), partial-equivalence honesty clause, four invalid-declaration forms. Practice precedents the clause generalizes: content-fingerprint gate with an explicit coverage boundary (#115), same-binary single-variable A/B (#150), per-file sha equality gate (#116), run-to-run noise anchors (#111/#148). Trigger evidence: #162 (a plausible comparability narrative refuted by a 10-line sample) and the interleaving family (MT8/9/10, #107, #113) that §9.7 never covered. |
| Process Invariants (v0.22) | — | — | — | **PI-1: Scoped (script-level implementation exists) / PI-2: Unverified (premise unregistered)** | PI-1 (halt is terminal, no silent inheritance) has a script-level precedent at the practice host (#160 fix) but no protocol-level conformance test. PI-2 (unique adjudication endpoint) is explicitly registered as **unverified**: the acyclicity premise is an assumption in the source analysis and has not been enumerated in practice; hosts MUST run the ≤1-round dependency-graph enumeration before adopting it, and amend to "cycles permitted but registered" if cycles are found. |
| Reference Integrity (v0.22) | — | — | — | **Scoped (decidable layer defined; checker not implemented)** | §14.7 defined for the decidable layer only (live-reference version, clause-number existence, anchor resolvability); semantic compatibility explicitly excluded as undecidable; historical archives explicitly excluded. Trigger evidence: #156/#13/#90 drift forms + repeated §15.4 amendment history. Carrier exists (the §11 audit table). Ownership assigned to protocol maintenance, not hosts. |
| Self-loop execution profile (v1.0) | — | — | — | **Scoped (reference validator implemented; no host trial)** | §15.7 defined: loop ledger (append-only JSONL, criteria sha256, hash chain), mechanical rules (satisfied→review, no-progress escalation, expired precondition, budget, frozen criteria, no `confirmed`). Reference: `python/anchorlaw/anchorlaw/loop.py` + `anchorlaw loop start|record|check` + 10 tests in `python/tests/test_loop.py`; synthetic CLI pilot recorded in `docs/assessments/2026-12-17-self-loop-pilot.md`. No host trial yet. |
| Design-rationale audit (v1.0) | — | — | — | **Conjecture** | §15.8 defined: rationale fields + frozen digest, deviation records, local INFO hints, optional deletion/inlining experiment; no checker implemented; no practice yet. |
| Failure-impact assessment (v1.0) | — | — | — | **Conjecture** | §15.9 defined: `failure_behavior` declaration, five fault scenarios, six impact classes, isolation rules; no practice yet. |

---

## 9. Degraded Verification (v0.3 Draft)

> **Not all anchored code can be independently compiled and run.** This is not a failure of the protocol — it is an honest recognition that data-layer verification has material prerequisites. When those prerequisites are absent, the protocol MUST degrade gracefully rather than pretend.

### 9.1 Three Operating Modes

| Mode | Condition | anchorlaw test | Confidence auto-promotion | Anchor source requirement |
|------|----------|:---:|:---:|:---:|
| **Full** | Anchorlaw installed AND code self-contained (no unresolved external deps) | ✅ Runs | ✅ draft→candidate (see §15.4: auto-promotion MUST note the absence of independent review) | @pt MUST have trace/memory source |
| **Partial** | Anchorlaw installed BUT code has unresolved dependencies (common: generated code depends on internal binary symbols) | ❌ Cannot run | ❌ Manual only | @pt MUST still carry source — the anchor serves as documented hypothesis until runtime verification becomes possible |
| **Degraded** | Anchorlaw not installed | ❌ N/A | ❌ Manual only | Source provenance still required in _anchors.py for audit trail |

### 9.2 Self-Containment Classification

Before `anchorlaw test` is invoked, the function MUST be classified:

**Self-contained:** No calls to external functions, no global variable references, no custom types from outside the translation unit.
→ Eligible for Full mode.

**Has-deps:** Calls other functions OR references global state OR uses custom types.
→ Check dependency resolution:
  - All dependencies are themselves self-contained AND generated → merge and compile → Full mode
  - Any dependency is unresolved → Partial mode → record in `uncompilable_functions.yaml`

### 9.3 Uncompilable Functions Manifesto

```yaml
# uncompilable_functions.yaml
- function: speak
  source_location: "foo.dll:0x1400077c0"
  uncompilable_reason: "depends on AudioDevice::write (0x140008000) and Animal::vftable"
  unresolved_deps:
    - type: function
      name: AudioDevice::write
      address: "foo.dll:0x140008000"
      implement_status: not_started
    - type: vtable
      name: Animal::vftable
      address: "foo.dll:0x140007000"
  suggested_path: "Implement AudioDevice::write first, then retry speak compilation"
  anchor_count: 4
  anchor_sources_valid: true  # all @pt have trace/memory source
```

### 9.4 Retry Cap (Anti-Entropy)

When Partial or Degraded mode is active, the implement→verify cycle is bounded by **evidence saturation**: after **3 consecutive hypothesis-verification rounds that produce no new data-layer evidence** (trace/probe), the methodology MUST force a return to data-layer collection (dynamic tracing) — escalating to the human rather than iterating blindly. A round that DOES produce new data-layer evidence resets the no-evidence streak and does not consume the cap: an exploration that is genuinely acquiring evidence each round is never cut off mid-evidence (the exact failure mode a §12 v0.13 challenge flagged).

Rationale: repeatedly tweaking hypotheses (implemented code) without new data-layer evidence (traces) is the definition of process entropy (实践偏离:过程熵增). The cap breaks this cycle by refusing to let the implementation iterate in isolation. "3 rounds" is the mechanical approximation; "3 rounds WITHOUT new evidence" is the precise criterion — the presence of new evidence is mechanically decidable (a new data point: a trace/probe record that does not duplicate a previously recorded one), so the gate stays mechanical while not penalizing evidence-producing iterations.

**Scope Clarification (v0.7; v0.13 amended):** the cap counts **hypothesis-verification rounds with no new data-layer evidence** — repeatedly adjusting a hypothesis (a model of *how the mechanism works*) with no new data-layer evidence (trace/probe) is process entropy and consumes the cap. **Engineering fixes do NOT consume the cap**: fixing implementation defects (compilation failures, crashes, runtime errors) may iterate indefinitely until correct. Distinguishing criterion:
- Hypothesis verification without new evidence: changes the *understanding* of the mechanism but produces no new data-layer evidence → consumes the no-evidence streak
- Hypothesis verification with new evidence: produces a new trace/probe record → resets the streak, does not consume the cap
- Engineering fix: changes an *implementation defect*; verifies whether the program runs as already-confirmed semantics → does not count

Rationale (CoreSwap 8576-24blocks): the SearchTree port (MultiNoiseUtil.SearchTree C++ version) iterated 3 versions, all crashing (null pointer → C++ exception → MSVC long 32-bit truncating INT64_MAX to -1) — every iteration was an engineering defect fix, unrelated to hypothesis verification; miscounting the cap would have forced abandoning a fixable correct port. The host human adjudicated.

### 9.5 Degraded Mode Honesty Statement

When operating in Partial or Degraded mode, tools and exports MUST prefix their output with:

> "以下验证结果基于降级模式（[部分/降级]）。置信度未自动提升。所有 test anchor 均记录了数据来源，但尚未通过可公共观测的实践检验。confirmed 状态需要人工对照 trace 证据后手动授予。"

This is not defensive — it is an honest declaration of the current verification ceiling. The protocol remains useful: anchors document hypotheses with provenance, noise cards accumulate known failures, and the structure preserves everything needed for full verification when data-layer conditions permit.

### 9.6 Verification Executor Separation (v0.7)

Analysis (static, no runtime) and verification (runtime, tool-requiring) MAY be performed by different executors — especially when an analysis subprocess sandbox has no shell or blocks executables.

1. **Layered labels reflect actual execution**: Full/Partial/Degraded describe the *actual means at verification execution time*, not the analyst's intent. An analysis artifact MUST NOT advance to `candidate` on static result-matching alone without runtime verification evidence (unless explicitly declared Degraded with an honest statement).
2. **Verification handoff**: the analyst produces a "command template + expected criteria"; the executor runs it and persists the raw output; the raw output returns to the analyst for interpretation. The executor executes but does not interpret; the analyst interprets but does not fabricate execution.
3. **Artifact chain completeness**: the handed-off command, the raw output, and the interpretation MUST reference each other under `.investigations/` / `.artifacts/`; a missing link means verification is incomplete.

Rationale (CoreSwap 8576-24blocks): the analysis subagent sandbox could not run block_probe/gradle, so all runtime verification was run by the main session. The manual flow worked (analyst produces command template → executor runs without interpreting → analyst interprets), but it relied on self-discipline and needed to be protocolized.

### 9.7 Verification Comparability Statement (v0.20)

Beyond the Degraded Mode Honesty Statement ([§9.5](#95-degraded-mode-honesty-statement-v07)), any output of a quantitative alignment/consistency metric MUST declare the **comparison basis** in three elements:

1. **Carrier** — in which representation domain / artifact layer each side is compared (e.g. raw-id probe domain self-consistency vs cross-domain write-decoded bit-exactness).
2. **Coverage** — sample scope: single-point or batch, which generation stages are included, what is excluded.
3. **Comparability with prior metrics** — whether the metric continues a historical measurement line; if not comparable, a one-line statement of the difference is REQUIRED.

Rationale (CoreSwap M16): a probe-domain self-consistent 96.06% and an archive-write-level 82.16% were nearly compared directly and misread as a "14pp regression" — the two carriers differ (raw-id domain self-consistency vs cross-domain write-decoded per-bit) and have no comparability whatsoever. Metrics without a declared basis invite cross-caliber misjudgment; the declaration is the quantitative sibling of the §9.5 honesty statement.

#### 9.7.1 Equivalence Tiers (v0.22)

The three elements above state *what* must be declared. The tiers state *when two executions may be judged observationally equivalent at all*. The tier names are deliberately on their own axis (`E1`/`E2`/`E3`), NOT reusing the §9.1 capability modes (`Full`/`Partial`/`Degraded`): the two axes are independent, and sharing names across meanings is the clause-level form of key collision this protocol audits for.

| Tier | Form | What may be claimed |
|------|------|---------------------|
| **E1 — same carrier, single variable** | One execution body, zero recompilation, runtime flag override | Observational equivalence MAY be asserted constructively (both sides are the same binary, so the "no branching outside `S`" premise below is discharged by construction). This is the only tier that supports magnitude-level conclusions. |
| **E2 — cross carrier or cross form** | Different binary, different build, different gating form | Equivalence MUST be read as **restriction to the mutually declared observation-key set `S`** (e.g. the changed set, the fingerprinted chunk set, the per-block comparison denominator). Components outside `S` (a `common`-count gap, a section-count semantic) MUST NOT enter the equivalence judgement. E2 is a **normal** tier, not a failure mode — cross-version and cross-implementation work lives here permanently. |
| **E3 — interleaving unknown** | The two observations were not taken under the same interleaving (concurrency, parallel arms, probe interference) | Equivalence is **not decidable**. Only "no difference was observed under the recorded interleaving" may be claimed, worded in the shape of the §9.5 honesty statement. |

**Partial-equivalence honesty clause.** The underlying relation is only a **partial** equivalence: it is symmetric and transitive, but **reflexivity is not preserved**. Two executions that "look the same" may branch on a key outside `S`, and the relation then simply does not apply — respect is a *condition*, not a given. Before declaring equivalence at E1 or E2, the claim MUST state why no branching outside `S` occurs (at E1 this is discharged by the shared binary; at E2 it requires an explicit statement such as a content fingerprint taken before the uncovered path). A boundary declaration of the form "this fingerprint does not cover write-back / the concurrent path" is a REQUIRED part of the declaration, not a footnote.

**Invalid declarations (counter-example list).** §9.7 states what a declaration must contain; these forms are declared INVALID regardless of their completeness:

1. **Counting identity is not set identity** — equal cardinality across two sides does not establish equal membership (CoreSwap #162: `emptySec` is a count, not the set).
2. **Same caliber is not absence of spurious difference** — two numbers taken under nominally the same carrier may still differ by an unregistered factor.
3. **A plausible comparability narrative is not verification** — an explanation that "this explains the number" MUST itself be checked by an independent cheap sample before it is used as a premise (CoreSwap #162: a reasonable-sounding "46/46 = ABI switch" was refuted by a 10-line log sample).
4. **Presence of the required premise is not its satisfaction** — a grep proving a switch *exists* does not prove it was *in effect* during the measurement (CoreSwap #162).

Rationale (CoreSwap #162 + #115 + MT8/9/10 + #107 + #113): §9.7 as written is self-declared — a wrong declaration had no mechanical interception point, and interleaving form had no place in the three elements at all. The tier + key-set form gives the declaration something that can be refuted; the honesty clause imports the fact that the underlying relation is partial.

### 9.8 Verification Temporality (v0.22)

A verification action is not a side-effect-free observation. Every action that mutates disk state MUST register its **effect** and its **inverse**:

1. **`in-place` effects** — overwriting an existing log or artifact, rebuilding an index in place, changing a gate default, mutating a shared execution environment. Each MUST carry either
   - an **inverse** that is addressable on disk (an archived copy path, a renamed label, an environment-restore record), or
   - an explicit **irreversible declaration with a reason** (in the shape of the §9.5 honesty statement).
   Writing an inverse MUST NOT be fabricated to satisfy the clause: an inverse that does not actually restore the prior state is worse than a declared irreversible effect, because it makes a false claim (§7 behavior code).
2. **`derived` effects** — a newly created artifact under a fresh name, a new temporary directory, a new log path. These are compliant by construction (the inverse is identity: discard).

**What this clause does NOT require.** Automatic rollback, snapshotting, or any runtime mechanism that reverts verification side effects. Execution is host scope ([§16.2](#162-boundary)); the protocol requires the effect and its inverse to be **registered and addressable** — the same shape as the [§5.5](#55-source-provenance-v03) Source Artifact Requirement, one level up: §5.5 requires the *evidence for a claim* to be addressable; §9.8 requires the *inverse of a side effect* to be addressable. Automatic reversion is forbidden precisely because a failed round's artifacts are the more valuable evidence (a reverted failure is an unrecoverable failure).

**Mechanical form.** A verification action is compliant iff, for every `in-place` effect it declares, a `source`-addressable inverse (or an explicit irreversible declaration) exists. The inverse pointer is carried as its **own field on the verification record** — it is NOT appended to the `source=` string: `source` answers "which record backs this claim", the inverse answers "how was this side effect contained", and merging two different facts into one string muddies both the semantics and the scan gate.

Rationale (CoreSwap #144/#146 + three recorded evidence losses): the protocol constrained conclusions (§15.4 supersession), capability (§9 degraded modes) and round counts (§9.4), but said nothing about what a verification action leaves behind. The failures were real and recorded: a first-round log overwritten by a same-label rerun, a half-written log, a lost failed first run — and because no registry existed, the judge's three-source baseline could not check for the absence of an inverse it had never been told about. The source paper's own boundary is the accurate claim: the inverse's correctness is an obligation on the author, not a property the runtime verifies — so what this protocol adds is a **declaration** guarantee, honestly labeled as such.

---

## 10. Versioning

- Protocol versions are `v{major}.{minor}`.
- Minor version changes MUST be backward-compatible (old noise cards remain readable).
- Current version: **v1.0** — structural baseline; individual components carry their §8 maturity levels. All components subject to change based on practice feedback.

---

> "This specification is a working hypothesis. Its truth will be determined not by argument, but by whether it produces more reliable code in practice. The source provenance requirement (v0.3) is a wager: that requiring test data to carry its data-layer origin will break the circular reasoning that makes AI-generated code verification unfalsifiable. The wager will be settled not in this document, but in real projects."
>
> — First Law, Applied Reflexively

---

## 11. Universal Claim Audit (v0.4)

Per [§0](#0-key-words-and-universal-quantifier-discipline), every universal claim is audited here. Claims without verification evidence are qualified to their current scope.

| Claim | Location | Verification | Status |
|-------|----------|-------------|--------|
| "Anchors MUST be removable by deleting a single dependency" | §2.4 | Python stub tested; TS/C++ comment-form inert by construction; Go/Java share the C++ line-comment form (v0.16 extractor wired); Rust registered as a comment-form language from v0.27 (the v0.16 exclusion is superseded, §2.4) | ⚠️ scoped (Python verified; comment-form languages by construction) |
| "Every public function MUST have ≥1 anchor" | §5.1 | P3 enforced in Python scanner (unit-tested); TS/C++ pending | ⚠️ scoped to Python |
| "I/O functions MUST be INFO, pure functions WARNING" | §6.1 | Python scanner severity layering verified by tests (v0.4 fix) | ✅ verified |
| "Scanner: 0 false positives" | §8 | photo_screener: 38 findings 0 FP — **single-run evidence** | ⚠️ single-run |
| "90-day staleness MUST escalate" | §5.3 | `created_at`-based escalation implemented and **fail-closed from v0.28** (a missing or unparsable date counts as stale, not fresh); **"function modified since anchor" detection NOT implemented** | ⚠️ partial |
| "An optional-dependency guard (`try: import …` + `except ImportError: pass`) is not a swallowed exception" | §6.3 (v0.28) | Reference scanner separates it as `optional-import-guard` (INFO); the exemption is narrow (ImportError family, guarded block starts with an import, body exactly `pass`) and pinned by five unit cases | ⚠️ scoped (reference implementation only) |
| "Scanning skips generated directories" | §6 (v0.28) | Reference scanner skips `build`/`dist`/`__pycache__`/`node_modules`/`.venv`/`venv`/`.git`, and the reporter shares the same iterator so its file count cannot drift from what was scanned | ⚠️ scoped (reference implementation only) |
| "Noise cards remain readable across minor versions" | §10 | `from_dict` backward-compat tested | ✅ verified |
| "Each skill MUST cover exactly one protocol action" | §14.1 | Manifest conformance tests (v0.5) check structural properties; single-responsibility is a normative clause | ⚠️ scoped (reference implementation) |
| "Skills MUST operate via CLI, never internal imports" | §14.4 | Reference implementation bodies contain no `import anchorlaw` guidance (sole exception: `create_noise_card` runtime hook); CLI commands only | ⚠️ scoped (reference implementation) |
| "Skill bodies MUST NOT copy protocol rule text" | §14.1 | Reference implementation bodies reference protocol §N lines instead of quoting rules | ⚠️ scoped (reference implementation) |
| "Severity layering applies in all implementations" | §6.3 | Severity layering unit-tested in Python scanner; TS/C++ mapping pending | ⚠️ scoped (Python verified) |
| "Uninstalled skills MUST have zero effect on agent context" | §14.3 | Manifest conformance tests only load installed files; uninstalled-file check is a structural guarantee of the reference layout | ⚠️ scoped (reference implementation) |
| "Every operational command in a skill body MUST be a CLI subcommand" | §14.4 | Reference implementation command lines are `anchorlaw`/`anchorlaw-scanner` invocations; sole exception `create_noise_card` | ⚠️ scoped (reference implementation) |
| "Subprocess working context MUST NOT enter the main session" | §15.2 | Host-platform isolation semantics (Reasonix task/fleet); protocol normative clause | ⚠️ scoped (host capability) |
| "Subprocess MUST persist artifacts before returning" | §15.2 | Reference subprocess profiles write artifacts per contract; conformance tests check artifact schema | ⚠️ scoped (reference implementation) |
| "`confirmed` MUST be granted only by a human" | §15.4 | Consistency contract normative; reference profiles never write `confirmed` | ⚠️ scoped (reference implementation) |
| "A Host MUST NOT restructure its framework to integrate" | §16.2 | Boundary clause; **DSH host adaptation (v0.18, 2026-08-13) integrated without restructuring** — the `dsh/` subtree adds an adaptation layer, the DSH framework itself is untouched | ⚠️ scoped (DSH implemented) |
| "A Host MUST NOT fork Anchorlaw; use §12 challenge or new interface point" | §16.2 | Boundary clause; **DSH adaptation filed its project-level-plugin need through the host feedback path instead of forking** (deepseek-ai/deepseek-harness discussion #306, 2026-08-13) | ⚠️ scoped (DSH feedback path used) |
| "Subprocess MUST return only final answer + artifact references" | §15.2 | Reference role profiles follow this; isolation itself is host capability | ⚠️ scoped (reference implementation) |
| "Review gate MUST NOT change status directly" | §15.4 | `test_review_gate_is_opinion_only` covers the judge reference profile | ⚠️ scoped (reference implementation) |
| "Host MUST implement the four interface points" | §16.1/§16.3 | **DSH (dsh/ subtree, v0.18, 2026-08-13) implements all four**: execution point (4 anchorlaw_* tools → anchorlaw CLI), artifact paths (`.artifacts/`/`.investigations/` conventions), confirm hook (anchorlaw preset Judge persona — `confirmed` only by the human), trigger point (11 anchor-* skills + subagent delegation); guarded by selfcheck (7 items, incl. fail-closed preset-row resolvability — 2026-09-09 upstream rename `dsh-workflow-worker-thread` → `dsh-workflow-ptc`; 2026-09-23 preset carrier migrated to a bundle patch, gate extended to `config.plugins[]`; 2026-10-17 prompt-variable gate added after upstream dropped `cwd`; 2026-10-24 stale subagent-control row dropped after upstream removed its subpath export, and `engines.dsh` adopted; 2026-11-13 the Electron Desktop profile added alongside `web`, with layout-aware gates). Pipeline practice data pending on the Desktop surface | ⚠️ scoped (DSH implements; practice pending) |
| "`source` references MUST have an on-disk artifact; scan gate WARNs on missing" | §5.5 (v0.7) | Reference scanner implements the existence check; CoreSwap workflow persisted regression records | ⚠️ scoped (reference implementation + first-host practice) |
| "Retry cap counts hypothesis rounds, not engineering fixes" | §9.4 (v0.7; v0.13 amended) | CoreSwap SearchTree port (3 crash iterations, all engineering) adjudicated by host human; v0.13 amended — the cap counts hypothesis rounds **without new data-layer evidence** (evidence saturation); engineering fixes never consume it | ⚠️ scoped (first-host practice) |
| "Verification executor separation: layered labels reflect actual execution" | §9.6 (v0.7) | CoreSwap analysis subagent sandbox lacked shell; main session executed | ⚠️ scoped (first-host practice) |
| "Order-dependent semantics MUST be explicitly annotated/verified" | §13 (v0.7) | CoreSwap biome tie-break: static result-equivalence missed forest-vs-badlands | ⚠️ scoped (first-host practice) |
| "Convergent tasks (writing, verification) default to `inline`; the main agent writes with full context" | §15.3 (v0.8) | Execution-mode selection principle; **superseded in v0.10** — the main session holds the acceptance criteria and adjudicates, while module code is produced by parallel Workers under an approved spec | ⚠️ superseded (v0.10) |
| "The only sanctioned reference subagent role is the review gate (judge)" | §15 (v0.8) | `anchor.scout`/`anchor.worker` removed in v0.8 as RE-derived; **reinstated in v0.10** as general-protocol programming roles (Scout = requirements analysis/spec drafting, Worker = module implementation); `anchor.judge` remains kind:role, now dual-use (driver + isolated acceptance) | ⚠️ superseded (v0.10) |
| "Judge MUST cross-check artifact snapshot vs git diff vs verification records" | §15.4 (v0.7) | CoreSwap stale-snapshot mis-report ("32-bit unfixed") after main-session fix | ⚠️ scoped (first-host practice) |
| "`confirmed` MUST be granted only after a judge review opinion exists for the artifact" | §15.4 (v0.9) | Normative clause (trigger points); reference profile never writes `confirmed`; no host exercised the gating yet | ⚠️ scoped (unverified) |
| "Major redirections (case reopening, root-cause determination, significant scope decisions) MUST be judge-reviewed" | §15.4 (v0.9) | Normative clause (trigger points); triggered by cross-project practice review — judge absence let a wrong direction persist to phase 13 | ⚠️ scoped (unverified) |
| "Producer self-review does NOT constitute the review gate; the review gate MUST be independent" | §15.4 (v0.9) | Normative clause; "the main agent wrote and verified it" was being treated as review itself | ⚠️ scoped (unverified) |
| "Auto-promoted `candidate` (Full mode) MUST note the absence of independent review" | §15.4/§9.1 (v0.9) | Normative clause (self-review ≠ review gate, path b); consistent with the state machine's two-path `candidate` row | ⚠️ scoped (unverified) |
| "Workflow plans MUST pre-place judge steps at trigger points" | §15.4 (v0.9) | Normative clause; judge was only added when the user reminded the agent — must be a planned step | ⚠️ scoped (unverified) |
| "Verification terminates on the external test set; producers MUST NOT add tests in place during verification" | §15.4 (v0.9) | Normative clause (termination gates, A); practiced in the v0.9 patch itself — the self-imposed §11 assertion was dropped instead of kept as an expanded gate | ⚠️ scoped (unverified) |
| "Review opinions have exactly three tiers; only blocking (test failure / compile failure / claim-vs-implementation contradiction) blocks commit" | §15.4 (v0.9) | Normative clause (termination gates, B); encoding false positive was classified info and excluded after byte-level check | ⚠️ scoped (unverified) |
| "Verification rounds on one issue are capped at 3, counted in the plan; round 4 MUST escalate to the human" | §15.4 (v0.9) | Normative clause (termination gates, C); **superseded in v0.10 by Judge-nod termination** — criteria satisfied = done; unmet criteria escalate to the human via §12 or amendment | ⚠️ superseded (v0.10) |
| "Evidence conflicts resolve via §12 or recorded exclusion — never by re-entering the verification loop" | §15.4 (v0.9) | Normative clause (termination gates, E); reuses the existing §12 channel, no parallel rule created | ⚠️ scoped (unverified) |
| "Programming is Judge-driven: a four-stage pipeline (spec → plan → parallel implementation → delivery) terminates per stage on the Judge's nod" | §15.1 (v0.10; v0.11 amended) | Normative clause (pipeline model); v0.11 cut the six-stage model — requirements discovery moved to a separate requirements protocol, Anchorlaw consumes its output as input contract; no host has exercised it yet | ⚠️ scoped (unverified) |
| "Implementation MUST NOT begin before the human confirms the requirements at the human authorization gate" | §15.1/§16.1 (v0.10) | **Superseded in v0.11** — the human authorization gate moved into the external requirements protocol; Anchorlaw's stage 0 input contract is already-confirmed requirements, no re-confirmation inside Anchorlaw | ⚠️ superseded (v0.11) |
| "The Judge derives acceptance criteria from the input contract (confirmed requirements + technical-constraint specification) before implementation begins" | §15.4 (v0.10; v0.11 amended; v0.14 amended) | Normative clause (acceptance criteria first); v0.11 amended — criteria derive from the external input, not from in-protocol requirements discovery; v0.14 amended — input contract carries customer-confirmable facts only, architecture design is stage-1 output | ⚠️ scoped (unverified) |
| "The pipeline terminates on the Judge's nod (criteria satisfied), not on round counting; a criterion unmet across iterations MUST escalate to the human (§12 challenge or amendment)" | §15.4 (v0.10) | Normative clause (Judge-nod termination, C); **superseded in v0.12** — the "not on round counting" form relied on the Judge recognizing persistent failure; v0.12 restores a mechanical 3-iteration fallback on the same criterion | ⚠️ superseded (v0.12) |
| "Pipeline iteration on the same acceptance criterion is capped at 3; iteration 4 MUST halt the pipeline, and the Judge MUST submit a detailed report of the review situation and unresolved issues for the human to decide" | §15.4 (v0.12; v0.15 amended) | Normative clause (termination gates, C mechanical fallback); v0.15 amended — the escalation halts the whole pipeline and hands the decision fully to the human (no Judge pre-classification) | ⚠️ scoped (unverified) |
| "Module integration (stage 3) and delivery (stage 4) MUST be preceded by an isolated judge subprocess acceptance" | §15.4 (v0.10; v0.11 amended) | Normative clause (key-checkpoint isolated acceptance); stage numbers updated for the four-stage pipeline | ⚠️ scoped (unverified) |
| "Scout (spec drafting) and Worker (module implementation) are subprocess roles; their working context MUST NOT enter the main session" | §15.1/§15.2 (v0.10; v0.11 amended) | Normative clause (role definition); v0.11 narrowed Scout to spec drafting — requirements analysis is external | ⚠️ scoped (host capability) |
| "Anchorlaw consumes a confirmed requirements document + technical-constraint specification as its input contract; requirements discovery is external (a separate requirements protocol); architecture design is produced at pipeline stage 1" | §15.1 (v0.11; v0.14 amended) | Normative clause (input contract, stage 0, v0.14 layering); no host has exercised the handover yet | ⚠️ scoped (unverified) |
| "Derived acceptance criteria MUST be persisted as an artifact under the artifact store (default `.artifacts/`) for delivery-acceptance traceability" | §15.1 (v0.11) | Normative clause (input contract stage 0); consistent with §5.5 source artifact | ⚠️ scoped (unverified) |
| "Within the input-contract domain, programming is constructive — it converges on pre-defined acceptance criteria; the claim does not assert universality (reverse engineering is exploratory and outside the domain)" | §15.1 (v0.13) | Registered after §12 challenge (RE report: unregistered universal claim; CoreSwap SearchTree/biome tie-break as mixed-task counter-evidence); RE explicitly outside the domain | ⚠️ scoped (input-contract domain) |
| "The input contract carries customer-confirmable facts (claims, boundaries, terminology, technical constraints); architecture design (modularization, dependency direction, interfaces) is produced at pipeline stage 1" | §15.1 (v0.14) | Normative clause (stage-0/stage-1 boundary, v0.14 layering); no host has exercised it | ⚠️ scoped (unverified) |
| "An input contract counts as *confirmed* only when semantically converged — every claim translatable to a verification assertion, no open hypotheses the implementation depends on" | §16.1 (v0.13; v0.14 generalized) | Normative clause; generalized from the v0.13 RE handover criterion to be protocol-neutral (names no upstream framework) | ⚠️ scoped (unverified) |
| "Go and Java anchors use line-comment declaration (`// @anchor.*`) with an independent probe/test binary as validation carrier" | §2.4/§13 (v0.16; v0.17 scoped) | Reference extractor wired (same regex as C++); no real-project practice yet; **v0.17: annotation-extraction ONLY — P1-P6 not mapped, no defect detection** | ⚠️ scoped (annotation-extraction only; defect detection pending) |
| "Rust anchors use line-comment declaration (`// @anchor.*`) with an independent probe, synthetic golden case, or reference comparison as validation carrier" | §2.4/§13 (v0.27) | Reference extractor wired (same regex as C++, `.rs` in the extension set); practice evidence comes from a Java→Rust port where five silent-semantic defects were located by reference comparison or golden cases and one unverified naming invalidated a five-ring chain — no Rust anchor has yet been authored and replayed; **annotation-extraction ONLY — P1-P6 not mapped** | ⚠️ scoped (registration + extractor; no anchor authored in Rust yet) |
| "P7-P10 reliability-risk patterns (LIFECYCLE/STATE_MACHINE/PATH-COORDINATION/COMPLEXITY) are defined language-agnostically; implementations map them per language and Level 1 does not require them" | §6 (v0.17) | Definitions driven by the Reasonix/Go practice audit (real defect classes outside P1-P6); no implementation yet | ⚠️ scoped (defined; implementation pending) |
| "An unparseable source file is a tool-level parse-error marker (INFO), never a P1-P6 defensive pattern" | §6 (v0.17) | §12 challenge (Reasonix/Go audit: SyntaxError misclassified as swallowed-exception); reference scanner implements PARSE_ERROR | ⚠️ scoped (reference implementation) |
| "Rust is not supported by design — its compiler, borrow checker, and test framework already provide the verification this protocol adds elsewhere" | §2.4 (v0.16) | Design decision; an anchor layer would duplicate native guarantees | ⚠️ scoped (design decision) |
| "Any candidate+ conclusion overturned by later evidence MUST be expressed as a supersession record; the chain MUST mechanically answer the currently valid conclusion and its history" | §15.4 (v0.20) | Normative clause (supersession chain semantics); acceptance = one overturn = 1 supersession record + 0 original-text rewrites; carrier is host scope | ⚠️ scoped (normative clause, host practice pending) |
| "Any quantitative alignment/consistency metric MUST declare the comparison basis (carrier / coverage / comparability with prior metrics)" | §9.7 (v0.20) | Normative clause (comparability statement); acceptance = spot-checked quantitative conclusions carry all three elements with historical comparability explicit | ⚠️ scoped (normative clause, host practice pending) |
| "Handover documents MUST distinguish verified conclusions from unverified hypotheses (labeled); the inheritor MUST run one cheap independent verification before using a direction-level conclusion as a premise" | §16.3 (v0.20) | Normative clause (host handover validation, checklist item 7); targets the M11/M14 root cause (hypothesis crossing a session boundary as axiom) | ⚠️ scoped (normative clause, host practice pending) |
| "Every in-place side effect of a verification action MUST carry an addressable inverse or an explicit irreversible declaration; automatic rollback is forbidden" | §9.8 (v0.22) | Normative clause (verification temporality); trigger evidence is first-hand (three recorded CoreSwap evidence losses; `merge_index.py` rebuild-style write is a live data-loss risk); acceptance = an in-place effect whose inverse is addressable on disk, and an irreversible effect with a stated reason. **Not yet implemented by any host; the inverse pointer's carrier is deliberately a record field, not the `source=` string.** | ⚠️ scoped (normative clause, no compliant implementation yet) |
| "An acceptance criterion carries the external facts it depends on; when a precondition lapses the criterion is suspended and its dependents are marked premise-expired, and no status is auto-changed" | §15.1 / §15.4 (v0.22) | Normative clause (criterion preconditions); trigger evidence = CoreSwap #161 (judge three-source also missed the lapse), #156, M11; the status-immunity half is bounded by the existing one-way transition rule and the confirm hook, both of which are separately verified | ⚠️ scoped (normative clause, host practice pending) |
| "Two executions may be judged observationally equivalent only within a declared equivalence tier, comparing only the mutually declared observation-key set; equivalence of the underlying relation is partial (reflexivity not preserved)" | §9.7.1 (v0.22) | Normative clause (equivalence tiers + partial-equivalence honesty clause + invalid-declaration list imported from #162); practice precedents #115/#150/#116/#111/#148 already exhibit the tier shapes | ⚠️ scoped (normative clause, tier adoption pending) |
| "A halted pipeline is terminal: its state MUST NOT be inherited as the basis of a subsequent round, and the halt MUST terminate with a mechanical signal" | §15.4 PI-1 (v0.22) | Normative clause (process invariant); a script-level precedent exists at the practice host (#160) and the clause is deliberately host-neutral | ⚠️ scoped (normative clause, no conformance test yet) |
| "Multiple parallel candidates for one criterion MUST converge on a unique adjudication endpoint before any is cited as a conclusion" | §15.4 PI-2 (v0.22) | **Registered as unverified by construction**: its premise (acyclic criterion-dependency graph) is an assumption in the source analysis, not a derived property; the clause itself mandates a ≤1-round enumeration before adoption and an amendment path if cycles are found | ⚠️ unverified (premise unregistered — stated, not hidden) |
| "Live references to this protocol MUST be checkable at the decidable layer (version currency, clause-number existence, anchor resolvability); semantic compatibility is out of scope as undecidable, and historical archives are exempt" | §14.7 (v0.22) | Normative clause (reference integrity, applied to the protocol's own citations); scope deliberately limited to the decidable layer; checker not implemented (owner: protocol maintenance) | ⚠️ scoped (normative clause, checker not implemented) |
| "A self-loop MUST NOT grant `confirmed`, MUST NOT modify frozen criteria, and MUST escalate satisfied/no-progress/precondition-expired/budget cases per §15.7" | §15.7 (v1.0) | Reference ledger validator + 10 unit tests (`test_loop.py`) enforce the mechanical subset; no host trial | ⚠️ scoped (reference validator only) |
| "Component necessity is not mechanically auditable; §15.8 audits deviation disclosure against a frozen design rationale, not design quality" | §15.8 (v1.0) | Normative non-goal statement; deviation records/hints defined; no checker or practice yet | ⚠️ conjectural (no implementation) |
| "Failure-impact observations are evidence, not proof; they must run in isolation and record an impact class" | §15.9 (v1.0) | Normative definition; no implementation/trial yet | ⚠️ conjectural |

---

## 12. Rule Challenge Process (Third Law, v0.4)

A rule (scanner pattern, severity assignment, or protocol clause) that produces **verified false positives** MUST be downgraded or removed. This is the protocol's self-诉讼 channel — the answer to "how do we overturn a rule?"

1. **Report** — File an issue with a minimal reproduction case (code snippet + scanner output).
2. **Verify** — A maintainer reproduces the FP. The repro case is added to the scanner test suite as a regression test (marked as a known-FP exclusion so the pattern is not re-added blindly).
3. **Adjudicate** — The rule is either (a) refined to exclude the case, (b) downgraded in severity, or (c) removed from the catalog. The rationale MUST be recorded in the protocol changelog.
4. **Evidence requirement** — A rule without FP evidence cannot be weakened; a rule with confirmed FPs cannot be kept unchanged.

---

## 13. Protocol Generality: Anchor Abstraction (v0.4)

Anchorlaw is a **language-agnostic protocol**. An anchor is defined by two orthogonal properties, independent of any language's syntax:

| Property | Python | TypeScript | C++ | Go / Java (v0.16) | Rust (v0.27) |
|----------|--------|-----------|-----|------------------|-------------|
| **Declaration site** — where the anchor attaches to code | decorator | JSDoc comment | line comment (`// @anchor.*`) | line comment (same as C++) | line comment (same as C++) |
| **Validation carrier** — what executes the check | `test_fn` lambda | runtime assert | independent probe binary | independent probe/test binary | probe binary, synthetic golden case, or reference comparison |
| **Removal** — behavior without the protocol | no-op decorator | inert comment | inert comment | inert comment | inert comment |

**P1-P6 mapping (v0.17 claim correction)**: Python/TS implement full
P1-P6 scanning; comment-form languages (C++/Go/Java/Rust) currently provide
annotation-extraction ONLY — P1-P6 is not mapped to them (no defect
detection). P7-P10 (v0.17 reliability-risk patterns) are language-agnostic
definitions; implementations map them per language.

Implementations MUST follow:
- The declaration site MUST be removable/inert without code modification beyond deleting the dependency (or, for comment form, nothing at all).
- The validation carrier MAY differ per language — what matters is that the claim is executable in finite steps with observable results (First Law).
- `@anchor.test` requires a `source` field (validation carrier reference) in all languages; `@anchor.idk` does not.
- Scanner patterns (P1-P6) are defined language-agnostically; each implementation maps them to its language's syntax (e.g. `except:` in Python ↔ `catch (...)` in C++).

The C++ form was validated against a real header-inline project (CoreSwap, `density.h`, 842 lines): annotations extracted correctly, zero false positives.

**Order-dependent semantic equivalence (v0.7):** three-language equivalence by default verifies *result equivalence* (same input → same output). For **order-dependent semantics** (tie-break, cache-hit order, traversal order, query-sequence dependence), result equivalence is insufficient to prove semantic equivalence.

Restored points (P1 or above) involving ordering/caching/tie-break/traversal MUST:

1. Explicitly annotate the order-dependence in the `@anchor` description (e.g. "tie-break takes the tree-order-first entry")
2. Verify **determinism**: repeated runs with the same input produce stable results
3. Verify **query-sequence alignment**: if the reference implementation's result depends on the call sequence (e.g. Java `ThreadLocal` `previousResultNode` cache, fixed traversal order in `populateBiomes`), the C++ implementation MUST replicate that sequence or prove the result is sequence-independent

Rationale (CoreSwap 8576-24blocks): the biome tie-break — C++ linear `find` with strict `<` picks the first entry (forest), while vanilla `MultiNoiseUtil.SearchTree` tree-order traversal picks badlands (and the Java `previousResultNode` cache makes the tie result depend on the query sequence). Static result-equivalence matching (same point, 6-dimension bit-identical) could not detect this difference; tie semantics and query sequence must be verified explicitly.

---

## 14. Agent Skills: Anchor Skill Manifest (v0.5)

> **Scope (v0.19):** §14 is the Anchor Skill Manifest — HOW agent skills are
> organized — NOT the knowledge sink. Anchorlaw does not accumulate project
> knowledge (that is a host / separate knowledge mechanism's responsibility,
> e.g. a framework's §6 knowledge base). Knowledge-content recording is out of
> scope here; the only knowledge-adjacent field in Anchorlaw is the noise card's
> `discovery`/`curriculum` ([§3](#3-noise-card-json-schema)), and those are
> verification backtracking, not a general knowledge store.
>
> **Trigger for this section:** Anchorlaw's practical efficacy was limited not by
> its rules but by **agent-side attention dilution** — the full protocol (13
> sections) and project instructions were carried in agent context in full,
> consuming attention that belonged to the code itself. Users also need only
> subsets of the protocol (testing only, review only). The protocol knowledge
> layer is therefore restructured into a **skill manifest**: compact,
> single-responsibility playbooks loaded on demand, invoked only when the agent
> reaches the situation they cover.

### 14.1 Definition

An **Agent Skill** (hereafter "skill") is a playbook that guides an AI agent
through **exactly one** protocol action. It is the behavior-layer counterpart of
an anchor: where [§13](#13-protocol-generality-anchor-abstraction-v04) defines
the *declaration site* and *validation carrier* of a claim, a skill defines the
*trigger* and *procedure* of a protocol action.

A skill MUST be defined by exactly these properties:

| Property | Requirement |
|----------|-------------|
| **name** | `anchor.<verb>` — stable identifier, unique across the manifest |
| **layer** | One of L0–L4 (see [14.2](#142-layer-model)) |
| **single responsibility** | The skill MUST cover exactly one protocol action. A skill covering two actions MUST be split. |
| **trigger** | The concrete situation in which an agent SHOULD invoke the skill |
| **inputs** | What the agent needs to start (paths, function names, CLI flags) |
| **outputs** | What the agent produces (anchors added, scan report, noise card, ...) |
| **body** | Step-by-step procedure. MUST reference protocol sections as the single source of truth and MUST NOT copy rule text into the body (copying creates knowledge drift). |
| **execution mode** (v0.6) | `inline` or `subprocess` (default `inline`). `inline`: the skill is loaded and executed in the main session (convergent actions, lightweight knowledge/management). `subprocess`: the skill body is the operating manual for an isolated subprocess — the main session receives only the final answer and artifact references (see [§15.3](#153-skill-execution-coupling)). Selection principle (v0.8): convergent tasks default to `inline`; divergent tasks MAY use `subprocess`. |

### 14.2 Layer Model

Skill layers map onto the [Implementation Compliance Levels (§7)](#7-implementation-compliance-levels) for L0–L3, with an additional maintain layer for the protocol's own repository:

| Layer | Maps to | Skills |
|-------|---------|--------|
| **L0 — Concepts** | protocol foundation (§5, §13) | `anchor.concepts` |
| **L1 — Scanner** | Level 1 (P1–P6) | `anchor.scan`, `anchor.challenge` |
| **L2 — Anchors** | Level 2 (anchor system, incl. §9 degraded verification) | `anchor.write`, `anchor.test`, `anchor.degrade` |
| **L3 — Noise** | Level 3 (noise cards) | `anchor.noise` |
| **L4 — Maintain** | protocol maintenance | `anchor.maintain` |

**Dependency direction:** a skill MAY reference skills in the same or a lower
layer; it MUST NOT reference skills in a higher layer. Sole exception: L0
(`anchor.concepts`) is the semantic index referenced by all layers and MAY
point onward to skills in any layer.

### 14.3 Modularity

- Each skill MUST be independently installable and removable. A user who only
  needs testing installs L0 + `anchor.test`; nothing else is loaded. (This
  extends the Uninstall Guarantee (§2) to the agent side: protocol capability
  MUST be removable without leaving behavioral residue.)
- Uninstalled skills MUST have zero effect on agent context (no index line, no body).
- Each skill's one-line index description SHOULD fit the host platform's index
  budget — the Reasonix reference enforces ≤120 characters per index line.

### 14.4 CLI Binding Contract

> **The CLI is the only operational entry point for agents.**

- Skill bodies MUST instruct the agent to operate through the CLI
  (`anchorlaw ...`, `anchorlaw-scanner ...`), never through internal library imports.
- Rationale: the library API surface (`__init__.py` exports ~27 names across
  anchors/scanner/noise) would dilute agent attention exactly as the full
  protocol text did. The argparse subcommand surface is already modular — one
  subcommand per action — and is the minimal attention footprint.
- Consequence: skill bodies MUST NOT contain `import anchorlaw` guidance.
  Every operational command in a skill body MUST be a CLI subcommand.
- **Sole exception:** `create_noise_card` (noise card creation) is a runtime
  hook with no CLI entry — a noise skill body MAY show this one in-code usage
  (e.g. inside an `except` block where the failure is observed), and MUST keep
  all other operations CLI-only.

### 14.5 Relationship to AI Context Format (§4)

[§4](#4-ai-context-format) exports protocol **state** (anchor health, noise
cards) as data for LLM consumption. Skills are **behavior**: they tell the agent
when and how to perform a protocol action. State and behavior are orthogonal —
a skill body MUST NOT embed state exports, and §4 exports MUST NOT embed procedures.

### 14.7 Reference Integrity (v0.22)

The protocol applies its own interface-drift analysis to its own citations.
A *live reference* — a document, skill body, or host manifest that cites this
protocol or its clauses — MUST be checkable at the **decidable layer only**:

1. **Version** — the cited protocol version is the current baseline (a stale
   version citation is interface drift: the reference is satisfied at the name
   level while its content no longer matches).
2. **Clause existence** — every cited clause number still exists, and still
   means what the citing text implies. A number that now denotes different
   content is the clause-level form of key collision, and is the failure mode
   that repeated amendment produces (a clause amended across several versions
   while the citing text stayed put).
3. **Anchor resolvability** — a cited section anchor resolves.

**Explicitly out of scope.** Semantic compatibility checking ("does this
citing text remain *correct* against the amended clause?") is undecidable and
MUST NOT be attempted mechanically; the paper's own analysis of structural
compatibility reaches the same conclusion for behavior contracts. **Historical
archives are excluded** — archived versions of the protocol and of host
documents are read as history and MUST NOT be rewritten to satisfy the check;
only live references are in scope.

**Ownership.** This check is protocol-maintenance scope (`anchor.maintain`),
NOT a universal host obligation: a host that cites the protocol is expected to
keep its live citations current, but implementing the checker is not a
condition of host compatibility. Rationale: three recorded drift forms
(CoreSwap #156 citation-lost-its-premise, #13 transcription distortion, #90
handover-item drift) plus repeated §15.4 amendment history; the check's
carrier already exists — the §11 audit table registers the verification status
of every universal claim, which is the natural home for "which clause is cited
where, and is it still the same clause".

### 14.6 Skill Catalog (v0.6)

| Skill | Layer | Execution | Single responsibility | Trigger (SHOULD invoke when) | CLI entry |
|-------|-------|-----------|----------------------|------------------------------|-----------|
| `anchor.concepts` | L0 | inline | Anchor semantics quick-reference (test/idk/source/staleness/health) | agent needs anchor semantics before writing or auditing anchors | — (reference only) |
| `anchor.scan` | L1 | subprocess | Static review: run scanner, triage P1–P6 findings by severity | after modifying code, before commit; or on a defensive-pattern report | `anchorlaw-scanner check <dir>` |
| `anchor.challenge` | L1 | inline | Rule challenge workflow (§12) | scanner produced a suspected false positive | file an issue with repro |
| `anchor.write` | L2 | inline | Write `@anchor.test` / `@anchor.idk` annotations with valid source provenance | after implementing or refactoring a public function | — (source edit) |
| `anchor.test` | L2 | inline | Run anchor validation and triage results | after adding anchors; on CI failure | `anchorlaw test [--module M]` |
| `anchor.noise` | L3 | inline | Noise card creation, resolution, search | a runtime failure was observed; or unresolved-card backlog exists | `anchorlaw noise list/search/resolve` |
| `anchor.degrade` | L2 | subprocess | Degraded verification (§9): mode classification, uncompilable registry, retry cap | code cannot be independently compiled (generated code with internal binary deps); `anchorlaw test` reports `uncompilable` | `anchorlaw test` + manual classification |
| `anchor.maintain` | L4 | inline | Protocol maintenance workflow (changelog / maturity / audit / tests / commit) | working inside the Anchorlaw repository itself | — (repo workflow) |

`anchor.maintain` MAY be limited to the protocol's own repository. External
users install L0 plus the L1–L3 subset they need; unused skills have zero
context cost. `subprocess` execution is a SHOULD (run it in an isolated
subprocess when the host supports one); `inline` is always permitted.

---

## 15. Agent Execution Topology (v0.6)

> **Trigger for this section:** skills (v0.5) solved *knowledge* dilution —
> the agent no longer carries the full protocol in context. But *execution*
> dilution remained: heavyweight work (scanning, analysis, verification)
> ran inside the main session, polluting its context with process detail.
> This section defines the **execution isolation contract**: the main session
> decides, subprocesses execute, artifacts persist, and a consistency
> contract keeps the whole pipeline trustworthy. Skills pair with execution:
> a `subprocess` skill is the operating manual loaded *inside* the subprocess.

### 15.1 Definition

| Concept | Role | Isolation property |
|---------|------|-------------------|
| **Main session (orchestrator)** | Decides, dispatches, adjudicates; embodies the **Judge** role (v0.10) | Receives only final answers + artifact references, never the subprocess's working context |
| **Judge** (role of the main session) | Holds the acceptance criteria; drives the pipeline (input contract → spec → plan → integration → delivery); dispatches Scouts/Workers; adjudicates their outputs; grants or denies integration | Main-session context; at key checkpoints (module integration, delivery) MUST delegate independent verification to an isolated judge subprocess — self-review is not review ([§15.4](#154-consistency-contract)) |
| **Scout** (subprocess) | Spec drafting: drafts implementation specs (naming conventions, modularization, framework boundaries) per the confirmed requirements input; requirements discovery is external (a separate requirements protocol), NOT a Scout duty here | Its full working context MUST NOT enter the main session; only the final answer and artifact references return |
| **Worker** (subprocess) | Module implementation: writes code for one module per the approved spec and plan; self-tests; persists artifacts; submits an integration request to the Judge | Same isolation as Scout; working context stays in the subprocess; code lands in the declared module path, verification records land in `.artifacts/` |
| **Artifact** | Persisted, structured output of a subprocess | Written to the artifact store (default `.artifacts/`), addressable via the main index; never kept only in conversation |
| **Consistency contract** | Trust mechanism for subprocess output | Confidence state machine + judge review + acceptance criteria (see [§15.4](#154-consistency-contract)) |

**Judge-driven pipeline (v0.10; v0.11 amended; v0.13 scoped; v0.14 layered)** — within this
protocol's domain — the input contract is already confirmed — programming is
constructive: it converges on pre-defined acceptance criteria. The
constructiveness claim is **scoped to this domain**; it does not assert
universality ([§11](#11-universal-claim-audit-v04) audit entry, registered
after a §12 challenge). In contrast, reverse engineering is exploratory
(survey → discovery → convergence, unbounded verification is its nature) and
lies **outside** this protocol's domain; the two modes are complementary, not
exclusive — exploratory tasks must not be forced into the Judge-driven
pipeline ([§16.1](#161-definition) input-contract confirmation criterion). The workflow is
therefore **Judge-driven**. Requirements discovery is NOT part of this
protocol: it belongs to a separate requirements protocol (Scout-driven,
human-dialogue based), whose output — a confirmed requirements document plus
technical-constraint specification — is this pipeline's **input contract**.
The input contract carries what the customer can confirm as facts (claims,
boundaries, terminology, technical constraints: platform/language, external
dependencies, performance targets, customer-mandated architecture decisions);
it does NOT carry the architecture design (modularization, dependency
direction, interfaces) — that is produced inside this pipeline at stage 1
(Implementation spec) under the Judge's review (v0.14 layering). The
stage-0/stage-1 boundary: whatever the customer mandates and confirms is a
constraint (stage 0); whatever the pipeline decides freely is design (stage
1). Anchorlaw
consumes the external input and never re-discovers requirements. The pipeline
has four stages, each terminating on a "Judge nod" in the normal path;
same-criterion iteration is mechanically capped at 3 by the [§15.4](#154-consistency-contract) C gate:

0. **Input contract** — the confirmed requirements document +
   technical-constraint specification arrive from the external requirements
   protocol (host handover, [§16.1](#161-definition)); the Judge derives the
   acceptance criteria from this input before implementation begins ([§15.4](#154-consistency-contract)
   Acceptance criteria first). No implementation work may start without this
   input. The derived acceptance criteria MUST be persisted as an artifact
   under the artifact store ([§15.2](#152-isolation-semantics), default
   `.artifacts/`, e.g. `acceptance-criteria-<NNN>.md`) so delivery acceptance
   can be checked against them (traceability, consistent with §5.5 source
   artifact).
1. **Implementation spec** — the Judge dispatches Scouts (or Workers) to
   draft the implementation spec: naming conventions, modularization,
   dependency direction, framework boundaries, interfaces. The Judge reviews the spec; only an approved spec
   enters planning.
2. **Implementation plan** — the Judge derives the module breakdown and the
   execution plan from the approved spec.
3. **Parallel implementation** — multiple Workers implement modules in
   parallel per the plan (spec lock-in makes parallelism safe). Each Worker's
   output is submitted back to the Judge: approved → integrated; rejected →
   returned to the Worker with the review opinion until the Judge approves.
4. **Delivery** — when all modules are integrated, the Judge performs the
   final review; delivery happens only after the Judge confirms no issues
   remain. An isolated judge subprocess MUST perform independent acceptance
   before delivery; the human grants `confirmed` ([§15.4](#154-consistency-contract)).

### 15.2 Isolation Semantics

- A subprocess's working context (tool calls, intermediate reasoning, partial
  outputs) MUST NOT enter the main session context.
- A subprocess MUST return its final answer plus references to the artifacts it
  wrote — nothing else.
- A subprocess MUST persist its outputs as artifacts before returning
  (artifacts are the verification-reproducibility carrier — they let a claim
  be re-checked against its data; they are NOT a general-knowledge store,
  which is a host / separate knowledge mechanism's responsibility).
- Artifact paths SHOULD be configurable by the host; the default layout is
  `.artifacts/` (results), `.investigations/` (reasoning trails), and the
  noise-card store (see [§3](#3-noise-card-json-schema)).
- A Scout MUST persist its spec draft as an artifact
  before returning; the Judge integrates it via the three-source cross-check
  ([§15.4](#154-consistency-contract)).
- A Worker MUST persist its self-test record (command + output summary) under
  `.artifacts/` alongside the code it wrote in its declared module path. The
  Judge reviews a module's integration from three sources — the artifact
  snapshot, the working-tree diff, and the verification records — never from
  the Worker's working context alone.

### 15.3 Skill-Execution Coupling

Skills and subprocesses are two halves of one mechanism — **the skill is the
subprocess's operating manual**:

| Execution mode | Behavior | Example |
|----------------|----------|---------|
| `inline` | Skill loaded and executed in the main session. Suitable for convergent actions (writing, verification) and lightweight knowledge/management actions. | `anchor.concepts`, `anchor.challenge`, `anchor.write`, `anchor.test`, `anchor.noise`, `anchor.maintain` |
| `subprocess` | Main session dispatches an isolated subprocess; the subprocess loads the skill body as its operating manual, executes, persists artifacts, and returns only the final answer + artifact references. Suitable for divergent actions (survey, large scans). | `anchor.scan`, `anchor.degrade` |

**Role-skill binding (v0.10)** — the pipeline roles load skills as their
operating manuals ([§14](#14-agent-skills-anchor-skill-manifest-v05)):

| Role | Loads | Purpose |
|------|-------|---------|
| Judge (main session) | `anchor.judge` (role), `anchor.concepts`, `anchor.test`, `anchor.maintain` | judging, semantics, verification, protocol maintenance |
| Scout (subprocess) | `anchor.scout` | spec drafting (requirements discovery is external) |
| Worker (subprocess) | `anchor.worker`, `anchor.write`, `anchor.test` | module implementation, anchoring, self-testing |

**Execution-mode selection principle (v0.10; v0.11 amended)** — convergent
lightweight actions (semantics lookup, single-file anchoring, verification
runs, protocol maintenance) default to `inline` in the main session.
Divergent or heavy work — surveys, large scans, module implementation — runs
as subprocesses: Scouts and Workers execute isolated per
[§15.1](#151-definition) and [§15.2](#152-isolation-semantics). The v0.8
principle ("the main agent writes code itself; no subagents for programming")
is **superseded in v0.10 by the Judge-driven pipeline**: the main session
holds the acceptance criteria and adjudicates, while module code is produced
by parallel Workers under an approved implementation spec — the spec lock-in
is what makes parallelism safe. `subprocess` is no longer "an optimization for
divergent work"; it is the execution mode of the Scout/Worker roles.

The coupling flow (SHOULD):

1. The main session consults the skill index and resolves the skill's execution mode.
2. For `subprocess` skills, the main session dispatches an isolated subprocess
   with the skill's name as the task contract.
3. The subprocess loads the skill body (the operating manual), executes the
   action, and persists artifacts per [§15.2](#152-isolation-semantics).
4. The subprocess returns its final answer + artifact references.
5. The main session (or the host's human) adjudicates per the confidence state
   machine ([§15.4](#154-consistency-contract)).

`subprocess` is a SHOULD (run it isolated when the host supports subprocesses);
`inline` is always permitted.

### 15.4 Consistency Contract

**Confidence state machine** — every artifact carries a confidence status:

| Status | Meaning | Set by |
|--------|---------|--------|
| `draft` | Freshly produced, unverified | producer (default) |
| `candidate` | Reviewed, has supporting evidence | review gate, or auto-promotion in Full mode ([§9.1](#91-three-operating-modes)) |
| `confirmed` | Human-approved as trustworthy | **the host's human user ONLY — AI MUST NOT set `confirmed`** |

- Transitions are one-way: `draft → candidate → confirmed`. No downgrade below
  the evidence held.
- A review gate (Judge) MAY examine artifacts and issue review opinions, but
  MUST NOT change a status directly — the human approves promotion.
- The retry cap from [§9.4](#94-retry-cap-anti-entropy) applies per function.

**Judge review baseline (v0.7)** — the judge MUST cross-check three sources to
prevent stale delivery snapshots:

1. The `.artifacts` delivery snapshot (produced output)
2. git HEAD + working-tree diff (the code as actually applied — a subagent
   delivery may have been modified/merged by the host afterwards)
3. Verification/regression records (regression-type documents under
   `.investigations/`)

When the three disagree (e.g. snapshot older than the working tree), the
working tree is authoritative and the discrepancy MUST be noted.

Rationale (CoreSwap 8576-24blocks): the judge reviewed only the `.artifacts`
snapshot, while the SearchTree `Node::getSquaredDistance` 64-bit fix was
applied by the main session — the judge mis-reported "32-bit unfixed" based on
the stale snapshot.

**Judge trigger points (v0.9; extended v0.10)** — the review gate is not only a closing gate;
it is a mandatory checkpoint at specific decision points, and in v0.10 it is the
driving mechanism of the Judge-driven pipeline ([§15.1](#151-definition)). A judge review:

- MUST precede any human grant of `confirmed`. A human MAY grant `confirmed`
  only after a judge review opinion exists for the artifact; without a judge
  opinion, `candidate` is the highest reachable status.
- MUST precede major redirections. Before a session (or agent) acts on any of
  the following, a judge review of the conclusion being overturned/asserted is
  required:
  1. **Case reopening** — overturning a previously closed/confirmed conclusion
     on new evidence;
  2. **Root-cause determination** — asserting a definitive root cause (e.g. "no
     bug in the implementation", "the framework is responsible");
  3. **Significant scope decisions** — expanding or cutting the scope of a
     verification campaign (e.g. adding/removing a subsystem under test).
- SHOULD accompany stage-conclusion promotion to `candidate`: whenever a
  producer promotes a stage result to `candidate`, a judge review is
  recommended (a missing judge opinion MUST be noted in the artifact).
- (v0.10; v0.11 amended) MUST fire at every pipeline stage boundary — the
  Judge's nod is the stage's terminal action:
  1. **Input contract acceptance** — Judge accepts the external requirements
     document + technical-constraint specification and derives the acceptance criteria
     from it ([§15.1](#151-definition) stage 0); no implementation work may
     start without this nod;
  2. **Spec approval** — Judge approves the implementation spec (stage 1 end);
  3. **Plan approval** — Judge approves the module breakdown (stage 2 end);
  4. **Module integration** — Judge reviews each Worker's module and grants or
     denies integration (stage 3, per module);
  5. **Delivery acceptance** — Judge performs the final review and, with the
     isolated acceptance verdict, authorizes delivery (stage 4).

**Acceptance criteria first (v0.10; v0.11 amended)** — the Judge derives the
acceptance criteria from the input contract (confirmed requirements document
+ technical-constraint specification, [§15.1](#151-definition) stage 0) before
implementation begins: the claims the deliverable MUST satisfy, the
validation carriers that bind them (`@anchor.test` per
[§5](#5-anchor-test-and-idk-decorators)), and the boundary declarations
(`@anchor.idk`) for what is out of scope. Criteria derivation is an Anchorlaw
duty; the requirements themselves are external. Implementation converges on
these criteria; a review opinion is judged against them, never invented during
review. Criteria-first is what makes the termination gates below
self-bounded — the criteria are the boundary, so verification cannot run out
of control.

**Criterion preconditions (v0.22)** — every acceptance criterion carries, in
the criteria artifact ([§15.1](#151-definition) stage 0), the external facts it
depends on. Each precondition states three things:

- `key` — the identity of the observed object (which world / which artifact /
  which gate state / which provenance source),
- `expected` — the value or shape required for the criterion to be meaningful,
- `check` — a mechanically executable confirmation of that fact.

**Satisfaction and lapse.** A criterion is *active* only while its precondition
set holds. When a precondition lapses, the criterion MUST be **suspended** and
every conclusion citing it MUST be marked *premise-expired, pending
re-check* — it MUST NOT continue to be cited as a standing conclusion.

**Status is never auto-changed (hard boundary).** Suspension changes the
criterion's *citable* state, NOT any artifact's confidence status. The one-way
transition rule (`draft → candidate → confirmed`, [§15.4](#154-consistency-contract))
and the confirm hook ([§16.1](#161-definition)) remain absolute: a criterion
precondition lapse MUST NOT downgrade a status, MUST NOT revoke `confirmed`,
and MUST NOT be presented as a human decision. The human decides; the protocol
only stops the expired premise from being silently inherited.

**Trigger classification.** The transition of a precondition set's
satisfaction is classified by *what changed*, not by whether a value moved:
*activating* (unsatisfied → satisfied: the criterion becomes active/executable),
*deactivating* (satisfied → unsatisfied: the criterion is suspended),
*neutral* (otherwise). A value that changes while satisfaction is unchanged is
neutral and MUST NOT be treated as a premise event.

**Scope discipline (anti-fake-gate).** A precondition set MUST be drawn from
facts that (a) have already caused a lapse in practice, or (b) are already
checked mechanically by the collection pipeline — it is NOT required to be
complete. An initial empty set is compliant; what is forbidden is a criterion
that cites external state while declaring no precondition at all.

Rationale (CoreSwap #161 / #156 / M11): the three recorded failures share one
shape — the *observed object* of a criterion lapsed (world identity, a master
switch, a seed) while the mechanical read kept executing and produced a
normal-looking number. #161 is the decisive case: the judge's three-source
cross-check did not catch it either, so post-hoc review is demonstrably
insufficient. The §15.4 C gate counts iterations and cannot see a premise that
quietly expired. Preconditions convert a class of "discovered afterwards" into
"intercepted beforehand", and they attach to a mechanism the pipeline already
runs: the collection script's self-certification gate is already a
`σ ⊨ d` check that voids the round on any missing item — this clause lifts that
check from script-inline into the criteria artifact so a void can point back at
the criterion it invalidated.

**Self-review ≠ review gate (v0.9)** — a producer's own verification and
self-check MUST NOT be presented as the §15.4 review gate. "The main agent
wrote and verified it" is evidence, not review. The review gate MUST be
performed by an independent reviewer — an isolated subprocess (per §15.3) or an
external human — who did not produce the artifact under review. A status of
`confirmed` therefore implies an independent reviewer issued an opinion.
`candidate` has two promotion paths: (a) review-gate promotion — implies an
independent reviewer; (b) automatic promotion in Full mode
([§9.1](#91-three-operating-modes)) — such an artifact MUST note the absence
of independent review, and does not satisfy the stage-conclusion
SHOULD-review recommendation above.

**Plan-time judge placement (v0.9)** — workflow plans (task lists, todo plans)
MUST pre-place judge steps at the trigger points above, at planning time — not
tack them on after the fact. A plan that reaches a trigger point without a
pre-placed judge step MUST stop and add one before proceeding.

**Verification termination gates (v0.9; amended v0.10)** — the convergence gate
(verification → review → commit) MUST terminate on mechanical criteria, not on
the exhaustion of review opinions. (v0.10: in the Judge-driven pipeline the
gates apply per stage, and the terminal state is the Judge's nod —
criteria-first makes the gates self-bounded, see **Acceptance criteria first**
above.) This section exists because a review-driven
loop without termination criteria became the failure mode it was designed to
prevent (Anchorlaw v0.9 practice review: the main agent ran repeated review
rounds on non-blocking opinions, added a self-imposed assertion outside the
approved plan, and consumed 30+ minutes on a single encoding false positive).
(Labels A/B/C/E: the plan-time judge placement section above is the D-tier
guard — producer self-review and in-place standard expansion are covered by A.3
below, so no separate D is needed.)

- **A. Termination criteria (external test set)** — the verification phase
  terminates when all of the following hold:
  1. The external test set passes — the tests defined by the approved plan and
     the repository's existing test suite are green (NOT tests added by the
     producer during verification);
  2. No unresolved blocking-level opinion remains (per B below);
  3. Every remaining opinion has a recorded disposition (adopted / deferred as
     debt / excluded with reason).
  The producer MUST NOT add tests during the verification phase to expand the
  gate. A verification-time discovery that needs a new test or a new rule MUST
  be recorded as debt or returned to the planning phase for explicit approval —
  the deliverable standard may not be expanded in place.
- **B. Review opinion severity tiers** — review/judge opinions fall into
  exactly three tiers; only tier 1 blocks:
  1. **blocking** — only three mechanical criteria: (i) test failure,
     (ii) build/compile failure, (iii) a protocol claim contradicted by the
     implementation. No other opinion may be classified blocking;
  2. **should-fix** — recommended changes; recorded with a disposition, do not
     block commit;
  3. **info** — notes and observations; recorded, may be ignored. An opinion
     that conflicts with locally verifiable evidence (e.g. an encoding false
     positive) is classified info and excluded with the reason recorded;
     excluding a false positive MUST NOT require more than one verification
     round.
- **C. Judge-nod termination with mechanical fallback (v0.10; v0.12; v0.15
  amended)** — the pipeline terminates per stage on the Judge's nod:
  criteria satisfied (external test set green, no unresolved blocking
  opinion, dispositions recorded — A and B above), not on round counting.
  Return-and-fix is normal pipeline iteration: every return carries a review
  opinion the Worker acts on, so each iteration converges on the same
  pre-defined criteria (criteria-first, above).
  **Mechanical fallback (v0.12; the v0.9 round cap, restored and adapted; v0.15 amended)** —
  the iteration count on the SAME acceptance criterion MUST be tracked in
  the workflow plan (task list). After 3 iterations without the criterion
  being met — the review is still reporting unresolved issues — the pipeline
  MUST **halt entirely**: no further iteration is allowed, and the Judge MUST
  NOT continue fixing, re-classifying, or re-reviewing on its own. The Judge
  MUST submit a detailed report of the review situation and the unresolved
  issues to the human, and the **human decides** — the criterion itself may
  be wrong (challenge via
  [§12](#12-rule-challenge-process-v04) or human amendment), the approach may
  be wrong (return to planning), or the human redirects otherwise. The halt
  is unconditional, regardless of whether the Judge perceives progress.
  Rationale: the v0.10 Judge-nod-only form relied on the Judge recognizing
  "persistent failure" — the exact failure mode (repeated rounds without
  realizing) the gates exist to prevent. Criteria-first removes the cause of
  *criteria appearing after the fact*, but not the case of a
  *wrongly-defined criterion* that can never be met; the mechanical count is
  the fallback for that case. v0.15: the escalation hands the decision fully
  to the human — the Judge's own classification at round 4 ("criterion wrong
  vs. approach wrong") is itself a convergence judgment that can keep
  failing; the halt + detailed report removes that residual loop. The
  per-function retry
  cap of [§9.4](#94-retry-cap-anti-entropy) (v0.13: evidence saturation — 3
  consecutive hypothesis rounds without new data-layer evidence) applies in
  Partial/Degraded mode.
- **E. Evidence-conflict channel** — a conflict between a review opinion and
  locally verifiable evidence is resolved via the §12 rule challenge process
  (for rules) or recorded exclusion as tier-3 info (for opinions), never by
  entering the verification loop to re-litigate an excluded finding.

**Process invariants (v0.22)**

- **PI-1 — a halt is terminal.** A halted pipeline (gate C) MUST NOT be
  continued as though its state were valid: its state MUST NOT be inherited as
  the basis of a subsequent round, and the halt MUST terminate with a
  mechanical signal (non-zero exit or an equivalent host-level marker) rather
  than a message alone. The halt MUST resolve to exactly one of the three
  destinations gate C already names (human adjudication / §12 challenge /
  back to planning); leaving it undecided is what allows silent inheritance.
  Rationale: CoreSwap #160 — a gate that only printed let a VOID round's
  contaminated artifacts become the next round's basis, so the halt never
  became a terminated state. The clause is host-neutral on purpose: the
  protocol names the *invalidity of the halted state*, not any host's
  continuation mechanism.
- **PI-2 — unique adjudication endpoint (registered, unverified).** Multiple
  parallel candidates for one criterion (a fan-out's `.bN` set) MUST converge
  on a single adjudication endpoint, and no candidate may be cited as a
  conclusion before that convergence. **Verification status: unverified.** The
  invariant's premise is that the criterion-dependency graph is acyclic; the
  source analysis states acyclicity as an *assumption*, not a deliverable of
  the definition — self-referential criteria violate it. Hosts adopting PI-2
  MUST first perform a cheap enumeration of the active criteria dependency
  graph (≤1 round) and register the result; if cycles exist, the clause MUST be
  amended to "cycles permitted but registered" rather than enforced as a ban.
  This precondition is stated rather than hidden because the protocol requires
  registered premises ([§11](#11-universal-claim-audit-v04)), not assumed ones.

**Key-checkpoint isolated acceptance (v0.10; v0.11 amended)** — the Judge
(main session) adjudicates continuously, but at two checkpoints independent
acceptance is MANDATORY: (1) before a Worker's module is integrated (stage 3),
and (2) before delivery (stage 4), the Judge MUST delegate a review to an
isolated
judge subprocess, which cross-checks the artifact snapshot, the working-tree
diff, and the verification records (Judge review baseline above). This
instantiates "self-review ≠ review gate": the Judge's own nod is the driver,
the isolated subprocess's verdict is the gate.

**Conclusion supersession chain (v0.20)** — a `candidate`-or-higher conclusion
overturned or refined by later evidence MUST be expressed as a **supersession
record**, not by editing or deleting the original text:

- The superseded conclusion is annotated `superseded_by: <new-conclusion-id>`;
  the new conclusion is annotated `supersedes: <old-conclusion-id>` plus a
  one-line overturning reason. The original body is NEVER deleted or rewritten
  (evidence-chain integrity; same auditability spirit as the First Law).
- The chain MUST mechanically answer: "what is the currently valid conclusion
  about X, and what is its history?" — walking `supersedes` links to the chain
  head yields the valid conclusion; the full walk yields the evolution history.
- Relation to [§5.3](#53-staleness-detection): staleness detection (time /
  source decay) is one TRIGGER of supersession; the supersession record is its
  landing action. Relation to the §11 audit: a claim audit walks the chain to
  the head (currently valid conclusion), not an isolated claim.
- Carrier is a host implementation detail ([§15.5](#155-interface-surface-audit-v06)):
  the protocol constrains the supersession SEMANTICS (bidirectional links +
  reason + immutable original), not where records live or who performs them.
- Migration: existing conclusions are lazily linked (new conclusions MUST;
  old ones gain links when next touched).

Rationale (CoreSwap M14/M16): a handover's "mechanism direction (candidate,
unverified)" was treated as an axiom by the next session and drove a wasted
round; the overturning of that direction had no supersession expression — only
a hand-written "closed/voided" marker — so nothing could mechanically answer
which conclusion was currently valid.

### 15.5 Interface-Surface Audit (v0.6)

The protocol's external contracts, classified as **interface definitions**
(language-agnostic, MUST stay stable) vs **implementation details**
(replaceable by any host):

| Contract | Classification | Notes |
|----------|---------------|-------|
| Anchor semantics: `@anchor.test` / `@anchor.idk` (§5) | interface | Declaration site + validation carrier (§13) |
| Source provenance format (§5.5) | interface | `source="<type>:<bin>!<fn>#<id>, ..."` |
| Scanner patterns P1–P6 + severity layering (§6) | interface | Language-agnostic definitions |
| Noise card JSON schema (§3) | interface | Schema is normative; **store path is implementation detail** |
| Stub-based uninstall (§2) | interface | Removal contract |
| CLI subcommand surface (check/test/noise/...) | interface | The operational entry point (§14.4) |
| Skill manifest (§14) | interface | Name/layer/single-responsibility/trigger/inputs/outputs/body/execution mode |
| Execution topology (§15) | interface | Isolation + artifact + consistency contracts |
| Concrete artifact file layout (`.artifacts/index.yaml` etc.) | implementation | Default layout; hosts MAY remap paths |
| Concrete model/effort choices | implementation | Host-specific |

The audit principle: **an interface definition MUST be implementable without
host restructuring; an implementation detail MUST be replaceable without
protocol change.**

### 15.6 Relationship to §4, §13, §14, §16

Four-layer interface surface — two axes from v0.4/v0.5 plus two new in v0.6:

| Axis | Contract | Solves |
|------|----------|--------|
| Claim | anchor abstraction (§13) | declaration site + validation carrier |
| Knowledge | skill manifest (§14) | knowledge loaded on demand (static) |
| Execution | execution topology (§15) | execution isolated on demand (dynamic) |
| Integration | host integration contract (§16) | hosts implement interface points without restructuring |


### 15.7 Self-loop Execution Profile (v1.0)

> **Trigger for this section:** the original execution topology put a human/Judge
> relay at every loop turn, mainly because hosts of that era had no reliable
> continuation, waitable isolated subagents, or background execution. Hosts now
> provide those capabilities, and models can iterate on machine-checkable criteria
> inside one session. This profile moves **iteration** to the executor while the
> **authority structure** stays where it is: criteria are frozen before the loop,
> independent review precedes delivery, and `confirmed` remains human-only.

**Definition.** A *self-loop* is an execution profile inside one already-approved
stage: the executor repeats **action → verification → evidence → verdict** for
the same frozen acceptance criterion until the criterion is satisfied, the loop
makes no progress, the precondition set lapses, or the host-declared budget is
exhausted. It is an execution profile, not a replacement for the four-stage
pipeline ([§15.1](#151-definition)) or for authority grants ([§16.1](#161-definition)).

**Normative boundaries (MUST NOT be weakened by the loop).**

- A self-loop MUST NOT grant `confirmed`; status transitions remain per
  [§15.4](#154-consistency-contract).
- A self-loop MUST NOT modify the frozen acceptance-criteria artifact. The
  criteria digest is recorded at loop start and every iteration MUST carry the
  same digest; changing criteria is an explicit, reviewed amendment event
  outside the loop, not an iteration.
- Self-check inside the loop is evidence, NOT the independent review gate. When
  a criterion is satisfied, the loop MUST go to independent review (isolated
  judge subprocess or external human) before delivery.
- Scope changes, root-cause determinations and criterion amendments MUST leave
  the loop and go to Judge/human adjudication ([§15.4](#154-consistency-contract)).
- Earlier ledger records MUST NOT be overwritten or deleted (append-only; see
  [§9.8](#98-verification-temporality-v022)).

**Loop ledger (MUST persist).** Every self-loop MUST persist an append-only
JSONL ledger per loop run (default store `.artifacts/loops/`). Minimal fields:

| Field | Meaning |
|-------|---------|
| `type` | `start` for the first record, then `iteration` |
| `iteration` | consecutive from 1 |
| `criterion_id` | the frozen criterion this iteration addresses |
| `action` | what changed/executed this round |
| `evidence_ref` | path + command + result summary of the verification carrier |
| `verdict` | `satisfied` / `unsatisfied` / `no-progress` / `blocked` |
| `precondition_state` | `ok` / `expired` — result of the §15.4 precondition `check` |
| `next` | `continue` / `escalate` / `stop` |
| `criteria_sha256` | sha256 of the frozen criteria artifact; MUST equal the start record's |
| `prev` | hash of the previous record line (append-only chain; empty for `start`) |

**Mechanical termination rules (decidable).** A conforming implementation MUST
reject (or halt on) at least these cases:

1. **Satisfied must not continue**: `verdict = satisfied` with `next = continue`
   is invalid — the next action is independent review (`escalate`) or `stop`.
2. **No progress**: two consecutive iterations for the same `criterion_id`
   with the same `verdict` and the same `evidence_ref`, or `verdict =
   no-progress`/`blocked`, MUST NOT have `next = continue`; the loop MUST
   escalate or stop.
3. **Expired precondition**: `precondition_state = expired` suspends the
   criterion ([§15.4](#154-consistency-contract) Criterion preconditions); the
   loop MUST NOT `continue` on that criterion.
4. **Budget**: iteration count exceeding the host-declared budget MUST halt and
   hand back to the Judge/human.
5. **Frozen criteria**: `criteria_sha256` changing between records, or the
   criteria artifact on disk no longer matching the recorded digest, is a
   violation.
6. **Status freedom**: no verdict or ledger field may write a confidence status
   such as `confirmed`.

**Host integration (v1.0, optional).** A host MAY support this profile by
declaring an **autonomy capability**: continuation/goal execution, waitable
isolated subagents, background jobs, and a configurable loop-ledger store. A
host without the capability keeps the Judge-paced profile of §15.1–§15.4.
Supporting the profile MUST NOT be a precondition for protocol compatibility.

**Reference implementation.** `python/anchorlaw/anchorlaw/loop.py` +
`anchorlaw loop start|record|check` implement the ledger validator;
`python/tests/test_loop.py` pins the rules above. Status is **Scoped** (validator
implemented and tested; no host trial yet) until a real ledger is produced by a host trial.


### 15.8 Design-Rationale Audit (v1.0)

> **Trigger for this section:** asking whether a component/class *should exist*
> (necessity) is a design-value judgement with no mechanical oracle, and making
> it a gate invites metric gaming and endless review. What is decidable is a
> different question: **did the implementation stay inside the design rationale
> that was approved at stage 1?** This section defines that audit and the
> disclosure obligation for changes that leave it.

**Definition.** At stage 1 (implementation spec, [§15.1](#151-definition)) the
spec declares, for each component/module it introduces, a **design rationale**
record. Minimal fields:

| Field | Meaning |
|-------|---------|
| `id` | rationale identifier (referenced by deviation records) |
| `responsibility` | what this unit is for (one sentence) |
| `invariants` | conditions that must hold while the unit exists |
| `boundaries` | what it explicitly does NOT do / does not guarantee |
| `interface` | declared public surface (symbols) |
| `dependencies` | allowed dependencies and prohibited directions |
| `scope` | paths/modules this unit owns |
| `rationale` | why this unit exists; alternatives considered (prose) |
| `digest` | sha256 of the frozen rationale artifact at stage-1 approval |

The rationale is architecture design — a stage-1 output reviewed by the Judge
([§15.1](#151-definition), [§15.4](#154-consistency-contract)). Freezing its
digest and re-checking it gives the same mechanism as frozen acceptance
criteria in [§15.7](#157-self-loop-execution-profile-v10).

**Deviation disclosure (MUST).** Any implementation change that exceeds the
declared rationale MUST be surfaced as a **deviation record**, not left to
be noticed in review. A deviation record carries: `rationale_id`, `dimension`
(one of `responsibility`, `interface`, `dependency`, `boundary`, `invariant`,
`scope`), the observed change, its evidence (diff/command/result), and a
disposition (`within-rationale` with reason, `requires-spec-amendment`,
`scope-change`). A change outside the rationale without a deviation record is
`undeclared-design-deviation`.

**Mechanical observations (decidable layer).** Implementations MAY flag
undeclared deviations from: public-surface diff (symbols added/removed),
dependency-graph delta (new imports/packages/cross-boundary edges), touched
paths outside `scope`, and invariant-carrier removal or staleness. These
observations detect *difference from the declaration*; they CANNOT decide
whether a change is semantically within the rationale or whether the design
itself is good. Semantic disposition stays with the Judge/human.

**Local hint signals (INFO, optional, never a gate).** Implementations MAY
report these structural hints for review; they MUST NOT be treated as a failure
verdict or as proof that a unit is unnecessary:

- **pass-through shell** — a component/class/function whose body only forwards
  to another without adding logic, an invariant, a boundary, or a test seam;
- **single-implementation interface** — an interface/abstract boundary with one
  implementation and no declared substitution or extension need;
- **zero-reference abstraction** — a declared component with no consumer in the
  observed scope (cross-repository consumers are outside the observation; the
  rationale's `boundaries` field MUST say so instead of implying absence).

Each hint is a review prompt: the rationale may justify it (planned replacement,
test seam, ownership boundary, compliance boundary), or it may indicate a
candidate for simplification. The protocol does NOT convert a hint into FAIL.

**Deletion / inlining experiment (optional evidence carrier).** A reviewer MAY
try to falsify a unit's rationale on an isolated scratch branch (never on the
working branch): apply the smallest mechanical deletion/inline/merge, keep all
declared behavior, run the relevant acceptance carriers and tests, and record
the command + result in the evidence store. Green tests alone do not prove the
unit is unnecessary (sampling, hidden consumers, future extension), and red
tests do not prove it is necessary (a test may merely pin the current shape);
the experiment yields **evidence for review**, not a verdict. Any change to the
main tree still requires the normal review and rationale-amendment path.

**Authority.** Amending the rationale (changing responsibility, interface,
boundaries, allowed dependencies, or scope) is a stage-1 re-review decision,
never a Worker decision inside implementation. The protocol audits
**disclosure and traceability**, not design quality or component necessity.

**Non-goal.** This section does NOT require proving that a component is
"necessary". A rationale record is a declaration with evidence, not a score,
and MUST NOT be used as a mechanical necessity oracle.

### 15.9 Failure-Impact Assessment (v1.0)

> **Trigger for this section:** a design rationale describes what a component
> does while it works; reviewers also need to know what happens to the project
> when it **does not work** — is a failure contained and loud, or does it turn
> into silent wrong results, cascade, or data loss? This is an optional,
> bounded assessment, not a gate and not proof of overall robustness.

**Definition.** For a declared component (rationale per [§15.8](#158-design-rationale-audit-v10)),
an implementation MAY run a failure-impact assessment in an isolated
environment: inject a fault into the component and observe the effect on the
project. The rationale SHOULD first declare its expected `failure_behavior`:

| Declared field | Meaning |
|----------------|---------|
| `failure_modes` | modes the component can fail in (exceptions, empty/invalid result, timeout, unavailable, corrupted dependency state) |
| `containment` | expected containment boundary (caller / module / component) |
| `observable_signal` | what the caller or operator can observe (error, degraded status, log, metric) |
| `recovery` | expected recovery path (retry, fallback, restart, manual) |
| `unknown` | scenarios not covered (`@anchor.idk`-style boundary) |

**Fault scenarios (pick what applies).**

| Scenario | Injection |
|----------|-----------|
| hard failure | component raises/aborts at entry (or at a declared inner point) |
| invalid result | component returns empty/null/false/zero/sentinel instead of a normal result |
| hang | component blocks past its declared timeout |
| unavailable | component is disabled/replaced by an inert stub/skipped |
| corrupted state | persisted state or dependency response is corrupted/missing |

**Impact classes (recorded as evidence, not a score).**

| Class | Meaning |
|-------|---------|
| `contained-fail-loud` | the error surfaces explicitly to the caller; the rest of the project keeps working correctly |
| `contained-degraded` | an explicit, declared fallback/degraded mode is entered and observable |
| `no-observable-effect` | removing/disabling the component changes no observed behavior (cross-reference [§15.8](#158-design-rationale-audit-v10) hints) |
| `silent-wrong` | the project continues and produces wrong results with no error |
| `cascade` | the failure spreads beyond the component's declared containment boundary |
| `data-loss-corruption` | persisted data is lost or corrupted |

**Rules.**

1. The assessment MUST run in an isolated environment (scratch branch, temp
   directory, sandbox). It MUST NOT write the main worktree and MUST NOT touch
   user data. Evidence (scenario, command, output, impact class) goes to the
   append-only artifact store.
2. Results are **evidence for review**, not proof: tests sample behavior, and
   unexpected failure modes MUST be declared as unknown rather than assumed
   absent.
3. A `silent-wrong`, `cascade` or `data-loss-corruption` result SHOULD be
   captured as a noise card or a regression test/`@anchor.idk` boundary before
   the change is accepted; whether to fail the gate is a host/project decision.
4. Priority is components on critical paths (persistence, data mutation,
   authorisation, orchestration, IPC); the assessment is NOT required for every
   class/function.
5. The experiment itself must be reversible or leave no residue in the main
   tree ([§9.8](#98-verification-temporality-v022)); failed attempts remain
   recorded evidence.

---

## 16. Host Integration Contract (v0.6)

> **Trigger for this section:** every host so far had to
> re-invent integration glue — renamed annotations, remapped artifact stores,
> re-derived mode mappings. Two-way adapter friction violates the protocol's
> purpose (one definition, many implementations) and makes Anchorlaw heavier
> with every host. The fix is an **installable interface surface**: a host
> implements a fixed set of interface points and does NOT restructure its own
> framework.

### 16.1 Definition

A **Host** is any framework, platform, or project that runs Anchorlaw —
an Agent platform, a language toolchain.

A Host MUST implement these interface points to be Anchorlaw-compatible:

| Interface point | What the host provides | Default / form |
|-----------------|------------------------|----------------|
| **Execution point** | Run protocol actions: scan, test, noise management, verification | `anchorlaw` / `anchorlaw-scanner` CLI subcommands (or an equivalent runtime API) |
| **Artifact paths** | Configurable store for artifacts, investigations, noise cards | Default `.artifacts/`, `.investigations/`, noise store |
| **Confirm hook** | A path through which a human grants `confirmed` | Host's review UI / command |
| **Trigger point** | Load skills per the manifest (§14) and dispatch subprocesses per the execution topology (§15) | Host's skill/agent mechanism |
| **Autonomy capability (v1.0, optional)** | Continuation/goal execution, waitable isolated subagents, background jobs, loop-ledger store | Optional; hosts without it keep the Judge-paced profile (§15.7) |

(v0.10; v0.11 amended) The confirm hook is exercised at **one** point inside
Anchorlaw: the **`confirmed` grant** — the human approves a delivery as
trustworthy ([§15.4](#154-consistency-contract)). The requirements-side human
authorization gate moved OUT in v0.11: requirements confirmation happens in
the external requirements protocol, and Anchorlaw receives **already-confirmed**
requirements + technical-constraint specification as its input contract
([§15.1](#151-definition) stage 0) — the host handover IS the human's
authorization to implement. The Judge's nod at any pipeline stage is a
recommendation, never an authorization.

**Input-contract confirmation criterion (v0.13; v0.14 generalized)** — an
input contract counts as *confirmed* only when it is **semantically
converged**: every claim is translatable to a verification assertion, and the
requirements carry no open hypotheses that the implementation depends on
(unresolved unknowns are declared as explicit boundaries, not left to emerge
during implementation). An upstream host that would hand over an unconverged
contract (e.g. acceptance criteria still emerging from discovery) MUST NOT
enter the Judge-driven pipeline until the exploratory portion has converged:
it either (a) completes the discovery first and hands over a confirmed
contract, or (b) calls Anchorlaw only for the determined sub-portions whose
semantics are already stable. Handing an unconverged contract into the
pipeline forces it to behave like an exploration loop — out of domain
([§15.1](#151-definition)) — and collides with the acceptance-criteria-first
rule ([§15.4](#154-consistency-contract)). The criterion is protocol-neutral:
it names no upstream framework — any upstream (a human requirements protocol,
a discovery-driven framework, or the host's own process) must meet it before
handover.

### 16.2 Boundary

- Anchorlaw MUST NOT require a Host to restructure its own framework.
  Compatibility is achieved by implementing the four interface points, not by
  reorganizing the host.
- A Host MUST NOT require Anchorlaw to fork or customize for it. If a protocol
  clause blocks a legitimate host use case, the host SHOULD file a rule
  challenge ([§12](#12-rule-challenge-process-third-law-v04)) or propose a new
  interface point — not fork the protocol.
- Artifact store paths, file formats (YAML/JSON), and model choices are
  implementation details ([§15.5](#155-interface-surface-audit)): a host MAY
  remap them without protocol change.

### 16.3 Integration Checklist

A Host claiming Anchorlaw compatibility MUST satisfy:

1. All protocol actions reachable through the execution point (CLI/API).
2. Artifacts persist and are indexed; paths configurable.
3. `confirmed` is grantable only by a human via the confirm hook.
4. Skills load via the manifest; `subprocess` skills dispatch to isolated subprocesses.
5. Anchor annotations follow §5 semantics (source provenance on `@anchor.test`).
6. Removal is clean per the Uninstall Guarantee (§2) — no behavioral residue.
7. **Host handover validation (v0.20)** — handover documents distinguish
   verified conclusions (judge-reviewed) from mechanism-directions/unverified
   hypotheses, and the latter are labeled with their verification status; the
   inheriting session MUST run one cheap independent verification (≤1 round of
   cost) on any direction-level conclusion it intends to inherit BEFORE using
   it as a reasoning premise.

Rationale (CoreSwap M11/M14): the common root cause of both a wasted round and
a thrice-repeated mistake was an unverified hypothesis crossing a session
boundary and being promoted to an axiom. Handover is part of the host contract
([§16.1](#161-definition)); the existing checklist only covered "what was
handed over", not "which parts of it are axioms vs assumptions".
