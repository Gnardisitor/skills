#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Check code comments against the global comment rules.

Rules:
  dash        em or en dash in a comment
  semicolon   semicolon in a comment
  period      single phrase ending with a period
  banner      decorative line or section banner
  history     comment that describes past versions instead of the code now
  length      more than two comment lines in a row outside tests

Usage:
  lint_comments.py FILE...        check whole files
  lint_comments.py --diff REF     check lines added since REF, including uncommitted changes
"""

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

LINE_PREFIX = {
    "#": {".py", ".sh", ".bash", ".zsh", ".rb", ".pl", ".yaml", ".yml", ".toml", ".cmake", ".r", ".nix", ".ps1", ".mk"},
    "//": {".c", ".h", ".cc", ".cpp", ".hpp", ".cxx", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".go", ".rs", ".java",
           ".kt", ".swift", ".cs", ".qml", ".dart", ".scala", ".zig", ".php", ".glsl", ".frag", ".vert"},
    "--": {".sql", ".lua", ".hs"},
}
NAMED_FILES = {"Makefile": "#", "CMakeLists.txt": "#", "Dockerfile": "#", "justfile": "#"}
TEST_PATH = re.compile(r"(^|/)(tests?|spec|__tests__)/|(^|/)(test_|tst_)[^/]*$|_test\.[^/]+$|\.(test|spec)\.[^/]+$")
DIRECTIVE = re.compile(r"^(!|\s*(noqa|type:|pragma|eslint|prettier|nolint|clang-format|NOLINT|fmt:|pylint|mypy|ruff|"
                       r"SPDX|shellcheck|region|endregion)|\s*-\*-|/// ?(script)?$|requires-python|dependencies)")
BANNER = re.compile(r"([=\-*#~/_+])\1{3,}")
HISTORY = re.compile(r"\b(previously|used to|no longer|formerly|was changed|changed from|old version|fixed (a |the )?bug|"
                     r"bug ?fix|v\d+(\.\d+)*|refactored|added in|removed in)\b", re.IGNORECASE)


@dataclass
class Comment:
    path: str
    line: int
    text: str


def prefix_for(path: str) -> str | None:
    name = Path(path).name
    if name in NAMED_FILES:
        return NAMED_FILES[name]
    suffix = Path(path).suffix.lower()
    for prefix, suffixes in LINE_PREFIX.items():
        if suffix in suffixes:
            return prefix
    return None


def comment_text(code: str, prefix: str) -> str | None:
    stripped = code.strip()
    for opener in (prefix, "/*", "*") if prefix == "//" else (prefix,):
        if stripped.startswith(opener):
            return stripped[len(opener):].removesuffix("*/").strip()
    # Trailing comment, only when the code before it has no open string
    match = re.search(rf"\s{re.escape(prefix)}\s(.*)$", code)
    if match:
        before = code[:match.start()]
        if before.count('"') % 2 == 0 and before.count("'") % 2 == 0:
            return match.group(1).strip()
    return None


def check_text(comment: Comment) -> list[str]:
    text = comment.text
    findings = []
    if "—" in text or "–" in text:
        findings.append("dash")
    if ";" in text:
        findings.append("semicolon")
    if BANNER.search(text) or (text and not re.search(r"[A-Za-z0-9]", text)):
        findings.append("banner")
    if HISTORY.search(text):
        findings.append("history")
    if text.endswith(".") and not text.endswith("...") and ". " not in text.rstrip("."):
        findings.append("period")
    return findings


def check_blocks(path: str, comments: list[Comment], is_test: bool) -> list[tuple[Comment, str]]:
    if is_test:
        return []
    findings, block = [], []
    for comment in comments + [Comment(path, -10, "")]:
        if block and comment.line == block[-1].line + 1:
            block.append(comment)
            continue
        header = block and block[0].line <= 2
        if len(block) > 2 and not header:
            findings.append((block[0], f"length ({len(block)} lines)"))
        block = [comment]
    return findings


def lint(path: str, numbered_lines: list[tuple[int, str]]) -> list[str]:
    prefix = prefix_for(path)
    if prefix is None:
        return []
    comments = []
    for number, code in numbered_lines:
        text = comment_text(code, prefix)
        if text is None or DIRECTIVE.match(text) or (number == 1 and code.startswith("#!")):
            continue
        comments.append(Comment(path, number, text))
    out = [f"{c.path}:{c.line}: {rule}: {c.text}" for c in comments for rule in check_text(c)]
    out += [f"{c.path}:{c.line}: {rule}" for c, rule in check_blocks(path, comments, bool(TEST_PATH.search(path)))]
    return out


def added_lines(ref: str) -> dict[str, list[tuple[int, str]]]:
    diff = subprocess.run(["git", "diff", "--unified=0", "--no-color", ref], capture_output=True, text=True, check=True).stdout
    files, path, number = {}, None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = None if line.endswith("/dev/null") else line[6:]
        elif line.startswith("@@"):
            number = int(re.search(r"\+(\d+)", line).group(1))
        elif path and line.startswith("+"):
            files.setdefault(path, []).append((number, line[1:]))
            number += 1
    untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], capture_output=True, text=True).stdout
    for name in untracked.splitlines():
        files[name] = list(enumerate(Path(name).read_text(errors="replace").splitlines(), start=1))
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*")
    parser.add_argument("--diff", metavar="REF", help="check lines added since REF")
    args = parser.parse_args()

    if args.diff:
        sources = added_lines(args.diff)
    else:
        sources = {f: list(enumerate(Path(f).read_text(errors="replace").splitlines(), start=1)) for f in args.files}

    findings = [finding for path, lines in sources.items() for finding in lint(path, lines)]
    print("\n".join(findings) if findings else "no comment findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
