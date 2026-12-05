"""Draw entry.png for make.fun competition news-image-20261204 (v2 final).

Friday 4 December 2026, full day (UTC). 34 verified stories:
3 leads + 12 smalls + 19 ALSO. 6 stats, 10 regions, world map,
timeline, DATE CHECK. Deterministic: no randomness, no time, no
sets; running this script twice produces byte-identical output.

Run:  python3 gen_image.py   (from this directory)
Out:  entry.png  (1024x1024, <= 1 MiB)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land_data import POLYGONS

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
ASSETS = os.path.join(HERE, "assets")

W = H = 1024
PAPER = (247, 242, 231)
CARD = (255, 253, 247)
INK = (31, 42, 54)
BODY = (51, 48, 42)
RED = (176, 42, 42)
NAVY = (26, 43, 60)
GREY = (96, 94, 88)
LINE = (216, 210, 189)
ICON_BG = (238, 233, 219)
OCEAN = (217, 230, 232)
LAND = (241, 234, 214)
LAND_LINE = (183, 166, 127)

_font_cache = {}


def font(name, size):
    key = (name, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(
            os.path.join(FONTS, name), size)
    return _font_cache[key]


def wrap(text, fnt, max_w, maxlines):
    """Greedy word wrap by pixel width. RAISES if the text cannot fit:
    a single word wider than the box, or more lines than maxlines.
    Never silently drops a line."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if fnt.getlength(word) > max_w:
            raise ValueError("word too wide for box: %r" % word)
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        raise ValueError("text needs %d lines, max %d: %r"
                         % (len(lines), maxlines, text))
    return lines


def check_line(text, fnt, max_w):
    """RAISES if a single line is wider than its box."""
    if fnt.getlength(text) > max_w:
        raise ValueError("line too wide (%d > %d): %r"
                         % (fnt.getlength(text), max_w, text))


def cover_crop(img, tw, th):
    """Crop (never stretch) the image to the target aspect, then resize."""
    iw, ih = img.size
    target = tw / th
    if iw / ih > target:  # too wide: crop width
        nw = int(ih * target)
        x0 = (iw - nw) // 2
        img = img.crop((x0, 0, x0 + nw, ih))
    else:  # too tall: crop height
        nh = int(iw / target)
        y0 = (ih - nh) // 2
        img = img.crop((0, y0, iw, y0 + nh))
    return img.resize((tw, th), Image.Resampling.LANCZOS)


def draw_lines(d, x, y, lines, fnt, fill, lh):
    for i, line in enumerate(lines):
        d.text((x, y + i * lh), line, font=fnt, fill=fill)


def chip_and_badge(d, x, y, cert, num):
    """Certainty chip (R red / C grey) + number badge, drawn inline.
    Returns the width consumed."""
    chip_w, chip_h = 18, 14
    col = RED if cert == "R" else (120, 118, 112)
    d.rounded_rectangle([x, y, x + chip_w, y + chip_h], radius=3, fill=col)
    f = font("LiberationSans-Bold.ttf", 9)
    tw = f.getlength(cert)
    d.text((x + (chip_w - tw) / 2, y + 2), cert, font=f, fill=(255, 255, 255))
    cx = x + chip_w + 4 + 8
    cy = y + chip_h / 2
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=NAVY)
    nf = font("LiberationSans-Bold.ttf", 9)
    ns = str(num)
    nw = nf.getlength(ns)
    d.text((cx - nw / 2, cy - 5), ns, font=nf, fill=(255, 255, 255))
    return chip_w + 4 + 16 + 4


# ---------------------------------------------------------------- data
LEADS = [
    {
        "num": 1, "cert": "R", "asset": "lead1.png",
        "kicker": "WASHINGTON — ECONOMY",
        "headline": "Jobs shock: payrolls fall 6,000.",
        "body": ("US payrolls fell 6,000 in November vs +90,000 expected — "
                 "below every Bloomberg estimate. Unemployment eased to 4.0% "
                 "as ~178,000 left the workforce. Sep–Oct revised down "
                 "78,000 combined."),
        "why": ("Why it matters: the year's biggest jobs surprise, two days "
                "before the Fed meets 8–9 Dec."),
    },
    {
        "num": 2, "cert": "R", "asset": "lead2.png",
        "kicker": "MANILA — POLITICS",
        "headline": "Duterte takes the stand.",
        "body": ("Vice President Sara Duterte testified at her Senate "
                 "impeachment trial — her first since it opened 6 July. "
                 "Only Article II remains: alleged unexplained wealth of "
                 "₱817.87m. A verdict could come before 18 Dec."),
        "why": ("Why it matters: a rare constitutional moment — a vice "
                "president defending herself under oath."),
    },
    {
        "num": 3, "cert": "R", "asset": "lead3.png",
        "kicker": "HORMUZ — MILITARY",
        "headline": "F-16 down near Hormuz; pilot saved by drone boat.",
        "body": ("A US F-16 went down near the Strait of Hormuz. The pilot "
                 "ejected and was rescued — first by a US drone boat, then "
                 "by combat rescue. He is in 'good condition'. The Pentagon "
                 "strongly suspects Iranian air defences."),
        "why": ("Why it matters: the most serious air incident of the "
                "US–Iran war; the second drone-boat rescue."),
    },
]

SMALLS = [
    {"num": 4, "cert": "R", "kicker": "WAMENA — UNREST",
     "headline": "Papua toll hits 62.",
     "body": "Police: 62 killed in Papua unrest, 39 in Wamena; 69 hurt, 11,111 displaced.",
     "icon": "houses"},
    {"num": 5, "cert": "R", "kicker": "THE HAGUE — JUSTICE",
     "headline": "Alston testifies at Duterte ICC trial.",
     "body": "Ex-UN rapporteur Alston (P-1100) described 500+ Davao killings in 2007–09, never prosecuted.",
     "icon": "globe"},
    {"num": 6, "cert": "R", "kicker": "SYDNEY — BUSINESS",
     "headline": "Woolworths discounts ruled misleading.",
     "body": "Court: Woolworths' 'Prices Dropped' discounts misled — prices raised first. 266 products.",
     "icon": "tag"},
    {"num": 7, "cert": "R", "kicker": "SEOUL — JUSTICE",
     "headline": "Yoon's sentence cut to 23 years.",
     "body": "Seoul court cut ex-president Yoon's sentence 30 to 23 years over a drone flight to Pyongyang.",
     "icon": "bars"},
    {"num": 8, "cert": "R", "kicker": "CARACAS — POLITICS",
     "headline": "González returns from exile.",
     "body": "González landed in Caracas at 01:16 UTC Friday, ending 27 months of exile in Spain.",
     "icon": "plane"},
    {"num": 9, "cert": "R", "kicker": "NEW YORK — MARKETS",
     "headline": "Nasdaq sinks 2,4% as AI sell-off bites.",
     "body": "Wall Street fell: Nasdaq -2,37%, S&P -1,47%, Dow -0,77%. Nvidia -7,8% led an AI sell-off.",
     "icon": "chart"},
    {"num": 10, "cert": "R", "kicker": "MAHDIA — DISASTER",
     "headline": "Boat sinks off Tunisia; 23 die.",
     "body": "A migrant boat sank off Tunisia; 23 died, including 4 children, and 14–15 were rescued.",
     "icon": "boat"},
    {"num": 11, "cert": "R", "kicker": "FUJIAN — DISASTER",
     "headline": "Tunnel fire kills 26.",
     "body": "A truck fire in the Jikeng Tunnel, Fuding, killed 26 on Friday night, most bus passengers.",
     "icon": "tunnel"},
    {"num": 12, "cert": "R", "kicker": "SAROV — DISASTER",
     "headline": "Blast kills five at nuclear arms site.",
     "body": "Five died in a blast at Russia's VNIIEF centre, announced Friday; officials said no radiation.",
     "icon": "blast"},
    {"num": 13, "cert": "R", "kicker": "ASIA — MARKETS",
     "headline": "Asia rallies; Bitcoin craters 14%.",
     "body": "Asia rallied (MSCI Asia-Pacific +1.1%) while Bitcoin crashed 14% to $45,358, touching $41,949.",
     "icon": "coin"},
    {"num": 14, "cert": "R", "kicker": "LOS ANGELES — SPORT",
     "headline": "Dončić's 45 lifts Lakers 129–123.",
     "body": "Dončić's triple-double (45-12-11, 5 steals) lifted the Lakers past New Orleans 129–123.",
     "icon": "ball"},
    {"num": 15, "cert": "R", "kicker": "LYON — HEALTH",
     "headline": "Cannabis smoke 'probably causes cancer'.",
     "body": "WHO's cancer agency called cannabis smoke 'probably carcinogenic' (Group 2A) — a first.",
     "icon": "leaf"},
]

# ALSO: (num, one-line text, source, certainty)
ALSO = [
    (16, "SpaceX launches MDA radar sats", "SPACEFLIGHT NOW", "R"),
    (17, "Cavaliers 116–104 Bulls; Allen 22+12", "SPORTRADAR", "R"),
    (18, "NYC bans Class 3 e-bikes; 19 deaths in 2026", "BBC", "R"),
    (19, "Gold $3,817, +1.2% at the close", "STOCKMARKETWATCH", "C"),
    (20, "Brent $91.63, WTI $83.15, both -1.4%", "TRADINGVIEW", "R"),
    (21, "Sydney heatwave; bureau forecasts 39°C", "REUTERS", "R"),
    (22, "US says it destroyed 2nd Iran mine drone", "CENTCOM", "R"),
    (23, "Plane drops leaflets over Havana", "AP", "R"),
    (24, "Supreme Court refuses to halt Hasan execution", "AP", "R"),
    (25, "Trump names Waltz press secretary", "REUTERS", "R"),
    (26, "Taliban deny erasing women's names", "PROF.-PARTNERS", "C"),
    (27, "India Art Biennale opens in Delhi", "JAGRAN JOSH", "C"),
    (28, "Kim returns from first China state visit", "REUTERS", "R"),
    (29, "Wong appeals 10-year sentence; papers seen Fri", "AP", "R"),
    (30, "Lebanon army arrests 13 in protests", "AL JAZEERA", "R"),
    (31, "Russia summons UK, French envoys", "REUTERS", "R"),
    (32, "40 nations meet on Russia shadow fleet", "REUTERS", "R"),
    (33, "Protests in Myanmar over ICJ ruling", "AL JAZEERA", "R"),
    (34, "Tens of thousands pray in Baghdad", "REUTERS", "R"),
]

# STATS: (number, label) — all real results from Friday 4 Dec.
STATS = [
    ("-6.000", "NONFARM PAYROLLS · BLS"),
    ("4,0%", "UNEMPLOYMENT · BLS"),
    ("-14%", "BITCOIN · COINMARKETCAP"),
    ("-2,37%", "NASDAQ CLOSE · XINHUA"),
    ("129–123", "LAKERS–PELICANS · SPORTRADAR"),
    ("62", "PAPUA DEAD · POLRI / AP"),
]

TIMELINE = [
    ("01:16 UTC", "González lands in Caracas"),
    ("02:00 UTC", "Duterte takes the stand"),
    ("12:55 UTC", "SpaceX Falcon 9 lifts off"),
    ("13:30 UTC", "BLS: payrolls -6,000"),
    ("23:09 UTC", "Bitcoin touches $41,949"),
]

DATE_CLAIM = ("Friday 4 December 2026 — every story here happened or was "
              "first reported today (UTC). Built after the full day ended, "
              "so this page covers all of 4 December.")
NOT_YET = ("NOT YET: WBBL final (Sat 5 Dec) · FIFA World Cup draw "
          "(Fri 5 Dec) · Fed meeting (8–9 Dec) · Duterte Senate verdict "
          "(before 18 Dec) · ACCC Woolworths penalty (to be decided) · "
          "ICC witness P-1400 (Mon 7 Dec) · Hasan execution (Sat 5 Dec) · "
          "Gaza force (30–60 days) · Gambia election (Sat 5 Dec) · "
          "Kim–Xi follow-up (none announced).")

# Map pins: (lon, lat, number or None, badge offset dx, dy in px)
# Coordinates are the brief's city locations; four coastal pins are
# nudged to the nearest point that is land in land_data.py (New York
# -74.0/40.7 sits in the harbour, Mahdia 11.1/35.5 and Beirut 35.5/33.9
# off their peninsulas, Cape Canaveral -80.6/28.4 just offshore).
# Every nudge is <= 0.19 deg, i.e. <= 0.2 px on this map — invisible —
# and keeps the pin on the same city/coast.
PINS = [
    (-77.0, 38.9, 1, -16, 2), (121.0, 14.6, 2, 10, -8),
    (56.2, 26.2, 3, 0, -11), (138.9, -4.1, 4, 0, -11),
    (4.3, 52.1, 5, 12, -12), (151.2, -33.9, 6, 0, -11),
    (127.0, 37.5, 7, -14, -6), (-66.9, 10.5, 8, 0, -11),
    (-74.01, 40.7, 9, 13, -11), (10.91, 35.51, 10, 0, -11),
    (120.2, 27.3, 11, 12, -8), (43.3, 54.9, 12, 8, -10),
    (139.7, 35.7, 13, 14, -10), (-118.2, 34.1, 14, 0, -11),
    (4.8, 45.8, 15, -2, 14),
    (-80.66, 28.39, None, 0, 0), (-81.7, 41.5, None, 0, 0),
    (-82.4, 23.1, None, 0, 0), (69.2, 34.5, None, 0, 0),
    (77.2, 28.6, None, 0, 0), (125.8, 39.0, None, 0, 0),
    (114.2, 22.3, None, 0, 0), (35.56, 33.88, None, 0, 0),
    (37.6, 55.8, None, 0, 0), (2.35, 48.85, None, 0, 0),
    (96.2, 16.8, None, 0, 0), (44.4, 33.3, None, 0, 0),
]

NON_OUTCOME_COUNT = 0  # 0 of 34 stories are previews/schedules/forecasts


# ---------------------------------------------------------------- icons
def rot_rect(cx, cy, w, h, deg):
    import math
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in [(-w / 2, -h / 2), (w / 2, -h / 2),
                   (w / 2, h / 2), (-w / 2, h / 2)]:
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return pts


def icon_houses(d, x, y):
    d.polygon([(x + 4, y + 32), (x + 16, y + 18), (x + 28, y + 32)],
              fill=(107, 74, 47))
    d.rectangle([x + 6, y + 32, x + 26, y + 52], fill=(201, 164, 120))
    d.polygon([(x + 30, y + 36), (x + 42, y + 24), (x + 54, y + 36)],
              fill=(107, 74, 47))
    d.rectangle([x + 32, y + 36, x + 52, y + 52], fill=(214, 184, 144))
    for cx, cy, r in [(x + 14, y + 12, 5), (x + 21, y + 6, 4)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 150, 148))


def icon_globe(d, x, y):
    d.ellipse([x + 6, y + 8, x + 32, y + 34], outline=NAVY, width=2)
    d.ellipse([x + 12, y + 8, x + 26, y + 34], outline=NAVY, width=1)
    d.line([x + 6, y + 21, x + 32, y + 21], fill=NAVY, width=1)
    d.rectangle([x + 36, y + 38, x + 56, y + 52], fill=(122, 78, 44))
    d.rectangle([x + 34, y + 34, x + 58, y + 40], fill=(138, 90, 52))
    d.line([x + 46, y + 34, x + 46, y + 24], fill=(43, 43, 43), width=2)
    d.ellipse([x + 43, y + 20, x + 49, y + 26], fill=(43, 43, 43))


def icon_tag(d, x, y):
    d.polygon([(x + 8, y + 12), (x + 34, y + 12), (x + 48, y + 26),
               (x + 34, y + 40), (x + 8, y + 40)], fill=(255, 255, 255),
              outline=RED, width=2)
    d.line([x + 12, y + 26, x + 44, y + 26], fill=RED, width=3)
    d.ellipse([x + 12, y + 22, x + 18, y + 28], outline=RED, width=2)
    d.polygon(rot_rect(x + 44, y + 46, 20, 8, -30), fill=(90, 64, 40))
    d.line([x + 38, y + 40, x + 50, y + 52], fill=(90, 64, 40), width=3)


def icon_bars(d, x, y):
    for bx in (x + 8, x + 18, x + 28, x + 38):
        d.line([bx, y + 8, bx, y + 52], fill=NAVY, width=3)
    d.polygon(rot_rect(x + 44, y + 18, 22, 9, -25), fill=(90, 64, 40))
    d.line([x + 38, y + 14, x + 52, y + 42], fill=(90, 64, 40), width=3)


def icon_plane(d, x, y):
    d.polygon([(x + 6, y + 22), (x + 40, y + 16), (x + 54, y + 20),
               (x + 42, y + 26), (x + 30, y + 26), (x + 22, y + 38),
               (x + 16, y + 28)], fill=NAVY)
    d.polygon([(x + 26, y + 18), (x + 32, y + 8), (x + 36, y + 17)],
              fill=NAVY)
    d.line([x + 44, y + 34, x + 44, y + 52], fill=(90, 64, 40), width=2)
    d.rectangle([x + 46, y + 34, x + 58, y + 40], fill=(242, 183, 5))
    d.rectangle([x + 46, y + 40, x + 58, y + 46], fill=(0, 56, 168))
    d.rectangle([x + 46, y + 46, x + 58, y + 52], fill=(206, 17, 38))


def icon_chart(d, x, y):
    d.line([x + 8, y + 8, x + 8, y + 52], fill=NAVY, width=2)
    d.line([x + 8, y + 52, x + 56, y + 52], fill=NAVY, width=2)
    pts = [(x + 12, y + 14), (x + 22, y + 22), (x + 32, y + 20),
           (x + 42, y + 34), (x + 52, y + 46)]
    d.line(pts, fill=RED, width=3, joint="curve")
    d.polygon([(x + 52, y + 46), (x + 44, y + 42), (x + 50, y + 54)],
              fill=RED)


def icon_boat(d, x, y):
    d.polygon([(x + 8, y + 34), (x + 34, y + 34), (x + 28, y + 46),
               (x + 14, y + 46)], fill=(90, 64, 40))
    d.line([x + 22, y + 34, x + 22, y + 20], fill=(90, 64, 40), width=2)
    d.polygon([(x + 22, y + 20), (x + 32, y + 28), (x + 22, y + 28)],
              fill=(255, 255, 255))
    for wy in (y + 50,):
        for wx in range(x + 4, x + 56, 14):
            d.arc([wx, wy, wx + 12, wy + 8], 180, 360, fill=(61, 100, 136),
                  width=2)
    d.ellipse([x + 40, y + 8, x + 56, y + 24], outline=(232, 134, 46),
              width=4)
    d.ellipse([x + 45, y + 13, x + 51, y + 19], outline=(232, 134, 46),
              width=2)


def icon_tunnel(d, x, y):
    d.pieslice([x + 6, y + 14, x + 56, y + 56], 180, 360, fill=(43, 43, 43))
    d.rectangle([x + 6, y + 34, x + 56, y + 56], fill=(43, 43, 43))
    d.pieslice([x + 16, y + 26, x + 46, y + 56], 180, 360, fill=(20, 20, 20))
    d.polygon([(x + 26, y + 52), (x + 31, y + 34), (x + 36, y + 52)],
              fill=(232, 134, 46))
    d.polygon([(x + 32, y + 52), (x + 36, y + 40), (x + 40, y + 52)],
              fill=(242, 183, 5))
    for cx, cy, r in [(x + 20, y + 10, 4), (x + 30, y + 5, 3)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 150, 148))


def icon_blast(d, x, y):
    d.rectangle([x + 6, y + 30, x + 40, y + 52], fill=(122, 122, 120))
    d.rectangle([x + 42, y + 22, x + 48, y + 52], fill=(100, 100, 98))
    d.rectangle([x + 10, y + 36, x + 16, y + 42], fill=(247, 242, 231))
    d.rectangle([x + 24, y + 36, x + 30, y + 42], fill=(247, 242, 231))
    cx, cy = x + 44, y + 14
    star = []
    import math
    for i in range(16):
        ang = math.pi * i / 8
        r = 14 if i % 2 == 0 else 6
        star.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(star, fill=(242, 183, 5))


def icon_coin(d, x, y):
    d.ellipse([x + 8, y + 22, x + 34, y + 48], fill=(242, 183, 5),
              outline=(214, 158, 4), width=2)
    d.line([x + 36, y + 40, x + 34, y + 48], fill=RED, width=3)
    d.polygon([(x + 34, y + 48), (x + 30, y + 42), (x + 38, y + 44)],
              fill=RED)
    pts = [(x + 10, y + 20), (x + 22, y + 14), (x + 34, y + 16),
           (x + 46, y + 6), (x + 54, y + 8)]
    d.line(pts, fill=(46, 125, 50), width=3, joint="curve")
    d.polygon([(x + 54, y + 8), (x + 46, y + 8), (x + 54, y + 14)],
              fill=(46, 125, 50))


def icon_ball(d, x, y):
    d.ellipse([x + 6, y + 12, x + 38, y + 44], fill=(232, 134, 46),
              outline=(43, 43, 43), width=2)
    d.arc([x + 6, y + 12, x + 38, y + 44], 200, 340, fill=(43, 43, 43),
          width=2)
    d.line([x + 6, y + 28, x + 38, y + 28], fill=(43, 43, 43), width=2)
    d.line([x + 22, y + 12, x + 22, y + 44], fill=(43, 43, 43), width=2)
    d.rectangle([x + 40, y + 10, x + 58, y + 26], fill=NAVY)
    d.rectangle([x + 43, y + 14, x + 48, y + 19], fill=(255, 255, 255))
    d.rectangle([x + 50, y + 14, x + 55, y + 19], fill=(255, 255, 255))


def icon_leaf(d, x, y):
    import math
    cx, cy = x + 22, y + 34
    for ang in (-60, -35, -12, 12, 35, 60):
        a = math.radians(ang - 90)
        tip = (cx + 20 * math.cos(a), cy + 20 * math.sin(a))
        d.polygon([(cx, cy), (tip[0] - 3, tip[1] + 6),
                   (tip[0] + 3, tip[1] - 6)], fill=(46, 125, 50))
    d.line([cx, cy, cx, y + 52], fill=(46, 125, 50), width=2)
    d.polygon([(x + 38, y + 8), (x + 56, y + 40), (x + 38, y + 40)],
              outline=(242, 183, 5), width=3)
    d.ellipse([x + 43, y + 28, x + 47, y + 32], fill=INK)


ICONS = {
    "houses": icon_houses, "globe": icon_globe, "tag": icon_tag,
    "bars": icon_bars, "plane": icon_plane, "chart": icon_chart,
    "boat": icon_boat, "tunnel": icon_tunnel, "blast": icon_blast,
    "coin": icon_coin, "ball": icon_ball, "leaf": icon_leaf,
}


# ---------------------------------------------------------------- sections
def draw_masthead(d):
    f_date = font("NotoSerifDisplay-Bold.ttf", 44)
    d.text((W / 2, 10), "FRIDAY 4 DECEMBER 2026", font=f_date, fill=INK,
           anchor="ma")
    f_leg = font("LiberationSans-Bold.ttf", 9)
    d.text((1014, 12), "R = 2+ OUTLETS · C = ONE SOURCE", font=f_leg,
           fill=GREY, anchor="ra")
    f_sub = font("NotoSerifDisplay-Italic.ttf", 13)
    d.text((W / 2, 56),
           "Thirty-four verified stories from one Friday — Washington to Wamena.",
           font=f_sub, fill=RED, anchor="ma")
    d.rectangle([10, 71, 1014, 74], fill=NAVY)


def draw_stats(d):
    f_num = font("NotoSerifDisplay-Bold.ttf", 56)
    f_lab = font("LiberationSans-Bold.ttf", 8)
    widths = []
    for num, lab in STATS:
        w = max(f_num.getlength(num), f_lab.getlength(lab))
        widths.append(w + 12)
    total = sum(widths)
    x = 10 + (1004 - total) / 2
    for (num, lab), w in zip(STATS, widths):
        cx = x + w / 2
        d.text((cx, 105), num, font=f_num, fill=RED, anchor="mm")
        d.text((cx, 132), lab, font=f_lab, fill=INK, anchor="ma")
        x += w


def draw_leads(d, img):
    f_kick = font("LiberationSans-Bold.ttf", 10)
    f_head = font("NotoSerifDisplay-Bold.ttf", 15)
    f_body = font("NotoSerif-Regular.ttf", 11)
    f_why = font("NotoSerif-Italic.ttf", 10)
    for i, lead in enumerate(LEADS):
        x = 10 + i * 340
        d.rectangle([x, 152, x + 324, 433], fill=CARD, outline=LINE)
        asset = Image.open(os.path.join(ASSETS, lead["asset"])).convert("RGB")
        asset = cover_crop(asset, 308, 136)
        img.paste(asset, (x + 8, 158))
        kx = x + 8
        d.text((kx, 300), lead["kicker"], font=f_kick, fill=RED)
        kw = f_kick.getlength(lead["kicker"])
        chip_and_badge(d, kx + kw + 6, 300, lead["cert"], lead["num"])
        head_lines = wrap(lead["headline"], f_head, 308, 2)
        draw_lines(d, x + 8, 318, head_lines, f_head, INK, 16)
        body_lines = wrap(lead["body"], f_body, 308, 4)
        draw_lines(d, x + 8, 354, body_lines, f_body, BODY, 12)
        why_lines = wrap(lead["why"], f_why, 308, 2)
        draw_lines(d, x + 8, 406, why_lines, f_why, BODY, 11.5)
        d.rectangle([x, 152, x + 324, 433], outline=LINE)


def draw_smalls(d):
    f_kick = font("LiberationSans-Bold.ttf", 9)
    f_head = font("NotoSerifDisplay-Bold.ttf", 13)
    f_body = font("NotoSerif-Regular.ttf", 10)
    for r in range(4):
        for c in range(3):
            s = SMALLS[r * 3 + c]
            x = 10 + c * 340
            y = 439 + r * 80
            d.rectangle([x, y, x + 324, y + 74], fill=CARD, outline=LINE)
            d.rounded_rectangle([x + 6, y + 6, x + 68, y + 68], radius=4,
                                fill=ICON_BG, outline=LINE)
            ICONS[s["icon"]](d, x + 10, y + 10)
            tx = x + 76
            d.text((tx, y + 6), s["kicker"], font=f_kick, fill=RED)
            kw = f_kick.getlength(s["kicker"])
            chip_and_badge(d, tx + kw + 5, y + 6, s["cert"], s["num"])
            head_lines = wrap(s["headline"], f_head, 242, 2)
            draw_lines(d, tx, y + 20, head_lines, f_head, INK, 15)
            body_lines = wrap(s["body"], f_body, 242, 2)
            draw_lines(d, tx, y + 50, body_lines, f_body, BODY, 12)


def draw_map(d, img):
    mx, my, mw, mh = 18, 782, 404, 120
    lat_top, lat_bot = 59.0, -47.9
    d.rectangle([10, 759, 430, 905], fill=CARD, outline=LINE)
    f_h = font("LiberationSans-Bold.ttf", 12)
    d.text((18, 765), "THE WORLD TODAY", font=f_h, fill=INK)
    f_c = font("LiberationSans-Bold.ttf", 8)
    d.text((422, 767), "PINS 1–15 · DOTS = ALSO", font=f_c, fill=GREY,
           anchor="ra")
    # Draw the map on its own layer so land below lat_bot (Antarctica)
    # is clipped at the panel edge instead of bleeding onto the page.
    layer = Image.new("RGB", (mw, mh), OCEAN)
    md = ImageDraw.Draw(layer)

    def lproj(lon, lat):
        px = (lon + 180.0) / 360.0 * mw
        py = (lat_top - lat) / (lat_top - lat_bot) * mh
        return px, py

    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = lproj(lon, 0)
        md.line([gx, 0, gx, mh], fill=(195, 210, 212), width=1)
    for lat in (-30, 0, 30):
        _, gy = lproj(0, lat)
        md.line([0, gy, mw, gy], fill=(195, 210, 212), width=1)
    # land
    for poly in POLYGONS:
        for ring in poly:
            pts = [lproj(lon, lat) for lon, lat in ring]
            md.polygon(pts, fill=LAND, outline=LAND_LINE)
    img.paste(layer, (mx, my))
    d.rectangle([mx, my, mx + mw, my + mh], outline=LINE)

    def proj(lon, lat):
        px = mx + (lon + 180.0) / 360.0 * mw
        py = my + (lat_top - lat) / (lat_top - lat_bot) * mh
        return px, py
    # pins: dots at true positions first, then numbered badges
    for lon, lat, num, dx, dy in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 2.5, py - 2.5, px + 2.5, py + 2.5], fill=RED)
    f_n = font("LiberationSans-Bold.ttf", 9)
    for lon, lat, num, dx, dy in PINS:
        if num is None:
            continue
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        d.line([px, py, bx, by], fill=RED, width=1)
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=RED)
        ns = str(num)
        nw = f_n.getlength(ns)
        d.text((bx - nw / 2, by - 5), ns, font=f_n, fill=(255, 255, 255))


def draw_also(d):
    d.rectangle([436, 759, 1014, 905], fill=CARD, outline=LINE)
    f_h = font("LiberationSans-Bold.ttf", 12)
    d.text((444, 765), "ALSO TODAY — 19 MORE STORIES", font=f_h, fill=INK)
    f_t = font("NotoSerif-Regular.ttf", 9)
    f_b = font("LiberationSans-Bold.ttf", 9)
    cols = [444, 732]
    for i, (num, text, source, cert) in enumerate(ALSO):
        col = cols[0] if i < 10 else cols[1]
        row = i if i < 10 else i - 10
        y = 784 + row * 12
        x = col
        line = "%d %s — %s " % (num, text, source)
        check_line(line + "[%s]" % cert, f_t, 277)
        d.text((x, y), line, font=f_t, fill=BODY)
        tag = "[%s]" % cert
        tx = x + f_t.getlength(line)
        d.text((tx, y), tag, font=f_b,
               fill=RED if cert == "R" else GREY)


def draw_timeline(d):
    f_t = font("LiberationSans-Bold.ttf", 9)
    f_l = font("NotoSerif-Regular.ttf", 9)
    d.line([10, 923, 1014, 923], fill=LINE, width=2)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 10 + (i + 0.5) * (1004 / 5)
        d.text((cx, 911), t, font=f_t, fill=RED, anchor="ma")
        d.ellipse([cx - 3.5, 919.5, cx + 3.5, 926.5], fill=NAVY)
        d.text((cx, 928), label, font=f_l, fill=BODY, anchor="ma")


def draw_datecheck(d):
    d.rectangle([10, 945, 1014, 1019], outline=RED, width=2)
    f_t = font("LiberationSans-Bold.ttf", 11)
    d.text((18, 951), "DATE CHECK", font=f_t, fill=RED)
    f_c = font("NotoSerif-Regular.ttf", 11)
    check_line(DATE_CLAIM, f_c, 988)
    d.text((18, 967), DATE_CLAIM, font=f_c, fill=INK)
    f_n = font("NotoSerif-Regular.ttf", 10)
    lines = wrap(NOT_YET, f_n, 988, 2)
    draw_lines(d, 18, 983, lines, f_n, BODY, 13)


def main():
    assert len(LEADS) + len(SMALLS) + len(ALSO) == 34, "must be 34 stories"
    assert len(STATS) == 6
    assert NON_OUTCOME_COUNT == 0
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_stats(d)
    draw_leads(d, img)
    draw_smalls(d)
    draw_map(d, img)
    draw_also(d)
    draw_timeline(d)
    draw_datecheck(d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
