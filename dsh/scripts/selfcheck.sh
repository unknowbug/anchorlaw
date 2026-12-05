#!/usr/bin/env bash
# selfcheck.sh — 八段自检的 POSIX 对等实现（与 selfcheck.ps1 同批执法者、同一套契约）
#
# 2026-12-05：主力宿主迁 Linux 后 pwsh 不再是前提。门禁留在 PowerShell 等于把整条
# self-verification 链路掐断——改动无法自证，只能靠人记。本文件只是**调度器**：
# 判据仍然由 tests/*.mjs 与 tests/*.py 执行，两侧不各写一份。
#
# 契约（与 ps1 一致）：
#   - fail-closed：门禁 exit 2（跑不起来）按 FAIL，不是通过
#   - 显式缺口：仅 DSH_SKIP_PRESET_AUDIT=1 / DSH_SKIP_PROMPT_VAR_AUDIT=1
#   - 退出码：0 全绿 / 1 有失败 / 2 参数错误
#   - 布局感知：checkout 用 node；app.asar 用 ELECTRON_RUN_AS_NODE=1 "<app>"
#   - 布局判据是 DSH_INSTALL_DIR 里的 app.asar，**不是** DSH_NODE_EXECUTABLE 是否存在
#     （源码会话里 DSH 也会导出它，据此判 asar 必然误判）
set -uo pipefail

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SRC=$(dirname "$SCRIPT_DIR")
REPO=$(dirname "$SRC")
fail=0
only=""

while [ $# -gt 0 ]; do
  case "$1" in
    --only)
      if [ $# -lt 2 ]; then echo "error: --only needs a value" >&2; exit 2; fi
      only=$2; shift 2 ;;
    --only=*)
      only=$(printf '%s' "$1" | sed 's/^--only=//') ; shift ;;
    -h|--help)
      echo "usage: selfcheck.sh [--only N[,N...]]"
      echo "segments: 1 toolchain, 2 skill manifests, 3 self-scan, 4 installed artifacts,"
      echo "          5 plugin schemas, 6 preset rows, 7 prompt variables, 8 regressions"
      exit 2 ;;
    *)
      echo "error: unknown argument: $1" >&2
      echo "usage: selfcheck.sh [--only N[,N...]]" >&2
      exit 2 ;;
  esac
done

# 环境变量用 printenv 读，避免 set -u 下对未定义变量报错
DSH_INSTALL_DIR=$(printenv DSH_INSTALL_DIR || true)
DSH_NODE_EXECUTABLE=$(printenv DSH_NODE_EXECUTABLE || true)
DSH_CHECKOUT_ENV=$(printenv DSH_CHECKOUT || true)
DSH_SKIP_PRESET_AUDIT=$(printenv DSH_SKIP_PRESET_AUDIT || true)
DSH_SKIP_PROMPT_VAR_AUDIT=$(printenv DSH_SKIP_PROMPT_VAR_AUDIT || true)
DSH_REQUIRE_USER_SKILLS=$(printenv DSH_REQUIRE_USER_SKILLS || true)
DSH_HOME=$(printenv DSH_HOME || true)
[ -z "$DSH_HOME" ] && DSH_HOME="$HOME/.dsh"

section() { local n=$1; shift; echo ""; echo "[$n] $*"; }
ok()   { echo "  OK $*"; }
warn() { echo "  WARN $*"; }
bad()  { echo "  FAIL $*"; fail=1; }

should_run() {
  [ -z "$only" ] && return 0
  case ",$only," in
    *",$1,"*) return 0 ;;
    *) return 1 ;;
  esac
}

# 解释器选择：优先仓库内 .venv（PEP 668 托管 Python 的机器上这是唯一干净路径），
# 但只在该解释器能导入两个包时才采用；否则回退系统 python3，让第 1-3 段如实报 FAIL。
pick_python() {
  local candidate
  local first=""
  for candidate in "$REPO/.venv/bin/python" "$(command -v python3 || true)" "$(command -v python || true)"; do
    [ -n "$candidate" ] && [ -x "$candidate" ] || continue
    [ -z "$first" ] && first=$candidate
    if "$candidate" -c "import anchorlaw_scanner, anchorlaw" >/dev/null 2>&1; then
      echo "$candidate"
      return 0
    fi
  done
  echo "$first"
}

PY=$(pick_python)

# ── 布局识别 ────────────────────────────────────────────────────────────────
NODE_BIN=node
LAYOUT=unknown
case "$DSH_INSTALL_DIR" in
  *app.asar*)
    if [ -n "$DSH_NODE_EXECUTABLE" ] && [ -x "$DSH_NODE_EXECUTABLE" ]; then
      NODE_BIN=$DSH_NODE_EXECUTABLE
      LAYOUT=asar
    fi ;;
esac

CHECKOUT=""
if [ -n "$DSH_CHECKOUT_ENV" ]; then
  if [ -d "$DSH_CHECKOUT_ENV/packages" ]; then
    CHECKOUT=$DSH_CHECKOUT_ENV
  else
    # 显式值无效：只 warn、不导出、不硬 FAIL —— 让门禁自己 exit 2，
    # 再由第 6/7 段的 skip 开关决定红绿。fail-closed 的责任在门禁，不在调度器。
    warn "DSH_CHECKOUT=$DSH_CHECKOUT_ENV lacks packages/ — gates will exit 2 (accept with DSH_SKIP_*_AUDIT)"
  fi
fi
if [ -z "$CHECKOUT" ]; then
  DERIVED=""
  case "$DSH_INSTALL_DIR" in
    */apps/*) DERIVED=$(dirname "$(dirname "$DSH_INSTALL_DIR")") ;;
  esac
  for candidate in "$DERIVED" "$HOME/apps/dsh-src" "$HOME/git/deepseek-harness" "$HOME/deepseek-harness" "$REPO/../deepseek-harness"; do
    if [ -n "$candidate" ] && [ -d "$candidate/packages" ]; then CHECKOUT=$candidate; break; fi
  done
fi
if [ -n "$CHECKOUT" ]; then
  export DSH_CHECKOUT=$CHECKOUT
  if [ "$LAYOUT" = unknown ]; then LAYOUT=checkout; fi
else
  warn "no harness checkout found — gates 6/7 will exit 2 (accept with DSH_SKIP_*_AUDIT)"
fi

echo "== Anchorlaw DSH self-check =="
echo "harness layout: $LAYOUT"
[ -n "$CHECKOUT" ] && echo "harness checkout: $CHECKOUT"

LOG=$(mktemp)
trap 'rm -f "$LOG"' EXIT

# 门禁输出先落盘再展示；第三位参数只有纯数字才当 tail 行数，其余全部转发给门禁
run_gate() {
  local kind=$1 script=$2 tail_n=0 rc=0
  shift 2
  if [ $# -gt 0 ]; then
    case "$1" in
      ''|*[!0-9]*) ;;
      *) tail_n=$1; shift ;;
    esac
  fi
  if [ "$kind" = js ]; then
    if [ "$LAYOUT" = asar ]; then
      ELECTRON_RUN_AS_NODE=1 "$NODE_BIN" "$script" "$@" >"$LOG" 2>&1 || rc=$?
    else
      "$NODE_BIN" "$script" "$@" >"$LOG" 2>&1 || rc=$?
    fi
  else
    "$PY" "$script" "$@" >"$LOG" 2>&1 || rc=$?
  fi
  if [ "$tail_n" -gt 0 ]; then tail -n "$tail_n" "$LOG"; else cat "$LOG"; fi
  return $rc
}

# ── 1. toolchain ────────────────────────────────────────────────────────────
if should_run 1; then
  section 1 toolchain
  if [ -z "$PY" ]; then
    bad "python unavailable"
  else
    "$PY" --version 2>&1 | sed 's/^/  /'
    if "$PY" -c "import anchorlaw_scanner, anchorlaw" >/dev/null 2>&1; then
      ok "anchorlaw-scanner + anchorlaw importable"
    else
      bad "anchorlaw packages not importable — pip install -e python/anchorlaw-scanner python/anchorlaw"
    fi
  fi
fi

# ── 2. skill manifests ──────────────────────────────────────────────────────
if should_run 2; then
  section 2 skill manifests
  run_gate py "$SRC/tests/test_manifest.py" || bad "skill manifest check failed"
fi

# ── 3. scanner self-scan（第一律反身应用）────────────────────────────────────
if should_run 3; then
  section 3 scanner self-scan
  rc=0
  "$PY" -m anchorlaw_scanner check "$SRC/tests" >"$LOG" 2>&1 || rc=$?
  cat "$LOG"
  [ "$rc" -ne 0 ] && bad "ERR-level patterns in own sources"
fi

# ── 4. installed artifacts ──────────────────────────────────────────────────
if should_run 4; then
  section 4 installed artifacts
  BUNDLE=$(ANCHORLAW_PKG="$SRC/package.json" "$PY" -c "import json,os;print(json.load(open(os.environ['ANCHORLAW_PKG']))['name'])" 2>/dev/null || true)
  if [ -z "$BUNDLE" ]; then
    bad "cannot read bundle name from $SRC/package.json"
  else
    SELECTED=""
    for profile_dir in "$DSH_HOME"/profiles/*/; do
      [ -f "$profile_dir/package.json" ] || continue
      profile_name=$(basename "$profile_dir")
      [ "$profile_name" = node_modules ] && continue
      if ANCHORLAW_PKG="$profile_dir/package.json" ANCHORLAW_BUNDLE="$BUNDLE" "$PY" -c "import json,os,sys;d=json.load(open(os.environ['ANCHORLAW_PKG']));sys.exit(0 if os.environ['ANCHORLAW_BUNDLE'] in d.get('dsh',{}).get('profile',{}).get('bundles',[]) else 1)" 2>/dev/null; then
        SELECTED="$SELECTED $profile_name"
      fi
    done
    if [ -n "$SELECTED" ]; then
      ok "bundle '$BUNDLE' selected in profile(s):$SELECTED"
    else
      bad "bundle '$BUNDLE' not selected in any profile — run scripts/install.sh"
    fi
    if [ -d "$DSH_HOME/.agent-presets/anchorlaw" ]; then
      warn "legacy preset dir still present (read by nothing, safe to delete)"
    fi
    SKILL_COUNT=$(find "$DSH_HOME/skills" -maxdepth 1 -type d -name 'anchor-*' 2>/dev/null | wc -l | tr -d ' ')
    if [ "$SKILL_COUNT" -ge 11 ]; then
      ok "user skills: $SKILL_COUNT anchor-* directories"
    elif [ "$DSH_REQUIRE_USER_SKILLS" = 1 ]; then
      bad "user skills: only $SKILL_COUNT anchor-* directories (DSH_REQUIRE_USER_SKILLS=1 requires 11)"
    else
      warn "user skills: only $SKILL_COUNT anchor-* directories — a bundle-only deploy is legal, pass DSH_REQUIRE_USER_SKILLS=1 to require them"
    fi
  fi
fi

# ── 5. plugin tool schemas ─────────────────────────────────────────────────
if should_run 5; then
  section 5 plugin tool schemas
  run_gate js "$SRC/tests/check_plugin_schema.mjs" || bad "plugin tool schemas not compiled JSON Schema"
fi

# ── 6. preset row resolvability（fail-closed）───────────────────────────────
if should_run 6; then
  section 6 preset row resolvability
  rc=0
  run_gate js "$SRC/tests/audit_preset_rows.mjs" || rc=$?
  if [ "$rc" -eq 2 ]; then
    if [ "$DSH_SKIP_PRESET_AUDIT" = 1 ]; then
      warn "preset audit could not run — gap explicitly accepted (DSH_SKIP_PRESET_AUDIT=1)"
    else
      bad "preset audit could not run (set DSH_CHECKOUT, or DSH_SKIP_PRESET_AUDIT=1 to accept the gap)"
    fi
  elif [ "$rc" -ne 0 ]; then
    bad "unresolvable preset row(s) — upstream renamed or removed a plugin"
  fi
fi

# ── 7. prompt variable resolvability（fail-closed）─────────────────────────
if should_run 7; then
  section 7 prompt variable resolvability
  rc=0
  run_gate js "$SRC/tests/audit_prompt_variables.mjs" || rc=$?
  if [ "$rc" -eq 2 ]; then
    if [ "$DSH_SKIP_PROMPT_VAR_AUDIT" = 1 ]; then
      warn "prompt-variable audit could not run — gap explicitly accepted (DSH_SKIP_PROMPT_VAR_AUDIT=1)"
    else
      bad "prompt-variable audit could not run (set DSH_CHECKOUT, or DSH_SKIP_PROMPT_VAR_AUDIT=1 to accept the gap)"
    fi
  elif [ "$rc" -ne 0 ]; then
    bad "unregistered prompt variable in the preset template — a session would fail to assemble"
  fi
fi

# ── 8. known-regression guards（fail-closed，无 skip 开关）───────────────────
if should_run 8; then
  section 8 known-regression guards
  rc=0
  run_gate js "$SRC/tests/audit_known_regressions.mjs" || rc=$?
  if [ "$rc" -eq 2 ]; then
    bad "a guarded file is missing — cannot judge regressions"
  elif [ "$rc" -ne 0 ]; then
    bad "a previously fixed defect is back — see the REGRESS lines above"
  fi
fi

echo ""
if [ "$fail" -eq 0 ]; then echo "== ALL CHECKS PASSED =="; else echo "== CHECKS FAILED =="; fi
exit $fail
