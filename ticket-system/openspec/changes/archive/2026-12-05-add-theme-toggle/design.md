# Design

## Context

Change 4 adds a light/dark theme toggle. The stylesheet already centralizes colors as CSS custom properties on `:root`, so a theme is a second set of variable values rather than new styles.

## Decisions

### D1 Theme via a `data-theme` attribute on the document element

The app sets `data-theme="dark"` or `data-theme="light"` on `document.documentElement`. The stylesheet keeps the light values on `:root` and adds a `[data-theme="dark"]` block that overrides the background, surface, text, muted, border, and primary variables.

- Rationale: a single attribute flips every component that reads the variables, so no component needs theme logic.

### D2 Persistence in `localStorage`

The chosen theme is stored under a single key and read back on load; the light theme is the default when the key is absent or invalid.

- Rationale: `localStorage` is already the app's only persistence mechanism and needs no backend.

### D3 Toggle in the header

A single button in the header toggles between the two themes and reflects the current state in its label.

## Risks / Trade-offs

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Badge colors not re-tuned for dark | Some badges have low contrast in dark mode | Accepted for this demo; badge text colors are still distinguishable |
| No system-preference default | First visit is always light | Accepted — out of scope |
