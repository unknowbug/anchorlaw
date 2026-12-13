# -*- coding: utf-8 -*-
"""两个 CLI 必须对"扫了几个文件"给同一个答案。

`len(results)` 是"产生了 finding 的文件数"，不是"扫描的文件数"：全干净的项目
得到 `{}`，于是 `across 0 files` 看起来像"什么都没分析"——正是本仓库反复追的
假绿形态。`anchorlaw` 的 CLI 在 0.27.2 修过，`anchorlaw-scanner` 的 CLI 漏了
（2026-12-13 在 DSH 0.3.0-rc.1 自检里发现：自扫打印 `across 0 files`）。
"""
import re
import subprocess
import sys

import pytest


def _run(*argv):
    return subprocess.run(
        [sys.executable, "-m", *argv],
        capture_output=True, text=True, timeout=120,
    )


def _across(output):
    match = re.search(r"across (\d+) files", output)
    assert match, f"no 'across N files' line in output:\n{output}"
    return int(match.group(1))


@pytest.fixture()
def clean_project(tmp_path):
    """A project with no findings at all — scan_directory returns {} for it.

    A private function is skipped by the MISSING_ANCHOR rule, so this file yields
    zero patterns while still being a file the scan must count.
    """
    (tmp_path / "a.py").write_text("def _helper():\n    return 1\n", encoding="utf-8")
    return tmp_path


def test_scanner_check_counts_clean_files(clean_project):
    result = _run("anchorlaw_scanner", "check", str(clean_project))
    assert _across(result.stdout) == 1, result.stdout


def test_anchorlaw_check_counts_clean_files(clean_project):
    result = _run("anchorlaw.cli", "check", str(clean_project))
    assert _across(result.stdout) == 1, result.stdout


def test_both_clis_agree_on_scanned_count(clean_project):
    """Two CLIs, one answer. They drifted once; they must not drift again."""
    scanner = _across(_run("anchorlaw_scanner", "check", str(clean_project)).stdout)
    anchorlaw = _across(_run("anchorlaw.cli", "check", str(clean_project)).stdout)
    assert scanner == anchorlaw == 1


def test_scanner_report_says_no_scan_when_nothing_parsable(tmp_path):
    """An empty scan range must not read as a healthy verdict."""
    (tmp_path / "x.rs").write_text("fn main() {}\n", encoding="utf-8")
    result = _run("anchorlaw_scanner", "report", str(tmp_path))
    assert "[NO SCAN]" in result.stdout
    assert "[PASS]" not in result.stdout


def test_scanner_report_counts_files_in_pass_verdict(clean_project):
    result = _run("anchorlaw_scanner", "report", str(clean_project))
    assert "[PASS]" in result.stdout
    assert "1 file(s) scanned" in result.stdout
