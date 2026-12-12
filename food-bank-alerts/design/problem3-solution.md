# Problem 3: final solution (locked 2026-12-12, 1:05 PM)

**An alerting engine for the Programs Facilitator.** Reviewed by Astra and Neon; their full reviews are in `pc-models/runs/problem3_*.md`.

## Problem

> The Programs Facilitator has no easy way to see which pantries are about to get a different order than they expected, from cut items or ignored notes, in time to warn them before delivery or pickup.

- **User / owner:** Programs Facilitator. *Open: the real staff member's name, to get from MCFB.*
- **Shape:** a Claude Skill (saved instructions + a Python program) that runs in the Facilitator's normal Claude app. No agents, no custom UI, nothing sent automatically.

## The flow

1. **Grab the exports.** Each morning the Facilitator downloads 4 Primarius exports and attaches them in Claude: orders, order lines, the Available Food List, and the warehouse pallet list.
2. **Run the alerting engine.** The Facilitator types "Run the morning order check."
   - **Python** does the exact math for the 4 alert types below.
   - **Claude** reads every comment-box note (EN/ES), sorts it, quotes the pantry's own words, and drafts ready-to-send EN/ES messages.
3. **Alert the Facilitator.** One Excel file with 3 tabs:
   - **Pantry Alerts:** alerts 1, 2 and 4, most urgent first, with the pantry's words, the problem, the proof, EN and ES messages, Approve/Edit/Skip, and a Told? column.
   - **Warehouse Fix List:** clashes to confirm (alert 1) and unposted stock that matches requests or cuts (alert 3). Printed or emailed, since warehouse staff have no Claude.
   - **Call Lookup:** every open order, searchable by pantry or order number, for when a pantry calls.
4. **The Facilitator reviews.** Approve, edit or skip each row. Nothing goes out without this step.
5. **The Facilitator acts.** They send approved messages from their own phone or email, tick Told?, and send the fix list to the warehouse.

**Result:** the pantry hears what changed before the truck arrives or before it picks up at the dock, and stock that is sitting in the warehouse reaches the pantries asking for it.

## The 4 alert types

| # | Alert | Who finds it | Rule | Example |
|---|---|---|---|---|
| 1 | **Note clashes with the order** | Claude reads the note, Python checks the orders | *Storage:* "freezer full" against frozen cases on any of that pantry's orders that week. *Cancel:* a cancelled item still on an order. **Ask first:** never tell the warehouse to pull food on its own. | P-009 "Freezer is full this week" (SO900588) against 38 frozen cases across its Dec 14–18 orders (SO900268, SO900654 and 2 more) |
| 2 | **Cut items:** the pantry gets less than it ordered | Python | `cases_released`/`cases_picked` < `cases_ordered`. Blank = unknown, never 0. Skip lines labeled "reduced" whose quantity didn't change. | SO900256 (dock pickup); SO900641: frozen protein 10 → 0 |
| 3 | **Requested but not posted:** stock in the warehouse that isn't on the portal | Python | Pallets with `posted_to_portal = no` (pallet export) whose item matches an open note request or a recent cut. Alert only on matches, phrased as a question to the warehouse, never as an instruction. Goes on the Warehouse Fix List. | "48 cases of eggs aren't on the portal. Can they go to the 5 pantries who asked?" |
| 4 | **Every other note**, sorted, with drafts: extra-food requests, swaps, questions | Claude sorts, Python adds the food-list hint | Grouped by item (milk: 14 requests). A draft may cite stock ("122 cases of turkey listed Dec 11"): a hint, not a promise. | "Leche 6 galones", "Need eggs", "Any turkeys left?" |

**Which tab each alert lands on:**
- Pantry Alerts: alerts 1, 2 and 4
- Warehouse Fix List: alerts 1 and 3
- Call Lookup: every open order

**Notes on alert 3:**
- 47 of 309 pallets (1,570 cases, 32 items) are unposted. Every one of those items is already listed on the portal; these pallets just aren't counted.
- Some pallets are held back on purpose: 4 are past their estimated date, 3 are on the dock, and some are being sorted. So the Facilitator asks the warehouse rather than telling it what to do.
- The pallet list is a single morning's snapshot (Dec 11, 6:30 AM).

## Inputs (all Primarius exports)

| File | Columns used | Feeds |
|---|---|---|
| `p3_orders.csv` | order_no, partner_id, requested_date, delivery_or_pickup, status, comment_box | Open-order filter, pantry/week grouping, notes for Claude, message wording |
| `p3_order_lines.csv` | order_no, item_code, description, storage, cases_ordered, cases_released, cases_picked, line_result, removal_reason | Alerts 1, 2, 3; Call Lookup |
| `p3_available_food_list.csv` | item_code, description, cases_available, packing, weight_per_case_lb | Alert 4 hints; maps request words to item codes (alert 3) |
| `p1_inventory_on_hand.csv` (warehouse pallet list) | item_code, cases_on_hand, posted_to_portal, location, est_days_left | Alert 3 |

**Not used:**
- **Delivery sheets:** they end Dec 11, cover no open orders, and are paper in real life. Phase 2.
- **Partner list `has_freezer`:** unreliable. Pantries without a freezer order frozen food as often as those with one (72% vs 70%).
- **Call log:** invented.
- **Phone numbers:** private.

## Outputs

- One Excel file with 3 tabs: Pantry Alerts, Warehouse Fix List, Call Lookup.
- Messages to pantries that the Facilitator sends by hand.
- **What a person still decides:** every message, and every change to an order or to what's posted.

## Rules we keep

- Read the exports only. Nothing is written into Primarius.
- A person approves every message and every change.
- IDs, not names. No phone numbers.
- No new app for pantries; they get a normal text or email.
- No API key in any file. The Skill runs on the Facilitator's own Claude plan.

## Demo (90-second video)

1. **In:** the 4 exports attached in Claude.
2. **Alert 1:** P-009's "freezer full" note against 38 frozen cases on its other orders. This is the catch a person reading one order at a time would miss.
3. **Alert 2:** SO900256, a dock pickup with cut items, and its ready-to-send message.
4. **Alert 3:** eggs requested by pantries while 48 cases sit unposted in the warehouse.
5. **Out:** the Excel file. The Facilitator approves a message and ticks Told?.

## Out of scope / Phase 2

- Driver windows ("where's my truck") from delivery sheets.
- Automatic comparison with yesterday's file (today: the Told? column).
- Automatic sending, agents, Claude Duet (Primarius can't be connected to, and a human approves everything).
- Posting stock to the portal (the warehouse decides).

## Open items

- [ ] Staff owner's name (ask MCFB in the room).
- [ ] Confirm the Facilitator's Claude plan allows Skills with code execution. Fallback: a Claude Project.
- [ ] Ask staff: when do you learn about cuts, and is there still time to warn the pantry? Why are some pallets not posted?

## Build plan (target 2:45 PM; README + video 2:45–3:30)

1. **Python core:** load the CSVs, filter to open orders, then alert 2 (cuts) and the numeric part of alert 1 on the sample data.
2. **Claude note sorting (EN/ES) and drafts:** alerts 1 and 4.
3. **Excel writer:** the 3 tabs, the Approve/Edit/Skip dropdown, and the Told? column.
4. **Package as a Skill** (`SKILL.md` + script, zipped) and test it in the Claude app by 2:00 PM.
5. **Alert 3** (requested but not posted, about 20 minutes) once steps 1–4 work.
6. **Fix and rehearse:** fix issues, rehearse the demo, write the README, record the video.

**If short on time, cut in this order:** Call Lookup, then alert 3, then the Spanish drafts.
