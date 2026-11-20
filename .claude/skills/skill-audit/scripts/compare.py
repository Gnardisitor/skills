#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# ///
"""Compare two eval result files and decide whether to keep the candidate.

Verdict:
  keep      pass rate higher, or equal with time, cost, and turns no worse than --tolerance
  revert    pass rate lower, or equal with a cost metric worse than --tolerance
  unclear   too few runs to tell, or metrics moved in both directions

Usage:
  compare.py BASELINE.json CANDIDATE.json [--tolerance 0.15]
"""

import argparse
import json
import sys
from pathlib import Path

COST_METRICS = ("median_seconds", "median_cost_usd", "median_turns")


def per_case(result: dict) -> dict[str, float]:
    cases: dict[str, list[bool]] = {}
    for run in result["runs"]:
        cases.setdefault(run["case"], []).append(run["passed"])
    return {case: sum(passes) / len(passes) for case, passes in cases.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--tolerance", type=float, default=0.15, help="allowed relative slowdown, default 0.15")
    args = parser.parse_args()

    base, cand = (json.loads(p.read_text()) for p in (args.baseline, args.candidate))
    if base["skill"] != cand["skill"]:
        print(f"different skills: {base['skill']} and {cand['skill']}", file=sys.stderr)
        return 2

    print(f"{'metric':<18}{'baseline':>12}{'candidate':>12}{'change':>10}")
    worse, better = [], []
    for metric in ("pass_rate", *COST_METRICS):
        b, c = base["summary"].get(metric), cand["summary"].get(metric)
        if b is None or c is None:
            continue
        change = (c - b) / b if b else 0.0
        print(f"{metric:<18}{b:>12.3g}{c:>12.3g}{change:>+10.0%}")
        if metric in COST_METRICS:
            if change > args.tolerance:
                worse.append(metric)
            elif change < -args.tolerance:
                better.append(metric)

    base_cases, cand_cases = per_case(base), per_case(cand)
    for case in sorted(base_cases.keys() | cand_cases.keys()):
        b, c = base_cases.get(case), cand_cases.get(case)
        if b != c:
            print(f"case {case}: {b if b is not None else '-'} -> {c if c is not None else '-'}")

    b_rate, c_rate = base["summary"]["pass_rate"], cand["summary"]["pass_rate"]
    runs = min(len(base["runs"]), len(cand["runs"]))
    if runs < 3:
        verdict, reason = "unclear", f"only {runs} runs, use --repeat 3 or more"
    elif c_rate > b_rate:
        verdict, reason = "keep", "pass rate went up"
    elif c_rate < b_rate:
        verdict, reason = "revert", "pass rate went down"
    elif worse and better:
        verdict, reason = "unclear", f"better {', '.join(better)}, worse {', '.join(worse)}"
    elif worse:
        verdict, reason = "revert", f"same pass rate, worse {', '.join(worse)}"
    elif better:
        verdict, reason = "keep", f"same pass rate, better {', '.join(better)}"
    else:
        verdict, reason = "unclear", "no measurable difference"
    print(f"\n{verdict}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
