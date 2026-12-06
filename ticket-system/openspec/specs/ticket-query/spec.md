# ticket-query Specification

## Purpose

Ticket query: narrow the ticket list by status, by priority, and by a keyword matched against title and description, and reflect the active filters in the UI.

## Requirements

### Requirement: Filter by status

The system SHALL allow filtering the ticket list by status. When the `status` query parameter is a valid status, only tickets with that status SHALL be returned. An invalid status value SHALL be ignored (treated as no status filter).

#### Scenario: filter to a single status

- **WHEN** tickets with different statuses exist and the list is requested with `status=open`
- **THEN** only tickets whose status is `open` are returned

#### Scenario: invalid status ignored

- **WHEN** the list is requested with a status value that is not one of the legal statuses
- **THEN** the filter is ignored and all tickets are returned

### Requirement: Filter by priority

The system SHALL allow filtering the ticket list by priority. When the `priority` query parameter is a valid priority, only tickets with that priority SHALL be returned. An invalid priority value SHALL be ignored.

#### Scenario: filter to a single priority

- **WHEN** tickets with different priorities exist and the list is requested with `priority=high`
- **THEN** only tickets whose priority is `high` are returned

#### Scenario: invalid priority ignored

- **WHEN** the list is requested with a priority value that is not one of the legal priorities
- **THEN** the filter is ignored and all tickets are returned

### Requirement: Keyword search

The system SHALL allow searching tickets by a keyword that matches the title or the description, case-insensitively.

#### Scenario: keyword matches title

- **WHEN** a ticket whose title contains the keyword is requested with `q=<keyword>`
- **THEN** that ticket is returned

#### Scenario: keyword matches description

- **WHEN** a ticket whose description contains the keyword but whose title does not is requested with `q=<keyword>`
- **THEN** that ticket is returned

#### Scenario: keyword match is case-insensitive

- **WHEN** a ticket titled "Restart Core Router" is requested with `q=router` in lowercase
- **THEN** that ticket is returned

#### Scenario: empty keyword matches everything

- **WHEN** the list is requested with an empty or absent `q`
- **THEN** all tickets are returned

### Requirement: Combined filters

The system SHALL combine the status filter, priority filter, and keyword search so that a ticket is returned only when it satisfies every provided condition.

#### Scenario: all three conditions combine

- **WHEN** the list is requested with `status=open&priority=high&q=router`
- **THEN** only tickets that are open, high priority, and contain "router" are returned

#### Scenario: combined filters with no match

- **WHEN** the list is requested with conditions that no ticket satisfies
- **THEN** an empty list is returned

### Requirement: Filter state visible in the UI

The UI SHALL keep the active status filter, priority filter, and search keyword visible while they are applied.

#### Scenario: selections remain after filtering

- **WHEN** the user filters by a status and a priority and searches a keyword
- **THEN** the filter controls still show those values

### Requirement: No-match empty state

The UI SHALL show a distinct message when a filter or search matches no tickets, different from the message shown when no tickets exist at all.

#### Scenario: no matches message

- **WHEN** the active filters match no tickets
- **THEN** the UI shows a "no matching tickets" message rather than the "no tickets yet" message
