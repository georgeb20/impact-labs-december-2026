You are now on the JUDGE PANEL for the MCFB Impact Lab, Problem 3 (partner ordering). The panel is: an MCFB staff member (operations reality, would they use it next month), a builder who ships with Claude (is the AI real, is the architecture sound), and the two hosts (is it new, does the demo land). Score each of three candidate concepts below as that panel would, then help the team pick and architect ONE.

Context: one builder with Claude Code; build starts ~12:30 PM, submissions close 3:30 PM (90-second video); live finalist demo is 3 min + 2 min Q&A. Rubric (1-5 each, equal weight, ties to Impact): Impact (could MCFB use it next month, helps people served), Works (runs end to end; plain and working beats polished and broken), Scale (believable next step), Innovation (new way of looking at the problem). The full design brief (problem, rules, data facts, comments) and the technology fact sheet are below. You may check facts in the repo's problems/ and data/ (never data/answer-keys/), without running commands that need approval.

Do this, under ~1000 words, no preamble:
1. **Score each concept as the panel** (Impact/Works/Scale/Innovation), with the single strongest objection each panelist would raise. Be harsh; no inflation.
2. **Pick one, or a merge** that keeps one clear story (a judge must be able to repeat it in one sentence). State that sentence.
3. **Technology architecture for it**, using the fact sheet: which Claude products/models do what, and why each earns its place (or why you'd leave one out). Separate (a) what we actually build and demo today in ~2.5h, from (b) the believable next-month path at MCFB (who owns it, what runs where). Be specific about Messages API + structured outputs vs Batch vs Agent SDK vs Managed Agents (scheduled deployment, outcomes) vs Workbench vs Claude Duet vs a claude.ai Skill, and about model routing (Haiku/Sonnet/Opus/Fable). Name anything that would be "tech for tech's sake" and cut it.
4. **The one risk most likely to sink it**, and the mitigation.

===== CONCEPT X: "Answer Once: rulings, not orders" (proposed by designer 1) =====
## 1. The person and the real problem

**Who:** the Programs Facilitator. Her week: orders arrive with a comment on 237 of 325. Warehouse staff open them one at a time to key in what the cart couldn't express. Two days out, processing removes or cuts lines, and nobody records whether the partner was told (`partner_told_before_truck` is "not known" on all 141 changed lines). Then her phone rings: change my order, my item vanished, what is MIXED GOODS, where's the truck.

**Root cause:** Primarius speaks item codes and cases, while partners speak needs ("120 families", "6 galones", "door is narrow"). The comment box is the only place a partner can talk normally, and it is one-way. Her phone is the missing reply channel. Every answer is given to one partner, by voice, then thrown away, so the same question returns next week.

The data shows it: 207 distinct strings but only about 15 distinct asks. Roughly 20 orders ask "any turkeys?" and about 17 ask about diapers. Each is one decision, currently made or dodged order by order.

**A 5 on each criterion for Problem 3:**
- **Impact:** she runs it on Monday's export without us, and partners hear before the truck.
- **Works:** real CSVs in, files out, live, with reruns giving the same result.
- **Scale:** it becomes a weekly loop with no change to Primarius.
- **Innovation:** it changes the unit of work rather than parsing comments faster.

## 2. Three concepts

### A. "Answer Once": rulings, not orders (absorbs the leading hypothesis)

- **Reframe:** staff don't have 237 comments; they have about 15 decisions, each of which should fan out to every order that asked.
- **Who and where:** the Programs Facilitator at her desk each morning, with the Ops and Inventory manager owning the stock rulings. The warehouse gets paper, and partners get an email or text that staff send.
- **In:** `p3_orders`, `p3_order_lines`, `p3_available_food_list`, `shared_partners`, `p3_delivery_sheets`.
- **Out:**
  - A one-page Ruling Sheet. Example: "Turkeys: asked on ~20 orders. List shows X cases. Ruling: ___."
  - A printed warehouse key-in sheet (order ID, item code, cases), sorted by processing date.
  - Reply drafts per partner ID, in the language of the comment.
  - A short exceptions list where a ruling can't apply.
  - A filled "partner told" column.
- **What Claude does:** it turns messy bilingual text into typed asks (intent, item, quantity, unit) and spots the detail that breaks a ruling ("we only have a van"). It also surfaces asks nobody anticipated and writes the replies. Honest caveat: on this synthetic sample a keyword table would catch most comments, so Claude earns its place on real-world mess and new asks. All the checks are plain code: pack math, cross-order lookups, storage flags.
- **Wow moment:** one ruling typed, about 20 orders answered. Then the exceptions:
  - SO900245 says "6 gallons milk / 6 galones leche". That is one request, 2 cases at 4/1 GAL, not two requests.
  - P-009 says the freezer is full on SO900588, while SO900268 and SO900654 carry 26 frozen cases for the same date.
  - A "cancel oats" order has no oats line.
- **Faked:** the ruling content, unless staff give it to us today. Sending is also faked (drafts only, no phone numbers in the data), and keying into Primarius stays manual.
- **Build risk:** medium. There are three outputs, so cut to the Ruling Sheet, key-in sheet and replies in one HTML/XLSX file. Cache Claude's output so the demo doesn't depend on a live call.
- **Scores:**
  - Impact 4: it depends on the warehouse accepting a sheet.
  - Works 4: the pipeline is simple.
  - Scale 4: rulings accumulate into an FAQ.
  - Innovation 4: the unit of work changes.

### B. "The list that learns"

- **Reframe:** every comment is a bug report against the Available Food List, so fix the list weekly and the comments and calls don't get written.
- **Who and where:** Programs publishes a phone-readable page or PDF with each week's list.
- **In:** `p3_available_food_list`, plus last week's comments, order lines and removals.
- **Out:** a list with plain names, household-unit conversions ("1 case = 4 gallons"), and a "you asked last week" block (turkeys, diapers, pallet size, in English and Spanish). It also marks items likely to run short.
- **What Claude does:** clusters questions and drafts bilingual descriptions.
- **Wow moment:** zero of 55 items have a description today. The seven most-asked questions are answered at the top.
- **Faked:** the facts themselves. Nothing in the data says what is in MIXED GOODS, so staff must supply it.
- **Build risk:** low.
- **Scores:**
  - Impact 3: it prevents calls but doesn't rescue this week's open orders.
  - Works 4.
  - Scale 4.
  - Innovation 3: the readable list is a default idea, and only the feedback loop is new.

### C. "Standing instructions"

- **Reframe:** partners retype durable facts every week ("volunteers leave at noon", "call me first", "same as last week", "narrow door"). That is institutional memory being discarded.
- **Who and where:** the Transportation Supervisor, on an annotated delivery sheet.
- **In:** `p3_orders`, `p3_delivery_sheets`, `shared_partners`.
- **Out:** a partner-ID profile sheet (hard time limits, call-ahead, vehicle, usual order) and a list of conflicts between chosen time and driver window (22 rows today).
- **What Claude does:** separates a durable fact from a one-off, which is a real judgment. The joins are plain code.
- **Wow moment:** a "before 11" partner sitting in a 10:00–12:00 window, next to "Agency not ready, came back" (13 notes).
- **Faked:** driver adoption, and the confirmation that a profile fact is still true.
- **Build risk:** low.
- **Scores:**
  - Impact 3: it covers the truck calls only.
  - Works 4.
  - Scale 3.
  - Innovation 3.

## 3. Recommendation: A, with B as the stated next step

Rulings saved this week become next week's list notes. C's time and call-ahead flags come along as one column on the exceptions list.

**90-second demo:**

1. **0–10s:** "This is the Programs Facilitator's Monday." Scroll the raw comments: 237 of them, opened one at a time.
2. **10–25s:** Run on the exports. 207 strings collapse into about 15 asks on one Ruling Sheet, each with a count and what the food list says.
3. **25–45s:** She types three rulings (real ones, collected from MCFB staff today). Counters tick: "applied to 21 orders", "applied to 17".
4. **45–60s:** Show what a ruling can't cover: the SO900245 milk request, P-009's freezer conflict and the oats cancel with no oats line. These few are the orders that need a human.
5. **60–78s:** Three things come out. The printed key-in sheet goes to the warehouse. A Spanish reply draft goes to a "leche" order, saying what was understood, what is being added in cases, and what isn't available. The "before 11" orders go to Transportation.
6. **78–90s:** Nothing is sent until she ticks it, and the "partner told" column now has a date. "On Monday she makes fifteen decisions instead of opening 237 orders, and the volunteer at P-009 hears on Thursday that the frozen cases are held, not when the truck is at the door."

## 4. Three questions for MCFB staff today

1. **Programs Facilitator:** "Can you answer these in one sentence each, right now: turkeys, diapers, MIXED GOODS pallet size, produce per family?" If yes, the rulings are real and the concept holds. If the answer is "it depends on the partner", rulings need tiers.
2. **Ops and Inventory manager:** "At which status (Entered, Reviewed, Confirmed) can a line still change without a phone call? Would your team key from one printed sheet by item code instead of opening each order?" This decides which orders we act on and whether the key-in sheet is usable.
3. **Programs Facilitator:** "How do you reach a partner in writing today, and would you send 40 drafted replies if they were grouped by ruling for one review?" This decides the output format: mail-merge CSV, copy-paste text or per-partner email.

===== CONCEPT Y: "Can we receive this delivery?" (proposed by designer 2) =====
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

===== CONCEPT Z: "The 48-Hour Three-Desk Handoff Packet" (proposed by designer 3) =====
## 1. Understand Before Designing (MCFB Staff Operations Lens)

**The real people and their week.** Three roles absorb the fallout of partner ordering, on three different clocks:
- **Programs Facilitator (desk, has Claude):** Runs the single partner phone/text/email line for 95+ agencies and keys orders for 12 of them. Her week is constant interruption—chasing Warehouse and Dispatch for answers while 32 of 132 illustrative calls go unresolved the same day (869 minutes over 10 days).
- **Warehouse staff (Primarius screen + paper, no Claude):** 48 hours before delivery/pickup, they open orders one by one in Primarius to read free-text comments, convert household units into cases, type in additions (35 lines) or dummy placeholders (27 `"qty 1, 1 lb"` lines), and cut short stock (108 reduced/removed lines, 33 more short at pick).
- **Transportation Supervisor (paper route sheets, no Claude):** Assigns 2-hour driver windows the day before without seeing partner constraints buried in comments. Drivers hit `"Agency not ready, came back"` on **13 of 51 partner deliveries (25%)** because 22 of 51 stops mismatch the partner's chosen time.

**Structural root cause.** Primarius is an uneditable, one-way order ledger with **no handoff layer across three asynchronous workflows**. Because the catalog has zero descriptions and orders lock at submit, the comment box became an unstructured message bus carrying four different jobs at once—warehouse adds/swaps, storage overrides, delivery time limits, and catalog questions—that the right staff member reads too late or never. Every dropped handoff boomerangs onto one phone line (`partner_told_before_truck = "not known"` on all 141 changed lines).

**What a 5 looks like on each criterion for Problem 3:**
- **Impact (5):** Cuts Monday-morning rework (one-by-one comment keying, failed truck runs, reactive call volume) using paper/copy-paste outputs staff trust without adding a new dashboard to babysit.
- **Works (5):** Runs end-to-end live on the real CSV exports—drop files in, produce role-ready outputs with exact `SO#`/`P-###` IDs and a human sign-off step.
- **Scale (5):** Zero Primarius integration needed Monday (folder drop owned by Programs), repeatable daily as inventory rotates, and structured to feed an API/automation later.
- **Innovation (5):** Treats Problem 3 as a **multi-role operational handoff problem** instead of another catalog page or chatbot, turning messy comments and silent deltas into low-noise packets for Warehouse, Dispatch, and Programs.

---

## 2. Three Solution Concepts

### Concept 1: The 48-Hour Three-Desk Handoff Packet *(sharpened leading hypothesis)*
- **Reframe:** Turn the 48-hour Primarius export into three role-routed, noise-filtered work sheets so Warehouse keys comments in one sorted pass, Dispatch sees time limits before routing, and Programs only touches true exceptions.
- **Who / when / device or paper:** **Owner:** Programs Facilitator runs it once daily (~10 AM on desktop via Claude) for orders due in 48 hours. **Warehouse** gets a printed 1-page **Action-Grouped Primarius Keying & Hold Sheet** beside their terminal. **Transportation Supervisor** gets a printed **Delivery Constraint Strip** clipped to route sheets. **Programs** sees a short screen queue (5–10 true exceptions + batch-ready FAQ replies).
- **Inputs → Monday outputs:** IN: [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv), [p3_order_lines.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_order_lines.csv), [p3_available_food_list.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_available_food_list.csv), [shared_partners.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/shared_partners.csv). OUT: Printed Warehouse Keying/Hold PDF, Printed Dispatch Constraint Strip, Programs Exception & Copy-Paste Reply HTML/CSV.
- **Claude vs. plain code:** **Claude** parses 207 messy English/Spanish comment variants (`"Seis galones de leche"`, `"produce for 120 fam"`, `"volunteers leave at noon"`) into typed intents, deduplicates bilingual repeats, and maps slang to item codes. **Plain code** does cross-order joins, `4/1 GAL` case-pack math, inventory/limit checks, and suppresses noise (e.g., filtering out phantom `"cancel oats"` comments when `G7035` isn't on the order so Warehouse isn't sent on wild-goose chases).
- **Demo "wow" moment:** On Dec 14–15 open orders, catches `P-009` (`SO900588` says `"Freezer is full this week"` while `SO900268` + `SO900654` carry 26 frozen cases for the same date); deduplicates `SO900245` (`"6 gallons milk / 6 galones leche"` → 2 cases `D2001`, not 4); eliminates placeholder workarounds like `SO900143` (`M3000` qty 1, 1 lb) by printing exact `item_code` + case counts alongside the raw quote.
- **Faked:** Export trigger (uses Dec 11 CSVs); sending partner replies (copy-paste drafts); Warehouse still keys approved edits into Primarius.
- **2.5h build risk:** Low-medium. Structured Claude extraction + Python cross-checks + printable HTML is clean; main risk is prompt precision on vague comments (`"same as last week"`).
- **Scores:** **Impact 4** (kills daily keying rework and prevents upstream errors, though doesn't cover post-pick shorts); **Works 5** (clean deterministic pipeline + batch API calls); **Scale 4** (daily CSV drop fits existing staff routine); **Innovation 4** (turns one messy box into three role-specific paper/screen handoffs with false-alarm suppression).

### Concept 2: The 3 PM Pre-Truck Reconciliation Brief
- **Reframe:** Reframe Problem 3 as a **24-hour pre-truck silence problem**—reconciling picked shorts against assigned 2-hour delivery windows the afternoon before so partners are warned before trucks roll.
- **Who / when / device or paper:** **Owner:** Programs Facilitator runs it at 3 PM daily (desktop), with a 2-minute sign-off from the Transportation Supervisor. **Drivers** get a 1-page **Red-Flag Route Addendum** stapled to morning paper sheets; **partners** receive a plain English/Spanish SMS or email on their phones (zero login).
- **Inputs → Monday outputs:** IN: [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv), [p3_order_lines.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_order_lines.csv), [p3_delivery_sheets.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_delivery_sheets.csv), [p3_available_food_list.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_available_food_list.csv), [shared_partners.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/shared_partners.csv). OUT: Approved Partner Pre-Truck SMS/Email Drafts (CSV/clipboard) + Printed Driver Red-Flag Strip.
- **Claude vs. plain code:** Honestly, **plain code does ~80% of the work** (joining `order_no` to flag `reduced`/`removed`/`short at pick` lines and `time_partner_chose` vs. `window_given` mismatches). **Claude** earns value only on extracting hidden time/gate rules from comments (`"before 11"`, `"call first"`), proposing in-stock cold-safe substitutes, and writing concise bilingual texts free of Primarius jargon.
- **Demo "wow" moment:** Flags `SO900332` (`P-086` chose `13:00`, Driver C given `07:00-09:00` → `"Agency not ready, came back"`) and `SO900493` (`P-085` chose `08:30`, Driver D given `10:00-12:00`, plus 1 short oats case, `partner_told_before_truck = not known`), generating a ready-to-send 3-line warning before trucks depart.
- **Faked:** Actual SMS/email dispatch (no phone numbers in data); assumes delivery sheets are finalized by 3 PM prior day.
- **2.5h build risk:** Very low. Simple joins + small Claude drafting batch.
- **Scores:** **Impact 5** (directly attacks 25% failed deliveries and 60/132 illustrative call drivers); **Works 5** (trivially reliable); **Scale 4** (depends on whether route sheets exist afternoon-before); **Innovation 3** (close to a standard diff-and-notify tool; AI is thinner).

### Concept 3: The Call-Desk Lookup & Proxy-Order Console
- **Reframe:** Relieve the single phone line directly with a local desk screen that answers partner calls in 15 seconds and turns pasted calls/texts for the 12 staff-ordered agencies into Primarius keying slips—requiring zero workflow change from Warehouse or Dispatch.
- **Who / when / device or paper:** **Owner & sole user:** Programs Facilitator on desktop all day. Prints a Warehouse Change Slip only when a call changes an order.
- **Inputs → Monday outputs:** IN: All five P3/shared CSVs dropped each morning. OUT: Live partner lookup screen + plain-English item cheat-sheet (`N9001 MIXED GOODS` = 400 lb dry pallet) + copy-paste SMS replies + Primarius Change Slip.
- **Claude vs. plain code:** **AI is partly decorative for lookups** (searching `P-085` is plain code). Claude only adds real value when parsing messy pasted partner texts into Primarius codes/case math and translating cryptic catalog names.
- **Demo "wow" moment:** Facilitator types `P-085` during a simulated 8:45 AM `"where's my truck?"` call, instantly sees Driver D's `10:00-12:00` window + 1 short oats case, and copies a bilingual reply in 20 seconds.
- **Faked:** Live intraday Primarius state (morning export goes stale by noon); phone/SMS send.
- **2.5h build risk:** Low.
- **Scores:** **Impact 3** (reactive; doesn't eliminate warehouse keying or prevent calls); **Works 5**; **Scale 3** (stale intraday CSVs erode trust); **Innovation 2** (looks like the generic call-helper chatbot other teams will build).

---

## 3. Recommendation & 90-Second Demo Story

**Recommend: Concept 1 (The 48-Hour Three-Desk Handoff Packet).** It fixes the upstream root cause across all three staff roles with **one 5-minute daily run** owned by the Programs Facilitator, hands printed paper to Warehouse and Dispatch (matching who actually has Claude), builds trust by printing raw comment quotes and filtering false alarms, and showcases genuinely non-decorative Claude extraction against competing Problem 3 teams.

**90-second demo story:**
- **0:00–0:15 (The Monday grind):** Show a real slice of [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv): 237 of 325 orders carry messy English/Spanish comments. Warehouse opens them one by one 48 hours out; Dispatch never sees `"before 11"`; Programs catches the fallout on one phone line.
- **0:15–0:35 (One-click input):** Programs Facilitator drops today's Primarius CSVs into the tool and clicks **Run 48-Hour Packet** for Dec 14–15 orders. Claude parses every comment into structured requests; deterministic Python checks case-pack math, inventory, partner storage, and cross-order collisions.
- **0:35–0:55 (The three-desk outputs & wow catches):**
  - *Warehouse 1-Page Printout:* Groups all valid adds/swaps by `SO#` with exact `item_code` + case math + raw quote—showing `SO900245` deduplicated (`"6 gallons milk / 6 galones leche"` → 2 cases `D2001`, not 4) and phantom `"cancel oats"` orders auto-suppressed from Warehouse's sheet.
  - *Cross-Order Hold:* Highlights `P-009` (`SO900588` `"Freezer is full"` blocking 26 frozen cases on `SO900268`/`SO900654`) before a single pallet is pulled.
  - *Dispatch Strip:* Peels off `"Volunteers leave at noon, before 11"` (`SO900620`, `SO900695`) onto a 5-line printout clipped to the route sheet.
- **0:55–1:15 (Human in the loop):** Programs Facilitator reviews only 6 flagged exceptions (not 237 comments), approves one batch of plain-language replies answering `"how big is MIXED GOODS?"` and `"any turkeys left?"` (`F5020`: 122 cases on hand), and copies ready-to-send text.
- **1:15–1:30 (The person it helps):** Honest note on what's simulated (CSV snapshot, copy-paste send). End on **Monday morning for the Warehouse clerk and Programs Facilitator**: instead of clicking through 70 Primarius orders and fielding panicked dock calls, Warehouse works off one verified sheet, Dispatch routes around real volunteer hours, and `P-009` doesn't have 26 cases of frozen food spoiling on a full freezer.

---

## 4. Three Questions for MCFB Staff in the Room Today

1. **Clock alignment:** What exact day/hour do Warehouse (48h comment keying) and Transportation (2-hour window assignment) run, and can Programs pull the order CSV *before* Warehouse starts—or is a 3 PM day-before reconciliation (Concept 2) the only window with live exports?
2. **Keying rules & Primarius limits:** When a comment says `"produce for 120 families"` or `"8 gal milk"`, what staff rule sets the case count, and does Warehouse prefer a printed `SO#`-sorted keying sheet beside Primarius—or can Primarius import any batch CSV?
3. **Exception threshold & reply channel:** How does Programs message partners today (shared email, Google Voice/SMS, phone), and which comment types (e.g., turkey/catalog questions, milk adds) can be batch-approved vs. requiring a 1-on-1 call so we keep her daily review under 5 minutes?

===== TECHNOLOGY FACT SHEET =====
# Technology fact sheet (checked Dec 12, 2026; for design only)

The team has: a $200 API credit on a Claude Console org (expires 10:23 PM CST tonight), a working API key on the builder's Mac, verified access to claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5. MCFB office staff "have Claude" (claude.ai seats). Warehouse staff, drivers and partners do not.

| Product | What it actually is | Fit questions for this build |
|---|---|---|
| **Messages API** (`POST /v1/messages`) | One request, one response. Supports **structured outputs** (`output_config.format` JSON schema; response guaranteed to match), strict tool use, prompt caching, adaptive thinking with an `effort` knob (low to max), citations on documents. | The default for per-item extraction/classification (e.g. one comment -> typed JSON). Deterministic code wraps it. |
| **Message Batches API** | Submit many Messages requests at once; async (minutes, up to 24h); **50% cheaper**; results keyed by custom_id. No fast mode. | Fits a nightly/48-hour-before-release job over all open orders. Not for anything a person waits on live. |
| **Models** | **Fable 5.2** (`claude-fable-5-2`): most capable widely released model, thinking always on, best for hard judgment; slower, $8/$40 per MTok. **Opus 5.5** (`claude-opus-5-5`): default, $4/$20. **Sonnet 5.5** $2/$10. **Haiku 5.5** $0.10/$0.50, fast and cheap for bulk simple work. All 1M context. | Model routing is a design choice: e.g. Haiku/Sonnet for bulk parsing, Fable only for ambiguous cases or the final judgment, with a server-side refusal fallback. |
| **Tool use / Tool Runner** | Claude calls functions you define (e.g. `lookup_open_orders(partner_id)`, `case_pack(item_code)`); the SDK's tool runner drives the loop. You host it. | Lets Claude reason over joins it asks for, instead of stuffing every CSV into the prompt. |
| **Claude Agent SDK** | Claude Code packaged as a library (Python/TS): built-in Read/Write/Edit/Bash/Grep, subagents, hooks, permissions. You host it. | A local "ops agent" that reads the export folder, runs analysis scripts, and writes the spreadsheet/printout. Powerful but more moving parts. |
| **Managed Agents** (beta) | Anthropic hosts the agent loop and a per-session sandbox container (bash, files, code execution, Skills, MCP). Persisted, versioned agent configs; sessions stream events; **scheduled deployments** (cron) run sessions on their own; **outcomes** (a grader iterates until a rubric passes); multi-agent workflows; vault credentials; tool approval policies. Bills session runtime plus tokens. | The believable "Scale" path: an MCFB-owned agent that runs every morning on the dropped export with no server for MCFB to maintain. Riskier to stand up in 2.5 h; could be the stretch or the "next step" slide. |
| **Workbench / Playground** (Console) | Web UI to write and test prompts, compare outputs, save prompt versions, and get generated code. | Where staff (or the next volunteer) could tune the parsing prompt without code; good for a "you can own this" Scale story. |
| **Claude Duet** (consumer/Team app) | Anthropic's proactive work agent, out of research preview Dec 10, 2026. It watches connected tools (email, calendar, chats), picks up tasks without being asked, uses its own computer/browser, hands work back for review; asks approval for purchases. Runs on Opus 5.5. Pro, Max, Ultra plans now; **Team plans from Dec 17, 2026**; separate app and claude.ai/duet. No developer API is documented. | Maps onto "office staff have Claude": Duet could notice the daily export email or the 48-hours-out deadline, run the workflow (e.g. via a Skill or our tool), and put the draft queue in front of the Programs Facilitator. Can't be our runtime today, but is a credible adoption path next month. |
| **Claude.ai with Skills / Projects** | Staff's existing Claude seats can run packaged Skills (instructions + scripts) on uploaded files. | Lowest-friction Monday hand-off: "drop the 3 exports into Claude, run the MCFB skill, get the sheet." |

===== DESIGN BRIEF =====
# Design brief: Problem 3, Partner ordering (MCFB Impact Lab, Dec 12 2026)

You are helping a one-person team (building with Claude as coding assistant) design ONE solution for Problem 3 at a one-day hackathon for the Montgomery County Food Bank (MCFB). The problem is chosen. The solution is NOT. Do not jump to features: first understand the business problem and the people, then design.

## Time and resources
- Now ~11:50 AM Houston time. Build must start by ~12:30. Submissions close 3:30 PM (form, project link, ~90-second demo video). Finalists demo live at 4:00 PM: 3 minutes to show it, 2 for questions.
- One builder with Claude Code. $200 Anthropic API credit expiring tonight (Messages API, structured outputs, tool use, Batch, Agent SDK, Managed Agents; models include Fable, Opus, Sonnet). Cost is not a constraint.
- Realistic build budget: ~2.5 hours of coding. One path must work end to end.

## How it is judged (each 1-5, equal weight, ties go to Impact)
| Area | Judges ask |
|---|---|
| Impact | Could the food bank put this to use next month, and would it help the people they serve? |
| Works | Does it run start to finish in the demo? "A plain thing that works beats a polished thing that doesn't." |
| Scale | Is there a believable next step after today? |
| Innovation | Does it look at the problem, or solve it, in a new way? |

Judges: the two hosts (Houston Claude community), someone from MCFB, and someone who builds with Claude. Guidance: pick one real person the project is for; get one path working end to end; be honest about what's real and faked; end the demo on the person it helps and what's different for them now. Finalists are chosen with each of the four problems represented, so we likely compete head-to-head with other Problem 3 teams for that slot.

## Rules from the food bank ("make it plug in")
1. Start from an export that exists (no live feed from Primarius).
2. Hand back something usable on Monday: spreadsheet, email draft, printed sheet, a file another system accepts.
3. Respect the hard limits (below).
4. A person checks before anything goes out to a partner.
5. Know who runs it: office staff have Claude; warehouse staff and drivers don't (paper, email, or a screen they already use); partners are on their phones.
6. Use IDs, not names.
7. Name the staff owner.
8. Demo on these files: what went in, what came out, what a person still decides.

## Problem 3 as the food bank wrote it
Partners order through a portal that is part of Primarius (old warehouse system). Many partners are volunteer-run, and most trouble lands on one phone line.
1. Partner signs in, picks delivery or pickup, a date and a time. Screen warns these can't be changed after Continue.
2. Builds a cart from a list: item code, short name ("MIXED GOODS", "PROTEIN ASST FRZ"), packing, weight per case, cases available. No photos.
3. Anything it can't find goes in a comment box ("6 gallons milk, 4 boxes produce"). Warehouse staff open orders one at a time to read comments and key them in.
4. Two days out the warehouse processes orders. Items that ran out are removed. The partner may not find out until the truck arrives.
5. An order can't be edited once sent, so every change is a phone call.
6. About half the time partners choose 8:30 AM. Drivers work their own two-hour windows, so "where's my truck?" is a call too.

Who feels it: 95+ partner agencies; the Programs Facilitator (takes most partner calls); the Operations and Inventory manager; the Transportation Supervisor.
Questions the food bank asked: What would a partner need to see to order right the first time? How could a partner learn, before the truck, what changed? Could a comment box become order lines without retyping? Which calls could a partner answer for itself?
Where a tool plugs in: IN = Available Food List export, order and order-line exports, delivery sheets. OUT = something partners read without another login (a page, an email or a text staff send), or help that lets staff answer a call faster. Who runs it: Programs staff (have Claude); warehouse staff don't; partners are on phones.
Can't change: orders live in Primarius (no change, no connection; unknown whether it can take outside orders); partner phone numbers and some addresses are private and not in the data; no new app for partners to learn.
Still unknown: calls per day and why; what a partner sees when an item is removed; how a partner learns its delivery window.

## What the data shows (computed from the sample exports; all invented but shaped like reality)
Files: p3_available_food_list.csv (55 items, Dec 11), p3_orders.csv (325 orders, Nov 30-Dec 10), p3_order_lines.csv (2,933 lines), p3_delivery_sheets.csv (141 rows, Dec 7-11), p3_partner_calls_ILLUSTRATIVE.csv (132 invented calls; mix is a guess), shared_partners.csv (95 partners), shared_distribution_calendar.csv (Dec 11-31).

Partners: 38 church pantries, 20 school pantries, 14 community pantries, 7 mobile-market hosts, 6 shelters, 5 senior sites, 5 meal sites. 63 order themselves on the portal, 20 via a school counselor, 12 have MCFB Programs place orders for them. 53 pick up at the dock, 42 get delivery. Each has cooler/freezer yes/no and cold/dry pallet capacity, and distribution days.

Orders: 207 pickup, 118 delivery. Time chosen: 08:30 in 154 of 325 orders. Status mix: Confirmed 134, Entered 78, Reviewed 75, Picked 31, Released 7. Requested dates Dec 2 to Dec 23, so many orders are still open and could be acted on.

Order lines (2,933): ok 1,371; not yet processed 1,359; reduced 62 ("not enough on hand at processing"); removed 46 ("not available at processing"); short at pick 33; added by warehouse from comment 35; placeholder lines 27 ("qty 1, 1 lb, real count in the comment", a workaround staff use today). partner_told_before_truck is "not known" for all 141 changed lines: nobody tracks whether partners hear about changes.

Comment box: 237 of 325 orders have a comment; 207 distinct strings. Messy, abbreviated, some Spanish or bilingual. Kinds seen: requests for items not on the list (milk in gallons, produce "for 120 families", diapers, eggs, turkeys, bread), quantities in household units not cases, swaps ("rice out pasta in"), cancels ("take off the oats line"), questions about items ("how many boxes on the MIXED GOODS pallet?? whats in it", "can we split it"), storage limits ("freezer is full this week" on 8 orders), time limits ("Volunteers leave at noon, please deliver before 11"), "call me before", "same as last week!". Comments were partly generated independently of carts, e.g. some "cancel oats" orders contain no oats.
Examples that matter: P-009 wrote "Freezer is full this week" on SO900588 (no frozen items), while two other P-009 orders for the same date (SO900268, SO900654) carry 26 frozen cases. SO900245 says "6 gallons milk / 6 galones leche" (one request written twice); milk is packed 4/1 GAL per case; 4 cases removed, 2 added from comment.

Delivery sheets (141 rows: 51 partner deliveries, 90 store pickups): in 22 rows the time the partner chose falls outside the 2-hour window the driver is working to. Handwritten notes: "added: extra bread" (19), "skipped, store closed early" (17), "Agency not ready, came back" (13), "Moved to 1pm" (3), "Called ahead, gate code at office" (4). Example: SO900493 chose 08:30, driver window 10:00-12:00, oats came up one case short at pick.

Available Food List: 55 items, zero with a description, zero with a photo. Names like "MIXED GOODS", "DRY ASST RETAIL", "UNSORTED RETAIL PALLET", "PROTEIN ASST FRZ", "EGGS 15 DZ".

Illustrative calls (132 over 10 days, 869 minutes, 32 unresolved same day): change an order already sent 29 (183 min); item disappeared from my order 27 (154 min); where is the truck 20 (136 min); what is this item 14 (102 min); order short on the truck 13 (76 min); portal timed out / lost cart 12; missed an announcement 10; can I get more protein/milk 7. 78 phone, 39 text, 15 email.

## Ideas already on the table (treat as hypotheses to beat, challenge, or build on, not as the answer)
- Default ideas every team will build: a readable food list; a "what changed" note; a comment-to-order-lines parser; a "where's my truck" message; a call-helper chatbot.
- Current leading hypothesis ("pre-release comment compiler"): Claude turns each comment into typed constraints and requests; deterministic code checks them across ALL of that partner's open orders (catches P-009's freezer conflict), against case-pack math (catches the milk double-count) and storage; outputs a Programs approval queue, a printed warehouse hold sheet, and a phone-readable partner card. Known weakness: only 8 freezer comments; risk of looking like a narrow validator; risk of flooding staff with low-value flags.

## Every distinct comment, with counts (from p3_orders.csv)
7x | Need 8 gallons of milk, 10 boxes produce
6x | Need eggs
5x | Can we swap the rice for pasta?
4x | Any turkeys left for holiday distribution?
4x | Please add bread if you have it
4x | How big is the MIXED GOODS pallet?
4x | Cancel the oats line please
2x | Volunteers leave at noon, please come before 11
2x | Leche 6 galones, gracias
2x | Do you have any diapers?
1x | how many boxes on the MIXED GOODS pallet?? whats in it
1x | eggs please if any came in
1x | bread!! any kind
1x | pls swap rice for pasta - we still have rice from last time
1x | Do you have eggs this week?
1x | produce for 120 fam. whatever you have
1x | 8 gal milk, 10 produce boxes pls
1x | Pasta instead of rice if possible
1x | milk x6 gal + produce x4 boxes
1x | turkeys?? we have our holiday giveaway coming up
1x | Are there any whole turkeys left
1x | need turkeys for xmas distribution if any left
1x | Milk - 8 gallons. Produce - 10 boxes. Thank you!
1x | same order as last wk
1x | volunteers leave at 12, has to be before 11
1x | Any turkey? Even a few helps
1x | What size is the MIXED GOODS pallet? Our door is narrow
1x | need milk (8 gal) and produce (10 boxes)
1x | can we get 8 gallons milk, also 10 boxes of produce
1x | 6 galones de leche por favor
1x | eggs???
1x | Necesitamos leche - 6 galones. Gracias!
1x | diapers? any size
1x | call me first please
1x | Looking for diapers if you got them
1x | 6 gallons milk, 4 boxes produce
1x | MILK 8 GAL / PRODUCE 10 BOXES
1x | Need milk 6 gal and 4 produce boxes for seniors
1x | take the oats off pls
1x | Add bread if there is any
1x | 6 gal of milk + 4 bxs produce. thx
1x | Swap rice -> pasta
1x | any turkeys left? for our holiday dist.
1x | Call before delivery!!
1x | can you do pasta instead of the rice
1x | we need produce for about 120 families
1x | Produce - 120 familias
1x | leche 6 gal gracias
1x | more protein please, ran out early last week
1x | Leche (6 galones) si tienen
1x | 6 gallons milk / 6 galones leche
1x | pls call when driver is on the way
1x | rice for pasta swap ok?
1x | Turkeys for the holiday distribution??
1x | do u still have turkeys
1x | Call me b4 delivery
1x | need eggs if available
1x | No rice this time - pasta instead please
1x | How big is a mixed goods pallet? lbs?
1x | bread if you have it please
1x | Same as last week please
1x | Leche 6 galones. Muchas gracias
1x | plz add bread
1x | repeat last weeks order
1x | More protein if you can. We ran out early last wk
1x | milk 6 gal, produce 4 boxes
1x | ran out of protein early last week, more if possible
1x | Can the rice be swapped for pasta
1x | leche - seis galones - gracias
1x | Any turkeys left for our holiday distribution
1x | NO FREEZER SPACE this week
1x | Diapers?
1x | Bread please if any is available
1x | call first
1x | 6 galones leche
1x | need 6 gallons of milk and 4 boxes of produce
1x | protein!! we ran out early last week
1x | Eggs pls
1x | need enough produce for 120 families
1x | freezer is full this week - nothing frozen please
1x | 8 milk gallons and 10 produce boxes needed
1x | mixed goods pallet - how big?
1x | turkeys left? holiday distribution
1x | 6 gal milk & 4 boxes produce please
1x | Milk 8 gallons, produce 10 boxes, thank you
1x | pls add 8 gal milk + 10 boxes of produce
1x | Could we get more protein? Ran out early last week
1x | any bread?? add it
1x | Cancel oats
1x | do you have diapers this month
1x | Swap the rice for pasta pls
1x | remove the oats line - ordered by mistake
1x | Produce for 120 families please
1x | Add bread
1x | Please cancel oats line
1x | Any diapers? families keep asking
1x | How much is on the MIXED GOODS pallet
1x | we need eggs
1x | no room in our freezer this week
1x | 120 families - need produce
1x | Any eggs?
1x | what are the dimensions of the mixed goods pallet
1x | MIXED GOODS - how big is the pallet and what is on it
1x | Milk 6 gal. Produce 4 boxes.
1x | same as last time
1x | if possible more protein, we ran out early last week
1x | Leche 6 galones por favor
1x | produce 4 120 families
1x | leche x6 galones gracias
1x | More meat/protein please - ran out early last week
1x | Turkeys? Holiday distribution coming
1x | pasta not rice please
1x | volunteers leave at noon, come before 11
1x | 6 galones de leche. Gracias
1x | any turkeys left
1x | 8 gallons milk and 10 boxes produce please
1x | more protein if possible (ran out early last week)
1x | how big is mixed goods pallet
1x | cancel oats line pls
1x | Same as last week!
1x | Mixed goods pallet size? We only have a van
1x | Holiday distribution - any turkeys left?
1x | We dont have freezer space this week
1x | no freezer space this wk
1x | Bread if you have any
1x | 6 milk (gal) 4 produce (boxes)
1x | Pls cancel the oats
1x | same as last week thx
1x | Still have turkeys for the holidays?
1x | Leche: 6 galones
1x | please add bread if available
1x | take off the oats line
1x | Bread too if you have it
1x | leche 6 galones gracias!!
1x | Same order as last week
1x | Can we get pasta in place of rice?
1x | EGGS
1x | need 8 gal milk and 10 bxs produce
1x | Need produce - 120 families
1x | diapers if any
1x | cancel oats please
1x | produce for 120 families (holiday week)
1x | Need milk 8 gallons + produce 10 boxes
1x | add bread pls
1x | Eggs if you have them
1x | Do you have diapers
1x | Diapers please if any came in
1x | Leche 6 galones
1x | any diapers?
1x | Volunteers leave at noon. Please deliver before 11
1x | need diapers - do you have any
1x | call me before
1x | protein - more if possible, ran out early last week
1x | volunteers out at noon, before 11 please
1x | Any turkeys left for the holiday distribution
1x | 6 galones de leche gracias
1x | turkeys for holiday dist?
1x | How big is the MIXED GOODS pallet and can we split it
1x | Diapers??
1x | Leche por favor - 6 galones
1x | leche 6 galones
1x | Have any diapers?
1x | how tall is the mixed goods pallet
1x | Need 6 gal milk / 4 boxes produce
1x | same as last week pls
1x | eggs needed
1x | call me before please
1x | We ran out of protein early last week. More if possible please
1x | swap rice for pasta?
1x | Rice out and pasta in please
1x | Leche - 6 galones - gracias
1x | cancel the oats
1x | Any turkeys left? Holiday distribution on our end
1x | No freezer space
1x | diapers - any?
1x | Freezer is full this week
1x | Cancel the oats line
1x | PRODUCE FOR 120 FAMILIES
1x | Seis galones de leche. Gracias
1x | Do you have diapers in stock
1x | Same as last week.
1x | any diapers
1x | Call me before pls
1x | leche (6 gal) gracias
1x | need produce 120 fam
1x | Please send more protein if possible, we ran out early last wk
1x | Produce for our 120 families
1x | volunteers leave at noon, pls before 11
1x | milk 8 gal, produce 10 boxes
1x | can we swap rice for pasta
1x | more protein pls - ran out early last week
1x | Turkeys left?
1x | Need eggs!
1x | oats line - cancel please
1x | Leche 6 gal. gracias
1x | Same as last wk
1x | Cancel oats line
1x | 6 gal milk and 4 produce boxes
1x | we need 8 gallons of milk plus 10 boxes of produce
1x | Volunteers leave at 12:00, please before 11:00
1x | size of MIXED GOODS pallet?
1x | our volunteers leave at noon, before 11 please
1x | Call me before delivery
1x | Need produce for 120 families
1x | We have no freezer space this week
1x | Please more protein if possible, we ran out early last week
1x | Need 6 gal milk and 4 boxes produce
