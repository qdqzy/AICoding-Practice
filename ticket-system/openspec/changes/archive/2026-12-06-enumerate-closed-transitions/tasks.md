# Tasks

## 1. Verify the behavior the spec now names

- [x] 1.1 Start a throwaway backend on port 8001 with `TICKET_DB=/tmp/enumerate-closed-transitions.db` and confirm `GET /api/stats` returns 200; stop it and delete the temp file when the checks are done
- [x] 1.2 On the throwaway backend, create a ticket and walk it `open → in-progress → resolved → closed`, confirming each step returns 200 and the final status is `closed`
- [x] 1.3 Confirm `closed → open` returns 400 and the ticket stays `closed` (Scenario: closed to open rejected)
- [x] 1.4 Confirm `closed → in-progress` returns 400 and the ticket stays `closed` (Scenario: closed to in-progress rejected)
- [x] 1.5 Confirm `closed → resolved` returns 400 and the ticket stays `closed` (Scenario: closed to resolved rejected)

## 2. Validate the delta

- [x] 2.1 Run `openspec validate "enumerate-closed-transitions" --strict` and confirm it passes
- [x] 2.2 Confirm `specs/ticket-workflow/spec.md` carries the full "Legal status transitions" requirement with all twelve scenarios, including the three new ones, and that the requirement header matches the main spec

## Workflow follow-up

- Archive the change after review, using the archive workflow (`/opsx:archive` or `openspec archive "enumerate-closed-transitions"`).
- Verify the archived `openspec/specs/ticket-workflow/spec.md` contains the three new closed-rejection scenarios.
