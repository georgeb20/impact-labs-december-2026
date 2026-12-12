# Submission answers

## What does it do?

Montgomery County Food Bank pantries type requests into a comment box that staff read one order at a time, and pantries often find out what changed only when the truck arrives. Each morning, our Claude Skill reads the 4 exports staff already pull and does two jobs:

- **Comments become order lines.** "Leche 6 galones" becomes "Add milk: 2 cases", and a cancel written on the wrong order goes to the order that has the item.
- **Problems surface early.** Pantries the truck would surprise get flagged two days ahead. For example, one pantry wrote "freezer is full" but has 38 frozen cases coming. Claude drafts the heads-up email.

Claude reads the comments in English and Spanish and writes the emails. Python does every number.

## Who is it for?

**The Programs Facilitator,** who takes most partner calls and already has Claude. They open one Excel file: 6 pantries to contact today (out of 47 checked), each with an email ready to approve.

**Warehouse staff,** who stop retyping comments. They get a printed sheet of order lines ready to key in, and anything missing an amount is highlighted.

**The 95+ partner pantries,** many run by volunteers, who hear about changes before the truck instead of at pickup.

## What's real and what's faked?

**Real:**
- The full pipeline runs end to end on the hackathon's sample exports. Claude reads every comment and drafts the emails, Python does the stock math, and code checks every number in every draft.
- Comment-to-order-line matched the lines staff keyed by hand on past orders: 62 of 62 items and 35 of 35 case counts.

**Mocked or assumed:**
- All data is the invented sample CSVs. The warehouse inventory comes from the Problem 1 dataset.
- Shortages assume orders are filled by due date, then order time; the warehouse's real rule is unknown.
- No email is sent, and nothing is written to Primarius. Staff copy and send by hand.
- Our demo run used the same Skill rules through the Claude API on a laptop. The packaged Skill (`dist/food-bank-alerts.zip`) is built for the Claude app, which needs no API key.
