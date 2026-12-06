# Proposal

## Why

A ticket created in change 1 stays in `open` forever; there is no way to record that work started, was resolved, or was closed. The team needs the ticket to move through a defined lifecycle so the list reflects what is actually happening.

## What Changes

- Add a status state machine: `open -> in-progress -> resolved -> closed`, with a reopen path (`resolved -> in-progress`).
- Add a status-change API that accepts a target status and rejects every illegal transition.
- Add a ticket detail view that shows the status actions appropriate to the current status.

## Capabilities

### New Capabilities

- `ticket-workflow`: the ticket status lifecycle, its legal transitions, and the status-change operation.

### Modified Capabilities

(none — `status` was already a read-only field delivered in `ticket-management`; this change only adds the transition behavior.)

## Impact

- Backend: add `POST /api/tickets/{code}/status` and transition validation.
- Frontend: add a detail view with status action buttons.
- No new dependencies.

## Out of Scope

- Filtering and search — next change.
- Theme switching — next change.
- A status-change history timeline.
- Reopening a `closed` ticket (closed is terminal).
