#!/usr/bin/env python3
"""Run cache experiments and summarize hardware-aware recommendations."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "cachetrace"
GEN = ROOT / "tools" / "generate_trace.py"


def parse_metrics(output: str) -> dict[str, str]:
    metrics: dict[str, str] = {}
    for line in output.splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        metrics[key.strip()] = value.strip()
    return metrics


def run_one(pattern: str, args: argparse.Namespace, tmpdir: Path) -> dict[str, str]:
    trace = tmpdir / f"{pattern}.trace"
    subprocess.run(
        [
            "python3",
            str(GEN),
            "--pattern",
            pattern,
            "--rows",
            str(args.rows),
            "--cols",
            str(args.cols),
            "--count",
            str(args.count),
            "--out",
            str(trace),
        ],
        check=True,
    )
    proc = subprocess.run(
        [
            str(BIN),
            "--sets",
            str(args.sets),
            "--ways",
            str(args.ways),
            "--line-size",
            str(args.line_size),
            str(trace),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    metrics = parse_metrics(proc.stdout)
    metrics["Pattern"] = pattern
    return metrics


def hit_rate(metrics: dict[str, str]) -> float:
    return float(metrics["Hit rate"].rstrip("%"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sets", type=int, default=64)
    parser.add_argument("--ways", type=int, default=4)
    parser.add_argument("--line-size", type=int, default=64)
    parser.add_argument("--rows", type=int, default=128)
    parser.add_argument("--cols", type=int, default=128)
    parser.add_argument("--count", type=int, default=4096)
    args = parser.parse_args()

    if not BIN.exists():
        raise SystemExit("cachetrace binary not found; run `make` first")

    with tempfile.TemporaryDirectory() as td:
        tmpdir = Path(td)
        results = [run_one(pattern, args, tmpdir) for pattern in ["row-major", "col-major", "strided", "random"]]

    print("pattern,accesses,misses,hit_rate,evictions,writebacks")
    for item in results:
        print(
            ",".join(
                [
                    item["Pattern"],
                    item["Accesses"],
                    item["Misses"],
                    item["Hit rate"],
                    item["Evictions"],
                    item["Writebacks"],
                ]
            )
        )

    best = max(results, key=hit_rate)
    worst = min(results, key=hit_rate)
    delta = hit_rate(best) - hit_rate(worst)
    print()
    print(f"Recommendation: favor {best['Pattern']} access when possible.")
    print(f"Observed locality gap: {delta:.2f} percentage points between best and worst patterns.")
    if worst["Pattern"] in {"col-major", "strided"}:
        print("Consider loop interchange, blocking, or data-layout changes to improve spatial locality.")
    if int(worst["Evictions"]) > 0:
        print("Evictions indicate working-set pressure; test larger caches, higher associativity, or smaller tiles.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
