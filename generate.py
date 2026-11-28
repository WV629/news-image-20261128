#!/usr/bin/env python3
"""Draw the Saturday 28 November 2026 world-news poster (1024x1024).

Layout follows the champion broadsheet the 22/23/24/25 Nov post-mortems
converged on: a date masthead, a red headline strip, a UTC timeline,
three hero stories with big flat scenes across the top half, a THE DAY
IN NUMBERS band, region pills, ten mid cards in two rows of five (each
with its own large visual panel and a credibility tag), twenty-three
one-line briefs beside a world map with numbered pins, a DATE CHECK
strip and a HOW SURE legend. 36 stories, 11 regions, all dated
Saturday 28 November 2026 (happened or first reported that day) with a
source on each. Stories first reported Fri 27 Nov or earlier - the NZ
final count, the Black Friday Adobe forecast, the Thanksgiving storm,
Quebec Bill 21, the Sanofi-Insmed deal, the bid to kill al-Hayya's
son - are listed in DATE CHECK and appear nowhere else in the image.
Pure Pillow, no network, byte-identical on every run.
"""
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = (1024, 1024)
C = {
    "paper": (248, 244, 236), "ink": (24, 24, 24), "red": (186, 16, 28),
    "navy": (18, 32, 60), "teal": (13, 110, 102), "gold": (176, 84, 8),
    "grey": (104, 99, 88), "line": (208, 201, 186), "card": (255, 255, 255),
    "body": (60, 58, 52),
}
TAGC = {"CONFIRMED": (18, 110, 60), "OFFICIAL": (18, 60, 110),
        "REPORTED": (150, 110, 10), "CLAIM": (170, 60, 30)}

SERIF = ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
SAN_B = ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
SAN_R = ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def load_font(bold, size, serif=False):
    for path in (SERIF if serif else SAN_B if bold else SAN_R):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


def fit(draw, text, fnt, width, limit):
    """Wrap text greedily to at most `limit` lines, ellipsising the tail."""
    out, rest = [], text.split()
    while rest and len(out) < limit:
        line, i = "", 0
        while i < len(rest):
            cand = (line + " " + rest[i]).strip()
            if draw.textlength(cand, font=fnt) <= width:
                line, i = cand, i + 1
            else:
                break
        if not line:
            line, i = rest[0], 1
        out.append(line)
        rest = rest[i:]
    if rest and out:
        tail = out[-1]
        while tail and draw.textlength(tail + " ...", font=fnt) > width:
            tail = tail.rsplit(" ", 1)[0] if " " in tail else ""
        out[-1] = (tail + " ...") if tail else "..."
    return out


def tag(draw, x, y, label):
    fnt = load_font(True, 10)
    w = draw.textlength(label, font=fnt) + 10
    draw.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=TAGC[label])
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))


def marker(draw, x, y, n):
    draw.ellipse([x - 8, y - 8, x + 8, y + 8], fill=C["red"],
                 outline=(255, 255, 255), width=2)
    fnt = load_font(True, 10)
    s = str(n)
    draw.text((x - draw.textlength(s, font=fnt) / 2, y - 6), s, font=fnt,
              fill=(255, 255, 255))


# ---------------------------------------------------------------- stories
# (number, place, region, tag, source, headline, body, art, big number)
# regions: NA North America, SA Latin America, EU Europe, ME Middle East,
# AF Africa, SAS South Asia, EA East Asia, SEA Southeast Asia, OC Oceania,
# CA Central Asia, CAR Caribbean
HEROES = [
    (1, "KUNAR, AFGHANISTAN", "CA", "CONFIRMED", "AP / Reuters",
     "SCHOOL BLAST KILLS 7, HURTS 97",
     "Explosives depot beside a middle school blows up; seven pupils dead, 97 hurt.",
     "blast", "7 DEAD"),
    (2, "TAIWAN", "EA", "CONFIRMED", "Reuters / AP",
     "TAIWAN VOTES AS CHINA SENDS 33 JETS",
     "Local elections in 22 cities and counties; 33 warplanes and 8 warships circle the island.",
     "ballot", "33"),
    (3, "MELBOURNE", "OC", "CONFIRMED", "AP / Reuters",
     "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "Liberals sweep the state election; Jess Wilson to be the first elected female premier.",
     "podium", "12 YRS"),
]

NUMBERS = [
    ("1,246", "drones Russia\nsays it downed"),
    ("33", "Chinese warplanes\naround Taiwan"),
    ("\u20ac556B", "Germany's record\n2027 budget"),
    ("123", "Shakahola cult\ndeaths in verdict"),
    ("7", "students killed\nin Kunar blast"),
    ("97", "injured in\nKunar blast"),
]

CARDS = [
    (4, "RIYADH", "ME", "REPORTED", "Reuters",
     "HOUTHI MISSILE DOWNED OVER RIYADH",
     "Saudi defences kill a cruise missile aimed at the capital; third weapon type in 72 hours.",
     "missile", "3RD"),
    (5, "KYIV", "EU", "REPORTED", "Reuters",
     "KYIV OFFERS BLACK SEA CEASEFIRE",
     "Russia claims 1,246 drones downed overnight; Kyiv offers a grain corridor truce.",
     "radar", "1,246"),
    (6, "GAZA CITY", "ME", "CONFIRMED", "MSF / Reuters",
     "ISRAEL ADMITS STRIKE KILLED TWO MSF STAFF",
     "Army confirms the Gaza City strike that killed two aid workers outside a clinic.",
     "shield", "2"),
    (7, "BERLIN", "EU", "OFFICIAL", "Reuters",
     "GERMANY PASSES RECORD \u20ac556BN BUDGET",
     "Bundestag votes 317-260; \u20ac210.4bn in new borrowing, the second-highest since WWII.",
     "chart", "\u20ac556B"),
    (8, "MOMBASA", "AF", "CONFIRMED", "Reuters",
     "CULT LEADER GUILTY OVER 123 DEATHS",
     "Mackenzie convicted of manslaughter in the Shakahola fasting deaths.",
     "court", "123"),
    (9, "GULF OF OMAN", "ME", "REPORTED", "Reuters",
     "US DISABLES SHIP IN IRAN BLOCKADE",
     "US forces stop the Palau-flagged Pacific Archer over an alleged blockade breach.",
     "sea", "SHIP"),
    (10, "MADRID", "EU", "REPORTED", "Reuters",
     "SPAIN VOTES SUNDAY; PP LEADS POLLS",
     "Snap election: conservatives ahead of S\u00e1nchez's Socialists, Vox third.",
     "vote", "PP"),
    (11, "CHRISTCHURCH", "OC", "CONFIRMED", "The Hindu",
     "INDIA CRUMBLE TO 116/6 IN 2ND TEST",
     "Jamieson and Duffy run riot on day two; India six down at stumps.",
     "bat", "116/6"),
    (12, "NEW DELHI", "SAS", "REPORTED", "The Hindu",
     "DELIMITATION ROW: 'ESCAPE PLAN'",
     "Rahul Gandhi attacks the 850-seat Lok Sabha expansion plan.",
     "down", "850"),
    (13, "JERUSALEM", "ME", "REPORTED", "WION",
     "NETANYAHU OFFERS ROTATING PREMIERSHIP",
     "Proposes Eisenkot goes first in a rotation deal to form a government.",
     "podium", "DEAL"),
]

# (text, source, region)
BRIEFS = [
    ("Peru helicopter crash kills 8 in VRAEM valley.", "One Turn", "SA"),
    ("Uganda begins Africa's first mRNA Ebola vaccine trial.", "One Turn", "AF"),
    ("UK pensions dept confirms cyber attack.", "WION", "EU"),
    ("Argentina bid to halt Falklands oil drilling rejected.", "WION", "SA"),
    ("Kamchatka hit by 6.7-magnitude quake.", "Wire", "EA"),
    ("Sudan RSF kills at least 19 in Blue Nile drone attacks.", "Corridor Brief", "AF"),
    ("Taipei mayor Chiang Wan-an wins re-election.", "WION", "EA"),
    ("Albania protesters clash with police in Tirana.", "WION", "EU"),
    ("Malaysia PM postpones Dhaka visit.", "WION", "SEA"),
    ("INDIA bloc to oppose delimitation bill in Parliament.", "The Hindu", "SAS"),
    ("DMK backs revised delimitation bill; Stalin hails win.", "WION", "SAS"),
    ("27 Bangladeshi nationals deported from Gurugram.", "The Hindu", "SAS"),
    ("Pro-Palestine protesters unfurl flag at Selfridges.", "Al Jazeera", "EU"),
    ("Zelensky urges US to press Russia; questions 'friend' line.", "The Hindu", "EU"),
    ("Tata Sons files caveats after court refuses trusts relief.", "The Hindu", "SAS"),
    ("Iraq fortifies Hawizeh Marshes border with Iran.", "WION", "ME"),
    ("Ukraine brings home 9 children from occupied areas.", "Wire", "EU"),
    ("Canada-US trade talks intensify; Carney reports progress.", "Corridor Brief", "NA"),
    ("Sheinbaum: US won't strike Mexico.", "Corridor Brief", "NA"),
    ("Hamas: continued Gaza killings unacceptable under ceasefire.", "Wire", "ME"),
    ("Israeli strikes hit southern Lebanon.", "Wire", "ME"),
    ("Haiti hails Bukele as his troops fight gangs.", "NYT", "CAR"),
    ("Russia halts buckwheat exports for six months.", "Wire", "EA"),
]

REGIONS = [("N AMERICA", "NA"), ("S AMERICA", "SA"), ("EUROPE", "EU"),
           ("M EAST", "ME"), ("AFRICA", "AF"), ("S ASIA", "SAS"),
           ("E ASIA", "EA"), ("SE ASIA", "SEA"), ("OCEANIA", "OC"),
           ("C ASIA", "CA"), ("CARIBBEAN", "CAR")]

DATECHECK = [
    ("NZ final count: coalition loses majority", "Fri 27 Nov"),
    ("Black Friday: Adobe forecasts $12.9bn", "Fri 27 Nov"),
    ("Thanksgiving storm cuts power to 724,000", "Fri 27 Nov"),
    ("Canada upholds Quebec Bill 21", "Fri 27 Nov"),
    ("Sanofi to buy Insmed for $41bn", "Tue 24 Nov"),
    ("Hamas: bid to kill al-Hayya's son", "Fri 27 Nov"),
]

PINS = {1: (216, 38), 2: (268, 50), 3: (284, 88), 4: (194, 50),
        5: (168, 18), 6: (176, 58), 7: (158, 16), 8: (172, 78),
        9: (212, 60), 10: (138, 32), 11: (294, 102), 12: (232, 48),
        13: (200, 34)}


# ------------------------------------------------------------------- art
def scene(draw, box, kind, big, bg):
    """Flat illustration for a hero card: motif plus a big word/number."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    cx = (x0 + x1) // 2
    white = (255, 255, 255)
    if kind == "blast":
        draw.ellipse([cx - 26, y0 + 34, cx + 26, y0 + 84], fill=(250, 190, 40))
        for dx, dy, ln in ((-52, -6, 26), (52, -6, 26), (-38, 12, 20),
                           (38, 12, 20), (0, -18, 26)):
            draw.line([cx + dx, y0 + 56 + dy, cx + dx, y0 + 56 + dy - ln],
                      fill=white, width=4)
        draw.ellipse([cx - 12, y0 + 50, cx + 12, y0 + 74], fill=(240, 90, 20))
        for px, py in ((x0 + 20, y0 + 14), (x1 - 28, y0 + 18), (x0 + 56, y0 + 26)):
            draw.ellipse([px, py, px + 5, py + 5], fill=white)
    elif kind == "ballot":
        draw.rectangle([cx - 40, y0 + 40, cx + 40, y0 + 84], fill=white)
        draw.rectangle([cx - 48, y0 + 32, cx + 48, y0 + 42], fill=(240, 240, 240))
        draw.rectangle([cx - 12, y0 + 34, cx + 12, y0 + 40], fill=bg)
        draw.polygon([(cx - 52, y0 + 8), (cx - 30, y0 + 8), (cx - 30, y0 + 34),
                      (cx - 52, y0 + 34)], fill=white)
        draw.polygon([(cx - 46, y0 + 22), (cx - 40, y0 + 28), (cx - 32, y0 + 16)],
                     fill=(18, 110, 60))
        draw.ellipse([x0 + 16, y0 + 12, x0 + 40, y0 + 36], fill=(255, 210, 90))
        draw.ellipse([x1 - 40, y0 + 10, x1 - 16, y0 + 34], fill=white)
    elif kind == "podium":
        for bx, bh, shade in ((x0 + 30, 40, (255, 210, 90)),
                              (cx - 22, 58, white),
                              (x1 - 74, 30, (200, 210, 225))):
            draw.rectangle([bx, y0 + 84 - bh, bx + 44, y0 + 84], fill=shade)
        draw.ellipse([cx - 14, y0 + 8, cx + 14, y0 + 36], fill=(255, 210, 90))
        draw.polygon([(cx - 22, y0 + 22), (cx + 22, y0 + 22), (cx, y0 + 40)],
                     fill=(255, 210, 90))
    elif kind == "night":
        draw.rectangle([x0, y1 - 30, x1, y1], fill=(10, 16, 34))
        for bx, bh in ((x0 + 18, 44), (x0 + 66, 58), (x0 + 118, 40),
                       (x0 + 168, 52), (x0 + 218, 46), (x0 + 262, 36)):
            draw.rectangle([bx, y1 - 30 - bh, bx + 36, y1 - 30], fill=(40, 48, 70))
        draw.ellipse([cx - 30, y0 + 30, cx + 30, y0 + 84], fill=(240, 90, 20))
        draw.ellipse([cx - 16, y0 + 46, cx + 16, y0 + 84], fill=(250, 190, 40))
        for px, py in ((x0 + 22, y0 + 12), (x1 - 30, y0 + 16), (x0 + 60, y0 + 24),
                       (cx + 60, y0 + 10)):
            draw.ellipse([px, py, px + 4, py + 4], fill=white)
    size = 30
    while size > 14 and draw.textlength(big, font=load_font(True, size)) > (x1 - x0) - 16:
        size -= 2
    fnt = load_font(True, size)
    tw = draw.textlength(big, font=fnt)
    tx = x1 - tw - 10
    dark = tuple(max(0, v - 45) for v in bg)
    draw.rounded_rectangle([tx - 8, y1 - 44, x1 - 4, y1 - 6], radius=6, fill=dark)
    draw.text((tx, y1 - 40), big, font=fnt, fill=white)


def panel(draw, box, kind, big, bg):
    """Big visual panel for a mid card: motif plus a big word/number."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=bg)
    cx = (x0 + x1) // 2
    white = (255, 255, 255)
    if kind in ("sea", "oil"):
        for yy in (y0 + 22, y0 + 38, y0 + 54):
            draw.arc([x0 + 14, yy - 10, x1 - 14, yy + 16], 0, 180,
                     fill=white, width=3)
        draw.polygon([(cx - 34, y0 + 10), (cx + 34, y0 + 10), (cx, y0 + 34)],
                     fill=white)
    elif kind == "chess":
        for i in range(5):
            for j in range(3):
                if (i + j) % 2 == 0:
                    draw.rectangle([x0 + 12 + i * 16, y0 + 10 + j * 16,
                                    x0 + 28 + i * 16, y0 + 26 + j * 16],
                                   fill=white)
        draw.ellipse([cx + 20, y0 + 12, cx + 40, y0 + 32], fill=white)
    elif kind == "missile":
        draw.polygon([(cx - 6, y0 + 6), (cx + 6, y0 + 6), (cx, y0 + 26)],
                     fill=white)
        draw.rectangle([cx - 6, y0 + 26, cx + 6, y0 + 48], fill=white)
    elif kind == "court":
        for xx in (x0 + 18, cx - 4, x1 - 34):
            draw.rectangle([xx, y0 + 14, xx + 14, y0 + 44], fill=white)
        draw.rectangle([x0 + 10, y0 + 44, x1 - 10, y0 + 50], fill=white)
    elif kind in ("jet", "radar"):
        draw.polygon([(x0 + 20, y0 + 38), (x1 - 30, y0 + 26), (x1 - 14, y0 + 32),
                      (x1 - 30, y0 + 38), (x0 + 20, y0 + 44)], fill=white)
        draw.polygon([(cx - 10, y0 + 14), (cx + 6, y0 + 14), (cx + 2, y0 + 34),
                      (cx - 14, y0 + 34)], fill=white)
        draw.polygon([(cx + 8, y0 + 40), (cx + 22, y0 + 40), (cx + 16, y0 + 52),
                      (cx + 4, y0 + 52)], fill=white)
    elif kind == "down":
        draw.line([x0 + 18, y0 + 16, cx, y0 + 34, x1 - 18, y0 + 52],
                  fill=white, width=5)
        draw.polygon([(x1 - 18, y0 + 52), (x1 - 34, y0 + 46), (x1 - 30, y0 + 60)],
                     fill=white)
    elif kind == "chart":
        draw.line([x0 + 16, y0 + 52, x0 + 60, y0 + 36, x0 + 104, y0 + 42,
                   x0 + 148, y0 + 22], fill=white, width=5)
        draw.polygon([(x0 + 148, y0 + 22), (x0 + 160, y0 + 22), (x0 + 148, y0 + 34)],
                     fill=white)
    elif kind == "storm":
        draw.ellipse([cx - 34, y0 + 12, cx + 10, y0 + 40], fill=white)
        draw.ellipse([cx - 10, y0 + 6, cx + 34, y0 + 34], fill=white)
        draw.polygon([(cx - 6, y0 + 36), (cx + 8, y0 + 36), (cx - 2, y0 + 52),
                      (cx + 12, y0 + 52), (cx - 8, y0 + 74), (cx + 2, y0 + 52),
                      (cx - 10, y0 + 52)], fill=(255, 210, 90))
    elif kind == "shield":
        draw.polygon([(cx, y0 + 8), (cx + 26, y0 + 18), (cx + 26, y0 + 44),
                      (cx, y0 + 62), (cx - 26, y0 + 44), (cx - 26, y0 + 18)],
                     fill=white)
        draw.line([cx - 12, y0 + 34, cx - 4, y0 + 44, cx + 14, y0 + 24],
                  fill=bg, width=4)
    elif kind == "bat":
        draw.rectangle([cx - 24, y0 + 10, cx - 8, y0 + 52], fill=white)
        draw.rectangle([cx - 22, y0 + 52, cx - 10, y0 + 66], fill=white)
        draw.ellipse([cx + 12, y0 + 14, cx + 34, y0 + 36], fill=(255, 210, 90))
    elif kind == "vote":
        draw.rectangle([cx - 30, y0 + 26, cx + 30, y0 + 62], fill=white)
        draw.rectangle([cx - 36, y0 + 20, cx + 36, y0 + 28], fill=(240, 240, 240))
        draw.rectangle([cx - 9, y0 + 22, cx + 9, y0 + 26], fill=bg)
        draw.polygon([(cx - 40, y0 + 8), (cx - 24, y0 + 8), (cx - 24, y0 + 24),
                      (cx - 40, y0 + 24)], fill=white)
        draw.polygon([(cx - 36, y0 + 16), (cx - 32, y0 + 20), (cx - 26, y0 + 10)],
                     fill=(18, 110, 60))
    elif kind == "podium":
        for bx, bh, shade in ((x0 + 22, 30, (255, 210, 90)),
                              (cx - 17, 44, white),
                              (x1 - 56, 22, (200, 210, 225))):
            draw.rectangle([bx, y0 + 62 - bh, bx + 34, y0 + 62], fill=shade)
    size = 30
    while size > 14 and draw.textlength(big, font=load_font(True, size)) > (x1 - x0) - 16:
        size -= 2
    fnt = load_font(True, size)
    tw = draw.textlength(big, font=fnt)
    tx = x1 - tw - 8
    dark = tuple(max(0, v - 45) for v in bg)
    draw.rounded_rectangle([tx - 6, y1 - size - 12, x1 - 2, y1 - 4], radius=5,
                           fill=dark)
    draw.text((tx, y1 - size - 8), big, font=fnt, fill=white)


# ------------------------------------------------------------------ build
def build():
    im = Image.new("RGB", SIZE, C["paper"])
    draw = ImageDraw.Draw(im)
    mx = 24
    # masthead
    draw.text((mx, 14), "SATURDAY 28 NOVEMBER 2026",
              font=load_font(True, 40, serif=True), fill=C["ink"])
    draw.text((mx, 60), "THE WORLD IN ONE PAGE  \u00b7  36 dated stories  \u00b7  11 regions",
              font=load_font(True, 15), fill=C["grey"])
    draw.text((SIZE[0] - mx - 150, 22), "ONE DAY.",
              font=load_font(True, 26, serif=True), fill=C["red"])
    draw.text((SIZE[0] - mx - 150, 52), "EVERY REGION.",
              font=load_font(True, 15), fill=C["ink"])
    draw.line([mx, 84, SIZE[0] - mx, 84], fill=C["ink"], width=2)
    # red headline strip
    draw.rectangle([mx, 90, SIZE[0] - mx, 114], fill=C["red"])
    strip = ("1  SCHOOL BLAST KILLS 7 IN KUNAR   \u2022   2  TAIWAN VOTES AS CHINA SENDS 33 JETS"
             "   \u2022   3  LABOR LOSES VICTORIA AFTER 12 YEARS")
    draw.text((mx + 10, 97), strip, font=load_font(True, 15), fill=(255, 255, 255))
    # UTC timeline
    draw.text((mx, 120), "SATURDAY UTC", font=load_font(True, 11), fill=C["red"])
    draw.line([mx + 108, 128, SIZE[0] - mx, 128], fill=C["line"], width=2)
    marks = [("01:00", "1,246 drones downed"), ("06:00", "Taiwan polls open"),
             ("11:00", "Kunar blast reported"), ("14:00", "Germany budget passes"),
             ("18:00", "Victoria result called"), ("24:00", "Day ends")]
    step = (SIZE[0] - 2 * mx - 108) / 5
    for i, (when, what) in enumerate(marks):
        x = mx + 108 + i * step
        draw.ellipse([x - 3, 125, x + 3, 131], fill=C["red"])
        tw = draw.textlength(when, font=load_font(True, 9))
        tx = min(max(x - tw / 2, mx + 108), SIZE[0] - mx - tw)
        draw.text((tx, 114), when, font=load_font(True, 9), fill=C["ink"])
        lw = draw.textlength(what, font=load_font(False, 9))
        lx = min(max(x - lw / 2, mx + 108), SIZE[0] - mx - lw)
        draw.text((lx, 132), what, font=load_font(False, 9), fill=C["grey"])
    # heroes: three across the top half
    hy, hh = 142, 194
    hw = (SIZE[0] - 2 * mx - 2 * 12) // 3
    bgs = [C["navy"], C["teal"], C["gold"]]
    for i, (n, place, region, badge, src, head, body, art, big) in enumerate(HEROES):
        x0 = mx + i * (hw + 12)
        x1 = x0 + hw
        draw.rounded_rectangle([x0, hy, x1, hy + hh], radius=8, fill=C["card"],
                               outline=C["line"], width=1)
        scene(draw, (x0 + 1, hy + 1, x1 - 1, hy + 84), art, big, bgs[i])
        marker(draw, x0 + 16, hy + 16, n)
        draw.text((x0 + 10, hy + 90), place, font=load_font(True, 11), fill=C["red"])
        for j, ln in enumerate(fit(draw, head, load_font(True, 17), hw - 20, 2)):
            draw.text((x0 + 10, hy + 104 + j * 20), ln, font=load_font(True, 17),
                      fill=C["ink"])
        for j, ln in enumerate(fit(draw, body, load_font(False, 12.5), hw - 20, 2)):
            draw.text((x0 + 10, hy + 142 + j * 15), ln, font=load_font(False, 12.5),
                      fill=C["body"])
        draw.text((x0 + 10, hy + hh - 16), src, font=load_font(False, 10),
                  fill=C["grey"])
        tag(draw, x1 - 78, hy + hh - 18, badge)
    # numbers band
    ny = 344
    draw.rectangle([mx, ny, SIZE[0] - mx, ny + 48], fill=C["navy"])
    draw.text((mx + 12, ny + 7), "THE DAY\nIN NUMBERS", font=load_font(True, 12),
              fill=(255, 255, 255))
    seg = (SIZE[0] - 2 * mx - 150) // 6
    for i, (num, cap) in enumerate(NUMBERS):
        x = mx + 150 + i * seg
        draw.text((x, ny + 2), num, font=load_font(True, 24), fill=(255, 210, 90))
        for j, ln in enumerate(cap.split("\n")):
            draw.text((x, ny + 27 + j * 10), ln, font=load_font(False, 9.5),
                      fill=(220, 225, 235))
        if i:
            draw.line([x - 8, ny + 7, x - 8, ny + 41], fill=(90, 105, 130), width=1)
    # region pills
    counts = {}
    for story in HEROES + CARDS:
        counts[story[2]] = counts.get(story[2], 0) + 1
    for _, _, region in BRIEFS:
        counts[region] = counts.get(region, 0) + 1
    px, py = mx, 400
    for name, code in REGIONS:
        label = f"{name} {counts.get(code, 0)}"
        fnt = load_font(True, 10)
        w = draw.textlength(label, font=fnt) + 14
        draw.rounded_rectangle([px, py, px + w, py + 20], radius=10,
                               fill=(255, 255, 255), outline=C["line"], width=1)
        draw.text((px + 7, py + 4), label, font=fnt, fill=C["ink"])
        px += w + 6
    # mid cards: two rows of five
    gy, gh = 428, 171
    cw = (SIZE[0] - 2 * mx - 4 * 10) // 5
    cols = [C["navy"], C["teal"], C["gold"], (120, 40, 90), (40, 90, 120),
            (90, 90, 40), (150, 60, 20), (30, 90, 60), (100, 30, 60), (60, 60, 120)]
    for i, (n, place, region, badge, src, head, body, art, big) in enumerate(CARDS):
        row, col = divmod(i, 5)
        x0 = mx + col * (cw + 10)
        y0 = gy + row * (gh + 8)
        x1, y1 = x0 + cw, y0 + gh
        draw.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=C["card"],
                               outline=C["line"], width=1)
        panel(draw, (x0 + 1, y0 + 1, x1 - 1, y0 + 84), art, big, cols[i])
        marker(draw, x0 + 13, y0 + 13, n)
        for j, ln in enumerate(fit(draw, head, load_font(True, 11.5), cw - 16, 2)):
            draw.text((x0 + 8, y0 + 90 + j * 14), ln, font=load_font(True, 11.5),
                      fill=C["ink"])
        for j, ln in enumerate(fit(draw, body, load_font(False, 10), cw - 16, 2)):
            draw.text((x0 + 8, y0 + 120 + j * 12), ln, font=load_font(False, 10),
                      fill=C["body"])
        draw.text((x0 + 8, y1 - 13), src, font=load_font(False, 9), fill=C["grey"])
        tag(draw, x1 - 80, y1 - 14, badge)
    # bottom band: map and date check left, briefs right
    by = 786
    draw.text((mx, by), "WHERE IT HAPPENED", font=load_font(True, 12), fill=C["navy"])
    mapx, mapy, mapw, maph = mx, by + 20, 306, 124
    draw.rounded_rectangle([mapx, mapy, mapx + mapw, mapy + maph], radius=6,
                           fill=(205, 225, 238), outline=C["line"], width=1)
    land = (150, 175, 140)
    draw.polygon([(mapx + 16, mapy + 22), (mapx + 84, mapy + 16), (mapx + 92, mapy + 34),
                  (mapx + 66, mapy + 48), (mapx + 32, mapy + 46), (mapx + 14, mapy + 34)],
                 fill=land)
    draw.polygon([(mapx + 82, mapy + 52), (mapx + 104, mapy + 50), (mapx + 110, mapy + 68),
                  (mapx + 96, mapy + 74), (mapx + 84, mapy + 62)], fill=land)
    draw.polygon([(mapx + 146, mapy + 16), (mapx + 176, mapy + 14), (mapx + 182, mapy + 32),
                  (mapx + 164, mapy + 38), (mapx + 148, mapy + 32)], fill=land)
    draw.polygon([(mapx + 156, mapy + 40), (mapx + 184, mapy + 38), (mapx + 190, mapy + 62),
                  (mapx + 176, mapy + 72), (mapx + 160, mapy + 58)], fill=land)
    draw.polygon([(mapx + 184, mapy + 14), (mapx + 280, mapy + 12), (mapx + 292, mapy + 32),
                  (mapx + 264, mapy + 46), (mapx + 220, mapy + 44), (mapx + 190, mapy + 32)],
                 fill=land)
    draw.ellipse([mapx + 258, mapy + 50, mapx + 276, mapy + 58], fill=land)
    draw.ellipse([mapx + 278, mapy + 58, mapx + 300, mapy + 68], fill=land)
    for n, (px_, py_) in PINS.items():
        marker(draw, mapx + px_, mapy + py_, n)
    draw.text((mapx + 8, mapy + maph - 14), "Pins 1-13: heroes and mid cards",
              font=load_font(False, 9), fill=C["navy"])
    # date check box under the map
    dx, dw = mx, mapw
    ty = mapy + maph + 8
    draw.rounded_rectangle([dx, ty, dx + dw, ty + 66], radius=6,
                           fill=(255, 248, 230), outline=(220, 190, 120), width=1)
    draw.text((dx + 8, ty + 4), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
              font=load_font(True, 10), fill=C["gold"])
    for i, (item, when) in enumerate(DATECHECK):
        y = ty + 17 + i * 9
        whenw = draw.textlength(when, font=load_font(True, 8.5))
        text = item
        f9 = load_font(False, 9)
        while text and draw.textlength("x " + text, font=f9) > dw - 16 - whenw - 6:
            text = text.rsplit(" ", 1)[0] if " " in text else ""
        draw.text((dx + 8, y), "x " + text, font=f9, fill=(90, 80, 60))
        draw.text((dx + dw - 8 - whenw, y), when, font=load_font(True, 8.5),
                  fill=C["gold"])
    # briefs on the right
    bx = mapx + mapw + 12
    bw = SIZE[0] - mx - bx
    draw.text((bx, by), "THE REST OF THE DAY \u2014 23 MORE STORIES",
              font=load_font(True, 13), fill=C["red"])
    draw.line([bx, by + 18, SIZE[0] - mx, by + 18], fill=C["line"], width=1)
    bf = load_font(False, 12)
    colw = (bw - 8) // 2
    half = 12
    for i, (txt, src, _) in enumerate(BRIEFS):
        col, row = divmod(i, half)
        x = bx if col == 0 else bx + colw + 8
        y = by + 24 + row * 17
        draw.text((x, y), f"{14 + i}.", font=load_font(True, 11), fill=C["red"])
        srcw = draw.textlength(src, font=load_font(False, 8.5))
        avail = colw - 24 - srcw - 10
        t = txt
        while t and draw.textlength(t + " ...", font=bf) > avail:
            t = t.rsplit(" ", 1)[0] if " " in t else ""
        if t != txt:
            t = t + " ..."
        draw.text((x + 24, y), t, font=bf, fill=C["ink"])
        draw.text((x + colw - 8 - srcw, y + 1), src, font=load_font(False, 8.5),
                  fill=C["grey"])
    # footer: how sure + sources
    draw.text((mx, SIZE[1] - 16),
              "HOW SURE: CONFIRMED verified \u00b7 OFFICIAL announced \u00b7 "
              "REPORTED sourced \u00b7 CLAIM alleged  |  Reuters \u00b7 AP \u00b7 "
              "WION \u00b7 The Hindu \u00b7 Al Jazeera \u00b7 MSF \u00b7 NYT \u00b7 One Turn",
              font=load_font(False, 9), fill=C["grey"])
    return im


if __name__ == "__main__":
    out = os.environ.get("OUT", "entry.png")
    img = build()
    img.save(out, optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")
