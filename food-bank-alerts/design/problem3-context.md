# Problem 3 (partner ordering): context and ideas

Houston Claude Code Impact Lab, Montgomery County Food Bank (MCFB), Sat Dec 12, 2026. Submissions close 3:30 PM CST.

## Decision

- **Build Problem 3, "Before the Truck."** Backup: 4A (partner report checker).
- How we got there: same brief to Astra 6.3 and Gemini Neon, asked separately (full answers in `pc-models/runs/astra_neon_problem_picks.md`).
  - Round 1: Astra picked 3 (19/20), Neon picked 4B (19/20). Opus had picked 4A (18/20).
  - Round 2, with the $200 API credit in play: both picked 3 (Astra 20/20, Neon 19/20).
  - Why 3 beats 4A: 4A's checks are mostly arithmetic (Innovation ~3). Problem 3 has real language work (237 free-text comments) and no personal data, so Claude does the core job.
- Way of working: Astra and Neon on the PC for research and design (`pc-models/ask_pc.sh`); build on the Mac with Opus.

## Resources

- $200 Anthropic API credit (Messages, Batch, Agent SDK, Managed Agents), expires tonight 10:23 PM CST. Both models estimate the build, testing and demo use ~$20–35.
- Key goes in `ANTHROPIC_API_KEY`, never in a committed file.

## Judging

Impact (usable next month), Works (runs start to finish in the demo), Scale (believable next step), Innovation (new angle). Each 1–5, equal weight, ties go to Impact. "A plain thing that works beats a polished thing that doesn't."

## The problem in short

About 95 volunteer-run pantries order through the Primarius portal, which can't be changed or connected to. Three things go wrong:

1. **Orders change silently.** Two days out the warehouse cuts or removes items when stock runs out. Pantries find out when the truck arrives.
2. **Comments get retyped by hand.** Anything not on the list goes in a free-text box ("6 gallons milk"), and staff key it in.
3. **The chosen time is ignored.** About half pick 8:30 AM; drivers work to their own two-hour windows.

Each becomes a phone call to the **Programs Facilitator**.

## Who

- **User: Programs Facilitator.** On the Programs team (office side, works with partners), not the warehouse. Has Claude. Exact desk location unconfirmed.
- Also affected: Operations/Inventory manager, Transportation Supervisor. Warehouse staff and drivers don't have Claude.
- Pantries are on their phones; they get texts or emails staff send, never a new app or login.

## Rules we can't break

- Work only from Primarius exports. No writes, no connection.
- No new app for partners.
- A person approves everything that goes out.
- Partner phone numbers and some addresses are private and not in the data.

## What the data shows (sample, Nov 30 to Dec 11)

| File | Rows | Key facts |
|---|---|---|
| `p3_orders.csv` | 325 | 237 have a `comment_box` (207 distinct, some Spanish). 154 chose 08:30. 207 pickup, 118 delivery. |
| `p3_order_lines.csv` | 2,933 | 141 changed lines: 62 reduced, 46 removed, 33 short at pick. `partner_told_before_truck` is "not known" for all. 35 added from comments, 27 produce placeholders (real qty only in the comment). |
| `p3_delivery_sheets.csv` | 141 | 51 deliveries, 90 store pickups. Windows like 07:00–09:00, 10:00–12:00. 56 handwritten notes ("Moved to 1pm", "Agency not ready, came back"). |
| `p3_available_food_list.csv` | 55 | Cryptic names ("PRODUCE MIXED PALLET / 1 PALLET"), no photos, no descriptions. |
| `p3_partner_calls_ILLUSTRATIVE.csv` | 132 | Invented. Top reasons: change a sent order (29), item disappeared (27), where's my truck (20), what is this item (14), short on truck (13). |
| `shared_partners.csv` | 95 | `has_cooler`, `has_freezer`, storage pallets, distribution days. |

Gotchas: blank `cases_picked` isn't zero; `cases_released` isn't what arrives; placeholder lines carry qty 1 with the real count in the comment.

## The idea: "Before the Truck"

A morning sheet for the Programs Facilitator listing which pantries are about to be surprised and why, with a draft message for each.

**Flow**
1. Drop in the day's exports (orders, order lines, delivery sheets, partners).
2. Get a ranked list in three buckets:
   - **Verify before dispatch:** partner limits conflict with what's packed (e.g. no freezer space vs frozen food).
   - **Notify partner:** items reduced, removed or short at pick.
   - **Confirm timing:** chosen time vs the driver's real window, or a handwritten change.
3. Each row shows the source fields behind the flag and an editable English/Spanish text or email draft.
4. Staff approve and send through the phone or email they already use. Export a CSV or printable call sheet.

**Where Claude does the work (Messages API, structured outputs)**
- Read comments into structured constraints and requests (add/swap/cancel item, delivery limit, storage limit, question), each with a supporting quote. Optionally map to `item_code` from the food list.
- Draft partner messages from verified facts.
- Plain code does joins, quantity diffs, time checks, storage checks and ranking, and checks every number in a draft.
- Batch API for nightly runs as the Scale story; Agent SDK "phone-line copilot" only if time allows.

**Demo moments**
- `SO900430`, partner `P-014`: comment says "We dont have freezer space this week," yet 9 frozen cases were picked and every line says `ok`. "Every line was marked okay. We found the reason someone needed to call before the truck left."
- `SO900493`, `P-085`: chose 08:30, driver window 10:00–12:00, oats 10 became 9 at pick.
- `SO900641`: window 07:00–09:00 but note says "Moved to 1pm" — the tool holds the timing claim for staff to check.
- Before/after: a volunteer drives in expecting milk and finds none, vs a text the day before with a suggested swap.

**Value**
- Fewer calls: the top call reasons get answered before the pantry asks.
- The Facilitator calls first, about two minutes per pantry, instead of being caught off guard.
- Catches problems no status field shows.
- Nothing new to learn; Primarius untouched.

**Scale (next step):** two-week daily pilot with the Facilitator; track flags confirmed, false alarms, pantries told before delivery, calls avoided. Then nightly batch on export drops and comparing successive exports.

## Risks

- Looks like "a CSV join and an email generator." Lead with the comment-conflict demo and show evidence for every flag.
- Claude misreads a comment. Require quotes, send unclear ones to manual review, keep plain checks working if the API fails.
- Exports may arrive too late to warn before trucks. Ask staff early.
- Scope creep: get one path working end to end before adding a second.

## Questions for food bank staff

- When do the exports exist compared with when trucks leave?
- What does a partner see today when an item is removed?
- How does a partner learn its delivery window?
- Roughly how many calls a day, and which hurt most?
- Where does the Programs Facilitator sit, and how do they send texts today?
