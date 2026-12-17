# 组件「必要暴露性」的审计设计评估

- 日期：2026-12-17
- 问题：面向对象/组件化设计里，协议层面如何表达并审计“暴露出来的接口/成员是否必要”？设计上可实现吗？
- 性质：设计评估（不是已实现的条款）

## 1. 先拆问题：什么是「暴露的必要性」

一个组件的公开面（public API surface）要回答三个不同层次的问题：

| 层次 | 问题 | 可否机械判定 |
|---|---|---|
| L1 声明可见性 | 这个符号在语言层面是公开的吗（`__all__`/`public`/`export`/`pub`/头文件声明）？ | ✅ 可判定（语言适配器解析） |
| L2 消费事实 | 观测范围内是否有外部消费者引用它（调用点/导入/路由/跨进程契约）？ | ✅ 可判定（引用/调用图/导出消费表） |
| L3 契约必要性 | 为什么必须由这个组件暴露它？是满足某个接口契约、某类消费者需要，还是入口/协议要求？ | ❌ 语义问题；只能“声明 + 提供证据 + 人工/Judge 复核”，不能机械证明 |

结论先行：**能设计，但只能把 L1/L2 做成机械门禁，把 L3 做成协议可表达、带证据、可复核的声明；不能用机器自动证明“语义上必要”。** 如果非要把 L3 做成机械判定，只会制造假绿。

## 2. 协议层面的表达能力设计（建议增量）

在已有组件锚点（评估报告里的 `@anchor.component`）上加一个「暴露面」声明，语言无关：

```yaml
anchor:
  kind: surface
  component: anchorlaw_scanner.scanner
  entries:
    - member: scan_directory
      exposure: public            # public | protected | package | internal（语言原生映射）
      necessity: contract         # contract | consumer | entrypoint | external-api | unknown
      justification: "被 anchorlaw CLI 的 check/report 调用；同时是 scanner 包的公开入口"
      evidence:
        - query: "rg 'from anchorlaw_scanner.scanner import' -l"   # L2 机械载体
        - contract: scanner.scan_contract                            # L3 关联的契约锚点
      carrier: test:python/tests/test_scanner.py#scan_directory
    - member: _comment_mask
      exposure: internal
```

字段语义：

| 字段 | 含义 | 校验 |
|---|---|---|
| `member` | 组件成员符号（函数/方法/字段/常量） | 必须在组件符号表中存在 |
| `exposure` | 语言原生可见性映射 | 与适配器解析结果一致，否则报 `visibility-mismatch` |
| `necessity` | 必要的类别；`unknown` 等价于 `@anchor.idk` 的边界声明 | 枚举值；`unknown` 必须带一条边界说明 |
| `justification` | 一句话说明为什么暴露 | 非空；空则 WARN |
| `evidence` | L2 查询命令或 L3 契约锚点引用 | 可解析/可重放；`contract` 必须指向存在且未过期的锚点 |
| `carrier` | 该声明自身的验证载体 | 复用 §5.5 source provenance，必须有落盘记录 |

### 2.1 与现有协议的落点

- **§5.1/§5.2/§5.4 语义复用**：surface 声明本身就是一个 anchor，有健康/过期/`idk`，不新造状态机。
- **§5.5 source**：`evidence.query` 必须给出可重放命令 + 输出摘要（同 trace/memory 要求）。
- **§6 扫描器（可选模式）**：
  - `exposed-unjustified`（WARN）：public 成员出现在符号表但没有 surface 条目或没有 justification；
  - `exposed-no-consumer`（INFO）：L2 观测范围内有声明为 consumer/entrypoint 但零外部引用（跨仓库消费者只能靠 L3 声明，不能直接判 FAIL）；
  - `visibility-mismatch`（WARN）：声明与语言可见性不一致；
  - `surface-idk-stale`：unknown 边界超过 90 天按 §5.3 升级。
- **§11 审计表**：明确登记一条全称声称的边界：“surface necessity 只对 L1/L2 做机械检查；L3 是声明+证据+复核，协议不声称自动证明语义必要性。”

### 2.2 机械可实现的部分（可先做）

| 检查 | 实现路径 | 可靠性 |
|---|---|---|
| 抽取公开面 | Python AST（`__all__`/下划线约定）、TS 编译器 API（export）、Go（大写）、Rust（`pub`）、Java/C# 修饰符、C++ 头文件声明 | 高（语言适配器） |
| 外部引用检测 | 全仓引用索引/调用图；按组件包边界过滤 | 中-高（动态语言/反射/字符串引用可能漏，需标观测范围） |
| 契约引用解析 | 解析 `contract:` 锚点 id 是否存在/未过期 | 高 |
| 删除测试 | 删除/重命名该符号后运行声明消费者：编译/测试必须失败 | 高（但成本高，可作为重点符号的 carrier） |
| 暴露面统计 | 组件 public 成员数 / 有 justification 的比例 | 仅指标，不作门禁 |

### 2.3 不能机械判定的部分

- “这个接口在语义上是否真的需要暴露”——需要需求/契约/消费者声明；机器只能验证声明与证据是否自洽、是否有引用支撑。
- 跨仓库/跨组织的消费者不可见：只能通过“发布的公开 API 契约”或 `unknown` 边界声明，状态如实标 `unverified`，不能当健康。

## 3. 审计工作流（协议层可落地）

1. 组件锚点声明 `surface`（或由扫描器从语言可见性生成候选，人工/agent 补 justification）。
2. 机械门禁跑 L1/L2：
   - 公开成员缺条目/缺 justification → WARN；
   - 声明的 consumer/entrypoint 在观测范围零引用 → INFO（跨仓场景由声明者标 external-api 或 unknown，状态降级为未验证）；
   - contract 引用失效 → 按对应契约健康状态处理（未验证/过期）。
3. Judge/人类审查 L3：necessity 类别是否合理、`unknown` 边界是否诚实、是否有删除测试等强证据。
4. 产物落盘：surface 声明 + 查询输出 + 审查意见，复用 `@anchor` 的 source/健康状态。

## 4. 可行性结论

| 问题 | 回答 |
|---|---|
| 协议能否表达“暴露是否必要”？ | 能。用 `@anchor.surface` 条目表达成员、可见性、necessity 类别、理由与证据，复用既有 anchor 语义。 |
| 能否自动审计？ | 部分能。L1（可见性）与 L2（观测内引用）可机械检查；L3（语义必要性）只能证据化 + 人工/Judge 审查。 |
| 会不会引入噪声？ | 有风险。建议先以 INFO/WARN 起步，只在“声明与事实矛盾”（visibility-mismatch、契约引用失效、公开成员无声明）时收紧；不要对所有公开成员一刀切 FAIL。 |
| 是否要先做协议大改？ | 不必。可作为 §13 的增量（`@anchor.surface`）与 §6 的可选模式，先在 Python 参考实现上试点（对 `anchorlaw_scanner` 做一次 surface 声明演练），拿真实噪声率再决定是否升协议。 |

## 5. 与“组件是否必要暴露”的另一种读法

如果问题其实是“协议是否要暴露 OO/组件这一层本身”（即协议本身要不要规定面向对象）：不建议强制。协议保持语言无关、以声明位为抽象；组件/面向对象是可选扩展层——只在有跨方法不变量、接口契约、组装义务时使用，过程式/函数式代码用模块/包作为组件声明位即可。
