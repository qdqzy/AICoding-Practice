# Design

## Context

Change 3 adds narrowing to the ticket list. The list endpoint currently returns everything; this change adds optional query parameters and a filter bar.

## Decisions

### D1 Query parameters: `status`, `priority`, `q`

`GET /api/tickets` accepts three optional query parameters: `status`, `priority`, and `q`. Each is independent; omitting one applies no narrowing.

### D2 Invalid filter values are ignored

An invalid `status` or `priority` value is treated as "no filter" rather than an error.

- Rationale: the list is a read-only view; a stale bookmark or mistyped value should not become a hard error. This also keeps the API surface simple.

### D3 Keyword search: case-insensitive substring over title OR description

`q` matches a ticket when its lowercase title or lowercase description contains the lowercase keyword. Empty or whitespace-only `q` matches everything.

- Rationale: substring match is predictable; case-insensitivity matches the existing tag/priority handling style.

### D4 Filtering in Python, not SQL

The list handler reads all rows (already ordered newest-first) and applies the three predicates in memory.

- Rationale: the dataset is tiny for a demo; in-memory filtering keeps the code readable and avoids building dynamic SQL.

### D5 Frontend filter bar with preserved state

The list screen holds `status`, `priority`, and `q` in component state, renders a filter bar, and passes the values to the API on every change. The controls keep their values after filtering, and a "no matching tickets" message is shown when the list is empty but filters are active (distinct from the "no tickets yet" state when the store is empty).

## Risks / Trade-offs

| Risk | Impact | Mitigation |
| --- | --- | --- |
| In-memory filtering | Slow on large datasets | Accepted — demo dataset is tiny; SQL filtering can replace it later without changing the API |
| Filter state is lost on refresh | User re-enters filters | Accepted — persisting state is out of scope |
