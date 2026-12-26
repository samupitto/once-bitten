<p align="center"><img src="assets/social-preview.png" alt="once-bitten" width="100%"></p>

<p align="center">
<a href="https://github.com/samupitto/once-bitten/actions"><img src="https://img.shields.io/github/actions/workflow/status/samupitto/once-bitten/test.yml?style=for-the-badge&label=CI" alt="CI"></a>
<img src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B%20stdlib--only-yellow?style=for-the-badge" alt="Python">
<img src="https://img.shields.io/badge/model%20tokens%20to%20re--verify-0-brightgreen?style=for-the-badge" alt="0 tokens">
<a href="https://github.com/samupitto/once-bitten/stargazers"><img src="https://img.shields.io/github/stars/samupitto/once-bitten?style=for-the-badge" alt="stars"></a>
</p>

# once-bitten 🩹

## Correct your agent once. It can't ship that mistake again.

Your agent already made this mistake. You already corrected it. Then the next
session made it again — because corrections live in prose: a prompt, a memory
file, a review comment nobody re-reads.

**once-bitten compiles every correction into a deterministic check** that runs
outside the agent, before the diff ships. Prose is for judgment. Checks are
for everything a script can decide.

| | prose correction | once-bitten check |
|---|---|---|
| next session reads it? | maybe | always runs |
| cost to re-verify | model tokens, every time | **0 tokens** |
| enforcement | vibes | **BLOCKED, exit 1** |
| false positive | silent drift | refine/delete in the open log |

<p align="center"><img src="assets/demo.svg" alt="demo" width="90%"></p>

## ⚡ 30-second start

```sh
npx skills add samupitto/once-bitten
```

Or copy `skills/once-bitten/SKILL.md` into your agent's skills directory.
The skill teaches the agent: after any correction, register a check before
moving on; before shipping, run the checks; a BLOCKED check is fixed, never
argued with.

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
# BLOCKED hidden-exception: forbidden pattern in added lines
# once-bitten: 0/1 checks passed   (exit 1)
```

Fix the code and the same check passes. The correction is now permanent,
machine-enforced, and free to re-verify forever.

## 📊 Measured, not hyped

`examples/benchmark.py` replays **10 real corrections** from a production
multi-agent PR factory (anonymized). A check counts as valid only if it
blocks the original bad fixture **and** passes the fixed one:

```
benchmark: 10/10 corrections converted to valid checks (gate >=5)
```

Real correction classes in the benchmark: hidden exceptions, duplicate
output names, unexecuted tests claimed as evidence, missing test files,
backend fixes tested only on CPU, empty PR bodies, placeholder cells.
Run it yourself: `python3 examples/benchmark.py` — stdlib only, no network.

## Check types

| type | decides |
|---|---|
| `forbid_in_added` / `require_in_added` | regex over added diff lines |
| `forbid_in_text` / `require_in_text` | regex over a text file (PR body, report) |
| `require_test_file` | code files changed ⇒ matching test file in the same diff |
| `require_evidence` | required evidence keywords present (test command, outcome, …) |

Checks live in `.once-bitten/checks.json`; the correction log in
`.once-bitten/corrections.jsonl` keeps the *why* next to every check.

## CI in one line

```yaml
- run: python3 scripts/once_bitten.py run --base origin/main
```

## Honest limits

Checks are syntactic. They catch recurrence of a *known* mistake class, not
novel semantic errors — you still need review for those. A check that
false-positives gets refined or deleted, in the open, in the log.

## Sister skill

**[batchgate](https://github.com/samupitto/batchgate)** — batch independent
gated tasks to a cheap model, escalate only real check failures
(measured −49…−63% tokens across three subscriptions).

MIT licensed. Stdlib-only Python 3.9+. ⭐ Star it if your agent has ever
repeated a corrected mistake.
