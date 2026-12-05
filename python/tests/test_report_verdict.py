# -*- coding: utf-8 -*-
"""report 的判定门禁（issue #3）：零文件被解析时不得给出健康结论。

结构级守卫在 dsh/tests/audit_known_regressions.mjs（`NO_SCAN` 是否还在源码里）；
本文件守**行为**：真实跑一遍 `report`，确认输出不是假绿，且正常项目仍报计数。
"""
import argparse

from anchorlaw import cli


def _run_report(monkeypatch, cwd):
    monkeypatch.chdir(cwd)
    cli._cmd_report(argparse.Namespace(command="report", path="."))


def test_no_scannable_files_reports_no_scan(tmp_path, monkeypatch, capsys):
    """纯 Rust 目录：一个 .py 都没有 → 必须说「没扫到东西」，而不是 Code healthy。"""
    (tmp_path / ".anchorlaw").mkdir()
    (tmp_path / "main.rs").write_text(
        '// @anchor.test("x", source="probe:1")\n', encoding="utf-8"
    )
    _run_report(monkeypatch, tmp_path)
    out = capsys.readouterr().out

    assert "[NO SCAN]" in out
    assert "no scannable files" in out
    assert "not a health verdict" in out
    assert "across 0 files" in out
    # 关键判据：不得出现健康结论
    assert "[PASS] Code healthy" not in out


def test_python_project_still_reports_counts(tmp_path, monkeypatch, capsys):
    """有 .py 被真的解析时，结论必须带证据计数。"""
    (tmp_path / ".anchorlaw").mkdir()
    (tmp_path / "ok.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    _run_report(monkeypatch, tmp_path)
    out = capsys.readouterr().out

    assert "across 1 files" in out
    assert "[NO SCAN]" not in out
    assert ("[PASS] Code healthy" in out) or ("[INFO]" in out)


def test_clean_file_still_counts_as_scanned(tmp_path, monkeypatch, capsys):
    """A file with no findings is still a scanned file.

    2026-12-05: `scan_directory` keeps only files that produced a pattern, so the
    count meant "files WITH findings"; a directory holding a single `x = 1` file
    reported `[NO SCAN] no scannable files` — the very false green this module
    exists to prevent, inverted.
    """
    (tmp_path / ".anchorlaw").mkdir()
    (tmp_path / "clean.py").write_text("x = 1\n", encoding="utf-8")
    _run_report(monkeypatch, tmp_path)
    out = capsys.readouterr().out

    assert "[NO SCAN]" not in out
    assert "across 1 files" in out
    # Not asserting the PASS wording: noise cards written by sibling tests leak into
    # export_summary() and flip the verdict to [INFO]. The invariant here is the count.
