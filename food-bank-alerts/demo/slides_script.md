# Slide script: Before the Truck (written by Astra)

Talk track for `demo/slides.html` (4 slides, about 2 minutes).

### Slide 1: Before the Truck

Pantry P-009 wrote, “Freezer is full this week.” There was no frozen food on that order. But four other orders had 38 frozen cases on the way. The pantry hadn’t asked to cancel them. So Claude leaves the orders alone and drafts an email asking whether to hold those cases. That’s how Before the Truck helps the Programs Facilitator at Montgomery County Food Bank reach pantries two days before delivery.

### Slide 2: The problem

Sometimes a pantry finds out it’s short on flour as the truck unloads. The Facilitator hears about it afterward by phone. That shortage can start in the ordering portal, where stock figures don’t update right away. In the food bank’s sample data, pantries ordered 108 cases of flour when only 74 were available. Warehouse staff retype requests from the comments one order at a time. That makes a misplaced request easy to miss. P-040 asked to cancel oats on an order with no oats.

### Slide 3: How it works

We use four files staff already pull to check each pantry’s orders together for the whole week. Claude reads comments in English and Spanish. Python totals the cases, checks stock, and verifies every number Claude writes. On the warehouse sheet, the three cases of oats are marked for removal from the order that actually has them. The Facilitator’s sheet includes the draft email about the freezer. In testing, we matched all 62 items and all 35 case counts staff entered by hand.

### Slide 4: What’s next

Next, we’ll schedule Primarius to send those four files at six every morning. The check will run automatically, and Claude Duet will bring both sheets to the Facilitator. A clear instruction like “cancel” will show up as a proposed edit. When a note conflicts with an order, the draft email will ask the pantry what to do. A person will still approve every edit and every email.

The warning should arrive before the truck.

**Total word count: 310**

### Delivery notes

- Read at a conversational pace, around 150 words per minute. Allow just over two minutes overall.
- Let the numbers land, especially the 38 frozen cases and the gap between 108 and 74.
- Pause for a full beat before the final line. Deliver it quietly, with a little emphasis on *before*.
