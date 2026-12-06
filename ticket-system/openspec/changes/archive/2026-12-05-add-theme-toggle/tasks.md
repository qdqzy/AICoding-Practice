# Tasks

## 1. Dark theme styles

- [x] 1.1 Add a `[data-theme="dark"]` block overriding background, surface, text, muted, border, and primary variables
- [x] 1.2 Ensure the header, table, form, and detail views read the variables so they switch automatically

## 2. Theme state and persistence

- [x] 2.1 Add theme state to the app, defaulting to light
- [x] 2.2 Set `data-theme` on `document.documentElement` whenever the theme changes
- [x] 2.3 Read the saved theme from `localStorage` on load
- [x] 2.4 Write the theme to `localStorage` when it changes

## 3. Toggle control

- [x] 3.1 Add a toggle button in the header that switches light/dark and reflects the current theme

## 4. Verification

- [x] 4.1 Verify toggling switches the applied theme
- [x] 4.2 Verify the theme persists across a reload
- [x] 4.3 Run `openspec validate add-theme-toggle --strict` with zero errors and warnings

## 5. Added during implementation (not in original plan, recorded here)

- [x] 5.1 Replaced hard-coded CSS colors (`#f8fafc` in thead and button hover) with `var(--surface-alt)` so theme switching applies to every element