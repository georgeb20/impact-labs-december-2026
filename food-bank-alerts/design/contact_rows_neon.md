**1) Columns (5) & Issue pattern**
`Pantry | Due | Action | Issue | Draft email`
- **Note mismatch:** `[Note] on [SO#]; [conflict/other SO#(s)] → [what still ships]`
- **Shortage:** `[Item] on [SO#]: est. [X/Y] ([avail] on hand vs [asked] ordered)`

**2) Rewritten rows (`Action | Issue`)**
- **P-009** | Confirm hold | "Freezer full" on SO900588 (0 frozen); 38 frozen on 4 other orders (SO900711, SO900268, SO900654, SO900719) → still shipping.
- **P-026** | Confirm hold | "No freezer room" on SO900366 (0 frozen); 23 frozen on 4 other orders (SO900567, SO900689, SO900706, SO900758) → still shipping.
- **P-040** | Confirm hold + cancel | (1) "No freezer space" on SO900431 (4 frozen) + 14 on SO900344 (18 total) → still shipping. (2) Cancel quick oats on SO900643 (none there); oats on SO900431 → cancel fails, still shipping.
- **P-025** | Warn shortage | Flour AP 5# on SO900569: est. 5/10 cases (74 on hand vs 108 ordered).
- **P-001** | Warn shortage | Cabbage on SO900777: est. 4/10 cases (113 on hand vs 175 ordered).
- **P-045** | Warn shortage | Flour AP 5# on SO900764: est. 0/2 cases (74 on hand vs 108 ordered).

**3) Drop**
- Unaffected SO#s from email subjects (e.g., P-025 lists 4 orders; only SO900569 is short).
- Repeated "this week" filler in `Issue`.
- Per-row timestamps/allocation rules (put "Stock as of Dec 11 6:30 AM, FIFO" once in the subtitle).
