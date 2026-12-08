# -*- coding: utf-8 -*-
"""v0.28：可选依赖守卫的判定，以及生成目录不参与扫描。

§12 挑战结论：`try: import x` + `except ImportError: pass` 是**可选依赖守卫**——
什么都没被尝试、也没有失败需要处理，把它记成 swallowed-exception 是误报。
判据必须窄：只有 ImportError 家族 + try 首句是 import + 体只有 pass 才豁免。
"""
import pytest

from anchorlaw_scanner.scanner import iter_python_files, scan_file


def _scan(tmp_path, name, source):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")
    return scan_file(str(path))


def _labels(patterns):
    return [p.pattern_type.label for p in patterns]


def test_optional_import_guard_is_info_not_error(tmp_path):
    patterns = _scan(tmp_path, "mod.py", 
                     "try:\n    import ujson\nexcept ImportError:\n    pass\n")
    labels = _labels(patterns)
    assert "optional-import-guard" in labels
    assert "swallowed-exception" not in labels
    guard = [p for p in patterns if p.pattern_type.label == "optional-import-guard"][0]
    assert guard.effective_severity == "info"


def test_import_error_without_import_first_stays_error(tmp_path):
    patterns = _scan(tmp_path, "mod.py",
                     "try:\n    risky()\nexcept ImportError:\n    pass\n")
    assert "swallowed-exception" in _labels(patterns)
    assert "optional-import-guard" not in _labels(patterns)


def test_import_error_with_import_first_but_oserror_handler_stays_error(tmp_path):
    patterns = _scan(tmp_path, "mod.py",
                     "try:\n    import ujson\nexcept OSError:\n    pass\n")
    assert "swallowed-exception" in _labels(patterns)


def test_swallowed_pass_on_other_exception_stays_error(tmp_path):
    patterns = _scan(tmp_path, "mod.py",
                     "try:\n    import ujson\nexcept ValueError:\n    pass\n")
    assert "swallowed-exception" in _labels(patterns)


def test_generated_dirs_are_not_scanned(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "real.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    stale = tmp_path / "build" / "lib" / "pkg"
    stale.mkdir(parents=True)
    (stale / "copy.py").write_text("def f():\n    return 1\n", encoding="utf-8")

    scanned = {p.name for p in iter_python_files(str(tmp_path))}
    assert scanned == {"real.py"}


def test_project_under_hidden_ancestor_is_scanned(tmp_path):
    """A project living under a dot-directory must still be scanned.

    2026-12-08: scan_directory filtered on *absolute* path parts, so with
    TMPDIR=/home/x/.openclaw/tmp every scan returned {} and the suite only noticed
    when the temporary directory itself moved. Filtering must be relative to the
    scan root.
    """
    from anchorlaw_scanner.scanner import scan_directory

    hidden = tmp_path / ".openclaw" / "tmp" / "proj"
    hidden.mkdir(parents=True)
    (hidden / "a.py").write_text("def f():\n    return 1\n", encoding="utf-8")

    results = scan_directory(str(hidden))
    assert any("a.py" in key for key in results), "dot-ancestor project was skipped"


def test_hidden_file_at_root_is_still_skipped(tmp_path):
    """Relative filtering must not lose the original intent: dotfiles are skipped."""
    from anchorlaw_scanner.scanner import iter_python_files

    (tmp_path / ".hidden.py").write_text("def h():\n    return 1\n", encoding="utf-8")
    (tmp_path / "visible.py").write_text("def v():\n    return 1\n", encoding="utf-8")

    assert {p.name for p in iter_python_files(str(tmp_path))} == {"visible.py"}
