# dashboard Specification

## Purpose

Dashboard: a summary view that shows at-a-glance ticket counts by status and by priority, accessible from the app navigation.

## Requirements

### Requirement: Status summary

The system SHALL provide endpoint that returns the count of tickets in each status (open, in-progress, resolved, closed).

#### Scenario: accurate status counts

- **WHEN** there are 3 open tickets, 2 in-progress, 1 resolved, and 0 closed
- **THEN** the endpoint returns { open: 3, in-progress: 2, resolved: 1, closed: 0 }

#### Scenario: all zeros when empty

- **WHEN** no tickets exist
- **THEN** the endpoint returns zero for every status

### Requirement: Priority summary

The system SHALL provide endpoint that returns the count of tickets at each priority (high, medium, low).

#### Scenario: accurate priority counts

- **WHEN** there are 2 high-priority tickets and 1 medium-priority ticket
- **THEN** the endpoint returns { high: 2, medium: 1, low: 0 }

### Requirement: Dashboard UI

The Dashboard page SHALL display the status and priority counts as labeled cards. A zero count SHALL still be shown.

#### Scenario: dashboard shows all counts

- **WHEN** the dashboard is opened with tickets present
- **THEN** cards show every status and every priority, including zeros

#### Scenario: dashboard shows zeros

- **WHEN** the dashboard is opened with no tickets
- **THEN** every card shows zero
