# AGENTS.md — dsh/ DSH 适配层索引

> 本目录是 Anchorlaw 的 DSH bundle 包，也是 DSH 适配唯一事实源。历史、事故与上游溯源见 `README.md` / `SYNC.md`；协议正文见 `../spec/protocol-v1.0.md`。

## 会话开始（必做）

1. `bash dsh/scripts/selfcheck.sh`（八段：工具链 / 技能 manifest / 自扫 / 安装产物 / 插件 schema / preset 行 / 提示词变量 / 回归守卫）
2. 基线测试：`.venv/bin/python -m pytest --rootdir=python python/tests -q`
3. 改协议语义先改 `../spec/protocol-v1.0.md`（§8/§11/§14/§15）；技能正文直接改本目录 `skills/`

## 关键路径

| 路径 | 内容 |
|---|---|
| `skills/` | 11 个 anchor-* 技能（DSH 技能唯一事实源；重型清单放各技能 `references/` 按需读） |
| `plugins/anchorlaw-tools.js` | 4 个模型工具（scan/report/ai_context/status） |
| `package.json` | bundle 清单；发布版本 `version` 单一事实源；`engines.dsh` |
| `cordis.patch.yml` | anchorlaw agent preset（bundle patch 行） |
| `scripts/install.sh` `.ps1` | 安装/同步到宿主（技能 + bundle 选中 + 全局工具挂载） |
| `scripts/selfcheck.sh` `.ps1` | 八段自检调度器（POSIX 孪生；判据由 `tests/*` 执行） |
| `tests/` | 门禁：preset 行解析、提示词变量、插件 schema、技能 manifest、回归守卫（180 天生命周期） |

## 维护铁律

- 只改事实源，然后 `bash dsh/scripts/install.sh` 重装 + `selfcheck.sh` 验证；安装产物可再生，禁止手改。
- 自检全绿；新能力必须配验证，否则标 Unverified。
- 技能名 kebab-case；工具名 `anchorlaw_*`；持久能力必须落 `plugins/` + preset 行。
- preset 是 `cordis.patch.yml` 的 bundle patch 行；`disabled: true` 不能修复无法解析的包名（行门禁 FAIL）。
- 回归守卫在 `GUARD_ADDED` 登记加入日期，180 天到期必须删或带新日期重新论证（`GUARD-EXPIRED`）。
- DSH 会话内协议动作优先调用 `anchorlaw_*` 工具。
- 提交信息英文动词开头、author `unknowbug`；push 经人类审查。

## 版本号

协议规范版本 `vX.Y`（`spec/protocol-vX.Y.md`，正文实质改动才变）；发布版本 `X.Y.Z`（`package.json` 的 `version` + README 更新日志 + `SYNC.md`）。`Z` = FIX（不改协议正文），`X.Y` = 协议升版。禁止 `0.26-FIX` 这类写法。
