/**
 * audit_known_regressions.mjs — 已修缺陷的回归门禁（fail-closed）。
 *
 * 每条都是**曾经真实发生**过的失效，修完之后只靠人记住，下次改动很容易悄悄退回去。
 * 本脚本把它们变成可执行断言：任何一条被退回，退出码非 0，selfcheck 第 8 项即红。
 *
 * 判据分两类：
 *   absent  — 某个**错误的**写法/配置不得再出现（回归 = 重新出现）
 *   present — 某个**正确的**写法必须在（回归 = 被删掉或改写）
 *
 * 这里只做**结构/文本级**判据（配置里有没有那个键、脚本里有没有那段守卫）；
 * 行为级判据在 python/tests 与 dsh/tests/test_*.mjs 里，两边互补。
 *
 * 用法: node audit_known_regressions.mjs [repoRoot]
 * 退出码: 0 全绿 / 1 有回归 / 2 守卫文件缺失（无法判定）
 */
import { readFileSync, existsSync, readdirSync } from 'node:fs'
import { join, dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = dirname(fileURLToPath(import.meta.url))
const REPO = process.argv[2] ?? resolve(HERE, '..', '..')

/** 每条守卫：who 说明为什么存在，避免有人"清理注释"时顺手删掉判据。 */
const GUARDS = [
  // ── DSH 适配层：上游漂移导致的失效 ──────────────────────────────────────
  { id: 'cwd-prompt-variable', kind: 'absent', file: 'dsh/cordis.patch.yml', needle: '{{cwd}}',
    why: '2026-10-10 DSH 0.2.x 删除 cwd 提示词变量；模板严格解析 → 会话组装失败' },
  { id: 'backgroundMode-key', kind: 'absent', file: 'dsh/cordis.patch.yml', needle: 'backgroundMode',
    why: '2026-10-17 该键已从 dsh-tool-subagent 移除；Schemastery 静默忽略 → 死配置' },
  { id: 'list-agents-subpath', kind: 'absent', file: 'dsh/cordis.patch.yml', needle: 'tool-subagent-control/list-agents',
    why: '2026-10-24 上游删除该 subpath 导出（ERR_PACKAGE_PATH_NOT_EXPORTED）' },
  { id: 'engines-dsh-declared', kind: 'present', file: 'dsh/package.json', needle: '"dsh": ">=0.2.0 <0.5.0"',
    why: '2026-10-24 不兼容 harness 必须 fail-closed；2026-12-23 检查 DSH 0.4.0-alpha.1 后放宽到 <0.5.0（0.4.0 正式版会被旧上限拒）' },
  { id: 'desktop-profile-branch', kind: 'present', file: 'dsh/scripts/install.ps1', needle: "-ieq 'desktop'",
    why: '2026-11-13 CLI 按名字拒绝 desktop profile；install.ps1 必须自带直装分支' },
  { id: 'selfcheck-asar-runtime', kind: 'present', file: 'dsh/scripts/selfcheck.ps1', needle: 'ELECTRON_RUN_AS_NODE',
    why: '2026-11-13 普通 Node 的 fs 读不到 app.asar；Desktop 布局必须换运行时' },
  { id: 'gate-parse-entry-yaml', kind: 'present', file: 'dsh/tests/audit_preset_rows.mjs', needle: 'parseEntryYaml',
    why: '2026-11-17 0.2.2-rc.3 起 vendor/include 不再导出 entryListSchema' },

  // ── 插件：issue #4 的注入竞态与解释器回退 ────────────────────────────────
  { id: 'plugin-inject-subprocess', kind: 'present', file: 'dsh/plugins/anchorlaw-tools.js', needle: "inject = ['tools', 'subprocess']",
    why: 'issue #4：apply() 缺 subprocess 即早退，cordis 不保证服务就绪 → 4 个工具静默不注册' },
  { id: 'plugin-python3-fallback', kind: 'present', file: 'dsh/plugins/anchorlaw-tools.js', needle: "'python', 'python3'",
    why: 'issue #4：麒麟等发行版只有 python3，硬编码 python 会让 4 个工具全失效' },
  { id: 'plugin-python-import-probe', kind: 'present', file: 'dsh/plugins/anchorlaw-tools.js', needle: 'import anchorlaw_scanner, anchorlaw',
    why: '2026-12-14：系统 python 存在但导入不了包 → resolveExecutable 成功后直接缓存，4 个工具全报 ModuleNotFoundError；必须真导入探针后再接受' },
  { id: 'plugin-workspace-venv', kind: 'present', file: 'dsh/plugins/anchorlaw-tools.js', needle: "'.venv'",
    why: '2026-12-14：PEP 668 宿主上仓库 .venv 是唯一可导入环境（self-check 的 pick_python() 早已优先它），插件需同一顺序' },
  { id: 'plugin-optional-call-time', kind: 'present', file: 'dsh/plugins/anchorlaw-tools.js', needle: 'skillsOf',
    why: 'issue #4：可选服务在 apply() 一次性捕获会把"晚发布"固化成永久降级' },

  // ── 安装器：BOM / !!js / stderr / 解释器 ────────────────────────────────
  { id: 'installer-no-bom', kind: 'present', file: 'dsh/scripts/install.ps1', needle: 'UTF8Encoding($false)',
    why: '2026-11-17 PS 5.1 的 Set-Content -Encoding UTF8 会写 BOM → JSON.parse 抛错 → 每个请求 REQUEST_EXTENSION' },
  { id: 'installer-js-tag-stash', kind: 'present', file: 'dsh/scripts/install.ps1', needle: '__DSH_JS_',
    why: '2026-11-17 PyYAML 解析不了 !!js；用户补丁只要用了该 tag，合并即失败' },
  { id: 'installer-stderr-tolerant', kind: 'present', file: 'dsh/scripts/install.ps1', needle: "ErrorActionPreference = 'Continue'",
    why: '2026-11-17 Stop + 2>&1 会把握手警告当终止错误，在全局挂载前中止安装' },
  { id: 'installer-python3-probe', kind: 'present', file: 'dsh/scripts/install.ps1', needle: "'python3'",
    why: '2026-11-17 同上：安装器自身也要能找 python3' },
  { id: 'gitattributes-lf', kind: 'present', file: '.gitattributes', pattern: '\\*\\.sh\\s+text eol=lf',
    why: '2026-11-17 Windows 检出把 .sh 写成 CRLF → Linux 上 bad interpreter' },

  // ── 扫描器：假绿与字符串字面量（issue #3）────────────────────────────────
  // ── 扫描器诚实性（v0.28）──────────────────────────────────────────────
  // ── POSIX 门禁链（2026-12-05 宿主迁 Linux）────────────────────────────────
  { id: "posix-selfcheck-exists", kind: "present", file: "dsh/scripts/selfcheck.sh", needle: "audit_preset_rows.mjs",
    why: "2026-12-05：pwsh 不再是前提；没有 sh 孪生，整条门禁链在 Linux 上直接断掉" },
  { id: "posix-selfcheck-vars", kind: "present", file: "dsh/scripts/selfcheck.sh", needle: "audit_prompt_variables.mjs",
    why: "第 7 段必须仍在链上；缺了就把模板变量门禁悄悄丢掉" },
  { id: "posix-selfcheck-regressions", kind: "present", file: "dsh/scripts/selfcheck.sh", needle: "audit_known_regressions.mjs",
    why: "第 8 段必须仍在链上" },
  { id: "posix-asar-runtime", kind: "present", file: "dsh/scripts/selfcheck.sh", needle: "ELECTRON_RUN_AS_NODE",
    why: "asar 布局下普通 Node 的 fs 读不到 app.asar，门禁会全部 exit 2" },
  { id: "posix-skip-switch", kind: "present", file: "dsh/scripts/selfcheck.sh", needle: "DSH_SKIP_PRESET_AUDIT",
    why: "两条链路对\"能不能跳过\"必须给同一答案" },
  // 匹配"非注释行里调用 pwsh"；说明文字里提到 pwsh 是允许的（这里就在提）。
  { id: "posix-selfcheck-not-pwsh", kind: "absent", file: "dsh/scripts/selfcheck.sh", pattern: "^[^#]*\\bpwsh\\b",
    why: "sh 孪生一旦被改回 PowerShell 包装器，Linux 上就等于没有门禁" },
  { id: "posix-install-exists", kind: "present", file: "dsh/scripts/install.sh", needle: "check_plugin_schema.mjs",
    why: "install 侧同样需要 POSIX 孪生，否则\"能验不能装\"" },
  { id: "posix-install-rowgate", kind: "present", file: "dsh/scripts/install.sh", needle: "audit_preset_rows.mjs",
    why: "坏行装得进去，只会在建会话时炸——安装前必须拦" },
  { id: "posix-install-helper", kind: "present", file: "dsh/scripts/dsh_install_helper.py", needle: "merge-patch",
    why: "JSON/YAML 手术集中在 helper；被删则 install.sh 无法挂载" },
  { id: "posix-venv-preference", kind: "present", file: "dsh/scripts/selfcheck.sh", needle: "pick_python",
    why: "PEP 668 托管的机器上，仓库内 .venv 是唯一干净的解释器来源；丢了它门禁只能靠人手工设 PYTHONPATH" },
  { id: "posix-venv-preference-install", kind: "present", file: "dsh/scripts/install.sh", needle: "pick_python",
    why: "安装器同理：否则 python3-venv 之外没有可用解释器" },
  { id: "posix-checkout-discovery", kind: "present", file: "dsh/tests/audit_preset_rows.mjs", needle: "detectCheckout",
    why: "2026-12-05：门禁曾把 DSH_CHECKOUT 默认写死 Windows 路径，Linux 上必然 exit 2" },
  { id: "posix-homedir", kind: "present", file: "dsh/tests/audit_prompt_variables.mjs", needle: "homedir",
    why: "同一处：不引入 homedir 就只能写死某个平台的 home" },
  // 绝对 parts 判隐藏目录会把整树跳过（2026-12-08：TMPDIR 在点目录下时全量 0 结果）
  // 2026-12-12：这四行从建 preset 起就漏抄（git log -S 全 0），补上后不得再悄悄消失
  { id: 'preset-document-row', kind: 'present', file: 'dsh/cordis.patch.yml', needle: '@deepseek-ai/dsh-tool-document',
    why: 'v0.28.3：document 工具行；丢了 office 技能就没有 document_* 工具' },
  { id: 'preset-time-context-row', kind: 'present', file: 'dsh/cordis.patch.yml', needle: '@deepseek-ai/dsh-time-context',
    why: 'v0.28.3：时间上下文行；丢了模型看不到当前时间' },
  // 2026-12-17 DSH 0.3.0-rc.4 移除 workflow/Ralph 工具与 workflowEngine 服务（指南 v0.3.0-rc.3/workflow-ralph-removal）
  { id: 'preset-workflow-engine-isolate', kind: 'absent', file: 'dsh/cordis.patch.yml', needle: 'workflowEngine',
    why: 'v0.28.7：workflowEngine 服务已删除，仅为旧 workflow 行存在的 isolate 必须移除' },
  { id: 'preset-progress-updates-row', kind: 'present', file: 'dsh/cordis.patch.yml', needle: '@deepseek-ai/dsh-progress-updates',
    why: 'v0.28.7：rc.4 的 standard preset 新增该行；漏抄会让本 preset 再次落后于标准行面' },
  { id: 'gate-workspace-gap', kind: 'present', file: 'dsh/tests/audit_preset_rows.mjs', needle: 'workspacePackageDir',
    why: 'v0.28.3：区分"checkout 已构建但未安装"(WARN) 与"上游改名/移除"(FAIL)；去掉它会让打包缺口误判成事故' },
]

// ── 守卫生命周期（2026-12-17 机制）─────────────────────────────────────────
// 背景：结构性回归守卫只增不减，48 条里有 12 条已被行为测试或行门禁覆盖，
// 却继续留在列表里。此后每条守卫都必须登记首次加入日期，并在加入后
// MAX_GUARD_LIFE_DAYS 天内接受复核：到期即让门禁失败——要么证明该缺陷
// 已被行为测试/门禁覆盖后删除，要么以新的 added 日期与新的理由重新加入
// （重新加入是一次显式复核，不是默默续期）。生命周期映射与 GUARDS 双向
// 校验：多一条、少一条、缺日期都失败。
const MAX_GUARD_LIFE_DAYS = 180
const GUARD_ADDED = {
  'cwd-prompt-variable': '2026-11-27',
  'backgroundMode-key': '2026-11-27',
  'list-agents-subpath': '2026-11-27',
  'engines-dsh-declared': '2026-11-27',
  'desktop-profile-branch': '2026-11-27',
  'selfcheck-asar-runtime': '2026-11-27',
  'gate-parse-entry-yaml': '2026-11-27',
  'plugin-inject-subprocess': '2026-11-27',
  'plugin-python3-fallback': '2026-11-27',
  'plugin-python-import-probe': '2026-12-14',
  'plugin-workspace-venv': '2026-12-14',
  'plugin-optional-call-time': '2026-11-27',
  'installer-no-bom': '2026-11-27',
  'installer-js-tag-stash': '2026-11-27',
  'installer-stderr-tolerant': '2026-11-27',
  'installer-python3-probe': '2026-11-27',
  'gitattributes-lf': '2026-11-27',
  'posix-selfcheck-exists': '2026-12-05',
  'posix-selfcheck-vars': '2026-12-05',
  'posix-selfcheck-regressions': '2026-12-05',
  'posix-asar-runtime': '2026-12-05',
  'posix-skip-switch': '2026-12-05',
  'posix-selfcheck-not-pwsh': '2026-12-05',
  'posix-install-exists': '2026-12-05',
  'posix-install-rowgate': '2026-12-05',
  'posix-install-helper': '2026-12-05',
  'posix-venv-preference': '2026-12-05',
  'posix-venv-preference-install': '2026-12-05',
  'posix-checkout-discovery': '2026-12-05',
  'posix-homedir': '2026-12-05',
  'preset-document-row': '2026-12-12',
  'preset-time-context-row': '2026-12-12',
  'preset-workflow-engine-isolate': '2026-12-17',
  'preset-progress-updates-row': '2026-12-17',
  'gate-workspace-gap': '2026-12-12',
}

// 每个守卫必须带生命周期登记；允许用环境变量覆写"今天"以便测试过期路径。
const TODAY = process.env.ANCHORLAW_GUARD_TODAY || new Date().toISOString().slice(0, 10)
const REVIEW_WINDOW_DAYS = 14

function addDays(dateStr, days) {
  const t = Date.parse(dateStr + 'T00:00:00Z')
  if (Number.isNaN(t)) return null
  return new Date(t + days * 86400000).toISOString().slice(0, 10)
}

const failures = []
const skipped = []

for (const guard of GUARDS) {
  const path = join(REPO, guard.file)
  if (!existsSync(path)) {
    skipped.push(`${guard.id}: 守卫文件缺失 ${guard.file}`)
    continue
  }
  const text = readFileSync(path, 'utf8')
  // `needle` 是字面量；`pattern` 用于"意图明确、写法可变"的断言（例如空白对齐）。
  const found = guard.pattern !== undefined
    ? new RegExp(guard.pattern, 'm').test(text)
    : text.includes(guard.needle)
  const ok = guard.kind === 'absent' ? !found : found
  if (!ok) {
    failures.push({
      id: guard.id,
      kind: guard.kind,
      file: guard.file,
      needle: guard.pattern !== undefined ? `/${guard.pattern}/` : guard.needle,
      why: guard.why,
    })
  }
}

// ── 版本一致性：协议 X.Y 必须等于发布版本 X.Y（FIX 位可有可无）──────────────
function checkVersionAlignment() {
  const specDir = join(REPO, 'spec')
  if (!existsSync(specDir) || !existsSync(join(REPO, 'dsh', 'package.json'))) return
  const release = JSON.parse(readFileSync(join(REPO, 'dsh', 'package.json'), 'utf8')).version
  if (typeof release !== 'string') return
  const [relMajor, relMinor] = release.split('.')
  // 只取 X.Y 形式（一个版本一个文件），因此直接比较主次版本号。
  let best = null
  for (const name of readdirSync(specDir)) {
    const m = /^protocol-v(\d+)\.(\d+)\.md$/.exec(name)
    if (!m) continue
    const key = [Number(m[1]), Number(m[2])]
    if (best === null || key[0] > best[0] || (key[0] === best[0] && key[1] > best[1])) best = key
  }
  if (best === null) return
  if (String(best[0]) !== relMajor || String(best[1]) !== relMinor) {
    failures.push({
      id: 'version-alignment',
      kind: 'present',
      file: 'spec/ + dsh/package.json',
      needle: `protocol-v${relMajor}.${relMinor}`,
      why: `协议最新为 v${best[0]}.${best[1]}，发布版本为 ${release}——主次版本必须一致（FIX 位可领先）`,
    })
  }
}

checkVersionAlignment()

// ── 生命周期校验（缺失/过期/多余登记都失败）───────────────────────────────
function checkGuardLifecycle() {
  const ids = GUARDS.map((g) => g.id)
  const seen = new Set()
  for (const id of ids) {
    if (seen.has(id)) {
      failures.push({ id, kind: 'present', file: 'audit_known_regressions.mjs', needle: id, why: '重复的守卫 id' })
    }
    seen.add(id)
  }
  for (const id of ids) {
    const added = GUARD_ADDED[id]
    if (added === undefined) {
      failures.push({ id, kind: 'present', file: 'audit_known_regressions.mjs', needle: `GUARD_ADDED['${id}']`,
        why: '守卫缺少生命周期登记（added 日期）——新守卫必须带 added，并最迟在 180 天后接受复核' })
      continue
    }
    if (!/^\d{4}-\d{2}-\d{2}$/.test(added) || addDays(added, 0) === null) {
      failures.push({ id, kind: 'present', file: 'audit_known_regressions.mjs', needle: `added=${added}`,
        why: '守卫的 added 必须是 YYYY-MM-DD' })
      continue
    }
    const expires = addDays(added, MAX_GUARD_LIFE_DAYS)
    if (TODAY > expires) {
      failures.push({ id, kind: 'present', file: 'audit_known_regressions.mjs', needle: `expires ${expires}`,
        why: `GUARD-EXPIRED（added ${added}，${MAX_GUARD_LIFE_DAYS} 天已过）：请复核——若缺陷已由行为测试/门禁覆盖就删除本守卫；若仍需结构守卫，以新的 added 日期与新的理由重新加入（一次显式复核）` })
    } else if (addDays(TODAY, REVIEW_WINDOW_DAYS) >= expires) {
      console.log(`  REVIEW SOON  ${id} expires ${expires}`)
    }
  }
  for (const id of Object.keys(GUARD_ADDED)) {
    if (!seen.has(id)) {
      failures.push({ id, kind: 'present', file: 'audit_known_regressions.mjs', needle: `GUARD_ADDED['${id}']`,
        why: '生命周期登记残留：GUARDS 里已无此守卫，请同步删除登记' })
    }
  }
}

checkGuardLifecycle()

// ── 报告 ────────────────────────────────────────────────────────────────
console.log(`  ${GUARDS.length + 1} known-regression guard(s) checked against ${REPO}`)
for (const s of skipped) console.log(`  SKIP  ${s}`)

if (failures.length === 0) {
  console.log('  All known regressions still fixed ✅')
  process.exit(skipped.length > 0 ? 2 : 0)
}

for (const f of failures) {
  const what = f.kind === 'absent' ? `重新出现 "${f.needle}"` : `缺少 "${f.needle}"`
  console.log(`  REGRESS  ${f.id}`)
  console.log(`           ${f.file}: ${what}`)
  console.log(`           why: ${f.why}`)
}
console.log(`\n  ${failures.length} known regression(s) ❌`)
process.exit(1)
