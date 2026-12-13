"""
anchorlaw-scanner CLI — scan Python code for defensive patterns,
with C++ @anchor annotation-extraction support (--lang cpp).

Usage:
    python -m anchorlaw_scanner check <path> [--lang cpp] [--no-recursive]
    python -m anchorlaw_scanner report <path>
"""

import argparse
import sys
from pathlib import Path
from typing import Optional


def _cpp_scan_file(file_path: str) -> list:
    """Extract and validate @anchor annotations from one C++ file."""
    from anchorlaw_scanner.cpp import scan_cpp_file
    return scan_cpp_file(file_path)


def _cpp_scan_dir(dir_path: str, recursive: bool, lang: str = "cpp") -> dict:
    """Extract and validate @anchor annotations from one comment-form language."""
    from anchorlaw_scanner.cpp import scan_cpp_file, CPP_EXTENSIONS, LANG_EXTENSIONS
    suffixes = LANG_EXTENSIONS.get(lang, CPP_EXTENSIONS)
    base = Path(dir_path)
    files = list(base.rglob("*")) if recursive else list(base.iterdir())
    results = {}
    for f in files:
        if not f.is_file() or f.suffix.lower() not in suffixes:
            continue
        # Relative parts only: an absolute path check skipped the entire tree whenever an
        # ancestor was a dot-directory (2026-12-08, same defect as scan_directory's).
        try:
            relative = f.relative_to(base)
        except ValueError:
            relative = Path(f.name)
        if any(part.startswith(".") for part in relative.parts):
            continue
        results[str(f)] = scan_cpp_file(str(f))
    return results


def _print_cpp_results(results: dict) -> None:
    """Print C++ annotation-extraction results; exit 1 on invalid anchors."""
    from anchorlaw_scanner.cpp import summarize_cpp

    all_anchors = []
    for filepath, anchors in results.items():
        if not anchors:
            continue
        print(f"\n{'=' * 70}")
        print(f"FILE: {filepath}")
        print(f"{'=' * 70}")
        for a in anchors:
            all_anchors.append(a)
            status = "VALID" if a.valid else "INVALID: " + "; ".join(a.issues)
            print(f"  L{a.line_number} @anchor.{a.kind}(\"{a.description}\" "
                  f"source=\"{a.source}\") [{status}]")

    summary = summarize_cpp(all_anchors)
    print(f"\n{'-' * 70}")
    print(f"Total: {summary['total']} anchors (across {len(results)} files)")
    print(f"  test={summary['test']} idk={summary['idk']} "
          f"invalid={len(summary['invalid'])}")

    if summary["invalid"]:
        print("ERROR: invalid anchors (e.g. @anchor.test without source) "
              "must be fixed")
        sys.exit(1)


NO_SCAN = "[NO SCAN]"


def _scanned_count(path: Path, recursive: bool = True) -> int:
    """How many files the scan actually parsed.

    `len(results)` is the number of files that produced a finding, not the number
    scanned: a directory whose files are all clean yields `{}`, so `across 0 files`
    read like "nothing was analysed" — the false-green shape this repository keeps
    chasing (fixed in anchorlaw/cli.py in 0.27.2, missed here; 2026-12-13). Derive
    the count independently from the same iterator scan_directory uses.
    """
    from anchorlaw_scanner.scanner import iter_python_files

    if path.is_file():
        return 1 if path.suffix == ".py" else 0
    return sum(1 for _ in iter_python_files(str(path), recursive))


def _cmd_check(args):
    """Scan files/directories for defensive patterns (Python) or
    @anchor annotation-extraction (C++, --lang cpp)."""
    from anchorlaw_scanner.scanner import scan_file, scan_directory, summarize
    from anchorlaw_scanner.cpp import is_cpp_file

    path = Path(args.path)

    # C++: single file → annotation-extraction
    if path.is_file() and is_cpp_file(str(path)):
        _print_cpp_results({str(path): _cpp_scan_file(str(path))})
        return
    # Comment-form languages (C++/Go/Java/Rust): directory with --lang → annotation-extraction
    if path.is_dir() and args.lang != "python":
        _print_cpp_results(_cpp_scan_dir(str(path), recursive=not args.no_recursive, lang=args.lang))
        return

    if path.is_file():
        patterns = scan_file(str(path))
        results = {str(path): patterns}
    elif path.is_dir():
        results = scan_directory(str(path), recursive=not args.no_recursive)
    else:
        print(f"ERROR: path not found — {args.path}")
        sys.exit(1)

    total_patterns = 0
    for filepath, patterns in results.items():
        if not patterns:
            continue
        print(f"\n{'=' * 70}")
        print(f"FILE: {filepath}")
        print(f"{'=' * 70}")
        for p in patterns:
            print(f"\n{p.formatted}")
            total_patterns += 1

    print(f"\n{'-' * 70}")
    print(f"Total: {total_patterns} defensive patterns (across {_scanned_count(path, not args.no_recursive)} files)")

    all_patterns = []
    for patterns in results.values():
        all_patterns.extend(patterns)
    summary = summarize(all_patterns)
    sev = summary["by_severity"]
    print(f"By severity: ERR={sev['error']} WARN={sev['warning']} INFO={sev['info']}")

    if sev["error"] > 0:
        sys.exit(1)


def _cmd_report(args):
    """Generate comprehensive health report (Python defensive patterns)."""
    from anchorlaw_scanner.scanner import scan_file, scan_directory, summarize

    path = Path(args.path)
    if path.is_file():
        patterns = scan_file(str(path))
        results = {str(path): patterns}
    elif path.is_dir():
        results = scan_directory(str(path))
    else:
        print(f"ERROR: path not found — {args.path}")
        sys.exit(1)

    all_patterns = []
    for patterns in results.values():
        all_patterns.extend(patterns)
    scan_summary = summarize(all_patterns)

    print("=" * 60)
    print("  anchorlaw-scanner Code Health Report")
    print("=" * 60)

    print(f"\n[Scanner] {scan_summary['total']} findings")
    for sev in ("error", "warning", "info"):
        count = scan_summary["by_severity"].get(sev, 0)
        if count:
            print(f"   {sev}: {count}")

    print(f"\n   Pattern distribution:")
    for ptype, count in sorted(scan_summary["by_type"].items()):
        print(f"   - {ptype}: {count}")

    # Verdict
    print(f"\n[Diagnostic Verdict]:")
    errors = scan_summary["by_severity"].get("error", 0)
    warnings = scan_summary["by_severity"].get("warning", 0)

    scanned = _scanned_count(path)
    if scanned == 0:
        print(f"   {NO_SCAN} no scannable files — the scanner parses .py only")
    elif errors == 0 and warnings == 0:
        print(f"   [PASS] Code healthy — {scanned} file(s) scanned, no defensive patterns detected.")
    elif errors >= 5:
        print(f"   [WARN] Excessive defensive patterns — significant dishonest-defense signals.")
    else:
        print(f"   [INFO] Some defensive patterns found. Review and add @anchor.test or @anchor.i_dont_know anchors.")
        print(f"   Learn more: https://github.com/unknowbug/anchorlaw")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="anchorlaw-scanner",
        description="Defensive code pattern scanner for Python — Anchorlaw Protocol Level 1",
    )
    sub = parser.add_subparsers(dest="command", help="subcommand")

    p_check = sub.add_parser("check", help="Scan for defensive patterns")
    p_check.add_argument("path", help="File or directory path")
    p_check.add_argument("--lang", choices=["python", "cpp", "go", "java", "rust"], default="python",
                         help="Scan language: python (defensive patterns) or "
                              "comment-form (cpp/go/java/rust: @anchor annotation-extraction, Level 1). "
                              "The value selects that language's file extensions; it does not enable "
                              "P1-P6 detection for comment-form languages.")
    p_check.add_argument("--no-recursive", action="store_true",
                         help="Don't recursively scan subdirectories")

    p_report = sub.add_parser("report", help="Generate comprehensive health report")
    p_report.add_argument("path", help="File or directory path")

    return parser


def main(args: Optional[list] = None):
    parser = build_parser()
    args = parser.parse_args(args)

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {"check": _cmd_check, "report": _cmd_report}
    cmd_fn = commands.get(args.command)
    if cmd_fn:
        cmd_fn(args)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
