# Slide script: Before the Truck

Talk track for `demo/slides.html` (4 slides, about 2 minutes). Drafted by Astra, refined end to end.

### Slide 1: Before the Truck

This is Before the Truck, a morning check for the Programs Facilitator at the Montgomery County Food Bank. It has one job: tell pantries what's changing with their orders two days before the truck arrives, not after.

### Slide 2: The problem

Today, pantries often find out at the truck. Two things cause it.

First, the ordering portal doesn't update in real time. In the sample data, pantries ordered 108 cases of flour, but the warehouse has 74. Someone is going to get cut.

Second, pantries write requests in a comment box, and warehouse staff read and retype them one order at a time. A note that spans orders is easy to miss. One pantry asked to cancel its oats, but wrote it on an order that has no oats.

Either way, the Facilitator hears about it afterward, on the phone.

### Slide 3: How it works

So each morning, the Facilitator gives Claude four files staff already pull. Claude reads every comment, in English and Spanish. Python does every number and checks every number Claude writes.

Out come two sheets. The warehouse sheet turns that oats note into a line to remove, on the order that actually has the oats. A clear instruction becomes an edit.

The Facilitator's sheet lists only the pantries the truck would surprise. One wrote "freezer is full," but 38 frozen cases are still coming. That isn't an instruction, so Claude doesn't remove the food. It drafts an email asking the pantry. A conflict becomes a question for a person.

Tested against lines staff keyed by hand, it matched 62 of 62 items and 35 of 35 case counts.

### Slide 4: What's next

Next, we'd make it automatic. The exports land at 6 AM. A scheduled job runs the same Skill. Claude brings the sheets and drafted emails to the Facilitator. And a person still approves every email and every line.

Because the best time to hear about a change is before the truck.

---

**About 300 words, a little over 2 minutes.**

### Delivery notes

- Calm, conversational pace. Pause after "Someone is going to get cut" and after "38 frozen cases are still coming."
- Slide 3 has the two key lines: "A clear instruction becomes an edit" and "A conflict becomes a question for a person." Slow down on both.
- Say the last line quietly, with a little weight on "before."
