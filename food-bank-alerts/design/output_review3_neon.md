**1. Changes to Astra’s design**
- **Don’t hide drafts.** “Click pantry ID” breaks in standalone `.xlsx` files and hides AI drafts from 10-second judge scans. Keep a clipped `Draft email` column on Tab 1 (readable on click).
- **Separate decisions from FYIs.** Thirty-six flat rows bury urgent replies in ~30 shortage notices. Add `Type` (`Reply`/`FYI`), sorted urgent-first.
- **Cut Tab 2 bloat and restore context.** Listing every short order breaks 1-page printing and drowns comment-to-line edits; Astra also drops `Due` and `Why`. Put the 4 shortages in a top block; list only actionable line edits below.
- **Connect the tabs explicitly.** Shared IDs aren’t obvious in 10 seconds. Number tabs (`1.` → `2.`) and pull Tab 1’s `Status` into Tab 2 via `XLOOKUP`.

**2. Final spec**
- **One-line header:** `Dec 14–15 orders (stock Dec 11, 6:30 AM) · 36 pantries (3 freezer conflicts) · 4 items short · Human approval required`
- **Tab 1 — `1. Partner Emails`:** One row = one pantry (sorted `Reply`, then `FYI`). Columns: `Type`, `Pantry`, `Due`, `Decision/shortages`, `Draft email`, `Status` (`Review, Approved, Sent, Replied`).
- **Tab 2 — `2. Warehouse Sheet`** (landscape, 1 page): Top 4-row shortage block (`Item`, `Asked`, `On hand`, `Orders`, `Allocation`). Main table: one row = one line edit (comment add/cancel or freezer hold), sorted by `Due`. Columns: `Due`, `Order`, `Pantry`, `Proposed edit`, `Why`, `Partner status` (`XLOOKUP` Tab 1), `Approved`.

**3. P-009 email**
**Subject:** Dec 14–15 orders: 2 questions before packing

Hi,

1. You noted your freezer is full, yet next week’s orders have 38 frozen cases. Take or hold?
2. On SO900268 (Dec 15), you wrote “Same as last week please.” Which items and quantities?

Heads-up: mixed goods and mixed produce may run short; we’ll confirm final counts.

Reply with 1 & 2. — MCFB Programs
