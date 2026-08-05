# 1. File-based state as the source of truth

## Status
Accepted

## Context
Agent conversations get reset, truncated, or budget-limited. Anything held
only in an in-context reasoning trace is lost on the next invocation.

## Decision
`state/plan.json`, `state/token_ledger.csv`, and `state/checkpoints/*.partial`
are the only things `omnishell run` trusts. `omnishell/state.py` is the sole
module permitted to read or write them.

## Consequences
Every burst is a cold start that costs a fixed, small orientation read
instead of a re-derivation of prior reasoning. Debugging is also easier —
the entire agent's progress is inspectable as plain files.
