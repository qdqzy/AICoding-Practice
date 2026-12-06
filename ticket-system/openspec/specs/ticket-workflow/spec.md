# ticket-workflow Specification

## Purpose

Ticket workflow: the ticket's status lifecycle — which transitions are legal, how a status change is requested and validated, and what the detail view exposes.

## Requirements

### Requirement: Legal status transitions

The system SHALL allow exactly these status transitions: `open` to `in-progress`, `in-progress` to `resolved`, `resolved` to `closed`, and `resolved` to `in-progress` (reopen). Every other transition, including any transition from `closed`, SHALL be rejected.

#### Scenario: open to in-progress succeeds

- **WHEN** a ticket in `open` status is changed to `in-progress`
- **THEN** the ticket's status becomes `in-progress`

#### Scenario: in-progress to resolved succeeds

- **WHEN** a ticket in `in-progress` status is changed to `resolved`
- **THEN** the ticket's status becomes `resolved`

#### Scenario: resolved to closed succeeds

- **WHEN** a ticket in `resolved` status is changed to `closed`
- **THEN** the ticket's status becomes `closed`

#### Scenario: resolved to in-progress (reopen) succeeds

- **WHEN** a ticket in `resolved` status is changed to `in-progress`
- **THEN** the ticket's status becomes `in-progress`

#### Scenario: open to resolved rejected

- **WHEN** a ticket in `open` status is changed to `resolved`
- **THEN** the system rejects the change with 400 and the ticket stays `open`

#### Scenario: open to closed rejected

- **WHEN** a ticket in `open` status is changed to `closed`
- **THEN** the system rejects the change with 400 and the ticket stays `open`

#### Scenario: in-progress to closed rejected

- **WHEN** a ticket in `in-progress` status is changed to `closed`
- **THEN** the system rejects the change with 400 and the ticket stays `in-progress`

#### Scenario: closed is terminal

- **WHEN** a ticket in `closed` status is changed to any other status
- **THEN** the system rejects the change with 400 and the ticket stays `closed`

#### Scenario: closed to open rejected

- **WHEN** a ticket in `closed` status is changed to `open`
- **THEN** the system rejects the change with 400 and the ticket stays `closed`

#### Scenario: closed to in-progress rejected

- **WHEN** a ticket in `closed` status is changed to `in-progress`
- **THEN** the system rejects the change with 400 and the ticket stays `closed`

#### Scenario: closed to resolved rejected

- **WHEN** a ticket in `closed` status is changed to `resolved`
- **THEN** the system rejects the change with 400 and the ticket stays `closed`

#### Scenario: same-status change rejected

- **WHEN** a ticket is changed to the status it already has
- **THEN** the system rejects the change with 400

### Requirement: Status change endpoint

The system SHALL change a ticket's status by submitting the target status to the ticket's status endpoint. On success the ticket's status and updated time change. An illegal transition SHALL return 400 and leave the ticket unchanged. An unknown code SHALL return 404.

#### Scenario: successful status change

- **WHEN** a valid target status is submitted for an existing ticket
- **THEN** the ticket's status changes and its updated time changes

#### Scenario: illegal transition returns 400

- **WHEN** an illegal target status is submitted for an existing ticket
- **THEN** the system responds 400 and the ticket's status is unchanged

#### Scenario: unknown code returns 404

- **WHEN** a status change is submitted for a code that does not exist
- **THEN** the system responds 404

### Requirement: Status change preserves other fields

A status change SHALL NOT modify the ticket's code, title, description, priority, or assignee.

#### Scenario: other fields unchanged

- **WHEN** a ticket's status is changed
- **THEN** the ticket's code, title, description, priority, and assignee are unchanged

### Requirement: Detail view status actions

The UI SHALL show, for a ticket, only the status actions that are legal from its current status. A closed ticket SHALL show no status action.

#### Scenario: open ticket shows start action

- **WHEN** an `open` ticket is viewed
- **THEN** the UI shows a way to move it to `in-progress` and no other status action

#### Scenario: resolved ticket shows close and reopen actions

- **WHEN** a `resolved` ticket is viewed
- **THEN** the UI shows a way to move it to `closed` and a way to reopen it to `in-progress`

#### Scenario: closed ticket shows no status action

- **WHEN** a `closed` ticket is viewed
- **THEN** the UI shows no status action
