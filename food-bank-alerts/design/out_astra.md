## 1. Understand the partner

**Design for the volunteer coordinator at P-005, a church pantry serving 126 families a week.** They order through the portal, receive deliveries, keep records on paper, and have neither a cooler nor a freezer.

On Thursday, December 10, at 7:07 PM, they submitted SO900755. They selected 8:30 AM and wrote, “Volunteers leave at noon, please come before 11.”

Imagine their week. They check what was left after distribution, order from their phone after dinner, recruit volunteers, arrange unloading and decide what families will receive. By delivery morning, they've already made commitments based on what they *think* is coming.

A late truck costs volunteer hours. Missing food changes how much each family gets. Unexpected frozen food creates an immediate storage problem. Calling MCFB means finding someone during office hours who can reconstruct what happened.

**Root cause:** Primarius records individual transactions. The partner is organizing a distribution. Their actual requirements are scattered across orders, comments, inventory decisions, partner records and driver sheets. Nobody owns reconciling those records into a plan the partner can rely on.

### What earns a 5

| Criterion | A 5 for Problem 3 |
|---|---|
| Impact | Prevents a concrete distribution failure while reducing work for Programs. Staff want to pilot it next month. |
| Works | Real exports produce a correct, reviewable decision and usable output live, including an ambiguous case handled safely. |
| Scale | One staff member can process all 95 partners routinely, with manageable exceptions and no new partner behavior to teach. |
| Innovation | Reveals something operationally important that nobody could see by reading individual orders, and changes what happens next. |

## 2. Three concepts

### A. Can we receive this delivery? — Recommended

**Reframe:** Treat the partner's ability to receive the food as a prerequisite for fulfilling the order.

**Workflow.** Before processing, the Programs Facilitator runs a desktop review grouped by partner and requested date. Transportation gets a printed list of timing constraints. Programs approves individual clarification texts for partners.

**Monday output.** `p3_orders.csv` + `p3_order_lines.csv` + `shared_partners.csv` → prioritized exceptions spreadsheet, printable receiving instructions and phone-readable drafts. Add `p3_delivery_sheets.csv` when windows become available.

**Claude's job.** Interpret messy comments into distinct requirements, preferences and uncertainties, quoting the original evidence. Recognize that “before 11” and “volunteers leave at noon” mean different things. Code joins orders, totals cases and checks windows.

**Wow.** Open P-005's December 21 delivery. SO900755 contains two frozen cases. Expand to include SO900716, another order for that date. Suddenly it's **20 frozen and eight refrigerated cases**, no recorded cold storage, and volunteers leaving at noon. The second order also requests cancellation of oats that aren't there.

Give staff one decision to investigate first. Can the pantry receive and immediately distribute this food within the available time?

**Fake / risk.** Simulate a Transportation response and sending the text. No automatic holds or inventory changes. Medium risk in 2.5 hours. Limit extraction to timing, storage and call-ahead instructions. Missing storage warrants verification, since immediate distribution may be intentional.

**Scores:** Impact **4** — prevents costly surprises, frequency unproven. Works **4** — straightforward joins, some language ambiguity. Scale **3** — exception volume needs testing. Innovation **5** — evaluates whether an entire delivery is feasible across separately submitted orders.

### B. The after-hours ordering cheat sheet

**Reframe:** Give volunteers the answers they need while they're making irreversible choices, even when MCFB is closed.

**Workflow.** Programs reviews a weekly email generated for each partner. The coordinator opens it alongside the existing portal on their phone. A printed version works for a substitute volunteer.

**Monday output.** `p3_available_food_list.csv` + `p3_orders.csv` + `p3_order_lines.csv` + `shared_partners.csv` → personalized reorder checklist showing familiar item codes, household-unit conversions, storage cautions and outstanding questions. A separate staff worksheet identifies recurring information gaps.

**Claude's job.** Cluster differently worded questions by the decision behind them. Distinguish vehicle fit, doorway clearance, contents and splitting a pallet. Arithmetic and item lookup belong in code.

**Wow.** Sixteen comments ask about MIXED GOODS. P-002 writes, “We only have a van.” The export establishes N9001 is a **400-pound pallet**. It provides no dimensions. Show the exact unanswered measurement staff could supply once to help multiple partners. Also show that six gallons of milk doesn't divide evenly into four-gallon cases.

**Fake / risk.** Any warehouse measurements must be clearly simulated. Low build risk. The main weakness is expecting volunteers to consult a second document while ordering on a phone.

**Scores:** Impact **3** — useful but depends on reading habits. Works **5** — reliable export-to-email path. Scale **4** — reusable answers across agencies, with upkeep. Innovation **3** — stronger than a catalog through personalization and learning from questions.

### C. The volunteer briefing

**Reframe:** Translate fulfillment changes into what the coordinator needs to tell volunteers before they arrive.

**Workflow.** After picking and route assignment, Programs reviews an email or text that the coordinator can forward directly to their volunteer group. A printable copy doubles as the receiving checklist.

**Monday output.** `p3_orders.csv` + `p3_order_lines.csv` + `p3_delivery_sheets.csv` + `p3_available_food_list.csv` → arrival window, revised quantities, outstanding requests, unloading checklist and a staff notification log.

**Claude's job.** Interpret handwritten exceptions and unresolved comments, then draft concise bilingual instructions. The core comparison works without AI. Claude adds modest value.

**Wow.** Replay P-025's SO900369. The coordinator chose 8:30 AM. The truck window was 10–12. Six cases of eggs became five. Translate that into **15 dozen fewer eggs** before volunteers start packing. Flag the chicken line labeled reduced despite identical ordered and picked quantities.

**Fake / risk.** Simulate sending and acknowledgment. Low-to-medium build risk. The critical dependency is whether finalized pick and route exports exist early enough to help.

**Scores:** Impact **4** — directly useful across deliveries. Works **4** — conflicting records need careful handling. Scale **4** — repeatable daily workflow. Innovation **3** — actionable volunteer instructions differentiate a familiar notification concept.

## 3. Build A — Can we receive this delivery?

It has the strongest discovery in the data and gives Claude a meaningful role. Of 59 Entered or Reviewed delivery orders, **15 of 43 partner-date groups contain multiple orders**. The opportunity extends beyond the eight freezer comments.

Build one review screen, one approval action and one printable output. Skip the chatbot, dashboard and live messaging.

### 90-second demo

| Time | Beat |
|---|---|
| 0–10s | “It's 7:07 Thursday evening. A church volunteer is ordering food on her phone. Everyone she's recruited leaves at noon.” Show SO900755. |
| 10–20s | Load the three real CSVs. Show the Programs Facilitator's review list. |
| 20–34s | Open P-005. Highlight Claude's extraction of the requested arrival deadline and volunteer departure, alongside the original comment. |
| 34–49s | Expand the second order. Two frozen cases become twenty. Reveal eight refrigerated cases and no recorded cold storage. |
| 49–59s | Show P-005's previous delivery. They chose 8:30, but the December 7 driver window was 10–12. Explicitly mark the upcoming window unknown. |
| 59–72s | Staff select “Verify receiving plan,” print the Transportation instruction and review the proposed text. |
| 72–83s | Approve the draft. “For Dec 21, we see 20 frozen and 8 refrigerated cases across two orders. Can you distribute these immediately? We're checking your before-11 request.” Show the phone preview. Sending is simulated. |
| 83–90s | “She can arrange storage, change the order through Programs, or recruit another volunteer while there's still time. She doesn't have to solve this in the parking lot with a truck waiting.” |

## 4. Ask MCFB staff today

1. **“Walk me through the last delivery where a partner couldn't receive what arrived. What would you have needed to know the day before?”** Establish whether timing, storage or shortages deserve priority.
2. **“When two orders share a partner and date, do they travel together? Does ‘no freezer’ often mean they distribute immediately?”** Validate the central inference and prevent false alarms.
3. **“At what point can Programs see the orders and driver windows, who can still change the plan, and how do you reach the volunteer then?”** Determine whether to build a pre-processing intervention or a delivery-morning briefing.
