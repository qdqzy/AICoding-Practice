# ticket-history Specification

## Purpose

Ticket history: every status change is recorded as an immutable entry (old status, new status, timestamp, the assignee at that time). The detail view shows these entries as a timeline.

## Requirements

### Requirement: History recording

The system SHALL insert a history entry every time a ticket's status changes, recording the old status, new status, the assignee at that moment, and the time.

#### Scenario: first status change records history

- **WHEN** a ticket moves from open to in-progress
- **THEN** a history entry exists with old_status=open, new_status=in-progress, and a timestamp

#### Scenario: multiple changes produce multiple entries

- **WHEN** a ticket moves through open → in-progress → resolved → closed
- **THEN** three history entries exist, each with the correct old and new status

### Requirement: History endpoint

The system SHALL expose for each ticket an endpoint that returns its history entries ordered oldest first.

#### Scenario: history endpoint returns entries

- **WHEN** the history endpoint is requested for a ticket that has gone through status changes
- **THEN** the response contains every entry in chronological order

#### Scenario: no history for untouched tickets

- **WHEN** the history endpoint is requested for a ticket that has never changed status
- **THEN** the response is an empty list

### Requirement: History timeline UI

The detail view SHALL display the history entries as a timeline, with each entry showing the old and new status, the assignee, and the timestamp.

#### Scenario: timeline shows entries

- **WHEN** a ticket with history is viewed
- **THEN** the detail view shows the entries in a timeline format, each with old status, new status, assignee, and time

#### Scenario: no timeline shown for untouched tickets

- **WHEN** a ticket with no history is viewed
- **THEN** the timeline area shows a message that no status changes have been recorded
