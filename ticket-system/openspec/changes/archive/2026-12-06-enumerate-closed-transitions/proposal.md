# Proposal

## Why

The `ticket-workflow` spec says that `closed` is terminal, but that rule is expressed by a single generic scenario ("closed is terminal"). Readers and tests cannot see the individual rejected moves, and the `closed → in-progress` case is the one most likely to regress because the backend's `TRANSITIONS` table is the single enforcement point. If we do not tighten this now, a future change can silently reintroduce a transition out of `closed` without any scenario failing.

## What Changes

- Modify the **Legal status transitions** requirement in `ticket-workflow` to add three explicit rejection scenarios:
  - `closed` to `open` rejected
  - `closed` to `in-progress` rejected
  - `closed` to `resolved` rejected
- No code changes: the backend already rejects every transition out of `closed` (`TRANSITIONS` in `backend/app/main.py` has no entry for `closed`), and the UI already shows no status action for a closed ticket.

## Capabilities

### New Capabilities

- None.

### Modified Capabilities

- `ticket-workflow`: the **Legal status transitions** requirement gains three explicit scenarios for the rejected moves out of `closed`. No requirement behavior changes — only the scenario coverage becomes explicit.

## Impact

- `openspec/specs/ticket-workflow/spec.md` (after archiving the change).
- No backend, frontend, API, data, or dependency changes.

## Out of Scope

- Any behavior or code change (backend or frontend).
- The other legal transitions, including the `resolved → in-progress` reopen and all existing rejection scenarios.
- Every other capability and requirement.
