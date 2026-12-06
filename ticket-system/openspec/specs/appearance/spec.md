# appearance Specification

## Purpose

Appearance: the app's light and dark themes, the control that switches between them, and how the choice persists.

## Requirements

### Requirement: Theme toggle

The system SHALL provide a control that switches between a light theme and a dark theme.

#### Scenario: switch to dark

- **WHEN** the user activates the toggle while the light theme is shown
- **THEN** the UI switches to the dark theme

#### Scenario: switch back to light

- **WHEN** the user activates the toggle while the dark theme is shown
- **THEN** the UI switches to the light theme

### Requirement: Default theme

The system SHALL start in the light theme when no saved preference exists.

#### Scenario: first visit shows light theme

- **WHEN** the app loads with no saved theme preference
- **THEN** the light theme is shown

### Requirement: Theme persistence

The system SHALL remember the chosen theme across page reloads.

#### Scenario: theme survives reload

- **WHEN** the user selects the dark theme and then reloads the page
- **THEN** the dark theme is still shown

### Requirement: Dark theme readability

The dark theme SHALL use a dark background and light text so that text remains readable.

#### Scenario: dark theme has contrast

- **WHEN** the dark theme is active
- **THEN** the page background is dark and the body text is light
