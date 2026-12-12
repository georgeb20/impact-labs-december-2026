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
