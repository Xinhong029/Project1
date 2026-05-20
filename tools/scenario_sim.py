#!/usr/bin/env python3
"""Simulate practical cache-use scenarios with documented resource estimates."""

from __future__ import annotations

import argparse
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "cachetrace"


@dataclass(frozen=True)
class Scenario:
    key: str
    name: str
    cache_sets: int
    cache_ways: int
    line_size: int
    resource_estimate: str
    cache_story: str


SCENARIOS: dict[str, Scenario] = {
    "gaming-pc": Scenario(
        key="gaming-pc",
        name="Personal home gaming PC",
        cache_sets=32768,
        cache_ways=16,
        line_size=64,
        resource_estimate=(
            "1 desktop CPU, 8-16 cores, 32 GB system RAM, 16-96 MB last-level CPU cache, "
            "1 gaming GPU, roughly 500-750 W peak system power."
        ),
        cache_story=(
            "Games reuse hot data every frame: physics state, entity lists, animation data, "
            "visibility data, and draw-call preparation. Cache helps most when these structures "
            "are walked sequentially or kept in compact arrays."
        ),
    ),
    "hpc-supercomputer": Scenario(
        key="hpc-supercomputer",
        name="HPC supercomputer scientific simulation",
        cache_sets=131072,
        cache_ways=16,
        line_size=64,
        resource_estimate=(
            "A Frontier-like supercomputer node has 1 AMD EPYC CPU and 4 AMD MI250X accelerators. "
            "A full Frontier-class system has thousands of nodes, more than 37,000 GPUs, and "
            "multi-petabyte memory across CPU DDR and GPU HBM."
        ),
        cache_story=(
            "Scientific codes often update huge grids or sparse matrices. Cache is used differently "
            "from gaming because each node repeatedly streams through subdomains, reuses neighbor cells, "
            "and exchanges boundary data with other nodes."
        ),
    ),
    "ai-gpu-company": Scenario(
        key="ai-gpu-company",
        name="Small AI company GPU compute node",
        cache_sets=65536,
        cache_ways=16,
        line_size=64,
        resource_estimate=(
            "4 data-center GPUs such as NVIDIA L40S-class cards, about 192 GB aggregate GPU memory, "
            "about 3.5 TB/s aggregate GPU memory bandwidth, and roughly 1.4 kW GPU power before CPU, "
            "storage, networking, and cooling overhead."
        ),
        cache_story=(
            "AI training and inference depend on moving tensor blocks efficiently. GPU caches, shared "
            "memory, VRAM bandwidth, and CPU-side data loaders all benefit from batched, coalesced, "
            "tile-friendly access patterns."
        ),
    ),
}


def generate_trace(scenario: str, out: Path) -> None:
    if scenario == "gaming-pc":
        generate_gaming_trace(out)
    elif scenario == "hpc-supercomputer":
        generate_hpc_trace(out)
    elif scenario == "ai-gpu-company":
        generate_ai_trace(out)
    else:
        raise ValueError(f"unknown scenario: {scenario}")


def generate_gaming_trace(out: Path) -> None:
    base = 0x10000000
    entity_base = base
    transform_base = base + 0x800000
    texture_table = base + 0x2000000
    with out.open("w", encoding="utf-8") as f:
        f.write("# gaming frame update: hot arrays plus scattered asset lookups\n")
        for frame in range(120):
            for entity in range(4096):
                f.write(f"R 0x{entity_base + entity * 64:x} 16\n")
                f.write(f"W 0x{transform_base + entity * 64:x} 16\n")
            for draw in range(2048):
                address = texture_table + ((draw * 131 + frame * 17) % 65536) * 64
                f.write(f"R 0x{address:x} 8\n")


def generate_hpc_trace(out: Path) -> None:
    base = 0x20000000
    current_grid = base
    next_grid = base + 0x40000000
    halo_buffer = base + 0x80000000
    nx = 384
    ny = 384
    elem_size = 8
    with out.open("w", encoding="utf-8") as f:
        f.write("# HPC stencil: grid update with neighbor reuse and halo exchange\n")
        for step in range(4):
            for y in range(1, ny - 1):
                for x in range(1, nx - 1):
                    center = (y * nx + x) * elem_size
                    f.write(f"R 0x{current_grid + center:x} 8\n")
                    f.write(f"R 0x{current_grid + center - elem_size:x} 8\n")
                    f.write(f"R 0x{current_grid + center + elem_size:x} 8\n")
                    f.write(f"R 0x{current_grid + center - nx * elem_size:x} 8\n")
                    f.write(f"R 0x{current_grid + center + nx * elem_size:x} 8\n")
                    f.write(f"W 0x{next_grid + center:x} 8\n")
            for i in range(nx):
                f.write(f"R 0x{next_grid + i * elem_size:x} 8\n")
                f.write(f"W 0x{halo_buffer + (step * nx + i) * elem_size:x} 8\n")


def generate_ai_trace(out: Path) -> None:
    base = 0x30000000
    activation_tiles = base
    weights = base + 0x40000000
    embedding_table = base + 0x80000000
    with out.open("w", encoding="utf-8") as f:
        f.write("# AI compute: tiled tensor passes plus random embedding lookups\n")
        for batch in range(64):
            for tile in range(1024):
                f.write(f"R 0x{weights + tile * 256:x} 64\n")
                f.write(f"R 0x{activation_tiles + (batch * 1024 + tile) * 256:x} 64\n")
                f.write(f"W 0x{activation_tiles + (batch * 1024 + tile) * 256 + 128:x} 64\n")
            for token in range(512):
                address = embedding_table + ((token * 4099 + batch * 131) % 262144) * 64
                f.write(f"R 0x{address:x} 16\n")


def parse_metrics(output: str) -> dict[str, str]:
    metrics: dict[str, str] = {}
    for line in output.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            metrics[key.strip()] = value.strip()
    return metrics


def run_cachetrace(trace: Path, scenario: Scenario) -> dict[str, str]:
    proc = subprocess.run(
        [
            str(BIN),
            "--sets",
            str(scenario.cache_sets),
            "--ways",
            str(scenario.cache_ways),
            "--line-size",
            str(scenario.line_size),
            str(trace),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    return parse_metrics(proc.stdout)


def print_report(scenario: Scenario, metrics: dict[str, str]) -> None:
    print(f"Scenario: {scenario.name}")
    print(f"Estimated resources: {scenario.resource_estimate}")
    print(f"Cache model: {scenario.cache_sets} sets, {scenario.cache_ways} ways, {scenario.line_size} B lines")
    print(f"How cache is used: {scenario.cache_story}")
    print()
    print("Simulation result")
    for key in ["Accesses", "Reads", "Writes", "Hits", "Misses", "Hit rate", "Evictions", "Writebacks"]:
        print(f"{key}: {metrics[key]}")
    print()
    print("Interpretation:")
    print(interpret(scenario.key, metrics))


def interpret(scenario: str, metrics: dict[str, str]) -> str:
    hit_rate = float(metrics["Hit rate"].rstrip("%"))
    evictions = int(metrics["Evictions"])
    if scenario == "gaming-pc":
        return (
            "Higher hit rate means frame-update data is staying near the CPU. If misses rise, "
            "use compact arrays, reduce pointer chasing, and batch work by component or material."
        )
    if scenario == "hpc-supercomputer":
        return (
            "Stencil-style scientific code benefits from spatial locality and neighbor-cell reuse, "
            "but the working set is much larger than cache. Use tiling, domain decomposition, and "
            "communication/computation overlap to reduce memory and network stalls."
        )
    if scenario == "ai-gpu-company":
        pressure = "high" if hit_rate < 70.0 or evictions > 10000 else "moderate"
        return (
            f"Memory-locality pressure is {pressure}. Use batching, tensor tiling, pinned input "
            "pipelines, and coalesced memory access to reduce stalls before data reaches GPU kernels."
        )
    return "No interpretation available."


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=sorted(SCENARIOS), help="scenario to run")
    parser.add_argument("--all", action="store_true", help="run all scenarios")
    parser.add_argument("--keep-traces", action="store_true", help="write generated traces under traces/")
    args = parser.parse_args()

    if not BIN.exists():
        raise SystemExit("cachetrace binary not found; run `make` first")
    if not args.all and args.scenario is None:
        raise SystemExit("choose --scenario NAME or --all")

    selected = list(SCENARIOS) if args.all else [args.scenario]
    with tempfile.TemporaryDirectory() as td:
        tmpdir = Path(td)
        for index, key in enumerate(selected):
            scenario = SCENARIOS[key]
            trace = ROOT / "traces" / f"{key}.trace" if args.keep_traces else tmpdir / f"{key}.trace"
            trace.parent.mkdir(parents=True, exist_ok=True)
            generate_trace(key, trace)
            metrics = run_cachetrace(trace, scenario)
            if index > 0:
                print("\n" + "=" * 72 + "\n")
            print_report(scenario, metrics)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
