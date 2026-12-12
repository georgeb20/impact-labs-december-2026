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
            "needs_email": True,
            "reply_needed": any(a["type"] == "A1" or (a["type"] == "A2" and a["facts"].get("needs_confirming"))
                               or (a["type"] == "A3" and a["title"].startswith("Question")) for a in al),
            "contact_route": "School counselor (placed the order)" if "counselor" in p.get("orders_placed_by", "").lower()
                             else ("MCFB Programs (places their orders)" if "MCFB" in p.get("orders_placed_by", "") else "Pantry"),
            "context": {k: p.get(k) for k in ("type", "has_cooler", "has_freezer", "families_per_week") if p},
            "orders": [{"order_no": o, "requested_date": m["orders"][o]["requested_date"],
                        "mode": m["orders"][o]["delivery_or_pickup"]} for o in ords],
            "alerts": al})
    def urgent(a):
        """Worth the Facilitator's time today: the truck brings something they can't take, or misses something real."""
        f = a["facts"]
        if a["type"] == "A1" and "total_cases" in f:
            return True                                   # storage clash
        if a["type"] == "A1" and f.get("found_on_orders_same_week") and not f.get("on_this_order"):
            return True                                   # cancel written on the wrong order: item still coming
        if a["type"] == "B1" and "MIXED" not in f["item"] and f["cases_likely"] < f["cases_ordered"]:
            return True                                   # real shortage (donated mixed pallets always vary)
        return False

    for p in pantries:
        p["due_soon"] = True
        p["all_alerts"] = p["alerts"]
        p["alerts"] = [a for a in p["alerts"] if urgent(a)]
        p["needs_email"] = bool(p["alerts"])
    pantries.sort(key=lambda p: (p["severity"], p["first_order_date"], p["next_distribution"] or "9999", p["partner_id"]))
    warehouse_lines = [w for w in warehouse_lines if not w["order_no"] or m["orders"][w["order_no"]]["requested_date"] <= due_end]
    for i, p in enumerate(pantries, 1):
        p["priority"] = i

    out = {"snapshot": SNAPSHOT, "due_window_end": due_end, "pantries": pantries, "b1_likely_cuts": b1, "b2_unposted": b2,
           "warehouse_lines": warehouse_lines, "b3_confirmed_cuts_replay": stock_info["b3_confirmed_cuts_replay"],
           "counts": dict(Counter(a["type"] for p in pantries for a in p["alerts"]))}
    json.dump(out, open(os.path.join(args.work, "pantries.json"), "w"), indent=1)
    print(f"Orders due by {due_end}: {len(pantries)} pantries checked with alerts, {sum(p['needs_email'] for p in pantries)} need a heads-up today. "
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


def ask_line(p):
    """What changes for this pantry, one short line per point (most surprising first)."""
    out = []
    for a in p["alerts"]:
        f = a["facts"]
        if a["type"] == "A1" and "total_cases" in f:
            out.append((0, f"Said '{a['quote']}', but {f['total_cases']} {f['storage'].lower()} cases are coming this week"))
        elif a["type"] == "A1" and f.get("needs_confirming"):
            where = ", ".join(f.get("found_on_orders_same_week") or []) or "none of their orders"
            out.append((1, f"Asked to cancel {plain(f.get('item'))} on the wrong order; it's still coming on {where}"))
        elif a["type"] == "A2":
            out.append((3, f"'{a['quote']}'" + (f" = {f['proposed_cases']} case(s) {plain(f['item'])}" if f.get("proposed_cases")
                                                 else ": no amount, not added")))
        elif a["type"] == "A3" and a["title"].startswith("Question"):
            out.append((4, f"Asked '{a['quote']}'"))
    for a in p["alerts"]:
        if a["type"] == "B1":
            f = a["facts"]
            out.append((2, f"{plain(f['item'])} likely short: {f['cases_likely']} of {f['cases_ordered']} cases"))
    seen = []
    for _, x in sorted(out):
        if x not in seen:
            seen.append(x)
    return "\n".join(seen)


def scoped_shortages(P):
    end = P["due_window_end"]
    res = []
    for x in P["b1_likely_cuts"]:
        cut = [c for c in x["orders_likely_cut"] if c["requested_date"] <= end and c["cases_likely"] < c["cases_ordered"]]
        if cut:
            res.append((x, sorted(cut, key=lambda c: (c["requested_date"], c["order_no"]))))
    return sorted(res, key=lambda t: -len(t[1]))


def cmd_excel(args):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    P = json.load(open(os.path.join(args.work, "pantries.json")))
    emails_path = os.path.join(args.work, "emails.json")
    emails = {e["partner_id"]: e for e in json.load(open(emails_path))["emails"]} if os.path.exists(emails_path) else {}
    pantries = sorted(P["pantries"], key=lambda p: (p["severity"], p["first_order_date"], p["partner_id"]))
    missing = [p["partner_id"] for p in pantries if p.get("needs_email") and p["partner_id"] not in emails]
    if missing:
        print(f"WARNING: {len(missing)} pantries have no draft: {missing[:8]}")
    shortages = scoped_shortages(P)
    n_reply = sum(1 for p in pantries if p.get("reply_needed"))
    start, end = fmt_date(business_days_after(args.as_of, 1)), fmt_date(P["due_window_end"])
    header = (f"Orders due {start} – {end}  ·  {len(pantries)} pantries to tell what to expect  ·  "
              f"{len(shortages)} items short  ·  nothing goes out without approval  ·  stock as of {P['snapshot']}")

    green = "2F5D50"
    hdr_font, hdr_fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor=green)
    reply_fill = PatternFill("solid", fgColor="FFF4D6")
    wrap = Alignment(wrap_text=True, vertical="top")

    def top(ws, how):
        ws.append([header]); ws["A1"].font = Font(bold=True, size=13, color=green)
        ws.append([how]); ws["A2"].font = Font(italic=True, color="555555")

    def head(ws, cols):
        ws.append(cols)
        for c in ws[ws.max_row]:
            c.font, c.fill, c.alignment = hdr_font, hdr_fill, wrap

    # Tab 1
    wb = Workbook()
    t1 = wb.active
    t1.title = "1. Contact today"
    todo = [p for p in pantries if p.get("needs_email")]
    rest = len(pantries) - len(todo)
    t1.append([f"{len(todo)} pantries need a heads-up today"]); t1["A1"].font = Font(bold=True, size=16, color=green)
    t1.append([f"{len(pantries)} pantries with orders due {start} – {end} checked  ·  stock as of {P['snapshot']}  ·  "
               f"nothing is sent until you approve it"]); t1["A2"].font = Font(color="555555")
    head(t1, ["Pantry", "Due", "What's wrong", "Draft email (review, then send from your email)", "Status"])
    red, amber = PatternFill("solid", fgColor="F8D7DA"), PatternFill("solid", fgColor="FFF4D6")
    for p in todo:
        e = emails.get(p["partner_id"])
        bad = check_draft(p, e) if e else ["no draft"]
        body = f"Subject: {e['subject']}\n\n{e['body']}" if e else "(no draft)"
        t1.append([p["partner_id"], fmt_date(p["first_order_date"]), ask_line(p), body, "Check numbers" if bad else "Review"])
        fill = red if any(a["type"] == "A1" for a in p["alerts"]) else amber
        for c in t1[t1.max_row][:3]:
            c.fill = fill
    t1.append([])
    t1.append([f"{rest} other pantries checked: nothing urgent. Their routine requests and mixed-pallet shortages are on the Warehouse tab."])
    t1[t1.max_row][0].font = Font(italic=True, color="555555")
    for col, w in zip("ABCDE", [9, 11, 46, 75, 15]):
        t1.column_dimensions[col].width = w
    for row in t1.iter_rows(min_row=4, max_row=3 + len(todo)):
        for c in row:
            c.alignment = wrap
    t1.freeze_panes = "A4"
    dv = DataValidation(type="list", formula1='"Review,Check numbers,Approved,Sent,Pantry replied,Skip"', allow_blank=True)
    t1.add_data_validation(dv)
    dv.add(f"E4:E{3 + len(todo)}")
    last1 = 3 + len(todo)

    # Tab 2: only real warehouse decisions
    t2 = wb.create_sheet("2. Warehouse")
    real_short = [(x, cut) for x, cut in shortages if "MIXED" not in x["item"]]
    urgent_ids = {p["partner_id"] for p in todo}
    holds = defaultdict(list)
    pulls = []
    for w in P["warehouse_lines"]:
        if w["partner_id"] in urgent_ids and w["kind"].startswith("Hold"):
            holds[w["partner_id"]].append(w)
        elif w["partner_id"] in urgent_ids and w["kind"].startswith("Pull"):
            pulls.append(w)
    status = lambda pid: (f"=IFERROR(INDEX('1. Contact today'!$E$4:$E${last1},"
                          f"MATCH(\"{pid}\",'1. Contact today'!$A$4:$A${last1},0)),\"\")")
    decisions = []
    for x, cut in real_short:
        decisions.append([plain(x["item"]), f"{x['cases_asked']} cases asked, {x['cases_on_hand']} on hand",
                          "; ".join(f"{c['order_no']} ({c['partner_id']}) gets {c['cases_likely']} of {c['cases_ordered']}" for c in cut),
                          ""])
    for pid, ws_ in holds.items():
        n = sum(w["cases"] for w in ws_)
        total = next((a["facts"]["total_cases"] for p in todo if p["partner_id"] == pid for a in p["alerts"]
                      if "total_cases" in a["facts"]), n)
        later = f" ({total - n} more on later orders this week)" if total > n else ""
        decisions.append([f"{pid} frozen", ws_[0]["note"].replace("Pantry wrote on", "Wrote on"),
                          f"If they ask: hold {n} frozen cases on " + ", ".join(w["order_no"] for w in ws_) + later, status(pid)])
    for w in pulls:
        decisions.append([f"{w['partner_id']} {plain(w['item']).lower()}", w["note"].replace("Pantry wrote on", "Wrote on"),
                          f"If they confirm: remove {w['cases']} cases from {w['order_no']}", status(w["partner_id"])])
    t2.title = "2. Comments to key in"
    adds = defaultdict(list)
    for w in P["warehouse_lines"]:
        if w["kind"].startswith("Key in") and isinstance(w["cases"], (int, float)) and w["cases"]:
            adds[(w["order_no"], w["partner_id"])].append(f"{plain(w['item'])}: {w['cases']} cases")
    vague = defaultdict(list)
    for w in P["warehouse_lines"]:
        if w["kind"].startswith(("Key in", "Swap")) and not isinstance(w["cases"], (int, float)):
            vague[(w["order_no"], w["partner_id"])].append(plain(w["item"]))
    t2.append([f"{len(adds)} orders have comment requests ready to key in"]); t2["A1"].font = Font(bold=True, size=16, color=green)
    t2.append([f"Read from the comment boxes on orders due {start} – {end} and converted to cases, so nobody retypes them. "
               f"Print for the warehouse; staff approve each line."]); t2["A2"].font = Font(color="555555")
    head(t2, ["Order", "Pantry", "Add (cases)"])
    for (no, pid), items in sorted(adds.items()):
        t2.append([no, pid, "; ".join(items)])
    t2.append([])
    t2.append([f"{len(vague)} more orders asked for something with no amount (e.g. 'Need eggs'). Left for staff: "
               + ", ".join(f"{no} {', '.join(sorted(set(v))).lower()}" for (no, _), v in sorted(vague.items())[:6])
               + (" ..." if len(vague) > 6 else "")])
    t2[t2.max_row][0].font = Font(italic=True, color="555555")
    for col, w in zip("ABC", [14, 10, 70]):
        t2.column_dimensions[col].width = w
    for row in t2.iter_rows(min_row=4):
        for c in row:
            c.alignment = wrap
    t2.page_setup.orientation = "landscape"
    t2.sheet_properties.pageSetUpPr.fitToPage = True
    t2.page_setup.fitToWidth, t2.page_setup.fitToHeight = 1, 0
    rows = list(adds)

    out = args.out or os.path.join(args.work, "morning_alerts.xlsx")
    wb.save(out)
    print(f"Saved {out}: {len(todo)} pantries to contact, {len(rows)} orders with comment lines to key in.")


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
