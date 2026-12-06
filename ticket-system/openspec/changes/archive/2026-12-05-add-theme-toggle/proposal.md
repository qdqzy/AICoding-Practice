# Proposal

## Why

The app is light-only; operators working in dim network-operation centers want a dark theme to reduce eye strain. A toggle also makes the app feel like a real product.

## What Changes

- Add a light/dark theme toggle in the header.
- Define dark-theme color variables and apply them through a data attribute.
- Persist the chosen theme in `localStorage`.

## Capabilities

### New Capabilities

- `appearance`: the app's light/dark theme, its toggle control, and its persistence.

### Modified Capabilities

(none)

## Impact

- Frontend only: dark-theme CSS variables, a theme toggle control, and `localStorage` persistence.
- No backend changes, no new dependencies.

## Out of Scope

- A "system" theme that follows the OS preference.
- Per-user theme preferences (no auth exists).
- Additional themes or a high-contrast mode.
