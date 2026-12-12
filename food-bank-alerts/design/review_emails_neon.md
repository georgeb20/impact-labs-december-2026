### 1) Email review & rewording rules

**Top problems:**
- **Accuracy & logic bugs:**
  - **Order-ID mismatches:** P-009's subject omits `SO900719` (cited in body for 7 of 38 frozen cases); P-026, P-005, and P-041 list orders in the subject never mentioned in the body.
  - **Premature routing:** P-049 asks if they meant 2 *more* milk cases while claiming "we've passed both to the warehouse." P-054 writes "Can you keep milk cold? If so, we've passed the request..."
  - **Half-answered notes:** P-026 and P-049 ask pasta quantity but ignore removing rice; P-009 ("Same as last week") just says "will pass it on" instead of asking which items.
  - **Spec §7 miss & over-promising:** Zero emails stamp **"as of Dec 11."** P-005 quotes **"79 cases on the portal"** for diapers when open orders ask for 85—implying plenty exist during a shortage.
- **Jargon & volunteer tone:** Primarius strings leak (`OATS QUICK 42 OZ`, `PRODUCE MIXED PALLET`, `88CT`, `open orders`, `1 case packs`). Tone feels blunt ("the warehouse decides," "Staff will follow up if needed"), and P-054's "Our records show your pantry has no cooler" sounds accusatory using a flag Spec §3 marks unreliable.
- **Spanish quality:** P-026 and P-041 leave ALL-CAPS English SKUs (`MIXED GOODS`, `PRODUCE MIXED PALLET`) and `— MCFB Programs` untranslated. P-026 mixes *Ustedes/Les* with *Responda* and drops an unframed "400 lb" line. P-041 has a pronoun mismatch (`Se la pasamos` for plural cases) and `Hola,` vs `Hola:`.

**Rules to add:**
1. **Plain-name map (EN/ES):** Ban ALL-CAPS SKUs, pack codes (`88CT`), and "open orders"; map to plain names (*quick oats / avena*) and sign `— Programas de MCFB`.
2. **Confirm before routing:** When a request is rounded (6→8 gal), duplicated, missing quantity, or a swap, write *"Once you confirm, we'll ask the warehouse..."*—never "we've passed it."
3. **Order parity & safe stock quotes:** Match subject and body order IDs 1:1. Stamp every stock figure *"as of Dec 11,"* and never quote portal stock when open demand exceeds it.
4. **Warm voice:** Replace "the warehouse decides" with *"the warehouse will confirm based on availability,"* and ask equipment checks gently (*"Just checking—do you have cooler space for..."*).
5. **Spanish standard:** Use `Hola:` + *ustedes* (`Respondan`) throughout, translate every item, and echo the pantry's question before answering.

### 2) 90-second demo script (§14)

**Changes to land in 90s:**
- **Trim 1:05–1:20 to 8s:** One Approve + Told? click suffices; spend 7s on **scale + trust**: *"153 orders, 65 pantries, 105 comments in one run—Python checks every number, Claude only reads and drafts, zero API keys."*
- **Zoom into real emails** at 0:40–1:05 instead of keeping Partner Alerts zoomed out as a dense sheet.
- **Cite your 62-line accuracy score** in one phrase at 0:40 to prove it *works* to the Claude builder.

**3 moments from this output to show:**
1. **P-009** (fix `SO900719` first): "Freezer is full" on a non-frozen order catching **38 frozen cases across 4 orders**—instant impact no manual scan catches.
2. **P-040:** "Cancel oats" on `SO900643` traced to `SO900431`—shows cross-order precision and asking before acting.
3. **P-021** (best Spanish draft): Converts `"Seis galones de leche"`, `"milk 8 gal"`, and `"produce 10 boxes"` into clear Spanish bullets (skip P-026/P-041 until fixed).

### 3) Biggest judge question

**Question:** *"How do you stop Claude from hallucinating quantities or promising food the warehouse doesn't have?"*  
**One-line answer:** *"Python computes and checks every stock count, conversion, and order total while Claude only reads comments and drafts text—and nothing goes out until the Facilitator approves and the warehouse confirms."*
