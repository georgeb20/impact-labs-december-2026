"""Render a mock demo video of the order-check skill.

A user drops two .xlsx exports into the Claude desktop app and asks it to run the skill.
The skill reads the Available Food List and the upcoming orders, predicts
which lines will be reduced or removed, and drafts one email per pantry for
staff to review. Nothing is sent.

The numbers and drafts come from the sample data in ../data (p3_*.csv).

Setup:  pip install pillow imageio imageio-ffmpeg
Run:    python make_video.py          -> writes order-check-demo.mp4
"""
import collections
import csv
import math
import os
from datetime import date

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = os.path.join(HERE, "order-check-demo.mp4")

SKILL = "order-check"
FILE_A = "available_food_list_dec11.xlsx"
FILE_B = "orders_dec14-23.xlsx"
PROMPT = "run the order-check skill and draft emails to every pantry whose order will change"

W, H, FPS = 1280, 720, 30
DURATION = 34.0

FONTS = "C:/Windows/Fonts/"


def font(name, size):
    try:
        return ImageFont.truetype(FONTS + name, size)
    except OSError:
        return ImageFont.load_default()


MONO = font("consola.ttf", 16)
MONO_B = font("consolab.ttf", 16)
UI = font("segoeui.ttf", 15)
UI_S = font("segoeui.ttf", 13)
UI_B = font("seguisb.ttf", 15)
UI_H = font("seguisb.ttf", 19)
UI_BIG = font("seguisb.ttf", 40)
UI_MED = font("segoeui.ttf", 22)

# Colors
BG_TOP, BG_BOT = (28, 32, 48), (52, 40, 66)
TERM_BG, TERM_BAR = (24, 24, 27), (39, 39, 42)
FG, DIM, ORANGE = (228, 228, 231), (130, 130, 140), (217, 119, 87)
GREEN, BLUE, YELLOW, RED = (110, 200, 140), (120, 170, 240), (230, 200, 110), (235, 110, 110)


# ---------------------------------------------------------------- data
def load(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def analyze():
    food = {r["item_code"]: r for r in load("p3_available_food_list.csv")}
    orders = {r["order_no"]: r for r in load("p3_orders.csv") if r["requested_date"] >= "2026-12-14"}
    lines = [r for r in load("p3_order_lines.csv") if r["order_no"] in orders and r["cases_ordered"]]

    # First come, first served by when the order was placed, capped by the per-agency limit.
    lines.sort(key=lambda l: orders[l["order_no"]]["placed_at"])
    left = {k: int(v["cases_available"]) for k, v in food.items()}
    demand = collections.Counter()
    for l in lines:
        demand[l["item_code"]] += int(l["cases_ordered"])
    issues = collections.defaultdict(list)
    for l in lines:
        f = food.get(l["item_code"])
        asked = int(l["cases_ordered"])
        if not f:
            issues[l["order_no"]].append((l["description"], asked, 0, "not on this week's list"))
            continue
        lim = f["limit_per_agency_cases"]
        cap = min(asked, int(lim)) if lim else asked
        got = min(cap, left[l["item_code"]])
        left[l["item_code"]] -= got
        if got < asked:
            if lim and int(lim) < asked and got == int(lim):
                why = f"limit is {lim} per agency"
            else:
                why = "not enough on hand for every order"
            issues[l["order_no"]].append((f["description"], asked, got, why))

    oversold = sum(1 for k, d in demand.items() if k in food and d > int(food[k]["cases_available"]))
    stats = dict(
        items=len(food),
        orders=len(orders),
        lines=len(lines),
        oversold=oversold,
        over_limit=sum(1 for v in issues.values() for i in v if i[3].startswith("limit")),
        affected=len(issues),
        changed_lines=sum(len(v) for v in issues.values()),
    )
    # Pick three readable examples: soonest delivery, 2-4 changed lines.
    picks = sorted(
        (o for o in issues if 2 <= len(issues[o]) <= 4),
        key=lambda o: (orders[o]["requested_date"], -len(issues[o]), o),
    )[:3]
    drafts = []
    for o in picks:
        od = orders[o]
        d = date.fromisoformat(od["requested_date"])
        num = od["partner_id"].split("-")[1]
        drafts.append(dict(
            order=o,
            pid=od["partner_id"],
            label=f"Partner {num}",
            when=d.strftime("%a, %b ") + str(d.day),
            kind=od["delivery_or_pickup"].lower(),
            issues=issues[o],
        ))
    return stats, drafts


STATS, DRAFTS = analyze()


# ---------------------------------------------------------------- helpers
def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def lerp(a, b, x):
    return a + (b - a) * x


def gradient():
    arr = np.zeros((H, W, 3), dtype=np.uint8)
    for c in range(3):
        arr[:, :, c] = np.linspace(BG_TOP[c], BG_BOT[c], H)[:, None]
    return Image.fromarray(arr)


BACKGROUND = gradient()


def shadow(img, box, radius=14, spread=18, alpha=110):
    x0, y0, x1, y1 = box
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(spread, 0, -3):
        a = int(alpha * (1 - i / spread) ** 2 / 3)
        d.rounded_rectangle((x0 - i, y0 - i + 8, x1 + i, y1 + i + 8), radius + i, fill=(0, 0, 0, a))
    img.alpha_composite(layer)


def xlsx_icon(d, x, y, name, alpha=255, scale=1.0):
    w, h = int(54 * scale), int(66 * scale)
    d.rounded_rectangle((x, y, x + w, y + h), 6, fill=(255, 255, 255, alpha))
    d.polygon([(x + w - 16, y), (x + w, y + 16), (x + w - 16, y + 16)], fill=(210, 210, 215, alpha))
    d.rounded_rectangle((x + 6, y + h - 28, x + w - 6, y + h - 8), 3, fill=(33, 115, 70, alpha))
    d.text((x + w / 2, y + h - 18), "XLSX", font=UI_S, fill=(255, 255, 255, alpha), anchor="mm")
    for i in range(3):
        d.line((x + 8, y + 12 + i * 8, x + w - 20, y + 12 + i * 8), fill=(33, 115, 70, alpha), width=2)
    if name:
        d.text((x + w / 2, y + h + 6), name, font=UI_S, fill=(240, 240, 245, alpha), anchor="ma")


def cursor(d, x, y):
    pts = [(x, y), (x, y + 20), (x + 5, y + 15), (x + 9, y + 24), (x + 12, y + 23), (x + 8, y + 14), (x + 15, y + 14)]
    d.polygon(pts, fill=(255, 255, 255), outline=(0, 0, 0))


def wrap(text, fnt, width, d):
    out, line = [], ""
    for word in text.split(" "):
        test = (line + " " + word).strip()
        if d.textlength(test, font=fnt) <= width:
            line = test
        else:
            out.append(line)
            line = word
    out.append(line)
    return out


# ---------------------------------------------------------------- timeline
TERM = (40, 36, 940, 684)
FOLDER = (968, 36, 1244, 300)
ICON_A = (1000, 96)
ICON_B = (1120, 96)
DROP = (520, 600)

T_DRAG_A = (1.2, 2.6)
T_DRAG_B = (3.0, 4.4)
T_TYPE = (4.8, 8.6)
T_ENTER = 9.0
T_EMAIL_IN = 15.2
T_DRAFT = 3.6           # seconds per draft
T_END = T_EMAIL_IN + 0.8 + T_DRAFT * len(DRAFTS) + 0.4

S = STATS
INK, MUTED, LINE = (41, 38, 34), (125, 119, 108), (222, 218, 207)
CREAM, SIDEBAR, BUBBLE = (250, 249, 245), (240, 238, 231), (236, 232, 221)
SERIF = font("georgia.ttf", 26)
SPARK = font("seguisym.ttf", 20)
SIDE_W = 200
INPUT = (TERM[0] + SIDE_W + 40, TERM[3] - 132, TERM[2] - 40, TERM[3] - 22)

STEPS = [  # (time after send, title, detail)
    (0.3, f"Using skill: {SKILL}", "Predicts order changes and drafts partner emails"),
    (0.8, f"Reading {FILE_A}", f"{S['items']} items · cases on hand · per-agency limits"),
    (1.3, f"Reading {FILE_B}", f"{S['orders']} orders · {S['lines']:,} lines · Dec 14-23"),
    (1.8, "Checking every line against stock and limits", "First come, first served, the way the warehouse releases"),
]
T_RESULTS, T_ARTIFACT, T_DONE = 3.4, 4.3, 4.8


def spark(d, x, y, col=ORANGE):
    d.text((x, y), "✻", font=SPARK, fill=col)


def file_card(d, x, y, name, w=190):
    d.rounded_rectangle((x, y, x + w, y + 52), 8, fill=(255, 255, 255), outline=LINE)
    d.rounded_rectangle((x + 8, y + 8, x + 44, y + 44), 6, fill=(33, 115, 70))
    d.text((x + 26, y + 26), "XLS", font=UI_S, fill=(255, 255, 255), anchor="mm")
    short = name if len(name) <= 22 else name[:20] + "…"
    d.text((x + 54, y + 8), short, font=UI_S, fill=INK)
    d.text((x + 54, y + 27), "XLSX · spreadsheet", font=UI_S, fill=MUTED)


def draw_terminal(img, t):
    """Claude desktop app window."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = TERM
    shadow(img, TERM)
    d.rounded_rectangle(TERM, 12, fill=CREAM)
    # sidebar
    d.rounded_rectangle((x0, y0, x0 + SIDE_W, y1), 12, fill=SIDEBAR)
    d.rectangle((x0 + SIDE_W - 12, y0, x0 + SIDE_W, y1), fill=SIDEBAR)
    d.line((x0 + SIDE_W, y0, x0 + SIDE_W, y1), fill=LINE)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((x0 + 16 + i * 20, y0 + 14, x0 + 27 + i * 20, y0 + 25), fill=c)
    spark(d, x0 + 18, y0 + 44)
    d.text((x0 + 44, y0 + 44), "Claude", font=font("georgia.ttf", 20), fill=INK)
    d.rounded_rectangle((x0 + 14, y0 + 86, x0 + SIDE_W - 14, y0 + 118), 8, fill=(229, 226, 216))
    d.text((x0 + 28, y0 + 93), "+  New chat", font=UI_B, fill=INK)
    d.text((x0 + 18, y0 + 140), "Recents", font=UI_S, fill=MUTED)
    recents = ["Partner order check", "Weekly pantry note", "Food list cleanup", "Delivery window FAQ"]
    for i, r in enumerate(recents):
        ry = y0 + 162 + i * 30
        if i == 0 and t >= T_ENTER:
            d.rounded_rectangle((x0 + 10, ry - 4, x0 + SIDE_W - 10, ry + 22), 6, fill=(229, 226, 216))
        d.text((x0 + 18, ry), r, font=UI_S, fill=INK)
    d.ellipse((x0 + 16, y1 - 46, x0 + 44, y1 - 18), fill=(120, 110, 160))
    d.text((x0 + 30, y1 - 32), "PS", font=UI_S, fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 54, y1 - 41), "Programs staff", font=UI_S, fill=INK)

    mx0, mx1 = x0 + SIDE_W, x1
    mid = (mx0 + mx1) / 2
    title = "Partner order check" if t >= T_ENTER else "New chat"
    d.text((mid, y0 + 20), title, font=UI_S, fill=MUTED, anchor="mm")

    attached = [f for f, (a, b) in ((FILE_A, T_DRAG_A), (FILE_B, T_DRAG_B)) if t >= b]
    typed = ""
    if t >= T_TYPE[0]:
        n = int(len(PROMPT) * min(1, (t - T_TYPE[0]) / (T_TYPE[1] - T_TYPE[0])))
        typed = PROMPT[:n]

    cx0, cx1 = mx0 + 40, mx1 - 40  # conversation column
    if t < T_ENTER:
        spark(d, mid - 150, 210)
        d.text((mid - 120, 206), "Good afternoon", font=SERIF, fill=INK)
        d.text((mid, 256), f"Skill ready: {SKILL}", font=UI_S, fill=MUTED, anchor="mm")
    else:
        te = t - T_ENTER
        # user message: files then bubble, right aligned
        y = y0 + 48
        fx = cx1 - 2 * 190 - 10
        for i, f in enumerate(attached):
            file_card(d, fx + i * 200, y, f)
        y += 62
        wl = wrap(PROMPT, UI, 380, d)
        bw = max(d.textlength(w, font=UI) for w in wl) + 32
        d.rounded_rectangle((cx1 - bw, y, cx1, y + 20 + 22 * len(wl)), 14, fill=BUBBLE)
        for i, w in enumerate(wl):
            d.text((cx1 - bw + 16, y + 10 + i * 22), w, font=UI, fill=INK)
        y += 34 + 22 * len(wl)
        # Claude reply
        spark(d, cx0, y - 2, ORANGE if te > 5 or int(te * 3) % 2 == 0 else (240, 170, 140))
        y += 4
        shown = [s for s in STEPS if te >= s[0]]
        if te >= T_RESULTS:
            d.rounded_rectangle((cx0 + 30, y, cx0 + 360, y + 34), 10, fill=(244, 242, 236), outline=LINE)
            d.ellipse((cx0 + 44, y + 12, cx0 + 54, y + 22), fill=GREEN)
            d.text((cx0 + 64, y + 7), f"Ran {SKILL} on 2 files · 4 steps  ›", font=UI_B, fill=INK)
            y += 48
        elif shown:
            bh = 14 + 40 * len(shown) + (14 if 1.8 <= te < T_RESULTS else 0)
            d.rounded_rectangle((cx0 + 30, y, cx1, y + bh), 10, fill=(244, 242, 236), outline=LINE)
            sy = y + 8
            for at, ttl, det in shown:
                running = (ttl.startswith("Checking") and te < T_RESULTS) or (te - at < 0.4)
                col = ORANGE if running else GREEN
                d.ellipse((cx0 + 44, sy + 6, cx0 + 54, sy + 16), fill=col)
                d.text((cx0 + 64, sy), ttl, font=UI_B, fill=INK)
                d.text((cx0 + 64, sy + 19), det, font=UI_S, fill=MUTED)
                sy += 40
            if 1.8 <= te < T_RESULTS:
                frac = (te - 1.8) / (T_RESULTS - 1.8)
                d.rounded_rectangle((cx0 + 64, sy, cx1 - 120, sy + 6), 3, fill=LINE)
                d.rounded_rectangle((cx0 + 64, sy, cx0 + 64 + (cx1 - 184 - cx0) * frac, sy + 6), 3, fill=ORANGE)
                d.text((cx1 - 14, sy - 6), f"{int(frac * S['lines']):,} lines", font=UI_S, fill=MUTED, anchor="ra")
            y += bh + 14
        if te >= T_RESULTS:
            res = [
                f"• {S['oversold']} items are ordered past what's on hand",
                f"• {S['over_limit']} lines go over the per-agency limit",
                f"• {S['changed_lines']} lines will likely change, across {S['affected']} orders",
            ]
            d.text((cx0 + 30, y), "Here's what will likely change before the trucks go out:", font=UI, fill=INK)
            y += 26
            for k, r in enumerate(res):
                if te >= T_RESULTS + 0.15 * k:
                    d.text((cx0 + 40, y), r, font=UI, fill=INK)
                    y += 23
            y += 10
        if te >= T_ARTIFACT:
            d.rounded_rectangle((cx0 + 30, y, cx0 + 400, y + 58), 10, fill=(255, 255, 255), outline=LINE)
            d.rounded_rectangle((cx0 + 40, y + 10, cx0 + 78, y + 48), 8, fill=(250, 236, 228))
            d.text((cx0 + 59, y + 29), "✉", font=SPARK, fill=ORANGE, anchor="mm")
            d.text((cx0 + 90, y + 10), "Order heads-up drafts", font=UI_B, fill=INK)
            d.text((cx0 + 90, y + 31), f"{S['affected']} emails · not sent · click to open", font=UI_S, fill=MUTED)
            y += 70
        if te >= T_DONE:
            d.text((cx0 + 30, y), "Nothing has been sent. Review each draft, add the contact from the", font=UI, fill=INK)
            d.text((cx0 + 30, y + 22), "partner list, then approve.", font=UI, fill=INK)

    # input box
    ix0, iy0, ix1, iy1 = INPUT
    shadow(img, INPUT, alpha=40, spread=9)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(INPUT, 16, fill=(255, 255, 255), outline=LINE)
    ty = iy0 + 16
    if t < T_ENTER and attached:
        for i, f in enumerate(attached):
            file_card(d, ix0 + 14 + i * 200, iy0 + 10, f)
        ty = iy0 + 70
    if t < T_ENTER and (typed or attached):
        room = ix1 - ix0 - 40
        shown_txt = typed
        while shown_txt and d.textlength(shown_txt, font=UI) > room:
            shown_txt = shown_txt[1:]
        d.text((ix0 + 18, ty), shown_txt, font=UI, fill=INK)
        if int(t * 2.2) % 2 == 0 or (T_TYPE[0] <= t < T_TYPE[1]):
            cx = ix0 + 19 + d.textlength(shown_txt, font=UI)
            d.line((cx, ty + 2, cx, ty + 20), fill=INK, width=2)
    else:
        hint = "How can I help you today?" if t < T_ENTER else "Reply to Claude…"
        d.text((ix0 + 18, ty), hint, font=UI, fill=(165, 160, 150))
    if not (t < T_ENTER and attached):
        d.text((ix0 + 18, iy1 - 30), "+", font=UI_H, fill=MUTED)
        d.text((ix1 - 60, iy1 - 28), "Opus 5.5", font=UI_S, fill=MUTED, anchor="ra")
    hot = t < T_ENTER and typed
    d.rounded_rectangle((ix1 - 44, iy1 - 38, ix1 - 12, iy1 - 8), 8, fill=ORANGE if hot else (232, 200, 186))
    d.text((ix1 - 28, iy1 - 23), "↑", font=UI_B, fill=(255, 255, 255), anchor="mm")


def draw_folder(img, t):
    d = ImageDraw.Draw(img)
    shadow(img, FOLDER, alpha=80)
    x0, y0, x1, y1 = FOLDER
    d.rounded_rectangle(FOLDER, 10, fill=(245, 245, 248, 235))
    d.rounded_rectangle((x0, y0, x1, y0 + 34), 10, fill=(230, 230, 236))
    d.rectangle((x0, y0 + 22, x1, y0 + 34), fill=(230, 230, 236))
    d.text((x0 + 14, y0 + 8), "Downloads  ›  Primarius exports", font=UI_S, fill=(60, 60, 70))
    for (ix, iy), name, (a, b) in ((ICON_A, "available_food_\nlist_dec11.xlsx", T_DRAG_A),
                                    (ICON_B, "orders_\ndec14-23.xlsx", T_DRAG_B)):
        ghost = 90 if t >= a else 255
        xlsx_icon(d, ix, iy, None, alpha=ghost)
        d.multiline_text((ix + 27, iy + 74), name, font=UI_S, fill=(50, 50, 60), anchor="ma", align="center")


def drag_pos(t):
    """Return cursor position and which icon (if any) is being dragged."""
    rest = (1180, 420)
    for (ix, iy), (a, b), tag in ((ICON_A, T_DRAG_A, "A"), (ICON_B, T_DRAG_B, "B")):
        grab = (ix + 27, iy + 33)
        if a - 0.5 <= t < a:
            prev = rest if tag == "A" else DROP
            k = ease((t - (a - 0.5)) / 0.5)
            return (lerp(prev[0], grab[0], k), lerp(prev[1], grab[1], k)), None
        if a <= t < b:
            k = ease((t - a) / (b - a))
            return (lerp(grab[0], DROP[0], k), lerp(grab[1], DROP[1], k)), tag
    if t < T_DRAG_A[0] - 0.5:
        return rest, None
    if T_EMAIL_IN - 1.2 <= t < T_EMAIL_IN:
        k = ease((t - (T_EMAIL_IN - 1.2)) / 0.8)
        return (lerp(DROP[0], 470, k), lerp(DROP[1], 412, k)), None
    if t < T_EMAIL_IN:
        return DROP, None
    return None, None


def draw_email(img, t, idx, slide):
    dr = DRAFTS[idx]
    x0 = int(lerp(W + 20, 360, slide))
    y0, x1, y1 = 60, x0 + 880, 690
    box = (x0, y0, x1, y1)
    shadow(img, box, alpha=140)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, 12, fill=(250, 250, 252))
    d.rounded_rectangle((x0, y0, x1, y0 + 44), 12, fill=(201, 100, 66))
    d.rectangle((x0, y0 + 30, x1, y0 + 44), fill=(201, 100, 66))
    d.text((x0 + 18, y0 + 11), f"Order heads-up drafts  ·  {S['affected']} waiting for review", font=UI_B, fill=(255, 255, 255))
    d.rounded_rectangle((x1 - 210, y0 + 10, x1 - 16, y0 + 34), 12, fill=(255, 214, 102))
    d.text((x1 - 113, y0 + 22), "DRAFT · NOT SENT", font=UI_B, fill=(60, 45, 0), anchor="mm")

    # Left list
    lx1 = x0 + 230
    d.rectangle((x0, y0 + 44, lx1, y1 - 12), fill=(238, 240, 245))
    d.line((lx1, y0 + 44, lx1, y1), fill=(215, 218, 225))
    for i, o in enumerate(DRAFTS):
        ry = y0 + 56 + i * 64
        if i == idx:
            d.rounded_rectangle((x0 + 8, ry, lx1 - 8, ry + 58), 6, fill=(248, 226, 214))
        d.text((x0 + 18, ry + 6), o["label"] + f"  ({o['pid']})", font=UI_B, fill=(30, 30, 40))
        d.text((x0 + 18, ry + 30), f"{o['order']} · {len(o['issues'])} changes", font=UI_S, fill=(90, 90, 100))
    more = S["affected"] - len(DRAFTS)
    d.text((x0 + 18, y0 + 56 + len(DRAFTS) * 64 + 8), f"+ {more} more drafts", font=UI_S, fill=(110, 110, 120))

    # Message
    mx, my = lx1 + 22, y0 + 62
    mw = x1 - mx - 22
    first = dr["issues"][0][0].title()
    rows = [
        ("To:", f"{dr['label']} order contact  —  staff adds address from the partner list"),
        ("Subject:", f"Your {dr['when']} order ({dr['order']}): {len(dr['issues'])} items will likely change"),
    ]
    for k, v in rows:
        d.text((mx, my), k, font=UI_B, fill=(100, 100, 110))
        d.text((mx + 70, my), v, font=UI, fill=(30, 30, 40))
        my += 26
    d.line((mx, my + 4, x1 - 22, my + 4), fill=(220, 222, 228))
    my += 18
    body = [
        f"Hi {dr['label']} team,",
        "",
        f"Before your {dr['kind']} on {dr['when']}, here is what will likely be different from what you ordered:",
    ]
    for ln in body:
        for w in (wrap(ln, UI, mw, d) if ln else [""]):
            d.text((mx, my), w, font=UI, fill=(30, 30, 40))
            my += 22
    my += 6
    for desc, asked, got, why in dr["issues"]:
        d.rounded_rectangle((mx, my, x1 - 22, my + 44), 6, fill=(255, 247, 230) if got else (253, 234, 234))
        d.text((mx + 12, my + 4), desc.title(), font=UI_B, fill=(30, 30, 40))
        result = f"expect {got}" if got else "likely removed"
        d.text((x1 - 34, my + 4), f"ordered {asked}  →  {result}", font=UI_B,
               fill=(160, 100, 0) if got else (190, 50, 50), anchor="ra")
        d.text((mx + 12, my + 23), why.capitalize(), font=UI_S, fill=(100, 100, 110))
        my += 52
    my += 6
    tail = [
        "Everything else on your order looks fine. If you want a substitute, reply to this email today "
        "and we will do our best before the truck is loaded.",
        "",
        "Programs team, Montgomery County Food Bank",
    ]
    for ln in tail:
        for w in (wrap(ln, UI, mw, d) if ln else [""]):
            d.text((mx, my), w, font=UI, fill=(30, 30, 40))
            my += 22
    # Buttons
    by = y1 - 56
    d.rounded_rectangle((mx, by, mx + 160, by + 36), 6, fill=(201, 100, 66))
    d.text((mx + 80, by + 18), "Approve & send", font=UI_B, fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle((mx + 172, by, mx + 252, by + 36), 6, outline=(180, 185, 195), width=1)
    d.text((mx + 212, by + 18), "Edit", font=UI_B, fill=(50, 50, 60), anchor="mm")
    d.text((mx + 268, by + 9), "A person reviews before anything goes out.", font=UI_S, fill=(110, 110, 120))


def draw_caption(img, t):
    caps = [
        (0.0, T_DRAG_B[1] + 0.2, "Two exports from the partner portal"),
        (T_TYPE[0], T_ENTER, "Ask Claude to run the skill"),
        (T_ENTER, T_EMAIL_IN, "It checks every order line against stock and limits"),
        (T_EMAIL_IN, T_END, "A heads-up email for each pantry, drafted before the truck goes out"),
    ]
    for a, b, text in caps:
        if a <= t < b:
            k = min(ease((t - a) / 0.3), ease((b - t) / 0.3))
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            tw = d.textlength(text, font=UI_H)
            cx, cy = W / 2, H - 14
            d.rounded_rectangle((cx - tw / 2 - 18, cy - 34, cx + tw / 2 + 18, cy - 2), 16,
                                fill=(0, 0, 0, int(170 * k)))
            d.text((cx, cy - 18), text, font=UI_H, fill=(255, 255, 255, int(255 * k)), anchor="mm")
            img.alpha_composite(layer)


def draw_end(img, t):
    k = ease((t - T_END) / 0.6)
    layer = Image.new("RGBA", img.size, (18, 18, 28, int(235 * k)))
    d = ImageDraw.Draw(layer)
    a = int(255 * k)
    d.text((W / 2, 250), f"/{SKILL}", font=UI_BIG, fill=(217, 119, 87, a), anchor="mm")
    d.text((W / 2, 310), "Two exports in. Heads-up emails out, before the truck.", font=UI_MED,
           fill=(240, 240, 245, a), anchor="mm")
    lines = [
        f"{S['orders']} orders checked  ·  {S['changed_lines']} likely changes found  ·  {S['affected']} drafts",
        "Runs on Primarius exports  ·  Run by Programs staff  ·  Nothing is sent without approval",
    ]
    for i, ln in enumerate(lines):
        d.text((W / 2, 380 + i * 34), ln, font=UI, fill=(170, 170, 185, a), anchor="mm")
    d.text((W / 2, 520), "Mock-up built from the food bank's sample data", font=UI_S,
           fill=(120, 120, 135, a), anchor="mm")
    img.alpha_composite(layer)


def frame(t):
    img = BACKGROUND.copy().convert("RGBA")
    draw_folder(img, t)
    draw_terminal(img, t)
    d = ImageDraw.Draw(img)
    pos, held = drag_pos(t)
    if held:
        xlsx_icon(d, pos[0] - 27, pos[1] - 33, None, alpha=230)
        name = FILE_A if held == "A" else FILE_B
        tw = d.textlength(name, font=UI_S)
        d.rounded_rectangle((pos[0] + 22, pos[1] + 18, pos[0] + 34 + tw, pos[1] + 40), 5, fill=(201, 100, 66))
        d.text((pos[0] + 28, pos[1] + 21), name, font=UI_S, fill=(255, 255, 255))
        # drop target highlight
        ix0, iy0, ix1, iy1 = INPUT
        d.rounded_rectangle((ix0 - 4, iy0 - 4, ix1 + 4, iy1 + 4), 18, outline=ORANGE, width=2)
    if t >= T_EMAIL_IN:
        te = t - T_EMAIL_IN
        slide = ease(te / 0.7)
        idx = min(len(DRAFTS) - 1, int(max(0, te - 0.8) // T_DRAFT))
        draw_email(img, t, idx, slide)
    if pos and not held and t < T_EMAIL_IN:
        cursor(ImageDraw.Draw(img), *pos)
    draw_caption(img, t)
    if t >= T_END:
        draw_end(img, t)
    return img.convert("RGB")


def main():
    total = int(max(DURATION, T_END + 3.5) * FPS)
    w = imageio.get_writer(OUT, fps=FPS, codec="libx264", quality=8, macro_block_size=8)
    for i in range(total):
        w.append_data(np.asarray(frame(i / FPS)))
    w.close()
    print(f"Wrote {OUT} ({total / FPS:.1f}s)")
    print("Stats:", STATS)
    for dr in DRAFTS:
        print(dr["order"], dr["pid"], dr["issues"])


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--stills":
        for s in (0.5, 2.0, 7.0, 11.5, 14.5, 16.5, 20.0, 24.0, T_END + 1.5):
            frame(s).save(os.path.join(HERE, f"still_{s:05.1f}.png"))
    else:
        main()
