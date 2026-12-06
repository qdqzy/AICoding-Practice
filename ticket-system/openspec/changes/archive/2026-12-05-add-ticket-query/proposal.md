# Proposal

## Why

As tickets accumulate the list becomes a flat pile; the team cannot find the open high-priority work or search for a ticket by a word in its description. Filtering and search make the list usable.

## What Changes

- Extend the list endpoint with `status`, `priority`, and `q` query parameters.
- Add a filter bar (status, priority) and a search box to the list screen.
- Keep filter selections visible while filtering.

## Capabilities

### New Capabilities

- `ticket-query`: filtering by status and priority and keyword search over title and description.

### Modified Capabilities

(none — list ordering and item shape are unchanged; this change only adds optional narrowing.)

## Impact

- Backend: add query parameters to `GET /api/tickets`.
- Frontend: add a filter bar and a search box.
- No new dependencies.

## Out of Scope

- Pagination.
- Persisting or URL-encoding the filter state.
- Theme switching — next change.
