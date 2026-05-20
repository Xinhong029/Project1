import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "cachetrace"


def parse_metrics(output: str) -> dict[str, str]:
    metrics = {}
    for line in output.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            metrics[key.strip()] = value.strip()
    return metrics


class CacheTraceTests(unittest.TestCase):
    def run_trace(self, trace: str, sets=2, ways=1, line_size=16):
        with tempfile.NamedTemporaryFile("w", suffix=".trace", delete=False) as f:
            f.write(trace)
            path = Path(f.name)
        try:
            proc = subprocess.run(
                [
                    str(BIN),
                    "--sets",
                    str(sets),
                    "--ways",
                    str(ways),
                    "--line-size",
                    str(line_size),
                    str(path),
                ],
                check=True,
                text=True,
                capture_output=True,
            )
            return parse_metrics(proc.stdout)
        finally:
            path.unlink(missing_ok=True)

    def test_repeated_access_hits_after_first_miss(self):
        metrics = self.run_trace("R 0x1000 4\nR 0x1004 4\nR 0x1008 4\n")
        self.assertEqual(metrics["Accesses"], "3")
        self.assertEqual(metrics["Misses"], "1")
        self.assertEqual(metrics["Hits"], "2")

    def test_lru_eviction_counts_writeback(self):
        trace = "\n".join(
            [
                "W 0x0000 4",
                "R 0x0020 4",
                "R 0x0000 4",
            ]
        )
        metrics = self.run_trace(trace, sets=1, ways=1, line_size=16)
        self.assertEqual(metrics["Evictions"], "2")
        self.assertEqual(metrics["Writebacks"], "1")

    def test_cross_line_access_counts_each_cache_line(self):
        metrics = self.run_trace("R 0x100e 8\n", sets=4, ways=1, line_size=16)
        self.assertEqual(metrics["Accesses"], "1")
        self.assertEqual(metrics["Misses"], "2")

    def test_invalid_trace_fails(self):
        with tempfile.NamedTemporaryFile("w", suffix=".trace", delete=False) as f:
            f.write("BAD 0x1000 4\n")
            path = Path(f.name)
        try:
            proc = subprocess.run(
                [str(BIN), "--sets", "2", "--ways", "1", "--line-size", "16", str(path)],
                text=True,
                capture_output=True,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("invalid trace line", proc.stderr)
        finally:
            path.unlink(missing_ok=True)

    def test_scenario_runner_smoke(self):
        proc = subprocess.run(
            ["python3", str(ROOT / "tools" / "scenario_sim.py"), "--scenario", "hpc-supercomputer"],
            check=True,
            text=True,
            capture_output=True,
        )
        self.assertIn("Scenario: HPC supercomputer scientific simulation", proc.stdout)
        self.assertIn("Simulation result", proc.stdout)


if __name__ == "__main__":
    unittest.main()
