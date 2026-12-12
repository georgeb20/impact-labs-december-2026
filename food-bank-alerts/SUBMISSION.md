# Submission answers

Final version: Astra wrote it, Neon reviewed and tightened it. Reviews are in `design/submission_*.md`.

## What Does It Do?

Staff read pantry comments one order at a time, and pantries often learn what changed only at delivery. Each morning, our Claude Skill reads 4 exports staff already pull, two days before the truck:

- **Clear requests become order lines.** A pantry asked to cancel oats on the wrong order, so Claude routes the removal to the order that actually has the 3 cases.
- **Conflicts become draft emails.** A pantry wrote "freezer is full," but its other 4 orders carry 38 frozen cases.

Claude reads the comments in English and Spanish and writes the emails. Python does every number.

## Who Is It For?

**The Programs Facilitator**, who already has Claude, opens one Excel file: 6 of 47 pantries need contact today, each with an email ready to approve.

**Warehouse staff** get printed order lines. 15 of the 33 orders with requests are ready to key in, and the 18 missing an amount are highlighted.

**95+ partner pantries**, many run by volunteers, hear about changes before delivery.

## What's real and what's faked

**Real:** It runs end to end on the sample exports. Python does the stock math, and code checks every number in every email. On past orders it matched what staff keyed by hand: 62 of 62 items and 35 of 35 case counts.

**Faked:** All data is invented. Shortages assume orders are filled by due date, then order time, since the warehouse's real rule is unknown. Our demo ran through the Claude API; the packaged Skill is built for the Claude app. Nothing sends automatically or edits Primarius.
