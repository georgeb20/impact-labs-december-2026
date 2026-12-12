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
