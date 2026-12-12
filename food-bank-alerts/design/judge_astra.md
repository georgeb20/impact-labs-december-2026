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
