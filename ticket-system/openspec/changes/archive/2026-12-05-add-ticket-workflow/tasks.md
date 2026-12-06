# Tasks

## 1. Backend transition logic

- [x] 1.1 Add a `TRANSITIONS` table mapping each status to its allowed target statuses
- [x] 1.2 Add `POST /api/tickets/{code}/status` that reads the current ticket, validates the target status, and applies it or returns 400/404
- [x] 1.3 Update `updated_at` on a successful status change

## 2. Frontend detail view

- [x] 2.1 Add a detail view shown when a ticket is selected from the list
- [x] 2.2 Show the ticket's full fields including description
- [x] 2.3 Derive status action buttons from the transition table; render only legal actions
- [x] 2.4 Show no status action for a closed ticket
- [x] 2.5 Add a back-to-list action

## 3. API client

- [x] 3.1 Add `changeStatus(code, status)` to the frontend API client

## 4. Verification

- [x] 4.1 Exercise every legal transition and every illegal transition against the live backend
- [x] 4.2 Verify a status change leaves title/description/priority/assignee unchanged
- [x] 4.3 Verify the detail view renders the correct actions per status
- [x] 4.4 Run `openspec validate add-ticket-workflow --strict` with zero errors and warnings

## 5. Added during implementation (not in original plan, recorded here)

- [x] 5.1 `frontend/src/types.ts` — `TRANSITIONS` table and `actionLabel()` helper shared by the detail view
- [x] 5.2 `_verify/verify_change2.py` — a standard-library verification script exercising 18 checks (legal + illegal + terminal + reopen + field preservation); PASS=18 FAIL=0
