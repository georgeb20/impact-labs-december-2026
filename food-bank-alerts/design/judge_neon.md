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
