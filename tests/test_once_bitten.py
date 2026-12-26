import subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from once_bitten import run_check

def test_forbid_blocks_and_passes():
    c = {"id": "x", "type": "forbid_in_added", "pattern": r'return "failed"$'}
    assert not run_check(c, '+++ b/a.py\n+    return "failed"')[0]
    assert run_check(c, '+++ b/a.py\n+    return f"failed: {e}"')[0]

def test_require_test_file():
    c = {"id": "t", "type": "require_test_file", "code_glob": "src/*.py", "test_pattern": r"test_.*\.py$"}
    assert not run_check(c, "+++ b/src/a.py\n+x=1")[0]
    assert run_check(c, "+++ b/src/a.py\n+x=1\n+++ b/tests/test_a.py\n+def test(): pass")[0]
    assert run_check(c, "+++ b/README.md\n+hi")[0]

def test_benchmark_gate():
    r = subprocess.run([sys.executable, str(ROOT / "examples/benchmark.py")], capture_output=True, text=True)
    assert r.returncode == 0 and "10/10" in r.stdout, r.stdout

def test_cli_add_run(tmp_path=None):
    with tempfile.TemporaryDirectory() as d:
        script = str(ROOT / "scripts/once_bitten.py")
        subprocess.run([sys.executable, script, "add", "--id", "no-tbd", "--correction", "no placeholders",
                        "--type", "forbid_in_text", "--pattern", "TBD"], cwd=d, check=True, capture_output=True)
        Path(d, "body.md").write_text("status TBD")
        r = subprocess.run([sys.executable, script, "run", "--text-file", "body.md",
                            "--diff-file", "/dev/null"], cwd=d, capture_output=True, text=True)
        assert r.returncode == 1 and "BLOCKED" in r.stdout
