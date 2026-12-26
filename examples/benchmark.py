#!/usr/bin/env python3
"""Benchmark: 10 real corrections (anonymized) -> deterministic checks.
A check is valid iff it BLOCKS the bad fixture and PASSES the good one.
Gate: >=5/10 valid. Run: python3 examples/benchmark.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from once_bitten import run_check

def diff(*files_lines):
    out = []
    for f, lines in files_lines:
        out += [f"diff --git a/{f} b/{f}", f"+++ b/{f}"] + ["+" + l for l in lines]
    return "\n".join(out)

CASES = [
 # correction: test was written but never executed; evidence must name the run
 ("executed-test-evidence", {"id":"c1","type":"require_evidence","keywords":["test command","passed"]},
  "", "Tests look fine.", "", "Test command: pytest -q. 42 passed."),
 # correction: duplicate output column names slipped into a query test
 ("duplicate-output-names", {"id":"c2","type":"forbid_in_added","pattern":r'select\(col\("(\w+)"\),\s*col\("\1"\)\.\w+\(\)\)'},
  diff(("t.py",['df.select(col("x"), col("x").sum())'])), "", diff(("t.py",['df.select(col("x"), col("x").sum().alias("x_sum"))'])), ""),
 # correction: error path hid the final exception behind a generic message
 ("hidden-exception", {"id":"c3","type":"forbid_in_added","pattern":r'return "failed"$'},
  diff(("a.py",['    return "failed"'])), "", diff(("a.py",['    return f"failed: {stderr_excerpt()}"'])), ""),
 # correction: code changed with no test file matching repo naming
 ("test-file-required", {"id":"c4","type":"require_test_file","code_glob":"src/*.cpp","test_pattern":r"_test\.cpp$"},
  diff(("src/engine.cpp",["int f(){return 1;}"])), "", diff(("src/engine.cpp",["int f(){return 1;}"]),("src/engine_test.cpp",["TEST(f){}"])), ""),
 # correction: regression exercised CPU twin, not the changed backend kernel
 ("backend-test", {"id":"c5","type":"require_in_added","pattern":r"(?i)cuda|gpu|backend"},
  diff(("test_cpu.cpp",["TEST(CpuScorer, EarlyStop){}"])), "", diff(("test_cuda.cpp",["TEST(CudaScorer, EarlyStop){}"])), ""),
 # correction: empty PR body / generic title shipped
 ("empty-body", {"id":"c6","type":"require_evidence","keywords":["problem","change","tests"]},
  "", "Fix stuff.", "", "Problem: x. Change: y. Tests: z."),
 # correction: tool/model names leaked into public text against policy
 ("no-tool-names", {"id":"c7","type":"forbid_in_text","pattern":r"\b(ChatGPT|Copilot|Claude|Codex)\b"},
  "", "Written with Claude.", "", "Written with our personal AI cluster."),
 # correction: group filter double-excluded an element -> empty result; invariant asserted
 ("exactly-once-invariant", {"id":"c8","type":"require_in_added","pattern":r"exactly_once|non_empty|assert.*len"},
  diff(("fusion.py",["result = [e for e in items if keep(e)]"])), "",
  diff(("fusion.py",["result = [e for e in items if keep(e)]","assert exactly_once(result) and non_empty(result)"])), ""),
 # correction: CI failure claimed without classifying infra vs code
 ("ci-classification", {"id":"c9","type":"require_evidence","keywords":["ci","infra or code","evidence"]},
  "", "CI is red, probably fine.", "", "CI red. Infra or code: code. Evidence: compile error log line 12."),
 # correction: completeness matrix cells left generic/to-verify
 ("no-placeholder-cells", {"id":"c10","type":"forbid_in_text","pattern":r"to verify|TBD|generic cell"},
  "", "| case | to verify |", "", "| case | input x -> outcome y, test_z |"),
]

def main():
    valid = 0
    for name, check, bad_diff, bad_text, good_diff, good_text in CASES:
        bad_ok, _ = run_check(check, bad_diff, bad_text)
        good_ok, _ = run_check(check, good_diff, good_text)
        ok = (not bad_ok) and good_ok
        valid += ok
        print(f"{'VALID' if ok else 'INVALID'} {name}: bad={'blocked' if not bad_ok else 'passed(!)'} good={'passed' if good_ok else 'blocked(!)'}")
    print(f"benchmark: {valid}/{len(CASES)} corrections converted to valid checks (gate >=5)")
    return 0 if valid >= 5 else 1

if __name__ == "__main__":
    sys.exit(main())
