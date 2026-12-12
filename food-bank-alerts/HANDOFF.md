# Handoff: the story and the two examples

## The story in one line

Every morning, Claude reads the comment boxes nobody has time to read. It turns clear requests into order lines, and it warns pantries about real problems two days before the truck, not after it arrives.

## The problem (from the Problem 3 brief)

- Partners type requests in a comment box. **"Warehouse staff open orders one at a time to read the comments and key them in."**
- **"Two days out, the warehouse processes orders. Items that ran out are removed. The partner may not find out until the truck arrives."**
- **"An order can't be edited once sent, so every change is a phone call."**

Reading one order at a time misses anything that spans orders. Our two examples show exactly that.

## Example 1: the oats cancel that would have silently failed (P-040)

| | |
|---|---|
| **What the pantry wrote** | "oats line - cancel please", on order **SO900643** |
| **The catch** | SO900643 has no oats. The oats (3 cases) are on **SO900431**, the same pantry's other order that week. |
| **Without the tool** | Staff open SO900643, find no oats, and nothing gets cancelled. The 3 cases ship anyway, and the pantry thinks it cancelled them. |
| **What the tool does** | Tab **1. Key into Primarius** gets the line *Remove Oats quick 42 oz: 3 cases (asked on SO900643, the wrong order)*, filed under **SO900431**. |
| **Why it's a line edit** | "Cancel" is a clear instruction. The only problem was where it was written, so the tool routes it to the right order and doesn't ask the pantry. |

## Example 2: "freezer is full," but 38 frozen cases are still coming (P-009)

| | |
|---|---|
| **What the pantry wrote** | "Freezer is full this week", on order **SO900588**, which has no frozen food |
| **The catch** | The pantry's other 4 orders that week carry **38 frozen cases**: SO900268 (10), SO900654 (16), SO900711 (5) and SO900719 (7). |
| **Without the tool** | Nobody connects the note to the other orders. 38 cases of frozen food arrive at a pantry that said it can't store them. |
| **What the tool does** | Tab **2. Contact today** has the row *Said their freezer is full, but 38 frozen cases still ship this week*, with a one-line email ready to approve: "You said your freezer is full, but your orders this week still include 38 frozen cases. Reply if we should hold them." |
| **Why it's an email, not a removal** | "Freezer is full" is a fact, not an instruction. The pantry chose those 38 cases itself, and it might hand them out the same day or want only some. Removing food by mistake can't be undone, while asking costs one email. |

## The point the two examples make together

**A clear instruction becomes a line edit. A note that only conflicts with the order becomes a question to the pantry.**
The oats go to the warehouse, and the freezer goes to the Facilitator. That's Claude using judgment, not just reading text.

## Numbers to say

- **47 pantries checked, 6 need you today.** That's the Contact today tab.
- **33 orders** have comment requests, and **15 are ready to key in**. The 18 with no amount are highlighted yellow for staff.
- **Accuracy:** on past orders, comment-to-order-line matched the lines warehouse staff keyed by hand on **62 of 62 items** and **35 of 35 case counts** (`dev/accuracy.py`).
- **Trust:** Python does every number, and code checks every number in every email. Nothing is sent, and nothing changes in Primarius, without a person.

## Where to find it

- Output: `sample_output/morning_alerts.xlsx`
  - Oats: tab 1, row SO900431
  - Freezer: tab 2, row P-009
- Skill to upload in Claude (Settings → Skills): `dist/food-bank-alerts.zip`
- Inputs (4 CSV exports): `p3_orders.csv`, `p3_order_lines.csv`, `p3_available_food_list.csv`, `p1_inventory_on_hand.csv`
