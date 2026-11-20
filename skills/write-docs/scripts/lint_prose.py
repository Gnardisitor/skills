#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Check Markdown prose against the global writing rules.

Errors fail the run:
  dash          em or en dash, or a spaced double hyphen
  semicolon     semicolon in prose
  quote         curly quotes
  placeholder   unfilled {{...}} template placeholder
  guidance      leftover <!-- ... --> template guidance

Warnings are reported and fail only with --strict:
  word          stock AI word from the humanizer list
  phrase        filler, inflation, or chatbot phrase
  closer        closing summary heading or sentence
  long          sentence longer than --max-words

Code blocks, inline code, URLs, and the text inside links are skipped.

Usage:
  lint_prose.py PATH...           files or folders, folders are searched for *.md outside templates/
"""

import argparse
import re
import sys
from pathlib import Path

WORDS = [
    "additionally", "align with", "bolstered", "crucial", "deep dive", "delve", "delves", "delving", "enduring",
    "enhance", "enhances", "garner", "interplay", "intricate", "intricacies", "landscape", "meticulous",
    "meticulously", "pivotal", "seamless", "seamlessly", "showcase", "showcases", "showcasing", "tapestry",
    "testament", "underscore", "underscores", "vibrant", "leverage", "leverages", "utilize", "utilizes",
    "commence", "facilitate", "facilitates", "empower", "empowers", "streamline", "game-changer", "cutting-edge",
    "comprehensive", "holistic", "synergy", "paradigm", "realm", "embark", "navigate the", "unlock", "elevate",
]
PHRASES = [
    "it's worth noting", "it is worth noting", "it's important to note", "it is important to note",
    "plays a key role", "plays a crucial role", "stands as a testament", "setting the stage", "in today's",
    "let's dive", "let us dive", "i hope this helps", "let me know", "great question", "certainly!",
    "of course!", "here is a", "here's a", "as of my", "not only", "whether you're", "at its core",
    "the future looks bright", "in the world of", "when it comes to", "a wide range of", "a variety of",
]
CLOSER_HEADINGS = re.compile(r"^#+\s*(summary|conclusion|in summary|wrapping up|final thoughts|key takeaways|"
                             r"takeaways|tl;?dr|recap|closing thoughts)\s*$", re.IGNORECASE)
CLOSER_SENTENCE = re.compile(r"(^|[.!?]\s+)(in summary|in conclusion|to sum up|overall|ultimately|in short),",
                             re.IGNORECASE)
INLINE_CODE = re.compile(r"`[^`]*`")
LINK = re.compile(r"\]\([^)]*\)|<https?://[^>]*>|https?://\S+")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(\[])")
LIST_MARKER = re.compile(r"^\s*([-*+]|\d+\.)\s+")


def prose_lines(text: str):
    """Yield (line number, prose text) with code, comments, and link targets removed."""
    in_fence = False
    for number, raw in enumerate(text.splitlines(), start=1):
        if raw.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence or raw.startswith("    ") and not LIST_MARKER.match(raw):
            continue
        yield number, raw, LINK.sub("]", INLINE_CODE.sub("CODE", raw))


def frontmatter_end(lines: list[str]) -> int:
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], start=2):
            if line.strip() == "---":
                return i
    return 0


def lint_file(path: Path, max_words: int) -> tuple[list[str], list[str]]:
    text = path.read_text(errors="replace")
    skip_until = frontmatter_end(text.splitlines())
    errors, warnings = [], []
    paragraph: list[tuple[int, str]] = []

    def flush():
        joined = " ".join(t for _, t in paragraph)
        start = paragraph[0][0] if paragraph else 0
        for sentence in SENTENCE_END.split(joined):
            words = len(sentence.split())
            if words > max_words and "|" not in sentence:
                warnings.append(f"{path}:{start}: long: {words} words: {sentence[:70]}...")
        paragraph.clear()

    for number, raw, prose in prose_lines(text):
        if number <= skip_until:
            continue
        where = f"{path}:{number}"
        lower = prose.lower()
        if "<!--" in prose:
            errors.append(f"{where}: guidance: {prose.strip()[:80]}")
            continue
        if "{{" in prose:
            errors.append(f"{where}: placeholder: {prose.strip()[:80]}")
        if "—" in prose or "–" in prose or " -- " in prose:
            errors.append(f"{where}: dash: {prose.strip()[:80]}")
        if ";" in prose:
            errors.append(f"{where}: semicolon: {prose.strip()[:80]}")
        if re.search("[‘’“”]", prose):
            errors.append(f"{where}: quote: {prose.strip()[:80]}")
        for word in WORDS:
            if re.search(rf"\b{re.escape(word)}\b", lower):
                warnings.append(f"{where}: word: {word}")
        for phrase in PHRASES:
            if phrase in lower:
                warnings.append(f"{where}: phrase: {phrase}")
        if CLOSER_HEADINGS.match(prose.strip()) or CLOSER_SENTENCE.search(prose):
            warnings.append(f"{where}: closer: {prose.strip()[:80]}")

        stripped = prose.strip()
        if not stripped or stripped.startswith(("#", "|", ">")) or LIST_MARKER.match(prose):
            flush()
            if LIST_MARKER.match(prose):
                paragraph.append((number, LIST_MARKER.sub("", prose)))
                flush()
            continue
        paragraph.append((number, stripped))
    flush()
    return errors, warnings


def markdown_files(paths: list[str]) -> list[Path]:
    files = []
    for name in paths:
        path = Path(name)
        if path.is_dir():
            files += sorted(p for p in path.rglob("*.md") if not {".git", "templates"} & set(p.parts))
        elif path.exists():
            files.append(path)
        else:
            print(f"{name}: not found", file=sys.stderr)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--max-words", type=int, default=30)
    parser.add_argument("--strict", action="store_true", help="fail on warnings too")
    parser.add_argument("--errors-only", action="store_true", help="hide warnings")
    args = parser.parse_args()

    errors, warnings = [], []
    for path in markdown_files(args.paths):
        file_errors, file_warnings = lint_file(path, args.max_words)
        errors += file_errors
        warnings += file_warnings

    for line in errors:
        print(f"error   {line}")
    if not args.errors_only:
        for line in warnings:
            print(f"warning {line}")
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
