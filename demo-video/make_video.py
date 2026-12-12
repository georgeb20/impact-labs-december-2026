"""Render a mock demo video of the food-bank-alerts skill in the Claude desktop app.

The Programs Facilitator drops the four Primarius exports the skill needs
(orders, order lines, available food list, warehouse pallet list) into Claude and asks for the
morning alert check. Claude runs the skill and hands back morning_alerts.xlsx,
which opens in Excel. The Excel walkthrough follows food-bank-alerts/HANDOFF.md (claude/p3-alert-engine branch):
  - Example 1, tab 1 Key into Primarius, row SO900431: P-040's oats cancel written on the wrong order
  - Example 2, tab 2 Contact today, row P-009: "freezer is full", but 38 frozen cases still ship
  - then the point the two make together: a clear instruction becomes a line edit,
    a note that only conflicts with the order becomes a question to the pantry.

Every cell shown in the Excel window is read from morning_alerts.xlsx, a copy of
food-bank-alerts/sample_output/morning_alerts.xlsx on the claude/p3-alert-engine branch.

Setup:  pip install pillow imageio imageio-ffmpeg openpyxl
Run:    python make_video.py            -> writes order-check-demo.mp4
        python make_video.py --stills   -> writes a few preview PNGs
"""
import os
import re
import sys

import imageio.v2 as imageio
import numpy as np
import openpyxl
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "morning_alerts.xlsx")
OUT = os.path.join(HERE, "order-check-demo.mp4")

SKILL = "food-bank-alerts"
# The four exports alerts.py requires (it matches *orders.csv, *order_lines*.csv,
# *available_food*.csv, *inventory*.csv). These are the sample file names in ../data.
FILES = ["p3_orders.csv", "p3_order_lines.csv", "p3_available_food_list.csv", "p1_inventory_on_hand.csv"]
PROMPT = "Run the morning alert check."
W, H, FPS = 1280, 720, 30

FONTS = "C:/Windows/Fonts/"


def font(name, size):
    try:
        return ImageFont.truetype(FONTS + name, size)
    except OSError:
        return ImageFont.load_default()


UI = font("segoeui.ttf", 15)
UI_S = font("segoeui.ttf", 13)
UI_B = font("seguisb.ttf", 15)
UI_H = font("seguisb.ttf", 19)
UI_BIG = font("seguisb.ttf", 40)
UI_MED = font("segoeui.ttf", 22)
SERIF = font("georgia.ttf", 26)
SPARK = font("seguisym.ttf", 20)
CELL = font("calibri.ttf", 14)
CELL_B = font("calibrib.ttf", 14)

BG_TOP, BG_BOT = (28, 32, 48), (52, 40, 66)
ORANGE, GREEN = (217, 119, 87), (110, 190, 130)
INK, MUTED, LINE = (41, 38, 34), (125, 119, 108), (222, 218, 207)
CREAM, SIDEBAR, BUBBLE = (250, 249, 245), (240, 238, 231), (236, 232, 221)
XL_GREEN = (33, 115, 70)


# ---------------------------------------------------------------- the real output file
def hex_fill(c):
    if c.fill is None or c.fill.fill_type is None:
        return None
    rgb = c.fill.fgColor.rgb
    if not isinstance(rgb, str) or len(rgb) < 6:
        return None
    return tuple(int(rgb[-6:][i:i + 2], 16) for i in (0, 2, 4))


def load_sheets():
    wb = openpyxl.load_workbook(XLSX)
    sheets = []
    for ws in wb:
        widths = [ws.column_dimensions[c].width or 10 for c in "ABCD"]
        rows = []
        for r in ws.iter_rows(min_row=1, max_col=4):
            rows.append([(c.value or "", hex_fill(c), bool(c.font and c.font.bold)) for c in r])
        sheets.append(dict(name=ws.title, widths=widths, rows=rows))
    return sheets


SHEETS = load_sheets()
KEY, CONTACT = SHEETS[0], SHEETS[1]


def find_row(sheet, col, text):
    for i, r in enumerate(sheet["rows"]):
        if text in str(r[col][0]):
            return i
    raise ValueError(text)


ROW_OATS = find_row(KEY, 3, "the wrong order")       # P-040's oats cancel
ROW_FREEZER = find_row(CONTACT, 0, "P-009")

YELLOW = (255, 244, 214)
n_key = len(KEY["rows"]) - 2
n_amount = sum(1 for r in KEY["rows"][2:] if r[0][1] == YELLOW)
n_contact = len(CONTACT["rows"]) - 2
n_freezer = sum(1 for r in CONTACT["rows"][2:] if "freezer" in str(r[2][0]).lower())
frozen_p009 = re.search(r"(\d+) frozen", CONTACT["rows"][ROW_FREEZER][2][0]).group(1)
# The email subject lists all of P-009's orders; the note was written on one of them.
other_orders_p009 = len(re.findall(r"SO\d+", CONTACT["rows"][ROW_FREEZER][3][0].split("\n")[0])) - 1
oats_order = KEY["rows"][ROW_OATS][0][0]
oats_wrong = re.search(r"written on (SO\d+)", KEY["rows"][ROW_OATS][2][0]).group(1)

# From the sample run summary (food-bank-alerts/sample_output/stock.json and README).
OPEN_ORDERS, PANTRIES_CHECKED, ITEMS_SHORT, COMMENTS = 153, 47, 8, 40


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


def wrap(text, fnt, width, d):
    out = []
    for para in str(text).split("\n"):
        line = ""
        for word in para.split(" "):
            test = (line + " " + word).strip()
            if d.textlength(test, font=fnt) <= width or not line:
                line = test
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def xlsx_icon(d, x, y, alpha=255, label="XLSX"):
    w, h = 54, 66
    d.rounded_rectangle((x, y, x + w, y + h), 6, fill=(255, 255, 255, alpha))
    d.polygon([(x + w - 16, y), (x + w, y + 16), (x + w - 16, y + 16)], fill=(210, 210, 215, alpha))
    d.rounded_rectangle((x + 6, y + h - 28, x + w - 6, y + h - 8), 3, fill=XL_GREEN + (alpha,))
    d.text((x + w / 2, y + h - 18), label, font=UI_S, fill=(255, 255, 255, alpha), anchor="mm")
    for i in range(3):
        d.line((x + 8, y + 12 + i * 8, x + w - 20, y + 12 + i * 8), fill=XL_GREEN + (alpha,), width=2)


def cursor(d, x, y):
    pts = [(x, y), (x, y + 20), (x + 5, y + 15), (x + 9, y + 24), (x + 12, y + 23), (x + 8, y + 14), (x + 15, y + 14)]
    d.polygon(pts, fill=(255, 255, 255), outline=(0, 0, 0))


def spark(d, x, y, col=ORANGE):
    d.text((x, y), "✻", font=SPARK, fill=col)


# ---------------------------------------------------------------- timeline
APP = (40, 36, 940, 684)
FOLDER = (968, 36, 1244, 330)
ICONS = [(1000, 80), (1120, 80), (1000, 196), (1120, 196)]
ICON_LABELS = ["p3_orders\n.csv", "p3_order_\nlines.csv", "p3_available_\nfood_list.csv", "p1_inventory_\non_hand.csv"]
SIDE_W = 200
INPUT = (APP[0] + SIDE_W + 40, APP[3] - 132, APP[2] - 40, APP[3] - 22)
DROP = (520, 600)

T_PICK1, T_PICK4 = 1.0, 1.9       # click the first file, shift-click the last
T_DRAG = (2.3, 3.8)               # drag all four into the message box
T_TYPE = (4.2, 5.6)
T_ENTER = 6.0

STEPS = [  # (seconds after send, title, detail)
    (0.3, f"Using skill: {SKILL}", "Morning alert check for the Programs Facilitator"),
    (0.8, "Stock check", f"{OPEN_ORDERS} open orders · {ITEMS_SHORT} items likely short · as of Dec 11, 6:30 AM"),
    (1.4, "Reading the comment boxes", f"{COMMENTS} requests, English and Spanish"),
    (2.2, "Checking each pantry's orders for the week", f"{PANTRIES_CHECKED} pantries due Mon Dec 14 – Tue Dec 15"),
    (2.9, "Drafting emails", f"{n_contact} pantries the truck would surprise"),
    (3.4, "Building morning_alerts.xlsx", "Tab 1 Key into Primarius · Tab 2 Contact today"),
]
T_RESULTS, T_FILE, T_DONE = 4.2, 4.9, 5.3
T_CLICK_FILE = T_ENTER + 6.7
T_XL = T_CLICK_FILE + 0.3                 # Excel opens
T_OATS = T_XL + 1.2                       # highlight oats row
T_TAB2 = T_XL + 7.4                       # click sheet tab 2
T_FRZ = T_TAB2 + 0.8                      # highlight P-009 freezer row
T_POINT = T_TAB2 + 8.0                    # the point the two examples make together
T_END = T_POINT + 4.6
DURATION = T_END + 4.0

LAYOUT = {}  # filled while drawing: where things landed, so the cursor can find them


# ---------------------------------------------------------------- Claude desktop
def file_card(d, x, y, name, sub="CSV", w=142, badge="CSV"):
    d.rounded_rectangle((x, y, x + w, y + 52), 8, fill=(255, 255, 255), outline=LINE)
    d.rounded_rectangle((x + 8, y + 8, x + 44, y + 44), 6, fill=XL_GREEN)
    d.text((x + 26, y + 26), badge, font=UI_S, fill=(255, 255, 255), anchor="mm")
    short = name
    while d.textlength(short, font=UI_S) > w - 62:
        short = short[:-2].rstrip("…") + "…"
    d.text((x + 54, y + 8), short, font=UI_S, fill=INK)
    d.text((x + 54, y + 27), sub, font=UI_S, fill=MUTED)


def draw_app(img, t):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = APP
    shadow(img, APP)
    d.rounded_rectangle(APP, 12, fill=CREAM)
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
    recents = (["Morning alert check"] if t >= T_ENTER else []) + \
        ["Thursday alert check", "Wednesday alert check", "Weekly pantry note"]
    for i, r in enumerate(recents):
        ry = y0 + 162 + i * 30
        if i == 0 and t >= T_ENTER:
            d.rounded_rectangle((x0 + 10, ry - 4, x0 + SIDE_W - 10, ry + 22), 6, fill=(229, 226, 216))
        d.text((x0 + 18, ry), r, font=UI_S, fill=INK)
    d.ellipse((x0 + 16, y1 - 46, x0 + 44, y1 - 18), fill=(120, 110, 160))
    d.text((x0 + 30, y1 - 32), "PF", font=UI_S, fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 54, y1 - 41), "Programs Facilitator", font=UI_S, fill=INK)

    mx0, mx1 = x0 + SIDE_W, x1
    mid = (mx0 + mx1) / 2
    d.text((mid, y0 + 20), "Morning alert check" if t >= T_ENTER else "New chat", font=UI_S, fill=MUTED, anchor="mm")

    attached = FILES if t >= T_DRAG[1] else []
    typed = ""
    if t >= T_TYPE[0]:
        typed = PROMPT[:int(len(PROMPT) * min(1, (t - T_TYPE[0]) / (T_TYPE[1] - T_TYPE[0])))]

    cx0, cx1 = mx0 + 40, mx1 - 40
    if t < T_ENTER:
        spark(d, mid - 140, 210)
        d.text((mid - 110, 206), "Good morning", font=SERIF, fill=INK)
        d.text((mid, 256), f"Skill ready: {SKILL}", font=UI_S, fill=MUTED, anchor="mm")
    else:
        te = t - T_ENTER
        y = y0 + 48
        fx = cx1 - 4 * 142 - 3 * 8
        for i, f in enumerate(attached):
            file_card(d, fx + i * 150, y, f)
        y += 62
        bw = d.textlength(PROMPT, font=UI) + 32
        d.rounded_rectangle((cx1 - bw, y, cx1, y + 42), 14, fill=BUBBLE)
        d.text((cx1 - bw + 16, y + 10), PROMPT, font=UI, fill=INK)
        y += 60
        spark(d, cx0, y - 2, ORANGE if te > T_DONE or int(te * 3) % 2 == 0 else (240, 170, 140))
        y += 4
        shown = [s for s in STEPS if te >= s[0]]
        if te >= T_RESULTS:
            d.rounded_rectangle((cx0 + 30, y, cx0 + 330, y + 34), 10, fill=(244, 242, 236), outline=LINE)
            d.ellipse((cx0 + 44, y + 12, cx0 + 54, y + 22), fill=GREEN)
            d.text((cx0 + 64, y + 7), f"Ran {SKILL} · {len(STEPS)} steps  ›", font=UI_B, fill=INK)
            y += 48
        elif shown:
            bh = 14 + 40 * len(shown)
            d.rounded_rectangle((cx0 + 30, y, cx1, y + bh), 10, fill=(244, 242, 236), outline=LINE)
            sy = y + 8
            for k, (at, ttl, det) in enumerate(shown):
                nxt = STEPS[k + 1][0] if k + 1 < len(STEPS) else T_RESULTS
                d.ellipse((cx0 + 44, sy + 6, cx0 + 54, sy + 16), fill=ORANGE if te < nxt else GREEN)
                d.text((cx0 + 64, sy), ttl, font=UI_B, fill=INK)
                d.text((cx0 + 64, sy + 19), det, font=UI_S, fill=MUTED)
                sy += 40
            y += bh + 14
        if te >= T_RESULTS:
            res = [
                f"• {n_key} orders have lines to key in: {n_key - n_amount} ready, {n_amount} need an amount",
                f"• {PANTRIES_CHECKED} pantries checked, {n_contact} need you today",
                "• Nothing has been sent. Every email waits for your approval.",
            ]
            for k, r in enumerate(res):
                if te >= T_RESULTS + 0.15 * k:
                    d.text((cx0 + 30, y), r, font=UI, fill=INK)
                    y += 24
            y += 12
        if te >= T_FILE:
            file_card(d, cx0 + 30, y, "morning_alerts.xlsx", "Spreadsheet · 2 tabs · click to open", w=300,
                      badge="XLS")
            LAYOUT["file_card"] = (cx0 + 180, y + 30)

    ix0, iy0, ix1, iy1 = INPUT
    shadow(img, INPUT, alpha=40, spread=9)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(INPUT, 16, fill=(255, 255, 255), outline=LINE)
    ty = iy0 + 16
    if t < T_ENTER and attached:
        for i, f in enumerate(attached):
            file_card(d, ix0 + 14 + i * 150, iy0 + 10, f)
        ty = iy0 + 70
    if t < T_ENTER and (typed or attached):
        d.text((ix0 + 18, ty), typed, font=UI, fill=INK)
        if int(t * 2.2) % 2 == 0 or (T_TYPE[0] <= t < T_TYPE[1]):
            cx = ix0 + 19 + d.textlength(typed, font=UI)
            d.line((cx, ty + 2, cx, ty + 20), fill=INK, width=2)
    else:
        d.text((ix0 + 18, ty), "How can I help you today?" if t < T_ENTER else "Reply to Claude…",
               font=UI, fill=(165, 160, 150))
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
    picked = 4 if t >= T_PICK4 else 1 if t >= T_PICK1 else 0
    for k, ((ix, iy), name) in enumerate(zip(ICONS, ICON_LABELS)):
        if k < picked and t < T_DRAG[1]:
            d.rounded_rectangle((ix - 14, iy - 6, ix + 68, iy + 108), 6, fill=(204, 222, 248))
        xlsx_icon(d, ix, iy, alpha=90 if t >= T_DRAG[0] else 255, label="CSV")
        d.multiline_text((ix + 27, iy + 72), name, font=UI_S, fill=(50, 50, 60), anchor="ma", align="center")


# ---------------------------------------------------------------- Excel
XL = (24, 16, 1256, 672)
XL_TOP = XL[1] + 30 + 30 + 46 + 28        # title, ribbon tabs, ribbon, formula bar
COL_HDR = 20
ROW_HDR = 38
HEADER_FILL = (47, 93, 80)


def sheet_geometry(sheet, d):
    gx0 = XL[0] + ROW_HDR
    gw = XL[2] - gx0 - 14
    scale = gw / sum(sheet["widths"])
    xs = [gx0]
    for w in sheet["widths"]:
        xs.append(xs[-1] + w * scale)
    heights = []
    for i, row in enumerate(sheet["rows"]):
        if i == 0:
            heights.append(26)
            continue
        n = 1
        for k, (val, fill, bold) in enumerate(row):
            text = "\n".join(l for l in str(val).split("\n") if l.strip())
            n = max(n, len(wrap(text, CELL, xs[k + 1] - xs[k] - 10, d)))
        heights.append(8 + 17 * n)
    return xs, heights


def draw_excel(img, t, slide):
    sheet = KEY if t < T_TAB2 else CONTACT
    oy = int((1 - slide) * (H + 40))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow(layer, XL, alpha=150)
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = XL
    d.rounded_rectangle(XL, 10, fill=(255, 255, 255))
    d.rounded_rectangle((x0, y0, x1, y0 + 30), 10, fill=XL_GREEN)
    d.rectangle((x0, y0 + 20, x1, y0 + 30), fill=XL_GREEN)
    d.text((x0 + 14, y0 + 6), "Excel", font=UI_B, fill=(255, 255, 255))
    d.text(((x0 + x1) / 2, y0 + 15), "morning_alerts.xlsx  ·  Saved to Downloads", font=UI_S,
           fill=(235, 245, 238), anchor="mm")
    ry = y0 + 30
    d.rectangle((x0, ry, x1, ry + 30), fill=(243, 243, 243))
    tx = x0 + 14
    for i, tab in enumerate(["File", "Home", "Insert", "Page Layout", "Formulas", "Data", "Review", "View"]):
        d.text((tx, ry + 7), tab, font=UI_S, fill=XL_GREEN if i == 1 else (70, 70, 70))
        tw = d.textlength(tab, font=UI_S)
        if i == 1:
            d.line((tx, ry + 27, tx + tw, ry + 27), fill=XL_GREEN, width=3)
        tx += tw + 22
    ry += 30
    d.rectangle((x0, ry, x1, ry + 46), fill=(250, 250, 250))
    d.line((x0, ry + 46, x1, ry + 46), fill=(220, 220, 220))
    bx = x0 + 14
    for label in ["Paste", "Calibri   14", "B   I   U", "Wrap Text", "Merge", "Filter", "Sort", "Find"]:
        bw = d.textlength(label, font=UI_S) + 20
        d.rounded_rectangle((bx, ry + 10, bx + bw, ry + 36), 4, fill=(238, 238, 238))
        d.text((bx + 10, ry + 14), label, font=UI_S, fill=(80, 80, 80))
        bx += bw + 10
    ry += 46
    sel = None
    if sheet is KEY and t >= T_OATS:
        sel = ("D", ROW_OATS)
    if sheet is CONTACT and t >= T_FRZ:
        sel = ("C", ROW_FREEZER)
    name = f"{sel[0]}{sel[1] + 1}" if sel else "A1"
    val = sheet["rows"][sel[1]]["ABCD".index(sel[0])][0] if sel else sheet["rows"][0][0][0]
    d.line((x0, ry + 28, x1, ry + 28), fill=(215, 215, 215))
    d.rectangle((x0 + 8, ry + 4, x0 + 78, ry + 24), outline=(200, 200, 200))
    d.text((x0 + 14, ry + 6), name, font=CELL, fill=(40, 40, 40))
    d.text((x0 + 92, ry + 5), "fx", font=font("seguisb.ttf", 13), fill=(120, 120, 120))
    fv = str(val).split("\n")[0]
    while d.textlength(fv, font=CELL) > x1 - x0 - 140:
        fv = fv[:-2]
    d.text((x0 + 120, ry + 6), fv, font=CELL, fill=(40, 40, 40))

    xs, heights = sheet_geometry(sheet, d)
    gy0 = XL_TOP
    bottom = y1 - 30
    d.rectangle((x0, gy0, x1, gy0 + COL_HDR), fill=(240, 240, 240))
    for k, letter in enumerate("ABCD"):
        d.text(((xs[k] + xs[k + 1]) / 2, gy0 + 10), letter, font=CELL, fill=(90, 90, 90), anchor="mm")
    y = gy0 + COL_HDR
    row_boxes = {}
    for i, row in enumerate(sheet["rows"]):
        h = heights[i]
        if y >= bottom:
            break
        d.rectangle((x0, y, xs[0], y + h), fill=(240, 240, 240))
        d.text(((x0 + xs[0]) / 2, y + 4), str(i + 1), font=CELL, fill=(90, 90, 90), anchor="ma")
        for k, (val, fill, bold) in enumerate(row):
            if i == 0 and k > 0:
                continue
            cw = (xs[4] if i == 0 else xs[k + 1]) - xs[k]
            if fill:
                d.rectangle((xs[k], y, xs[k + 1], min(y + h, bottom)), fill=fill)
            col = (255, 255, 255) if fill == HEADER_FILL else (30, 30, 30)
            text = "\n".join(l for l in str(val).split("\n") if l.strip())
            lines = [text] if i == 0 else wrap(text, CELL_B if bold else CELL, cw - 10, d)
            for n, ln in enumerate(lines):
                if y + 4 + n * 17 + 16 < bottom:
                    d.text((xs[k] + 5, y + 4 + n * 17), ln, font=CELL_B if bold else CELL, fill=col)
        d.line((x0, y + h, xs[4], y + h), fill=(218, 218, 218))
        row_boxes[i] = (xs[0], y, xs[4], min(y + h, bottom))
        y += h
    for k in range(1, 5):
        d.line((xs[k], gy0, xs[k], bottom), fill=(218, 218, 218))
    d.rectangle((x0, bottom, x1, y1), fill=(243, 243, 243))
    d.line((x0, bottom, x1, bottom), fill=(210, 210, 210))
    tx = x0 + 50
    for s in SHEETS:
        tw = d.textlength(s["name"], font=UI_B) + 28
        active = s is sheet
        if active:
            d.rectangle((tx, bottom, tx + tw, y1 - 4), fill=(255, 255, 255))
            d.line((tx + 6, y1 - 6, tx + tw - 6, y1 - 6), fill=XL_GREEN, width=3)
        d.text((tx + 14, bottom + 6), s["name"], font=UI_B if active else UI_S,
               fill=XL_GREEN if active else (80, 80, 80))
        LAYOUT["tab_" + s["name"]] = (tx + tw / 2, bottom + 15 + oy)
        tx += tw + 4
    d.text((x1 - 16, bottom + 7), "Ready", font=UI_S, fill=(110, 110, 110), anchor="ra")

    hl = None
    if sheet is KEY and t >= T_OATS:
        hl = (ROW_OATS, t - T_OATS,
              f"P-040 wrote \"cancel oats\" on {oats_wrong}, but its oats are on {oats_order}.",
              "Read one order at a time, nothing gets cancelled and 3 cases ship anyway.",
              f"A clear instruction, so it becomes a line edit on {oats_order} for the warehouse.")
    if sheet is CONTACT and t >= T_FRZ:
        hl = (ROW_FREEZER, t - T_FRZ,
              f"P-009 wrote \"freezer is full\", but its other {other_orders_p009} orders carry "
              f"{frozen_p009} frozen cases.",
              "That's a fact, not an instruction, and removing food can't be undone.",
              "So it becomes an email for the Facilitator to approve, not a removal.")
    if hl and hl[0] in row_boxes:
        i, age, l1, l2, l3 = hl
        bx0, by0, bx1, by1 = row_boxes[i]
        pad = int(lerp(10, 2, ease(age / 0.35)))
        d.rectangle((bx0 - pad, by0 - pad, bx1 + pad, by1 + pad), outline=ORANGE, width=3)
        if age > 0.3:
            a = int(255 * ease((age - 0.3) / 0.3))
            cw_ = max(d.textlength(l1, font=UI_B), d.textlength(l2, font=UI), d.textlength(l3, font=UI)) + 36
            cx_ = xs[1] + 20
            ch = 84
            below = by1 + ch + 16 < bottom
            cy_ = by1 + 14 if below else by0 - ch - 14
            fill = (32, 30, 28, int(a * 0.95))
            d.rounded_rectangle((cx_, cy_, cx_ + cw_, cy_ + ch), 10, fill=fill)
            if below:
                d.polygon([(cx_ + 40, cy_ - 9), (cx_ + 30, cy_), (cx_ + 50, cy_)], fill=fill)
            else:
                d.polygon([(cx_ + 40, cy_ + ch + 9), (cx_ + 30, cy_ + ch), (cx_ + 50, cy_ + ch)], fill=fill)
            d.text((cx_ + 18, cy_ + 10), l1, font=UI_B, fill=(255, 255, 255, a))
            d.text((cx_ + 18, cy_ + 34), l2, font=UI, fill=(215, 210, 205, a))
            d.text((cx_ + 18, cy_ + 56), l3, font=UI, fill=(240, 186, 160, a))

    if oy:
        layer = layer.transform(layer.size, Image.AFFINE, (1, 0, 0, 0, 1, -oy))
    img.alpha_composite(layer)


# ---------------------------------------------------------------- cursor, captions, end card
def cursor_state(t):
    """Return the cursor position (or None) and which file is being dragged."""
    if t >= T_POINT:
        return None, None
    rest = (1180, 420)
    first, last = (ICONS[0][0] + 27, ICONS[0][1] + 33), (ICONS[3][0] + 27, ICONS[3][1] + 33)
    card = LAYOUT.get("file_card", (500, 470))
    tab2 = LAYOUT.get("tab_2. Contact today", (400, 675))
    keys = [
        (0.0, rest), (T_PICK1 - 0.6, rest), (T_PICK1, first), (T_PICK4 - 0.5, first), (T_PICK4, last),
        (T_DRAG[0], last), (T_DRAG[1], DROP), (T_CLICK_FILE - 0.9, DROP), (T_CLICK_FILE, card),
        (T_XL + 0.6, card), (T_OATS + 0.6, (900, 300)), (T_TAB2 - 1.0, (900, 300)), (T_TAB2, tab2),
        (T_TAB2 + 0.4, tab2), (T_FRZ + 0.6, (1000, 250)), (T_POINT, (1000, 250)),
    ]
    held = T_DRAG[0] <= t < T_DRAG[1]
    for (ta, pa), (tb, pb) in zip(keys, keys[1:]):
        if ta <= t < tb:
            k = ease((t - ta) / (tb - ta))
            return (lerp(pa[0], pb[0], k), lerp(pa[1], pb[1], k)), held
    return keys[-1][1], held


def click_ring(img, t, at, pos):
    if pos and 0 <= t - at < 0.4:
        k = (t - at) / 0.4
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        r = 6 + 18 * k
        d.ellipse((pos[0] - r, pos[1] - r, pos[0] + r, pos[1] + r), outline=ORANGE + (int(255 * (1 - k)),), width=3)
        img.alpha_composite(layer)


def draw_caption(img, t):
    caps = [
        (0.0, T_DRAG[1] + 0.2, "Drop in this morning's four Primarius exports"),
        (T_TYPE[0], T_ENTER, "Ask Claude for the morning alert check"),
        (T_ENTER, T_XL, "The skill checks every order, comment box and pantry"),
        (T_XL, T_TAB2, "Example 1 (tab 1, Key into Primarius): a cancel written on the wrong order"),
        (T_TAB2, T_POINT, "Example 2 (tab 2, Contact today): \"freezer is full\", but frozen food is coming"),
    ]
    for a, b, text in caps:
        if a <= t < b:
            k = min(ease((t - a) / 0.3), ease((b - t) / 0.3))
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            tw = d.textlength(text, font=UI_H)
            cx, cy = W / 2, H - 6
            d.rounded_rectangle((cx - tw / 2 - 18, cy - 34, cx + tw / 2 + 18, cy - 2), 16, fill=(0, 0, 0, int(190 * k)))
            d.text((cx, cy - 18), text, font=UI_H, fill=(255, 255, 255, int(255 * k)), anchor="mm")
            img.alpha_composite(layer)


def draw_point(img, t):
    k = ease((t - T_POINT) / 0.5)
    layer = Image.new("RGBA", img.size, (0, 0, 0, int(120 * k)))
    d = ImageDraw.Draw(layer)
    a = int(255 * k)
    box = (190, 230, 1090, 470)
    d.rounded_rectangle(box, 16, fill=(32, 30, 28, int(245 * k)))
    d.text((W / 2, 272), "What the two examples show", font=UI_B, fill=(170, 165, 158, a), anchor="mm")
    rows = [("Oats", "A clear instruction", "becomes a line edit", "for the warehouse"),
            ("Freezer", "A note that conflicts with the order", "becomes a question", "for the Facilitator")]
    for i, (tag, what, becomes, who) in enumerate(rows):
        y = 318 + i * 62
        if t >= T_POINT + 0.4 + i * 0.6:
            d.rounded_rectangle((230, y - 16, 330, y + 16), 16, fill=ORANGE + (a,))
            d.text((280, y), tag, font=UI_B, fill=(255, 255, 255, a), anchor="mm")
            d.text((350, y), what, font=UI_H, fill=(255, 255, 255, a), anchor="lm")
            d.text((350 + d.textlength(what + "  ", font=UI_H), y), becomes + " " + who, font=UI_H,
                   fill=(240, 186, 160, a), anchor="lm")
    if t >= T_POINT + 1.8:
        d.text((W / 2, 440), "That's Claude using judgment, not just reading text.", font=UI,
               fill=(200, 196, 190, a), anchor="mm")
    img.alpha_composite(layer)


def draw_end(img, t):
    k = ease((t - T_END) / 0.6)
    layer = Image.new("RGBA", img.size, (18, 18, 28, int(255 * k)))
    d = ImageDraw.Draw(layer)
    a = int(255 * k)
    d.text((W / 2, 240), "Morning alert check", font=UI_BIG, fill=ORANGE + (a,), anchor="mm")
    d.text((W / 2, 300), "Exports in. One Excel file out, before the warehouse processes orders.", font=UI_MED,
           fill=(240, 240, 245, a), anchor="mm")
    lines = [
        f"{PANTRIES_CHECKED} pantries checked  ·  {n_contact} need you today  ·  "
        f"{n_key - n_amount} of {n_key} orders ready to key in",
        "Matched staff's hand-keyed lines on 62 of 62 items and 35 of 35 case counts",
        "Python does every number  ·  Nothing is sent or changed in Primarius without a person",
    ]
    for i, ln in enumerate(lines):
        d.text((W / 2, 360 + i * 32), ln, font=UI, fill=(170, 170, 185, a), anchor="mm")
    d.text((W / 2, 510), f"/{SKILL}  ·  mock-up built from the food bank's sample data", font=UI_S,
           fill=(120, 120, 135, a), anchor="mm")
    img.alpha_composite(layer)


def frame(t):
    img = BACKGROUND.copy().convert("RGBA")
    draw_folder(img, t)
    draw_app(img, t)
    if t >= T_XL:
        draw_excel(img, t, ease((t - T_XL) / 0.6))
    d = ImageDraw.Draw(img)
    pos, held = cursor_state(t)
    if held:
        for k in (3, 2, 1, 0):
            xlsx_icon(d, pos[0] - 27 + 4 * k, pos[1] - 33 - 4 * k, alpha=230, label="CSV")
        d.ellipse((pos[0] + 30, pos[1] - 52, pos[0] + 52, pos[1] - 30), fill=(220, 60, 50))
        d.text((pos[0] + 41, pos[1] - 41), "4", font=UI_B, fill=(255, 255, 255), anchor="mm")
        name = "4 files"
        tw = d.textlength(name, font=UI_S)
        d.rounded_rectangle((pos[0] + 22, pos[1] + 18, pos[0] + 34 + tw, pos[1] + 40), 5, fill=(201, 100, 66))
        d.text((pos[0] + 28, pos[1] + 21), name, font=UI_S, fill=(255, 255, 255))
        ix0, iy0, ix1, iy1 = INPUT
        d.rounded_rectangle((ix0 - 4, iy0 - 4, ix1 + 4, iy1 + 4), 18, outline=ORANGE, width=2)
    click_ring(img, t, T_PICK1, pos)
    click_ring(img, t, T_PICK4, pos)
    click_ring(img, t, T_CLICK_FILE, pos)
    click_ring(img, t, T_TAB2, pos)
    if pos:
        cursor(ImageDraw.Draw(img), *pos)
    if T_POINT <= t:
        draw_point(img, t)
    draw_caption(img, t)
    if t >= T_END:
        draw_end(img, t)
    return img.convert("RGB")


def main():
    total = int(DURATION * FPS)
    w = imageio.get_writer(OUT, fps=FPS, codec="libx264", quality=8, macro_block_size=8)
    for i in range(total):
        w.append_data(np.asarray(frame(i / FPS)))
    w.close()
    print(f"Wrote {OUT} ({DURATION:.1f}s)")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--stills":
        for s in (2.0, 3.0, 5.0, T_ENTER + 2.5, T_CLICK_FILE - 0.2, T_XL + 2.5, T_FRZ + 2.0, T_POINT + 2.5, T_END + 1.5):
            frame(s).save(os.path.join(HERE, f"still_{s:05.1f}.png"))
    else:
        main()
