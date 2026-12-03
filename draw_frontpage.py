#!/usr/bin/env python3
"""Draw the 3 December 2026 broadsheet front page (1024x1024 PNG).

Build-time generator for the make.fun news-image-20261203 entry.
The submitted program (main.ts) copies the PNG this script produces.
Everything is drawn with PIL shapes and text: no network, no photos.
Every story below was verified as happened or first reported on
Thu 3 Dec 2026 (in some timezone); big 1-2 Dec stories are listed in
the DATE CHECK footer instead of being shown as the day's news.
"""
from PIL import Image, ImageDraw, ImageFont
import math
import os

W = H = 1024
PAPER = (250, 246, 236)
INK = (24, 24, 28)
NAVY = (16, 34, 74)
RED = (178, 32, 40)
GREY = (96, 96, 104)
RULE = (196, 188, 172)
CREAM = (244, 238, 222)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
DEJA_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
# (kicker, headline, summary, why-or-None, source, badge, scene, region)
LEADS = [
    ("BEIJING · DIPLOMACY", "Kim heads home after first state visit to China in 44 years",
     "Armoured train leaves via Tianjin after tea with Xi at Zhongnanhai; KCNA confirms Thursday.",
     "First state visit since Kim Il-sung in 1982.",
     "KCNA · YONHAP", "CONFIRMED", "train", "E. ASIA"),
    ("KYIV · WAR", "Russian strikes kill 25 across Ukraine; German embassy hit",
     "Drones strike Kyiv's historic centre and the National Opera; 10 dead in Kyiv, 6 at a Kharkiv bus station.",
     "Second diplomatic building hit in two days.",
     "BBC · REUTERS", "CONFIRMED", "skyline", "EUROPE"),
    ("SPACE · NASA", "Europa Clipper slingshots past Earth today",
     "Closest approach 20:14 UTC, ~3,200 km west of Africa — a gravity assist on the road to Jupiter.",
     "Jupiter arrival in 2030.",
     "NASA", "OFFICIAL", "spacecraft", "SPACE"),
]

PANELS = [
    ("SYDNEY · WEATHER", "Extreme heatwave grips eastern Australia",
     "Sydney 37°C, western suburbs past 40°C; total fire bans in NSW and SA.",
     "BOM", "CONFIRMED", "sun", "OCEANIA"),
    ("FORT HOOD · USA", "Court clears firing-squad execution for today",
     "Appeals court lifts stay on Nidal Hasan; execution set for 1 p.m.",
     "AP", "CONFIRMED", "gavel", "N. AMERICA"),
    ("WASHINGTON · TECH", "Nvidia's Huang faces the Senate alone today",
     "Sole witness at 10:00 ET on AI chip export controls.",
     "SENATE BANKING CTTEE", "OFFICIAL", "chip", "N. AMERICA"),
    ("RIYADH · M. EAST", "Boom and smoke over central Riyadh",
     "Reuters hears a blast in Olaya; debris from an intercepted Houthi missile injures four.",
     "REUTERS", "CONFIRMED", "tower", "M. EAST"),
    ("NEW DELHI · INDIA", "Rajya Sabha votes today on an 850-seat House",
     "Bills expand the Lok Sabha; a third of seats for women.",
     "IANS · PTI", "CONFIRMED", "ballot", "S. ASIA"),
    ("MONTEVIDEO · TRADE", "EU–Mercosur council meets as the bloc frays",
     "First trade council under the interim deal; Brazil eyes a solo Canada pact.",
     "REUTERS", "CONFIRMED", "handshake", "S. AMERICA"),
    ("HORMUZ · ENERGY", "Iran says more tankers hit mines; Brent ~$96",
     "Guards report two more strikes; Tehran vows to hit Gulf energy.",
     "REUTERS", "CLAIM", "tanker", "M. EAST"),
    ("GAZA CITY · WAR", "Winter storm floods 20,000 tents in Gaza",
     "Rain swamps Nasser Hospital and camps; storm to last days.",
     "REUTERS", "ONGOING", "flood", "M. EAST"),
    ("GENEVA · CLIMATE", "November was the first month above 2°C",
     "Copernicus: 2.05°C above pre-industrial, smashing the old record as El Niño peaks.",
     "COPERNICUS · AFP", "CONFIRMED", "thermo", "WORLD"),
    ("WASHINGTON · USA", "Epstein files bill heads to Trump's desk",
     "Senate unanimous; survivors could sue DOJ for withheld records.",
     "REUTERS · AP", "CONFIRMED", "files", "N. AMERICA"),
]

# (place, text, source, region) — one-line briefs, all first reported 3 Dec 2026
BRIEFS = [
    ("COLOMBO", "IMF OKs $340M Sri Lanka tranche", "Reuters", "S. ASIA"),
    ("BERLIN", "Germany plans €6.7bn space defence", "Reuters", "EUROPE"),
    ("WEST BANK", "Israel razes 6 settler outposts", "Reuters", "M. EAST"),
    ("DAKAR", "Senegal asks TikTok to curb posts", "Reuters", "AFRICA"),
    ("MOSCOW", "Russia: Ukraine used Albanian coast", "Reuters", "EUROPE"),
    ("OSLO", "Nobel Peace chief loses new term", "Reuters", "EUROPE"),
    ("WASHINGTON", "Trump clears US aid to Syria", "Reuters", "N. AMERICA"),
    ("NEW YORK", "Judge OKs Epstein $35M deal", "Reuters", "N. AMERICA"),
    ("KHARTOUM", "UAE quits Sudan peace group", "Reuters", "AFRICA"),
    ("WASHINGTON", "Rubio warns war may spill over", "Reuters", "N. AMERICA"),
    ("BEIRUT", "Hezbollah protests, 2nd night", "Reuters", "M. EAST"),
    ("WASHINGTON", "Trump: will hit drug states", "Reuters", "N. AMERICA"),
    ("MUNICH", "20,000 army bullets stolen", "Defence Min.", "EUROPE"),
    ("MOSCOW", "Kremlin: no breakthrough in talks", "BBC", "EUROPE"),
    ("CARACAS", "Lawmakers push war-powers vote", "Reuters", "S. AMERICA"),
    ("TOKYO", "Yen breaks 160 per dollar", "Reuters", "E. ASIA"),
    ("THE HAGUE", "Dutch PM: ASML curbs 'unwise'", "Reuters", "EUROPE"),
    ("LONDON", "UK summons Chinese ambassador", "Reuters", "EUROPE"),
    ("WASHINGTON", "Trump seeks $1.5tn defence", "Reuters", "N. AMERICA"),
    ("LONDON", "OpenAI models pass UK cyber test", "Reuters", "EUROPE"),
    ("WASHINGTON", "Court split on rifle bans", "Reuters", "N. AMERICA"),
    ("ASUNCION", "Ex-first lady charged in bank case", "Reuters", "S. AMERICA"),
    ("SANTIAGO", "Judge frees French athletes", "Reuters", "S. AMERICA"),
    ("WASHINGTON", "Trump slams airport rename", "Reuters", "N. AMERICA"),
    ("WASHINGTON", "US eyes new Arctic strategy", "Reuters", "N. AMERICA"),
    ("CAPE TOWN", "122 bodies in parlour probe", "Reuters", "AFRICA"),
    ("LIMA", "Candidate survives shooting", "AFP", "S. AMERICA"),
    ("NEW YORK", "Nvidia shares fall 2.7%", "Reuters", "N. AMERICA"),
    ("AUSTIN", "Tesla shareholders meet today", "Reuters", "N. AMERICA"),
    ("DHAKA", "India–Bangladesh boundary talks", "PTI", "S. ASIA"),
    ("BEIJING", "600+ firms sell space tickets", "Reuters", "E. ASIA"),
    ("DALLAS", "Dire wolf pups Baer and Ghost", "Colossal", "N. AMERICA"),
    ("KYIV", "Defences down 57 of 77 drones", "Ukraine AF", "EUROPE"),
    ("WASHINGTON", "Panel grills Nvidia's top lawyer", "Reuters", "N. AMERICA"),
    ("WASHINGTON", "ISM Services data due today", "ISM", "N. AMERICA"),
]

NUMBERS = [
    ("44 yrs", "since last NK state visit"),
    ("25", "killed across Ukraine"),
    ("3,200 km", "Clipper's closest approach"),
    ("40°C+", "western Sydney forecast"),
    ("850", "Lok Sabha seat ceiling"),
    ("2.05°C", "November anomaly, a first"),
]

TIMELINE = [
    ("00:15", "BBC: 25 dead"),
    ("01:00", "KCNA: Kim in Tianjin"),
    ("05:30", "Rajya Sabha sits"),
    ("15:00", "Huang testifies"),
    ("19:00", "Hasan execution set"),
    ("20:14", "Clipper flyby"),
    ("23:59", "48 stories filed"),
]

EXCLUDED = [
    "Warren Buffett dies at 96 — announced 1 Dec",
    "UN report: war crimes in Lebanon — 1 Dec",
    "224 dead off Mauritania — capsized 1 Dec",
    "China space weapon test — reported 1 Dec",
    "India–NZ Test draw — ended 1 Dec",
    "Lok Sabha passes delimitation — 1 Dec",
    "Houthi missiles stopped over Riyadh — 1 Dec",
    "Huang's closed-door House session — 1 Dec",
]

BADGE_COLORS = {
    "OFFICIAL": (28, 122, 54),
    "CONFIRMED": (16, 34, 74),
    "REPORTED": (154, 92, 16),
    "CLAIM": (178, 32, 40),
    "ONGOING": (110, 52, 140),
}


# ---------------------------------------------------------------- helpers
def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def badge(draw, x, y, label):
    f = F(SANS_B, 10)
    tw = draw.textlength(label, font=f)
    c = BADGE_COLORS[label]
    draw.rounded_rectangle([x, y, x + tw + 12, y + 16], radius=3, fill=c)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return tw + 12


def num_chip(draw, cx, cy, n):
    r = 11
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    f = F(DEJA_B, 12)
    t = str(n)
    tw = draw.textlength(t, font=f)
    draw.text((cx - tw / 2, cy - 8), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
def scene_train(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(36, 44, 66))
    # station roof
    d.polygon([(x0 + 10, y0 + 22), (x1 - 10, y0 + 22), (x1 - 26, y0 + 8), (x0 + 26, y0 + 8)],
              fill=(150, 158, 175))
    # armoured train
    ty = y1 - 26
    d.rectangle([x0 + 22, ty - 18, x1 - 30, ty], fill=(58, 92, 58))
    d.rectangle([x1 - 30, ty - 24, x1 - 14, ty], fill=(46, 74, 46))
    for i in range(5):
        wx = x0 + 30 + i * ((x1 - x0 - 90) // 4)
        d.rectangle([wx, ty - 13, wx + 12, ty - 6], fill=(250, 220, 120))
    for wx in (x0 + 34, x0 + 78, x1 - 64, x1 - 26):
        d.ellipse([wx - 6, ty - 1, wx + 6, ty + 9], fill=(20, 20, 24))
    d.line([(x0 + 8, ty + 11), (x1 - 8, ty + 11)], fill=(200, 205, 215), width=2)
    d.rectangle([x0, y1 - 14, x0 + 168, y1], fill=RED)
    d.text((x0 + 6, y1 - 12), "STATE VISIT ENDS · HOME BY TRAIN", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_skyline(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(36, 40, 58))
    for i, hgt in enumerate([34, 48, 28, 54, 40, 30]):
        bx = x0 + 8 + i * ((x1 - x0 - 16) // 6)
        d.rectangle([bx, y1 - hgt, bx + 22, y1], fill=(16, 18, 28))
    for i in range(7):
        px = x0 + 16 + i * ((x1 - x0 - 32) // 6)
        py = y0 + 10 + (i % 3) * 7
        d.polygon([(px, py), (px + 12, py + 4), (px, py + 8)], fill=(220, 70, 30))
    d.rectangle([x0 + 28, y0, x0 + 146, y0 + 15], fill=RED)
    d.text((x0 + 33, y0 + 3), "25 DEAD · EMBASSY HIT", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_spacecraft(d, box):
    x0, y0, x1, y1 = box
    # draw on a temp image so the Earth limb is clipped to the scene box
    tmp = Image.new("RGB", (x1 - x0, y1 - y0), (14, 18, 38))
    t = ImageDraw.Draw(tmp)
    tw, th = tmp.size
    t.ellipse([-70, th - 52, 110, th + 70], fill=(52, 110, 180))
    t.ellipse([-46, th - 42, 34, th + 8], fill=(86, 150, 210))
    cx, cy = tw // 3, 30
    t.rectangle([cx - 52, cy - 6, cx - 14, cy + 6], fill=(70, 90, 160))
    t.rectangle([cx + 14, cy - 6, cx + 52, cy + 6], fill=(70, 90, 160))
    t.rectangle([cx - 13, cy - 9, cx + 13, cy + 9], fill=(225, 228, 235))
    t.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(245, 180, 60))
    t.line([(cx, cy + 9), (cx + 26, cy + 26)], fill=(225, 228, 235), width=2)
    t.text((tw - 128, 6), "20:14 UTC", font=F(DEJA_B, 17), fill=(255, 255, 255))
    t.text((tw - 128, 28), "3,200 KM · WEST OF AFRICA", font=F(SANS_B, 8), fill=(190, 205, 235))
    d._image.paste(tmp, (x0, y0))


def scene_sun(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 120, 40))
    cx, cy = x0 + 34, y0 + 26
    for k in range(8):
        a = k * math.pi / 4
        d.line([(cx + 13 * math.cos(a), cy + 13 * math.sin(a)),
                (cx + 21 * math.cos(a), cy + 21 * math.sin(a))], fill=(255, 230, 120), width=3)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(255, 230, 120))
    d.text((x0 + 62, y0 + 8), "37°C", font=F(DEJA_B, 22), fill=(255, 255, 255))
    d.text((x0 + 62, y0 + 34), "SYDNEY · 40°C+ WEST", font=F(SANS_B, 8), fill=(255, 240, 210))


def scene_gavel(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(52, 44, 36))
    # courthouse columns
    for i in range(3):
        bx = x0 + 14 + i * 26
        d.rectangle([bx, y0 + 18, bx + 12, y1 - 10], fill=(232, 224, 200))
    d.polygon([(x0 + 6, y0 + 18), (x0 + 92, y0 + 18), (x0 + 49, y0 + 5)], fill=(232, 224, 200))
    d.rectangle([x0 + 6, y1 - 10, x0 + 92, y1 - 5], fill=(232, 224, 200))
    d.text((x0 + 98, y0 + 8), "1 PM TODAY", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 98, y0 + 27), "FIRST SINCE 1961", font=F(SANS_B, 8), fill=(235, 220, 190))


def scene_chip(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(18, 60, 44))
    cx, cy = x0 + 40, (y0 + y1) // 2
    d.rectangle([cx - 18, cy - 18, cx + 18, cy + 18], fill=(225, 228, 235))
    for i in range(-2, 3):
        d.line([(cx - 26, cy + i * 8), (cx - 18, cy + i * 8)], fill=(225, 228, 235), width=2)
        d.line([(cx + 18, cy + i * 8), (cx + 26, cy + i * 8)], fill=(225, 228, 235), width=2)
        d.line([(cx + i * 8, cy - 26), (cx + i * 8, cy - 18)], fill=(225, 228, 235), width=2)
        d.line([(cx + i * 8, cy + 18), (cx + i * 8, cy + 26)], fill=(225, 228, 235), width=2)
    d.rectangle([cx - 9, cy - 9, cx + 9, cy + 9], fill=(28, 122, 54))
    d.text((x0 + 74, y0 + 8), "SOLE WITNESS", font=F(SANS_B, 10), fill=(255, 255, 255))
    d.text((x0 + 74, y0 + 22), "10:00 ET TODAY", font=F(SANS_B, 9), fill=(190, 235, 205))


def scene_tower(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(70, 62, 54))
    # tower
    tx = x0 + 30
    d.rectangle([tx, y0 + 8, tx + 22, y1], fill=(210, 200, 180))
    d.polygon([(tx + 4, y0 + 8), (tx + 11, y0 + 1), (tx + 18, y0 + 8)], fill=(210, 200, 180))
    for r in range(3):
        for c in range(2):
            d.rectangle([tx + 4 + c * 9, y0 + 14 + r * 10, tx + 10 + c * 9, y0 + 20 + r * 10],
                        fill=(90, 80, 66))
    # smoke plume
    for i in range(4):
        sx = tx + 40 + i * 16
        d.ellipse([sx - 11, y0 + 6 + i * 2, sx + 11, y0 + 26 + i * 2], fill=(130, 126, 120))
    d.rectangle([x0, y1 - 14, x0 + 92, y1], fill=RED)
    d.text((x0 + 5, y1 - 12), "BOOM IN OLAYA", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_ballot(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 236), outline=RULE)
    d.rectangle([x0 + 14, y0 + 20, x0 + 78, y1 - 6], fill=(120, 84, 48))
    d.rectangle([x0 + 24, y0 + 27, x0 + 68, y0 + 33], fill=INK)
    d.rectangle([x0 + 34, y0 + 6, x0 + 58, y0 + 29], fill=(255, 255, 255), outline=GREY)
    d.text((x0 + 88, y0 + 8), "850", font=F(DEJA_B, 24), fill=RED)
    d.text((x0 + 88, y0 + 36), "SEATS · VOTE TODAY", font=F(SANS_B, 8), fill=GREY)


def scene_handshake(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(22, 44, 120))
    # EU stars ring (left) + Mercosur-ish sun (right)
    cx, cy, r = x0 + 34, (y0 + y1) // 2, 17
    for k in range(12):
        a = k * math.pi / 6
        d.regular_polygon((cx + r * math.cos(a), cy + r * math.sin(a), 4), 5, fill=(250, 205, 40))
    sx, sy = x1 - 34, (y0 + y1) // 2
    d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(250, 205, 40))
    for k in range(8):
        a = k * math.pi / 4
        d.line([(sx + 14 * math.cos(a), sy + 14 * math.sin(a)),
                (sx + 20 * math.cos(a), sy + 20 * math.sin(a))], fill=(250, 205, 40), width=2)
    # link line
    mid = (y0 + y1) // 2
    d.line([(cx + 24, mid), (sx - 24, mid)], fill=(255, 255, 255), width=3)
    d.text((cx + 30, mid - 18), "TRADE COUNCIL", font=F(SANS_B, 9), fill=(255, 255, 255))


def scene_tanker(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(30, 58, 92))
    # tanker hull
    hy = y1 - 16
    d.polygon([(x0 + 12, hy), (x1 - 26, hy), (x1 - 38, hy + 10), (x0 + 20, hy + 10)], fill=(200, 60, 48))
    d.rectangle([x0 + 26, hy - 10, x1 - 58, hy], fill=(225, 228, 235))
    d.rectangle([x1 - 52, hy - 16, x1 - 36, hy], fill=(225, 228, 235))
    # mine
    mx, my = x1 - 22, hy + 4
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(20, 20, 24))
    for k in range(6):
        a = k * math.pi / 3
        d.line([(mx, my), (mx + 11 * math.cos(a), my + 11 * math.sin(a))], fill=(20, 20, 24), width=2)
    d.text((x0 + 30, y0 + 6), "BRENT ~$96", font=F(DEJA_B, 14), fill=(255, 255, 255))


def scene_flood(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(58, 66, 72))
    # rain
    for i in range(9):
        rx = x0 + 12 + i * ((x1 - x0 - 24) // 8)
        d.line([(rx, y0 + 4), (rx - 5, y0 + 18)], fill=(170, 190, 220), width=2)
    # tents in water
    wy = y1 - 12
    for i in range(3):
        tx = x0 + 16 + i * ((x1 - x0 - 40) // 3)
        d.polygon([(tx, wy), (tx + 18, wy - 18), (tx + 36, wy)], fill=(214, 196, 150))
    d.rectangle([x0, wy, x1, y1], fill=(70, 110, 150))
    d.rectangle([x0 + 28, y0, x0 + 132, y0 + 14], fill=RED)
    d.text((x0 + 33, y0 + 3), "20,000 TENTS FLOODED", font=F(SANS_B, 8), fill=(255, 255, 255))


def scene_thermo(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 236), outline=RULE)
    # thermometer
    tx = x0 + 30
    d.rectangle([tx - 5, y0 + 6, tx + 5, y1 - 16], fill=(255, 255, 255), outline=GREY)
    d.rectangle([tx - 3, y0 + 12, tx + 3, y1 - 16], fill=RED)
    d.ellipse([tx - 9, y1 - 20, tx + 9, y1 - 2], fill=RED)
    d.line([(tx + 5, y0 + 12), (tx + 16, y0 + 12)], fill=INK, width=2)
    d.text((x0 + 52, y0 + 6), "+2.05°C", font=F(DEJA_B, 19), fill=RED)
    d.text((x0 + 52, y0 + 30), "NOVEMBER · FIRST MONTH >2°C", font=F(SANS_B, 7.5), fill=GREY)


def scene_files(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(44, 50, 66))
    # document stack
    for i in range(3):
        ox, oy = x0 + 18 + i * 7, y0 + 10 + i * 5
        d.rectangle([ox, oy, ox + 52, oy + 34], fill=(240, 236, 224), outline=GREY)
        for r in range(3):
            d.line([(ox + 6, oy + 8 + r * 8), (ox + 44, oy + 8 + r * 8)], fill=(150, 150, 160), width=2)
    d.rectangle([x0 + 96, y0 + 10, x1 - 10, y0 + 32], fill=RED)
    d.text((x0 + 102, y0 + 15), "419–4", font=F(DEJA_B, 14), fill=(255, 255, 255))
    d.text((x0 + 96, y0 + 36), "TO TRUMP'S DESK", font=F(SANS_B, 8), fill=(255, 255, 255))


SCENES = {
    "train": scene_train, "skyline": scene_skyline, "spacecraft": scene_spacecraft,
    "sun": scene_sun, "gavel": scene_gavel, "chip": scene_chip, "tower": scene_tower,
    "ballot": scene_ballot, "handshake": scene_handshake, "tanker": scene_tanker,
    "flood": scene_flood, "thermo": scene_thermo, "files": scene_files,
}


# ---------------------------------------------------------------- panels
def panel(d, box, n, kicker, headline, summary, why, source, badge_label, scene, big=False):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(255, 255, 255), outline=RULE, width=1)
    sh = 80 if big else 50
    SCENES[scene](d, (x0 + 1, y0 + 1, x1 - 1, y0 + sh))
    num_chip(d, x0 + 15, y0 + 15, n)
    ty = y0 + sh + 4
    d.text((x0 + 8, ty), kicker, font=F(SANS_B, 10), fill=RED)
    ty += 13
    hf = F(SERIF_B, 17 if big else 14)
    for line in wrap(d, headline, hf, x1 - x0 - 14)[:2]:
        d.text((x0 + 8, ty), line, font=hf, fill=INK)
        ty += 20 if big else 16
    sf = F(SANS, 11 if big else 10)
    for line in wrap(d, summary, sf, x1 - x0 - 14)[:2]:
        d.text((x0 + 8, ty), line, font=sf, fill=(52, 52, 60))
        ty += 13
    if why:
        for line in wrap(d, "WHY IT MATTERS: " + why, F(SANS_I, 10), x1 - x0 - 14)[:1]:
            d.text((x0 + 8, ty), line, font=F(SANS_I, 10), fill=(80, 80, 90))
            ty += 13
    d.text((x0 + 8, y1 - 15), "SOURCE: " + source, font=F(SANS, 9), fill=GREY)
    bw = d.textlength(badge_label, font=F(SANS_B, 10)) + 12
    badge(d, x1 - bw - 6, y1 - 20, badge_label)


# ---------------------------------------------------------------- map
# crude continent blobs in a 300x150 box, pins at (lon, lat)-ish positions
CONTINENTS = [
    [(8, 30), (46, 18), (78, 26), (84, 48), (66, 66), (50, 62), (40, 84), (30, 70), (16, 54)],
    [(52, 84), (66, 78), (76, 96), (68, 124), (58, 118), (52, 100)],
    [(138, 30), (158, 22), (172, 30), (168, 46), (152, 50), (142, 44)],
    [(146, 56), (172, 52), (186, 74), (176, 104), (160, 100), (150, 78)],
    [(178, 24), (232, 16), (268, 30), (260, 56), (236, 74), (214, 66), (196, 78), (184, 52)],
    [(238, 96), (268, 92), (278, 110), (258, 122), (240, 112)],
]
PINS = {  # story number -> (x, y) inside map box
    1: (252, 40),   # Beijing
    2: (168, 30),   # Kyiv
    3: (150, 92),   # Clipper, west of Africa
    4: (262, 112),  # Sydney
    5: (56, 52),    # Fort Hood
    6: (74, 44),    # Washington (Huang)
    7: (190, 58),   # Riyadh
    8: (218, 58),   # New Delhi
    9: (66, 118),   # Montevideo
    10: (200, 50),  # Hormuz
    11: (182, 46),  # Gaza
    12: (148, 36),  # Geneva (climate)
    13: (80, 54),   # Washington (Epstein bill)
}


def world_map(d, box):
    x0, y0, x1, y1 = box
    d.text((x0, y0), "WHERE IT HAPPENED — PINS 1-13", font=F(SANS_B, 10), fill=INK)
    my = y0 + 16
    sc = (x1 - x0) / 300.0
    for poly in CONTINENTS:
        pts = [(x0 + px * sc, my + py) for px, py in poly]
        d.polygon(pts, fill=(196, 200, 172), outline=(150, 152, 130))
    for n, (px, py) in PINS.items():
        cx, cy = x0 + px * sc, my + py
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED)
        f = F(DEJA_B, 9)
        t = str(n)
        tw = d.textlength(t, font=f)
        d.text((cx - tw / 2, cy - 6), t, font=f, fill=(255, 255, 255))


# ---------------------------------------------------------------- compose
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16  # margin
    total_stories = len(LEADS) + len(PANELS) + len(BRIEFS)
    regions = {}
    sources = set()
    for s in LEADS:
        regions[s[7]] = regions.get(s[7], 0) + 1
        sources.add(s[4])
    for s in PANELS:
        regions[s[6]] = regions.get(s[6], 0) + 1
        sources.add(s[3])
    for s in BRIEFS:
        regions[s[3]] = regions.get(s[3], 0) + 1
        sources.add(s[2])

    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    d.text((M, 5), "THE WORLD IN ONE DAY", font=F(SANS_B, 13), fill=(255, 255, 255))
    strip = (f"{total_stories} STORIES · {len(regions)} REGIONS · {len(sources)} SOURCES · "
             f"EVERY ONE FIRST REPORTED THU 3 DEC 2026")
    d.text((W - M - d.textlength(strip, font=F(SANS_B, 11)), 6), strip,
           font=F(SANS_B, 11), fill=(255, 255, 255))

    # masthead
    mast = "Thursday 3 December 2026"
    mf = F(SERIF_B, 58)
    d.text(((W - d.textlength(mast, font=mf)) / 2, 28), mast, font=mf, fill=INK)
    stand = ("Kim heads home from Beijing, Russian strikes kill 25 in Ukraine, and Europa "
             "Clipper swings past Earth on its way to Jupiter.")
    d.text(((W - d.textlength(stand, font=F(SERIF, 15))) / 2, 94), stand,
           font=F(SERIF, 15), fill=(60, 60, 68))

    # numbers strip
    ny = 118
    nw = (W - 2 * M) // 6
    for i, (big, small) in enumerate(NUMBERS):
        bx = M + i * nw
        d.rectangle([bx + 2, ny, bx + nw - 2, ny + 50], outline=RULE, fill=CREAM)
        d.text((bx + 10, ny + 5), big, font=F(DEJA_B, 23), fill=RED)
        d.text((bx + 10, ny + 34), small, font=F(SANS, 10), fill=GREY)

    # region chips
    cy = ny + 58
    chip_colors = [(16, 34, 74), (178, 32, 40), (28, 122, 54), (154, 92, 16),
                   (110, 52, 140), (16, 110, 120), (120, 60, 30), (60, 90, 160), (90, 90, 90),
                   (140, 40, 90), (40, 100, 60)]
    items = sorted(regions.items(), key=lambda kv: -kv[1])
    cw = (W - 2 * M) // len(items)
    for i, (name, cnt) in enumerate(items):
        bx = M + i * cw
        d.rectangle([bx + 1, cy, bx + cw - 1, cy + 19], fill=chip_colors[i % len(chip_colors)])
        t = f"{name} {cnt}"
        d.text((bx + (cw - d.textlength(t, font=F(SANS_B, 10))) / 2, cy + 4), t,
               font=F(SANS_B, 10), fill=(255, 255, 255))

    # timeline
    ty = cy + 25
    d.rectangle([M, ty, W - M, ty + 19], fill=(238, 232, 216))
    d.text((M + 6, ty + 4), "THE DAY IN UTC", font=F(SANS_B, 11), fill=RED)
    tx = M + 118
    for t, what in TIMELINE:
        seg = f"{t} {what}"
        d.text((tx, ty + 4), seg, font=F(SANS, 10), fill=INK)
        tx += d.textlength(seg, font=F(SANS, 10)) + 10

    # leads
    ly = ty + 25
    lw = (W - 2 * M - 12) // 3
    for i, s in enumerate(LEADS):
        bx = M + i * (lw + 6)
        panel(d, (bx, ly, bx + lw, ly + 192), i + 1, s[0], s[1], s[2], s[3], s[4], s[5], s[6], big=True)

    # panel rows
    py = ly + 198
    pw = (W - 2 * M - 24) // 5
    for row in range(2):
        for col in range(5):
            s = PANELS[row * 5 + col]
            bx = M + col * (pw + 6)
            panel(d, (bx, py, bx + pw, py + 146), 4 + row * 5 + col,
                  s[0], s[1], s[2], None, s[3], s[4], s[5])
        py += 152

    # map + briefs
    by = py + 2
    world_map(d, (M, by, M + 270, by + 190))
    bx0 = M + 282
    d.text((bx0, by), f"ALSO ON THURSDAY 3 DECEMBER — {len(BRIEFS)} MORE STORIES",
           font=F(SANS_B, 12), fill=INK)
    cols = 3
    per = (len(BRIEFS) + cols - 1) // cols
    colw = (W - M - bx0) // cols
    bf = F(SANS, 9.25)
    for i, (place, text, src, _reg) in enumerate(BRIEFS):
        c, r = divmod(i, per)
        x = bx0 + c * colw
        y = by + 20 + r * 13.5
        line = f"{14 + i}. {place} — {text} — {src}"
        if d.textlength(line, font=bf) > colw - 6:
            line = f"{14 + i}. {place} — {text}"
        while d.textlength(line, font=bf) > colw - 6 and len(line) > 20:
            line = line[:-2]
        if line != f"{14 + i}. {place} — {text} — {src}" and line != f"{14 + i}. {place} — {text}":
            line = line.rstrip(" —") + "…"
        d.text((x, y), line, font=bf, fill=(40, 40, 48))

    # date check footer
    dy = by + 178
    d.rectangle([M, dy, W - M, dy + 74], outline=RED, width=2, fill=(252, 244, 238))
    d.text((M + 8, dy + 4), "DATE CHECK — THESE ARE NOT 3 DECEMBER, SO THEY ARE LEFT OUT",
           font=F(SANS_B, 11), fill=RED)
    per_col = (len(EXCLUDED) + 2) // 3
    for i, e in enumerate(EXCLUDED):
        c, r = divmod(i, per_col)
        x = M + 10 + c * ((W - 2 * M) // 3)
        d.text((x, dy + 20 + r * 11), "× " + e, font=F(SANS, 9), fill=(90, 40, 40))

    # legend + colophon
    gy = dy + 80
    d.text((M, gy), "HOW SURE: OFFICIAL = an authority's own word · CONFIRMED = wire or two sources · "
                    "REPORTED = one named outlet · CLAIM = one side's account · ONGOING = still unfolding",
           font=F(SANS, 9.5), fill=GREY)
    d.text((M, gy + 13), "Every story here happened or was first reported on Thursday 3 December 2026. "
                         "Sources are named on each story. Scenes are original drawings, not photographs.",
           font=F(SANS_I, 10), fill=(70, 70, 78))
    foot = f"THE WORLD IN ONE DAY · THU 3 DEC 2026 · {total_stories} STORIES · {len(regions)} REGIONS"
    d.text(((W - d.textlength(foot, font=F(SANS_B, 10))) / 2, gy + 27), foot,
           font=F(SANS_B, 10), fill=NAVY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
