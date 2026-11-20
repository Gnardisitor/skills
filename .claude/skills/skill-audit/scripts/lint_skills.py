#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Static checks for every skill in skills/ and .claude/skills/.

Checks:
  frontmatter   name and description present, name matches folder
  builtin       name clashes with a Claude Code built-in command
  description   length limits, trigger wording for model-invoked skills
  size          SKILL.md over 500 lines
  link          relative link or ~/.claude/skills path that does not exist
  script        script without a shebang or failing --help
  prose         lint_prose.py errors in any .md file of the skill

Usage:
  lint_skills.py [SKILL_NAME...]   default: all skills
  lint_skills.py --json            machine-readable output for run_evals.py
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILL_DIRS = [REPO / "skills", REPO / ".claude" / "skills"]
PROSE_LINT = REPO / "skills" / "write-docs" / "scripts" / "lint_prose.py"
BUILTINS = {"init", "loop", "run", "code-review", "ultrareview", "verify", "debug", "design", "simplify", "security-review", "help", "clear", "compact",
            "config", "memory", "model", "agents", "hooks", "login", "logout", "doctor", "status", "cost", "resume",
            "skills", "plugin", "mcp", "permissions", "context", "export", "fast", "rewind", "update-config"}
LINK = re.compile(r"\]\(([^)#\s]+)")
HOME_PATH = re.compile(r"~/\.claude/skills/([\w-]+)/([\w./-]+)")


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    block = text[4:text.find("\n---", 4)]
    fields, key = {}, None
    for line in block.splitlines():
        match = re.match(r"^([\w-]+):\s*(.*)$", line)
        if match:
            key, value = match.groups()
            fields[key] = value.strip().strip("\"'|>")
        elif key and line.startswith(" "):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields


def check_skill(skill: Path) -> list[str]:
    findings = []
    skill_md = skill / "SKILL.md"
    if not skill_md.exists():
        return ["frontmatter: SKILL.md missing"]
    text = skill_md.read_text()
    meta = frontmatter(text)
    name, description = meta.get("name", ""), meta.get("description", "")
    user_only = meta.get("disable-model-invocation", "").lower() == "true"

    if not name or not description:
        findings.append("frontmatter: name or description missing")
    if name != skill.name:
        findings.append(f"frontmatter: name {name!r} differs from folder {skill.name!r}")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name or "-"):
        findings.append("frontmatter: name must be lowercase words joined by dashes")
    if name in BUILTINS:
        findings.append(f"builtin: /{name} is a Claude Code built-in")
    if len(description) > 1024:
        findings.append(f"description: {len(description)} chars, limit 1024")
    if user_only and len(description) > 200:
        findings.append("description: slash-only skill needs a one-line human summary under 200 chars")
    if not user_only and "use when" not in description.lower():
        findings.append("description: model-invoked skill should state triggers with 'Use when'")

    lines = text.count("\n")
    if lines > 500:
        findings.append(f"size: {lines} lines, move reference into sibling files")

    for md in skill.rglob("*.md"):
        if "templates" in md.parts:
            continue
        content = md.read_text()
        for target in LINK.findall(content):
            if not target.startswith(("http", "mailto")) and not (md.parent / target).exists():
                findings.append(f"link: {md.relative_to(skill)} -> {target}")
        for other, rest in HOME_PATH.findall(content):
            if not any((d / other / rest).exists() for d in SKILL_DIRS):
                findings.append(f"link: {md.relative_to(skill)} -> ~/.claude/skills/{other}/{rest}")

    for script in (skill / "scripts").glob("*") if (skill / "scripts").is_dir() else []:
        if not script.read_text(errors="replace").startswith("#!"):
            findings.append(f"script: {script.name} has no shebang")
            continue
        runner = ["uv", "run", "--script", str(script)] if script.suffix == ".py" else ["bash", "-n", str(script)]
        if script.suffix == ".py":
            runner.append("--help")
        result = subprocess.run(runner, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            findings.append(f"script: {script.name} failed: {result.stderr.strip()[:120]}")

    docs = [str(p) for p in skill.rglob("*.md") if "templates" not in p.parts]
    prose = subprocess.run(["uv", "run", "--script", str(PROSE_LINT), "--errors-only", *docs],
                           capture_output=True, text=True)
    findings += [f"prose: {line.removeprefix('error   ')}" for line in prose.stdout.splitlines() if line.startswith("error")]
    return findings


def all_skills() -> list[Path]:
    return sorted(p for d in SKILL_DIRS if d.is_dir() for p in d.iterdir() if p.is_dir())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    skills = [s for s in all_skills() if not args.names or s.name in args.names]
    report = {s.name: check_skill(s) for s in skills}
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for name, findings in report.items():
            print(f"{'ok  ' if not findings else 'FAIL'} {name}")
            for finding in findings:
                print(f"     {finding}")
    return 1 if any(report.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
