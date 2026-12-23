# Anchorlaw — DeepSeek Harness 上的代码验证工具链

**[English](README.md) | [中文](README_zh.md)**

> **"任何声称都必须有可验证的实践锚点。"**
>
> —— 唯物实践论 第一律（实践锚定剃刀）

Anchorlaw 是一套**面向 AI 辅助（vibe）开发的代码验证工具链**，当前以 **DeepSeek Harness（DSH）宿主适配**形态维护：`dsh/` 子树提供 11 个协议技能、4 个模型工具与 `anchorlaw` agent preset——安装一次，每个 DSH 会话都能获得 扫描 / 报告 / 噪声卡 / AI 上下文注入 能力。底层协议（`spec/`、`python/`、`typescript/`）语言无关，是 DSH 工具的执行后端。Reasonix 宿主格式**已归档、不再维护**——见 [Reasonix 版存档](#reasonix-版存档)。

---

## 快速开始（DSH）

```powershell
# 1. 安装一次（宿主级默认）：preset + 用户技能 + 全局工具挂载
pwsh dsh/scripts/install.ps1
# 2. 六项自检：工具链 / 技能 manifest / 自扫 / 安装产物 / 工具 schema / preset 行解析
pwsh dsh/scripts/selfcheck.ps1
# 3. 新开 DSH 会话 → 每个会话都有 4 个 anchorlaw_* 工具 + 11 个 anchor-* 技能
```

按项目使用技能无需安装器：把技能放进 `<项目>/.dsh/skills/`（DSH 原生项目级根，rank 100），任何 preset 都会发现它。DSH 没有项目级插件/preset 机制，所以 `anchorlaw` preset 与 4 个工具只能是宿主级。

> 工具在**新会话**出现（会话 composition 创建时固定）。全局挂载前有工具 schema 校验门禁（2026-08-13 事故门禁）——坏 schema 不可能被装进全局。

## 你能获得什么（DSH）

### 4 个模型工具——全局、每个会话可用

| 工具 | 作用 |
|------|------|
| `anchorlaw_scan` | L1 防御模式扫描器（P1-P6；`lang` 可选 cpp/go/java 注释式提取） |
| `anchorlaw_report` | 健康报告（扫描发现 + 噪声卡积压 + 诊断结论） |
| `anchorlaw_ai_context` | 噪声卡 + 课程导出（LLM 上下文注入） |
| `anchorlaw_status` | 工具链版本 + 已发现 `anchor-*` 技能 |

### 11 个协议技能（`anchor-*`，DSH 格式）

L0-L4 动作技能 + 执行角色（scout/worker/judge），按场景加载；技能正文在 `dsh/skills/`（唯一事实源，协议 §14 是宿主无关的技能规范）。触发索引与工具调用约定见 `dsh/AGENTS.md`。

### anchorlaw agent preset

Judge 驱动四段流水线人格（协议 §15.4）：输入契约 → 实施规范 → 计划 → 并行实施 → 交付。判据先行、3 轮硬停止、`confirmed` **只能由人类授予**；scout/worker/judge 经隔离 subagent 委派。

---

## 协议核心（语言无关后端）

协议本体在仓库根、宿主中立——DSH 工具驱动它的 CLI：

| 组件 | 位置 | 状态 |
|------|------|------|
| **协议正文** | `spec/protocol-v1.0.md` | 语言无关代码验证协议（当前版） |
| **Python** | `python/anchorlaw-scanner` + `python/anchorlaw` | 扫描器（已验证）+ 锚点/噪声/CLI（实验性）——DSH 工具后端 |
| **TypeScript** | `typescript/anchorlaw-scanner` | TS/JS 扫描器（开发中） |

### 各组件成熟度

| 组件 | Python | TypeScript | 成熟度 |
|-----------|--------|-----------|--------|
| **扫描器** | ✅ [anchorlaw-scanner](python/anchorlaw-scanner/) | ✅ [anchorlaw-scanner](typescript/anchorlaw-scanner/) | **已验证** — 在真实项目上测试通过 |
| **锚点系统** | ✅ [anchorlaw](python/anchorlaw/) | — | **实验性** — API 稳定，缺乏实践效能数据 |
| **Source Provenance (v0.3/v0.7)** | ✅ `source` 参数 + probe 类型（v0.7） | — | **SCOPED** — Python 已实现；1 个项目（CoreSwap）产出过带 source 的 anchor |
| **噪声卡** | ✅ [anchorlaw](python/anchorlaw/) | — | **未验证** — schema 已定义，无项目积累 |
| **AI 上下文注入** | ✅ [anchorlaw](python/anchorlaw/) | — | **猜想** — 格式已定义，未做 A/B 对照实验 |
| **降级验证 (v0.3)** | — | — | **猜想** — 三种模式已定义，无参考宿主之外的项目走过 |

> **诚实声明**：标记为"实验性""未验证""猜想"的组件是工作假设。它们的价值尚未通过实践检验。邀请你帮助我们检验这些假设——而非因为我们声称它们有效。

### 更新日志

> **版本号约定**：`X.Y` 是**协议规范版本**——`spec/` 下一版一文件、只有正文实质改动才变；第三位 `Z` 是 **FIX 发布版**——只发实现或宿主适配的修复，**绝不新建规范文件**。所以 `0.26.1` 是叠在 `0.26` 上的修复，而协议升级是 `0.26` → `0.27`。

> **v1.0.1（2026-12-23）：** FIX 发布——检查 DSH `0.4.0-alpha.1`（`~/work/deepseek-harness`，HEAD `e018ed8b99`），并把 `engines.dsh` 放宽到 `>=0.2.0 <0.5.0`。`0.4.0-alpha.1` 本身已匹配旧区间（预发布参与区间判断，`evaluatePluginCompatibility()` 返回 `undefined`），但 `0.4.0` 正式版会被旧上限挡住，现在覆盖 0.4.x。0.4.0-alpha.1 的 11 份升级指南已逐条核对：agent-carrier / subagent-parent-options（本插件和 preset 都未使用这些导出）、cordis service-key 冒号与 event-options（本插件只声明 `['tools','subprocess']`，无关联服务、无 `ctx.on`）、job-registry-detach（未继承 JobRegistry）、workspace-environment / identity / client-environments、auxiliary-models、pi-ai-1-11 模型目录、new-file-preview-removal——均不涉及本 bundle。对新 checkout 复核契约：29 条 preset 引用可解析（1 条上游打包缺口 WARN：`dsh-tool-document` 在 checkout 已构建但未安装，与 0.3 相同）、提示词变量仍只有 `model`/`provider`、`ctx.tools.register()` 未变、subagent 配置键（`provider`/`toolName`/`modelSelection`/`modelDiscovery`/`agentPreset`/`allowedAgentPresets`/`maxDepth`）未变、技能视图选项（`cwd`/`scope`）与 `customSkillDirs` 未变、`subprocess.resolveExecutable` 未变、CLI 仍拒绝 `desktop`、`dsh.profile.bundles` 机制未变。anchorlaw preset 的共享行已对齐 0.4 标准配置：`tool-subagent-control` `interrupt: false`、`tool-subagent` `modelSelection: true`/`modelDiscovery: true`、`tool-web` `fetch: true`。142 测试，八段自检全绿。
>
> **v1.0.0（2026-12-17）：** 结构性发布——协议 `v1.0`。① 自循环执行档（§15.7）：冻结验收判据、append-only 循环账本、机械终止规则（satisfied→独立审查、no-progress→升级、前提过期挂起、预算到顶停止）；权威结构不变（`confirmed` 人类授予、独立审查、3 轮硬停止）。参考实现 `anchorlaw loop start|record|check`（`python/anchorlaw/anchorlaw/loop.py`）+ 18 个测试（`python/tests/test_loop.py`）；合成 CLI 试点见 `docs/assessments/2026-12-17-self-loop-pilot.md`。② 设计理由审计（§15.8）：stage-1 声明设计理由并冻结摘要、越界必须登记 deviation、INFO 级局部提示（纯转发空壳/单实现接口/零引用抽象）、可选删除/内联实验；组件“必要性”明确列为非目标。③ 失效影响评估（§15.9）：声明 `failure_behavior`、五类故障注入、六类影响，只在隔离环境做。④ 注意力预算纪律：根与 dsh 的 AGENTS.md 裁剪为索引，anchor-judge 拆分（SKILL.md 8KB→2.3KB + references），persona 2KB→约 0.7KB，协议指针同步到 `spec/protocol-v1.0.md`。新条款在 §8/§11 标 Scoped/Conjecture。142 测试，八段自检全绿。
>
> **v0.28.8（2026-12-17）：** FIX 发布——回归门禁有了生命周期，积压从 48 条清到 36 条。结构性守卫此前只进不出：48 条里有 12 条已被行为测试或 preset 行门禁覆盖（`workflow-ptc`/`tool-workflow`/`tool-ralph` 的包解析不到本身就是行门禁的 FAIL；可选依赖分流、跳过生成目录、共享迭代器、staleness fail-closed、`NO_SCAN`、注释掩码、`LANG_EXTENSIONS`、Rust 注册、相对隐藏过滤都有 Python 测试），已删除。其余每条守卫在 `GUARD_ADDED` 里登记首次加入日期，由门禁强制校验：缺登记失败、重复 id 失败、登记残留失败；加入满 180 天后以 `GUARD-EXPIRED` 失败——复核者要么删掉它（缺陷已由行为测试/门禁覆盖），要么用新的 `added` 日期重新论证加入（一次显式复核，不是默默续期）。距到期 14 天内的守卫会列 `REVIEW SOON`。`ANCHORLAW_GUARD_TODAY` 可覆写"今天"以便测试过期路径（设为 2027-12-01 时门禁报 35 条过期并 exit 1）。36 条守卫 + 1 条版本一致性检查；124 测试。
>
> **v0.28.7（2026-12-17）：** FIX 发布——DSH `0.3.0-rc.4` 移除了 workflow 与 Ralph 工具。上游提交 `cfe24186a1` 删掉了 `@deepseek-ai/dsh-workflow-ptc`、`@deepseek-ai/dsh-tool-workflow`、`@deepseek-ai/dsh-tool-ralph`、实验性 Ralph bundle 与 `workflowEngine` 服务；升级指南（`v0.3.0-rc.3/workflow-ralph-removal`）要求从自定义 preset 列表删除这些行、其覆盖配置以及仅为它们存在的 `workflowEngine` isolation。**加 `disabled: true` 不是修复**：行门禁仍会对解析不到的包名报错（这是对的），所以手工禁用后自检依然是红的。本 preset 现已删除三条死行、去掉 `delegation` group 包裹及其 `isolate.workflowEngine`，并在与 `preset-standard` 相同的位置补上新增的 `progress-updates` 行（`@deepseek-ai/dsh-progress-updates`，负责 behavior-progress-updates 提示词段）。行数 28 vs 标准 27：−plugin-manager/−plugin-market，+anchorlaw-tools，+两条 disabled 外部 provider 行。提示词变量仍只有 `model`/`provider`；`ctx.tools.register()` 与 `tool-subagent` 配置键未变。新增 5 条守卫锁定回归（3 条死引用不得复现、`workflowEngine` 不得复现、`progress-updates` 必须在场）。124 测试、29 条引用全部可解析。
>
> **v0.28.6（2026-12-14）：** FIX 发布——检查 DSH `0.3.0-rc.2`，并修掉插件选错解释器的问题。rc.2 **无需适配**：`engines.dsh` 的 `>=0.2.0 <0.4.0` 仍匹配；八段门禁全绿（31 条 preset 引用、0 不可解析、1 个提示词变量、43 条回归守卫）；rc.2 的四份升级指南（`agent-testing-register`、`cua-native-cleanup`、`pi-ai-1-10-model-catalog`、`pi-image-dimensions`）分别涉及测试辅助、实验性 CUA 构建产物、模型目录与图片尺寸上限——本 bundle 均未使用；base patch 的改动只是注释；`ctx.tools.register()` 与 subagent 关键键未变。**审查暴露出来的是我们自己的工具链问题**：`anchorlaw_status` 报 `ModuleNotFoundError: anchorlaw_scanner`，原因是插件只看解释器**存在**就选第一个 `python` 并缓存，而仓库可用的解释器是 `.venv/bin/python`（自检脚本已通过 `pick_python()` 优先它）。现在按工作区解析，先试工作区 `.venv`，并且必须用真实 `import anchorlaw_scanner, anchorlaw` 探针通过才接受；所有候选的失败原因聚合进报错。新增 2 条回归守卫钉住探针与 venv 候选。124 测试。
>
> **v0.28.5（2026-12-13）：** FIX 发布——检查 DSH `0.3.0-rc.1`，并修掉它暴露出来的假绿。rc.1 本身**无需适配**：`>=0.2.0 <0.4.0` 仍匹配、八段门禁全绿（31 条 preset 引用、0 不可解析）、`evaluatePluginCompatibility()` 返回 `undefined`、出厂 `preset-standard` 仍是同样 24 行（故本 preset 的 23 行仍对齐）、本 bundle 依赖的契约全部在场（`ctx.tools.register`、`anchorInsertedPluginNames`、CLI 拒 `desktop`、`maxDepth`/`agentPreset`/`allowedAgentPresets`、两个 `tool-registry-*` 包）。0.3 唯一新增的指南讲的是 `client-ui-rewind-removed`，而本仓库从未引用 `rewind`；真启动时唯一未激活项仍是上游的 `permission-presets`。**rc.1 真正暴露的是我们自己的自检在骗自己**：第 3 段跑的是 `anchorlaw_scanner check`，它的 CLI 仍用 `len(results)` 算"扫了几个文件"——那是**产生了 finding** 的文件数。于是干净项目会打印 `across 0 files`，本仓库自扫打印的正是这一行，读起来像"空跑"而不是"干净"。`anchorlaw` 那个 CLI 在 0.27.2 已修，scanner 包漏了。现在两者都经共享的 `iter_python_files` 计数，不可能再各说各话。它的 `report` 还会在"没有任何可解析文件"时打印 `[PASS] Code healthy`，现改为 `[NO SCAN]`，且 PASS 行会写明实际解析了几个文件。新增 5 个测试钉住，含"两个 CLI 必须给出同一个数"。124 测试。
>
> **v0.28.4（2026-12-12）：** FIX 发布——记录宿主已提供 `@deepseek-ai/dsh-tool-document`，以及它的代价与边界。v0.28.3 条目说该包"已构建但未安装"；宿主随后在 `apps/cli` 里把它声明为 `workspace:*` 并接上了链接，因此 `tool-document` 行现已生效、WARN 消失（31 条引用、0 不可解析）。对这次链接做过副作用检查，**未发现任何问题**：先前从 app 侧解析不到的四个包（`dsh-attachment`、`dsh-error`、`dsh-fs`、`dsh-office-kit`）现在解析到的 realpath 与所有其它消费者**完全一致**，不产生重复类身份；`@deepseek-ai/cordis` 与 `@deepseek-ai/dsh-tools` 仍是**同一份**实例，不会出现第二个 context 或工具注册表；`evaluatePluginCompatibility()` 返回 `undefined`；该行的 Config 空值校验通过，并暴露了它真正的门禁——`activationSkills: ["office"]`，即 document 工具**只在 `office` 技能激活时**才对模型可见（该技能的行与包都在）。组合树里三处 `id: tool-document` 分属三个不同 preset，各自独立作用域，不构成重复 id 冲突。门禁对缺少该包的安装仍保留 WARN，行只会退化为惰性，不会破坏 preset。
>
> **v0.28.3（2026-12-12）：** FIX 发布——anchorlaw preset 补上四行它从来没有的行。在真实 0.3 安装上对照出厂 `preset-standard` 发现本 preset 是严格子集：`time-context`、`tool-schedule`、`tool-cordis`、`tool-document` 缺失，而 `git log -S` 找不到任何添加或删除过它们的提交，文档里也没有任何解释——说明是建 preset 时**漏抄**，不是有意为之。四行现已按标准 preset 的相对位置挂上（23 行 vs 标准 24 行）。仍然**有意不挂**并写进 `dsh/AGENTS.md` 的是 `tool-plugin-manager` 与 `tool-plugin-market`（宿主运维与市场能力，后者还会引入外部来源；Judge 流水线都用不到）。一处如实说明：`@deepseek-ai/dsh-tool-document` 在 checkout 里已构建（`packages/document/tool-document`），但不是 `apps/cli` 的依赖，因此在本安装里**无法解析**——而出厂 `preset-standard` 也带着同一条死行。行门禁现在区分这两种情况：**包在 checkout 里存在但从未安装 = 上游打包缺口 → WARN，行保持惰性**；**真正的改名/移除仍 fail-closed**。双向取证：`dsh-tool-document` 报 WARN，人为把 `dsh-time-context` 改成不存在的名字仍报 BAD。另外这次是**真启动 0.3**（不只是静态解析）：本 bundle 的条目零告警激活，`headless` 里唯一未激活的是上游的 `permission-presets`——用不含本 bundle 的出厂模板启动得到完全相同的告警，故与本次改动无关。守卫 38 → 41；119 测试；31 条 preset 引用全部解析。
>
> **v0.28.2（2026-12-12）：** FIX 发布——接受 DSH 0.3。对着 `0.3.0-alpha.1` 检查后只有**一个硬阻塞**：`engines.dsh` 原为 `^0.2.0`，**不匹配** `0.3.0-alpha.1`，0.3 会直接跳过本 bundle。用 0.3 自己的 `evaluatePluginCompatibility()` 取证：返回 `requirements: {"engines.dsh": "^0.2.0"}`、`exempted: false`；放宽为 `>=0.2.0 <0.4.0` 后同一调用返回 `undefined`。其余契约实测未变——27 条 preset 行经 0.3 的 `parseEntryYaml` 全部可解析、注册的提示词变量仍只有 `model`/`provider`、`agent-preset` 的 Config 仍是 `id/name/description/order/plugins`、`anchorInsertedPluginNames` 仍在、CLI 仍拒绝 `desktop` profile、`tool-subagent` 保留 `maxDepth`/`agentPreset`/`allowedAgentPresets`（仅 `modelSelectionSettings` → `modelSelection`，本 preset 从未设置过）、工具注册重构后 `ctx.tools.register()` 仍在、`subprocess`/`fs`/`sandbox-policy` 服务都在。**记录但无需动作**：cwd 那一行搬进了 `dsh-base` 挂载的 `@deepseek-ai/dsh-working-directory-context`（本 preset 从未挂载它，persona 自 0.24 起也不再写 `{{cwd}}`）；`tool-executor-*` 改名 `tool-registry-*`（本仓库从未引用）；新增的 `upstream-skills` 基础行只在组合禁用 `skill` 时告警（本 preset 未禁用）。**两条限制如实说明**：尚无 `upgrade-guide/v0.3*` 目录（最新是 `v0.2.3-alpha.4`），0.3 专有的移除项可能仍未成文；本机也没有完成初始化的 0.3 profile，因此"在 0.3 上真正启动并挂载本 preset"仍未验证。门禁对 `0.3.0-alpha.1` 与已安装的 `0.2.3-alpha.4` 均通过；119 测试。
>
> **v0.28.1（2026-12-08）：** FIX 发布——扫描器曾把**位于点目录下的整个项目**跳过。`scan_directory` 与 `_cpp_scan_dir` 拿**绝对路径**判断隐藏段，于是任何路径里含点目录的项目（例如 `TMPDIR=/home/x/.openclaw/tmp`）都返回零结果、而且不报任何异常——正是这个仓库反复追的那类静默假绿。现在过滤相对扫描根，并且把文件名也算进去：`.hidden.py` 与 `.hidden/` 仍然跳过，但点**祖先**目录不再遮蔽整棵树。发现方式是工作区搬家：临时目录本身移到了 `.openclaw` 下，五个测试仅仅因为"在哪跑"就红了。同时修：`scan_directory` 的外层处理器把**工具自身的扫描失败**记成 `swallowed-exception`（ERROR），用工具的错误虚增 ERR 计数；按 §6.3 改为 `parse-error`（INFO），与 v0.17 处理 SyntaxError 的先例一致。验证：119 测试（其中 2 例锁定点祖先场景）、自扫 ERR=0、八段自检绿、回归守卫 38 条。
>
> **v0.28.0（2026-12-05）：** 扫描器诚实性整改——参考实现对着自己的源码报出来的四个缺陷。① **staleness 改为 fail-closed**（§5.3）：读不出年龄的 `@i_dont_know`（没有 `created_at`，或值解析不了）现在算**过期**而不是新鲜。这条款是为了让不确定性升级；把"缺数据"当成"刚声明"会让一条已经腐烂的边界一直报 `healthy`。② **可选依赖守卫不算吞异常**（§6.3，§12 挑战成立）：`try: import x` + `except ImportError: pass` 上报为 `optional-import-guard`（INFO）。豁免故意写得窄——只认 ImportError 家族、被保护的块必须以 import 开头、体必须恰好是 `pass`；吞别的东西的 `pass` 仍是 ERROR 级 P1。③ **扫描范围排除生成目录**（`build`、`dist`、`__pycache__`、`node_modules`、`.venv`、`venv`、`.git`）：`build/lib` 里的陈旧副本曾把自扫 ERR 从 4 处放大成 6 处；报告里的"扫了 N 个文件"现在与真正解析的集合同源，不会再漂移。④ 参考实现里剩下的两处吞异常改为**报告它丢了什么**（`_load_anchors_from_project`、`_collect_record_store`），因为这两处都会静默改变下游结论。参考实现对自身源码的自扫现在是 **ERR=0**（原为 6，其中 2 条是陈旧副本）。验证：117 测试（新增 5 例锁定窄豁免 + 2 例锁定 fail-closed staleness）、已知回归门禁 37 条。
>
> **v0.27.3（2026-12-05）：** FIX 发布——让 POSIX 门禁自己找到解释器。PEP 668 托管的机器（Debian/Ubuntu/Deepin）上系统 Python 拒绝 `pip install`，此前的变通是手工导出 `PYTHONPATH`；忘了导，第 1–3 段就会因为**错误的原因**变红。两个 POSIX 脚本现在都调用 `pick_python()`：优先用 `$REPO/.venv/bin/python`（前提是它**真的能**导入 `anchorlaw` 与 `anchorlaw_scanner`），否则回退 `python3`/`python`——这样"确实没装"仍然如实报 FAIL，而不是躲在坏 venv 后面。宿主已装 `python3-venv`，标准引导流程固化为 `python3 -m venv .venv && .venv/bin/python -m pip install -e python/anchorlaw-scanner -e python/anchorlaw pytest`，之后 `bash dsh/scripts/selfcheck.sh` **不需要任何环境变量**即为绿（本机实测：八段、110 测试）。
>
> **v0.27.2（2026-12-05）：** FIX 发布——门禁链与安装器的 POSIX 孪生，外加修掉上一版引入的一个假阴性。主力宿主迁到 Linux，那里**没有 `pwsh`**：`selfcheck.ps1` 与 `install.ps1` 是唯一实现，于是整条 self-verification 链路和安装器一起死掉（连 Python 包都装不上）。① `dsh/scripts/selfcheck.sh` 以**调度器**形式重做八段：执法者仍是 `tests/*.mjs` 与 `tests/*.py`，契约照旧 fail-closed（门禁 exit 2 按 FAIL）、同名 `DSH_SKIP_PRESET_AUDIT` / `DSH_SKIP_PROMPT_VAR_AUDIT`、退出码 0/1/2、`--only N,N` 单段复跑、`DSH_REQUIRE_USER_SKILLS=1` 把技能缺失从 WARN 升为 FAIL。布局判据是 `DSH_INSTALL_DIR` 里有没有 `app.asar`，**绝不**用 `DSH_NODE_EXECUTABLE` 是否存在来判断——源码会话也会导出它，据此判必然把 checkout 误判成 Desktop。② `dsh/scripts/install.sh` 与 ps1 六步同构（schema 门禁 → bundle 校验 → preset 行门禁不过就拒绝安装 → 技能 → 逐 profile 选中与全局挂载 → 汇总），所有 JSON/YAML 手术委托 `dsh_install_helper.py`，shell 引号碰不到清单内容；身份清单无 BOM、补丁往返前先 stash `!!js`、`dsh` CLI 缺失或 `desktop` 时改为直接写 bundle 三件套 + 符号链接。③ 两个 JS 门禁不再把 `D:\git\deepseek-harness` 当默认值，改为从 `DSH_INSTALL_DIR`、`~/apps/dsh-src`、`~/git/deepseek-harness` 与兄弟目录探测，并覆盖 POSIX 安装路径。④ `.gitattributes` 扩到 `*.py`/`*.mjs`/`*.js`/`*.json`/`*.md` 钉 LF、`*.ps1` 钉 CRLF——工作区里已经有三份文件被整份改成 CRLF 且零真实内容差异。⑤ **修掉 v0.26.2 的 bug**：`[NO SCAN]` 会在"文件都干净"的项目上误报，因为计数来自 `scan_directory` 的结果，而那里只保留"产生了 finding"的文件；现在独立统计实际解析的文件数，`report` 与 `check` 都报真实扫描数。Linux 实测：八段全绿、110 测试通过、`install.sh` 把 11 个技能写进 `~/.dsh/skills` 并挂载两个 profile，另用注入测试证明新 POSIX 守卫在有人把 `pwsh` 接回去时会红。
>
> **v0.27.1 (2026-11-28):** FIX 发布——把这一轮的修复变成门禁。0.24–0.27 期间修掉了 14 个缺陷，但阻止它们复发的唯一机制是"有人记得"。现在 `dsh/tests/audit_known_regressions.mjs` 逐条做**结构级**再断言：错误写法必须仍然不存在（persona 模板里的 `{{cwd}}`、子代理行上的 `backgroundMode`、已被移除的 `list-agents` 子路径），正确守卫必须仍然存在（`inject` 声明 `subprocess`、`python`→`python3` 回退、无 BOM 写身份清单、`!!js` stash、stderr 容错的 schema 门禁、`.gitattributes` 的 LF、`NO_SCAN`、注释掩码、`LANG_EXTENSIONS`、Rust 扩展名），并校验**协议 X.Y 必须等于发布版本 X.Y**。每条都带着它来自的那次事故，清理注释的人删不掉理由。接为自检**第 8 项**（七项→八项），并用注入式负向测试自证：把 `backgroundMode` 加回去，门禁立刻变红并引用 2026-10-17 那次事故；移除后恢复绿。只靠结构断言的地方补了行为判据：`python/tests/test_report_verdict.py` 断言"没有 Python 文件的仓库报 `[NO SCAN]`、绝不报 `[PASS] Code healthy`"，以及真实项目仍报 `across N files`。
>
> **v0.27.0 (2026-11-28):** Rust 注册为注释式语言。`// @anchor.test(…)` / `// @anchor.idk(…)` 与 C++/Go/Java 同一声明位置，验证载体为 probe 二进制、合成 golden 用例或参考实现对拍，`--lang rust` 取 `.rs` 文件。v0.16 的"不支持"决定被**修正而非删除**（留在版本历史里，加 `SUPERSEDED IN PART` 标记）：其理由"锚点层会重复原生保证"对算术与所有权类成立——一次 Rust debug 溢出 panic 就当了免费审计器，定位出 Java→Rust long 算术移植里三处 `wrapping_*`；但对编译器看不见的静默语义类不成立：布尔字段经数值访问器读出恒 `false`、负值哨兵被无符号 parse 钳为 `0`、内联 configured-feature 对象按字符串 id 解析成空 id、把含端的 `for (l = top; l >= bottom; l -= step)` 改写成半开 `..` 使每个样本偏移 1、位打包的 `id == 0` 被当成"整字为零"。同一次移植里的五处这类缺陷**全部由参考对拍或合成 golden 用例定位，没有一处是编译器发现的**；第六例则是未验证的命名被跨 session 当公理继承，导致整条五环机制链作废。注册范围仍只有 annotation-extraction——P1-P6 依然不映射到注释式语言，proc-macros 计划维持放弃。`--lang` 现在按语言取自己的扩展名，而不再是"只要不是 python 就全扫"。
>
> **v0.26.2 (2026-11-25):** FIX 发布——停止对"没看过的东西"报绿。① `report` 对**一个文件都没解析**的项目仍打印 `[PASS] Code healthy — all public functions anchored`：防御模式扫描器只读 `*.py`，所以一个有 14 个 `.rs` 的 Rust/Tauri 目录产出了 `0 findings` 外加健康结论。现在打印 `[Scanner] N findings (across M files)`，当 M 为 0 时打印 `[NO SCAN] no scannable files — the scanner parses .py only` 与 `(not a health verdict: nothing was analyzed)`。② 注释式 anchor 提取原先在整行任意位置匹配，导致 `line.contains("@anchor.test(")` 这类字符串字面量与后文另一个引号配对，捏造出描述为 `) || line.contains(` 的锚点；现在要求匹配**起于注释内且不在字符串字面量内**（逐行跟踪引号与转义、`//`、`/* */`，块注释状态跨行传递），文档注释里的引号示例也一并排除。③ anchorlaw persona 仍写 `spec/protocol-v0.23` 而规范已是 v0.26——已更正。④ 工具插件在激活后仍缺 `subprocess` 服务时改为打印告警而不是静默返回；可选服务（`skills`/`fs`/`sandboxPolicy`）改为**调用期**解析，不再在 `apply()` 里一次性捕获，晚发布的服务因此不会永久降级。
>
> **v0.26.1 (2026-11-17):** FIX 发布——安装器与插件健壮性，协议正文未改。落地了两个已关闭外部 PR 的实质内容：插件 `inject` 补上 `subprocess`（缺该服务时 `apply()` 直接 return，而 cordis 不保证服务就绪顺序，4 个工具可能静默不注册）；解释器查找回退到 `python3`；生成的身份清单改为无 BOM 写入（PowerShell 5.1 的 `Set-Content -Encoding UTF8` 会写 BOM，DSH 用裸 `JSON.parse` 读它，导致每个请求报 REQUEST_EXTENSION）；补丁合并先 stash 再恢复 `!!js` 表达式，而不是直接失败；schema 门禁不再因 Node 向 stderr 写警告而中止安装；`Join-Path` 参数改用正斜杠，避免 Linux/macOS 的 pwsh 把它们当字面名；`.gitattributes` 固定 `*.sh` 为 LF；两个 fail-closed 门禁优先用 harness 的 `parseEntryYaml`、缺失时回退 `entryListSchema`，从而同时适配已安装的 0.2.2-rc.2 与更新的 checkout。那句"DSH 只读一层补丁"的注释已更正：它先读 per-profile 层、再读 home 级层，后者优先级更高。安装后的插件身份版本改为跟随本 bundle 的发布版本，而不再取最新规范文件，因此 FIX 位能落到 profile。
>
> **v0.26 (2026-11-13):** 支持 DSH Desktop——DSH 适配层现在**同时维护两种宿主形态**，而不是用一个换掉另一个。① `install.ps1` 一条命令装进所有 profile；Electron 独占的 `desktop` profile 直接写入（link 依赖 + `dsh.profile.bundles` 条目 + `node_modules` 链接），因为 CLI 按名字拒绝它，这样 `web` 与 `desktop` 由同一条命令保持一致。② 两个 fail-closed 门禁与自检都会探测 harness 布局：源码 checkout 继续用 `node`，asar 安装则用 `ELECTRON_RUN_AS_NODE=1 "<app>.exe"` 跑**同一批脚本**——普通 Node 的 `fs` 读不到 `app.asar`，否则在只装了 Desktop 的机器上两个门禁都会自报无法运行。行门禁改为从 `node_modules/@deepseek-ai/*` 解析包，提示词变量门禁改为扫其编译产物 `lib/`。当天在**两种布局**下均验证：27 条 preset 行 0 不可解析；注册变量仍只有 `model`、`provider`；基线 102 测试通过；两个 profile 都选中 bundle、带全局工具行、11 个用户级技能完好；`web` 启动零告警。协议核心不变——本次属 §16 宿主适配范围。
>
> **v0.25 (2026-10-24):** DSH 0.2.1 宿主适配收尾——① 上游移除了 `@deepseek-ai/dsh-tool-subagent-control` 的 `./list-agents` 子路径导出（它把共享控制工具合并进了包主入口），我们 preset 里的 `tool-subagent-list-agents` 行因此解析不到任何东西（`ERR_PACKAGE_PATH_NOT_EXPORTED`）。该行已删除；`list_agents` 工具仍由 `tool-subagent-control` 那行提供，与上游自己的 preset 一致。fail-closed 行门禁在**维护期**就抓住了它，而不是等会话挂载时才炸——这正是它存在的理由。② DSH bundle 现在声明 `engines.dsh`（`^0.2.0`）：运行时优先采用自声明的 `engines.dsh` 而非 `peerDependencies`，因此不兼容的 harness 会 fail-closed 明确拒绝，而不是在错误的宿主 API 上静默加载本 bundle——这正是 0.1.7 与 0.2.x 两次事故的共同失效形态。（`^0.2.1` 不可用：`0.2.1-rc.N` 预发布版排序在正式版之前，匹配不上。）协议核心不变——本次属 §16 宿主适配范围。
>
> **v0.24 (2026-10-17):** DSH 0.2.x 宿主适配收尾——两处陈旧宿主配置，且既有门禁都报绿。① 上游 DSH 0.2.x 删除了 `cwd` 提示词变量，而 persona 模板在**组装期严格解析**，于是 `anchorlaw` preset 每次请求都失败：`unknown prompt variable "{{cwd}}" in section "deployment:persona-prefix"`；工作目录现由 `working-directory:current` 运行时上下文提供，并新增 fail-closed 门禁（`dsh/tests/audit_prompt_variables.mjs`，自检第 7 项）要求 preset 模板里的每个 `{{变量}}` 都必须是运行中 harness 注册过的——preset 行门禁看不见这一类：行能解析、包能挂载，模板变量却已死。② 子代理行上的 `backgroundMode` 键在 `@deepseek-ai/dsh-tool-subagent` 中已不存在；Schemastery 忽略未知键，所以它一直被静默丢弃、从未生效——已删除。协议核心不变——本次属 §16 宿主适配范围。
>
> **v0.23 (2026-09-23):** DSH 宿主适配载体迁移——上游 DeepSeek Harness 0.1.7 换掉了 agent preset 的载体：preset 不再是 `$DSH_HOME/.agent-presets/<id>/` 目录，而是 bundle patch 里的一条 `@deepseek-ai/dsh-agent-preset` 声明行，旧目录**已无人读取**（会话头记录了这类 preset 的会话因此无法 resume）。DSH 适配层（`dsh/`）随之成为**一等 bundle 包**；其 preset 内的插件行改用**裸包名子路径**寻址（`config.plugins[]` 内的相对路径不会被锚定，且 preset 子树的 `baseUrl` 是 profile 目录而非 bundle）；11 个 anchor-* 技能改为装到用户级全局根，不再内嵌于 preset。**项目级（Reasonix 式）安装模式撤回**——DSH 没有项目级插件/preset 机制，项目级只能给技能、给不了 preset 人格与 4 个工具；项目级技能仍可通过 DSH 原生的 `<项目>/.dsh/skills` 根获得。preset 行门禁现在会走 bundle patch 载体与 `config.plugins[]`（旧实现漏检 28 行中的 27 行——这正是"自检全绿却 resume 报错"的确切原因）。协议核心不变——本次属 §16 宿主适配范围。
>
> **v0.22 (2026-09-15):** 验证的 temporality、判据前置集、等价档位、流程不变量——五条条款，补的都是**实践已经付过代价**的缺口（CoreSwap #156/#160/#161/#162 + M11/M16）：① **§9.8 验证的 temporality**——验证动作的 in-place 副作用 MUST 带可寻址的逆或显式不可逆声明（**只登记、不自动回滚**：失败轮证据才是更有价值的产物）；② **判据前置集**——每条判据声明它依赖的外部事实，前置失效则判据 **suspended**，且**绝不自动改任何 status**；③ **§9.7.1 等价档位**——E1 同载体 / E2 跨载体（只比双方共同声明的 key 集 `S`）/ E3 交错未知，附偏等价诚实条款与无效声明清单（该轴另起名，不复用 §9.1 能力档，避免同号不同义）；④ **§15.4 PI-1**——halt 是终止态，MUST NOT 被静默继承（PI-2 标注未验证并写明其无环前提）；⑤ **§14.7 引用完整性**——协议对自己的活引用做检查，仅限可判定层。各条款证据状态已在 §8/§11 如实登记——多数为 `scoped`，这是设计使然：**条款先立，下游才有唯一权威目标去实现、也才有东西可证伪**。
>
> **v0.21 (2026-09-15):** DSH 宿主适配能力补齐 + fail-closed preset 门禁——`anchorlaw` agent preset 现与上游 standard preset 的行能力面对齐（补 `command-goal`、`tool-subagent-codex`、`tool-subagent-claude-code`、`tool-ralph`、`present`；其中三个可选外部 agent/workflow 行按上游默认保持 `disabled: true`，启用需装对应 Bundle）。composition 里一个无法解析的 `name:` 会让整个 preset 挂载失败（会话无法创建/恢复），故 preset 行解析性现为 fail-closed 自检项（`dsh/tests/audit_preset_rows.mjs`，第 6 项），把上游改名/移除拦在维护时而非用户 resume 时；遗留的插件改名（`dsh-workflow-worker-thread` → `dsh-workflow-ptc`）一并关闭。协议核心不变——本次属 §16 宿主适配范围。
>
> **v0.20 (2026-09-01):** 证据/结论的持续性（源自 CoreSwap M11/M14/M16 实战）——新增三条款：① **结论取代链**（§15.4）：被推翻的 candidate+ 结论以取代记录表达（双向链接 + 一行理由；原文永不改写），可机械回答"当前有效结论 + 演化史"；② **验证对比口径声明**（§9.7）：量化指标 MUST 声明对比口径（载体 / 覆盖面 / 与历史口径可比性）；③ **宿主交接验证**（§16.3 checklist）：交接文档区分已验证结论与未验证假设，继承方在使用方向级结论作推理前提前 MUST 做一次廉价独立验证。证据持久性与压实流程仍属宿主/框架层。
>
> **v0.19 (2026-08-15):** 验证职责范围澄清——Anchorlaw 是**验证协议**，不是知识沉淀协议。噪声卡片 `discovery`/`curriculum` 字段从"知识沉淀义务"改为**验证回溯**；§15.2 artifact 定位为验证可复核性载体（非"跨会话记忆"）；§14 明确**不是知识库**（那是宿主/独立知识机制的职责）。验证核心（`@anchor.test`/`source`/staleness/健康状态/§9）不变——正是它让"种子污染"能被溯源，而非被误判为"Rust 无 bug"。
>
> **v0.18 (2026-08-13):** DSH 宿主适配——DSH 成为首个完整实现 §16 宿主接入契约全部接口点的宿主（11 技能、4 工具、anchorlaw preset、宿主级全局工具挂载、项目级安装）。修复（2026-08-15）：`anchorlaw noise resolve` 接受 `noise list` 打印的短后缀 ID；补 4 个单元测试。**v0.18 同时归档 Reasonix 宿主格式**（`.reasonix/skills/` → `archive/reasonix/`）；`dsh/skills/` 成为技能唯一事实源。
>
> **v0.17 (2026-08-12):** §12 挑战裁决（Reasonix/Go 实测）——parse-error 标记（INFO，绝不归入 P1-P6）；注释式语言声称降级（仅标注提取）；P7-P10 可靠性风险模式定义。
>
> **v0.16 (2026-08-10):** Go/Java 登记为注释式语言；Rust 声明不需要支持。
>
> **v0.15 (2026-08-10):** C 门禁硬停止——同一判据 3 轮未达标 MUST 停止流水线；Judge 提交完整报告交人类判定。
>
> **v0.14 (2026-08-10):** 输入契约分层——契约 = 已确认需求 + 技术约束；架构设计属 stage-1 产出；§16.1 交接判据通用化为协议中立确认判据。
>
> **v0.13 (2026-08-10):** §12 挑战裁决——构造性限定到输入契约域（RE 在域外）；§16.1 RE 交接判据；§9.4 retry cap 升级为证据饱和（3 轮无新数据层证据）。
>
> **v0.12 (2026-08-10):** C 门禁机械防呆恢复——同一判据迭代封顶 3 轮，第 4 轮机械升级人类。
>
> **v0.11 (2026-08-10):** 输入契约边界——需求发掘从 Anchorlaw 摘出（独立需求协议）；四段 Judge 驱动流水线。
>
> **v0.10 (2026-08-10):** Judge 驱动编程——判据先行（§15.4）；AGENTS.md 改为只索引不复制。
>
> **v0.9 (2026-08-08):** judge 制度化——审查门成为决策点强制检查点；验证终止门禁（外部测试集、三层意见分级、3 轮上限）。
>
> **v0.8 (2026-08-08):** 收敛门模型——唯一 subagent 角色为 judge；`anchor.write`/`anchor.test` 改 inline。
>
> **v0.7 (2026-08-08):** 首个宿主实践反馈（CoreSwap 8576-24blocks）——source 落盘 + `probe` 类型（§5.5）、retry cap 范围、执行者分离、judge 三源交叉核对。
>
> **v0.6 (2026-08-08):** Agent Execution Topology（§15）+ Host Integration Contract（§16）。
>
> **v0.5 (2026-08-08):** Agent Skill Manifest（§14）——参考实现当时随 `.reasonix/skills/` 提供（现已归档）。
>
> **v0.3 (2026-06-18):** Source Provenance、降级验证模式、Verify 重试上限。详见 [协议规范 v0.3](spec/protocol-v0.3.md)。

---

## Reasonix 版存档

Reasonix 宿主格式（`.reasonix/skills/`——11 个 `anchor.*` 技能——与 Reasonix 版 AGENTS.md）自 v0.18 起**不再维护**，归档在 `archive/reasonix/`。

如需基于 Reasonix 版本继续迭代：**Fork 本仓库**后运行

```powershell
pwsh archive/reasonix/restore-reasonix.ps1
```

脚本会把 `.reasonix/skills/` + Reasonix 版 `AGENTS.md` 恢复到仓库根——得到完整的 Reasonix 工作副本自行迭代（详见 [`archive/reasonix/RESTORE.md`](archive/reasonix/RESTORE.md)）。上游不再更新它。

---

## 项目结构

```
anchorlaw/
├── dsh/                           # DSH 宿主适配层（当前维护）
│   ├── skills/                    # 11 个 anchor-* 技能（唯一事实源）
│   ├── plugins/                   # anchorlaw-tools.js — 4 个模型工具
│   ├── preset/                    # anchorlaw agent preset（Judge 驱动流水线）
│   ├── scripts/                   # install.ps1 / selfcheck.ps1
│   └── AGENTS.md                  # DSH 维护入口
├── spec/
│   └── protocol-v1.0.md          # 语言无关协议（当前版）
├── python/                        # 协议实现（DSH 工具后端）
│   ├── anchorlaw-scanner/         # 独立扫描器（Level 1, 已验证）
│   └── anchorlaw/                 # 锚点 / 噪声 / CLI（Level 2-4, 实验性）
├── typescript/
│   └── anchorlaw-scanner/         # TS/JS 扫描器（Level 1, 开发中）
└── archive/
    └── reasonix/                  # Reasonix 宿主格式存档（不再维护；Fork 后可恢复）
```

---

## 参与贡献

本项目目前最需要的不是 PR 辩论，而是**实践数据**。

最有价值的贡献方式：
1. **跑扫描器**（DSH 里用 `anchorlaw_scan`，或命令行 `anchorlaw-scanner check`）——在你的项目上跑，报告误报
2. **使用锚点系统**——在真实项目上用 2 周以上，告诉我们它帮助了还是阻碍了
3. **积累噪声卡**——我们需要有 30+ 张噪声卡的项目来测试 AI 上下文注入的效果

在 GitHub Discussions 开启讨论，或在 Issues 提交你的发现。

---

## 参考

- [协议规范 v1.0](spec/protocol-v1.0.md)
- 降级验证：[协议 §9](spec/protocol-v1.0.md#9-degraded-verification-v03-draft)
- 唯物实践论方法论——本协议的哲学基础

---

> "这个项目不承诺永恒的真理。它承诺一套在当前历史条件下锻造的最趁手的工具，并对更好的工具保持开放。它的最高承诺，是让使用者最终有能力质疑、改进、乃至超越它本身。"
>
> —— 第一律，反身性应用

---

## 许可

MITNC-1.0 (MIT + NO CLAUDE, SPDX: LicenseRef-MITNC-1.0) with Addendum A. MIT-style terms for everyone except Anthropic, PBC and its Affiliates. See [LICENSE](LICENSE).
