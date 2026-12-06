# ticket-management Specification

## Purpose

Ticket management: record a fault or change request as a ticket with a stable code, and read, update, and delete tickets through the API and UI.

## Requirements

### Requirement: Ticket code generation

The system SHALL assign each new ticket a unique code of the form `TKT-` plus a zero-padded four-digit number, starting at `TKT-0001` and incrementing by one for each subsequent ticket. A deleted ticket's code SHALL NOT be reused.

#### Scenario: First ticket code

- **WHEN** the system has no tickets and a ticket is created
- **THEN** that ticket's code is `TKT-0001`

#### Scenario: Codes increment sequentially

- **WHEN** tickets with codes `TKT-0001` and `TKT-0002` exist and another ticket is created
- **THEN** the new ticket's code is `TKT-0003`

#### Scenario: Code does not wrap at four digits

- **WHEN** a ticket with code `TKT-9999` exists and another ticket is created
- **THEN** the new ticket's code is `TKT-10000`, not truncated and not reused

#### Scenario: Deleted code is not reused

- **WHEN** the ticket with code `TKT-0002` is deleted and another ticket is created
- **THEN** the new ticket's code is NOT `TKT-0002`

### Requirement: Create ticket

The system SHALL allow creating a ticket with a title, description, priority, and assignee. A newly created ticket SHALL start in the `open` status and record its creation time.

#### Scenario: Successful create

- **WHEN** a valid ticket is submitted with title, description, priority, and assignee
- **THEN** the system creates the ticket and returns it with its code and timestamps

#### Scenario: New ticket starts open

- **WHEN** a valid ticket is created
- **THEN** the ticket's status is `open`

#### Scenario: Default priority

- **WHEN** a valid ticket is created without a priority value
- **THEN** the ticket's priority is `medium`

### Requirement: List tickets

The system SHALL return all tickets ordered by creation time, newest first, each including code, title, status, priority, assignee, created time, and updated time.

#### Scenario: List returns all tickets

- **WHEN** three tickets exist and the list endpoint is requested
- **THEN** the response contains all three tickets

#### Scenario: Newest first

- **WHEN** tickets A, B, and C are created in that order and the list endpoint is requested
- **THEN** the list order is C, B, A

#### Scenario: Empty list

- **WHEN** no tickets exist and the list endpoint is requested
- **THEN** the response is an empty list

### Requirement: Get ticket by code

The system SHALL return a single ticket identified by its code, or respond with 404 when no ticket has that code.

#### Scenario: Get existing ticket

- **WHEN** the ticket `TKT-0001` exists and its detail endpoint is requested
- **THEN** the response contains that ticket

#### Scenario: Get unknown code

- **WHEN** the detail endpoint is requested for a code that does not exist
- **THEN** the system responds 404

### Requirement: Update ticket

The system SHALL allow updating the title, description, priority, and assignee of an existing ticket by its code. The updated time SHALL change after a successful update. This operation SHALL NOT change the ticket's status or code.

#### Scenario: Successful update

- **WHEN** a valid update is submitted for an existing ticket
- **THEN** the ticket reflects the new values and its updated time changes

#### Scenario: Update unknown code

- **WHEN** an update is submitted for a code that does not exist
- **THEN** the system responds 404

#### Scenario: Update does not change status or code

- **WHEN** a valid update is submitted that omits status and code
- **THEN** the ticket's status and code are unchanged

### Requirement: Delete ticket

The system SHALL allow deleting a ticket by its code. A deleted ticket SHALL no longer appear in lists and SHALL no longer be retrievable.

#### Scenario: Successful delete

- **WHEN** an existing ticket is deleted
- **THEN** the ticket no longer appears in the list

#### Scenario: Delete unknown code

- **WHEN** a delete is submitted for a code that does not exist
- **THEN** the system responds 404

#### Scenario: Deleted ticket is gone

- **WHEN** a ticket has been deleted and its detail endpoint is requested
- **THEN** the system responds 404

### Requirement: Field validation

The system SHALL validate ticket fields: title is required (non-empty after trimming) and at most 100 characters; description is required and at most 500 characters; priority is one of `high`, `medium`, or `low` (defaulting to `medium`); assignee is required and is one of the built-in names. Invalid input SHALL be rejected with a 400 response.

#### Scenario: Empty title rejected

- **WHEN** a ticket is submitted with an empty title
- **THEN** the system responds 400 and does not create the ticket

#### Scenario: Title too long rejected

- **WHEN** a ticket is submitted with a title of 101 characters
- **THEN** the system responds 400 and does not create the ticket

#### Scenario: Empty description rejected

- **WHEN** a ticket is submitted with an empty description
- **THEN** the system responds 400 and does not create the ticket

#### Scenario: Description too long rejected

- **WHEN** a ticket is submitted with a description of 501 characters
- **THEN** the system responds 400 and does not create the ticket

#### Scenario: Invalid priority rejected

- **WHEN** a ticket is submitted with a priority value other than high, medium, or low
- **THEN** the system responds 400 and does not create the ticket

#### Scenario: Invalid assignee rejected

- **WHEN** a ticket is submitted with an assignee that is not in the built-in list
- **THEN** the system responds 400 and does not create the ticket
