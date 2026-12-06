# navigation Specification

## Purpose

Navigation: the app shell with a branded top bar, three tabs (Dashboard / Tickets / Create), and a theme toggle always visible.

## Requirements

### Requirement: Top bar

The app SHALL have a fixed top bar containing the system name "Ticket System", a tab navigation row, and a theme toggle button.

#### Scenario: top bar is always visible

- **WHEN** the app is loaded on any page
- **THEN** the top bar is visible with the system name, tabs, and theme toggle

### Requirement: Tab navigation

The app SHALL provide tab navigation with three tabs: Dashboard, Tickets, and Create.

#### Scenario: tabs switch content

- **WHEN** the user clicks the Tickets tab
- **THEN** the ticket list is shown
- **WHEN** the user clicks the Dashboard tab
- **THEN** the dashboard is shown
- **WHEN** the user clicks the Create tab
- **THEN** the create ticket form is shown

#### Scenario: active tab is highlighted

- **WHEN** the Tickets tab is selected
- **THEN** only the Tickets tab is visually highlighted as active

### Requirement: Create Ticket page

The app SHALL provide a dedicated Create Ticket page accessible from the Create tab in the navigation.

#### Scenario: create page is a full view

- **WHEN** the Create tab is clicked
- **THEN** the create ticket form is shown as the main content, not as a modal or an overlay
