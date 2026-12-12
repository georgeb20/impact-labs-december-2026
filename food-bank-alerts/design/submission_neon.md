1. **Sync Q1/Q3:** Q3 cites inventory and fill rules, yet Q1 omits shortages, 4 CSV inputs, and single-order review.
2. **Move API demo to Faked:** Facts list it under mocked; note the packaged Skill targets the Claude app.
3. **Fix claims:** Drop unsupported "without learning a new app"; use "partner pantries" and "order lines."
4. **Trim:** Cut unexplained "Problem 1"; fold manual steps into Faked.

## What Does It Do?
Staff read one order at a time; pantries often learn of changes at delivery. Each morning, our Claude Skill checks 4 existing CSVs for shortages and reads English and Spanish comments two days ahead. Clear requests become order lines (rerouting a 3-case oats cancel); conflicts become draft emails ("freezer is full" vs. 38 frozen cases on 4 other orders).

## Who Is It For?
**The Programs Facilitator** (who already has Claude) opens one Excel file: 6 of 47 pantries need contact today, each with an email to approve. **Warehouse staff** get printed order lines: 15 of 33 orders with requests are ready to key in; 18 missing amounts are highlighted. **95+ partner pantries**, many volunteer-run, hear of changes before delivery.

## What's real and what's faked
**Real:** Runs end to end on sample CSVs: Python does stock math; code checks every email number. Matched past staff entries: 62/62 items, 35/35 case counts. **Faked:** All data is invented; shortages assume due-date then order-time priority (rule unknown). Demo ran via Claude API; the packaged Skill targets the Claude app. Nothing auto-sends or edits Primarius.
