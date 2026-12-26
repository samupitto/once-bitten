#!/usr/bin/env python3
"""once-bitten: correct your agent once; it can't ship that mistake again.

Every correction becomes a deterministic check outside the agent.
Checks live in .once-bitten/checks.json, corrections in .once-bitten/corrections.jsonl.
Stdlib only. Exit 0 pass, 1 blocked, 2 usage/config error.
"""
import argparse, fnmatch, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(".once-bitten")

def load_checks(root=ROOT):
    p = Path(root) / "checks.json"
    if not p.exists(): return []
    return json.loads(p.read_text())

def save_checks(checks, root=ROOT):
    Path(root).mkdir(parents=True, exist_ok=True)
    (Path(root) / "checks.json").write_text(json.dumps(checks, indent=2) + "\n")

def git_diff(base=None):
    cmd = ["git", "diff", "--unified=0"] + ([base] if base else ["--cached"])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode and not base:
        r = subprocess.run(["git", "diff", "--unified=0", "HEAD"], capture_output=True, text=True)
    return r.stdout

def added_lines(diff):
    return [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]

def changed_files(diff):
    return [l[6:] for l in diff.splitlines() if l.startswith("+++ b/")]

def run_check(c, diff, text=""):
    """Return (ok, reason)."""
    t, pat = c.get("type"), c.get("pattern", "")
    added = added_lines(diff); files = changed_files(diff)
    if t == "forbid_in_added":
        hits = [l for l in added if re.search(pat, l)]
        return (not hits, f"forbidden pattern in added lines: {hits[:2]}" if hits else "clean")
    if t == "require_in_added":
        ok = any(re.search(pat, l) for l in added)
        return ok, "required pattern present" if ok else f"missing required pattern: {pat}"
    if t == "forbid_in_text":
        ok = not re.search(pat, text, re.I | re.M)
        return ok, "clean" if ok else f"forbidden pattern in text: {pat}"
    if t == "require_in_text":
        ok = bool(re.search(pat, text, re.I | re.M))
        return ok, "present" if ok else f"missing in text: {pat}"
    if t == "require_test_file":
        code = [f for f in files if fnmatch.fnmatch(f, c.get("code_glob", "*.py"))]
        tests = [f for f in files if re.search(c.get("test_pattern", r"test"), f)]
        if not code: return True, "no code files changed"
        return bool(tests), f"code changed {code} with test files {tests}" if tests else f"code changed {code} but no test file in diff"
    if t == "require_evidence":
        keys = c.get("keywords", [])
        missing = [k for k in keys if k.lower() not in text.lower()]
        return not missing, "evidence complete" if not missing else f"missing evidence keywords: {missing}"
    return False, f"unknown check type: {t}"

def cmd_add(a):
    ROOT.mkdir(exist_ok=True)
    rec = {"correction": a.correction, "check_id": a.id}
    with open(ROOT / "corrections.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
    checks = [c for c in load_checks() if c["id"] != a.id]
    c = {"id": a.id, "type": a.type, "why": a.correction}
    if a.pattern: c["pattern"] = a.pattern
    if a.code_glob: c["code_glob"] = a.code_glob
    if a.test_pattern: c["test_pattern"] = a.test_pattern
    if a.keywords: c["keywords"] = a.keywords.split(",")
    checks.append(c); save_checks(checks)
    print(f"recorded correction + check '{a.id}' ({a.type})")

def cmd_run(a):
    diff = Path(a.diff_file).read_text() if a.diff_file else git_diff(a.base)
    text = Path(a.text_file).read_text() if a.text_file else ""
    checks = load_checks(a.root)
    if not checks:
        print("once-bitten: no checks registered (.once-bitten/checks.json)"); return 0
    failed = 0
    for c in checks:
        ok, why = run_check(c, diff, text)
        print(f"{'PASS' if ok else 'BLOCKED'} {c['id']}: {why}")
        failed += not ok
    print(f"once-bitten: {len(checks)-failed}/{len(checks)} checks passed")
    return 1 if failed else 0

def main():
    p = argparse.ArgumentParser(prog="once-bitten"); s = p.add_subparsers(dest="cmd", required=True)
    a = s.add_parser("add"); a.add_argument("--id", required=True); a.add_argument("--correction", required=True)
    a.add_argument("--type", required=True, choices=["forbid_in_added","require_in_added","forbid_in_text","require_in_text","require_test_file","require_evidence"])
    a.add_argument("--pattern"); a.add_argument("--code-glob"); a.add_argument("--test-pattern"); a.add_argument("--keywords")
    r = s.add_parser("run"); r.add_argument("--base"); r.add_argument("--diff-file"); r.add_argument("--text-file"); r.add_argument("--root", default=str(ROOT))
    args = p.parse_args()
    return cmd_add(args) or 0 if args.cmd == "add" else cmd_run(args)

if __name__ == "__main__":
    sys.exit(main())
