#!/usr/bin/env python3
"""Render 'The World in One Page' — Thursday 26 November 2026.

Draws a one-image newspaper front page from a fixed list of verified
26 November 2026 stories (each checked against live news reports on the
morning of 26 Nov 2026 WIB) and writes entry.png (1024x1024 JPEG bytes).

No network, no randomness: the same input always renders the same bytes.
Run:  python3 build_front.py            (writes entry.png next to itself)
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (248, 244, 232)
INK = (22, 22, 22)
NAVY = (22, 50, 79)
RED = (185, 28, 28)
GOLD = (201, 162, 39)
GREY = (90, 90, 86)
LIGHT = (233, 228, 214)
CARD = (255, 253, 247)
OCEAN = (186, 214, 228)
LAND = (232, 222, 196)

DJ = "/usr/share/fonts/truetype/dejavu/"
LS = "/usr/share/fonts/truetype/liberation/"


def font(name, size):
    for path in (DJ + name, LS + name):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_I = lambda s: font("DejaVuSans-Oblique.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines):
    """Wrap text and clip to max_lines, adding an ellipsis if clipped."""
    lines = wrap(draw, text, fnt, width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > width:
            lines[-1] = lines[-1].rsplit(" ", 1)[0] if " " in lines[-1] else lines[-1][:-1]
        lines[-1] = lines[-1] + " …"
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
# Every story below was verified against live reporting on 26 Nov 2026
# (morning WIB). Stories that happened or were first reported on 25 Nov
# or earlier are NOT features here; they are listed in DATE_CHECK.
FEATURES = [
    # (region, headline, deck, scene, lon, lat, place label)
    ("TECH · USA", "FCC clears SpaceX's million-satellite sky net",
     "Up to 1,000,000 satellites for orbital AI data centres — scientists doubt the launch maths.",
     "satellite", -77, 39, "Washington"),
    ("ASIA", "Kim widens the tactical nuclear net",
     "KCNA: deploying tactical nuclear weapons across domains is 'urgent'; nuclear-material output to expand.",
     "missile", 126, 39, "Pyongyang"),
    ("MIDDLE EAST", "Gulf attacks lift oil to $94.71",
     "Brent climbs as Houthis claim the Ras Tanura refinery hit; a tanker is mined in the Strait of Hormuz.",
     "refinery", 50, 26.6, "Ras Tanura"),
    ("AFRICA", "Drones kill 19 in Sudan's Damazin",
     "RSF-blamed strikes hit homes in the Blue Nile capital; at least 20 more are wounded.",
     "drone", 34.5, 11.8, "Damazin"),
    ("AFRICA", "Ramaphosa wins Farmgate reprieve",
     "South Africa's president escapes the impeachment inquiry — for now.",
     "parliament", 28.2, -25.7, "Pretoria"),
    ("AMERICAS", "20 hostages freed in Colombia",
     "Police storm a supermarket after a 17-hour standoff; everyone walks out alive.",
     "store", -74, 4.6, "Colombia"),
    ("AMERICAS", "Six die in plane crash off Mississippi",
     "Two of the dead are children after a plane goes down off the Gulf coast.",
     "plane", -89, 30.2, "Mississippi"),
    ("AMERICAS", "Thanksgiving turns 100",
     "The Macy's parade hits a century as king tides threaten flooding in California.",
     "parade", -74, 40.7, "New York"),
    ("ASIA", "Nine die in Indonesia mine flood",
     "Seventeen more are feared trapped after water swamps an unauthorised gold mine.",
     "mine", 118, -2, "Indonesia"),
    ("EUROPE", "Nuclear veterans win their inquiry",
     "After 40 years, Britain's Cold War test veterans finally get the hearing they sought.",
     "atom", -0.1, 51.5, "London"),
    ("AFRICA", "Libya vows retaliation",
     "Two naval officers die of wounds from a Ukrainian drone attack on Benghazi port.",
     "ship", 20, 32.1, "Benghazi"),
    ("AMERICAS", "Mexico probes its own prosecutor",
     "Cartel links investigated of the prosecutor who aided the CIA.",
     "scales", -99, 19.4, "Mexico City"),
    ("ASIA", "India marks Constitution Day",
     "Samvidhan Divas is observed as Delhi unveils a ₹15,000-crore package for Nepal.",
     "book", 77.2, 28.6, "New Delhi"),
]

BRIEFS = [
    ("US Army blast a success", "its lead-azide stockpile detonated in Iowa after toxic-plume fears."),
    ("State Dept reports 'downplay dangers'", "in the countries asylum seekers are fleeing, critics say."),
    ("CDC counts nine measles deaths", "in the US so far in 2026."),
    ("N. Korea expels Swiss diplomat", "orders Switzerland to close its new Pyongyang office."),
    ("Hong Kong remembers", "a year since the housing-complex fire that killed 168."),
    ("Andy Taylor dies at 65", "the Duran Duran guitarist and songwriter."),
    ("IPL 2027 auction draws 1,220", "players registering for the December sale."),
    ("Sooryavanshi smashes 204", "off 53 balls against the UAE."),
    ("Gukesh v Sindarov", "for the World Chess Championship crown."),
    ("Flipkart chief to step down", "Kalyan Krishnamurthy leaves in December."),
    ("Hasina seeks return", "to Bangladesh on 16 December."),
    ("Bangladesh raises garment wage", "minimum pay up 36% for entry-level workers."),
    ("India: humans must control AI", "in military operations, Delhi tells the UN."),
    ("India answers US tariff probe", "wants the row settled inside trade-deal talks."),
    ("Pakistan minister's warning", "social media 'financially incentivising terrorism'."),
    ("Groups sue over slavery exhibit", "after Trump changes to the Philadelphia display."),
    ("IITs add 6,000 seats", "in robotics, AI and space technology."),
    ("Tata Sons delays board meet", "postponed from today to 30 November."),
]

NUMBERS = [
    ("1,000,000", "satellites for SpaceX"),
    ("19", "killed in Damazin"),
    ("$94.71", "Brent crude, Thursday"),
    ("100th", "Macy's parade"),
    ("20", "hostages freed"),
    ("1,220", "IPL 2027 auction"),
]

DATE_CHECK = ("NOT 26 NOVEMBER — left out: Cairo tanker fire, 31 dead (25 Nov) · "
               "Ukraine's Savasleyka strike, 5 jets (24–25 Nov) · COP31 collapse (23–24 Nov) · "
               "first Pakistani aboard Tiangong (25 Nov) · US Section 301 tariffs (25 Nov) · "
               "US Q3 GDP (25 Nov) · Solomon Islands–Australia treaty (25 Nov) · "
               "S&P's Nvidia downgrade watch (25 Nov)")

# ---------------------------------------------------------------- scenes
def scene(d, box, kind):
    """Flat-art illustration for one feature, drawn with plain shapes."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    palettes = {
        "satellite": (16, 32, 64), "missile": (52, 28, 28), "refinery": (64, 32, 8),
        "drone": (30, 58, 44), "parliament": (24, 48, 72), "store": (72, 32, 56),
        "plane": (24, 52, 80), "parade": (96, 28, 52), "mine": (58, 44, 26),
        "atom": (28, 44, 72), "ship": (20, 56, 60), "scales": (52, 44, 20),
        "book": (40, 56, 28),
    }
    d.rectangle(box, fill=palettes[kind])
    if kind == "satellite":
        for sx, sy in [(x0 + 14, y0 + 12), (x1 - 20, y0 + 22), (x0 + 30, y0 + 34), (x1 - 34, y1 - 16),
                       (x0 + 60, y0 + 10), (x1 - 60, y0 + 40), (x0 + 18, y1 - 24)]:
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 255, 255))
        d.arc([x0 + 8, y0 - 26, x1 - 8, y1 + 10], 200, 340, fill=(140, 180, 220), width=2)
        d.rectangle([cx - 16, cy - 8, cx + 16, cy + 8], fill=(220, 226, 235))
        d.rectangle([cx - 44, cy - 5, cx - 18, cy + 5], fill=(90, 130, 190))
        d.rectangle([cx + 18, cy - 5, cx + 44, cy + 5], fill=(90, 130, 190))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GOLD)
        # second, smaller satellite upper right
        sx, sy = x1 - 52, y0 + 30
        d.rectangle([sx - 8, sy - 4, sx + 8, sy + 4], fill=(200, 208, 218))
        d.rectangle([sx - 20, sy - 2, sx - 9, sy + 2], fill=(90, 130, 190))
        d.rectangle([sx + 9, sy - 2, sx + 20, sy + 2], fill=(90, 130, 190))
    elif kind == "missile":
        d.polygon([(cx, y0 + 10), (cx + 12, y0 + 34), (cx + 12, y1 - 26), (cx, y1 - 14),
                   (cx - 12, y1 - 26), (cx - 12, y0 + 34)], fill=(215, 220, 228))
        d.polygon([(cx - 12, y1 - 26), (cx - 26, y1 - 12), (cx - 12, y1 - 18)], fill=(160, 40, 40))
        d.polygon([(cx + 12, y1 - 26), (cx + 26, y1 - 12), (cx + 12, y1 - 18)], fill=(160, 40, 40))
        d.ellipse([cx - 16, y0 + 42, cx + 16, y0 + 74], outline=GOLD, width=3)
        d.ellipse([cx - 5, y0 + 53, cx + 5, y0 + 63], fill=GOLD)
        for dx in (-1, 0, 1):
            d.line([(cx + dx * 10, y0 + 50), (cx + dx * 10, y0 + 66)], fill=GOLD, width=2)
    elif kind == "refinery":
        d.ellipse([x1 - 34, y0 + 8, x1 - 10, y0 + 32], fill=(255, 190, 80))
        for tx in (x0 + 12, x0 + 34, x0 + 56):
            d.rectangle([tx, y1 - 52, tx + 14, y1 - 8], fill=(150, 150, 158))
            d.rectangle([tx + 2, y1 - 66, tx + 12, y1 - 52], fill=(120, 120, 128))
        d.polygon([(cx + 6, y1 - 8), (cx + 16, y1 - 40), (cx + 26, y1 - 8)], fill=(255, 120, 40))
        d.polygon([(cx + 12, y1 - 8), (cx + 18, y1 - 28), (cx + 24, y1 - 8)], fill=(255, 210, 90))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(40, 40, 44))
    elif kind == "drone":
        d.ellipse([x0 + 10, y0 + 8, x0 + 34, y0 + 20], outline=(200, 210, 220), width=2)
        d.ellipse([x1 - 34, y0 + 8, x1 - 10, y0 + 20], outline=(200, 210, 220), width=2)
        d.rectangle([cx - 18, cy - 12, cx + 18, cy + 2], fill=(210, 215, 222))
        d.ellipse([cx - 5, cy - 6, cx + 5, cy + 4], fill=RED)
        d.line([(cx - 18, cy - 8), (x0 + 22, y0 + 14)], fill=(200, 210, 220), width=2)
        d.line([(cx + 18, cy - 8), (x1 - 22, y0 + 14)], fill=(200, 210, 220), width=2)
        for hx in (x0 + 16, x0 + 52, x0 + 88):
            d.rectangle([hx, y1 - 22, hx + 26, y1 - 6], fill=(190, 170, 140))
            d.polygon([(hx, y1 - 22), (hx + 13, y1 - 34), (hx + 26, y1 - 22)], fill=(150, 60, 50))
    elif kind == "parliament":
        d.polygon([(cx - 34, y0 + 26), (cx, y0 + 6), (cx + 34, y0 + 26)], fill=(210, 205, 190))
        d.rectangle([cx - 36, y0 + 26, cx + 36, y1 - 8], fill=(225, 220, 205))
        for i in range(4):
            px = x0 + 16 + i * 20
            d.rectangle([px, y0 + 34, px + 8, y1 - 14], fill=(170, 160, 140))
        d.rectangle([x0 + 8, y1 - 14, x1 - 8, y1 - 8], fill=(150, 140, 120))
        d.rectangle([cx - 2, y0 + 2, cx + 2, y0 + 8], fill=GOLD)
    elif kind == "store":
        d.rectangle([x0 + 8, y0 + 14, x1 - 8, y1 - 8], fill=(235, 225, 205))
        d.rectangle([x0 + 8, y0 + 14, x1 - 8, y0 + 30], fill=(200, 60, 60))
        for i in range(5):
            ax = x0 + 10 + i * ((w - 20) // 5)
            d.polygon([(ax, y0 + 30), (ax + (w - 20) // 10, y0 + 40), (ax + (w - 20) // 5, y0 + 30)],
                      fill=(255, 255, 255) if i % 2 == 0 else (200, 60, 60))
        d.rectangle([cx - 14, y0 + 48, cx + 14, y1 - 8], fill=(90, 90, 100))
        d.ellipse([x1 - 26, y0 + 6, x1 - 10, y0 + 22], fill=(70, 120, 220))
        d.ellipse([x1 - 22, y0 + 10, x1 - 14, y0 + 18], fill=(255, 255, 255))
    elif kind == "plane":
        d.polygon([(x0 + 12, cy - 6), (x1 - 30, cy - 10), (x1 - 8, cy - 2), (x1 - 30, cy + 4), (x0 + 12, cy + 2)],
                  fill=(225, 230, 238))
        d.polygon([(cx - 6, cy - 8), (cx + 10, cy - 30), (cx + 18, cy - 8)], fill=(190, 198, 208))
        d.polygon([(cx - 2, cy + 4), (cx + 8, cy + 22), (cx + 16, cy + 4)], fill=(190, 198, 208))
        for wy in range(3):
            d.arc([x0 + 8, y1 - 22 + wy * 6, x1 - 8, y1 - 8 + wy * 6], 0, 180, fill=(120, 170, 200), width=2)
    elif kind == "parade":
        d.ellipse([cx - 34, y0 + 8, cx + 34, y0 + 52], fill=(255, 200, 60))
        d.ellipse([cx - 20, y0 + 16, cx + 20, y0 + 36], fill=(255, 220, 120))
        d.line([(cx - 16, y0 + 52), (cx - 8, y1 - 14)], fill=(240, 240, 240), width=2)
        d.line([(cx + 16, y0 + 52), (cx + 8, y1 - 14)], fill=(240, 240, 240), width=2)
        for bx in (x0 + 12, x0 + 30, x1 - 42, x1 - 24):
            d.rectangle([bx, y1 - 30, bx + 14, y1 - 8], fill=(120, 120, 130))
        for px, py, c in [(x0 + 20, y0 + 14, (255, 255, 255)), (x1 - 24, y0 + 20, (140, 200, 255)),
                          (x0 + 44, y1 - 20, (255, 255, 255)), (x1 - 44, y1 - 16, (255, 180, 180))]:
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=c)
    elif kind == "mine":
        d.polygon([(x0, y1 - 8), (cx - 20, y0 + 14), (cx + 30, y0 + 30), (x1, y1 - 8)], fill=(120, 100, 70))
        d.polygon([(cx - 20, y0 + 14), (cx - 6, y0 + 26), (cx + 4, y0 + 14)], fill=(255, 255, 255))
        d.pieslice([cx - 18, y1 - 40, cx + 18, y1 - 4], 180, 360, fill=(30, 30, 34))
        d.rectangle([cx - 18, y1 - 22, cx + 18, y1 - 8], fill=(30, 30, 34))
        for dx in (-8, 0, 8):
            d.ellipse([cx + dx - 2, y1 - 34, cx + dx + 2, y1 - 28], fill=(140, 190, 230))
        d.line([(x0 + 10, y1 - 8), (x1 - 10, y1 - 8)], fill=(90, 75, 50), width=3)
    elif kind == "atom":
        d.ellipse([cx - 34, cy - 14, cx + 34, cy + 14], outline=(140, 190, 235), width=3)
        d.ellipse([cx - 14, cy - 34, cx + 14, cy + 34], outline=(140, 190, 235), width=3)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=GOLD)
        for px, py in [(cx - 34, cy), (cx + 34, cy), (cx, cy - 14), (cx, cy + 14)]:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(200, 220, 240))
    elif kind == "ship":
        d.polygon([(x0 + 14, y1 - 26), (x1 - 14, y1 - 26), (x1 - 26, y1 - 8), (x0 + 26, y1 - 8)], fill=(60, 70, 80))
        d.rectangle([x0 + 26, y1 - 52, x0 + 52, y1 - 26], fill=(200, 70, 50))
        d.rectangle([x0 + 54, y1 - 46, x0 + 78, y1 - 26], fill=(60, 130, 90))
        d.rectangle([x0 + 80, y1 - 40, x0 + 98, y1 - 26], fill=(220, 180, 60))
        d.line([(x0 + 60, y1 - 52), (x0 + 60, y1 - 66)], fill=(200, 200, 210), width=3)
        d.polygon([(cx + 24, y0 + 8), (cx + 30, y0 + 20), (cx + 42, y0 + 8), (cx + 30, y0 - 2)], fill=(255, 200, 60))
    elif kind == "scales":
        d.line([(cx, y0 + 8), (cx, y1 - 18)], fill=(220, 210, 180), width=3)
        d.line([(cx - 30, y0 + 20), (cx + 30, y0 + 20)], fill=(220, 210, 180), width=3)
        d.line([(cx - 30, y0 + 20), (cx - 30, y0 + 34)], fill=(220, 210, 180), width=2)
        d.line([(cx + 30, y0 + 20), (cx + 30, y0 + 34)], fill=(220, 210, 180), width=2)
        d.pieslice([cx - 44, y0 + 34, cx - 16, y0 + 48], 0, 180, fill=GOLD)
        d.pieslice([cx + 16, y0 + 34, cx + 44, y0 + 48], 0, 180, fill=GOLD)
        d.rectangle([cx - 16, y1 - 18, cx + 16, y1 - 12], fill=(220, 210, 180))
    elif kind == "book":
        d.rectangle([cx - 30, y0 + 12, cx + 30, y1 - 10], fill=(245, 240, 225))
        d.rectangle([cx - 30, y0 + 12, cx + 30, y0 + 22], fill=(200, 120, 40))
        for i, yy in enumerate(range(y0 + 32, y1 - 16, 9)):
            d.line([(cx - 22, yy), (cx + 22, yy)], fill=(150, 145, 130), width=2)
        d.ellipse([cx - 9, y1 - 30, cx + 9, y1 - 12], outline=RED, width=3)
        d.ellipse([cx - 3, y1 - 24, cx + 3, y1 - 18], fill=RED)


# ---------------------------------------------------------------- map
CONTINENTS = [
    # rough lon/lat polygons (equirectangular, stylised)
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-80, 73), (-65, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20),
     (-115, 30), (-125, 40), (-130, 55), (-155, 58), (-168, 66)],
    [(-80, 9), (-62, 9), (-52, 5), (-50, -5), (-40, -20), (-48, -28), (-58, -35),
     (-65, -41), (-70, -52), (-73, -37), (-77, -20), (-80, -3), (-80, 9)],
    [(-10, 35), (0, 36), (10, 37), (20, 40), (28, 36), (35, 36), (43, 12),
     (48, 11), (51, -1), (40, -10), (35, -20), (30, -29), (20, -35), (16, -29),
     (12, -18), (9, 4), (-8, 5), (-17, 15), (-17, 27), (-10, 35)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (12, 55), (18, 56),
     (21, 55), (24, 59), (30, 60), (28, 71), (40, 68), (45, 68), (50, 69), (60, 69),
     (68, 73), (75, 73), (80, 73), (100, 77), (110, 74), (130, 72), (150, 70),
     (170, 67), (178, 65), (170, 60), (160, 60), (142, 59), (140, 53), (135, 43),
     (127, 40), (122, 38), (120, 31), (110, 20), (105, 9), (100, 7), (97, 16),
     (92, 22), (88, 22), (80, 13), (77, 8), (73, 20), (66, 25), (61, 25), (57, 26),
     (52, 26), (50, 29), (48, 30), (43, 12), (40, 15), (35, 28), (33, 31), (27, 36),
     (23, 36), (19, 42), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37), (-10, 36)],
    [(113, -22), (114, -32), (120, -34), (130, -32), (135, -35), (140, -38),
     (147, -39), (150, -37), (153, -27), (146, -19), (142, -11), (136, -12),
     (132, -11), (126, -14), (122, -17), (115, -21), (113, -22)],
]


def lonlat_to_xy(lon, lat, box):
    x0, y0, x1, y1 = box
    fx = (lon + 180) / 360.0
    fy = (90 - lat) / 180.0
    return x0 + fx * (x1 - x0), y0 + fy * (y1 - y0)


def draw_map(d, box):
    d.rectangle(box, fill=OCEAN)
    for lat in (-60, -30, 0, 30, 60):
        _, gy = lonlat_to_xy(0, lat, box)
        d.line([(box[0], gy), (box[2], gy)], fill=(255, 255, 255), width=1)
    for lon in (-120, -60, 0, 60, 120):
        gx, _ = lonlat_to_xy(lon, 0, box)
        d.line([(gx, box[1]), (gx, box[3])], fill=(255, 255, 255), width=1)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, box) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(180, 170, 140))
    for i, f in enumerate(FEATURES, 1):
        px, py = lonlat_to_xy(f[4], f[5], box)
        px = min(max(px, box[0] + 9), box[2] - 9)
        py = min(max(py, box[1] + 9), box[3] - 9)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=2)
        d.text((px - 3, py - 6), str(i) if i < 10 else str(i), font=SANS_B(9), fill=(255, 255, 255))
    d.text((box[0] + 4, box[1] + 3), "WHERE IT HAPPENED", font=SANS_B(9), fill=NAVY)


# ---------------------------------------------------------------- layout
def card(d, x, y, w, h, idx, f, art_h, head_size, deck_size, deck_lines):
    d.rectangle([x, y, x + w, y + h], fill=CARD, outline=(200, 195, 180), width=1)
    scene(d, (x + 1, y + 1, x + w - 1, y + art_h), f[3])
    # number chip
    d.ellipse([x + 6, y + art_h + 6, x + 22, y + art_h + 22], fill=RED)
    d.text((x + 10, y + art_h + 8), str(idx), font=SANS_B(10), fill=(255, 255, 255))
    tx = x + 28
    d.text((tx, y + art_h + 7), f[0], font=SANS_B(9), fill=RED)
    ty = y + art_h + 22
    ty = text_block(d, x + 8, ty, fit_lines(d, f[1], SANS_B(head_size), w - 16, 2),
                    SANS_B(head_size), INK, head_size + 3)
    text_block(d, x + 8, ty + 2, fit_lines(d, f[2], SANS(deck_size), w - 16, deck_lines),
               SANS(deck_size), (60, 60, 58), deck_size + 3)


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 14  # margin
    # ---- masthead
    d.rectangle([0, 0, W, 96], fill=NAVY)
    title = "THE WORLD IN ONE PAGE"
    tw = d.textlength(title, font=SERIF_B(44))
    d.text(((W - tw) / 2, 10), title, font=SERIF_B(44), fill=(255, 255, 255))
    sub = "THURSDAY 26 NOVEMBER 2026  ·  31 STORIES  ·  ONE IMAGE"
    sw = d.textlength(sub, font=SANS_B(15))
    d.text(((W - sw) / 2, 64), sub, font=SANS_B(15), fill=(255, 210, 90))
    d.rectangle([0, 96, W, 100], fill=RED)
    # ---- numbers strip
    y = 100
    cw = (W - 2 * m) // 6
    for i, (num, label) in enumerate(NUMBERS):
        x = m + i * cw
        d.rectangle([x, y, x + cw - 4, y + 52], fill=(255, 253, 247), outline=(200, 195, 180))
        nw = d.textlength(num, font=SANS_B(21))
        d.text((x + (cw - 4 - nw) / 2, y + 4), num, font=SANS_B(21), fill=RED)
        lab_lines = fit_lines(d, label, SANS(10), cw - 12, 2)
        ly = y + 31 if len(lab_lines) == 1 else y + 28
        for ln in lab_lines:
            lw = d.textlength(ln, font=SANS(10))
            d.text((x + (cw - 4 - lw) / 2, ly), ln, font=SANS(10), fill=GREY)
            ly += 11
    # ---- heroes: 3 across
    y = 160
    hw = (W - 2 * m - 2 * 8) // 3
    for i in range(3):
        card(d, m + i * (hw + 8), y, hw, 252, i + 1, FEATURES[i], 118, 19, 12, 3)
    # ---- mid row: 5 across
    y = 420
    mw = (W - 2 * m - 4 * 6) // 5
    for i in range(5):
        card(d, m + i * (mw + 6), y, mw, 176, i + 4, FEATURES[i + 3], 82, 13, 11, 2)
    # ---- small row: 5 across
    y = 604
    for i in range(5):
        card(d, m + i * (mw + 6), y, mw, 168, i + 9, FEATURES[i + 8], 74, 13, 11, 2)
    # ---- bottom: map + briefs
    y = 780
    map_w = 330
    draw_map(d, (m, y, m + map_w, y + 196))
    bx = m + map_w + 10
    bw = W - m - bx
    d.text((bx, y), "IN BRIEF — THE REST OF 26 NOVEMBER", font=SANS_B(12), fill=NAVY)
    d.line([(bx, y + 18), (bx + bw, y + 18)], fill=RED, width=2)
    col_w = (bw - 10) // 2
    for col in range(2):
        cx = bx + col * (col_w + 10)
        for j in range(9):
            k = col * 9 + j
            head, deck = BRIEFS[k]
            yy = y + 26 + j * 19
            head_txt = "▪ " + head
            d.text((cx, yy), head_txt, font=SANS_B(11), fill=INK)
            hx = cx + d.textlength(head_txt, font=SANS_B(11))
            rest_lines = fit_lines(d, "— " + deck, SANS(10), col_w - (hx - cx) - 2, 1)
            if rest_lines:
                d.text((hx, yy + 1), " " + rest_lines[0], font=SANS(10), fill=GREY)
    # ---- footer: date check
    fy = 984
    d.rectangle([0, fy, W, H], fill=(240, 235, 220))
    lines = fit_lines(d, DATE_CHECK, SANS(10), W - 2 * m, 2)
    text_block(d, m, fy + 5, lines, SANS(10), (80, 70, 60), 13)
    img.save(OUT, "JPEG", quality=88, optimize=True)
    return OUT


if __name__ == "__main__":
    path = render()
    data = open(path, "rb").read()
    print("wrote", path, len(data), "bytes, sha256", hashlib.sha256(data).hexdigest()[:16])
    im = Image.open(path)
    print("size", im.size, im.format)
    assert len(data) <= 1048576, "over 1 MiB"
    assert im.size[0] <= 1024 and im.size[1] <= 1024
    print("gate: OK")
