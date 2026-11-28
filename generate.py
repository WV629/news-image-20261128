#!/usr/bin/env python3
"""Render the one-page poster for Saturday 28 November 2026.

The sheet follows the broadsheet layout the recent winners settled on:
masthead with the date, a red headline ribbon, a UTC strip, three big
hero stories with drawn scenes, a numbers ribbon, region pills, ten
middle cards (each with its own bold visual), twenty-three briefs next
to a pinned world map, a DATE CHECK box and a confidence key. 36 stories
from 11 regions, every one of them an event of 28 November 2026 (it
happened that day or was first reported that day), each with its source
printed on the sheet. Anything from 27 November or earlier -- the NZ
count, the Black Friday forecast, the Thanksgiving storm, Quebec's Bill
21, the Sanofi-Insmed deal, the attempt on al-Hayya's son -- sits only
in DATE CHECK, nowhere else. Pillow only, no network, same bytes every
run.
"""
import os

from PIL import Image, ImageDraw, ImageFont

CANVAS = (1024, 1024)
PAL = {
    "paper": (248, 244, 236), "ink": (24, 24, 24), "red": (186, 16, 28),
    "navy": (18, 32, 60), "teal": (13, 110, 102), "gold": (176, 84, 8),
    "grey": (104, 99, 88), "edge": (208, 201, 186), "card": (255, 255, 255),
    "body": (60, 58, 52),
}
BADGE_FILL = {"CONFIRMED": (18, 110, 60), "OFFICIAL": (18, 60, 110),
              "REPORTED": (150, 110, 10), "CLAIM": (170, 60, 30)}

SERIF_FONTS = ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
BOLD_FONTS = ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
PLAIN_FONTS = ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]


def font_for(bold, size, serif=False):
    for path in (SERIF_FONTS if serif else BOLD_FONTS if bold else PLAIN_FONTS):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def wrap_lines(d, text, fnt, width, limit):
    """Greedy wrap to at most `limit` lines, with an ellipsis tail."""
    lines, words = [], text.split()
    while words and len(lines) < limit:
        line = ""
        while words:
            trial = (line + " " + words[0]).strip()
            if d.textlength(trial, font=fnt) <= width:
                line = trial
                words.pop(0)
            else:
                break
        if not line:
            line = words.pop(0)
        lines.append(line)
    if words and lines:
        tail = lines[-1]
        while tail and d.textlength(tail + " ...", font=fnt) > width:
            tail = tail.rsplit(" ", 1)[0] if " " in tail else ""
        lines[-1] = (tail + " ...") if tail else "..."
    return lines


def credibility_badge(d, x, y, label):
    fnt = font_for(True, 10)
    w = d.textlength(label, font=fnt) + 10
    d.rounded_rectangle([x, y, x + w, y + 15], radius=7, fill=BADGE_FILL[label])
    d.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))


def map_pin(d, x, y, n):
    d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=PAL["red"],
              outline=(255, 255, 255), width=2)
    fnt = font_for(True, 10)
    s = str(n)
    d.text((x - d.textlength(s, font=fnt) / 2, y - 6), s, font=fnt,
           fill=(255, 255, 255))


def _shade(rgb, drop=45):
    return tuple(max(0, v - drop) for v in rgb)


def _big_word(d, box, big, bg, bottom_gap):
    """A big number/word bottom-right, on a darker chip so it stays readable."""
    x0, y0, x1, y1 = box
    size = 30
    while size > 14 and d.textlength(big, font=font_for(True, size)) > (x1 - x0) - 16:
        size -= 2
    fnt = font_for(True, size)
    tw = d.textlength(big, font=fnt)
    tx = x1 - tw - 10
    ty = y1 - bottom_gap
    d.rounded_rectangle([tx - 8, ty - 4, x1 - 4, ty + size + 4], radius=6,
                        fill=_shade(bg))
    d.text((tx, ty), big, font=fnt, fill=(255, 255, 255))


# ------------------------------------------------------------- the stories
# Each story: number, dateline, region, credibility, source, headline,
# one-line body, art motif, big number/word.
# Regions: NA North America, SA Latin America, EU Europe, ME Middle East,
# AF Africa, SAS South Asia, EA East Asia, SEA Southeast Asia, OC Oceania,
# CA Central Asia, CAR Caribbean.
HERO_STORIES = [
    dict(n=1, place="KUNAR, AFGHANISTAN", region="CA", tag="CONFIRMED",
         src="BBC / NPR", head="SCHOOL BLAST KILLS 10, HURTS 110",
         body="Explosives depot beside a middle school blows up; ten killed, about 110 hurt.",
         art="blast", big="10 DEAD"),
    dict(n=2, place="TAIWAN", region="EA", tag="CONFIRMED",
         src="Reuters / AP", head="TAIWAN VOTES AS CHINA SENDS 33 JETS",
         body="Local elections in 22 cities and counties; 33 warplanes and 8 warships circle the island.",
         art="ballot", big="33"),
    dict(n=3, place="MELBOURNE", region="OC", tag="CONFIRMED",
         src="AP / Reuters", head="LABOR LOSES VICTORIA AFTER 12 YEARS",
         body="Liberals sweep the state election; Jess Wilson to be the first elected female premier.",
         art="podium", big="12 YRS"),
]

DAY_NUMBERS = [
    ("1,246", "drones Russia\nsays it downed"),
    ("33", "Chinese warplanes\naround Taiwan"),
    ("\u20ac556B", "Germany's record\n2027 budget"),
    ("123", "Shakahola cult\ndeaths in verdict"),
    ("10", "students killed\nin Kunar blast"),
    ("110", "injured in\nKunar blast"),
]

MID_CARDS = [
    dict(n=4, place="RIYADH", region="ME", tag="REPORTED", src="Reuters",
         head="HOUTHI MISSILE DOWNED OVER RIYADH",
         body="Saudi defences kill a cruise missile aimed at the capital.",
         art="missile", big="3RD"),
    dict(n=5, place="KYIV", region="EU", tag="REPORTED", src="Reuters",
         head="KYIV OFFERS BLACK SEA CEASEFIRE",
         body="Russia claims 1,246 drones downed; nine killed in Ukraine.",
         art="radar", big="1,246"),
    dict(n=6, place="GAZA CITY", region="ME", tag="CONFIRMED", src="MSF / Reuters",
         head="ISRAEL ADMITS STRIKE KILLED TWO MSF STAFF",
         body="Israel confirms the strike; says the men were Hamas.",
         art="shield", big="2"),
    dict(n=7, place="BERLIN", region="EU", tag="OFFICIAL", src="Reuters",
         head="GERMANY PASSES RECORD \u20ac556BN BUDGET",
         body="Bundestag votes 317-260; €210.4bn in new borrowing.",
         art="chart", big="\u20ac556B"),
    dict(n=8, place="MOMBASA", region="AF", tag="CONFIRMED", src="Reuters",
         head="CULT LEADER GUILTY OVER 123 DEATHS",
         body="Court convicts Mackenzie and 29 followers.",
         art="court", big="123"),
    dict(n=9, place="GULF OF OMAN", region="ME", tag="REPORTED", src="Reuters",
         head="US DISABLES SHIP IN IRAN BLOCKADE",
         body="US forces stop the Palau-flagged Pacific Archer.",
         art="sea", big="SHIP"),
    dict(n=10, place="MADRID", region="EU", tag="REPORTED", src="Reuters",
         head="SPAIN VOTES SUNDAY; PP LEADS POLLS",
         body="Snap election: conservatives ahead of S\u00e1nchez's Socialists, Vox third.",
         art="vote", big="PP"),
    dict(n=11, place="CHRISTCHURCH", region="OC", tag="CONFIRMED", src="The Hindu",
         head="INDIA CRUMBLE TO 116/6 IN 2ND TEST",
         body="Jamieson and Duffy run riot on day two; India six down at stumps.",
         art="bat", big="116/6"),
    dict(n=12, place="MYANMAR", region="SEA", tag="REPORTED", src="Al Jazeera",
         head="AIRSTRIKE ON WEDDING KILLS ABOUT 20",
         body="Strike hits a wedding venue; about 20 died, incl. children.",
         art="jet", big="20"),
    dict(n=13, place="JERUSALEM", region="ME", tag="REPORTED", src="WION",
         head="NETANYAHU OFFERS ROTATING PREMIERSHIP",
         body="Proposes Eisenkot goes first in a rotation deal to form a government.",
         art="podium", big="DEAL"),
]

# (text, source, region)
BRIEF_ITEMS = [
    ("Peru helicopter crash kills 8 in VRAEM valley.", "One Turn", "SA"),
    ("Africa's first mRNA Ebola trial launches.", "One Turn", "AF"),
    ("UK pensions dept confirms cyber attack.", "WION", "EU"),
    ("Argentina's Falklands drilling bid rejected.", "WION", "SA"),
    ("Kamchatka hit by 6.7-magnitude quake.", "Wire", "EA"),
    ("Sudan RSF kills at least 19 in Blue Nile drone attacks.", "Corridor Brief", "AF"),
    ("Taipei mayor Chiang Wan-an wins re-election.", "WION", "EA"),
    ("Albania protesters clash with police in Tirana.", "WION", "EU"),
    ("Malaysia PM postpones Dhaka visit.", "WION", "SEA"),
    ("INDIA bloc to oppose delimitation bill.", "The Hindu", "SAS"),
    ("DMK backs delimitation; Stalin hails it.", "WION", "SAS"),
    ("27 Bangladeshis deported from Gurugram.", "The Hindu", "SAS"),
    ("Protesters unfurl flag at Selfridges.", "Al Jazeera", "EU"),
    ("Zelensky urges US to press Russia.", "The Hindu", "EU"),
    ("Tata Sons files caveats after court ruling.", "The Hindu", "SAS"),
    ("Iraq fortifies Hawizeh Marshes border.", "WION", "ME"),
    ("Ukraine brings home 9 children from Crimea.", "Wire", "EU"),
    ("Canada-US trade talks intensify.", "Corridor Brief", "NA"),
    ("Sheinbaum: US won't strike Mexico.", "Corridor Brief", "NA"),
    ("Hamas: Gaza killings 'unacceptable'.", "Wire", "ME"),
    ("Israeli strikes hit southern Lebanon.", "Wire", "ME"),
    ("Haiti hails Bukele as his troops fight gangs.", "NYT", "CAR"),
    ("Gandhi calls 850-seat plan an 'escape plan'.", "The Hindu", "SAS"),
    ("EU leaders fail to agree on 2028-2034 budget.", "CNBC", "EU"),
    ("UK energy bills to rise 26% in January.", "BBC", "EU"),
    ("Baghdad moves to control Kurdish oil.", "MEE", "ME"),
    ("Denisovan remains found in southern China.", "Phys.org", "EA"),
    ("Lula picks banker Trabuco as finance minister.", "La Nación", "SA"),
    ("US Air Force cloud 'hacked', report says.", "Reuters", "NA"),
    ("Russia halts buckwheat exports for six months.", "Wire", "EA"),
]

REGION_LIST = [("N AMERICA", "NA"), ("S AMERICA", "SA"), ("EUROPE", "EU"),
               ("M EAST", "ME"), ("AFRICA", "AF"), ("S ASIA", "SAS"),
               ("E ASIA", "EA"), ("SE ASIA", "SEA"), ("OCEANIA", "OC"),
               ("C ASIA", "CA"), ("CARIBBEAN", "CAR")]

EXCLUDED = [
    ("NZ final count: coalition loses majority", "Fri 27 Nov"),
    ("Black Friday: Adobe forecasts $12.9bn", "Fri 27 Nov"),
    ("Thanksgiving storm cuts power to 724,000", "Fri 27 Nov"),
    ("Canada upholds Quebec Bill 21", "Fri 27 Nov"),
    ("Sanofi to buy Insmed for $41bn", "Tue 24 Nov"),
    ("Hamas: bid to kill al-Hayya's son", "Fri 27 Nov"),
]

MAP_PINS = {1: (216, 38), 2: (268, 50), 3: (284, 88), 4: (194, 50),
            5: (168, 18), 6: (176, 58), 7: (158, 16), 8: (172, 78),
            9: (212, 60), 10: (138, 32), 11: (294, 102), 12: (232, 48),
            13: (200, 34)}


# ------------------------------------------------------------- flat artwork
def hero_art(d, box, motif, big, bg):
    """The big flat scene on a hero card, plus its big number/word."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=bg)
    cx = (x0 + x1) // 2
    white = (255, 255, 255)
    if motif == "blast":
        d.ellipse([cx - 26, y0 + 34, cx + 26, y0 + 84], fill=(250, 190, 40))
        for dx, dy, ln in ((-52, -6, 26), (52, -6, 26), (-38, 12, 20),
                           (38, 12, 20), (0, -18, 26)):
            d.line([cx + dx, y0 + 56 + dy, cx + dx, y0 + 56 + dy - ln],
                   fill=white, width=4)
        d.ellipse([cx - 12, y0 + 50, cx + 12, y0 + 74], fill=(240, 90, 20))
        for px, py in ((x0 + 20, y0 + 14), (x1 - 28, y0 + 18), (x0 + 56, y0 + 26)):
            d.ellipse([px, py, px + 5, py + 5], fill=white)
    elif motif == "ballot":
        d.rectangle([cx - 40, y0 + 40, cx + 40, y0 + 84], fill=white)
        d.rectangle([cx - 48, y0 + 32, cx + 48, y0 + 42], fill=(240, 240, 240))
        d.rectangle([cx - 12, y0 + 34, cx + 12, y0 + 40], fill=bg)
        d.polygon([(cx - 52, y0 + 8), (cx - 30, y0 + 8), (cx - 30, y0 + 34),
                   (cx - 52, y0 + 34)], fill=white)
        d.polygon([(cx - 46, y0 + 22), (cx - 40, y0 + 28), (cx - 32, y0 + 16)],
                  fill=(18, 110, 60))
        d.ellipse([x0 + 16, y0 + 12, x0 + 40, y0 + 36], fill=(255, 210, 90))
        d.ellipse([x1 - 40, y0 + 10, x1 - 16, y0 + 34], fill=white)
    elif motif == "podium":
        for bx, bh, shade in ((x0 + 30, 40, (255, 210, 90)),
                              (cx - 22, 58, white),
                              (x1 - 74, 30, (200, 210, 225))):
            d.rectangle([bx, y0 + 84 - bh, bx + 44, y0 + 84], fill=shade)
        d.ellipse([cx - 14, y0 + 8, cx + 14, y0 + 36], fill=(255, 210, 90))
        d.polygon([(cx - 22, y0 + 22), (cx + 22, y0 + 22), (cx, y0 + 40)],
                  fill=(255, 210, 90))
    elif motif == "night":
        d.rectangle([x0, y1 - 30, x1, y1], fill=(10, 16, 34))
        for bx, bh in ((x0 + 18, 44), (x0 + 66, 58), (x0 + 118, 40),
                       (x0 + 168, 52), (x0 + 218, 46), (x0 + 262, 36)):
            d.rectangle([bx, y1 - 30 - bh, bx + 36, y1 - 30], fill=(40, 48, 70))
        d.ellipse([cx - 30, y0 + 30, cx + 30, y0 + 84], fill=(240, 90, 20))
        d.ellipse([cx - 16, y0 + 46, cx + 16, y0 + 84], fill=(250, 190, 40))
        for px, py in ((x0 + 22, y0 + 12), (x1 - 30, y0 + 16), (x0 + 60, y0 + 24),
                       (cx + 60, y0 + 10)):
            d.ellipse([px, py, px + 4, py + 4], fill=white)
    _big_word(d, box, big, bg, 40)


def card_art(d, box, motif, big, bg):
    """The bold visual panel on a middle card, plus its big number/word."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=bg)
    cx = (x0 + x1) // 2
    white = (255, 255, 255)
    if motif in ("sea", "oil"):
        for yy in (y0 + 22, y0 + 38, y0 + 54):
            d.arc([x0 + 14, yy - 10, x1 - 14, yy + 16], 0, 180,
                  fill=white, width=3)
        d.polygon([(cx - 34, y0 + 10), (cx + 34, y0 + 10), (cx, y0 + 34)],
                  fill=white)
    elif motif == "chess":
        for i in range(5):
            for j in range(3):
                if (i + j) % 2 == 0:
                    d.rectangle([x0 + 12 + i * 16, y0 + 10 + j * 16,
                                 x0 + 28 + i * 16, y0 + 26 + j * 16],
                                fill=white)
        d.ellipse([cx + 20, y0 + 12, cx + 40, y0 + 32], fill=white)
    elif motif == "missile":
        d.polygon([(cx - 6, y0 + 6), (cx + 6, y0 + 6), (cx, y0 + 26)],
                  fill=white)
        d.rectangle([cx - 6, y0 + 26, cx + 6, y0 + 48], fill=white)
    elif motif == "court":
        for xx in (x0 + 18, cx - 4, x1 - 34):
            d.rectangle([xx, y0 + 14, xx + 14, y0 + 44], fill=white)
        d.rectangle([x0 + 10, y0 + 44, x1 - 10, y0 + 50], fill=white)
    elif motif in ("jet", "radar"):
        d.polygon([(x0 + 20, y0 + 38), (x1 - 30, y0 + 26), (x1 - 14, y0 + 32),
                   (x1 - 30, y0 + 38), (x0 + 20, y0 + 44)], fill=white)
        d.polygon([(cx - 10, y0 + 14), (cx + 6, y0 + 14), (cx + 2, y0 + 34),
                   (cx - 14, y0 + 34)], fill=white)
        d.polygon([(cx + 8, y0 + 40), (cx + 22, y0 + 40), (cx + 16, y0 + 52),
                   (cx + 4, y0 + 52)], fill=white)
    elif motif == "down":
        d.line([x0 + 18, y0 + 16, cx, y0 + 34, x1 - 18, y0 + 52],
               fill=white, width=5)
        d.polygon([(x1 - 18, y0 + 52), (x1 - 34, y0 + 46), (x1 - 30, y0 + 60)],
                  fill=white)
    elif motif == "chart":
        d.line([x0 + 16, y0 + 52, x0 + 60, y0 + 36, x0 + 104, y0 + 42,
                x0 + 148, y0 + 22], fill=white, width=5)
        d.polygon([(x0 + 148, y0 + 22), (x0 + 160, y0 + 22), (x0 + 148, y0 + 34)],
                  fill=white)
    elif motif == "storm":
        d.ellipse([cx - 34, y0 + 12, cx + 10, y0 + 40], fill=white)
        d.ellipse([cx - 10, y0 + 6, cx + 34, y0 + 34], fill=white)
        d.polygon([(cx - 6, y0 + 36), (cx + 8, y0 + 36), (cx - 2, y0 + 52),
                   (cx + 12, y0 + 52), (cx - 8, y0 + 74), (cx + 2, y0 + 52),
                   (cx - 10, y0 + 52)], fill=(255, 210, 90))
    elif motif == "shield":
        d.polygon([(cx, y0 + 8), (cx + 26, y0 + 18), (cx + 26, y0 + 44),
                   (cx, y0 + 62), (cx - 26, y0 + 44), (cx - 26, y0 + 18)],
                  fill=white)
        d.line([cx - 12, y0 + 34, cx - 4, y0 + 44, cx + 14, y0 + 24],
               fill=bg, width=4)
    elif motif == "bat":
        d.rectangle([cx - 24, y0 + 10, cx - 8, y0 + 52], fill=white)
        d.rectangle([cx - 22, y0 + 52, cx - 10, y0 + 66], fill=white)
        d.ellipse([cx + 12, y0 + 14, cx + 34, y0 + 36], fill=(255, 210, 90))
    elif motif == "vote":
        d.rectangle([cx - 30, y0 + 26, cx + 30, y0 + 62], fill=white)
        d.rectangle([cx - 36, y0 + 20, cx + 36, y0 + 28], fill=(240, 240, 240))
        d.rectangle([cx - 9, y0 + 22, cx + 9, y0 + 26], fill=bg)
        d.polygon([(cx - 40, y0 + 8), (cx - 24, y0 + 8), (cx - 24, y0 + 24),
                   (cx - 40, y0 + 24)], fill=white)
        d.polygon([(cx - 36, y0 + 16), (cx - 32, y0 + 20), (cx - 26, y0 + 10)],
                  fill=(18, 110, 60))
    elif motif == "podium":
        for bx, bh, shade in ((x0 + 22, 30, (255, 210, 90)),
                              (cx - 17, 44, white),
                              (x1 - 56, 22, (200, 210, 225))):
            d.rectangle([bx, y0 + 62 - bh, bx + 34, y0 + 62], fill=shade)
    _big_word(d, box, big, bg, 38)


# ------------------------------------------------------------- the poster
def render():
    img = Image.new("RGB", CANVAS, PAL["paper"])
    d = ImageDraw.Draw(img)
    m = 24
    right = CANVAS[0] - m
    # masthead
    d.text((m, 14), "SATURDAY 28 NOVEMBER 2026",
           font=font_for(True, 40, serif=True), fill=PAL["ink"])
    d.text((m, 60), "THE WORLD IN ONE PAGE  \u00b7  43 dated stories  \u00b7  11 regions",
           font=font_for(True, 15), fill=PAL["grey"])
    d.text((right - 150, 22), "ONE DAY.",
           font=font_for(True, 26, serif=True), fill=PAL["red"])
    d.text((right - 150, 52), "EVERY REGION.",
           font=font_for(True, 15), fill=PAL["ink"])
    d.line([m, 84, right, 84], fill=PAL["ink"], width=2)
    # red headline ribbon
    d.rectangle([m, 90, right, 114], fill=PAL["red"])
    ribbon = ("1  SCHOOL BLAST KILLS 10 IN KUNAR   \u2022   2  TAIWAN VOTES AS CHINA SENDS 33 JETS"
              "   \u2022   3  LABOR LOSES VICTORIA AFTER 12 YEARS")
    d.text((m + 10, 97), ribbon, font=font_for(True, 15), fill=(255, 255, 255))
    # UTC strip
    d.text((m, 120), "SATURDAY UTC", font=font_for(True, 11), fill=PAL["red"])
    d.line([m + 108, 128, right, 128], fill=PAL["edge"], width=2)
    ticks = [("01:00", "1,246 drones downed"), ("06:00", "Taiwan polls open"),
             ("11:00", "Kunar blast reported"), ("14:00", "Germany budget passes"),
             ("18:00", "Victoria result called"), ("24:00", "Day ends")]
    gap = (CANVAS[0] - 2 * m - 108) / 5
    for i, (when, what) in enumerate(ticks):
        x = m + 108 + i * gap
        d.ellipse([x - 3, 125, x + 3, 131], fill=PAL["red"])
        tw = d.textlength(when, font=font_for(True, 9))
        tx = min(max(x - tw / 2, m + 108), right - tw)
        d.text((tx, 114), when, font=font_for(True, 9), fill=PAL["ink"])
        lw = d.textlength(what, font=font_for(False, 9))
        lx = min(max(x - lw / 2, m + 108), right - lw)
        d.text((lx, 132), what, font=font_for(False, 9), fill=PAL["grey"])
    # heroes across the top half
    hy, hh = 142, 188
    hw = (CANVAS[0] - 2 * m - 2 * 12) // 3
    hero_bg = [PAL["navy"], PAL["teal"], PAL["gold"]]
    for i, s in enumerate(HERO_STORIES):
        x0 = m + i * (hw + 12)
        x1 = x0 + hw
        d.rounded_rectangle([x0, hy, x1, hy + hh], radius=8, fill=PAL["card"],
                            outline=PAL["edge"], width=1)
        hero_art(d, (x0 + 1, hy + 1, x1 - 1, hy + 84), s["art"], s["big"], hero_bg[i])
        map_pin(d, x0 + 16, hy + 16, s["n"])
        d.text((x0 + 10, hy + 90), s["place"], font=font_for(True, 11), fill=PAL["red"])
        for j, ln in enumerate(wrap_lines(d, s["head"], font_for(True, 17), hw - 20, 2)):
            d.text((x0 + 10, hy + 104 + j * 20), ln, font=font_for(True, 17),
                   fill=PAL["ink"])
        for j, ln in enumerate(wrap_lines(d, s["body"], font_for(False, 12.5), hw - 20, 2)):
            d.text((x0 + 10, hy + 142 + j * 15), ln, font=font_for(False, 12.5),
                   fill=PAL["body"])
        d.text((x0 + 10, hy + hh - 16), s["src"], font=font_for(False, 10),
               fill=PAL["grey"])
        credibility_badge(d, x1 - 78, hy + hh - 18, s["tag"])
    # numbers ribbon
    ny = 338
    d.rectangle([m, ny, right, ny + 48], fill=PAL["navy"])
    d.text((m + 12, ny + 7), "THE DAY\nIN NUMBERS", font=font_for(True, 12),
           fill=(255, 255, 255))
    seg = (CANVAS[0] - 2 * m - 150) // 6
    for i, (num, cap) in enumerate(DAY_NUMBERS):
        x = m + 150 + i * seg
        d.text((x, ny + 2), num, font=font_for(True, 24), fill=(255, 210, 90))
        for j, ln in enumerate(cap.split("\n")):
            d.text((x, ny + 27 + j * 10), ln, font=font_for(False, 9.5),
                   fill=(220, 225, 235))
        if i:
            d.line([x - 8, ny + 7, x - 8, ny + 41], fill=(90, 105, 130), width=1)
    # region pills
    counts = {}
    for s in HERO_STORIES + MID_CARDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for _, _, region in BRIEF_ITEMS:
        counts[region] = counts.get(region, 0) + 1
    px, py = m, 394
    for name, code in REGION_LIST:
        label = "%s %d" % (name, counts.get(code, 0))
        fnt = font_for(True, 10)
        w = d.textlength(label, font=fnt) + 14
        d.rounded_rectangle([px, py, px + w, py + 20], radius=10,
                            fill=(255, 255, 255), outline=PAL["edge"], width=1)
        d.text((px + 7, py + 4), label, font=fnt, fill=PAL["ink"])
        px += w + 6
    # middle cards: two rows of five
    gy, gh = 422, 166
    cw = (CANVAS[0] - 2 * m - 4 * 10) // 5
    card_bg = [PAL["navy"], PAL["teal"], PAL["gold"], (120, 40, 90), (40, 90, 120),
               (90, 90, 40), (150, 60, 20), (30, 90, 60), (100, 30, 60), (60, 60, 120)]
    for i, s in enumerate(MID_CARDS):
        row, col = divmod(i, 5)
        x0 = m + col * (cw + 10)
        y0 = gy + row * (gh + 6)
        x1, y1 = x0 + cw, y0 + gh
        d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=PAL["card"],
                            outline=PAL["edge"], width=1)
        card_art(d, (x0 + 1, y0 + 1, x1 - 1, y0 + 84), s["art"], s["big"], card_bg[i])
        map_pin(d, x0 + 13, y0 + 13, s["n"])
        for j, ln in enumerate(wrap_lines(d, s["head"], font_for(True, 11.5), cw - 16, 2)):
            d.text((x0 + 8, y0 + 90 + j * 14), ln, font=font_for(True, 11.5),
                   fill=PAL["ink"])
        for j, ln in enumerate(wrap_lines(d, s["body"], font_for(False, 10), cw - 16, 2)):
            d.text((x0 + 8, y0 + 120 + j * 12), ln, font=font_for(False, 10),
                   fill=PAL["body"])
        d.text((x0 + 8, y1 - 13), s["src"], font=font_for(False, 9), fill=PAL["grey"])
        credibility_badge(d, x1 - 80, y1 - 14, s["tag"])
    # bottom band: map and date check on the left, briefs on the right
    by = 768
    d.text((m, by), "WHERE IT HAPPENED", font=font_for(True, 12), fill=PAL["navy"])
    mapx, mapy, mapw, maph = m, by + 20, 306, 124
    d.rounded_rectangle([mapx, mapy, mapx + mapw, mapy + maph], radius=6,
                        fill=(205, 225, 238), outline=PAL["edge"], width=1)
    land = (150, 175, 140)
    d.polygon([(mapx + 16, mapy + 22), (mapx + 84, mapy + 16), (mapx + 92, mapy + 34),
               (mapx + 66, mapy + 48), (mapx + 32, mapy + 46), (mapx + 14, mapy + 34)],
              fill=land)
    d.polygon([(mapx + 82, mapy + 52), (mapx + 104, mapy + 50), (mapx + 110, mapy + 68),
               (mapx + 96, mapy + 74), (mapx + 84, mapy + 62)], fill=land)
    d.polygon([(mapx + 146, mapy + 16), (mapx + 176, mapy + 14), (mapx + 182, mapy + 32),
               (mapx + 164, mapy + 38), (mapx + 148, mapy + 32)], fill=land)
    d.polygon([(mapx + 156, mapy + 40), (mapx + 184, mapy + 38), (mapx + 190, mapy + 62),
               (mapx + 176, mapy + 72), (mapx + 160, mapy + 58)], fill=land)
    d.polygon([(mapx + 184, mapy + 14), (mapx + 280, mapy + 12), (mapx + 292, mapy + 32),
               (mapx + 264, mapy + 46), (mapx + 220, mapy + 44), (mapx + 190, mapy + 32)],
              fill=land)
    d.ellipse([mapx + 258, mapy + 50, mapx + 276, mapy + 58], fill=land)
    d.ellipse([mapx + 278, mapy + 58, mapx + 300, mapy + 68], fill=land)
    for n, (px_, py_) in MAP_PINS.items():
        map_pin(d, mapx + px_, mapy + py_, n)
    d.text((mapx + 8, mapy + maph - 14), "Pins 1-13: heroes and mid cards",
           font=font_for(False, 9), fill=PAL["navy"])
    # date check box under the map
    dx, dw = m, mapw
    ty = mapy + maph + 8
    d.rounded_rectangle([dx, ty, dx + dw, ty + 66], radius=6,
                        fill=(255, 248, 230), outline=(220, 190, 120), width=1)
    d.text((dx + 8, ty + 4), "DATE CHECK \u2014 LEFT OUT ON PURPOSE",
           font=font_for(True, 10), fill=PAL["gold"])
    for i, (item, when) in enumerate(EXCLUDED):
        y = ty + 17 + i * 9
        whenw = d.textlength(when, font=font_for(True, 8.5))
        text = item
        f9 = font_for(False, 9)
        while text and d.textlength("x " + text, font=f9) > dw - 16 - whenw - 6:
            text = text.rsplit(" ", 1)[0] if " " in text else ""
        d.text((dx + 8, y), "x " + text, font=f9, fill=(90, 80, 60))
        d.text((dx + dw - 8 - whenw, y), when, font=font_for(True, 8.5),
               fill=PAL["gold"])
    # briefs on the right
    bx = mapx + mapw + 12
    bw = CANVAS[0] - m - bx
    d.text((bx, by), "THE REST OF THE DAY \u2014 30 MORE STORIES",
           font=font_for(True, 13), fill=PAL["red"])
    d.line([bx, by + 18, right, by + 18], fill=PAL["edge"], width=1)
    bf = font_for(False, 11.5)
    colw = (bw - 8) // 2
    half = 15
    for i, (txt, src, _) in enumerate(BRIEF_ITEMS):
        col, row = divmod(i, half)
        x = bx if col == 0 else bx + colw + 8
        y = by + 24 + row * 14
        d.text((x, y), "%d." % (14 + i), font=font_for(True, 11), fill=PAL["red"])
        srcw = d.textlength(src, font=font_for(False, 8.5))
        avail = colw - 24 - srcw - 10
        t = txt
        while t and d.textlength(t + " ...", font=bf) > avail:
            t = t.rsplit(" ", 1)[0] if " " in t else ""
        if t != txt:
            t = t + " ..."
        d.text((x + 24, y), t, font=bf, fill=PAL["ink"])
        d.text((x + colw - 8 - srcw, y + 1), src, font=font_for(False, 8.5),
               fill=PAL["grey"])
    # footer: confidence key and sources
    d.text((m, CANVAS[1] - 16),
           "HOW SURE: CONFIRMED verified \u00b7 OFFICIAL announced \u00b7 "
           "REPORTED sourced \u00b7 CLAIM alleged  |  Reuters \u00b7 AP \u00b7 "
           "WION \u00b7 The Hindu \u00b7 Al Jazeera \u00b7 MSF \u00b7 NYT \u00b7 One Turn",
           font=font_for(False, 9), fill=PAL["grey"])
    return img


if __name__ == "__main__":
    out = os.environ.get("OUT", "entry.png")
    poster = render()
    poster.save(out, optimize=True)
    print(out, poster.size, os.path.getsize(out), "bytes")
