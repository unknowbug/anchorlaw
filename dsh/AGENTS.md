# AGENTS.md — Anchorlaw dsh/ 子树（DSH 宿主适配层，大肥鱼维护）

> 本目录（`dsh/`）是 **Anchorlaw 仓库的 DSH 宿主适配层**：协议核心（`spec/`、`python/`、`typescript/`）与 DSH 生态适配（DSH 技能格式、工具插件、agent preset、维护脚本）共存于同一规范仓库 `github.com/unknowbug/anchorlaw`。
> 维护者：大肥鱼（DSH agent）。每次会话开始必读本文件。

## 〇、开始工作前（每个 session 必做）

1. 确认仓库状态：本仓库根即协议事实源，本目录（`dsh/`）即 DSH 适配事实源——**单一仓库，无第二份协议副本**。
2. 跑自检确认基线全绿（八项：工具链 / 技能 manifest / 自扫 / 安装产物 / 插件工具 schema / preset 行解析 / 提示词变量 / 已知回归守卫）：
   - Windows：`pwsh scripts/selfcheck.ps1`
   - Linux / macOS：`bash scripts/selfcheck.sh`（2026-12-05 起，两条链路同一批执法者）
   - 宿主用 PEP 668 管理 Python 时，先建仓库内 venv：`python3 -m venv .venv && .venv/bin/python -m pip install -e python/anchorlaw-scanner -e python/anchorlaw pytest pyyaml`（`pyyaml` 是安装器的补丁合并依赖）。两个 POSIX 脚本的 `pick_python()` 会自动优先用 `$REPO/.venv/bin/python`（前提是它真能导入两个包），因此之后**不需要任何环境变量**。
3. 若改动涉及协议语义：协议正文在上层 `../spec/protocol-v0.28.md`（§8 Maturity / §11 全称声称审计 / §14 Skill Manifest），证据必须跟着走；技能正文直接改本目录 `skills/`（DSH 技能唯一事实源，协议 §14 是宿主无关的技能规范）。

## 一、本目录定位（一句话）

**Anchorlaw 协议的 DSH（DeepSeek Harness）宿主适配层**——协议 §14 Skill Manifest 是宿主无关的技能规范；本目录持有 DSH 格式技能（kebab-case + whenToUse）、模型工具插件、agent preset 与维护脚本，`dsh/skills/` 是 DSH 技能的唯一事实源。

## 二、目录结构（事实源 vs 安装产物）

| 路径 | 内容 | 角色 |
|------|------|------|
| `skills/` | 11 个 anchor-* 技能（DSH 版 SKILL.md，**唯一事实源**，正文遵守协议 §14 契约） | **事实源**（改这里） |
| `plugins/anchorlaw-tools.js` | 4 个模型工具插件（scan/report/ai-context/status） | **事实源**（改这里） |
| `package.json` | **bundle 清单**——DSH ≥ 0.1.7 的 preset 载体：`dsh.bundle.patch` + `exports["./plugin"]` | **事实源**（改这里） |
| `cordis.patch.yml` | **bundle patch**：声明 `anchorlaw` agent preset（`@deepseek-ai/dsh-agent-preset` 行，内含全部 preset 子行） | **事实源**（改这里） |
| `scripts/install.ps1` | 安装/同步到 DSH 运行时（宿主级：bundle 装进 profile 的 `dsh.profile.bundles` + 用户技能 + **全局工具挂载**到 profiles/ 下所有 profile 的 `cordis.patch.yml`（自动检测；`-Profile <name>` 指定单个）。**一条命令同时维护两端**：普通 profile 走 `dsh plugin add`，Electron 独占的 `desktop` profile 走直装（CLI 按名字拒绝它）；`desktop` 的 bundle 由其自身清单 + link 依赖生效。**无项目级模式**——DSH 没有项目级插件/preset 机制） | 维护工具 |
| `scripts/selfcheck.ps1` | **八项**自检（含插件工具 schema 校验，2026-08-13 事故门禁；含 preset 行解析门禁，2026-09-09 上游改名事故门禁；第 4 项检 bundle 是否被 profile 选中，2026-09-23 事故门禁；第 7 项检提示词变量，2026-10-10 上游删除 `cwd` 事故门禁；**第 8 项检已知回归**）。**第 6/7 项按 harness 布局选运行时**：源码 checkout 用 `node`，Desktop 的 `app.asar` 安装改用 `ELECTRON_RUN_AS_NODE=1 "<app>.exe"`（普通 Node 的 fs 读不到 asar）。启动时首行打印 `harness layout:` | 维护工具 |
| `scripts/selfcheck.sh` | **POSIX 孪生**（八段，与 `selfcheck.ps1` **同一批执法者**）——2026-12-05 宿主迁 Linux 后 `pwsh` 不再是前提；本文件只是调度器，判据仍由 `tests/*.mjs` / `tests/*.py` 执行。契约：fail-closed（门禁 exit 2 按 FAIL）、退出码 0/1/2、`DSH_SKIP_PRESET_AUDIT` / `DSH_SKIP_PROMPT_VAR_AUDIT` 同名、`--only N,N` 单段复跑、`DSH_REQUIRE_USER_SKILLS=1` 把技能缺失从 WARN 升 FAIL。布局判据是 `DSH_INSTALL_DIR` 含 `app.asar`，**不是** `DSH_NODE_EXECUTABLE` 是否存在（源码会话也会导出它） | 维护工具 |
| `scripts/install.sh` | **POSIX 孪生安装器**（与 `install.ps1` 六步同构）：0 schema 门禁 → 1 bundle 校验 → 2 preset 行门禁（不过就拒绝安装）→ 3 技能到 `~/.dsh/skills` → 4 逐 profile 选中 + 全局工具挂载 → 5 汇总。`dsh` CLI 缺失或 `desktop`（Electron 独占）时直接写 bundle 三件套 + 符号链接 | 维护工具 |
| `scripts/dsh_install_helper.py` | install 侧的 JSON/YAML 手术（`bundle-name` / `has-bundle` / `select` / `link` / `manifest` / `merge-patch`）——集中在 Python 里，避免 shell 引号地狱；`manifest` 无 BOM，`merge-patch` 会先 stash `!!js` 再往返 | 维护工具 |
| `tests/audit_known_regressions.mjs` | **已知回归守卫**（fail-closed）——每条是**曾经真实发生过**的失效，修完后只靠人记住就等于没有守卫。这里做**结构级**断言：错误写法不得再出现（`{{cwd}}`、`backgroundMode`、`list-agents` 子路径）、正确守卫必须还在（`inject` 含 `subprocess`、`UTF8Encoding($false)`、`!!js` stash、`NO_SCAN`、`_comment_mask`、`LANG_EXTENSIONS` 等），并校验**协议主次版本 = 发布版本主次版本**。行为级判据在 `python/tests` 与 `dsh/tests/test_*.mjs`，两边互补。**生命周期（2026-12-17）**：每条守卫在 `GUARD_ADDED` 登记 `added` 日期，加入满 180 天即以 `GUARD-EXPIRED` 失败——缺陷已被行为测试/门禁覆盖就删除，仍需结构守卫则以新 `added` 日期与理由重新加入（显式复核）；缺登记、重复 id、登记残留都失败；14 天内到期列 `REVIEW SOON`；`ANCHORLAW_GUARD_TODAY` 仅用于测试过期路径 | 维护测试 |
| `scripts/run_tests_sandbox.py` | 沙箱感知 pytest 包装——DSH Windows 沙箱封存 0o700 目录导致 pytest tmp 机制失效，本脚本改 0o755 后跑基线测试（`python -m pytest --rootdir=python python/tests -q` 的沙箱替代入口） | 维护工具 |
| `tests/check_plugin_schema.mjs` | 插件工具 schema 形态校验（编译后 JSON-Schema parameters） | 维护测试 |
| `tests/audit_preset_rows.mjs` | preset 行解析性门禁（fail-closed）——bundle patch 的 `insert[]`、group 子行、以及 **`config.plugins[]`（preset 的全部行）** 里每个 `name:` 都必须可解析，上游改名/移除即非零退出（2026-09-09 `dsh-workflow-worker-thread` → `dsh-workflow-ptc` 漂移；2026-09-23 preset 载体换成 bundle patch 后旧实现漏检 27/28 行）。**支持两种 harness 布局**：源码 checkout（`packages/` + `vendor/`）与 Desktop 的 `app.asar` 安装（`node_modules/@deepseek-ai/<pkg>`）；布局自动探测，可用 `DSH_INSTALL_DIR` 显式指定安装目录。**composition 解析随上游 API 走**：0.2.2-rc.3 起 `vendor/include` 改用 `parseEntryYaml`（不再导出 `entryListSchema`），门禁优先用前者、缺失时回退后者，故同时兼容已安装的 rc.2 与更新的 checkout | 维护测试 |
| `tests/test_manifest.py` | 技能 manifest 校验（DSH 命名 + frontmatter 形态 + 技能集） | 维护测试 |
| `tests/audit_prompt_variables.mjs` | 提示词变量门禁（fail-closed）——preset 模板里每个 `{{变量}}` 必须是 harness **当前注册**的提示词变量（扫描生产代码里的 `systemPrompt.variable(...)`，跳过 tests，避免测试假变量污染白名单）。persona 模板是**渲染期严格解析**的，上游删变量即会话组装失败而**行解析门禁看不见**（2026-10-10 事故：DSH 0.2.x 删除 `cwd` → `unknown prompt variable "{{cwd}}" in section "deployment:persona-prefix"`）。**同样支持 checkout 与 asar 两种布局**（asar 下扫 `node_modules/@deepseek-ai/<pkg>/lib` 的编译产物），composition 解析同样优先 `parseEntryYaml`、回退 `entryListSchema` | 维护测试 |
| `SYNC.md` | 溯源戳（上次同步的上游 commit + 时间 + 差异） | 溯源记录 |
| `demo/` | 演示代码（防御模式 + 锚定函数） | 演示 |
| `PORT-ASSESSMENT.md` | 移植评估（历史存档） | 历史 |
| **安装产物（勿手改）** | | |
| `~/.dsh/profiles/<name>/package.json` 的 `dsh.profile.bundles` | 已选中的 bundle（preset 由此生效；旧 `~/.dsh/.agent-presets/` 目录已无人读取） | install.ps1 生成 |
| `~/.dsh/skills/anchor-*` | 用户级全局技能 | install.ps1 同步 |
| `~/.dsh/profiles/*/cordis.patch.yml` + `plugins/anchorlaw/` | 全局工具挂载（insert 行 + 插件文件） | install.ps1 生成 |

**同步纪律（核心铁律）**：所有修改只改本目录事实源，然后跑 `scripts/install.ps1` 重装——安装产物一律视为可再生，禁止手改。装完跑 `scripts/selfcheck.ps1` 验证。技能**正文**直接在本目录 `skills/` 修改；`tests/test_manifest.py` 守护 DSH manifest 合法性（kebab-case、frontmatter、技能集）。

**anchorlaw preset 的行面（2026-12-17，DSH 0.3.0-rc.4）**：`preset-anchorlaw` 现 **28 行**，对照出厂 `preset-standard`（27 行）——**有意不挂** `tool-plugin-manager`、`tool-plugin-market`（宿主运维/市场能力，Judge 流水线用不到）；多出本 bundle 的 `anchorlaw-tools` 行与两条 `disabled: true` 的外部 provider 行（`tool-subagent-codex`/`tool-subagent-claude-code`）。**rc.4 移除 workflow/Ralph 工具**（`@deepseek-ai/dsh-workflow-ptc`、`@deepseek-ai/dsh-tool-workflow`、`@deepseek-ai/dsh-tool-ralph` 与 `workflowEngine` 服务，指南 `v0.3.0-rc.3/workflow-ralph-removal`）：本 preset 删除这三行、去掉 `delegation` group 包裹与 `isolate.workflowEngine`，并按标准位置补入 `progress-updates`（`@deepseek-ai/dsh-progress-updates`）。**`disabled: true` 不是修复**——行门禁对解析不到的包名一律 FAIL，手工禁用后自检仍是红的；回归守卫锁定这五条。2026-12-12 补入的 `time-context`/`tool-schedule`/`tool-cordis`/`tool-document` 仍在。

**版本号约定（2026-11-17 起）**：两个版本概念分开，别混用。

| 名称 | 形式 | 何时变 | 载体 |
|---|---|---|---|
| 协议规范版本 | `vX.Y` | 协议正文有实质改动 | `../spec/protocol-vX.Y.md`（一版一文件） |
| 发布版本 | `X.Y.Z` | 任何交付 | `package.json` 的 `version`（单一事实源）+ 两个 README 更新日志 + 本目录 `SYNC.md` |

- **`Z`（FIX）**：只修实现或宿主适配，**协议正文不动、`spec/` 不新建文件**（`spec/protocol-v0.28.md` 继续是当前规范）。
- **`X.Y`（升级）**：协议正文变化 → 新建 `protocol-vX.Y.md` + 指针类引用同步 + §8/§10/§11 证据行 + README 换主版本条。
- **不要用 `0.26-FIX` 这种写法**：`-` 在 semver 里是预发布标记，`0.26-FIX` 会被解析成**比 0.26 更旧**。
- `install.ps1` 生成的插件身份版本读 `package.json` 的 `version`（X.Y.Z），因此 FIX 位会落到 profile；它不再从 spec 目录推导。

## 三、维护铁律（对应上游 anchor.maintain，DSH 版）

1. **自检全绿**：任何改动必须 `scripts/selfcheck.ps1` 全绿。第 3 项自扫=第一律反身应用；第 5 项插件工具 schema 校验=挂载门禁（2026-08-13 事故：扁平 schema 让所有会话报 `Invalid schema ... type: null`；install.ps1 挂载前也先跑这道校验）；第 6 项 preset 行解析门禁=fail-closed（2026-09-09 事故：上游把 `dsh-workflow-worker-thread` 改名为 `dsh-workflow-ptc`，源码引用未跟，preset 挂载失败导致会话无法创建/恢复。2026-09-23 二次事故：上游把 preset 载体换成 bundle patch，门禁只审旧文件、漏检 preset 全部行，于是**自检全绿而 resume 报 `Unknown agent preset`**——同类漂移必须在自检被拦下，而不是等 resume 报错）。
2. **单一事实源**：协议核心只存仓库根一份；DSH 技能正文规范在 `dsh/skills/`（协议 §14 是宿主无关技能规范），由 test_manifest.py 守护 manifest 合法性。
3. **新能力必须配验证**：新增技能/工具要能通过自检或实测证明，否则标注 Unverified。
4. **命名纪律**：DSH 技能名必须 kebab-case（`anchor-judge` 而非 `anchor.judge`）；插件工具名 `anchorlaw_*`。
5. **插件持久化纪律**：动态插件（cordis_define 定义）只在当前进程存活——**持久能力必须落成 `plugins/` 文件 + preset 行**，禁止把维护性能力留在动态插件里。
6. **preset 纪律**：preset 是 **bundle 的一条 patch 行**（`dsh/cordis.patch.yml`），由 install.ps1 装进 profile 的 `dsh.profile.bundles`；旧目录形态 `~/.dsh/.agent-presets/` 已无人读取，禁止再往那里写。shipped preset（harness 安装目录）一律只读，改动只能以复制派生。
7. **提交纪律**：沿用仓库纪律（author 固定 `unknowbug`；commit message 英文、动词开头）；提交前自检全绿；push 由人类审查后执行。

## 四、与协议核心的分工（同一个仓库内）

- **仓库根（`../`）**：协议正文（`spec/protocol-v0.28.md`）、Python/TS 实现、Reasonix 版存档（`archive/reasonix/`）。
- **本目录（`dsh/`）**：DSH 生态适配层，**同时就是 Anchorlaw 的 DSH bundle 包**（`package.json` + `cordis.patch.yml` + `plugins/` + `skills/`），入口为本文件。
- **一致性机制**：`tests/test_manifest.py` 守护 `dsh/skills/` manifest 合法性；`SYNC.md` 记录同步溯源；协议语义更新先改仓库根，再同步本目录适配。

## 五、Judge 流水线（anchorlaw preset 的人格承诺）

使用 anchorlaw preset 的会话，agent 以 Judge 角色驱动四段流水线（输入契约 → 规范 → 计划 → 并行实施 → 交付），判据先行，3 轮硬停止，`confirmed` 只能由人类授予（§15.4/§16.1）。scout/worker/judge 经 subagent 工具隔离执行（§15.2/§15.3）。

## 六、会话工作目录说明

本仓库 `dsh/` 子树是 DSH 适配的唯一事实源。推荐新会话将工作目录指向本仓库根（加载根 AGENTS.md + 本文件）或本目录。

## 七、DSH 工具调用（模型工具优先，不裸跑 CLI）

4 个 `anchorlaw_*` 模型工具由全局挂载提供，**新会话**的工具列表可见（会话 composition 在创建时固定；工具没出现就重开会话）：

| 工具 | 底层 CLI | 用途 |
|------|----------|------|
| `anchorlaw_scan` | `anchorlaw-scanner check` | L1 防御模式扫描（P1-P6；`lang` 可选 cpp/go/java/**rust** 注释式提取，且只取该语言的扩展名） |
| `anchorlaw_report` | `anchorlaw-scanner report` | 健康报告（扫描 + 噪声卡积压 + 诊断结论） |
| `anchorlaw_ai_context` | `anchorlaw ai-context` | 噪声卡 + 课程导出（LLM 上下文注入） |
| `anchorlaw_status` | — | 工具链版本 + 已发现 anchor-* 技能 |

**约定**：
- DSH 会话内做协议动作**优先调用这些工具**，不要裸跑 `python -m anchorlaw*` CLI——工具封装了 CLI、会话 cwd 解析与沙箱语义（工具描述即协议 §6/§3 的 DSH 形态）。
- 工具路径参数相对当前会话工作区（cwd），可传绝对路径。
- 维护 dsh/ 自身时同样优先用工具（扫描/报告本目录），与自检第 5 项互为印证。
