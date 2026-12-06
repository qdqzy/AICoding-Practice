# Tasks

## 1. Backend filtering

- [x] 1.1 Extend `GET /api/tickets` to accept `status`, `priority`, and `q` query parameters
- [x] 1.2 Apply the status filter when it is a valid status, ignoring invalid values
- [x] 1.3 Apply the priority filter when it is a valid priority, ignoring invalid values
- [x] 1.4 Apply keyword search case-insensitively over title and description

## 2. Frontend filter bar

- [x] 2.1 Add filter state (status, priority, q) to the list screen
- [x] 2.2 Render a status filter, a priority filter, and a search box
- [x] 2.3 Pass the filters to the API and re-fetch on change
- [x] 2.4 Keep the filter controls showing their active values

## 3. Empty states

- [x] 3.1 Show a "no matching tickets" message when filters are active and match nothing
- [x] 3.2 Keep the "no tickets yet" message for an empty store with no active filters

## 4. Verification

- [x] 4.1 Exercise status/priority filtering and keyword search against the live backend
- [x] 4.2 Verify combined filters and the no-match empty result
- [x] 4.3 Verify the filter bar preserves selections
- [x] 4.4 Run `openspec validate add-ticket-query --strict` with zero errors and warnings

## 5. Added during implementation (not in original plan, recorded here)

- [x] 5.1 `frontend/src/api.ts` — `ListParams` interface and query-string encoding for `listTickets`
- [x] 5.2 `_verify/verify_change3.py` — a standard-library verification script exercising 12 checks (filtering, search, invalid-value handling, combination, no-match); PASS=12 FAIL=0
