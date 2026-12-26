---
name: once-bitten
description: Turn every correction into a deterministic check outside the agent, so a corrected mistake cannot ship again. Use after any reviewer/human correction, and before shipping any diff, PR, or report.
---

# once-bitten

Correct once, never ship it again.

## After a correction

1. State the mistake class in one sentence (not the instance: the class).
2. Ask: can a script decide this? If yes, register a check before moving on:

```sh
python3 scripts/once_bitten.py add --id <slug> --correction "<class>" \
  --type <forbid_in_added|require_in_added|forbid_in_text|require_in_text|require_test_file|require_evidence> \
  [--pattern <regex>] [--keywords a,b,c]
```

3. Seed it: the bad fixture must BLOCK, the fixed fixture must PASS.
   A check that passes the bad case is decoration — fix or drop it.
4. If no script can decide it (taste, policy, design), keep it as prose in
   the correction log with disposition `human-only`. Never fake a check.

## Before shipping

Run `python3 scripts/once_bitten.py run` (add `--text-file` for PR bodies
and reports). BLOCKED means fix the work, not the check — unless the check
is wrong, in which case refine it in the open and log why.

## Rules

- One correction → one check → one seeded bad/good pair.
- Checks are syntactic pre-filters, zero tokens; they never replace review.
- False positive twice → refine or delete the check, log the decision.
