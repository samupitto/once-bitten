# once-bitten

**Correct your agent once. It can't ship that mistake again.**

Agents repeat corrected mistakes because corrections live in prose: a prompt,
a memory file, a review comment the next session may never read. once-bitten
turns every correction into a deterministic check that runs outside the agent,
before the diff ships. Prose is for judgment; checks are for everything a
script can decide.

## How it works

1. Your agent makes a mistake; a reviewer (human or bot) corrects it.
2. Record the correction and compile it into a check:

```sh
python3 scripts/once_bitten.py add \
  --id hidden-exception \
  --correction "error paths must include the final exception, never a generic message" \
  --type forbid_in_added --pattern 'return "failed"$'
```

3. Run checks against the staged diff (locally, in a hook, or in CI):

```sh
python3 scripts/once_bitten.py run
# BLOCKED hidden-exception: forbidden pattern in added lines: ['    return "failed"']
# once-bitten: 0/1 checks passed   (exit 1)
```

Fix the code and the same check passes. The correction is now permanent,
machine-enforced, and costs zero model tokens to re-verify.

## Check types

| type | decides |
|---|---|
| `forbid_in_added` / `require_in_added` | regex over added diff lines |
| `forbid_in_text` / `require_in_text` | regex over a text file (PR body, report) |
| `require_test_file` | code files changed ⇒ matching test file in the same diff |
| `require_evidence` | required evidence keywords present (test command, outcome, …) |

Checks live in `.once-bitten/checks.json`; the correction log in
`.once-bitten/corrections.jsonl` keeps the *why* next to every check.

## Install as an agent skill

```sh
npx skills add samupitto/once-bitten
```

Or copy `skills/once-bitten/SKILL.md` into your agent's skills directory.
The skill teaches the agent: after any correction, register a check before
moving on; before shipping, run the checks; a BLOCKED check is fixed, never
argued with.

## Benchmark

`examples/benchmark.py` replays 10 real corrections from a production
multi-agent PR factory (anonymized). A check counts as valid only if it
blocks the original bad fixture and passes the fixed one:

```
benchmark: 10/10 corrections converted to valid checks (gate >=5)
```

Honest limits: checks are syntactic. They catch recurrence of a *known*
mistake class, not novel semantic errors — you still need review for those.
A check that false-positives gets refined or deleted, in the open, in the log.

## CI

```yaml
- run: python3 scripts/once_bitten.py run --base origin/main
```

MIT licensed. Stdlib-only Python 3.9+.
