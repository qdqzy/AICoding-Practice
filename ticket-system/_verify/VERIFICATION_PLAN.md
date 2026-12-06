# Ticket System — Verification Test Plan

Generated on 2026-12-06 from `openspec/specs/` (7 capabilities, 30 requirements) as the "verify" step after archiving `enumerate-closed-transitions`. The specs are the source of truth. Tests marked **SPEC-GAP** cover behavior that exists in the app but is not written in the specs — record the result, and raise an OpenSpec change before treating it as a requirement.

## 1. Feature inventory

| Capability | Requirements | Introduced by | New? |
|---|---|---|---|
| ticket-management | 7 | `add-ticket-core` (+ later fields) | — |
| ticket-workflow | 4 | `add-ticket-workflow`; tightened by `enumerate-closed-transitions` | ⭐ closed is terminal |
| ticket-query | 6 | `add-ticket-query` | ⭐ NEW |
| appearance | 4 | `add-theme-toggle` | ⭐ NEW |
| dashboard | 3 | `add-dashboard-and-history` | ⭐ NEW |
| ticket-history | 3 | `add-dashboard-and-history` | ⭐ NEW |
| navigation | 3 | `add-dashboard-and-history` | ⭐ NEW |
| (People / assignees / reporters) | — | not specified | SPEC-GAP |

### 1.1 New-feature focus (run these first)

- **Workflow**: `closed → open`, `closed → in-progress`, `closed → resolved` are all rejected with 400 (WF-08–WF-10, WF-UI-03). Closed is terminal.
- **Query**: status/priority/keyword filters + combined filters (Q-01–Q-10, Q-UI-01/02).
- **Dashboard**: counts by status and priority, zeros shown (D-01–D-03, D-UI-01/02).
- **History**: entry per status change, oldest first, timeline UI (H-01–H-04, H-UI-01/02).
- **Navigation**: top bar, tabs, active highlight, full Create page (N-01–N-05).
- **Appearance**: default light, toggle both ways, persistence (A-01–A-04).

## 2. Environment and data safety

- Backend: `http://localhost:8000` (run with uvicorn). Frontend: `http://localhost:5173`.
- **API tests must use a throwaway database.** Start a second backend:

  ```
  TICKET_DB=/tmp/verify-ticket.db python -m uvicorn app.main:app --port 8001
  ```

  Use `BASE=http://localhost:8001/api`. Delete `/tmp/verify-ticket.db*` after the run. Never point scripts at `backend/ticket.db`.
- **Manual UI tests** run against the live app. Only edit or delete tickets you created for the test; leave existing tickets (for example `TKT-0012`, `TKT-0013`) untouched.
- Built-in people: assignees Alex, Blake, Casey, Dana; reporters NOC shift lead, Field engineer, Change manager.
- Minimal create payload (the implementation also requires `due_date`):

  ```
  curl -s -X POST $BASE/tickets -H 'Content-Type: application/json' \
    -d '{"title":"Test ticket","description":"Created by verification","priority":"medium","assignee":"Alex","due_date":"2026-12-25"}'
  ```

## 3. API test cases

`P` = priority (P0 must pass before sign-off).

### 3.1 ticket-management (TM)

| ID | Requirement / scenario | Precondition & request | Expected | P |
|---|---|---|---|---|
| TM-01 | Ticket code generation — first code | Empty DB; `POST /tickets` with valid payload | 201; code `TKT-0001`; status `open`; `created_at`/`updated_at` set | P0 |
| TM-02 | Codes increment sequentially | Create two more tickets | Codes `TKT-0002`, `TKT-0003` | P1 |
| TM-03 | Deleted code is not reused | Create → `DELETE /tickets/TKT-0002` → create again | New code is not `TKT-0002` (continues upward) | P1 |
| TM-04 | Create ticket — default priority | `POST /tickets` without `priority` | 201; `priority == "medium"` | P1 |
| TM-05 | List tickets — newest first | Create A, B, C in order; `GET /tickets` | Order is C, B, A | P0 |
| TM-06 | List tickets — empty | Empty DB; `GET /tickets` | `[]` | P1 |
| TM-07 | Get ticket by code | `GET /tickets/TKT-0001` | 200; full ticket object | P1 |
| TM-08 | Get unknown code | `GET /tickets/TKT-9999` | 404 | P1 |
| TM-09 | Update ticket — success | `PUT /tickets/{code}` changing title, description, priority, assignee | 200; new values; `updated_at` changed; `code`/`status` unchanged | P0 |
| TM-10 | Update unknown code | `PUT /tickets/TKT-9999` | 404 | P2 |
| TM-11 | Delete ticket — success | Create scratch ticket; `DELETE /tickets/{code}` | 204; not in `GET /tickets`; `GET /tickets/{code}` → 404 | P0 |
| TM-12 | Delete unknown code | `DELETE /tickets/TKT-9999` | 404 | P2 |
| TM-13 | Validation — empty title | `POST /tickets` title `""` | 400; no ticket created | P0 |
| TM-14 | Validation — title 101 chars | Title of exactly 101 chars | 400 | P1 |
| TM-15 | Validation — empty description | Description `""` | 400 | P1 |
| TM-16 | Validation — description 501 chars | Description of exactly 501 chars | 400 | P1 |
| TM-17 | Validation — invalid priority | `priority: "urgent"` | 400 | P1 |
| TM-18 | Validation — invalid assignee | `assignee: "Mallory"` (not built in) | 400 | P1 |
| TM-19 | **SPEC-GAP** — due date required | `POST /tickets` without `due_date` | 400 (`Closure deadline is required`) | P1 |

### 3.2 ticket-workflow (WF)

To prepare: create a ticket, then POST statuses to reach the needed state. Every rejected request must leave the status unchanged — verify with `GET /tickets/{code}` after the attempt.

| ID | Requirement / scenario | Request | Expected | P |
|---|---|---|---|---|
| WF-01 | open → in-progress | `POST /tickets/{code}/status {"status":"in-progress"}` | 200; status `in-progress` | P0 |
| WF-02 | in-progress → resolved | `{"status":"resolved"}` | 200; status `resolved` | P0 |
| WF-03 | resolved → closed | `{"status":"closed"}` | 200; status `closed` | P0 |
| WF-04 | resolved → in-progress (reopen) | From `resolved` | 200; status `in-progress` | P0 |
| WF-05 | open → resolved rejected | From `open` | 400; stays `open` | P1 |
| WF-06 | open → closed rejected | From `open` | 400; stays `open` | P1 |
| WF-07 | in-progress → closed rejected | From `in-progress` | 400; stays `in-progress` | P1 |
| WF-08 | ⭐ closed → open rejected | From `closed` | 400; stays `closed` | P0 |
| WF-09 | ⭐ closed → in-progress rejected | From `closed` | 400; stays `closed` | P0 |
| WF-10 | ⭐ closed → resolved rejected | From `closed` | 400; stays `closed` | P0 |
| WF-11 | Same-status change rejected | `{"status":"open"}` on an open ticket | 400 | P1 |
| WF-12 | Unknown code returns 404 | `POST /tickets/TKT-9999/status` | 404 | P2 |
| WF-13 | Status change preserves other fields | Change status; `GET /tickets/{code}` | code/title/description/priority/assignee unchanged; `updated_at` changed | P0 |

### 3.3 ticket-query (Q)

Create a controlled set first, for example: `Q-open-high` (open, high, title contains "router"), `Q-open-low` (open, low), `Q-prog-high` (in-progress, high, description contains "router"), `Q-resolved-medium`.

| ID | Requirement / scenario | Request | Expected | P |
|---|---|---|---|---|
| Q-01 | Filter by status | `GET /tickets?status=open` | Only `open` tickets | P0 |
| Q-02 | Invalid status ignored | `GET /tickets?status=bogus` | All tickets returned | P1 |
| Q-03 | Filter by priority | `GET /tickets?priority=high` | Only `high` tickets | P0 |
| Q-04 | Invalid priority ignored | `GET /tickets?priority=urgent` | All tickets returned | P1 |
| Q-05 | Keyword matches title | `GET /tickets?q=router` | Ticket whose title contains "router" is returned | P0 |
| Q-06 | Keyword matches description | `q=<word only in description>` | That ticket is returned | P1 |
| Q-07 | Keyword is case-insensitive | Title "Restart Core Router"; `q=router` | Ticket is returned | P1 |
| Q-08 | Empty keyword returns all | `q=` or absent | All tickets | P1 |
| Q-09 | Combined filters | `status=open&priority=high&q=router` | Only tickets satisfying all three | P0 |
| Q-10 | Combined filters — no match | Filters that match nothing | `[]` | P1 |
| Q-11 | **SPEC-GAP** — assignee filter | `GET /tickets?assignee=Alex` | Only Alex's tickets | P2 |

### 3.4 ticket-history (H)

| ID | Requirement / scenario | Precondition & request | Expected | P |
|---|---|---|---|---|
| H-01 | First status change records history | New ticket → `open → in-progress`; `GET /tickets/{code}/history` | One entry: `old_status=open`, `new_status=in-progress`, `assignee`, `changed_at` | P0 |
| H-02 | Multiple changes produce multiple entries | Walk `open → in-progress → resolved → closed` | Three entries with correct old/new pairs | P0 |
| H-03 | History endpoint order | `GET /tickets/{code}/history` | Entries oldest first | P0 |
| H-04 | No history for untouched tickets | New ticket; get history | `[]` | P1 |

### 3.5 dashboard (D)

| ID | Requirement / scenario | Precondition & request | Expected | P |
|---|---|---|---|---|
| D-01 | Status summary accurate | Create/advance known counts; `GET /stats` | `by_status` matches exactly, including zeros | P0 |
| D-02 | Status summary — all zeros | Empty DB; `GET /stats` | Every status `0` | P1 |
| D-03 | Priority summary accurate | Known priorities; `GET /stats` | `by_priority` matches, including zeros | P0 |

## 4. Manual web UI test cases

Open `http://localhost:5173`, keep the browser console open, and report any console error. Steps assume the app and backend are running.

### 4.1 Navigation and shell (N)

| ID | Steps | Expected | P |
|---|---|---|---|
| N-01 | Load any page; look at the top | Fixed top bar shows "Ticket System", the tab row, and the theme button ("🌙 Dark" / "☀️ Light") | P0 |
| N-02 | Click Dashboard, Tickets, Create in turn | Each tab shows its page (dashboard summary, ticket list, create form) | P0 |
| N-03 | Select Tickets | Only the Tickets tab is visually highlighted | P1 |
| N-04 | Click Create | Form appears as the full page content, not a modal or overlay | P1 |
| N-05 | **SPEC-GAP** — look for an extra tab | A "People" tab exists (the spec names only three tabs) | P2 |

### 4.2 Appearance / theme (A)

| ID | Steps | Expected | P |
|---|---|---|---|
| A-01 | DevTools → `localStorage.removeItem('theme')`; reload | Light theme is shown | P0 |
| A-02 | Click "🌙 Dark", then "☀️ Light" | UI switches dark then back to light | P0 |
| A-03 | Select dark; reload the page | Dark theme is still active (persisted) | P0 |
| A-04 | In dark theme, inspect the page | Background is dark, body text is light and readable | P1 |

### 4.3 Create ticket (C-UI)

| ID | Steps | Expected | P |
|---|---|---|---|
| C-UI-01 | Open Create; leave Title and Description empty; submit | Inline field errors appear; no ticket is created | P0 |
| C-UI-02 | Open Create; inspect defaults | Priority `medium`, Category `other`, Impact `medium`, due date empty | P1 |
| C-UI-03 | Fill Title, Description, assignee (Alex), due date; submit | Redirects to Tickets; new ticket appears with `open` status and the next code | P0 |
| C-UI-04 | Open a ticket → Edit; change title/priority; Save | Detail shows new values; Updated time changes; status/code unchanged | P0 |
| C-UI-05 | In the Tickets table, click Delete on a scratch ticket | Row disappears; the code no longer resolves | P1 |

### 4.4 Tickets list (T-UI / Q-UI)

| ID | Steps | Expected | P |
|---|---|---|---|
| T-UI-01 | Open Tickets with tickets present | Columns: Code, Title, Category, Status, Priority, Assignee, Due, Actions; newest-first default sort visible ("Sort: urgent first") | P1 |
| Q-UI-01 | Set status + priority filters and type a keyword | Filters stay visible with the selected values; result updates accordingly | P0 |
| Q-UI-02 | Apply filters that match nothing; then clear filters in an empty DB | First shows "No matching tickets." / "Try different filters."; empty DB shows "No tickets yet." / "Go to the Create tab to add one." | P0 |
| T-UI-02 | **SPEC-GAP** — change the Sort dropdown (urgent first / due / priority / status / newest) | Rows reorder according to the chosen key | P2 |
| T-UI-03 | **SPEC-GAP** — use the assignee filter | Only the chosen assignee's tickets are listed | P2 |

### 4.5 Ticket detail and workflow actions (WF-UI)

| ID | Steps | Expected | P |
|---|---|---|---|
| WF-UI-01 | Open an `open` ticket | Status actions show only **Start** | P0 |
| WF-UI-02 | Advance a ticket to `in-progress` | Only **Resolve** is available | P0 |
| WF-UI-03 | Advance to `resolved` | **Close** and **Reopen** are available | P0 |
| WF-UI-04 | ⭐ Advance a ticket to `closed` (or open an existing closed ticket) | **No status action is shown**; no way to reopen | P0 |
| WF-UI-05 | Click Start on an open ticket | Badge changes to `in-progress`; history gains an entry; updated time changes | P0 |
| WF-UI-06 | Click Reopen on a resolved ticket | Badge returns to `in-progress` | P1 |
| WF-UI-07 | Open a ticket via its title link, then click ← Back | Detail shows code, title, badges, description, details; Back returns to the list | P1 |

### 4.6 History timeline (H-UI)

| ID | Steps | Expected | P |
|---|---|---|---|
| H-UI-01 | Open a ticket that has changed status | "History" shows timeline entries: old status → new status, "by <assignee>", timestamp, oldest first | P0 |
| H-UI-02 | Open a freshly created ticket (never changed status) | "No status changes recorded yet." | P1 |

### 4.7 Dashboard (D-UI)

| ID | Steps | Expected | P |
|---|---|---|---|
| D-UI-01 | Open Dashboard with tickets present | Status cards for open/in-progress/resolved/closed and priority cards for high/medium/low, including zero counts | P0 |
| D-UI-02 | In a fresh environment with an empty database, open Dashboard (do not stop the live backend; API case D-02 covers this without disturbing live data) | Every card shows 0; subtitle "No tickets yet — create one to get started." | P1 |
| D-UI-03 | **SPEC-GAP** — inspect the lower panels | Overdue, Due today, Resolution (x of y completed, %), Recent tickets (latest 5) are shown | P2 |

### 4.8 People (SPEC-GAP)

| ID | Steps | Expected | P |
|---|---|---|---|
| P-UI-01 | Open the People tab | Sections for Assignees and Reporters with totals | P2 |
| P-UI-02 | Add a person (name + role) in each section | New row appears; duplicate name is rejected with an error | P2 |
| P-UI-03 | Search by name or role; remove a person | Search narrows the list; remove deletes the row (a person assigned to tickets may be refused) | P2 |

## 5. Traceability matrix

| Requirement | Tests |
|---|---|
| TM: Ticket code generation | TM-01, TM-02, TM-03 |
| TM: Create ticket | TM-01, TM-04, TM-13–TM-18 |
| TM: List tickets | TM-05, TM-06 |
| TM: Get ticket by code | TM-07, TM-08 |
| TM: Update ticket | TM-09, TM-10, C-UI-04 |
| TM: Delete ticket | TM-11, TM-12, C-UI-05 |
| TM: Field validation | TM-13–TM-18, C-UI-01 |
| WF: Legal status transitions | WF-01–WF-12 |
| WF: Status change endpoint | WF-01–WF-12 |
| WF: Status change preserves other fields | WF-13 |
| WF: Detail view status actions | WF-UI-01–WF-UI-04 |
| Q: Filter by status | Q-01, Q-02, Q-UI-01 |
| Q: Filter by priority | Q-03, Q-04, Q-UI-01 |
| Q: Keyword search | Q-05–Q-08 |
| Q: Combined filters | Q-09, Q-10 |
| Q: Filter state visible in the UI | Q-UI-01 |
| Q: No-match empty state | Q-UI-02 |
| H: History recording | H-01, H-02 |
| H: History endpoint | H-03, H-04 |
| H: History timeline UI | H-UI-01, H-UI-02 |
| D: Status summary | D-01, D-02 |
| D: Priority summary | D-03 |
| D: Dashboard UI | D-UI-01, D-UI-02 |
| N: Top bar | N-01 |
| N: Tab navigation | N-02, N-03 |
| N: Create Ticket page | N-04, C-UI-03 |
| A: Theme toggle | A-02 |
| A: Default theme | A-01 |
| A: Theme persistence | A-03 |
| A: Dark theme readability | A-04 |

## 6. Verify findings — behavior not covered by the specs

These were observed in the code/UI while building this plan. Do not change them under this verification; raise an OpenSpec change if they should become requirements.

1. **Navigation**: the app has four tabs (Dashboard, Tickets, Create, People); the spec names three.
2. **Query**: the UI and API support an assignee filter and five sort keys; the spec covers neither.
3. **Ticket fields**: the app records category, impact, reporter, location and a required closure deadline; the ticket-management spec does not mention them (and `due_date` is required by validation).
4. **Dashboard**: the page also shows Overdue, Due today, Resolution progress and Recent tickets; the spec only covers status/priority counts.
5. **Workflow UI**: the implementation's action labels (Start / Resolve / Close / Reopen) match the spec's actions; the history timeline also shows the assignee at each change.

## 7. Evidence and sign-off

Record results in a copy of this table (Pass / Fail / Blocked + evidence link):

| Test ID | Result | Evidence (screenshot / response body) | Notes |
|---|---|---|---|
| WF-08 |  |  |  |
| WF-09 |  |  |  |
| WF-10 |  |  |  |
| WF-UI-04 |  |  |  |
| Q-UI-02 |  |  |  |
| D-UI-01 |  |  |  |
| H-UI-01 |  |  |  |
| A-03 |  |  |  |

Suggested evidence: one screenshot of the Tickets screen, one of a closed ticket showing no status action, one of the dashboard with counts, one of a history timeline, and the JSON body for each rejected `closed → X` attempt. Stop the throwaway backend and delete `/tmp/verify-ticket.db*` after the API run.
