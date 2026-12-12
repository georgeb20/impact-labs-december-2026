# Problem 3 design sprint outputs (2026-12-12)

---
## spec

# Design spec (draft for approval): "Across the Orders"

**One sentence for judges:** Primarius shows the Programs Facilitator one order at a time, but the problems live *across* orders. Claude reads every comment and surfaces the two things no single order shows: the same ask from many partners (decide once, fan out), and many orders landing on one partner-day (can they actually receive it?).

## The person
**Owner and user: the Programs Facilitator**, the person who takes most partner calls and runs this each morning before the warehouse processes orders (48 hours out).
- **Warehouse:** gets a printed key-in and hold sheet.
- **Transportation:** gets printed time limits (deliveries only).
- **Partners:** get a reply in their own language that staff approve and send. They don't log in to anything new.

## What it does (open queue: 153 Entered or Reviewed orders, 105 with comments)
1. **Read every comment.** Claude turns each one into typed asks (add, swap, cancel, question, storage limit, time limit, call-ahead), with item, quantity, unit, language and a verbatim evidence quote. "6 gallons milk / 6 galones leche" comes back as one ask.
2. **Across partners: decide once.** Repeated asks are grouped into a short decision sheet showing what the food list has. In the open queue, milk is asked on 20 orders, MIXED GOODS on 10, oats on 10, diapers on 9 and turkeys on 7. Each decision is a scoped policy: yes, no, cap at N cases (code allocates against stock), or decide per order. One decision fans out to every matching order as a warehouse key-in line plus a partner reply.
3. **Across one partner's orders: can they receive it?** Code groups orders by partner and date: 123 groups, 28 of them with more than one order. It checks extracted limits against the combined cart and the partner's storage.
   - P-009 wrote "freezer is full" on an order with no frozen food, while its two other Dec 15 orders carry 26 frozen cases.
   - P-005 has no cooler or freezer and volunteers who leave at noon, yet two Dec 21 orders total 20 frozen and 8 refrigerated cases.
   - Negative control: P-026 also says "no freezer space", but has no frozen cases that day, so there's no flag.
4. **A person decides.** Flags are tiered: explicit contradiction, then verify with the partner, then info only. Nothing is auto-held, auto-sent or written to Primarius. Approving sets a "partner told" date, a field that is "not known" for every changed line today.
5. **Outputs:** one HTML page and an XLSX with four tabs: Decisions, Receiving check, Warehouse key-in/hold (printable), and Replies (EN/ES drafts to copy).

## Architecture
**Built and demoed today (local Python + one HTML page):**
| Step | Tech | Why |
|---|---|---|
| Find the ask types | One **Fable 5.2** call over all 207 distinct comments and the 55-item list, with structured output | A one-shot judgment task where reasoning matters. It proposes the categories instead of us hard-coding them, so next week's new ask shows up without code changes. |
| Per-comment extraction | **Sonnet 5.5**, Messages API, **structured outputs**, prompt-cached food list, results cached by comment hash | Fast, cheap and schema-guaranteed. The demo replays from cache, and one live "re-parse" button proves it's real. |
| Checks and fan-out | Plain Python | Case-pack math, stock, storage, partner-day joins. No LLM arithmetic. |
| Reply drafts | **Opus 5.5**, one draft per decision per language, merged per partner | Consistent wording that can be reviewed in one pass. |
| Refusals | Server-side `fallbacks` | Model-default safety net. |

**Left out today, said plainly to the builder judge:** Agent SDK and tool use (the joins are known), Batch (a person is waiting, and 207 calls take about a minute), Managed Agents (no automated export to read yet).

**Next month at MCFB (the Scale slide):**
1. **Week 1:** package the prompts and Python checks as a **claude.ai Skill in a Project** on Programs' existing Claude seats. They upload the 3 exports and get the packet. No key, server or bill. Past decisions are kept in the Project, so they pre-fill.
2. **Prompt ownership:** **Workbench**, if MCFB opens a Console org.
3. **When the export lands in a folder on its own:** a **Managed Agents scheduled deployment** runs the job at 6 AM, with **Batch** at half price and an **Outcomes** grader that checks every flag has an evidence quote.
4. **After Team plans get Duet (Dec 17):** **Claude Duet** notices the morning export email and queues the packet for her approval. It's a trigger only, and a person still approves everything.

## Risks and mitigations
- **The premise fails in the room** ("I can't answer turkeys once"). Ask staff now. "Decide per order" is a supported decision type, and the video labels which decisions came from real staff.
- **Alert fatigue:** 18 of 43 delivery groups have cold food with no cold storage recorded. Only contradictions are urgent. Storage-only flags are informational, and the negative control is shown.
- **Too much to build:** build order is extraction, receiving check, decisions, outputs. If behind, cut the Spanish polish first, then the decision fan-out (keep it as a sheet), never the receiving check.

## Demo (90 s)
1. **0–10s:** Her Monday: 105 open orders with comments, opened one at a time.
2. **10–25s:** Run it. Claude reads every comment and shows typed asks with quotes.
3. **25–45s:** Receiving check reveals P-009 and P-005, then the P-026 negative control.
4. **45–65s:** Decision sheet. She sets three decisions and they fan out ("applied to 9 orders"). The warehouse sheet prints.
5. **65–80s:** Spanish reply draft approved, and the "partner told" date is set.
6. **80–90s:** "She made 6 decisions instead of opening 105 orders, and P-005's volunteers hear about 20 frozen cases on Thursday, not at the curb."

---
## brief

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

---
## tech

# Technology fact sheet (checked Dec 12, 2026; for design only)

The team has: a $200 API credit on a Claude Console org (expires 10:23 PM CST tonight), a working API key on the builder's Mac, verified access to claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5. MCFB office staff "have Claude" (claude.ai seats). Warehouse staff, drivers and partners do not.

| Product | What it actually is | Fit questions for this build |
|---|---|---|
| **Messages API** (`POST /v1/messages`) | One request, one response. Supports **structured outputs** (`output_config.format` JSON schema; response guaranteed to match), strict tool use, prompt caching, adaptive thinking with an `effort` knob (low to max), citations on documents. | The default for per-item extraction/classification (e.g. one comment -> typed JSON). Deterministic code wraps it. |
| **Message Batches API** | Submit many Messages requests at once; async (minutes, up to 24h); **50% cheaper**; results keyed by custom_id. No fast mode. | Fits a nightly/48-hour-before-release job over all open orders. Not for anything a person waits on live. |
| **Models** | **Fable 5.2** (`claude-fable-5-2`): most capable widely released model, thinking always on, best for hard judgment; slower, $8/$40 per MTok. **Opus 5.5** (`claude-opus-5-5`): default, $4/$20. **Sonnet 5.5** $2/$10. **Haiku 5.5** $0.10/$0.50, fast and cheap for bulk simple work. All 1M context. | Model routing is a design choice: e.g. Haiku/Sonnet for bulk parsing, Fable only for ambiguous cases or the final judgment, with a server-side refusal fallback. |
| **Tool use / Tool Runner** | Claude calls functions you define (e.g. `lookup_open_orders(partner_id)`, `case_pack(item_code)`); the SDK's tool runner drives the loop. You host it. | Lets Claude reason over joins it asks for, instead of stuffing every CSV into the prompt. |
| **Claude Agent SDK** | Claude Code packaged as a library (Python/TS): built-in Read/Write/Edit/Bash/Grep, subagents, hooks, permissions. You host it. | A local "ops agent" that reads the export folder, runs analysis scripts, and writes the spreadsheet/printout. Powerful but more moving parts. |
| **Managed Agents** (beta) | Anthropic hosts the agent loop and a per-session sandbox container (bash, files, code execution, Skills, MCP). Persisted, versioned agent configs; sessions stream events; **scheduled deployments** (cron) run sessions on their own; **outcomes** (a grader iterates until a rubric passes); multi-agent workflows; vault credentials; tool approval policies. Bills session runtime plus tokens. | The believable "Scale" path: an MCFB-owned agent that runs every morning on the dropped export with no server for MCFB to maintain. Riskier to stand up in 2.5 h; could be the stretch or the "next step" slide. |
| **Workbench / Playground** (Console) | Web UI to write and test prompts, compare outputs, save prompt versions, and get generated code. | Where staff (or the next volunteer) could tune the parsing prompt without code; good for a "you can own this" Scale story. |
| **Claude Duet** (consumer/Team app) | Anthropic's proactive work agent, out of research preview Dec 10, 2026. It watches connected tools (email, calendar, chats), picks up tasks without being asked, uses its own computer/browser, hands work back for review; asks approval for purchases. Runs on Opus 5.5. Pro, Max, Ultra plans now; **Team plans from Dec 17, 2026**; separate app and claude.ai/duet. No developer API is documented. | Maps onto "office staff have Claude": Duet could notice the daily export email or the 48-hours-out deadline, run the workflow (e.g. via a Skill or our tool), and put the draft queue in front of the Programs Facilitator. Can't be our runtime today, but is a credible adoption path next month. |
| **Claude.ai with Skills / Projects** | Staff's existing Claude seats can run packaged Skills (instructions + scripts) on uploaded files. | Lowest-friction Monday hand-off: "drop the 3 exports into Claude, run the MCFB skill, get the sheet." |

---
## out_fable

## 1. The person and the real problem

**Who:** the Programs Facilitator. Her week: orders arrive with a comment on 237 of 325. Warehouse staff open them one at a time to key in what the cart couldn't express. Two days out, processing removes or cuts lines, and nobody records whether the partner was told (`partner_told_before_truck` is "not known" on all 141 changed lines). Then her phone rings: change my order, my item vanished, what is MIXED GOODS, where's the truck.

**Root cause:** Primarius speaks item codes and cases, while partners speak needs ("120 families", "6 galones", "door is narrow"). The comment box is the only place a partner can talk normally, and it is one-way. Her phone is the missing reply channel. Every answer is given to one partner, by voice, then thrown away, so the same question returns next week.

The data shows it: 207 distinct strings but only about 15 distinct asks. Roughly 20 orders ask "any turkeys?" and about 17 ask about diapers. Each is one decision, currently made or dodged order by order.

**A 5 on each criterion for Problem 3:**
- **Impact:** she runs it on Monday's export without us, and partners hear before the truck.
- **Works:** real CSVs in, files out, live, with reruns giving the same result.
- **Scale:** it becomes a weekly loop with no change to Primarius.
- **Innovation:** it changes the unit of work rather than parsing comments faster.

## 2. Three concepts

### A. "Answer Once": rulings, not orders (absorbs the leading hypothesis)

- **Reframe:** staff don't have 237 comments; they have about 15 decisions, each of which should fan out to every order that asked.
- **Who and where:** the Programs Facilitator at her desk each morning, with the Ops and Inventory manager owning the stock rulings. The warehouse gets paper, and partners get an email or text that staff send.
- **In:** `p3_orders`, `p3_order_lines`, `p3_available_food_list`, `shared_partners`, `p3_delivery_sheets`.
- **Out:**
  - A one-page Ruling Sheet. Example: "Turkeys: asked on ~20 orders. List shows X cases. Ruling: ___."
  - A printed warehouse key-in sheet (order ID, item code, cases), sorted by processing date.
  - Reply drafts per partner ID, in the language of the comment.
  - A short exceptions list where a ruling can't apply.
  - A filled "partner told" column.
- **What Claude does:** it turns messy bilingual text into typed asks (intent, item, quantity, unit) and spots the detail that breaks a ruling ("we only have a van"). It also surfaces asks nobody anticipated and writes the replies. Honest caveat: on this synthetic sample a keyword table would catch most comments, so Claude earns its place on real-world mess and new asks. All the checks are plain code: pack math, cross-order lookups, storage flags.
- **Wow moment:** one ruling typed, about 20 orders answered. Then the exceptions:
  - SO900245 says "6 gallons milk / 6 galones leche". That is one request, 2 cases at 4/1 GAL, not two requests.
  - P-009 says the freezer is full on SO900588, while SO900268 and SO900654 carry 26 frozen cases for the same date.
  - A "cancel oats" order has no oats line.
- **Faked:** the ruling content, unless staff give it to us today. Sending is also faked (drafts only, no phone numbers in the data), and keying into Primarius stays manual.
- **Build risk:** medium. There are three outputs, so cut to the Ruling Sheet, key-in sheet and replies in one HTML/XLSX file. Cache Claude's output so the demo doesn't depend on a live call.
- **Scores:**
  - Impact 4: it depends on the warehouse accepting a sheet.
  - Works 4: the pipeline is simple.
  - Scale 4: rulings accumulate into an FAQ.
  - Innovation 4: the unit of work changes.

### B. "The list that learns"

- **Reframe:** every comment is a bug report against the Available Food List, so fix the list weekly and the comments and calls don't get written.
- **Who and where:** Programs publishes a phone-readable page or PDF with each week's list.
- **In:** `p3_available_food_list`, plus last week's comments, order lines and removals.
- **Out:** a list with plain names, household-unit conversions ("1 case = 4 gallons"), and a "you asked last week" block (turkeys, diapers, pallet size, in English and Spanish). It also marks items likely to run short.
- **What Claude does:** clusters questions and drafts bilingual descriptions.
- **Wow moment:** zero of 55 items have a description today. The seven most-asked questions are answered at the top.
- **Faked:** the facts themselves. Nothing in the data says what is in MIXED GOODS, so staff must supply it.
- **Build risk:** low.
- **Scores:**
  - Impact 3: it prevents calls but doesn't rescue this week's open orders.
  - Works 4.
  - Scale 4.
  - Innovation 3: the readable list is a default idea, and only the feedback loop is new.

### C. "Standing instructions"

- **Reframe:** partners retype durable facts every week ("volunteers leave at noon", "call me first", "same as last week", "narrow door"). That is institutional memory being discarded.
- **Who and where:** the Transportation Supervisor, on an annotated delivery sheet.
- **In:** `p3_orders`, `p3_delivery_sheets`, `shared_partners`.
- **Out:** a partner-ID profile sheet (hard time limits, call-ahead, vehicle, usual order) and a list of conflicts between chosen time and driver window (22 rows today).
- **What Claude does:** separates a durable fact from a one-off, which is a real judgment. The joins are plain code.
- **Wow moment:** a "before 11" partner sitting in a 10:00–12:00 window, next to "Agency not ready, came back" (13 notes).
- **Faked:** driver adoption, and the confirmation that a profile fact is still true.
- **Build risk:** low.
- **Scores:**
  - Impact 3: it covers the truck calls only.
  - Works 4.
  - Scale 3.
  - Innovation 3.

## 3. Recommendation: A, with B as the stated next step

Rulings saved this week become next week's list notes. C's time and call-ahead flags come along as one column on the exceptions list.

**90-second demo:**

1. **0–10s:** "This is the Programs Facilitator's Monday." Scroll the raw comments: 237 of them, opened one at a time.
2. **10–25s:** Run on the exports. 207 strings collapse into about 15 asks on one Ruling Sheet, each with a count and what the food list says.
3. **25–45s:** She types three rulings (real ones, collected from MCFB staff today). Counters tick: "applied to 21 orders", "applied to 17".
4. **45–60s:** Show what a ruling can't cover: the SO900245 milk request, P-009's freezer conflict and the oats cancel with no oats line. These few are the orders that need a human.
5. **60–78s:** Three things come out. The printed key-in sheet goes to the warehouse. A Spanish reply draft goes to a "leche" order, saying what was understood, what is being added in cases, and what isn't available. The "before 11" orders go to Transportation.
6. **78–90s:** Nothing is sent until she ticks it, and the "partner told" column now has a date. "On Monday she makes fifteen decisions instead of opening 237 orders, and the volunteer at P-009 hears on Thursday that the frozen cases are held, not when the truck is at the door."

## 4. Three questions for MCFB staff today

1. **Programs Facilitator:** "Can you answer these in one sentence each, right now: turkeys, diapers, MIXED GOODS pallet size, produce per family?" If yes, the rulings are real and the concept holds. If the answer is "it depends on the partner", rulings need tiers.
2. **Ops and Inventory manager:** "At which status (Entered, Reviewed, Confirmed) can a line still change without a phone call? Would your team key from one printed sheet by item code instead of opening each order?" This decides which orders we act on and whether the key-in sheet is usable.
3. **Programs Facilitator:** "How do you reach a partner in writing today, and would you send 40 drafted replies if they were grouped by ruling for one review?" This decides the output format: mail-merge CSV, copy-paste text or per-partner email.

---
## out_astra

## 1. Understand the partner

**Design for the volunteer coordinator at P-005, a church pantry serving 126 families a week.** They order through the portal, receive deliveries, keep records on paper, and have neither a cooler nor a freezer.

On Thursday, December 10, at 7:07 PM, they submitted SO900755. They selected 8:30 AM and wrote, “Volunteers leave at noon, please come before 11.”

Imagine their week. They check what was left after distribution, order from their phone after dinner, recruit volunteers, arrange unloading and decide what families will receive. By delivery morning, they've already made commitments based on what they *think* is coming.

A late truck costs volunteer hours. Missing food changes how much each family gets. Unexpected frozen food creates an immediate storage problem. Calling MCFB means finding someone during office hours who can reconstruct what happened.

**Root cause:** Primarius records individual transactions. The partner is organizing a distribution. Their actual requirements are scattered across orders, comments, inventory decisions, partner records and driver sheets. Nobody owns reconciling those records into a plan the partner can rely on.

### What earns a 5

| Criterion | A 5 for Problem 3 |
|---|---|
| Impact | Prevents a concrete distribution failure while reducing work for Programs. Staff want to pilot it next month. |
| Works | Real exports produce a correct, reviewable decision and usable output live, including an ambiguous case handled safely. |
| Scale | One staff member can process all 95 partners routinely, with manageable exceptions and no new partner behavior to teach. |
| Innovation | Reveals something operationally important that nobody could see by reading individual orders, and changes what happens next. |

## 2. Three concepts

### A. Can we receive this delivery? — Recommended

**Reframe:** Treat the partner's ability to receive the food as a prerequisite for fulfilling the order.

**Workflow.** Before processing, the Programs Facilitator runs a desktop review grouped by partner and requested date. Transportation gets a printed list of timing constraints. Programs approves individual clarification texts for partners.

**Monday output.** `p3_orders.csv` + `p3_order_lines.csv` + `shared_partners.csv` → prioritized exceptions spreadsheet, printable receiving instructions and phone-readable drafts. Add `p3_delivery_sheets.csv` when windows become available.

**Claude's job.** Interpret messy comments into distinct requirements, preferences and uncertainties, quoting the original evidence. Recognize that “before 11” and “volunteers leave at noon” mean different things. Code joins orders, totals cases and checks windows.

**Wow.** Open P-005's December 21 delivery. SO900755 contains two frozen cases. Expand to include SO900716, another order for that date. Suddenly it's **20 frozen and eight refrigerated cases**, no recorded cold storage, and volunteers leaving at noon. The second order also requests cancellation of oats that aren't there.

Give staff one decision to investigate first. Can the pantry receive and immediately distribute this food within the available time?

**Fake / risk.** Simulate a Transportation response and sending the text. No automatic holds or inventory changes. Medium risk in 2.5 hours. Limit extraction to timing, storage and call-ahead instructions. Missing storage warrants verification, since immediate distribution may be intentional.

**Scores:** Impact **4** — prevents costly surprises, frequency unproven. Works **4** — straightforward joins, some language ambiguity. Scale **3** — exception volume needs testing. Innovation **5** — evaluates whether an entire delivery is feasible across separately submitted orders.

### B. The after-hours ordering cheat sheet

**Reframe:** Give volunteers the answers they need while they're making irreversible choices, even when MCFB is closed.

**Workflow.** Programs reviews a weekly email generated for each partner. The coordinator opens it alongside the existing portal on their phone. A printed version works for a substitute volunteer.

**Monday output.** `p3_available_food_list.csv` + `p3_orders.csv` + `p3_order_lines.csv` + `shared_partners.csv` → personalized reorder checklist showing familiar item codes, household-unit conversions, storage cautions and outstanding questions. A separate staff worksheet identifies recurring information gaps.

**Claude's job.** Cluster differently worded questions by the decision behind them. Distinguish vehicle fit, doorway clearance, contents and splitting a pallet. Arithmetic and item lookup belong in code.

**Wow.** Sixteen comments ask about MIXED GOODS. P-002 writes, “We only have a van.” The export establishes N9001 is a **400-pound pallet**. It provides no dimensions. Show the exact unanswered measurement staff could supply once to help multiple partners. Also show that six gallons of milk doesn't divide evenly into four-gallon cases.

**Fake / risk.** Any warehouse measurements must be clearly simulated. Low build risk. The main weakness is expecting volunteers to consult a second document while ordering on a phone.

**Scores:** Impact **3** — useful but depends on reading habits. Works **5** — reliable export-to-email path. Scale **4** — reusable answers across agencies, with upkeep. Innovation **3** — stronger than a catalog through personalization and learning from questions.

### C. The volunteer briefing

**Reframe:** Translate fulfillment changes into what the coordinator needs to tell volunteers before they arrive.

**Workflow.** After picking and route assignment, Programs reviews an email or text that the coordinator can forward directly to their volunteer group. A printable copy doubles as the receiving checklist.

**Monday output.** `p3_orders.csv` + `p3_order_lines.csv` + `p3_delivery_sheets.csv` + `p3_available_food_list.csv` → arrival window, revised quantities, outstanding requests, unloading checklist and a staff notification log.

**Claude's job.** Interpret handwritten exceptions and unresolved comments, then draft concise bilingual instructions. The core comparison works without AI. Claude adds modest value.

**Wow.** Replay P-025's SO900369. The coordinator chose 8:30 AM. The truck window was 10–12. Six cases of eggs became five. Translate that into **15 dozen fewer eggs** before volunteers start packing. Flag the chicken line labeled reduced despite identical ordered and picked quantities.

**Fake / risk.** Simulate sending and acknowledgment. Low-to-medium build risk. The critical dependency is whether finalized pick and route exports exist early enough to help.

**Scores:** Impact **4** — directly useful across deliveries. Works **4** — conflicting records need careful handling. Scale **4** — repeatable daily workflow. Innovation **3** — actionable volunteer instructions differentiate a familiar notification concept.

## 3. Build A — Can we receive this delivery?

It has the strongest discovery in the data and gives Claude a meaningful role. Of 59 Entered or Reviewed delivery orders, **15 of 43 partner-date groups contain multiple orders**. The opportunity extends beyond the eight freezer comments.

Build one review screen, one approval action and one printable output. Skip the chatbot, dashboard and live messaging.

### 90-second demo

| Time | Beat |
|---|---|
| 0–10s | “It's 7:07 Thursday evening. A church volunteer is ordering food on her phone. Everyone she's recruited leaves at noon.” Show SO900755. |
| 10–20s | Load the three real CSVs. Show the Programs Facilitator's review list. |
| 20–34s | Open P-005. Highlight Claude's extraction of the requested arrival deadline and volunteer departure, alongside the original comment. |
| 34–49s | Expand the second order. Two frozen cases become twenty. Reveal eight refrigerated cases and no recorded cold storage. |
| 49–59s | Show P-005's previous delivery. They chose 8:30, but the December 7 driver window was 10–12. Explicitly mark the upcoming window unknown. |
| 59–72s | Staff select “Verify receiving plan,” print the Transportation instruction and review the proposed text. |
| 72–83s | Approve the draft. “For Dec 21, we see 20 frozen and 8 refrigerated cases across two orders. Can you distribute these immediately? We're checking your before-11 request.” Show the phone preview. Sending is simulated. |
| 83–90s | “She can arrange storage, change the order through Programs, or recruit another volunteer while there's still time. She doesn't have to solve this in the parking lot with a truck waiting.” |

## 4. Ask MCFB staff today

1. **“Walk me through the last delivery where a partner couldn't receive what arrived. What would you have needed to know the day before?”** Establish whether timing, storage or shortages deserve priority.
2. **“When two orders share a partner and date, do they travel together? Does ‘no freezer’ often mean they distribute immediately?”** Validate the central inference and prevent false alarms.
3. **“At what point can Programs see the orders and driver windows, who can still change the plan, and how do you reach the volunteer then?”** Determine whether to build a pre-processing intervention or a delivery-morning briefing.

---
## out_neon

## 1. Understand Before Designing (MCFB Staff Operations Lens)

**The real people and their week.** Three roles absorb the fallout of partner ordering, on three different clocks:
- **Programs Facilitator (desk, has Claude):** Runs the single partner phone/text/email line for 95+ agencies and keys orders for 12 of them. Her week is constant interruption—chasing Warehouse and Dispatch for answers while 32 of 132 illustrative calls go unresolved the same day (869 minutes over 10 days).
- **Warehouse staff (Primarius screen + paper, no Claude):** 48 hours before delivery/pickup, they open orders one by one in Primarius to read free-text comments, convert household units into cases, type in additions (35 lines) or dummy placeholders (27 `"qty 1, 1 lb"` lines), and cut short stock (108 reduced/removed lines, 33 more short at pick).
- **Transportation Supervisor (paper route sheets, no Claude):** Assigns 2-hour driver windows the day before without seeing partner constraints buried in comments. Drivers hit `"Agency not ready, came back"` on **13 of 51 partner deliveries (25%)** because 22 of 51 stops mismatch the partner's chosen time.

**Structural root cause.** Primarius is an uneditable, one-way order ledger with **no handoff layer across three asynchronous workflows**. Because the catalog has zero descriptions and orders lock at submit, the comment box became an unstructured message bus carrying four different jobs at once—warehouse adds/swaps, storage overrides, delivery time limits, and catalog questions—that the right staff member reads too late or never. Every dropped handoff boomerangs onto one phone line (`partner_told_before_truck = "not known"` on all 141 changed lines).

**What a 5 looks like on each criterion for Problem 3:**
- **Impact (5):** Cuts Monday-morning rework (one-by-one comment keying, failed truck runs, reactive call volume) using paper/copy-paste outputs staff trust without adding a new dashboard to babysit.
- **Works (5):** Runs end-to-end live on the real CSV exports—drop files in, produce role-ready outputs with exact `SO#`/`P-###` IDs and a human sign-off step.
- **Scale (5):** Zero Primarius integration needed Monday (folder drop owned by Programs), repeatable daily as inventory rotates, and structured to feed an API/automation later.
- **Innovation (5):** Treats Problem 3 as a **multi-role operational handoff problem** instead of another catalog page or chatbot, turning messy comments and silent deltas into low-noise packets for Warehouse, Dispatch, and Programs.

---

## 2. Three Solution Concepts

### Concept 1: The 48-Hour Three-Desk Handoff Packet *(sharpened leading hypothesis)*
- **Reframe:** Turn the 48-hour Primarius export into three role-routed, noise-filtered work sheets so Warehouse keys comments in one sorted pass, Dispatch sees time limits before routing, and Programs only touches true exceptions.
- **Who / when / device or paper:** **Owner:** Programs Facilitator runs it once daily (~10 AM on desktop via Claude) for orders due in 48 hours. **Warehouse** gets a printed 1-page **Action-Grouped Primarius Keying & Hold Sheet** beside their terminal. **Transportation Supervisor** gets a printed **Delivery Constraint Strip** clipped to route sheets. **Programs** sees a short screen queue (5–10 true exceptions + batch-ready FAQ replies).
- **Inputs → Monday outputs:** IN: [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv), [p3_order_lines.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_order_lines.csv), [p3_available_food_list.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_available_food_list.csv), [shared_partners.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/shared_partners.csv). OUT: Printed Warehouse Keying/Hold PDF, Printed Dispatch Constraint Strip, Programs Exception & Copy-Paste Reply HTML/CSV.
- **Claude vs. plain code:** **Claude** parses 207 messy English/Spanish comment variants (`"Seis galones de leche"`, `"produce for 120 fam"`, `"volunteers leave at noon"`) into typed intents, deduplicates bilingual repeats, and maps slang to item codes. **Plain code** does cross-order joins, `4/1 GAL` case-pack math, inventory/limit checks, and suppresses noise (e.g., filtering out phantom `"cancel oats"` comments when `G7035` isn't on the order so Warehouse isn't sent on wild-goose chases).
- **Demo "wow" moment:** On Dec 14–15 open orders, catches `P-009` (`SO900588` says `"Freezer is full this week"` while `SO900268` + `SO900654` carry 26 frozen cases for the same date); deduplicates `SO900245` (`"6 gallons milk / 6 galones leche"` → 2 cases `D2001`, not 4); eliminates placeholder workarounds like `SO900143` (`M3000` qty 1, 1 lb) by printing exact `item_code` + case counts alongside the raw quote.
- **Faked:** Export trigger (uses Dec 11 CSVs); sending partner replies (copy-paste drafts); Warehouse still keys approved edits into Primarius.
- **2.5h build risk:** Low-medium. Structured Claude extraction + Python cross-checks + printable HTML is clean; main risk is prompt precision on vague comments (`"same as last week"`).
- **Scores:** **Impact 4** (kills daily keying rework and prevents upstream errors, though doesn't cover post-pick shorts); **Works 5** (clean deterministic pipeline + batch API calls); **Scale 4** (daily CSV drop fits existing staff routine); **Innovation 4** (turns one messy box into three role-specific paper/screen handoffs with false-alarm suppression).

### Concept 2: The 3 PM Pre-Truck Reconciliation Brief
- **Reframe:** Reframe Problem 3 as a **24-hour pre-truck silence problem**—reconciling picked shorts against assigned 2-hour delivery windows the afternoon before so partners are warned before trucks roll.
- **Who / when / device or paper:** **Owner:** Programs Facilitator runs it at 3 PM daily (desktop), with a 2-minute sign-off from the Transportation Supervisor. **Drivers** get a 1-page **Red-Flag Route Addendum** stapled to morning paper sheets; **partners** receive a plain English/Spanish SMS or email on their phones (zero login).
- **Inputs → Monday outputs:** IN: [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv), [p3_order_lines.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_order_lines.csv), [p3_delivery_sheets.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_delivery_sheets.csv), [p3_available_food_list.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_available_food_list.csv), [shared_partners.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/shared_partners.csv). OUT: Approved Partner Pre-Truck SMS/Email Drafts (CSV/clipboard) + Printed Driver Red-Flag Strip.
- **Claude vs. plain code:** Honestly, **plain code does ~80% of the work** (joining `order_no` to flag `reduced`/`removed`/`short at pick` lines and `time_partner_chose` vs. `window_given` mismatches). **Claude** earns value only on extracting hidden time/gate rules from comments (`"before 11"`, `"call first"`), proposing in-stock cold-safe substitutes, and writing concise bilingual texts free of Primarius jargon.
- **Demo "wow" moment:** Flags `SO900332` (`P-086` chose `13:00`, Driver C given `07:00-09:00` → `"Agency not ready, came back"`) and `SO900493` (`P-085` chose `08:30`, Driver D given `10:00-12:00`, plus 1 short oats case, `partner_told_before_truck = not known`), generating a ready-to-send 3-line warning before trucks depart.
- **Faked:** Actual SMS/email dispatch (no phone numbers in data); assumes delivery sheets are finalized by 3 PM prior day.
- **2.5h build risk:** Very low. Simple joins + small Claude drafting batch.
- **Scores:** **Impact 5** (directly attacks 25% failed deliveries and 60/132 illustrative call drivers); **Works 5** (trivially reliable); **Scale 4** (depends on whether route sheets exist afternoon-before); **Innovation 3** (close to a standard diff-and-notify tool; AI is thinner).

### Concept 3: The Call-Desk Lookup & Proxy-Order Console
- **Reframe:** Relieve the single phone line directly with a local desk screen that answers partner calls in 15 seconds and turns pasted calls/texts for the 12 staff-ordered agencies into Primarius keying slips—requiring zero workflow change from Warehouse or Dispatch.
- **Who / when / device or paper:** **Owner & sole user:** Programs Facilitator on desktop all day. Prints a Warehouse Change Slip only when a call changes an order.
- **Inputs → Monday outputs:** IN: All five P3/shared CSVs dropped each morning. OUT: Live partner lookup screen + plain-English item cheat-sheet (`N9001 MIXED GOODS` = 400 lb dry pallet) + copy-paste SMS replies + Primarius Change Slip.
- **Claude vs. plain code:** **AI is partly decorative for lookups** (searching `P-085` is plain code). Claude only adds real value when parsing messy pasted partner texts into Primarius codes/case math and translating cryptic catalog names.
- **Demo "wow" moment:** Facilitator types `P-085` during a simulated 8:45 AM `"where's my truck?"` call, instantly sees Driver D's `10:00-12:00` window + 1 short oats case, and copies a bilingual reply in 20 seconds.
- **Faked:** Live intraday Primarius state (morning export goes stale by noon); phone/SMS send.
- **2.5h build risk:** Low.
- **Scores:** **Impact 3** (reactive; doesn't eliminate warehouse keying or prevent calls); **Works 5**; **Scale 3** (stale intraday CSVs erode trust); **Innovation 2** (looks like the generic call-helper chatbot other teams will build).

---

## 3. Recommendation & 90-Second Demo Story

**Recommend: Concept 1 (The 48-Hour Three-Desk Handoff Packet).** It fixes the upstream root cause across all three staff roles with **one 5-minute daily run** owned by the Programs Facilitator, hands printed paper to Warehouse and Dispatch (matching who actually has Claude), builds trust by printing raw comment quotes and filtering false alarms, and showcases genuinely non-decorative Claude extraction against competing Problem 3 teams.

**90-second demo story:**
- **0:00–0:15 (The Monday grind):** Show a real slice of [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv): 237 of 325 orders carry messy English/Spanish comments. Warehouse opens them one by one 48 hours out; Dispatch never sees `"before 11"`; Programs catches the fallout on one phone line.
- **0:15–0:35 (One-click input):** Programs Facilitator drops today's Primarius CSVs into the tool and clicks **Run 48-Hour Packet** for Dec 14–15 orders. Claude parses every comment into structured requests; deterministic Python checks case-pack math, inventory, partner storage, and cross-order collisions.
- **0:35–0:55 (The three-desk outputs & wow catches):**
  - *Warehouse 1-Page Printout:* Groups all valid adds/swaps by `SO#` with exact `item_code` + case math + raw quote—showing `SO900245` deduplicated (`"6 gallons milk / 6 galones leche"` → 2 cases `D2001`, not 4) and phantom `"cancel oats"` orders auto-suppressed from Warehouse's sheet.
  - *Cross-Order Hold:* Highlights `P-009` (`SO900588` `"Freezer is full"` blocking 26 frozen cases on `SO900268`/`SO900654`) before a single pallet is pulled.
  - *Dispatch Strip:* Peels off `"Volunteers leave at noon, before 11"` (`SO900620`, `SO900695`) onto a 5-line printout clipped to the route sheet.
- **0:55–1:15 (Human in the loop):** Programs Facilitator reviews only 6 flagged exceptions (not 237 comments), approves one batch of plain-language replies answering `"how big is MIXED GOODS?"` and `"any turkeys left?"` (`F5020`: 122 cases on hand), and copies ready-to-send text.
- **1:15–1:30 (The person it helps):** Honest note on what's simulated (CSV snapshot, copy-paste send). End on **Monday morning for the Warehouse clerk and Programs Facilitator**: instead of clicking through 70 Primarius orders and fielding panicked dock calls, Warehouse works off one verified sheet, Dispatch routes around real volunteer hours, and `P-009` doesn't have 26 cases of frozen food spoiling on a full freezer.

---

## 4. Three Questions for MCFB Staff in the Room Today

1. **Clock alignment:** What exact day/hour do Warehouse (48h comment keying) and Transportation (2-hour window assignment) run, and can Programs pull the order CSV *before* Warehouse starts—or is a 3 PM day-before reconciliation (Concept 2) the only window with live exports?
2. **Keying rules & Primarius limits:** When a comment says `"produce for 120 families"` or `"8 gal milk"`, what staff rule sets the case count, and does Warehouse prefer a printed `SO#`-sorted keying sheet beside Primarius—or can Primarius import any batch CSV?
3. **Exception threshold & reply channel:** How does Programs message partners today (shared email, Google Voice/SMS, phone), and which comment types (e.g., turkey/catalog questions, milk adds) can be batch-approved vs. requiring a 1-on-1 call so we keep her daily review under 5 minutes?

---
## judge_fable

*I had no file access in this conversation, so nothing here is checked against the repo. Figures that appear only in the designers' text (P-005's "20 frozen + 8 refrigerated", "F5020: 122 cases", "15 of 43 groups") are unverified; confirm them before they go on screen.*

## 1. Panel scores

| | Impact | Works | Scale | Innovation | Total |
|---|---|---|---|---|---|
| **X: Answer Once** | 4 | 3 | 4 | 4 | **15** |
| **Y: Can we receive this?** | 3 | 3 | 2 | 4 | 12 |
| **Z: Three-Desk Packet** | 4 | 3 | 3 | 2 | 12 |

**X**
- **MCFB staff:** "Turkeys depend on the partner and on what's left. If I can't rule once, your premise is gone."
- **Builder:** "207 strings into 15 buckets is a group-by. Where does Claude do something a keyword table can't?"
- **Hosts:** "A ruling sheet with counters is clear but it's a spreadsheet. Three outputs in 90 seconds will blur."

**Y**
- **MCFB staff:** "No freezer usually means they hand it out the same day. You'd send me false alarms on 8 comments."
- **Builder:** "Your timing check can't run on open orders. Delivery sheets cover Dec 7-11, so the key field reads 'unknown'."
- **Hosts:** "Strong single story, but it covers a sliver of the phone line."

**Z**
- **MCFB staff:** "You need three desks to change habits at once. Which one do I start with?"
- **Builder:** "A self-scored Works 5 with three half-built outputs. This is the leading hypothesis with more paper."
- **Hosts:** "It's the comment parser every Problem 3 team will show. I can't repeat it in one sentence."

## 2. Pick: X, with one borrowed beat

Build X. Take the P-009 cross-order freezer conflict (it is in the brief, so it is safe) as the "what a ruling can't cover" moment. Drop Z's dispatch strip and all of Y's timing logic.

**The sentence:** "237 comments are really about 15 decisions; she makes each one once, and it fans out to every order as a warehouse key-in line and a reply in the partner's language, leaving only the few that don't fit for a human."

## 3. Architecture

### (a) Built and demoed today

A local Python pipeline with one HTML page, in this order:

1. **Taxonomy discovery:** one Opus 5.5 call (Messages API, structured output) over all 207 distinct strings and the 55-item list. It proposes the asks instead of us hard-coding them. This is the answer to "is the AI real": next week's new ask appears as a new ruling row with no code change.
2. **Per-comment extraction:** Sonnet 5.5 through the Messages API with structured outputs, one call per distinct string. The schema is a list of asks: intent (an enum from step 1, plus `other`), item code, quantity, unit, language and an evidence quote. The system prompt and food list are prompt-cached. A list is what makes "6 gallons milk / 6 galones leche" come back as one ask.
3. **Plain code for every check:** case-pack rounding (6 gal becomes 2 cases of 4/1 GAL), whether a cancel target exists, same-partner same-date frozen totals, stock lookup, and a status filter.
4. **Ruling fan-out:** each ruling is a small typed policy (yes / no / cap N cases / decide per order) that code applies to every matching order.
5. **Reply drafts:** Opus 5.5 writes one draft per ruling per language, and code merges them per partner ID. Drafting per ruling instead of per order keeps wording consistent and reviewable in one pass.
6. **Output:** one XLSX with four tabs (Ruling Sheet, Warehouse key-in, Replies, Exceptions) and a `partner_told` date set on approval.
7. **Caching:** all model output is stored by comment hash, so the video runs from cache.
8. **Finalist demo only:** a "type any comment" box that makes one live Sonnet call and shows the typed JSON, with a cached fallback.

**Cut order if behind:** live box, then the Replies tab's Spanish polish, then the Exceptions tab trimmed to three hand-checked cases.

**Left out today, each of which I'd call tech for tech's sake at this size:**
- **Haiku:** not verified on the key, and cost isn't a constraint. Name it as the production swap for step 2.
- **Fable:** nothing here needs it. Saying so will go over better with the builder judge than routing to it for show.
- **Batch:** a person is waiting, and 207 concurrent calls finish in about a minute.
- **Tool use and the Agent SDK:** this is a fixed pipeline, and code already knows which joins to run.
- **Managed Agents outcomes:** a schema, code checks and her approval already gate the output.

### (b) Next month at MCFB

The API credit dies tonight and MCFB has claude.ai seats, not a Console org, so the path that survives is:

- **A claude.ai Skill in a Project.** It packages the extraction instructions and the same Python check scripts. The Programs Facilitator uploads the exports, runs the Skill and gets the XLSX, with no key, server or bill. The Project holds `rulings.csv`, so last week's rulings pre-fill. That file is also the seed for the readable-list idea later.
- **Owners:** the Programs Facilitator runs it and approves replies. The Ops and Inventory manager owns stock rulings. The warehouse gets the printed key-in tab.
- **Caveat:** in-chat extraction isn't schema-guaranteed, so the script validates it and reuses stored parses for strings it has seen.
- **Stretch today:** if the pipeline is done by 2:30, wrap and test the Skill once. Otherwise it is the next-step slide.

On the slide as conditional, not promised:
- **Managed Agents scheduled deployment:** only once the export lands in a shared folder without a human. Until then a cron job has nothing to read.
- **Workbench:** where a future volunteer tunes the prompt, but only if MCFB gets a Console org.
- **Duet:** one line at most. Team plans start Dec 17, there is no API, and a proactive agent near partner email conflicts with "a person checks".
- **Batch:** only for backfilling a year of history.

## 4. The risk most likely to sink it

The premise could fail in the room. The MCFB judge says "I can't answer turkeys once", and the rulings on screen are ones we invented.

**Mitigation:** before 12:30, ask the Programs Facilitator designer 1's first question and get three real rulings. Build rulings as scoped policies from the start: all partners, by partner type, capped cases with code allocating against stock, or "decide per order", which routes those orders to Exceptions. Then "it depends" is a ruling type the tool supports. In the video, label which rulings came from staff and which are placeholders.

---
## judge_astra

## 1. Judge panel scores

Scoring the recommended concept from each designer, based on what one builder can realistically demonstrate by 3:30 PM.

| Concept | Impact | Works | Scale | Innovation | Total |
|---|---:|---:|---:|---:|---:|
| X — Answer Once | 3 | 3 | 4 | 4 | **14/20** |
| **Y — Can we receive this delivery?** | **4** | **4** | **3** | **5** | **16/20** |
| Z — Three-Desk Handoff | 4 | 3 | 4 | 3 | **14/20** |

### X — Answer Once

- **MCFB:** “I can answer how big a pallet is once. I can't allocate scarce turkeys to twenty agencies with one answer.”
- **Builder:** The proposed 15 decisions are actually categories of requests. Classification doesn't establish that a shared ruling applies.
- **Host 1 (innovation):** Excellent reframing, but how much survives beyond FAQs?
- **Host 2 (demo):** The impressive multiplication depends on historical orders. I checked the exports. Only **7 of 21 turkey requests** are Entered or Reviewed.

### Y — Can we receive this delivery?

- **MCFB:** “Our partners routinely distribute refrigerated food immediately. How many unnecessary calls will this create?”
- **Builder:** Same partner and date don't establish that orders travel together. The system needs to preserve uncertainty.
- **Host 1:** Is this a general solution or one extraordinary coincidence in synthetic data?
- **Host 2:** The reveal is excellent. The ending needs to show somebody doing something useful with it.

### Z — Three-Desk Handoff

- **MCFB:** “Who reconciles these three sheets when something changes after printing?”
- **Builder:** Six gallons divided by four is 1.5 cases. Rounding to two is an unverified business decision. Similar assumptions infect the keying sheet.
- **Host 1:** Comment extraction plus departmental reports is an expected hackathon solution.
- **Host 2:** Three protagonists, three outputs, three discoveries. Which one am I supposed to remember?

Z also has a factual demo problem. SO900245 is a December 4 Confirmed pickup, outside its proposed December 14–15 processing run. P-009's orders are pickups too.

## 2. Pick Y, borrowing one capability from Z

**“Before the warehouse processes an order, Claude helps Programs check whether the partner can receive everything they've ordered that day.”**

Call it **Ready to Receive**.

Include pickups and deliveries. Borrow Z's cross-order checking and printable handoff. Leave its general-purpose order keying behind.

The strongest evidence from my check of the actual CSVs:

- 153 Entered or Reviewed orders form 123 partner-date groups.
- **28 groups contain multiple orders**, including 15 of 43 delivery groups.
- P-005's two December 21 orders genuinely total 20 frozen and eight refrigerated cases.
- P-009's freezer warning appears on an order containing **zero frozen cases**. Its other two December 15 orders contain 26.

That last discovery is your differentiator. Even perfect extraction of individual orders would miss it.

### The 90-second demo

| Time | Show |
|---|---|
| 0–15s | P-005's volunteer coordinator asks for delivery before 11. Volunteers leave at noon. |
| 15–30s | Load three CSVs. Claude extracts both constraints, with source quotes. |
| 30–48s | Expand the second order. Two frozen cases become twenty, plus eight refrigerated. Neither cooler nor freezer is recorded. |
| 48–62s | Reveal P-009. The freezer warning and frozen food are on different orders. |
| 62–80s | Programs selects **Verify receiving plan**, reviews a phone-readable clarification draft and prints the handoff. |
| 80–90s | Return to P-005. The coordinator now has time to arrange storage or volunteers before distribution day. |

For the three-minute final, add a live unseen comment and a negative control. P-026 reports no freezer space but has zero frozen cases that date. Show why it generates no frozen-food conflict.

## 3. Technology architecture

### A. Today — 150 minutes

**Claude Code builds a local Python/Streamlit application.** One screen, one review workflow, one printable HTML output.

```text
Orders + Order Lines + Partners
             ↓
     Python validation
             ↓
  Claude structured extraction
             ↓
 Python joins and conflict rules
             ↓
 Programs review → Draft + Print
```

**Messages API + Sonnet 5.5** is the production AI path. Use `output_config.format` with a JSON schema for:

- Requested arrival, hard deadline, volunteer departure.
- Storage restrictions, call-ahead requirements, temporal scope.
- Original evidence quotes and unresolved ambiguity.

Claude interprets language. Python verifies quotes, groups by partner/date/fulfillment method, sums ordered cases and applies rules. Missing quantities remain unknown. Generate drafts from templates populated with verified facts.

Cache extraction by comment text, prompt version and model. Demonstrate one genuine live request alongside cached processing of the dataset. Label cached results.

| Coding time | Deliverable |
|---|---|
| 0–35 min | CSV validation, joins, P-005/P-009 regression tests |
| 35–70 min | Structured extraction, cache, failure handling |
| 70–110 min | Review screen, evidence, draft and print |
| 110–130 min | Negative controls, rerun and offline fallback |
| 130–150 min | Rehearse and freeze build |

Reserve the remaining 30 minutes for recording and submission.

**Model routing:** Sonnet handles everything today. Haiku is a future bulk-extraction candidate after accuracy testing and access verification. Opus could adjudicate difficult interpretations if testing demonstrates a benefit. Cut Fable. Missing operational facts require a human answer regardless of model capability.

### B. Next month — MCFB owns it

**Owner:** Programs Facilitator. Run before warehouse processing. Transportation receives timing exceptions on paper. Programs contacts partners through existing channels.

Start with a **claude.ai Skill** containing the extraction instructions, tested Python checks and printable template. Staff upload the three exports using their existing seats. Validate the Skill against the API implementation's test cases before adoption. Today's API credit expires tonight, so avoid making a developer account an operational dependency.

| Technology | Decision |
|---|---|
| Workbench | Develop and compare extraction prompts against regression examples. |
| Message Batches | Consider for unattended overnight processing if volume grows and turnaround permits. |
| Agent SDK / Tool Runner | Cut. The required joins and execution sequence are known. |
| Managed Agents | Later option for scheduled deployment once MCFB has an approved export source, credentials and API budget. Outcomes could grade evidence completeness. Deterministic checks remain authoritative. |
| Claude Duet | Optional future reminder or export-discovery assistant after Team availability and connector approval. No runtime dependency. |

Scheduling an agent to process files nobody has arranged to deliver is **tech for tech's sake**.

## 4. The risk most likely to sink it

**Alert fatigue.** In the sample, 18 of 43 open delivery groups have cold orders with a corresponding storage capability marked absent. Treating every one as urgent could create more work for Programs.

Prioritize explicit conflicts and time-sensitive combinations. Keep storage-only warnings informational. Never automatically hold food, promise arrival, or mark a partner notified.

Ask MCFB immediately whether same-day orders are coordinated and which storage exceptions warrant a call. Pilot for one week measuring review minutes, actionable flags and receiving problems resolved before processing.

**The winning claim is that Programs can discover a problem across orders that nobody could see inside a single order.** The demo can prove that today.

---
## judge_neon

### 1. Panel Scores & Strongest Objections

| Concept | Impact | Works | Scale | Innovation | Avg |
|---|---:|---:|---:|---:|---:|
| **X: Answer Once** | 4 | 4 | 4 | 4 | **4.0** |
| **Y: Can We Receive?** | 3 | 4 | 3 | 5 | **3.75** |
| **Z: 48-Hr 3-Desk Packet** | 4 | 4 | 4 | 3 | **3.75** |

**Concept X ("Answer Once: rulings, not orders")**
- **MCFB Staff:** On a single Monday’s 48-hour slice of [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv), only 2–4 *open* (`Entered`/`Reviewed`) orders ask about turkeys or diapers—not 20—and asks like `"produce for 120 families"` or swaps depend on cart lines and limits, so blanket rulings break down fast.
- **Claude Builder:** On this synthetic dataset, clustering ~15 recurring asks looks perilously close to a keyword map; without deterministic verification behind the rulings, the AI looks thin.
- **Hosts:** Typing policy blurbs into a table feels administrative; your best demo beats (`P-009`, `SO900245`) sit on the sidelines as "exceptions" instead of driving the story.

**Concept Y ("Can we receive this delivery?")**
- **MCFB Staff:** Great catch on `P-005`, but you ignored 80% of Monday’s grind—warehouse still opens 200 orders one by one to key milk, produce, bread, and swaps—and flagging `has_freezer=no` creates alert fatigue for pantries that distribute straight off the truck.
- **Claude Builder:** Limiting Claude to timing/storage/call-ahead leaves it reading ~16 comments out of 325; 90% of the `P-005` "wow" (20 frozen cases across two orders + `has_freezer=no`) is a SQL `GROUP BY`.
- **Hosts:** Electric 45-second hook, then a cliff—feels like a narrow validator rather than a complete Problem 3 solution.

**Concept Z ("48-Hour Three-Desk Handoff Packet")**
- **MCFB Staff:** Changing three departments’ habits on Monday is heavy, and you put `SO900620` (`Pickup`, not `Delivery`) on a driver strip—one routing mistake like that kills floor trust immediately.
- **Claude Builder:** Per-order comment-to-JSON extraction into a keying sheet is the textbook Problem 3 baseline; without a decision or cross-order reasoning layer, it reads like standard ETL.
- **Hosts:** "Three-Desk Handoff Packet" is a mouthful with three outputs to explain in 90 seconds; it will blend into other teams' comment parsers.

---

### 2. The Pick: Merge X + Y’s Feasibility Check on Z’s 48-Hour Print/Reply Rail — **"Answer Once"**

**One-sentence story:** *"Instead of opening 237 orders one by one, Programs makes ~10 decisions once—catching cross-order delivery disasters before picking, printing one clean sheet each for Warehouse and Dispatch, and drafting bilingual partner replies before the truck rolls."*

- **Why this merge wins:** X supplies the **novel unit of work** (decisions fan out to orders + log `partner_told_before_truck`); Y supplies the **cross-order `(partner_id, requested_date)` feasibility catch** (`P-009`’s 3-order freezer conflict, `P-005`’s 20 frozen cases arriving Monday when [shared_partners.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/shared_partners.csv) shows no cold storage and Wednesday distribution); Z supplies **MCFB’s real Tuesday-morning outputs** (paper for Warehouse/Dispatch, copy-paste EN/ES texts for Programs).

---

### 3. Technology Architecture

#### (a) Build & Demo Today (~2.5 hours, local Python + 1-page HTML app with `@media print`)
1. **Stage 1 — Bulk Bilingual Extraction (`Messages API` + `structured outputs` + prompt caching, `Sonnet 5.5`):** Concurrently parse all comments on open (`Entered`/`Reviewed`) orders—plus historical replay orders like `SO900245` clearly badged *Closed/Replay*—into strict JSON (`output_config.format`): typed asks, deduplicated bilingual repeats, storage/time/vehicle constraints, language, and `ambiguity_flag`. Cache the 55-item catalog in the system prompt; save results to disk so the 90s/3m demo is instantaneous, with a live **"Re-parse Order"** button proving real inference.
2. **Stage 2 — Deterministic Verification & Clustering (Plain Python, zero LLM math):** Join [p3_orders.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_orders.csv), [p3_order_lines.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_order_lines.csv), [p3_available_food_list.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_available_food_list.csv), [shared_partners.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/shared_partners.csv), and [p3_delivery_sheets.csv](file:///home/geo/projects/hackathon/impact-labs-december-2026/data/p3_delivery_sheets.csv) by `(partner_id, requested_date)`. Code handles `4/1 GAL` case rounding, stock/TEFAP limits, phantom `"cancel oats"` suppression, strict `Delivery`-only filtering for Dispatch, and clustering repeated asks into ~10 Ruling rows.
3. **Stage 3 — Hard-Case Escalation & Bilingual Drafting (`Messages API`, `Fable 5.2` → `Sonnet 5.5`):** Route **only** the ~6–10 flagged conflicts/ambiguities (`P-009` 3-order freezer hold, `P-005` Mon delivery vs Wed distribution, `"door is narrow / only have a van"`, `"same as last week"`) to **Fable 5.2** (always-on thinking) to write the concise staff judgment and clarifying question. Once Programs enters rulings and approves holds, **Sonnet 5.5** drafts grounded EN/ES partner messages, stamps `partner_told_before_truck`, and outputs two printable sheets (Warehouse Keying/Hold + Dispatch Delivery Strip).

#### (b) Believable Next-Month Path at MCFB
- **Week 1 (zero servers, owned by Programs Facilitator):** Package the Python verifier + prompts as a **claude.ai Skill** on Programs’ existing Claude seats—drop Monday’s CSVs into Claude, get the HTML Ruling & Print packet.
- **Prompt ownership:** Store extraction/drafting prompts in **Console Workbench** so staff or a volunteer can tune seasonal rules (e.g., holiday turkeys) and diff outputs without code.
- **Month 2 (Scale):** Move the 6 AM 48-hour run to **Managed Agents** with a **scheduled deployment** (cron), **Message Batches API** (50% cheaper; `Haiku 5.5` bulk extraction + `Fable 5.2` escalation), and **Outcomes** (automated grader enforcing zero ungrounded stock claims and zero Pickup-on-Dispatch leaks).
- **Zero-click trigger (post–Dec 17 Team rollout):** **Claude Duet** on Programs’ Team seat watches for the morning Primarius export email, runs the Skill, and queues the ~10-ruling packet for human approval.

#### (c) Cut as "Tech for Tech’s Sake"
- **Agent SDK:** Unnecessary agent-loop fragility when deterministic Python + Messages API is faster and 100% reproducible.
- **Managed Agents & Batches API today:** Async latency and setup overhead threaten the 2.5h build; keep strictly as the Scale path.
- **Tool Use / Tool Runner:** 55 items and 95 partners join in 2ms of Python; tool loops add latency for zero gain.
- **Opus 5.5 in routing:** Redundant between `Sonnet/Haiku` (bulk + drafts) and `Fable 5.2` (hard judgment).

---

### 4. #1 Risk Most Likely to Sink It — and Mitigation

**Risk: False alarms and status/mode errors kill MCFB staff trust in 10 seconds** (e.g., auto-holding a `has_freezer=no` order meant for immediate distribution, putting a `Pickup` on Dispatch’s sheet, or silently mixing `Confirmed` past orders into Monday’s live queue).

**Mitigation:**
1. **Validate two rules with MCFB staff before 12:30 PM:** which statuses (`Entered`/`Reviewed`) are still actionable, and whether `no freezer` + non-distribution delivery day warrants a hold vs verify-text.
2. **Evidence-first, hard-gated code:** Filter live queues strictly to open orders, gate Dispatch strictly on `Delivery`, trigger holds only on *explicit contradictions* (comment vs cart, or cold load vs non-distribution day), print the **verbatim quote + `SO#`** on every line, and default ambiguity to *"Verify with partner"*—never auto-cancel or auto-send.
