# Anchorlaw 协议自身的面向对象 / 组件化评估（含 skills 与 system prompt 注意力负载）

- 日期：2026-12-17
- 范围：协议正文结构、11 个 anchor-* 技能、DSH preset 的 persona 与 AGENTS.md 链
- 关注点：组件边界是否清晰、耦合是否受控；skills / system prompt 是否合理拆分，是否稀释模型注意力

## 1. 测量数据

| 对象 | 大小 | 备注 |
|---|---|---|
| `spec/protocol-v0.28.md` | 183,894 B（约 46k tokens 若整份加载） | 按需查阅，不进系统提示词 |
| 11 个 `SKILL.md` 合计 | 29,584 B（约 7.4k tokens 若全加载） | 只有 `name`+`description` 进目录，正文按需 `skill` 加载 |
| 技能目录描述合计（11 条 description） | 1,648 B（约 0.4k tokens） | DSH 目录只渲染 name + description，不渲染 `whenToUse` |
| `anchor-judge` 单个 | 8,009 B | 最大的技能，占全部技能 27% |
| 其余 10 个技能 | 1,315–2,883 B | 基本处于单动作技能合理区间 |
| 根 `AGENTS.md` + `dsh/AGENTS.md` | 8,058 + 15,735 = 23,793 B（约 6k tokens） | 本仓库会话由 agent-instructions 行自动加载，**始终在场** |
| preset persona（`cordis.patch.yml` prefix） | 1,977 B（约 0.5k tokens） | 始终在场 |
| DSH 宿主侧技能目录渲染 | 只渲染 name+description（`tool-skill` catalog），正文与 resources 延迟加载 | 渐进披露机制已存在 |

粗略静态常驻：persona ~0.5k + 11 条技能描述 ~0.4k + 本仓库两篇 AGENTS ~6k ≈ **6.9k tokens**，尚未包括宿主其它 ~40 个技能条目与任务正文；`anchor-judge` 一加载再 +~2k，若同时加载 judge+concepts+test+write ≈ +3.6k。

## 2. 协议本体的组件化评估

### 做得好的地方

| 项 | 评价 |
|---|---|
| §15.5 Interface-Surface Audit | 把接口定义与实现细节显式分类，且规定了替换原则——本身就是组件化思维 |
| §13 anchor 抽象 | 语言无关、声明位 + 验证载体，接口清晰；不绑定 Python |
| §14 Skill Manifest + 分层（L0–L4） | 技能按动作/职责单责拆分，与协议章节对应；宿主按需加载 |
| §9/§15 异常、隔离、降级 | 各章节通过引用组合（§ 引用），没有隐式耦合 |
| 现有 11 技能 | 大多数（10/11）体积 1.3–2.9 KB，结构统一（触发/步骤/输出/约束），是合格的“组件” |
| DSH 宿主能力 | 目录摘要 + 正文按需加载 + resources 目录：天然支持渐进披露 |

### 结构上的薄弱点

1. **§15.4 过载**：一个章节混合了状态机、Judge 触发点、判据、前置条件、终止门禁、PI 规则，并在正文内嵌多轮历史修订注记（v0.9→v0.22）。作为“组件”内聚性尚可，但接口面过大、版本演化混在规范里，读者（尤其模型的按需查阅）一次要吞下过多内容。建议规范正文只保留现行规则，历史注记移到 changelog 附录，或拆成 §15.4.1 状态机 / §15.4.2 评审门 / §15.4.3 前提与终止。
2. **规范与操作文本重复**：技能正文大量复述协议条文（例如 `anchor-judge` 复述 §15.4 的三级意见、触发点、C-gate、11 条清单）。这违反协议自己对技能的要求（§14.1 技能正文引用而非复制规则），且会漂移（历史已发生版本引用滞后）。技能应保留“怎么做”，规则只放指针。
3. **协议单文件 184KB**：模型按需读 `protocol-v0.28.md` 时整段加载成本高；建议至少在 §15 内部按子接口分节并提供稳定锚点，或提供“当前规则摘要”小文件，正文仍是唯一事实源。

## 3. Skills 拆分与注意力稀释评估

### 现存问题

| 问题 | 证据 | 影响 |
|---|---|---|
| 本仓库 AGENTS.md 链过重 | 根 8KB + dsh 15.7KB = 24KB 自动加载，包含大量历史/表格/细节，与 README/SYNC 重复 | 每个本仓库会话先背 ~6k tokens；容易淹没任务相关指令 |
| `anchor-judge` 过大且混装 | 8KB：角色契约 + 双模式 + 8 个触发点 + 意见分级 + 11 条审查清单 + 产出/约束 | 一加载 ~2k tokens；多处是历史版本注记与协议复述，真正执行时要读大量背景 |
| 技能触发语义重叠 | `anchor-test` vs `anchor-degrade`；`anchor-concepts` vs `anchor-write`；`anchor-judge` vs `anchor-scout`/`anchor-worker` 的流程触发措辞相近（whenToUse 字段说明相似） | DSH 要求“加载所有适用技能”，可能一次加载多个大技能，注意力叠加 |
| `whenToUse` 不进 DSH 目录 | DSH `tool-skill` catalog 渲染只取 name+description（`packages/skill/skill/src/index.ts:730` 只把 name/description 进摘要），`whenToUse` 只在正文加载后可见 | 触发判断实际靠 `description`；`whenToUse` 的长描述在目录层不生效，且与 description 重复写两遍 |
| persona 复述流水线 | prefix ~2KB 把四段流水线、角色、工具触发全写进始终在线的 system prompt | 与 protocol/AGENTS/技能三处重复，稀释且易漂移 |
| 技能正文版本引用路径 | 技能头部写 `spec/protocol-v0.28.md`（相对路径安装到 `~/.dsh/skills` 后不可解析） | 模型需要额外知道去项目根找，引用不完整（与注意力无关但降低引用可用性） |

### 目标拆分（建议）

| 载体 | 放置内容 | 预算 |
|---|---|---|
| system prompt persona | 只放：角色（Judge）、不可违反的权威边界（`confirmed` 人类授予）、触发技能的路由指针、仓库指针 | ≤ 800 B（约 200 tokens） |
| 根 `AGENTS.md` | 仓库地图 + 硬规则 + 链接；细节全部移出 | ≤ 2 KB |
| `dsh/AGENTS.md` | DSH 适配层硬规则 + 命令 + 链接；行面/历史/事故细节移到 README/SYNC/技能 | ≤ 3 KB |
| 技能目录描述（description） | 一句“什么触发、做什么”，动作词唯一，不写层级说明与规则 | 每条 ≤ 80–120 字符 |
| 各 `SKILL.md` 正文 | 操作步骤 + 输出 + 约束 + 协议条款指针（不复制条文） | ≤ ~100 行 / 4 KB，超了拆 `references/` |
| 重型清单（judge checklist、scan 规则） | 放技能目录下 `references/*.md`，需要时再读 | 按需 |
| 协议正文 | 规范条款；历史与变更说明分离 | 不进入常驻上下文 |

建议按此拆分：
- `anchor-judge`：SKILL.md 保留角色契约、触发点、意见分级（精简为一屏）+ 指向 `references/checklist.md`（11 条清单 + 三源核对细节）、`references/termination.md`（C-gate/前置条件/等价档位等规则指针）。
- `anchor-concepts` 与 `anchor-write` 合并语义查表部分：concepts 只做 semantics 速查（§5/§13），write 只做操作步骤与语法；消除两处重复的 §5.5 source 规则描述。
- `anchor-test` 与 `anchor-degrade` 保持分开（触发条件不同：能跑 vs 不能编译），但互相引用，不重复健康状态枚举。
- persona 只留角色与边界，流水线细节由 `anchor-judge`/`anchor-scout`/`anchor-worker` 技能承载。
- 技能描述去掉“（DSH 中经 subagent 工具隔离执行）”等执行细节（放正文），让目录摘要只回答“何时用/做什么”。

## 4. 是否“足够组件化”的结论

- **协议本体：基本够组件化**（接口分类、章节引用、语言无关抽象、技能分层）；主要问题是 §15.4 过载与规范/操作文本重复，而非缺少组件边界。
- **skills：拆分方向正确（按动作 + 层级），但负载分布失衡**——`anchor-judge` 一家独大，目录描述与正文/系统提示词之间重复较多；DSH 已提供渐进披露能力（摘要目录 + 按需正文 + resources），协议层应制定“常驻预算 + 重型内容下沉 references”的纪律。
- **最大注意力稀释来源不是技能数量，而是始终加载的文本**：本仓库的 AGENTS.md 链（24KB）> persona（2KB）> 11 条技能描述（1.6KB）。优先裁剪 AGENTS.md，其次拆分 judge，再压缩 persona 与重复条文。

## 5. 可执行的下一步（建议顺序）

1. 裁剪本仓库两篇 AGENTS.md 为索引（把历史/表格移到 README/SYNC），目标两篇合计 ≤ 4KB。
2. 拆分 `anchor-judge`：正文压到 ≤ 4KB，清单与冷门规则移到 `references/`。
3. 去重技能正文中复述的协议条文，改为条款指针；技能头部路径说明补一句“协议正文在当前项目根 spec/”。
4. 精简 persona 到角色 + 权威边界 + 指针。
5. 增加一个轻度“注意力预算”测量脚本（只报数值/WARN，不做硬门禁），防止以后再次膨胀。
