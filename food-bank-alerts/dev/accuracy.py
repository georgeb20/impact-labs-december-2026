#!/usr/bin/env python3
"""Accuracy test: comment -> proposed order line, against the 62 lines warehouse staff keyed by hand on past orders.

Ground truth in p3_order_lines.csv:
  - "added by warehouse from comment": staff read the comment and keyed item + cases.
  - "placeholder: qty 1, 1 lb (real count in the comment)": staff keyed the item with a dummy quantity.

    python dev/accuracy.py --data ../data --work sample_output
"""
import argparse, csv, json, os, sys
from collections import defaultdict

import anthropic

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import alerts  # noqa: E402
from run_local import extract  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--work", default="sample_output")
    a = ap.parse_args()
    d = alerts.load(a.data)
    orders = {r["order_no"]: r for r in d["orders"]}
    food = {r["item_code"]: r for r in d["foodlist"]}
    truth = defaultdict(list)
    for l in d["lines"]:
        r = l["line_result"]
        if r.startswith("added by warehouse") or r.startswith("placeholder"):
            truth[l["order_no"]].append(l)
    comments = sorted({orders[no]["comment_box"].strip() for no in truth})
    ctr = {"food_list": [{"item_code": k, "description": v["description"], "storage": v["storage"], "packing": v["packing"]}
                         for k, v in food.items()], "distinct_comments": comments}
    ex = extract(anthropic.Anthropic(), a.work, ctr)
    by_c = {e["comment"]: e["items"] for e in ex["extractions"]}

    n = item_ok = qty_ok = qty_n = ph_real = 0
    misses = []
    for no, lines in truth.items():
        c = orders[no]["comment_box"].strip()
        props = {}
        for it in by_c.get(c, []):
            if it["type"] in ("request", "swap") and it.get("item_code") in food:
                cases, _ = alerts.to_cases(it.get("quantity"), it.get("unit"), food[it["item_code"]]["packing"])
                props[it["item_code"]] = cases
        for l in lines:
            n += 1
            code = l["item_code"]
            if code in props:
                item_ok += 1
                if l["line_result"].startswith("added"):
                    qty_n += 1
                    want = alerts.num(l["cases_released"] or l["cases_ordered"])
                    if props[code] == want:
                        qty_ok += 1
                    else:
                        misses.append(f"{no} {code}: staff {want}, ours {props[code]} | {c}")
                elif props[code]:
                    ph_real += 1
            else:
                misses.append(f"{no} {code}: not proposed | {c}")
    ph_n = n - qty_n
    res = {"hand_keyed_lines": n, "item_matched": item_ok,
           "added_lines": qty_n, "added_lines_same_cases": qty_ok,
           "placeholder_lines": sum(1 for ls in truth.values() for l in ls if l["line_result"].startswith("placeholder")),
           "placeholder_lines_where_we_give_a_real_count": ph_real, "misses": misses}
    json.dump(res, open(os.path.join(a.work, "accuracy.json"), "w"), indent=1)
    print(f"Item matched on {item_ok}/{n} hand-keyed lines. Same case count on {qty_ok}/{qty_n} 'added' lines. "
          f"Real count proposed on {ph_real}/{res['placeholder_lines']} placeholder lines (staff keyed qty 1).")
    for m in misses[:15]:
        print("  miss:", m)


if __name__ == "__main__":
    main()
