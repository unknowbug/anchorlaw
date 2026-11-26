# -*- coding: utf-8 -*-
"""注释式标注提取器（C++ / Go / Java）：scanner 识别 @anchor 注释式标注（语言无关的标注抽象）。

设计原则（通用协议性）：
- Anchor 是语言无关的概念：声明位置 + 验证载体。
- Python: 装饰器 @test(...)（运行时注册）
- TypeScript: JSDoc 注释（现有实现）
- C++ / Go / Java: 行注释 // @anchor.test(...) / // @anchor.idk(...)（§2.4/§13 v0.16 登记）
- 验证载体独立：通常是 probe/test binary（如 block_probe.cpp 对比参考实现输出）

本模块实现注释式语言文件的标注提取与格式验证（不做完整 AST 分析，
避免把协议 scanner 变成语言编译器）。
"""
import os
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

# 注释式标注语言源文件扩展名（C++ / Go / Java / Rust；Rust 自 v0.27 注册）
CPP_EXTENSIONS = {".cpp", ".cc", ".cxx", ".c", ".h", ".hpp", ".hh", ".hxx", ".go", ".java", ".rs"}

# 每种语言各自的扩展名集合。`--lang <x>` 按此过滤，而不是"只要不是 python 就全扫"——
# 否则 `--lang go` 会连 .cpp 一起提取，`--lang rust` 也无从表达。
# 协议 §2.4/§13 把它们统称 comment-form languages：声明位置相同，只有验证载体不同。
LANG_EXTENSIONS = {
    "cpp": {".cpp", ".cc", ".cxx", ".c", ".h", ".hpp", ".hh", ".hxx"},
    "go": {".go"},
    "java": {".java"},
    "rust": {".rs"},
}

# // @anchor.test("描述", source="trace:...") 或 // @anchor.idk("描述")
_ANCHOR_RE = re.compile(
    r"@anchor\.(?P<kind>test|idk)\s*\(\s*"
    r"(?P<desc>[\"'])(?P<description>.*?)(?P=desc)"
    r"(?P<rest>.*?)\)",
    re.DOTALL,
)

# source 字段：source="..." （test 必填）
_SOURCE_RE = re.compile(r'source\s*=\s*["\']([^"\']*)["\']')


@dataclass
class CppAnchor:
    """C++ 文件中提取出的一个 anchor 标注。"""
    kind: str            # "test" | "idk"
    description: str
    source: str          # 验证载体引用（probe/trace/文件）；test 必须提供
    file_path: str
    line_number: int
    valid: bool          # 格式是否合规（test 必须有 source）
    issues: List[str] = field(default_factory=list)


def is_cpp_file(path: str) -> bool:
    return os.path.splitext(path)[1].lower() in CPP_EXTENSIONS


def _comment_mask(line: str, in_block: bool) -> Tuple[List[bool], bool]:
    """Mark which characters of `line` sit inside a comment; report the block state.

    Anchor annotations are *comments*. A `@anchor.test(...)` that appears inside a
    string literal is somebody's data, not an annotation — and because `_ANCHOR_RE`
    matches a whole line, one string literal used to pair with a later quote and
    fabricate an anchor whose description was the code between them (observed:
    a line containing `line.contains("@anchor.test(")` yielded the anchor
    `') || line.contains('`).

    A small state machine (quotes with backslash escapes, `//`, `/* */`) builds a
    per-character mask so the caller can require the match to start inside a
    comment. Block-comment state carries across lines through `in_block`.
    """
    mask = [False] * len(line)
    in_string = False
    quote = ""
    in_comment = in_block
    i, n = 0, len(line)
    while i < n:
        ch = line[i]
        if in_string:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                in_string = False
            i += 1
            continue
        if in_comment:
            if in_block and line.startswith("*/", i):
                in_block = False
                in_comment = False
                i += 2
                continue
            if ch in ('"', "'"):
                # A quoted example inside a comment stays an example: treat it as a
                # string so `// see "@anchor.test("x")"` is documentation, not an
                # annotation. The annotation's own `@` sits before its description
                # quote, so a real `// @anchor.test("desc")` still matches.
                in_string = True
                quote = ch
                i += 1
                continue
            mask[i] = True
            i += 1
            continue
        if ch in ('"', "'"):
            in_string = True
            quote = ch
            i += 1
            continue
        if line.startswith("//", i):
            in_comment = True
            i += 2
            continue
        if line.startswith("/*", i):
            in_comment = True
            in_block = True
            i += 2
            continue
        i += 1
    return mask, in_block


def scan_cpp_file(file_path: str, source: Optional[str] = None) -> List[CppAnchor]:
    """扫描一个 C++ 文件，提取并校验 @anchor 标注。

    source 参数（可选）提供文件内容，避免重复读取。
    返回 CppAnchor 列表（含格式校验结果）。
    """
    if source is None:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
    lines = source.splitlines()

    anchors: List[CppAnchor] = []
    in_block = False
    # 逐行扫描（标注必须完整在一行内，或由调用方保证已合并）
    for i, line in enumerate(lines, 1):
        mask, in_block = _comment_mask(line, in_block)
        for m in _ANCHOR_RE.finditer(line):
            # Only an annotation that starts inside a comment counts; text inside a
            # string literal or in code is not an annotation (see _comment_mask).
            if m.start() >= len(mask) or not mask[m.start()]:
                continue
            kind = m.group("kind")
            description = m.group("description").strip()
            rest = m.group("rest")
            sm = _SOURCE_RE.search(rest)
            src = sm.group(1) if sm else ""

            issues: List[str] = []
            if not description:
                issues.append("description 为空")
            if kind == "test" and not src:
                issues.append("test 标注必须提供 source 字段（验证载体引用）")

            anchors.append(CppAnchor(
                kind=kind,
                description=description,
                source=src,
                file_path=file_path,
                line_number=i,
                valid=not issues,
                issues=issues,
            ))
    return anchors


def summarize_cpp(anchors: List[CppAnchor]) -> Dict:
    """C++ 标注汇总。"""
    summary = {
        "total": len(anchors),
        "test": sum(1 for a in anchors if a.kind == "test"),
        "idk": sum(1 for a in anchors if a.kind == "idk"),
        "invalid": [a for a in anchors if not a.valid],
    }
    return summary
