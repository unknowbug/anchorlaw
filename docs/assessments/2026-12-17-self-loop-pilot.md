# 自循环执行档 简单评估（第一轮）

- 日期：2026-12-17
- 输入：上一轮评估报告的 §15.7 草案；本轮实现见 `spec/protocol-v1.0.md`（已定版 v1.0）、`python/anchorlaw/anchorlaw/loop.py`、`python/tests/test_loop.py`
- 约束：本轮不调整协议/发布版本号（按用户要求等待结构性调整完成后再决定，可能走向 1.0）

## 1. 落地了什么

| 项 | 落点 |
|---|---|
| §15.7 自循环执行档 | `spec/protocol-v1.0.md`（v1.0 定版） |
| 循环账本实现 | `python/anchorlaw/anchorlaw/loop.py`：append-only JSONL、`start` / `record` / `check` |
| CLI | `anchorlaw loop start|record|check` |
| 机械规则校验 | 判据 sha256 冻结、哈希链、连续迭代号、satisfied→必须转独立审查、无进展（同判据同证据连续两次失败不得 continue）、expired 前提不得 continue、预算上限、verdict 枚举不含 confirmed |
| 测试 | `python/tests/test_loop.py`：10 个用例全过 |

## 2. 简单演练（真实执行 CLI，临时目录）

| 步骤 | 命令 | 结果 |
|---|---|---|
| 开始 | `loop start --ledger loop.jsonl --criteria criteria.md` | PASS，记录 criteria_sha256 |
| 第 1 轮 | `record ... C1 unsatisfied --evidence-ref cmd:pytest#r1 --next continue` | PASS 追加 iteration 1 |
| 第 2 轮（同证据继续，应拒） | `record ... C1 unsatisfied --evidence-ref cmd:pytest#r1 --next continue` | FAIL exit 1：no progress…escalate |
| 第 2 轮（修复后通过） | `record ... C1 satisfied --evidence-ref cmd:pytest#r2 --next escalate` | PASS 追加 iteration 2 |
| 校验 | `loop check --ledger loop.jsonl --criteria criteria.md` | PASS，2 iterations |
| 篡改判据后校验 | 修改 criteria.md 后 `loop check` | FAIL exit 1：frozen criteria violated |

结论：机械可判定的部分（冻结判据、无进展停止、satisfied 转审查、预算、枚举边界）都能在实现层闭合。

## 3. 第一轮评估发现

1. **规则可执行**：草案里的 6 条机械规则全部有对应断言（10 个测试 + 上面的 CLI 演练）。
2. **边界清晰**：`confirmed` 不是 verdict 枚举值，循环无法写入；判据修改被摘要比对抗；没有“循环自己宣布完成”。
3. **缺口（如实记录）**：
   - 还没有宿主级试点（真实任务用 `anchorlaw loop` 记一轮账）——目前只有单元测试与合成演练，按 §8 Maturity 应标 **Unverified in practice**。
   - `check` 是离线校验，不是运行中强制拦截：需要执行器在每轮前调用 `loop check`，或在 DSH 侧接进工具/循环器才能真正强制。
   - 哈希链只能防止“不改链而改内容”的朴素覆盖；整链重写无法从文件自身证明，需要宿主/版本控制侧保留记录。
   - 还没有 `autonomy capability` 的宿主声明与 preset 能力面，目前 DSH 侧只是能力上具备（续跑/子代理/后台任务），未做专门适配。
   - 没有把“无进展阈值 2 轮”做成可配置参数（当前写死规则）。
4. **值得保留的设计点**：`next` 字段强制每轮显式表态（continue/escalate/stop），比“隐含再试一次”更可审计。

## 4. 下一步建议

- 若要按 1.0 定位推进：先把 §15.7 从草案升为正式条款，再补 DSH 侧执行器接入与真实试点账本。
- 在协议正式升版前，不动版本号（当前协议仍是 v0.28，发布版 0.28.8）。
