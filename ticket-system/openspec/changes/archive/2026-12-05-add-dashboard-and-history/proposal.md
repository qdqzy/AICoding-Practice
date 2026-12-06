# Proposal

## Why

The current UI is a single list page with a "New Ticket" button and a detail view that opens in-place. It looks like a prototype, not a tool someone would use on shift. It needs proper navigation, a dashboard that gives at-a-glance status, and the ability to see what happened to a ticket over time.

## What Changes

- Redesign the app shell with a branded top bar, tab navigation (Dashboard / Tickets), and a theme toggle.
- Add a Dashboard page with summary statistics.
- Record every status change as a history entry and show a timeline on the detail view.
- Add a dedicated Create Ticket page accessible from the nav.

## Capabilities

### New Capabilities

- `dashboard`: summary statistics (counts by status, by priority) on a dedicated page.
- `ticket-history`: a status-change log recording who changed what and when; displayed as a timeline.
- `navigation`: the app shell with a top bar, tab navigation, and a create-ticket route.

### Modified Capabilities

(none — all existing API contracts remain unchanged; the history is additive storage.)

## Impact

- Backend: add `GET /api/stats`, a `ticket_history` table, `GET /api/tickets/{code}/history`.
- Frontend: restructure App with a tab router, add Dashboard page, add history timeline component, add CreateTicket page.
- No new dependencies.

## Out of Scope

- Real authentication and user attribution (history records the acting assignee inline).
- Batch operations, CSV export, email notifications, pagination.
- Editing or deleting history entries.
- Mobile-specific layout.