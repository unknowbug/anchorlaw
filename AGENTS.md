# AGENTS.md — Anchorlaw 项目级索引

> 只索引不复制规则正文。协议正文：`spec/protocol-v1.0.md`；DSH 适配入口：`dsh/AGENTS.md`。详细规则按需加载 `anchor-*` 技能。

## 会话开始（必做）

1. `git status`（远程 `github.com/unknowbug/anchorlaw`）
2. 基线测试：`.venv/bin/python -m pytest --rootdir=python python/tests -q`；DSH 自检：`bash dsh/scripts/selfcheck.sh`
3. 改动涉及协议语义时同步协议 §8 Maturity 与 §11 全称声称审计表的证据

## 定位

Anchorlaw 是语言无关的代码验证协议（三律）：`@anchor.test` 把声称绑到可执行验证（可检验）；`@anchor.idk` 声明边界 + 90 天 staleness（可证伪）；§12 规则挑战让协议能被推翻（可挑战）。

## 主工作流（索引）

Judge 驱动四段流水线：输入契约 → 实施规范 → 实施计划 → 并行实施 → 交付。判据先行（§15.4）；`confirmed` 只能人类授予；同一判据 3 轮不收敛 → 流程硬停止交人类；需求发掘在外部需求协议。验证终止门禁与 judge 触发点见协议 §15.4 与 `anchor-judge` 技能（只索引不复制）。细则走 `anchor-*` 技能与协议 §15。

## 铁律

- 协议语言无关：anchor = 声明位 + 验证载体（§13）；新特性先在协议定义语义再逐语言实现。
- 交付程序/原生库必须带全局崩溃捕获（异常 + 调用栈 + crash 文件 + 不吞异常）。
- 重要结论带「猜测→验证→排除→发现」链条，含被排除的假说（标 ❌）。
- 版本：协议 `vX.Y` → `spec/protocol-vX.Y.md`（旧版冻结）；发布 `X.Y.Z` → `dsh/package.json` + 两个 README 更新日志 + `dsh/SYNC.md`。

## 仓库地图

`spec/` 协议正文；`python/` 参考实现与测试；`typescript/` TS scanner；`dsh/` DSH 适配层（唯一入口 `dsh/AGENTS.md`）；`docs/assessments/` 评估报告；`archive/reasonix/` 归档。
