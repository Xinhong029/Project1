#!/usr/bin/env python3
"""Generate deterministic memory traces for cache experiments."""

from __future__ import annotations

import argparse
import random
from pathlib import Path


def emit_row_major(rows: int, cols: int, base: int, elem_size: int):
    for r in range(rows):
        for c in range(cols):
            yield "R", base + (r * cols + c) * elem_size, elem_size


def emit_col_major(rows: int, cols: int, base: int, elem_size: int):
    for c in range(cols):
        for r in range(rows):
            yield "R", base + (r * cols + c) * elem_size, elem_size


def emit_strided(count: int, base: int, elem_size: int, stride: int):
    for i in range(count):
        yield "R", base + i * stride * elem_size, elem_size


def emit_random(count: int, base: int, elem_size: int, span: int, seed: int):
    rng = random.Random(seed)
    for _ in range(count):
        slot = rng.randrange(span)
        op = "W" if rng.random() < 0.2 else "R"
        yield op, base + slot * elem_size, elem_size


def build_trace(args: argparse.Namespace):
    if args.pattern == "row-major":
        return emit_row_major(args.rows, args.cols, args.base, args.elem_size)
    if args.pattern == "col-major":
        return emit_col_major(args.rows, args.cols, args.base, args.elem_size)
    if args.pattern == "strided":
        return emit_strided(args.count, args.base, args.elem_size, args.stride)
    if args.pattern == "random":
        return emit_random(args.count, args.base, args.elem_size, args.span, args.seed)
    raise ValueError(f"unsupported pattern: {args.pattern}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pattern", choices=["row-major", "col-major", "strided", "random"], required=True)
    parser.add_argument("--rows", type=int, default=64)
    parser.add_argument("--cols", type=int, default=64)
    parser.add_argument("--count", type=int, default=4096)
    parser.add_argument("--stride", type=int, default=16)
    parser.add_argument("--span", type=int, default=4096)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--base", type=lambda x: int(x, 0), default=0x100000)
    parser.add_argument("--elem-size", type=int, default=4)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        f.write(f"# pattern={args.pattern}\n")
        for op, address, size in build_trace(args):
            f.write(f"{op} 0x{address:x} {size}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
