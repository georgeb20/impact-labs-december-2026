#!/usr/bin/env python3
"""MCFB morning alert check: the exact math.

Python does every number. Claude only reads comments and writes emails.

    python alerts.py prepare --data DIR --work WORK   # stock alerts + comments for Claude to read
    python alerts.py check   --work WORK              # needs WORK/extractions.json -> per-pantry alerts
    python alerts.py excel   --work WORK              # needs WORK/emails.json -> morning_alerts.xlsx

Inputs are Primarius-style CSV exports. Nothing is read from or written to Primarius.
"""
import argparse, csv, datetime as dt, glob, json, math, os, re, sys
from collections import Counter, defaultdict

OPEN_STATUSES = {"Entered", "Reviewed"}
SNAPSHOT = "Dec 11, 6:30 AM"

FILES = {  # role -> filename patterns (first match wins)
    "orders": ["*orders.csv", "*order*header*.csv"],
    "lines": ["*order_lines*.csv", "*lines*.csv"],
    "foodlist": ["*available_food*.csv", "*food_list*.csv"],
    "inventory": ["*inventory*.csv", "*pallet*.csv"],
    "partners": ["*partners*.csv"],
    "calendar": ["*distribution_calendar*.csv", "*calendar*.csv"],
}
REQUIRED = ["orders", "lines", "foodlist", "inventory"]


# ---------------------------------------------------------------- loading
def find_files(data_dir):
    found = {}
    for role, pats in FILES.items():
        for pat in pats:
            hits = sorted(glob.glob(os.path.join(data_dir, pat)))
            hits = [h for h in hits if not (role == "orders" and "lines" in os.path.basename(h))]
            if hits:
                found[role] = hits[0]
                break
    missing = [r for r in REQUIRED if r not in found]
    if missing:
        sys.exit(f"Missing required export(s): {', '.join(missing)} in {data_dir}")
    return found


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def num(x, default=0):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return default


def money(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def load(data_dir):
    paths = find_files(data_dir)
    d = {role: read_csv(p) for role, p in paths.items()}
    d["paths"] = paths
    return d


# ---------------------------------------------------------------- packing / units
UNIT_WORDS = {
    "gal": ["gal", "gallon", "gallons", "galon", "galones", "galón"],
    "dz": ["dz", "dozen", "doz", "docena", "docenas"],
    "lb": ["lb", "lbs", "pound", "pounds", "libra", "libras"],
    "box": ["box", "boxes", "caja", "cajas"],
    "case": ["case", "cases", "cs", "caso", "casos"],
    "tote": ["tote", "totes"],
    "each": ["each", "ea", "unit", "units", "item", "items", "pack", "packs", "bag", "bags", "loaf", "loaves", "can", "cans"],
}


def norm_unit(u):
    u = (u or "").strip().lower().rstrip(".")
    for k, words in UNIT_WORDS.items():
        if u in words:
            return k
    return u or "case"


def per_case(packing):
    """Return (amount, unit) held by one case, from a packing string like '4/1 GAL', '15 DZ', '1 BOX ~30 LB'."""
    p = (packing or "").upper()
    m = re.match(r"^\s*(\d+)\s*/\s*([\d.]+)\s*(GAL|LB|OZ|PT|CT)\b", p)
    if m:
        n, size, unit = int(m.group(1)), float(m.group(2)), m.group(3).lower()
        if unit == "gal":
            return n * size, "gal"
        if unit == "lb":
            return n * size, "lb"
        return n, "each"
    m = re.match(r"^\s*(\d+)\s*DZ", p)
    if m:
        return int(m.group(1)), "dz"
    m = re.match(r"^\s*1\s*(BOX|TOTE|PALLET|CS)\b", p)
    if m:
        return 1, {"BOX": "box", "TOTE": "tote", "PALLET": "case", "CS": "case"}[m.group(1)]
    m = re.match(r"^\s*(\d+)\s*EA", p)
    if m:
        return int(m.group(1)), "each"
    return 1, "case"


def to_cases(qty, unit, packing):
    """Convert a requested quantity into whole cases. Returns (cases, how) or (None, reason)."""
    if qty is None:
        return None, "no quantity given"
    u = norm_unit(unit)
    amount, pu = per_case(packing)
    if u in ("case",) or u == pu or (u in ("box", "tote") and pu in ("box", "tote", "case")):
        cases = math.ceil(qty / amount) if u == pu and amount > 1 else math.ceil(qty)
        if u == pu and amount > 1:
            return cases, f"{qty:g} {pu} / {amount:g} {pu} per case = {cases} case(s), rounded up"
        return cases, f"{cases} case(s)"
    return None, f"can't convert '{unit}' to cases ({packing}); staff to set"


# ---------------------------------------------------------------- core model
def build(d):
    orders = {r["order_no"]: r for r in d["orders"]}
    lines = d["lines"]
    food = {r["item_code"]: r for r in d["foodlist"]}
    inv = d["inventory"]
    partners = {r["partner_id"]: r for r in d.get("partners", [])}

    open_orders = {k: r for k, r in orders.items() if r.get("status") in OPEN_STATUSES}
    lines_by_order = defaultdict(list)
    for l in lines:
        lines_by_order[l["order_no"]].append(l)

    names = {code: r["description"] for code, r in food.items()}
    stock = defaultdict(lambda: {"on_hand": 0, "posted": 0, "unposted": 0, "unposted_pallets": [], "on_open_orders_per_warehouse": 0})
    for p in inv:
        s = stock[p["item_code"]]
        c = num(p["cases_on_hand"])
        s["on_hand"] += c
        s["on_open_orders_per_warehouse"] += num(p.get("cases_on_open_orders"))
        if (p.get("posted_to_portal") or "").lower() == "yes":
            s["posted"] += c
        else:
            s["unposted"] += c
            s["unposted_pallets"].append({"pallet_id": p["pallet_id"], "cases": c, "location": p.get("location", ""),
                                          "est_days_left": p.get("est_days_left", "")})
        names.setdefault(p["item_code"], p.get("item_description", p["item_code"]))

    demand = Counter()
    for no in open_orders:
        for l in lines_by_order[no]:
            demand[l["item_code"]] += num(l["cases_ordered"])

    return dict(orders=orders, open_orders=open_orders, lines_by_order=lines_by_order, food=food,
                stock=stock, demand=demand, names=names, partners=partners,
                calendar=d.get("calendar", []))


def fill_key(o):
    return (o["requested_date"], o.get("placed_at", ""), o["order_no"])


def b1_likely_cuts(m):
    """Items where open-order demand exceeds cases on hand. Fill by delivery date, then order time (assumed rule)."""
    out = []
    for code, dem in sorted(m["demand"].items()):
        have = m["stock"][code]["on_hand"] if code in m["stock"] else 0
        if dem <= have:
            continue
        reqs = []
        for no, o in m["open_orders"].items():
            for l in m["lines_by_order"][no]:
                if l["item_code"] == code and num(l["cases_ordered"]) > 0:
                    reqs.append((fill_key(o), o, num(l["cases_ordered"])))
        reqs.sort(key=lambda x: x[0])
        left = have
        cut_orders = []
        for _, o, q in reqs:
            got = min(q, max(left, 0))
            left -= q
            if got < q:
                cut_orders.append({"order_no": o["order_no"], "partner_id": o["partner_id"],
                                   "requested_date": o["requested_date"], "mode": o["delivery_or_pickup"],
                                   "cases_ordered": q, "cases_likely": got, "cases_short": q - got})
        out.append({"item_code": code, "item": m["names"].get(code, code), "cases_asked": dem,
                    "cases_on_hand": have, "cases_short": dem - have,
                    "portal_shows": num(m["food"].get(code, {}).get("cases_available")),
                    "unposted_cases": m["stock"][code]["unposted"] if code in m["stock"] else 0,
                    "orders_likely_cut": cut_orders})
    out.sort(key=lambda x: -x["cases_short"])
    return out


def b2_unposted(m, extra_codes=()):
    """Stock sitting in the warehouse but not on the portal, for items that are short or asked for."""
    out = []
    for code, s in sorted(m["stock"].items()):
        if s["unposted"] <= 0:
            continue
        dem = m["demand"].get(code, 0)
        portal = num(m["food"].get(code, {}).get("cases_available"))
        if dem > portal or code in extra_codes:
            out.append({"item_code": code, "item": m["names"].get(code, code), "portal_shows": portal,
                        "warehouse_has": s["on_hand"], "unposted_cases": s["unposted"], "open_orders_ask": dem,
                        "covers_gap": s["on_hand"] >= dem, "pallets": s["unposted_pallets"],
                        "why": "short" if dem > portal else "requested in comments"})
    out.sort(key=lambda x: -(x["open_orders_ask"] - x["portal_shows"]))
    return out


def b3_confirmed_cuts(m):
    """Lines already processed with fewer cases than ordered (replay: in the sample all are past orders)."""
    out = []
    for no, o in m["orders"].items():
        for l in m["lines_by_order"][no]:
            r = (l.get("line_result") or "").lower()
            if r not in ("reduced", "removed", "short at pick"):
                continue
            ordered = num(l["cases_ordered"])
            kept = num(l["cases_picked"], None) if l.get("cases_picked") not in ("", None) else num(l["cases_released"])
            if kept is None or kept >= ordered:
                continue  # "reduced" with no real change
            out.append({"order_no": no, "partner_id": o["partner_id"], "requested_date": o["requested_date"],
                        "mode": o["delivery_or_pickup"], "status": o["status"], "item_code": l["item_code"],
                        "item": l["description"], "cases_ordered": ordered, "cases_kept": kept,
                        "reason": l.get("removal_reason", ""), "told": l.get("partner_told_before_truck", "")})
    out.sort(key=lambda x: (x["requested_date"], x["order_no"]))
    return out


def next_distribution(m, pid, after="2026-12-11"):
    dates = sorted(r["date"] for r in m["calendar"] if r["partner_id"] == pid
                   and r["date"] >= after and (r.get("cancelled") or "no").lower() != "yes")
    return dates[0] if dates else ""


def business_days_after(datestr, n):
    d = dt.date.fromisoformat(datestr)
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d.isoformat()


def week_of(datestr):
    d = dt.date.fromisoformat(datestr)
    start = d - dt.timedelta(days=d.weekday())
    return start, start + dt.timedelta(days=6)


def cart(m, no):
    return [{"item_code": l["item_code"], "item": l["description"], "storage": l["storage"],
             "cases": num(l["cases_ordered"])} for l in m["lines_by_order"][no]]


# ---------------------------------------------------------------- step 1: prepare
def cmd_prepare(args):
    d = load(args.data)
    m = build(d)
    os.makedirs(args.work, exist_ok=True)
    b1 = b1_likely_cuts(m)
    b3 = b3_confirmed_cuts(m)
    comments = []
    for no, o in sorted(m["open_orders"].items(), key=lambda kv: fill_key(kv[1])):
        c = (o.get("comment_box") or "").strip()
        if c:
            comments.append({"order_no": no, "partner_id": o["partner_id"], "requested_date": o["requested_date"],
                             "comment": c})
    distinct = sorted({c["comment"] for c in comments})
    food_list = [{"item_code": k, "description": v["description"], "storage": v["storage"], "packing": v["packing"]}
                 for k, v in m["food"].items()]
    json.dump({"snapshot": SNAPSHOT, "files": d["paths"], "open_orders": len(m["open_orders"]),
               "open_pantries": len({o["partner_id"] for o in m["open_orders"].values()}),
               "b1_likely_cuts": b1, "b3_confirmed_cuts_replay": b3},
              open(os.path.join(args.work, "stock.json"), "w"), indent=1)
    json.dump({"instructions": "Read each distinct comment. Return extractions.json per SKILL.md schema.",
               "food_list": food_list, "distinct_comments": distinct, "comments_by_order": comments},
              open(os.path.join(args.work, "comments_to_read.json"), "w"), indent=1)
    print(f"Open orders: {len(m['open_orders'])} for {len({o['partner_id'] for o in m['open_orders'].values()})} pantries; "
          f"{len(comments)} with comments ({len(distinct)} distinct).")
    print(f"B1 likely cuts: {len(b1)} items short -> {sum(len(x['orders_likely_cut']) for x in b1)} order lines at risk.")
    for x in b1:
        print(f"   {x['item']}: {x['cases_asked']} asked vs {x['cases_on_hand']} on hand "
              f"-> {len(x['orders_likely_cut'])} orders likely cut")
    print(f"B3 confirmed cuts (replay of processed orders): {len(b3)} lines.")
    print(f"Next: read {os.path.join(args.work, 'comments_to_read.json')} and write extractions.json")


# ---------------------------------------------------------------- step 2: check
SEV = {"A1": 1, "B1": 2, "B3": 2, "A2": 3, "A3": 3}


def cmd_check(args):
    d = load(args.data)
    m = build(d)
    stock_info = json.load(open(os.path.join(args.work, "stock.json")))
    ex = json.load(open(os.path.join(args.work, "extractions.json")))
    by_comment = {e["comment"]: e.get("items", []) for e in ex["extractions"]}
    ctr = json.load(open(os.path.join(args.work, "comments_to_read.json")))

    missing = sorted({c["comment"] for c in json.load(open(os.path.join(args.work, "comments_to_read.json")))["comments_by_order"]} - set(by_comment))
    if missing:
        print(f"WARNING: {len(missing)} comment(s) have no extraction and were skipped: {missing[:5]}")
    alerts = defaultdict(list)  # partner_id -> alerts
    warehouse_lines, a1_rows, requested_codes = [], [], set()
    running = Counter()  # cases promised from comments so far, per item
    open_by_partner = defaultdict(list)
    for no, o in m["open_orders"].items():
        open_by_partner[o["partner_id"]].append(o)

    # A: comment alerts
    for c in ctr["comments_by_order"]:
        o = m["open_orders"][c["order_no"]]
        pid = o["partner_id"]
        items = by_comment.get(c["comment"], [])
        lang = next((i.get("language") for i in items if i.get("language")), "en")
        for it in items:
            t = it.get("type")
            quote = it.get("quote") or c["comment"]
            if t == "limit" and it.get("storage_limit") in ("frozen", "refrigerated"):
                storage = "Frozen" if it["storage_limit"] == "frozen" else "Refrigerated"
                wk0, wk1 = week_of(o["requested_date"])
                hits = []
                for oo in open_by_partner[pid]:
                    od = dt.date.fromisoformat(oo["requested_date"])
                    if wk0 <= od <= wk1:
                        n = sum(x["cases"] for x in cart(m, oo["order_no"]) if x["storage"] == storage)
                        if n:
                            hits.append({"order_no": oo["order_no"], "requested_date": oo["requested_date"], "cases": n})
                total = sum(h["cases"] for h in hits)
                if total:
                    others = [h for h in hits if h["order_no"] != o["order_no"]]
                    a = {"type": "A1", "title": f"Note says no {storage.lower()}, orders say {total} {storage.lower()} cases",
                         "quote": quote, "order_no": o["order_no"], "lang": lang,
                         "facts": {"storage": storage, "week": f"{wk0} to {wk1}", "total_cases": total, "orders": hits,
                                   "on_other_orders": bool(others)},
                         "proof": f"'{quote}' on {o['order_no']}; {storage.lower()} cases this week: " +
                                  ", ".join(f"{h['order_no']} ({h['requested_date']}) {h['cases']}" for h in hits)}
                    alerts[pid].append(a)
                    a1_rows.append({"partner_id": pid, **a})
                    for h in hits:
                        warehouse_lines.append({"kind": "Hold? (ask pantry first)", "order_no": h["order_no"],
                                                "partner_id": pid, "item_code": "", "item": f"{storage} items",
                                                "cases": h["cases"], "note": f"Pantry wrote on {o['order_no']}: '{quote}'"})
            elif t == "cancel":
                code = it.get("item_code")
                wk0, wk1 = week_of(o["requested_date"])
                same_week = [oo for oo in open_by_partner[pid]
                             if wk0 <= dt.date.fromisoformat(oo["requested_date"]) <= wk1]
                where = [oo["order_no"] for oo in same_week
                         if code and any(x["item_code"] == code for x in cart(m, oo["order_no"]))]
                here = o["order_no"] in where
                target = o["order_no"] if here else (where[0] if len(where) == 1 else None)
                nm = m["names"].get(code, it.get("item_text", "item"))
                title = (f"Cancel {nm}" if here else
                         f"Cancel {nm} - not on this order; it's on {', '.join(where)} (same week): confirm" if where else
                         f"Cancel {nm} - not on any of their orders that week")
                a = {"type": "A1", "title": title, "quote": quote, "order_no": o["order_no"], "lang": lang,
                     "facts": {"item_code": code, "item": nm, "on_this_order": here,
                               "found_on_orders_same_week": where, "week": f"{wk0} to {wk1}",
                               "needs_confirming": not here},
                     "proof": f"'{quote}' on {o['order_no']}; {nm} that week on: {', '.join(where) or 'none'}"}
                alerts[pid].append(a)
                if target:
                    warehouse_lines.append({"kind": "Pull" + ("" if here else " (ask pantry first)"),
                                            "order_no": target, "partner_id": pid, "item_code": code, "item": nm,
                                            "cases": sum(x["cases"] for x in cart(m, target) if x["item_code"] == code),
                                            "note": f"Pantry wrote on {o['order_no']}: '{quote}'"})
            elif t in ("request", "swap") and it.get("item_code") in m["food"]:
                code = it["item_code"]
                requested_codes.add(code)
                f = m["food"][code]
                cases, how = to_cases(it.get("quantity"), it.get("unit"), f["packing"])
                portal = num(f["cases_available"])
                running[code] += cases or 0
                limit = num(f.get("limit_per_agency_cases"), None) if f.get("limit_per_agency_cases") else None
                price = money(f.get("price_per_case"))
                checks = []
                if limit and cases and cases > limit:
                    checks.append(f"over the {limit}-case limit per pantry")
                if price > 0:
                    checks.append(f"${price:.2f} per case" + (f" (${price * cases:.2f} total)" if cases else ""))
                if running[code] > portal:
                    checks.append(f"comment requests so far total {running[code]} vs {portal} on the portal")
                already = sum(x["cases"] for x in cart(m, o["order_no"]) if x["item_code"] == code)
                a = {"type": "A2", "title": f"Request: {f['description']}" + (f" -> {cases} case(s)" if cases else ""),
                     "quote": quote, "order_no": o["order_no"], "lang": lang,
                     "facts": {"item_code": code, "item": f["description"], "packing": f["packing"],
                               "asked": f"{it.get('quantity') if it.get('quantity') is not None else ''} {it.get('unit') or ''}".strip(),
                               "proposed_cases": cases, "conversion": how,
                               "stock_tight": m["demand"].get(code, 0) + running[code] > portal,
                               "needs_confirming": bool(cases is None or already or (it.get("quantity") and cases and
                                                         cases * per_case(f["packing"])[0] != it.get("quantity")) or t == "swap"),
                               "already_on_order": already, "checks": checks,
                               "swap_out": it.get("swap_out_item_code")},
                     "proof": f"'{quote}' -> {code} {f['packing']}; {how}"}
                alerts[pid].append(a)
                if t == "swap" and it.get("swap_out_item_code"):
                    checks.append(f"swap out {m['names'].get(it['swap_out_item_code'], it['swap_out_item_code'])}")
                if already:
                    checks.append(f"already {already} case(s) of this item on the order: more, or in total?")
                warehouse_lines.append({"kind": "Key in (after approval)" if t == "request" else "Swap (after approval)",
                                        "order_no": o["order_no"], "partner_id": pid, "item_code": code,
                                        "item": f["description"], "cases": cases if cases else "staff to set",
                                        "note": "; ".join([how] + checks)})
            elif t in ("question", "swap", "request", "timing", "other"):
                code = it.get("item_code")
                facts = {}
                if code in m["food"]:
                    f = m["food"][code]
                    s = m["stock"].get(code, {})
                    facts = {"item_code": code, "item": f["description"], "packing": f["packing"],
                             "weight_per_case_lb": f["weight_per_case_lb"]}
                    if m["demand"].get(code, 0) > num(f["cases_available"]):
                        facts["stock_tight"] = True
                    else:
                        facts["portal_cases_available_as_of_dec_11"] = num(f["cases_available"])
                    requested_codes.add(code)
                elif t == "request":
                    facts = {"not_on_food_list": it.get("item_text")}
                a = {"type": "A3", "title": {"question": "Question", "timing": "Timing note", "swap": "Swap",
                                             "request": "Request (not on the food list)", "other": "Note"}[t] +
                     (f": {facts.get('item', it.get('item_text') or '')}" if (facts or it.get("item_text")) else ""),
                     "quote": quote, "order_no": o["order_no"], "lang": lang, "facts": facts,
                     "proof": f"'{quote}' on {o['order_no']}"}
                alerts[pid].append(a)

    # B1 per pantry
    b1 = stock_info["b1_likely_cuts"]
    for x in b1:
        for c in x["orders_likely_cut"]:
            alerts[c["partner_id"]].append({
                "type": "B1", "title": f"{x['item']} may come short",
                "quote": "", "order_no": c["order_no"], "lang": None,
                "facts": {"item": x["item"], "item_code": x["item_code"], "cases_ordered": c["cases_ordered"],
                          "cases_likely": c["cases_likely"], "all_orders_ask": x["cases_asked"],
                          "on_hand": x["cases_on_hand"], "requested_date": c["requested_date"]},
                "proof": f"{x['item']}: {x['cases_asked']} cases asked on open orders vs {x['cases_on_hand']} on hand "
                         f"(as of {SNAPSHOT}); filled by date then order time, {c['order_no']} gets {c['cases_likely']} of {c['cases_ordered']}"})

    b2 = b2_unposted(m, requested_codes)

    # scope: only alerts that touch an order due within the window (clash sums still cover the whole week)
    due_end = business_days_after(args.as_of, args.window)

    def touched(a):
        t = {a["order_no"]} | {h["order_no"] for h in a["facts"].get("orders", []) if isinstance(h, dict)}
        return t | set(a["facts"].get("found_on_orders_same_week", []))

    def in_scope(a):
        return any(m["orders"][o]["requested_date"] <= due_end for o in touched(a))

    # merge per pantry
    pantries = []
    for pid, al in alerts.items():
        al = [a for a in al if in_scope(a)]
        if not al:
            continue
        ords = sorted(set().union(*(touched(a) for a in al)))
        dates = sorted(m["orders"][o]["requested_date"] for o in ords)
        nd = next_distribution(m, pid)
        p = m["partners"].get(pid, {})
        lang = "es" if any(a.get("lang") == "es" for a in al) else "en"
        sev = min(SEV[a["type"]] for a in al)
        pantries.append({
            "partner_id": pid, "lang": lang, "severity": sev, "first_order_date": dates[0],
            "next_distribution": nd,
            "needs_email": any(a["type"] == "A1" or (a["type"] == "A2" and a["facts"].get("needs_confirming"))
                               or (a["type"] == "A3" and a["title"].startswith("Question")) for a in al),
            "contact_route": "School counselor (placed the order)" if "counselor" in p.get("orders_placed_by", "").lower()
                             else ("MCFB Programs (places their orders)" if "MCFB" in p.get("orders_placed_by", "") else "Pantry"),
            "context": {k: p.get(k) for k in ("type", "has_cooler", "has_freezer", "families_per_week") if p},
            "orders": [{"order_no": o, "requested_date": m["orders"][o]["requested_date"],
                        "mode": m["orders"][o]["delivery_or_pickup"]} for o in ords],
            "alerts": al})
    for p in pantries:
        p["due_soon"] = True
    pantries.sort(key=lambda p: (p["severity"], p["first_order_date"], p["next_distribution"] or "9999", p["partner_id"]))
    warehouse_lines = [w for w in warehouse_lines if not w["order_no"] or m["orders"][w["order_no"]]["requested_date"] <= due_end]
    for i, p in enumerate(pantries, 1):
        p["priority"] = i

    out = {"snapshot": SNAPSHOT, "due_window_end": due_end, "pantries": pantries, "b1_likely_cuts": b1, "b2_unposted": b2,
           "warehouse_lines": warehouse_lines, "b3_confirmed_cuts_replay": stock_info["b3_confirmed_cuts_replay"],
           "counts": dict(Counter(a["type"] for p in pantries for a in p["alerts"]))}
    json.dump(out, open(os.path.join(args.work, "pantries.json"), "w"), indent=1)
    print(f"Orders due by {due_end}: {len(pantries)} pantries with alerts, {sum(p['needs_email'] for p in pantries)} need an email. "
          f"Alert counts: {out['counts']}")
    print(f"B2 unposted stock worth checking: " + ", ".join(f"{x['item']} (portal {x['portal_shows']}, warehouse {x['warehouse_has']}, asked {x['open_orders_ask']})" for x in b2[:6]))
    print(f"Next: write {os.path.join(args.work, 'emails.json')} (one email per pantry), then run excel")


# ---------------------------------------------------------------- number check for drafts
def numbers_in(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text or ""))


def allowed_numbers(p):
    """Numbers an email may contain: those in the alert facts, quotes and proofs, order numbers and their dates.
    Priority, severity and partner context are excluded."""
    keep = {"alerts": p["alerts"], "orders": p["orders"]}
    ok = numbers_in(json.dumps(keep, ensure_ascii=False))
    for o in p["orders"]:  # dates written as "Dec 16" / "16 de diciembre"
        ok.add(str(int(o["requested_date"][-2:])))
    for a in p["alerts"]:
        for v in json.dumps(a["facts"]).split('"'):
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
                ok.add(str(int(v[-2:])))
    return ok


def check_draft(p, email):
    text = email.get("subject", "") + " " + email.get("body", "")
    text = re.sub(r"\b\d (quick )?(questions?|preguntas?)\b", "", text)   # "2 quick questions"
    text = re.sub(r"(?m)^\s*\d\.\s", "", text)                           # numbered list markers
    return sorted(numbers_in(text) - allowed_numbers(p))


# ---------------------------------------------------------------- step 3: excel
def plain(name):
    words = [w if w in ("TEFAP", "AP", "RTE", "&") else w.lower() for w in (name or "").split()]
    out = " ".join(words)
    return out[:1].upper() + out[1:]


def fmt_date(s):
    d = dt.date.fromisoformat(s)
    return d.strftime("%a %b ") + str(d.day)


def why_line(p):
    """One plain line: why we're writing to this pantry."""
    out = []
    for a in p["alerts"]:
        f = a["facts"]
        if a["type"] == "A1" and "total_cases" in f:
            out.append(f"Said '{a['quote']}' but has {f['total_cases']} {f['storage'].lower()} cases coming")
        elif a["type"] == "A1" and f.get("needs_confirming"):
            out.append(f"Asked to cancel {plain(f.get('item'))}, but it's not on that order")
        elif a["type"] == "A1":
            out.append(f"Asked to cancel {plain(f.get('item'))}")
        elif a["type"] == "A2" and f.get("needs_confirming"):
            out.append(f"Asked '{a['quote']}': confirm amount")
        elif a["type"] == "A3" and a["title"].startswith("Question"):
            out.append(f"Asked '{a['quote']}'")
    short = sorted({plain(a["facts"]["item"]) for a in p["alerts"] if a["type"] == "B1"})
    if short:
        out.append("May come short: " + ", ".join(short))
    seen = []
    for x in out:
        if x not in seen:
            seen.append(x)
    return "\n".join("• " + x for x in seen)


def scoped_shortages(P):
    end = P["due_window_end"]
    res = []
    for x in P["b1_likely_cuts"]:
        cut = [c for c in x["orders_likely_cut"] if c["requested_date"] <= end and c["cases_likely"] < c["cases_ordered"]]
        if cut:
            res.append((x, cut))
    return res


def decide_today(P, shortages):
    end = P["due_window_end"]
    rows = []
    for p in P["pantries"]:
        for a in p["alerts"]:
            f = a["facts"]
            if a["type"] == "A1" and "total_cases" in f:
                rows.append((0, p["partner_id"], f"Said '{a['quote']}', but their orders this week have {f['total_cases']} "
                             f"{f['storage'].lower()} cases", "Take them, or hold? (email drafted)", "Programs"))
    for x, cut in sorted(shortages, key=lambda t: -len(t[1])):
        rows.append((1, plain(x["item"]), f"{x['cases_asked']} cases asked, {x['cases_on_hand']} on hand: "
                     f"{len(cut)} order(s) due by {fmt_date(end)} likely short", "Who keeps how much? (Warehouse tab)", "Warehouse"))
    held = sorted([x for x in P["b2_unposted"] if x["covers_gap"] and x["portal_shows"] < x["open_orders_ask"]],
                  key=lambda x: x["portal_shows"] - x["open_orders_ask"])
    if held:
        rows.append((2, f"{len(held)} items held off the portal",
                     "In the warehouse but not on the portal, while pantries ask for more: " +
                     ", ".join(f"{plain(x['item'])} {x['unposted_cases']}" for x in held),
                     "Post them? (Warehouse tab)", "Warehouse"))
    for p in P["pantries"]:
        for a in p["alerts"]:
            f = a["facts"]
            if a["type"] == "A1" and f.get("needs_confirming") and "total_cases" not in f:
                rows.append((3, p["partner_id"], f"Asked to cancel {plain(f.get('item'))} on {a['order_no']}, but it isn't on that order",
                             "Which order did they mean? (email drafted)", "Programs"))
    rows.sort(key=lambda r: r[0])
    picked = [r for r in rows if r[0] == 0][:4] + [r for r in rows if r[0] == 1][:4] + \
             [r for r in rows if r[0] == 2][:1] + [r for r in rows if r[0] == 3][:1]
    return [(i, *r[1:]) for i, r in enumerate(picked, 1)]


def cmd_excel(args):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    P = json.load(open(os.path.join(args.work, "pantries.json")))
    emails_path = os.path.join(args.work, "emails.json")
    emails = {e["partner_id"]: e for e in json.load(open(emails_path))["emails"]} if os.path.exists(emails_path) else {}
    to_email = [p for p in P["pantries"] if p.get("needs_email")]
    missing = [p["partner_id"] for p in to_email if p["partner_id"] not in emails]
    if missing:
        print(f"WARNING: {len(missing)} pantries have no draft: {missing[:8]}")
    shortages = scoped_shortages(P)
    end = fmt_date(P["due_window_end"])
    start = fmt_date(business_days_after(args.as_of, 1))

    wb = Workbook()
    green, grey = "2F5D50", "555555"
    hdr_font, hdr_fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=green)
    wrap = Alignment(wrap_text=True, vertical="top")
    title = f"Orders due {start} – {end}: what to fix before the warehouse packs them"
    sub = (f"{len(to_email)} emails ready to approve  ·  {len(shortages)} items short  ·  "
           f"nothing is sent or changed automatically  ·  stock as of {P['snapshot']}")

    def sheet(ws, how, headers, rows, widths):
        ws.append([title]); ws["A1"].font = Font(bold=True, size=14, color=green)
        ws.append([sub]); ws["A2"].font = Font(bold=True, color=grey)
        ws.append([how]); ws["A3"].font = Font(italic=True, color=grey)
        ws.append(headers)
        for c in ws[4]:
            c.font, c.fill, c.alignment = hdr_font, hdr_fill, wrap
        for r in rows:
            ws.append(list(r))
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(4, i).column_letter].width = w
        for row in ws.iter_rows(min_row=5):
            for c in row:
                c.alignment = wrap
        ws.freeze_panes = "A5"

    ws = wb.active
    ws.title = "1. Decide today"
    sheet(ws, "Start here. Each row is one decision. The other tabs have the drafts and details.",
          ["#", "Pantry or item", "What's wrong", "Decide", "Who"],
          decide_today(P, shortages), [4, 24, 70, 38, 11])

    ws = wb.create_sheet("2. Emails to approve")
    rows = []
    for p in to_email:
        e = emails.get(p["partner_id"], {})
        bad = check_draft(p, e) if e else []
        body = (f"Subject: {e['subject']}\n\n{e['body']}" if e else "(no draft)")
        rows.append([p["partner_id"], fmt_date(p["first_order_date"]), why_line(p),
                     body, ("Check: " + ", ".join(bad)) if bad else "OK", "", ""])
    sheet(ws, "Read the draft, pick Approve / Edit / Skip, send approved ones from your own email, then date the Told? column.",
          ["Pantry", "Due", "Why we're writing", "Draft email", "Numbers", "Decision", "Told?"],
          rows, [9, 11, 42, 80, 9, 11, 10])
    dv = DataValidation(type="list", formula1='"Approve,Edit,Skip"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"F5:F{len(rows) + 4}")

    ws = wb.create_sheet("3. Warehouse")
    rows = []
    for w in P["warehouse_lines"]:
        if w["kind"].startswith("Hold"):
            rows.append(["Hold frozen? (ask pantry first)", "Frozen items", w["order_no"], w["partner_id"],
                         f"{w['cases']} cases", w["note"]])
    for x, cut in shortages:
        for c in sorted(cut, key=lambda c: (c["requested_date"], c["order_no"])):
            rows.append(["Short", plain(x["item"]), c["order_no"], c["partner_id"],
                         f"keep {c['cases_likely']} of {c['cases_ordered']}",
                         f"{x['cases_asked']} asked, {x['cases_on_hand']} on hand; filled by date, then order time"])
    for x in P["b2_unposted"]:
        if x["covers_gap"] and x["portal_shows"] < x["open_orders_ask"]:
            pal = ", ".join(f"{pp['pallet_id']} {pp['location']}" for pp in x["pallets"][:3])
            rows.append(["Post to portal?", plain(x["item"]), "", "", f"{x['unposted_cases']} cases",
                         f"Portal {x['portal_shows']}, warehouse {x['warehouse_has']}, asked {x['open_orders_ask']}. {pal}"])
    for w in P["warehouse_lines"]:
        if w["kind"].startswith(("Key in", "Swap", "Pull")):
            rows.append([w["kind"], plain(w["item"]), w["order_no"], w["partner_id"],
                         f"{w['cases']} cases" if w["cases"] not in ("", None) else "", w["note"]])
    sheet(ws, "Proposals only. The warehouse lead decides every hold, cut, posting and added line.",
          ["Action", "Item", "Order", "Pantry", "Proposal", "Why"],
          rows, [26, 24, 11, 9, 16, 70])

    out = args.out or os.path.join(args.work, "morning_alerts.xlsx")
    wb.save(out)
    print(f"Saved {out}: {len(to_email)} emails to approve, {len(shortages)} items short, {len(rows)} warehouse rows.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["prepare", "check", "excel"])
    ap.add_argument("--data", default=".", help="folder with the CSV exports")
    ap.add_argument("--work", default="alerts_work", help="folder for intermediate JSON and the Excel file")
    ap.add_argument("--out", help="Excel output path")
    ap.add_argument("--as-of", default="2026-12-11", help="snapshot date of the exports (YYYY-MM-DD)")
    ap.add_argument("--window", type=int, default=2,
                    help="business days ahead that count as 'due soon' (warehouse processes ~48h out)")
    args = ap.parse_args()
    {"prepare": cmd_prepare, "check": cmd_check, "excel": cmd_excel}[args.step](args)


if __name__ == "__main__":
    main()
