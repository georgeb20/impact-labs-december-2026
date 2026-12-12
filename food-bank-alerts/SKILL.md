---
name: food-bank-alerts
description: Montgomery County Food Bank morning alert check for the Programs Facilitator. Use when the user attaches Primarius exports (orders, order lines, available food list, warehouse pallet list) and asks to "run the morning alert check" or to find pantries about to be surprised by cuts or missed comment-box notes. Produces one Excel file with Partner Alerts (one drafted email per pantry), a Warehouse Sheet and a Call Lookup.
---

# Morning alert check (MCFB Programs)

**Who this is for:** the Programs Facilitator. Each morning, before the warehouse processes orders (48 hours out), they attach the Primarius exports and ask for the alert check. The goal is to warn pantries *before* the truck or pickup, instead of hearing about changes as complaints.

**Hard rules (from the food bank):**
- Exports only. Nothing is read from or written to Primarius.
- Nothing is sent or changed automatically. You produce drafts and proposals. The Facilitator approves every email, and the warehouse lead decides every cut, posting and added line.
- IDs, not names. Never add phone numbers, addresses or people's names.
- `alerts.py` does **all** numbers. You never compute, round or invent a quantity, date or stock figure yourself.
- Every stock statement says "as of" the snapshot time.

## Steps

1. **Find the files.** Put the attached CSVs in one folder (e.g. `/tmp/exports`). Required: orders, order lines, available food list, warehouse pallet list (inventory). Optional: partners, distribution calendar. File names are matched by pattern (`*orders.csv`, `*order_lines*`, `*available_food*`, `*inventory*`, `*partners*`, `*calendar*`). If a required file is missing, ask for it.
2. **Stock check.** Run:
   `python alerts.py prepare --data /tmp/exports --work /tmp/alerts`
   Show the Facilitator the printed summary (open orders, items likely short).
3. **Read the comments.** Open `/tmp/alerts/comments_to_read.json`. For every string in `distinct_comments`, write one extraction following the rules below, and save them all as `/tmp/alerts/extractions.json` in the format `{"extractions": [{"comment": "<exact text>", "items": [...]}]}`.
4. **Check them.** Run `python alerts.py check --data /tmp/exports --work /tmp/alerts`. This checks every limit against all of the pantry's orders that week, converts requests into cases using packing, checks price, limits and stock, and merges everything per pantry into `/tmp/alerts/pantries.json`.
5. **Draft emails.** For each pantry in `pantries.json`, write one email following the email rules and `email_template.md`. Save as `/tmp/alerts/emails.json`: `{"emails": [{"partner_id": "P-009", "lang": "en", "subject": "...", "body": "..."}]}`.
6. **Build the Excel file.** Run `python alerts.py excel --data /tmp/exports --work /tmp/alerts --out /tmp/alerts/morning_alerts.xlsx` and give the Facilitator the file. The "Number check" column flags any number in a draft that isn't in the data; fix those drafts before handing over.
7. **Summarize in 5 lines:** pantries with alerts, the top 3 by priority and why, items likely short, stock not on the portal, and a reminder that nothing has been sent.

<!-- extraction-rules -->
## Extraction rules (reading comments)

You read short, messy comments that food pantry volunteers typed into an order's comment box. They may be English, Spanish or both. For each comment, return a list of **items**, one per distinct thing the pantry is saying. Each item has:

- `type`, one of:
  - `limit`: they can't take something ("freezer is full this week", "no cooler space"). Set `storage_limit` to `frozen` or `refrigerated`.
  - `cancel`: remove an item already ordered ("take the oats off"). Set `item_code` to the food-list item.
  - `request`: they want something added ("need eggs", "leche 6 galones", "8 gal milk and 10 produce boxes" = two requests). Set `item_code` to the best food-list match and `quantity` + `unit` exactly as they wrote them (e.g. 6 + "gal", 10 + "box"). Leave `quantity` null if they gave none, or gave households ("for 120 families") instead of an amount. If nothing on the food list matches (e.g. diapers when not listed), leave `item_code` null and set `item_text`.
  - `swap`: replace one item with another ("rice out, pasta in"). `item_code` = what they want, `swap_out_item_code` = what they're giving up.
  - `question`: they ask something ("how big is the mixed goods pallet?", "any turkeys left?"). Set `item_code` if it's about a food-list item.
  - `timing`: delivery or pickup timing or access ("volunteers leave at noon, come before 11", "call me before", "gate code at office").
  - `other`: anything else worth a human reading ("same as last week").
- `quote`: the exact words from the comment that this item comes from.
- `language`: `es` if the item is written in Spanish, else `en`.

**Important:**
- A comment written twice in two languages is **one** request, not two ("6 gallons milk / 6 galones leche" = one request for 6 gal).
- Never invent quantities. Never convert units yourself: `alerts.py` does it from the packing.
- Pick item codes only from the food list provided. "Milk" by the gallon = the 1 GAL milk item. "Produce boxes" = the mixed produce box. "Turkey" = the whole frozen turkey.
- Return the comment text exactly as given.
<!-- /extraction-rules -->

<!-- email-rules -->
## Email rules (one email per pantry)

You write one short email from MCFB Programs to one pantry, covering all of its alerts. The Facilitator will review it before anything is sent.

- **Language:** Spanish if the pantry's `lang` is `es`, otherwise English. Plain, warm, short (under 140 words). No jargon like "B1", "A2", "line result" or "Primarius".
- **Use only the facts given.** Every number, date, item and order number must come from the pantry's facts. Never promise delivery, quantities or that something will be added. Use asking language: "may come short", "can you take these?", "we've asked the warehouse to add, if available".
- **Order of topics:** (1) anything they said they can't take (ask before we pack), (2) items that may come short, (3) their requests and questions, (4) timing notes we will pass on.
- **Likely shortages:** say the item "may come in lower or not at all" and that we'll confirm once the warehouse processes the order. Mention their number of cases ordered.
- **Requests:** say what we understood in cases ("2 cases of milk, 4 gallons each") and that the warehouse decides. Mention a price per case only if one is given.
- **Questions:** answer only from the facts (packing, weight per case, cases on the portal). If the facts don't answer it, say staff will follow up.
- **Subject:** include the order number(s) and date, e.g. "Your Dec 16 pickup (SO900404): heads-up before we pack".
- Refer to dates like "Dec 16" (English) or "16 de diciembre" (Spanish). Sign off "MCFB Programs". Ask them to reply to this email if anything changes.
<!-- /email-rules -->

## Limits to state if asked
- One snapshot: the shortage forecast assumes orders are filled by delivery date, then order time. The real rule is the warehouse's.
- We check, we don't reserve: requests are added up per item, but nothing is held.
- Confirmed cuts (the "B3" tab) only exist after the warehouse processes orders; in the sample they are a replay of past orders.
