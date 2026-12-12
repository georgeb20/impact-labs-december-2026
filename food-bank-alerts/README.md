# Morning Alert Check for the Programs Facilitator

**Team:** geo (solo, building with Claude)
**Problem:** Partner ordering (Problem 3)
**Built at:** Houston Claude Code Impact Lab, December 12, 2026

## In one line

Each morning, before the warehouse processes orders, a Claude Skill reads the Primarius exports and tells the Programs Facilitator which pantries are about to get a different order than they expect. The cause is either a likely cut or a comment-box note nobody acted on. It also drafts one email per pantry for the Facilitator to approve.

## Who it's for

- **The Programs Facilitator**, who takes most partner calls and already has Claude.
- **The warehouse lead**, who gets a printed Warehouse Sheet and doesn't need Claude.
- **Staff owner:** _to be named by MCFB_.

## What it does

**In:** four exports staff can already pull:
- orders
- order lines
- the portal's Available Food List
- the warehouse pallet list

Partners and the distribution calendar are optional.

**Out:** one Excel file covering only the orders the warehouse processes next. The sample snapshot is Friday morning, so that's orders due Mon Dec 14–Tue Dec 15. Partners can still change these orders, and the warehouse processes each order 48 hours ahead. The checks still read the whole week, so a "freezer is full" note is compared with every frozen case that pantry has coming.

| Tab | What's on it | Who uses it |
|---|---|---|
| **1. Key into Primarius** | One row per order: the pantry's own comment next to the order lines Claude read from it ("Need 8 gallons of milk" becomes "Add Milk 1 gal asst: 2 cases (8 gal asked)"). Cancels become removals, including one written on the wrong order: P-040 asked to cancel oats on SO900643, so the sheet says "Remove Oats: 3 cases" on SO900431, where the oats actually are. 15 orders are ready; 18 that gave no amount are yellow, marked "amount not given". Programs prints it for the warehouse, which keys orders in today and has no Claude seats. | Warehouse staff, printed |
| **2. Contact today** | Only the pantries the truck would surprise (freezer clashes, real shortages): 6 of the 47 checked. Each row has the issue in one plain sentence and a one-way "what to expect" email (English or Spanish) to approve and send. Red rows are freezer clashes. | Programs Facilitator |

**What counts as urgent:** the truck brings something the pantry said it can't take (freezer full, but frozen cases are coming), an item they tried to cancel is still coming because they wrote it on the wrong order, or a real shortage of something they ordered. Donated mixed pallets that always vary are left out. Routine comment requests go on the key-in sheet, not to the Facilitator. Who gets cut is still the warehouse's call; the tool only warns pantries about it.

**Alerts it raises**

| ID | Alert | Example from the sample data |
|---|---|---|
| A1 | **The note says no, the orders say yes.** Checked across all of the pantry's open orders that week. | P-009 wrote "Freezer is full this week" on SO900588, an order with no frozen food. Its other orders that week carry **38 frozen cases**. |
| A1 | Cancel request for an item on a *different* order, or on none | P-005: "Cancel the oats line" on SO900716, but the oats are on SO900301. |
| A2 | **Request → proposed order line** in cases, using the packing | "Leche 6 galones" becomes D2001 MILK 1 GAL (4/1 GAL), 2 cases. |
| A3 | Questions, swaps and timing notes | "How big is the MIXED GOODS pallet?", "volunteers leave at noon, come before 11" |
| B1 | **Likely cuts:** open-order demand compared with cases on hand | Flour: 108 cases asked vs 74 on hand, so 6 orders are likely cut. 8 items are short in all. |
| B2 | **In the warehouse, not on the portal** | Eggs: the portal shows 83, the warehouse has 141, and open orders ask for 97. |
| B3 | Confirmed cuts after processing | Replay only in the sample. |

On the sample snapshot (Fri Dec 11), there are 153 open orders across 65 pantries. 47 pantries with orders due by Tue Dec 15 are checked, and **6 need a heads-up today**. The window is a setting: `--window 2` business days.

## How to try it

**At the food bank (no API key needed):**
1. Zip this folder as `food-bank-alerts.zip`, without `dev/` or `sample_output/`.
2. In Claude, go to Settings → Capabilities and turn on code execution and Skills.
3. Go to Settings → Skills → Upload skill, and choose the zip.
4. Open a new chat, attach the 4 Primarius exports, and type **"Run the morning alert check."**
5. Download `morning_alerts.xlsx`. Approve, edit or skip each email, and send the approved ones from your own email account.

**On a laptop (developer run):** this uses the Claude API for the two language steps.
```bash
pip install anthropic openpyxl
export ANTHROPIC_API_KEY=...          # never commit it
python dev/run_local.py --data ../data --work sample_output
```
Claude's output is cached in `sample_output/cache/`, so re-runs give the same result without calling the API.

The math alone runs with no AI:
```bash
python alerts.py prepare --data ../data --work out
```

## What's real and what's faked

**Works today:** the full run on the sample exports.
- **Accuracy test:** on past orders, warehouse staff hand-keyed 62 order lines from comments. Claude plus `alerts.py` proposed the same item on **62 of 62** lines and the same case count on **35 of 35** fully keyed lines. On 20 of 27 lines where staff keyed a placeholder quantity of 1, it also proposed the real count. Most of the other 7 gave a number of families instead of a quantity, so they're left for staff. Run it with `dev/accuracy.py`; results are in `sample_output/accuracy.json`.
- Stock checks, cross-order comment checks, unit conversion, per-pantry emails and the Excel file.
- Every draft is checked by code: any number in an email that isn't in the data gets flagged. In the first draft run, 2 of 61 drafts were flagged because Claude wrote "8 gallons", a number it worked out itself rather than one in the data. In the current run, 0 of 6 drafts are marked "Check numbers".

**Faked or assumed:**
- The fill rule for shortages (delivery date, then order time) is our assumption; the warehouse's real rule is unknown.
- Sending is manual.
- Confirmed cuts (B3) are a replay, because no open order has been processed in the snapshot.

**Data:** the sample files in `../data/` (`p3_*`, `p1_inventory_on_hand.csv`, `shared_*`). All invented.

## How it works

- **`alerts.py`** (plain Python) does every number:
  - open orders
  - demand vs stock, and the fill forecast
  - frozen and refrigerated sums across a pantry's week
  - packing conversion, price and per-pantry limits
  - running totals of requests
  - unposted pallets
  - merging alerts per pantry
  - checking the numbers in each draft
- **Claude** does the language:
  - reads each English or Spanish comment into typed items (limit, cancel, request, swap, question, timing), each with a quote
  - writes one short email per pantry, using only the checked facts
- **SKILL.md** holds the steps and the exact rules Claude follows. The developer run uses the same rules (Sonnet 5.5 to read comments, Opus 5.5 to write emails, both with structured outputs).
- **Nothing is sent or written anywhere automatically.** The Facilitator approves every email, and the warehouse lead decides every cut, posting and added line.

## What the food bank would need to use this

- Someone who can pull the 4 exports from Primarius each morning, before processing.
- Claude accounts with Skills and code execution turned on.
- A named owner, most likely the Programs Facilitator.

Open questions for MCFB:
- How does the warehouse decide who gets cut when stock is short?
- Why are some pallets not posted to the portal?
- Does the portal's "cases available" subtract Entered/Reviewed orders?

## What we'd build next

- Driver windows and "where's my truck", from the delivery sheets.
- A morning reminder to run the check, for example a Claude Duet prompt once Team plans get it.
- A scheduled run once exports land in a shared folder automatically.
- Tracking which alerts turned out to be right, to tune the fill rule.
