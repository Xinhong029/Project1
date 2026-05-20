# CacheTrace Lab

CacheTrace Lab is a small systems software project for studying how memory access patterns interact with CPU cache geometry. It includes a C cache simulator, Python trace generators, an analyzer, unit tests, and CI.

The project is designed for a CS graduate summer intern portfolio: it demonstrates low-level C programming, data structures, Python systems tooling, Linux-oriented command-line workflows, and hardware/software co-design reasoning.

## Why This Fits Systems Intern Roles

- **C systems programming:** implements a set-associative cache simulator with LRU replacement, dirty-line tracking, writebacks, and address decoding.
- **Data structures and algorithms:** uses cache sets, tag arrays, replacement state, streaming trace parsing, and per-access diagnostics.
- **Hardware/software co-design:** compares row-major, column-major, strided, and random access patterns against configurable cache sizes, line sizes, and associativity.
- **Python for systems tooling:** generates workloads, launches the C binary, parses metrics, and turns raw results into optimization recommendations.
- **Linux-style workflow:** builds with `make`, runs as a CLI, and validates through automated tests and GitHub Actions.

## Repository Layout

```text
.
├── src/                  # C simulator implementation
├── tools/                # Python trace generation and analysis
├── tests/                # Python integration tests
├── traces/               # Small checked-in example traces
├── docs/                 # Scenario assumptions and resource estimates
├── .github/workflows/    # CI
├── Makefile
└── README.md
```

## Quick Start

```bash
make
python3 tools/generate_trace.py --pattern row-major --rows 128 --cols 128 --out traces/row.trace
python3 tools/generate_trace.py --pattern col-major --rows 128 --cols 128 --out traces/col.trace

./cachetrace --sets 64 --ways 4 --line-size 64 traces/row.trace
./cachetrace --sets 64 --ways 4 --line-size 64 traces/col.trace

python3 tools/analyze_patterns.py --sets 64 --ways 4 --line-size 64
```

## Scenario Simulations

The project also includes practical use-case scenarios that explain how cache behavior matters differently across consumer, mining, and AI-compute environments.

```bash
make
python3 tools/scenario_sim.py --all
python3 tools/scenario_sim.py --scenario gaming-pc
python3 tools/scenario_sim.py --scenario hpc-supercomputer
python3 tools/scenario_sim.py --scenario ai-gpu-company
```

The scenarios are:

- **Personal home gaming PC:** cache helps keep per-frame game state, transforms, and draw-preparation data close to the CPU.
- **HPC supercomputer scientific simulation:** cache helps each node reuse grid cells and boundary data while working through large scientific arrays.
- **Small AI company GPU compute:** cache and memory locality matter in CPU data loaders and GPU-style tiled/coalesced tensor access.

See `docs/scenario_assumptions.md` for resource estimates and assumptions.

## Trace Format

Each trace line represents one memory operation:

```text
R 0x1000 4
W 0x1040 8
```

Fields:

- `R` or `W`: read or write
- address: hexadecimal or decimal byte address
- size: access size in bytes

Blank lines and lines beginning with `#` are ignored.

## Example Output

```text
Trace: traces/row.trace
Accesses: 4096
Reads: 4096
Writes: 0
Hits: 3840
Misses: 256
Hit rate: 93.75%
Evictions: 0
Writebacks: 0
Unaligned accesses: 0
Page crossings: 0
```

## Portfolio Story

This project can be described on a resume as:

> Built a C cache-trace simulator with configurable cache geometry, LRU replacement, dirty-line writebacks, address decoding, and Python workload analysis to compare memory access patterns and produce hardware-aware optimization recommendations.

## Future Extensions

- Add multi-level cache modeling.
- Add prefetcher simulation.
- Parse Linux `perf mem` or custom hardware diagnostic traces.
- Add Rust implementation of the simulator core for comparison.
- Add CI performance regression checks.
