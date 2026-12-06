# Tasks

## 1. Backend scaffold

- [x] 1.1 Create `backend/requirements.txt` with `fastapi` and `uvicorn`
- [x] 1.2 Create `backend/app/db.py`: open `ticket.db`, create the `ticket` table idempotently, expose a connection helper
- [x] 1.3 Create `backend/app/main.py`: FastAPI app with CORS, mount ticket routes, run with uvicorn on 8000

## 2. Ticket code helpers

- [x] 2.1 Implement `code_from_id(id)` returning `TKT-{id:04d}`
- [x] 2.2 Implement `id_from_code(code)` parsing `TKT-(\d{4,})`; return None for malformed codes

## 3. Validation

- [x] 3.1 Implement field validation: title required (trimmed) and ≤ 100; description required and ≤ 500; priority in {high, medium, low} defaulting to medium; assignee required and in the built-in list
- [x] 3.2 Validation failures return a 400 response with a message

## 4. CRUD routes

- [x] 4.1 `POST /api/tickets`: validate, insert with status `open`, return the created ticket (code + timestamps)
- [x] 4.2 `GET /api/tickets`: return all tickets newest-first
- [x] 4.3 `GET /api/tickets/{code}`: return one ticket or 404
- [x] 4.4 `PUT /api/tickets/{code}`: update title/description/priority/assignee, refresh updated time, or 404
- [x] 4.5 `DELETE /api/tickets/{code}`: delete or 404

## 5. Frontend scaffold

- [x] 5.1 Create the Vite + React + TypeScript frontend under `frontend/`
- [x] 5.2 Configure Vite to proxy `/api` to `http://localhost:8000`
- [x] 5.3 Add an API client module that calls the CRUD endpoints via `fetch`

## 6. Frontend screens

- [x] 6.1 List screen: fetch and show all tickets (code, title, status, priority, assignee, timestamps)
- [x] 6.2 Create/edit form: title, description, priority, assignee; show validation errors
- [x] 6.3 Delete action with confirmation
- [x] 6.4 Empty state when no tickets exist

## 7. Verification

- [x] 7.1 Start the backend and exercise every CRUD route, including each validation boundary
- [x] 7.2 Start the frontend and verify list/create/edit/delete flows
- [x] 7.3 Run `openspec validate add-ticket-core --strict` with zero errors and warnings

## 8. Added during implementation (not in original plan, recorded here)

- [x] 8.1 `frontend/src/types.ts` — shared `Ticket` and `TicketInput` types
- [x] 8.2 `frontend/src/components/TicketForm.tsx` — extracted the create/edit form into its own component
- [x] 8.3 `_verify/verify_change1.py` — a standard-library verification script that exercised all 26 checks (CRUD + code + validation) against the live backend; PASS=26 FAIL=0
