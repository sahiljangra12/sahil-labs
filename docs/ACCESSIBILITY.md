# Accessibility

Target: WCAG 2.2 AA. `tests/e2e/a11y.spec.ts` runs axe-core on every page type, in both appearances, at phone and desktop width, and on open dialogs. It also checks visible focus and 400% zoom. `layout.spec.ts` checks overflow, overlaps and 44 px targets at nine widths.

Known gaps: no test yet by daily screen reader users. Countries on the map cannot be reached by keyboard, but the table has every value. While the home page structure turns, two labs can overlap for a moment. It can be paused, and all labs are also in a list below it.
