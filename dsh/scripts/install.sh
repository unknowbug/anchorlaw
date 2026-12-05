#!/usr/bin/env bash
# install.sh — 安装/同步的 POSIX 对等实现（与 install.ps1 六步同构，顺序不可换）
#
# 2026-12-05：宿主迁 Linux 后 pwsh 不再是前提。门禁修好只是一半——install.ps1 若跑不了，
# 就是"能验不能装"。JSON/YAML 手术全部委托 dsh_install_helper.py（避免 shell 引号地狱）。
#
# 六步：0 schema 门禁 → 1 bundle 校验 → 2 preset 行门禁 → 3 技能 → 4 逐 profile 选中 +
#       全局工具挂载 → 5 汇总。门禁不过就拒绝安装，不是装完再自检。
#
# 用法：
#   bash dsh/scripts/install.sh                  # 所有 profile
#   bash dsh/scripts/install.sh --profile web    # 单个 profile
#   bash dsh/scripts/install.sh --dry-run        # 只跑只读门禁并打印将要做什么
set -uo pipefail

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
SRC=$(dirname "$SCRIPT_DIR")
REPO=$(dirname "$SRC")
HELPER="$SCRIPT_DIR/dsh_install_helper.py"

DSH_HOME=$(printenv DSH_HOME || true)
[ -z "$DSH_HOME" ] && DSH_HOME="$HOME/.dsh"
USER_SKILLS="$DSH_HOME/skills"
PROFILES_DIR="$DSH_HOME/profiles"

PROFILE=""
DRY_RUN=0
while [ $# -gt 0 ]; do
  case "$1" in
    --profile) PROFILE=$2; shift 2 ;;
    --profile=*) PROFILE=$(printf %s "$1" | sed "s/^--profile=//"); shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) echo "usage: install.sh [--profile NAME] [--dry-run]"; exit 2 ;;
    *) echo "error: unknown argument: $1" >&2; exit 2 ;;
  esac
done

ok()   { echo "  OK $*"; }
warn() { echo "  WARN $*"; }
die()  { echo "  FAIL $*" >&2; exit 1; }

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
[ -z "$PY" ] && die "python3 not found"
# 补丁合并需要 PyYAML；提前检查，别等到写了一半才失败
"$PY" -c "import yaml" >/dev/null 2>&1 || die "PyYAML missing for $PY — install it ($PY -m pip install pyyaml)"

NODE=node
DSH_INSTALL_DIR_ENV=$(printenv DSH_INSTALL_DIR || true)
case "$DSH_INSTALL_DIR_ENV" in
  *app.asar*)
    EXE=$(printenv DSH_NODE_EXECUTABLE || true)
    if [ -n "$EXE" ] && [ -x "$EXE" ]; then NODE=$EXE; fi ;;
esac

run_helper() { "$PY" "$HELPER" "$@"; }
run_node() {
  if [ "$NODE" = node ]; then node "$@"; else ELECTRON_RUN_AS_NODE=1 "$NODE" "$@"; fi
}

echo "== Anchorlaw DSH bundle install =="
echo "bundle : $SRC"
echo "dshHome: $DSH_HOME"
[ "$DRY_RUN" = 1 ] && echo "mode   : dry-run (read-only gates, no writes)"

# ── 0. 插件工具 schema 门禁（写盘之前）────────────────────────────────────
run_node "$SRC/tests/check_plugin_schema.mjs" || die "plugin tool-schema check failed - refusing to mount global tools"

# ── 1. bundle 包校验 ─────────────────────────────────────────────────────
BUNDLE=$(run_helper bundle-name "$SRC/package.json") || die "cannot read bundle name"
VERSION=$("$PY" -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$SRC/package.json") || die "cannot read bundle version"
PATCH_REL=$("$PY" -c "import json,sys;print(json.load(open(sys.argv[1]))['dsh']['bundle']['patch'])" "$SRC/package.json") || die "bundle declares no dsh.bundle.patch"
[ -f "$SRC/$PATCH_REL" ] || die "bundle patch missing: $SRC/$PATCH_REL"
ok "bundle: $BUNDLE  version: $VERSION  patch: $PATCH_REL"

# ── 2. preset 行门禁（坏行"装得进去"，只会在建会话时炸）──────────────────
NODE_EXIT=0
run_node "$SRC/tests/audit_preset_rows.mjs" || NODE_EXIT=$?
if [ "$NODE_EXIT" -eq 2 ]; then
  warn "preset row gate could not run (no harness checkout) — continuing is unsafe; fix DSH_CHECKOUT first"
  die "preset row gate skipped - refusing to install"
elif [ "$NODE_EXIT" -ne 0 ]; then
  die "preset row gate failed - refusing to install"
fi

# ── 3. 技能 → 用户级全局根 ────────────────────────────────────────────────
if [ -d "$SRC/skills" ]; then
  if [ "$DRY_RUN" = 1 ]; then
    echo "  [dry-run] would copy $(find "$SRC/skills" -maxdepth 1 -type d -name "anchor-*" | wc -l | tr -d " ") anchor-* skills to $USER_SKILLS"
  else
    mkdir -p "$USER_SKILLS"
    cp -R "$SRC/skills/." "$USER_SKILLS/"
    COUNT=$(find "$USER_SKILLS" -maxdepth 1 -type d -name "anchor-*" | wc -l | tr -d " ")
    ok "user skills: $COUNT anchor-* directories at $USER_SKILLS"
  fi
fi

# ── 4. 逐 profile：选中 bundle + 全局工具挂载 ─────────────────────────────
TARGETS=""
if [ -n "$PROFILE" ]; then
  TARGETS=$PROFILE
else
  for profile_dir in "$PROFILES_DIR"/*/; do
    [ -f "$profile_dir/package.json" ] || continue
    name=$(basename "$profile_dir")
    [ "$name" = node_modules ] && continue
    TARGETS="$TARGETS $name"
  done
fi
[ -z "$TARGETS" ] && die "no DSH profile found under $PROFILES_DIR"

for name in $TARGETS; do
  profile_dir="$PROFILES_DIR/$name"
  [ -f "$profile_dir/package.json" ] || die "profile $name has no package.json"
  echo ""
  echo "  -- profile: $name"

  if [ "$DRY_RUN" = 1 ]; then
    echo "  [dry-run] would select $BUNDLE in $name and mount global tools"
    continue
  fi

  # desktop 由 Electron 独占，CLI 按名字拒绝 → 直接写同样三件套
  CLI=""
  if command -v dsh >/dev/null 2>&1; then CLI=dsh; fi
  if [ "$name" != desktop ] && [ -n "$CLI" ]; then
    dsh plugin --profile "$name" add "$SRC" || die "failed to install the bundle into profile $name"
    ok "bundle installed + selected via CLI"
  else
    run_helper select "$profile_dir/package.json" "$BUNDLE" || die "cannot update bundles list"
    run_helper link "$profile_dir" "$BUNDLE" "$SRC" || die "cannot link bundle into node_modules"
    if [ "$name" = desktop ]; then
      ok "bundle installed + selected directly (Electron-owned profile: the CLI refuses desktop)"
    else
      ok "bundle installed + selected directly (dsh CLI unavailable)"
    fi
  fi

  # 全局工具挂载：插件随 profile 走（baseUrl = profile 目录），兄弟 package.json 必需
  plugin_dir="$profile_dir/plugins/anchorlaw"
  mkdir -p "$plugin_dir"
  cp "$SRC/plugins/anchorlaw-tools.js" "$plugin_dir/anchorlaw-tools.js"
  run_helper manifest "$plugin_dir/package.json" "$VERSION" || die "cannot write plugin identity manifest"
  run_helper merge-patch "$profile_dir/cordis.patch.yml" || die "failed to merge profile patch"
  ok "global tools: $profile_dir/cordis.patch.yml (anchorlaw-tools-global)"
done

echo ""
if [ "$DRY_RUN" = 1 ]; then
  echo "dry-run complete: gates passed, nothing written"
else
  echo "Next: bash dsh/scripts/selfcheck.sh"
fi
