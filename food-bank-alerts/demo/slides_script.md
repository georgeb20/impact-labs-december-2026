# Slide script: Before the Truck

Talk track for `demo/slides.html` (4 slides plus the 37-second demo video, about 2 and a half minutes). Drafted by Astra, refined end to end.

### Slide 1: Before the Truck

This is Before the Truck, a morning check for the Programs Facilitator at the Montgomery County Food Bank. It has one job: tell pantries what's changing with their orders two days before the truck arrives, not after.

### Slide 2: The problem

Today, pantries often find out at the truck. Two things cause it.

First, the ordering portal doesn't update in real time. In the sample data, pantries ordered 108 cases of flour, but the warehouse has 74. Someone is going to get cut.

Second, pantries write requests in a comment box, and warehouse staff read and retype them one order at a time. A note that spans orders is easy to miss. One pantry asked to cancel its oats, but wrote it on an order that has no oats.

Either way, the Facilitator hears about it afterward, on the phone. Here's what the morning looks like instead.

### Demo video (37 seconds, plays between slides 2 and 3)

Original voiceover from `demo-video/voiceover.md` on the `feat/video` branch:

| Time | On screen | Say |
|---|---|---|
| 0:00–0:06 | Four exports dragged in, prompt typed | "Each morning, the Programs Facilitator drops in four Primarius exports and asks for the alert check." |
| 0:06–0:13 | Skill steps run | "Python checks 153 open orders against stock. Claude reads every comment box, in English and Spanish." |
| 0:13–0:20 | Tab 1, oats row | "First: P-040 wrote 'cancel oats' on the wrong order. It's a clear instruction, so it becomes a line edit for the warehouse." |
| 0:20–0:28 | Tab 2, P-009 row | "Second: P-009 says their freezer is full, but 38 frozen cases are coming. Removing food can't be undone, so Claude drafts an email instead." |
| 0:28–0:33 | "What the two examples show" card | "A clear instruction becomes an edit. A conflict becomes a question for a person." |
| 0:33–0:37 | End card | "Exports in, one Excel file out, and nothing is sent without approval." |

### Slide 3: How it works

That's the whole loop. Four files staff already pull go in. Claude reads every word. Python counts every number and checks every number Claude writes. And a person decides what goes out.

Two sheets come back: lines for the warehouse to add or remove, and the few pantries the Facilitator should contact today, with emails ready to approve.

We tested it against lines staff keyed by hand, and it matched 62 of 62 items and 35 of 35 case counts.

### Slide 4: What's next

Next, we'd make it automatic. The exports land at 6 AM. A scheduled job runs the same Skill. Claude brings the sheets and drafted emails to the Facilitator. And a person still approves every email and every line.

Because the best time to hear about a change is before the truck.

---

**About 2 and a half minutes with the video.**

### Delivery notes

- Calm, conversational pace. Pause after "Someone is going to get cut" and after "38 frozen cases are still coming."
- The video carries the two examples and the key line, so slide 3 only zooms out. Don't repeat the examples there.
- Say the last line quietly, with a little weight on "before."
