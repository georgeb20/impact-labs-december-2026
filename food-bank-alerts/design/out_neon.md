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
