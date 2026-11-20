#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Run a skill's eval cases or trigger tests with headless Claude Code.

Each run copies the fixture to a temp folder, installs every repo skill from the chosen
version into its .claude/skills/, and runs `claude -p` with user skills and CLAUDE.md files
turned off. The global CLAUDE.md and rules/ from that version are passed as an appended system prompt.

Usage:
  run_evals.py SKILL                  evaluate the working tree
  run_evals.py SKILL --ref HEAD       evaluate a committed version
  run_evals.py SKILL --triggers       run triggers.json instead of cases.json
  run_evals.py SKILL --case ID --repeat 3 --model sonnet
"""

import argparse
import glob
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
EVALS = REPO / "evals"
INSTALLED = Path.home() / ".claude" / "skills"
EXTRA_SKILLS = ["humanizer", "writing-for-agents"]
ALLOWED_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "Skill", "Agent", "TodoWrite",
                 "Bash(git *)", "Bash(bash *)", "Bash(uv *)", "Bash(python3 *)", "Bash(ls *)", "Bash(cat *)",
                 "Bash(mkdir *)", "Bash(find *)", "Bash(grep *)", "Bash(sed *)", "Bash(make *)", "Bash(cmake *)",
                 "Bash(ctest *)", "Bash(npm *)", "Bash(npx *)", "Bash(pytest *)", "Bash(cargo *)", "Bash(go *)"]


def sh(cmd: list[str] | str, cwd: Path, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str), capture_output=True, text=True,
                          stdin=subprocess.DEVNULL, **kwargs)


def export_version(ref: str | None, dest: Path) -> str:
    """Copy skills/ and global/ from REF or the working tree into dest. Return a label."""
    if ref is None:
        shutil.copytree(REPO / "skills", dest / "skills")
        shutil.copytree(REPO / "global", dest / "global")
        return "worktree"
    archive = subprocess.run(["git", "archive", ref, "skills", "global"], cwd=REPO, capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(dest)], input=archive.stdout, check=True)
    return sh(["git", "rev-parse", "--short", ref], REPO).stdout.strip()


def global_rules(version: Path) -> Path:
    """Join global/CLAUDE.md and global/rules/*.md into one prompt file."""
    parts = [version / "global" / "CLAUDE.md", *sorted((version / "global" / "rules").glob("*.md"))]
    joined = version / "global-rules.md"
    joined.write_text("\n\n".join(p.read_text() for p in parts if p.exists()))
    return joined


def prepare_workspace(fixture: Path | None, version: Path, setup: str | None) -> Path:
    work = Path(tempfile.mkdtemp(prefix="skill-eval-"))
    if fixture:
        shutil.copytree(fixture, work, dirs_exist_ok=True)
    skills_dir = work / ".claude" / "skills"
    shutil.copytree(version / "skills", skills_dir)
    for name in EXTRA_SKILLS:
        if (INSTALLED / name).exists():
            shutil.copytree((INSTALLED / name).resolve(), skills_dir / name, dirs_exist_ok=True)
    # Point installed-path references at this copy so scripts match the version under test
    for md in skills_dir.rglob("*.md"):
        text = md.read_text(errors="replace")
        if "~/.claude/skills/" in text:
            md.write_text(text.replace("~/.claude/skills/", f"{skills_dir}/"))
    sh(["git", "init", "-q"], work)
    # Keep the copied skills out of the fixture's history and out of the agent's view of the project
    (work / ".git" / "info" / "exclude").write_text(".claude/\n")
    if setup:
        setup = setup.replace("~/.claude/skills/", f"{skills_dir}/")
        result = sh(setup, work)
        if result.returncode != 0:
            raise RuntimeError(f"setup failed: {result.stderr.strip()}")
    sh("git add -A && git -c user.name=eval -c user.email=eval@localhost commit -qm 'Fixture' --allow-empty", work)
    return work


def run_claude(prompt: str, work: Path, rules: Path, model: str | None, max_turns: int, timeout: int,
               transcript: Path) -> dict:
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--no-session-persistence",
           "--setting-sources", "project,local", "--append-system-prompt-file", str(rules),
           "--max-turns", str(max_turns), "--permission-mode", "dontAsk", "--allowedTools", *ALLOWED_TOOLS]
    if model:
        cmd += ["--model", model]
    env = {**os.environ, "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1", "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    start = time.monotonic()
    try:
        proc = subprocess.run(cmd, cwd=work, capture_output=True, text=True, timeout=timeout, env=env,
                              stdin=subprocess.DEVNULL)
        stdout = proc.stdout
    except subprocess.TimeoutExpired as error:
        stdout = error.stdout.decode() if isinstance(error.stdout, bytes) else (error.stdout or "")
    transcript.write_text(stdout)

    skills, result = [], {}
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                if block.get("type") == "tool_use" and block.get("name") == "Skill":
                    skills.append(block["input"].get("skill", ""))
        elif event.get("type") == "result":
            result = event
    return {
        "seconds": round(time.monotonic() - start, 1),
        "cost_usd": result.get("total_cost_usd", 0.0),
        "turns": result.get("num_turns", 0),
        "subtype": result.get("subtype", "timeout"),
        "output": result.get("result", ""),
        "skills": skills,
    }


def single_match(work: Path, pattern: str) -> Path | None:
    matches = glob.glob(str(work / pattern))
    return Path(matches[0]) if len(matches) == 1 else None


def run_check(check: dict, work: Path, output: str, start_commits: int) -> tuple[bool, str]:
    kind = check["type"]
    if kind in ("exists", "contains", "absent"):
        path = single_match(work, check["path"])
        if path is None:
            return kind == "absent" and not glob.glob(str(work / check["path"])), f"{check['path']} not matched once"
        if kind == "exists":
            return True, ""
        found = re.search(check["pattern"], path.read_text(errors="replace"), re.IGNORECASE | re.MULTILINE)
        return (bool(found) if kind == "contains" else not found), f"{check['pattern']!r} in {path.name}"
    if kind == "command":
        result = sh(check["run"], work)
        return result.returncode == check.get("exit", 0), (result.stdout + result.stderr).strip()[-300:]
    if kind == "output":
        return bool(re.search(check["pattern"], output, re.IGNORECASE)), f"{check['pattern']!r} in final reply"
    if kind == "commits":
        count = int(sh(["git", "rev-list", "--count", "HEAD"], work).stdout.strip() or 0)
        return count - start_commits >= check.get("min", 1), f"{count - start_commits} new commits"
    return False, f"unknown check type {kind}"


def judge(rubric: str, work: Path, output: str, start: str, model: str | None) -> tuple[bool, str]:
    sh(["git", "add", "-A"], work)
    diff = sh(f"git log --oneline {start}..HEAD && git diff --cached --stat {start}", work).stdout
    files = sh(f"git diff --cached {start} | head -400", work).stdout
    prompt = (f"Grade this agent run against the rubric. Reply with PASS or FAIL on the first line, then one line why.\n\n"
              f"Rubric: {rubric}\n\nFinal reply:\n{output[-3000:]}\n\nChanges:\n{diff}\n{files}")
    cmd = ["claude", "-p", prompt, "--max-turns", "1", "--no-session-persistence", "--setting-sources", "project"]
    if model:
        cmd += ["--model", model]
    reply = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                           env={**os.environ, "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1"}).stdout.strip()
    return reply.upper().startswith("PASS"), reply.splitlines()[-1] if reply else "no judge reply"


def run_cases(skill: str, cases: list[dict], version: Path, args, out_dir: Path) -> list[dict]:
    runs = []
    for case in cases:
        if args.case and case["id"] != args.case:
            continue
        fixture = EVALS / skill / "fixtures" / case["fixture"] if case.get("fixture") else None
        for repeat in range(args.repeat):
            work = prepare_workspace(fixture, version, case.get("setup"))
            start_commits = int(sh(["git", "rev-list", "--count", "HEAD"], work).stdout.strip() or 0)
            start = sh(["git", "rev-parse", "HEAD"], work).stdout.strip()
            transcript = out_dir / f"{case['id']}-{repeat}.jsonl"
            run = run_claude(case["prompt"], work, global_rules(version), args.model,
                             case.get("max_turns", 60), case.get("timeout", 600), transcript)
            checks = []
            for check in case["checks"]:
                ok, detail = run_check(check, work, run["output"], start_commits)
                checks.append({"check": check, "passed": ok, "detail": detail})
            if case.get("judge"):
                ok, detail = judge(case["judge"], work, run["output"], start, args.judge_model)
                checks.append({"check": {"type": "judge"}, "passed": ok, "detail": detail})
            passed = all(c["passed"] for c in checks) and run["subtype"] == "success"
            print(f"{'PASS' if passed else 'FAIL'} {case['id']} #{repeat}  {run['seconds']}s  "
                  f"${run['cost_usd']:.2f}  {run['turns']} turns  {run['subtype']}")
            for c in checks:
                if not c["passed"]:
                    print(f"     {c['check']['type']}: {c['detail'][:200]}")
            runs.append({"case": case["id"], "repeat": repeat, "passed": passed, "checks": checks,
                         "transcript": transcript.name, **{k: run[k] for k in ("seconds", "cost_usd", "turns", "subtype")}})
            if args.keep:
                print(f"     kept {work}")
            else:
                shutil.rmtree(work, ignore_errors=True)
    return runs


def run_triggers(skill: str, triggers: dict, version: Path, args, out_dir: Path) -> list[dict]:
    runs = []
    prompts = [(p, True) for p in triggers.get("should", [])] + [(p, False) for p in triggers.get("should_not", [])]
    for index, (prompt, expected) in enumerate(prompts):
        work = prepare_workspace(None, version, None)
        run = run_claude(prompt, work, global_rules(version), args.model, 2, 180,
                         out_dir / f"trigger-{index}.jsonl")
        fired = skill in run["skills"]
        passed = fired == expected
        print(f"{'PASS' if passed else 'FAIL'} {'should' if expected else 'should not'} fire: {prompt}")
        runs.append({"case": f"trigger-{index}", "repeat": 0, "passed": passed, "prompt": prompt,
                     "expected": expected, "fired": fired, **{k: run[k] for k in ("seconds", "cost_usd", "turns")}})
        shutil.rmtree(work, ignore_errors=True)
    return runs


def summarize(runs: list[dict]) -> dict:
    if not runs:
        return {"pass_rate": 0.0}
    return {
        "pass_rate": round(sum(r["passed"] for r in runs) / len(runs), 3),
        "median_seconds": statistics.median(r["seconds"] for r in runs),
        "median_cost_usd": round(statistics.median(r["cost_usd"] for r in runs), 4),
        "median_turns": statistics.median(r["turns"] for r in runs),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill")
    parser.add_argument("--ref", help="git ref to evaluate instead of the working tree")
    parser.add_argument("--case", help="run one case by id")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--triggers", action="store_true")
    parser.add_argument("--model", help="model for the runs")
    parser.add_argument("--judge-model", default="sonnet")
    parser.add_argument("--keep", action="store_true", help="keep workspaces for inspection")
    args = parser.parse_args()

    source = EVALS / args.skill / ("triggers.json" if args.triggers else "cases.json")
    if not source.exists():
        print(f"{source.relative_to(REPO)} missing. See .claude/skills/skill-audit/evals.md", file=sys.stderr)
        return 2
    spec = json.loads(source.read_text())

    with tempfile.TemporaryDirectory(prefix="skill-version-") as tmp:
        version = Path(tmp)
        label = export_version(args.ref, version)
        if not (version / "skills" / args.skill).exists() and not args.triggers:
            print(f"skill {args.skill} not found in {label}", file=sys.stderr)
            return 2
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        kind = "triggers" if args.triggers else "cases"
        out_dir = EVALS / "results" / args.skill / f"{stamp}-{kind}-{label}"
        out_dir.mkdir(parents=True)
        runner = run_triggers if args.triggers else run_cases
        runs = runner(args.skill, spec, version, args, out_dir)

    commit = sh(["git", "rev-parse", "--short", "HEAD"], REPO).stdout.strip()
    result = {"skill": args.skill, "kind": kind, "ref": label, "commit": commit, "model": args.model,
              "summary": summarize(runs), "runs": runs}
    result_file = out_dir.with_suffix(".json")
    result_file.write_text(json.dumps(result, indent=2))
    s = result["summary"]
    print(f"\npass rate {s['pass_rate']:.0%}  median {s.get('median_seconds', 0)}s  "
          f"${s.get('median_cost_usd', 0):.2f}  {s.get('median_turns', 0)} turns")
    print(f"result {result_file.relative_to(REPO)}")
    return 0 if s["pass_rate"] == 1.0 else 1


if __name__ == "__main__":
    sys.exit(main())
