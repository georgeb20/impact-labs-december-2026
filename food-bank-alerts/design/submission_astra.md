## What Does It Do?

Our Claude Skill helps staff catch order problems two days before the truck arrives. Each morning, it reads English and Spanish comments across each pantry’s orders.

- **Clear requests become order lines.** A pantry asks to cancel oats on the wrong order. Claude finds the 3 cases on another order and lists them for staff to remove.
- **Conflicts become questions.** A pantry says its freezer is full, but 4 other orders include 38 frozen cases. Claude drafts an email asking whether to hold them.

## Who Is It For?

**The Programs Facilitator** at Montgomery County Food Bank opens one Excel file. In the demo, 6 of 47 pantries need attention today. Each has an email ready to approve.

**Warehouse staff** get a printed list of requests. Of 33 orders with requests, 15 are ready to key in. The 18 missing amounts are highlighted.

**More than 95 partner agencies**, many run by volunteers, can hear about changes before the truck arrives without learning a new app.

## What's real and what's faked

**Real:** The demo ran end to end through the Claude API using the Skill’s rules. On past sample orders, it matched staff entries for 62 of 62 items and 35 of 35 case counts. Python does the math. Code checks every number in every email.

**Simulated:** All data is invented, including inventory from Problem 1. We assume orders are filled by due date, then order time. The warehouse’s actual rule is unknown.

Staff send emails and enter changes in Primarius by hand.
