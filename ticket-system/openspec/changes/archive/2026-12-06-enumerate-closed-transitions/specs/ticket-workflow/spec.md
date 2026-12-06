# Spec Delta

## MODIFIED Requirements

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
