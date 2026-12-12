# Problem 3: Facilitator Alert Engine — final solution flow

Montgomery County Food Bank · Claude Impact Lab · Dec 12, 2026 · final as of about 1:15 PM
Shaped with geo in the thread. Reviewed by Astra and Neon against brief sections 5 and 6. Numbers checked against the sample files.

---

## 1. Problem and user

> The Programs Facilitator has no easy way to see which pantries are about to get a different order than they expected, from cut items or ignored notes, in time to warn them before delivery or pickup.

- **User:** the Programs Facilitator, the office staff member who takes most pantry calls. Has Claude.
- **Also served:** the warehouse lead (gets a printed or emailed sheet, has no Claude).
- **Staff owner:** _TBD. Ask in the room._
- **What we build:** a morning **alert engine**. It reads the Primarius exports, raises alerts, and drafts **one email per pantry** for the Facilitator to approve and send.

## 2. The idea in one picture

```
Primarius exports (Dec 11 snapshot)
   orders · order lines · portal food list · warehouse pallet list   (+ partners, calendar: optional)
        │
        ▼
 Python (exact): open orders, demand vs stock, frozen sums, unposted stock, cuts
 Claude (language): read EN/ES comments → clashes, requests as proposed order lines, questions
        │
        ▼
 ONE Excel file
   Tab 1 Partner Alerts   → one row per pantry, all its alerts, a drafted email (EN/ES), Approve/Edit/Skip, Told?
   Tab 2 Warehouse Sheet  → likely shortages + proposed fill plan, unposted stock to release, comment lines to key in
   Tab 3 Call Lookup      → every open order, for answering calls fast
        │
        ▼
 Facilitator approves → sends emails from own account · hands Warehouse Sheet to the lead
```

Two families of alerts, matching geo's framing: **comment alerts** (what the pantry said) and **stock alerts** (what the warehouse really has vs what the portal shows and what orders ask for).

## 3. Inputs

All are Primarius-style exports from Fri, Dec 11. No live feed, as the brief requires.

| # | File | Key columns | What we use it for | Need |
|---|---|---|---|---|
| 1 | **Orders** `p3_orders.csv` (325) | order_no, partner_id, placed_at, requested_date, delivery_or_pickup, status, comment_box | Open orders (status Entered/Reviewed = 153 orders, 65 pantries, 105 with comments). Comments to read. Delivery date + order time for first-come ranking | Must |
| 2 | **Order lines** `p3_order_lines.csv` (2,933) | item_code, storage, cases_ordered/released/picked, line_result | Each pantry's cart, demand per item, frozen sums. Past lines: **62 hand-keyed comment lines** (35 added + 27 placeholders) as our accuracy test; **141 past cuts** for the confirmed-cut replay | Must |
| 3 | **Portal food list** `p3_available_food_list.csv` (55 items) | item_code, description, storage, packing, cases_available, price, limit_per_agency | Match comment words to items. Convert units ("6 gallons milk" + packing 4/1 GAL → 2 cases). Price (eggs $7.25/case) and per-partner limits. "The portal shows X" | Must |
| 4 | **Warehouse pallet list** `p1_inventory_on_hand.csv` (309 pallets) | item_code, cases_on_hand, cases_on_open_orders, posted_to_portal, est_days_left, location | True stock and **stock not on the portal** (47 pallets, 1,570 cases). Reconciles with file 3: portal = posted on-hand − open orders (milk 219 − 15 = 204) | Must |
| 5 | Partners `shared_partners.csv` | has_freezer/cooler, families_per_week, orders_placed_by | Context on alerts. Route the email to the school counselor when one placed the order. `has_freezer` is **context only**: it looked unreliable (no-freezer pantries order frozen food as often as others) | Optional |
| 6 | Distribution calendar `shared_distribution_calendar.csv` | partner_id, date | Rank: contact pantries that hand out food soonest first (61 of 65 open-order pantries are on it) | Optional |
| — | Delivery sheets | — | **Not used.** No open orders appear on them yet. Phase 2 | — |
| — | Call log | — | **Not used.** It's invented. Only used to explain why this matters | — |

## 4. The alerts

### A. Comment alerts (Claude reads, Python checks)

| ID | Alert | How | Example | Goes to |
|---|---|---|---|---|
| A1 | **Can't take it:** the note says no, the order says yes | Claude extracts the limit (freezer full, no cooler space, cancel X) with a quote. Python checks it against **all of that pantry's open orders that week** | P-009 wrote "Freezer is full this week" on SO900588, which has no frozen food. Its other orders carry **38 frozen cases** (Dec 14–18) | Partner email (asks first) + Warehouse Sheet if they say pull it |
| A2 | **Request → proposed order line** | Claude maps "6 gallons of milk" to D2001, and Python converts with packing (4/1 GAL → 2 cases), checks price, limit and stock | "Need eggs," "Leche 6 galones," "any turkeys left?" | Warehouse Sheet (lines to key in, after approval) + partner email ("We've asked for 2 cases of milk") |
| A3 | **Question / swap / timing** | Claude sorts it and drafts a reply using facts from files 3 and 4 only | "How big is the mixed goods pallet?", "rice instead of pasta" | Partner email |

### B. Stock alerts (Python only)

| ID | Alert | How | Example | Goes to |
|---|---|---|---|---|
| B1 | **Likely cuts (shortage forecast)** | For each item: open-order demand vs cases on hand. Fill by delivery date, then order time (our assumption; see Q17). Flag the lines likely to be cut | **8 items short:** flour (108 asked vs 74 on hand → 6 orders likely cut, e.g. SO900404, P-019), cabbage, oats, oranges, pork loin, cooking oil, mixed goods, produce mixed pallet | Partner email ("your flour may come short") + Warehouse Sheet (shortage + proposed fill plan, which the lead changes as they see fit) |
| B2 | **In the warehouse, not on the portal** | Unposted pallets for items that are short (B1) or requested (A2) | **Eggs:** portal 83, warehouse 141, open orders ask 97. Posting the held pallet covers it. **Diapers:** portal 79, warehouse 115, asked 85. Also pork loin and oats | Warehouse Sheet ("Can these be posted or offered?") |
| B3 | **Confirmed cuts** (after the warehouse processes) | Ordered vs released vs picked, ignoring "reduced" lines with no real change | SO900641: 10 frozen protein ordered, 0 kept. In the sample this is only a replay (all cuts are on past orders) | Partner email |

**Running totals:** stock checks add up all requests per item ("these comments together ask for 40 of the 83 egg cases"), so ten "yes" answers can't add up to more than exists.

## 5. The flow

1. **Download.** Each morning, before the warehouse processes orders (48h out), the Facilitator downloads files 1–4 from Primarius (and 5–6 if they keep them). *(Person, about 3 minutes)*
2. **Run.** They attach the files in the Claude app and type **"Run the morning alert check."** *(Person)*
3. **Check stock.** Python keeps open orders, builds demand per item, compares it to true stock and the portal, forecasts likely cuts (B1), finds unposted stock (B2) and confirmed cuts (B3). *(Skill)*
4. **Read comments.** Claude reads every open-order comment, in English or Spanish, and returns structured items with a quote: limit / cancel / request (item + quantity) / swap / question. Python checks them: A1 against frozen sums, A2 with unit conversion, price, limit, stock and running totals. *(Skill)*
5. **Draft emails.** Python merges all alerts **per pantry**, ranked by distribution date and severity. Claude writes **one short email per pantry** (English, or Spanish if they wrote in Spanish), using only checked facts. Python fills in every number and checks that each one in the draft matches the data. *(Skill)*
6. **Get the Excel file.** *(Skill)*
   - **Partner Alerts:** one row per pantry. Columns: priority, partner ID, contact route (partner or school counselor), next distribution, orders, alert types, the pantry's words, proof, email subject, email body (EN/ES), Decision (Approve/Edit/Skip), Told?
   - **Warehouse Sheet:** B1 shortages with proposed fill plan, B2 unposted stock to consider, A2 proposed lines to key in, and A1 pulls once a pantry confirms. Stamped "stock as of Dec 11, 6:30 AM."
   - **Call Lookup:** every open order: status, items, likely cuts, comment and the alert raised.
7. **Decide.** The Facilitator approves, edits or skips each email. *(Person)*
8. **Send and hand off.** They send approved emails from their own account, tick "Told?", and print or email the Warehouse Sheet to the lead. The warehouse decides every cut, pull and posting. *(Person)*

**We build steps 3–6.** A person does 1, 2, 7 and 8.

### Example email (B1 + A3, P-019, SO900404 pickup Dec 16)

P-019's comment: "volunteers leave at noon, come before 11."

> Subject: Your Dec 16 pickup (SO900404): heads-up before we pack
> Hi, a quick note before your Dec 16 pickup. Flour is running short this week, so your 8 cases may come in lower or not at all. We'll confirm once the warehouse processes your order. We saw your volunteers leave at noon and will pass that on so your pickup is ready before 11. Reply here if anything changes. — MCFB Programs

## 6. Who does what

- **Python (exact, never guesses):** filtering, joins, demand vs stock, fill-plan forecast, frozen sums, unit conversion, price and limit checks, running totals, unposted stock, merging per pantry, filling and checking every number in drafts.
- **Claude (language):** reading messy EN/ES comments into structured items with quotes and item matches, and writing short, warm, plain emails.
- **People:** the Facilitator approves every email. The warehouse lead decides every cut, pull, added line and posting.

## 7. Rules we hold to

- Exports only. Nothing reads from or writes to Primarius live.
- Nothing is sent or changed automatically. Every email is approved, and every warehouse action is the lead's call.
- IDs, not names. No phone numbers or addresses. The Facilitator uses their own contacts.
- No new app for pantries. They get a normal email.
- Alerts ask; they don't order. "May come short," "Can you take these?", "Can these be posted?"
- Every stock statement says "as of Dec 11."

## 8. Limits we say out loud

- **One snapshot.** The forecast is firm for the **89 orders due Dec 14–15** and only an early warning after that. It can't be back-tested, because there's no older stock snapshot.
- **We check, we don't reserve.** Running totals reduce, but don't remove, double-promising.
- **Fill rule is assumed** (delivery date, then order time). The real rule is Q17.
- **The two stock views disagree with the orders.** The pallet list counts only 15 cases of milk on open orders, while open orders ask for 106. Either only released orders are counted, or the portal over-promises. Ask staff. If it's the second, that's a finding in itself.
- **Comment → line accuracy** is measured against the 62 hand-keyed lines on past orders. We report the score, whatever it is.

## 9. Build plan (about 1:15 PM now, submit 3:30)

| Priority | Piece | Target |
|---|---|---|
| Must | Load files 1–4, open orders, demand vs stock, B1 forecast | 1:45 |
| Must | Claude reads comments → A1, A2, A3 (structured, with quotes) | 2:05 |
| Must | Merge per pantry, draft emails, Excel with Partner Alerts + Warehouse Sheet | 2:30 |
| Should | B2 unposted stock, running totals, A2 accuracy vs 62 past lines | 2:40 |
| Could | Call Lookup tab, B3 replay, calendar ranking, counselor routing | if time |
| — | README, 90-second video, submit | 2:45–3:30 |

Cut order if late: Could items → B2 → Spanish emails. Never cut A1, B1 or the email drafts.

**Tech:** build and test locally with Python + the Claude API (the $200 credit covers the dev runs and the accuracy test on 62 lines). Hand off as a **Claude Skill** (instructions + the same Python), so the food bank needs no API key. The key lives in `ANTHROPIC_API_KEY` and is never committed. No agents: Primarius can't be reached automatically, and a person approves everything.

## 10. Demo (90 seconds)

1. **In:** 4 exports dropped into Claude → "Run the morning alert check."
2. **Stock:** "Flour: 108 cases ordered, 74 exist. These 6 orders will likely be cut, so warn them now, not at the truck."
3. **Hidden stock:** "Eggs: the portal shows 83, the warehouse has 141. Pantries asked for 97. Release the held pallet?"
4. **Comments:** P-009 "freezer full" vs 38 frozen cases on its other orders. "Leche 6 galones" → 2 cases of D2001.
5. **Out:** one approved email per pantry, plus the Warehouse Sheet. **A person still decides** every send and every cut.

## 11. Questions for the room (Jacob Rosenberg, Francisco Zhou, MCFB staff)

- **Q14 (ask today):** How does someone pull these exports from Primarius, and how early in the day?
- **Q17 (ask today):** When stock is short, how does the warehouse decide who gets cut?
- Why are some pallets not posted to the portal, and could the Facilitator offer them?
- Does the portal's "cases available" subtract orders that are only Entered/Reviewed?
- Who reads comment-box notes today, and when?
- Can your Claude accounts use Skills with code execution?
- Do pantries prefer email or text, and how do you know who prefers Spanish?
- **Who would own this tool?**

## 12. Out of scope (README "what's next")

Driver windows / "where's my truck" (delivery sheets), automatic sending, writing lines into Primarius, live inventory, reservations, scheduled or agent runs (a Claude Duet morning reminder could prompt the run), and a general "everything unposted" list.

## 13. What we deliver: a Claude Skill

**The deliverable is a Claude Skill**, plus the hackathon's required README and video. There's no app, website, server or API key for the food bank.

| Item | What it is |
|---|---|
| `food-bank-alerts.zip` (the Skill) | `SKILL.md` (the instructions Claude follows: read the 4 files, run the checks, read comments, draft one email per pantry, build the Excel file), `alerts.py` (the exact math), an email template and a sample output |
| `README.md` (team template) | Problem, user, staff owner, 5-step install, how to run it each morning, inputs and outputs, limits, what's next |
| Sample run | The Excel file produced from the sample data |
| Video | 90 seconds (script below) |

### Where it runs

- **At the food bank (next month):** inside the Facilitator's own Claude app. They add the Skill once. Each morning they open a chat, attach the 4 exports and type "Run the morning alert check." The Python runs in Claude's built-in code sandbox, and Claude in the same chat reads the comments and writes the emails. Requires Skills and code execution turned on in their Claude settings (ask staff). Fallback: a Claude Project with the same instructions.
- **Today (build):** on geo's Mac with Claude Code (Opus). For fast tests, `alerts.py` runs from the terminal and calls the Claude API with the $200 credit. The key lives in `ANTHROPIC_API_KEY`, is never committed, and `.env` is in `.gitignore`.
- **Demo:** record it in geo's Claude app using the Skill, so judges see what the Facilitator will use. If the Skill misbehaves, the fallback is the Excel file from the Mac run.

### Install (for the README)

1. Download `food-bank-alerts.zip`.
2. In Claude: Settings → Capabilities, turn on code execution and Skills.
3. Settings → Skills → Upload skill → choose the zip.
4. Open a new chat and attach the 4 Primarius exports.
5. Type "Run the morning alert check," then download the Excel file.

## 14. Demo video script (90 seconds)

| Time | Show | Say |
|---|---|---|
| 0:00–0:10 | Title | "Pantries find out their order changed when the truck shows up, and their comment-box notes get missed." |
| 0:10–0:20 | 4 exports attached in Claude, "Run the morning alert check" | "Every morning the Facilitator drops in exports they already have." |
| 0:20–0:40 | Warehouse Sheet | "Flour: 108 ordered, 74 on hand, so 6 pantries will likely be cut. We warn them now. Eggs: the portal shows 83, the warehouse has 141." |
| 0:40–1:05 | Partner Alerts | "P-009 wrote 'freezer is full,' and its other orders carry 38 frozen cases. 'Leche 6 galones' becomes 2 cases of milk, with a Spanish email." |
| 1:05–1:20 | Edit an email, Approve, tick Told? | "Nothing is sent automatically. The warehouse decides every cut." |
| 1:20–1:30 | Close | "Built on their exports, in the Claude they already use. Owner: [staff name]." |

Record from a finished run on the sample data, not live. Film at about 2:50.
