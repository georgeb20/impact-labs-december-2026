## 1. Bugs ranked by severity

**1. Critical — Wrong order proposed for cancellation.**  
`cmd_check`, cancellation branch, `where = [...]` and `where[0]`. P-005's Dec 21 cancellation on SO900716 proposes pulling two cases of oats from SO900301, due **Dec 14**. Restrict matches to the requested week, prefer the originating order, and require clarification for ambiguous matches.

**2. Critical — Email number validation gives false assurance.**  
`allowed_numbers`, `blob = json.dumps(p)`. Any number anywhere in the pantry record passes, including priorities, dates and unrelated quantities. P-009 could receive an email claiming 38 cases of milk and pass validation. Insert numbers from fact-specific placeholders and validate each against its associated item and order.

**3. High — A2 can overpromise stock or duplicate requests.**  
`cmd_check`, `running[code] > portal` and `already = sum(...)`. Existing demand and warehouse availability are ignored. Existing cart quantities are recorded but never acted upon. SO900552 and SO900660 already have two milk cases each. Flag potential duplicates, check cumulative demand against physical stock, and enforce cumulative pantry limits.

**4. High — Missing extractions and emails silently pass.**  
`by_comment.get(..., [])` and the optional `emails_path` loading. Require complete comment coverage and exactly one nonempty draft per alerted pantry before declaring success.

**5. High — A1 warehouse handoff is incomplete.**  
`a1_rows.append(...)` collects freezer clashes but never exports them. `ords = sorted(...)` includes only originating alert orders. P-009's SO900719 disappears from its order list despite contributing seven frozen cases. Include affected orders and conditional pull details.

**6. Medium — B2 falsely claims posting covers demand.**  
`covers_gap = s["on_hand"] >= dem`. Bananas show 84 portal cases plus 31 unposted = **115 against 118 requested**. Distinguish physical coverage from portal coverage.

**7. Medium — Swaps lose essential information.**  
The combined request/swap branch classifies swaps as A2 instead of A3, and warehouse rows omit the outgoing item. Validate both sides. SO900567 contains two different rice products.

## 2. CSV verification

| Check | Verified result |
|---|---|
| P-009 frozen | **38** = 10 + 16 + 5 + 7. SO900588 itself has zero. |
| Flour B1 | **108 vs 74**, shortage 34, six affected orders. SO900569 gets 5/10, SO900404 gets 0/8. |
| Eggs B2 | **83 portal, 141 warehouse, 97 requested**, 48 unposted. Correct. |
| Milk | D2001 packs four gallons. Six and eight gallons both require **two cases**. SO900245 confirms two warehouse-added cases, separate from four removed cases. |
| B1 totals | Eight items, **89 affected lines**. Separately, 89 orders are due Dec 14–15. |
| B3 replay | **131 genuine cuts**, not the spec's 141. Ten “reduced” lines stayed at 1/1. The code correctly excludes them. |

**A1 count is inflated.** Of 13 alerts, only six represent actual same-week clashes (three freezer and three cancellation matches). A2/A3 counts require the extraction JSON to independently verify.

## 3. Missing must-haves

Reliable numerical insertion into drafts, complete extraction/draft enforcement, actionable freezer-confirmation handoff, and enforcement of dated stock statements. The actual emails, workbook and packaged Skill were not supplied for verification.

## 4. Demo verdict

**No — the headline math is sound, but fix the wrong-order cancellation and manually verify every featured draft before recording at 2:50 PM.**
ound, but the wrong-order pull and false email verification need fixing before demonstrating the complete workflow.
