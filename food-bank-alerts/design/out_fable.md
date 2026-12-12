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
