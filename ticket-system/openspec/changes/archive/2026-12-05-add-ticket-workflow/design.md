# Design

## Context

Change 1 delivered tickets with a read-only `status` fixed to `open`. This change adds the status lifecycle and a detail view. The state machine must be enforced by the backend, not the UI.

## Decisions

### D1 State machine: a transition table with default-deny

The legal transitions are expressed as a mapping from current status to the set of allowed target statuses:

```
open        -> { in-progress }
in-progress -> { resolved }
resolved    -> { closed, in-progress }
closed      -> {}            # terminal
```

The status-change handler looks up the current status in the table; any target not in its set is rejected with 400. This is default-deny — only listed transitions pass — which prevents silent acceptance of a future status.

- Rationale: one table is the single source of truth for both the API and the UI's action buttons, so the two can never drift.

### D2 Status change API: `POST /api/tickets/{code}/status`

The request body carries the target status (`{"status": "in-progress"}`). The endpoint is a POST, not a PATCH, and carries the target status rather than an action name.

- Rationale: carrying the target status (not an "advance"/"reopen" verb) forces the backend to decide legality, which is exactly what the spec's boundary scenarios test. POST avoids introducing a PATCH method with no additional benefit.

### D3 Same-status change is rejected

Changing a ticket to the status it already has is treated as illegal (400), because no transition exists from a status to itself in the table.

### D4 Detail view: in-app state, no router

The frontend shows a detail view using local component state (a `selectedCode`), not a URL router. This keeps the dependency set unchanged.

- Rationale: the demo does not need URL-based navigation; a selected-ticket view is enough.

### D5 Status actions derive from the transition table

The frontend derives each ticket's available actions from the same transition table, so the UI can only offer legal moves. `closed` therefore shows no action.

## Risks / Trade-offs

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Status history is not recorded | Cannot audit when each transition happened | Accepted — out of scope; `updated_at` still changes on each transition |
| Reopen is limited to `resolved` | A `closed` ticket cannot be reopened | Accepted — matches the spec's terminal-state rule |
