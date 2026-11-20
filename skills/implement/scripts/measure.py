#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Run the metric commands in a feature metrics.md and record the results.

Target units decide what gets measured:
  ns, us, ms, s       wall-clock time of the command
  KB, MB, GB          peak resident memory of the command
  anything else       the last number the command prints to stdout

Exits 1 when a metric misses its target or regresses past its tolerance
against the previous result for the same name.
"""

import argparse
import os
import re
import statistics
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

TIME_UNITS = {"ns": 1e-6, "us": 1e-3, "ms": 1.0, "s": 1000.0}
MEMORY_UNITS = {"KB": 1.0, "MB": 1024.0, "GB": 1024.0 * 1024.0}
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def parse_table(lines: list[str], heading: str) -> tuple[list[dict], int]:
    """Return rows of the first table under a heading and the line index after it."""
    rows, header, end = [], None, -1
    in_section = False
    for i, line in enumerate(lines):
        if line.startswith("## "):
            if in_section and header:
                break
            in_section = line.strip() == f"## {heading}"
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
        elif not set("".join(cells)) <= set("-: "):
            rows.append(dict(zip(header, cells)))
        end = i + 1
    return rows, end


def parse_target(text: str) -> tuple[str, float, str]:
    match = re.match(r"\s*(<=|>=|<|>)\s*(-?\d+(?:\.\d+)?)\s*(\S*)", text)
    if not match:
        raise ValueError(f"cannot parse target {text!r}. Use a form like '< 50 ms'")
    op, value, unit = match.groups()
    return op, float(value), unit


def run_once(command: str, unit: str) -> float:
    start = time.perf_counter()
    proc = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    _, status, usage = os.wait4(proc.pid, 0)
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    proc.returncode = os.waitstatus_to_exitcode(status)
    stdout = proc.stdout.read()
    stderr = proc.stderr.read()
    if proc.returncode != 0:
        raise RuntimeError(f"`{command}` exited {proc.returncode}\n{stderr.strip()}")
    if unit in TIME_UNITS:
        return elapsed_ms / TIME_UNITS[unit]
    if unit in MEMORY_UNITS:
        # ru_maxrss is in KB on Linux
        return usage.ru_maxrss / MEMORY_UNITS[unit]
    numbers = NUMBER.findall(stdout)
    if not numbers:
        raise RuntimeError(f"`{command}` printed no number to stdout")
    return float(numbers[-1])


def meets(op: str, value: float, target: float) -> bool:
    return {"<": value < target, "<=": value <= target, ">": value > target, ">=": value >= target}[op]


def regressed(op: str, value: float, previous: float, tolerance: float) -> bool:
    if op.startswith("<"):
        return value > previous * (1 + tolerance)
    return value < previous * (1 - tolerance)


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "-"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("metrics", type=Path, help="path to a feature metrics.md")
    parser.add_argument("--name", help="measure only this metric")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--warmup", type=int, default=1)
    parser.add_argument("--dry-run", action="store_true", help="print results without writing them")
    args = parser.parse_args()

    lines = args.metrics.read_text().splitlines()
    targets, _ = parse_table(lines, "Targets")
    results, results_end = parse_table(lines, "Results")
    if results_end < 0:
        print(f"{args.metrics}: no Results table", file=sys.stderr)
        return 2

    new_rows, failed = [], False
    for row in targets:
        name = row.get("name", "")
        if args.name and name != args.name:
            continue
        command = row.get("command", "").strip("`")
        op, target, unit = parse_target(row.get("target", ""))
        tolerance = float(row.get("tolerance", "10%").rstrip("%") or 10) / 100.0
        try:
            for _ in range(args.warmup):
                run_once(command, unit)
            values = [run_once(command, unit) for _ in range(args.runs)]
        except RuntimeError as error:
            print(f"FAIL {name}: {error}")
            failed = True
            continue

        median = statistics.median(values)
        best = min(values) if op.startswith("<") else max(values)
        previous = [r for r in results if r.get("name") == name and r.get("status") != "error"]
        status = "pass" if meets(op, median, target) else "miss"
        if status == "pass" and previous:
            last = float(NUMBER.findall(previous[-1]["median"])[0])
            if regressed(op, median, last, tolerance):
                status = f"regressed from {last:g}"
        failed |= status != "pass"
        shown, best_shown = f"{median:.3g} {unit}".strip(), f"{best:.3g} {unit}".strip()
        print(f"{status.upper()} {name}: median {shown}, best {best_shown}, target {op} {target:g} {unit}".rstrip())
        new_rows.append(f"| {date.today()} | {git_commit()} | {name} | {shown} | {best_shown} | {args.runs} | {status} |")

    if new_rows and not args.dry_run:
        lines[results_end:results_end] = new_rows
        args.metrics.write_text("\n".join(lines) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
