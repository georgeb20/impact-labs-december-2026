You are reviewing a hackathon team's problem statement and flow for MCFB Problem 3 (partner ordering). Give direct, critical feedback and say whether they're targeting the right problem. The team is one builder with Claude; build starts now (~12:10 PM), submissions close 3:30 PM (90-second video). Judging: Impact (MCFB could use it next month; helps people served), Works (runs end to end; plain working beats polished broken), Scale (believable next step), Innovation (new way of looking at the problem); 1-5 each, ties to Impact.

You may check facts in the repo (problems/, data/), never data/answer-keys/, and don't run commands that need approval. Check specifically whether the data supports this flow: when lines get cut relative to the truck, how many orders/partners would be on the list on a given day, whether delivery sheets exist for the dates the tool would run on, and whether pickups (not only deliveries) are covered.

PROBLEM STATEMENT: "Between the warehouse's cuts and the truck, nobody tells a pantry what changed, so the Programs Facilitator hears about it as a complaint instead of sending a heads-up."

FLOW:
1. Pantry orders in Primarius (items, comment box, day/time). Unchanged.
2. Warehouse processes ~48h out, cuts/reduces short lines. Unchanged.
3. Programs staff export orders, order lines, delivery sheets as CSV.
4. Tool: code finds reduced/removed/short lines and time mismatches vs driver window; Claude reads comment boxes for limits/requests with quotes; code checks those limits against what's packed across all that pantry's orders.
5. Facilitator gets a short ranked list of pantries about to be surprised, with reason/source and a drafted EN/ES text.
6. Facilitator approves/edits, asks warehouse to fix the load, or skips.
7. Facilitator sends from existing phone/email.
8. Pantry knows before the truck. Unchanged.

Answer under ~700 words, no preamble:
1. Is this the right problem to target? (yes / partly / no, and why, grounded in the brief and data)
2. What's strong.
3. The 3 biggest weaknesses or gaps (data, timing, workflow, innovation, Works risk), each with a concrete fix.
4. Rewrite the problem statement in one sentence if you'd sharpen it.
5. Expected scores (Impact/Works/Scale/Innovation) as-is, and after your fixes.

For reference, the design brief the team wrote earlier is below.

# Design brief: Problem 3, Partner ordering (MCFB Impact Lab, Dec 12 2026)

You are helping a one-person team (building with Claude as coding assistant) design ONE solution for Problem 3 at a one-day hackathon for the Montgomery County Food Bank (MCFB). The problem is chosen. The solution is NOT. Do not jump to features: first understand the business problem and the people, then design.

## Time and resources
- Now ~11:50 AM Houston time. Build must start by ~12:30. Submissions close 3:30 PM (form, project link, ~90-second demo video). Finalists demo live at 4:00 PM: 3 minutes to show it, 2 for questions.
- One builder with Claude Code. $200 Anthropic API credit expiring tonight (Messages API, structured outputs, tool use, Batch, Agent SDK, Managed Agents; models include Fable, Opus, Sonnet). Cost is not a constraint.
- Realistic build budget: ~2.5 hours of coding. One path must work end to end.

## How it is judged (each 1-5, equal weight, ties go to Impact)
| Area | Judges ask |
|---|---|
| Impact | Could the food bank put this to use next month, and would it help the people they serve? |
| Works | Does it run start to finish in the demo? "A plain thing that works beats a polished thing that doesn't." |
| Scale | Is there a believable next step after today? |
| Innovation | Does it look at the problem, or solve it, in a new way? |

Judges: the two hosts (Houston Claude community), someone from MCFB, and someone who builds with Claude. Guidance: pick one real person the project is for; get one path working end to end; be honest about what's real and faked; end the demo on the person it helps and what's different for them now. Finalists are chosen with each of the four problems represented, so we likely compete head-to-head with other Problem 3 teams for that slot.

## Rules from the food bank ("make it plug in")
1. Start from an export that exists (no live feed from Primarius).
2. Hand back something usable on Monday: spreadsheet, email draft, printed sheet, a file another system accepts.
3. Respect the hard limits (below).
4. A person checks before anything goes out to a partner.
5. Know who runs it: office staff have Claude; warehouse staff and drivers don't (paper, email, or a screen they already use); partners are on their phones.
6. Use IDs, not names.
7. Name the staff owner.
8. Demo on these files: what went in, what came out, what a person still decides.

## Problem 3 as the food bank wrote it
Partners order through a portal that is part of Primarius (old warehouse system). Many partners are volunteer-run, and most trouble lands on one phone line.
1. Partner signs in, picks delivery or pickup, a date and a time. Screen warns these can't be changed after Continue.
2. Builds a cart from a list: item code, short name ("MIXED GOODS", "PROTEIN ASST FRZ"), packing, weight per case, cases available. No photos.
3. Anything it can't find goes in a comment box ("6 gallons milk, 4 boxes produce"). Warehouse staff open orders one at a time to read comments and key them in.
4. Two days out the warehouse processes orders. Items that ran out are removed. The partner may not find out until the truck arrives.
5. An order can't be edited once sent, so every change is a phone call.
6. About half the time partners choose 8:30 AM. Drivers work their own two-hour windows, so "where's my truck?" is a call too.

Who feels it: 95+ partner agencies; the Programs Facilitator (takes most partner calls); the Operations and Inventory manager; the Transportation Supervisor.
Questions the food bank asked: What would a partner need to see to order right the first time? How could a partner learn, before the truck, what changed? Could a comment box become order lines without retyping? Which calls could a partner answer for itself?
Where a tool plugs in: IN = Available Food List export, order and order-line exports, delivery sheets. OUT = something partners read without another login (a page, an email or a text staff send), or help that lets staff answer a call faster. Who runs it: Programs staff (have Claude); warehouse staff don't; partners are on phones.
Can't change: orders live in Primarius (no change, no connection; unknown whether it can take outside orders); partner phone numbers and some addresses are private and not in the data; no new app for partners to learn.
Still unknown: calls per day and why; what a partner sees when an item is removed; how a partner learns its delivery window.

## What the data shows (computed from the sample exports; all invented but shaped like reality)
Files: p3_available_food_list.csv (55 items, Dec 11), p3_orders.csv (325 orders, Nov 30-Dec 10), p3_order_lines.csv (2,933 lines), p3_delivery_sheets.csv (141 rows, Dec 7-11), p3_partner_calls_ILLUSTRATIVE.csv (132 invented calls; mix is a guess), shared_partners.csv (95 partners), shared_distribution_calendar.csv (Dec 11-31).

Partners: 38 church pantries, 20 school pantries, 14 community pantries, 7 mobile-market hosts, 6 shelters, 5 senior sites, 5 meal sites. 63 order themselves on the portal, 20 via a school counselor, 12 have MCFB Programs place orders for them. 53 pick up at the dock, 42 get delivery. Each has cooler/freezer yes/no and cold/dry pallet capacity, and distribution days.

Orders: 207 pickup, 118 delivery. Time chosen: 08:30 in 154 of 325 orders. Status mix: Confirmed 134, Entered 78, Reviewed 75, Picked 31, Released 7. Requested dates Dec 2 to Dec 23, so many orders are still open and could be acted on.

Order lines (2,933): ok 1,371; not yet processed 1,359; reduced 62 ("not enough on hand at processing"); removed 46 ("not available at processing"); short at pick 33; added by warehouse from comment 35; placeholder lines 27 ("qty 1, 1 lb, real count in the comment", a workaround staff use today). partner_told_before_truck is "not known" for all 141 changed lines: nobody tracks whether partners hear about changes.

Comment box: 237 of 325 orders have a comment; 207 distinct strings. Messy, abbreviated, some Spanish or bilingual. Kinds seen: requests for items not on the list (milk in gallons, produce "for 120 families", diapers, eggs, turkeys, bread), quantities in household units not cases, swaps ("rice out pasta in"), cancels ("take off the oats line"), questions about items ("how many boxes on the MIXED GOODS pallet?? whats in it", "can we split it"), storage limits ("freezer is full this week" on 8 orders), time limits ("Volunteers leave at noon, please deliver before 11"), "call me before", "same as last week!". Comments were partly generated independently of carts, e.g. some "cancel oats" orders contain no oats.
Examples that matter: P-009 wrote "Freezer is full this week" on SO900588 (no frozen items), while two other P-009 orders for the same date (SO900268, SO900654) carry 26 frozen cases. SO900245 says "6 gallons milk / 6 galones leche" (one request written twice); milk is packed 4/1 GAL per case; 4 cases removed, 2 added from comment.

Delivery sheets (141 rows: 51 partner deliveries, 90 store pickups): in 22 rows the time the partner chose falls outside the 2-hour window the driver is working to. Handwritten notes: "added: extra bread" (19), "skipped, store closed early" (17), "Agency not ready, came back" (13), "Moved to 1pm" (3), "Called ahead, gate code at office" (4). Example: SO900493 chose 08:30, driver window 10:00-12:00, oats came up one case short at pick.

Available Food List: 55 items, zero with a description, zero with a photo. Names like "MIXED GOODS", "DRY ASST RETAIL", "UNSORTED RETAIL PALLET", "PROTEIN ASST FRZ", "EGGS 15 DZ".

Illustrative calls (132 over 10 days, 869 minutes, 32 unresolved same day): change an order already sent 29 (183 min); item disappeared from my order 27 (154 min); where is the truck 20 (136 min); what is this item 14 (102 min); order short on the truck 13 (76 min); portal timed out / lost cart 12; missed an announcement 10; can I get more protein/milk 7. 78 phone, 39 text, 15 email.

## Ideas already on the table (treat as hypotheses to beat, challenge, or build on, not as the answer)
- Default ideas every team will build: a readable food list; a "what changed" note; a comment-to-order-lines parser; a "where's my truck" message; a call-helper chatbot.
- Current leading hypothesis ("pre-release comment compiler"): Claude turns each comment into typed constraints and requests; deterministic code checks them across ALL of that partner's open orders (catches P-009's freezer conflict), against case-pack math (catches the milk double-count) and storage; outputs a Programs approval queue, a printed warehouse hold sheet, and a phone-readable partner card. Known weakness: only 8 freezer comments; risk of looking like a narrow validator; risk of flooding staff with low-value flags.

## Every distinct comment, with counts (from p3_orders.csv)
7x | Need 8 gallons of milk, 10 boxes produce
6x | Need eggs
5x | Can we swap the rice for pasta?
4x | Any turkeys left for holiday distribution?
4x | Please add bread if you have it
4x | How big is the MIXED GOODS pallet?
4x | Cancel the oats line please
2x | Volunteers leave at noon, please come before 11
2x | Leche 6 galones, gracias
2x | Do you have any diapers?
1x | how many boxes on the MIXED GOODS pallet?? whats in it
1x | eggs please if any came in
1x | bread!! any kind
1x | pls swap rice for pasta - we still have rice from last time
1x | Do you have eggs this week?
1x | produce for 120 fam. whatever you have
1x | 8 gal milk, 10 produce boxes pls
1x | Pasta instead of rice if possible
1x | milk x6 gal + produce x4 boxes
1x | turkeys?? we have our holiday giveaway coming up
1x | Are there any whole turkeys left
1x | need turkeys for xmas distribution if any left
1x | Milk - 8 gallons. Produce - 10 boxes. Thank you!
1x | same order as last wk
1x | volunteers leave at 12, has to be before 11
1x | Any turkey? Even a few helps
1x | What size is the MIXED GOODS pallet? Our door is narrow
1x | need milk (8 gal) and produce (10 boxes)
1x | can we get 8 gallons milk, also 10 boxes of produce
1x | 6 galones de leche por favor
1x | eggs???
1x | Necesitamos leche - 6 galones. Gracias!
1x | diapers? any size
1x | call me first please
1x | Looking for diapers if you got them
1x | 6 gallons milk, 4 boxes produce
1x | MILK 8 GAL / PRODUCE 10 BOXES
1x | Need milk 6 gal and 4 produce boxes for seniors
1x | take the oats off pls
1x | Add bread if there is any
1x | 6 gal of milk + 4 bxs produce. thx
1x | Swap rice -> pasta
1x | any turkeys left? for our holiday dist.
1x | Call before delivery!!
1x | can you do pasta instead of the rice
1x | we need produce for about 120 families
1x | Produce - 120 familias
1x | leche 6 gal gracias
1x | more protein please, ran out early last week
1x | Leche (6 galones) si tienen
1x | 6 gallons milk / 6 galones leche
1x | pls call when driver is on the way
1x | rice for pasta swap ok?
1x | Turkeys for the holiday distribution??
1x | do u still have turkeys
1x | Call me b4 delivery
1x | need eggs if available
1x | No rice this time - pasta instead please
1x | How big is a mixed goods pallet? lbs?
1x | bread if you have it please
1x | Same as last week please
1x | Leche 6 galones. Muchas gracias
1x | plz add bread
1x | repeat last weeks order
1x | More protein if you can. We ran out early last wk
1x | milk 6 gal, produce 4 boxes
1x | ran out of protein early last week, more if possible
1x | Can the rice be swapped for pasta
1x | leche - seis galones - gracias
1x | Any turkeys left for our holiday distribution
1x | NO FREEZER SPACE this week
1x | Diapers?
1x | Bread please if any is available
1x | call first
1x | 6 galones leche
1x | need 6 gallons of milk and 4 boxes of produce
1x | protein!! we ran out early last week
1x | Eggs pls
1x | need enough produce for 120 families
1x | freezer is full this week - nothing frozen please
1x | 8 milk gallons and 10 produce boxes needed
1x | mixed goods pallet - how big?
1x | turkeys left? holiday distribution
1x | 6 gal milk & 4 boxes produce please
1x | Milk 8 gallons, produce 10 boxes, thank you
1x | pls add 8 gal milk + 10 boxes of produce
1x | Could we get more protein? Ran out early last week
1x | any bread?? add it
1x | Cancel oats
1x | do you have diapers this month
1x | Swap the rice for pasta pls
1x | remove the oats line - ordered by mistake
1x | Produce for 120 families please
1x | Add bread
1x | Please cancel oats line
1x | Any diapers? families keep asking
1x | How much is on the MIXED GOODS pallet
1x | we need eggs
1x | no room in our freezer this week
1x | 120 families - need produce
1x | Any eggs?
1x | what are the dimensions of the mixed goods pallet
1x | MIXED GOODS - how big is the pallet and what is on it
1x | Milk 6 gal. Produce 4 boxes.
1x | same as last time
1x | if possible more protein, we ran out early last week
1x | Leche 6 galones por favor
1x | produce 4 120 families
1x | leche x6 galones gracias
1x | More meat/protein please - ran out early last week
1x | Turkeys? Holiday distribution coming
1x | pasta not rice please
1x | volunteers leave at noon, come before 11
1x | 6 galones de leche. Gracias
1x | any turkeys left
1x | 8 gallons milk and 10 boxes produce please
1x | more protein if possible (ran out early last week)
1x | how big is mixed goods pallet
1x | cancel oats line pls
1x | Same as last week!
1x | Mixed goods pallet size? We only have a van
1x | Holiday distribution - any turkeys left?
1x | We dont have freezer space this week
1x | no freezer space this wk
1x | Bread if you have any
1x | 6 milk (gal) 4 produce (boxes)
1x | Pls cancel the oats
1x | same as last week thx
1x | Still have turkeys for the holidays?
1x | Leche: 6 galones
1x | please add bread if available
1x | take off the oats line
1x | Bread too if you have it
1x | leche 6 galones gracias!!
1x | Same order as last week
1x | Can we get pasta in place of rice?
1x | EGGS
1x | need 8 gal milk and 10 bxs produce
1x | Need produce - 120 families
1x | diapers if any
1x | cancel oats please
1x | produce for 120 families (holiday week)
1x | Need milk 8 gallons + produce 10 boxes
1x | add bread pls
1x | Eggs if you have them
1x | Do you have diapers
1x | Diapers please if any came in
1x | Leche 6 galones
1x | any diapers?
1x | Volunteers leave at noon. Please deliver before 11
1x | need diapers - do you have any
1x | call me before
1x | protein - more if possible, ran out early last week
1x | volunteers out at noon, before 11 please
1x | Any turkeys left for the holiday distribution
1x | 6 galones de leche gracias
1x | turkeys for holiday dist?
1x | How big is the MIXED GOODS pallet and can we split it
1x | Diapers??
1x | Leche por favor - 6 galones
1x | leche 6 galones
1x | Have any diapers?
1x | how tall is the mixed goods pallet
1x | Need 6 gal milk / 4 boxes produce
1x | same as last week pls
1x | eggs needed
1x | call me before please
1x | We ran out of protein early last week. More if possible please
1x | swap rice for pasta?
1x | Rice out and pasta in please
1x | Leche - 6 galones - gracias
1x | cancel the oats
1x | Any turkeys left? Holiday distribution on our end
1x | No freezer space
1x | diapers - any?
1x | Freezer is full this week
1x | Cancel the oats line
1x | PRODUCE FOR 120 FAMILIES
1x | Seis galones de leche. Gracias
1x | Do you have diapers in stock
1x | Same as last week.
1x | any diapers
1x | Call me before pls
1x | leche (6 gal) gracias
1x | need produce 120 fam
1x | Please send more protein if possible, we ran out early last wk
1x | Produce for our 120 families
1x | volunteers leave at noon, pls before 11
1x | milk 8 gal, produce 10 boxes
1x | can we swap rice for pasta
1x | more protein pls - ran out early last week
1x | Turkeys left?
1x | Need eggs!
1x | oats line - cancel please
1x | Leche 6 gal. gracias
1x | Same as last wk
1x | Cancel oats line
1x | 6 gal milk and 4 produce boxes
1x | we need 8 gallons of milk plus 10 boxes of produce
1x | Volunteers leave at 12:00, please before 11:00
1x | size of MIXED GOODS pallet?
1x | our volunteers leave at noon, before 11 please
1x | Call me before delivery
1x | Need produce for 120 families
1x | We have no freezer space this week
1x | Please more protein if possible, we ran out early last week
1x | Need 6 gal milk and 4 boxes produce
