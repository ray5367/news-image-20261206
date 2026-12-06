#!/usr/bin/env python3
"""Draw entry.png: a newspaper front page summing up 6 December 2026.

All artwork is drawn with PIL shapes only: no photos, no copied art,
no network. The output is a fixed 1024x1024 PNG, byte-identical on
every run (no timestamps, no randomness).

Stories (each verified against reports dated Sunday 6 December 2026,
or first reported that morning in Asia):
  1. Fort Hood: a firing squad executes Nidal Hasan, 56, pronounced
     dead 1:17 p.m. CT Saturday for the 2009 killing of 13 soldiers
     - the first U.S. military execution since 1961, and the first
     by firing squad since World War II. The Supreme Court rejected
     a second emergency appeal hours before (CNN / Reuters, 5 Dec).
  2. Pakistan: separatist gunmen storm Barrick's Reko Diq copper-
     gold camp in Balochistan early Saturday, seize about 30
     hostages; eight hostages are killed - one Australian, two
     South Africans, five Pakistanis. Troops end the siege late
     Saturday; all seven gunmen dead, one soldier killed. Barrick
     suspends all operations (Reuters / AP / CNN, 5 Dec).
  3. China: a truck fire in the 2.4 km Jikeng tunnel on the
     Shenyang-Haikou Expressway in Fujian kills 26, most of them
     passengers on a bus trapped behind the burning truck. 22 die
     at the scene, four more in hospital; five people detained
     (Xinhua / CCTV / AFP, 5 Dec).
  4. United States: Trump names U.N. Ambassador Mike Waltz his
     next White House press secretary, starting 1 January 2027,
     ending a vacancy since October. Waltz, 52, left the national
     security adviser job after adding a journalist to a Signal
     chat about strikes on the Houthis (WSJ / AP, 4-5 Dec).
  5. Also today: Brentford hold Manchester City 1-1, Thiago
     equalising in the 88th minute; Isack Hadjar takes a maiden
     Formula 1 pole at the Abu Dhabi Grand Prix; Bitcoin falls
     below $41,000, halved in a month; the UK spy chief says over
     600,000 Russian troops have been killed in Ukraine.

Deliberately EXCLUDED as earlier news: the Trump-Xi-Putin
trilateral in Shenzhen (19 Nov, APEC); the SpaceX Eutelsat
launch from Vandenberg (moved to Monday 7 Dec); the Hormuz
blockade and mine claims (30 Nov-2 Dec); the Nvidia Senate
hearing (3 Dec); the Epstein Act II passage (1-2 Dec); the
UAE quitting the Sudan Quad (2 Dec); the Corum quake (3 Dec).

Layout budget (y): masthead 14-128, date band 134-168,
lead 178-472, row 2 492-688, row 3 708-884, footer 900-1006.
In rows 2-3 each cell splits into text (left, 280 wide) and
art (right, ~164 wide) so text and art never overlap.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 232)
INK = (20, 20, 20)
RED = (178, 32, 38)
DARKRED = (120, 18, 24)
BLUE = (29, 60, 108)
GOLD = (198, 156, 44)
GREY = (96, 92, 82)
ORANGE = (214, 110, 30)
GREEN = (34, 120, 60)

F = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(F + name, size)


def serif_b(size):
    return font("DejaVuSerif-Bold.ttf", size)


def serif(size):
    return font("DejaVuSerif.ttf", size)


def sans_b(size):
    return font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return font("DejaVuSans.ttf", size)


def fit(draw, text, make, max_size, width):
    """Largest font size (<= max_size) at which text fits width."""
    size = max_size
    while size > 10:
        fnt = make(size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt
        size -= 1
    return make(10)


def wrap(draw, text, fnt, width):
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def para(draw, text, fnt, x, y, width, leading, color=INK):
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def rule(draw, x0, y, x1, color=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def kicker(draw, text, x, y):
    fnt = sans_b(17)
    draw.text((x, y), text, font=fnt, fill=RED)
    return y + 24


def headline(draw, text, x, y, width, max_size=34, leading=None):
    fnt = fit(draw, text, serif_b, max_size, width)
    leading = leading or (fnt.size + 6)
    return para(draw, text, fnt, x, y, width, leading)


# ---------------------------------------------------------------- art

def art_clock_flag(draw, x, y, w, h):
    """A clock stopped at 1:17 beside a flag at half-mast."""
    cx, cy, r = x + 76, y + h // 2 - 16, 70
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=5,
                 fill=(252, 250, 244))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=2)
    for i in range(12):
        a = math.radians(i * 30)
        x0 = cx + int((r - 12) * math.sin(a))
        y0 = cy - int((r - 12) * math.cos(a))
        x1 = cx + int((r - 4) * math.sin(a))
        y1 = cy - int((r - 4) * math.cos(a))
        draw.line([(x0, y0), (x1, y1)], fill=INK, width=3)
    # hour hand just past 1, minute hand at 17 minutes
    a1 = math.radians(38)
    draw.line([(cx, cy),
               (cx + int(38 * math.sin(a1)), cy - int(38 * math.cos(a1)))],
              fill=INK, width=6)
    a2 = math.radians(102)
    draw.line([(cx, cy),
               (cx + int(56 * math.sin(a2)), cy - int(56 * math.cos(a2)))],
              fill=INK, width=4)
    draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
    lab = "1:17 P.M. SATURDAY"
    d = draw
    d.text((cx - d.textlength(lab, font=sans_b(16)) / 2, cy + r + 8), lab,
           font=sans_b(16), fill=DARKRED)
    lab2 = "FORT HOOD, TEXAS"
    d.text((cx - d.textlength(lab2, font=sans_b(13)) / 2, cy + r + 30), lab2,
           font=sans_b(13), fill=GREY)
    # flag on a pole, flown at half-mast
    px = x + 200
    draw.line([(px, y + 12), (px, y + h - 40)], fill=INK, width=5)
    draw.ellipse([px - 5, y + 6, px + 5, y + 16], fill=GOLD)
    fx, fy, fw, fh = px + 5, y + 52, 84, 54
    for i in range(7):
        col = RED if i % 2 == 0 else (252, 250, 244)
        draw.rectangle([fx, fy + i * fh // 7, fx + fw, fy + (i + 1) * fh // 7],
                       fill=col)
    draw.rectangle([fx, fy, fx + 34, fy + fh * 4 // 7], fill=BLUE)
    for r_ in range(3):
        for c_ in range(4):
            draw.ellipse([fx + 5 + c_ * 8, fy + 5 + r_ * 8,
                           fx + 9 + c_ * 8, fy + 9 + r_ * 8],
                          fill=(252, 250, 244))
    cap = "FLAG AT HALF-MAST"
    d.text((x + (w - d.textlength(cap, font=sans_b(13))) / 2, y + h - 22),
           cap, font=sans_b(13), fill=GREY)


def art_mine(draw, x, y, w, h):
    """Mountains and a mine mouth, with a warning triangle."""
    draw.polygon([(x, y + h - 30), (x + 60, y + 40), (x + 120, y + h - 30)],
                 fill=(150, 150, 145), outline=INK, width=2)
    draw.polygon([(x + 40, y + h - 30), (x + 110, y + 20),
                  (x + 180, y + h - 30)],
                 fill=(110, 110, 105), outline=INK, width=2)
    draw.polygon([(x + 100, y + 24), (x + 104, y + 10), (x + 120, y + 24)],
                 fill=(252, 250, 244))
    # mine mouth
    mx, my = x + 52, y + h - 88
    draw.rectangle([mx, my, mx + 76, y + h - 30], fill=(70, 62, 54),
                   outline=INK, width=3)
    draw.pieslice([mx, my - 24, mx + 76, my + 24], 180, 360,
                  fill=(70, 62, 54), outline=INK, width=3)
    draw.rectangle([mx + 26, my + 22, mx + 50, y + h - 30], fill=(30, 26, 22))
    # crossed pickaxes above the mouth
    draw.line([(mx + 8, my - 30), (mx + 68, my - 56)], fill=INK, width=5)
    draw.line([(mx + 68, my - 30), (mx + 8, my - 56)], fill=INK, width=5)
    # warning triangle
    tx, ty = x + 118, y + 14
    draw.polygon([(tx, ty), (tx + 44, ty), (tx + 22, ty + 38)], fill=GOLD,
                 outline=INK, width=2)
    draw.text((tx + 17, ty + 10), "!", font=sans_b(20), fill=INK)
    cap = "REKO DIQ · BALOCHISTAN"
    draw.text((x + (w - draw.textlength(cap, font=sans_b(13))) / 2, y + h - 22),
              cap, font=sans_b(13), fill=GREY)


def art_tunnel(draw, x, y, w, h):
    """A tunnel mouth with flame and smoke inside."""
    tx, ty, tw, th = x + 12, y + 26, 140, 108
    draw.rectangle([tx, ty, tx + tw, ty + th], fill=(60, 52, 44),
                   outline=INK, width=3)
    draw.pieslice([tx, ty - 30, tx + tw, ty + 60], 180, 360, fill=(60, 52, 44),
                  outline=INK, width=3)
    # flame
    fx, fy = tx + tw // 2, ty + th - 8
    draw.polygon([(fx - 34, fy), (fx - 16, fy - 44), (fx - 3, fy - 16),
                  (fx + 13, fy - 56), (fx + 21, fy - 24), (fx + 34, fy),
                  (fx, fy + 8)], fill=ORANGE)
    draw.polygon([(fx - 16, fy), (fx - 5, fy - 28), (fx + 5, fy - 10),
                  (fx + 16, fy), (fx, fy + 5)], fill=GOLD)
    # smoke curls inside the mouth
    for (sx, sy, sr) in [(tx + 26, ty + 22, 9), (tx + 52, ty + 12, 11),
                         (tx + 84, ty + 22, 9), (tx + 108, ty + 14, 10)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     outline=(180, 175, 165), width=3)
    cap = "JIKENG TUNNEL · FUJIAN"
    draw.text((x + (w - draw.textlength(cap, font=sans_b(13))) / 2, y + h - 22),
              cap, font=sans_b(13), fill=GREY)


def art_podium(draw, x, y, w, h):
    """A press podium with microphones and a small White House."""
    # White House silhouette
    wx, wy = x + 14, y + 18
    draw.rectangle([wx, wy + 26, wx + 120, wy + 66], fill=(240, 240, 236),
                   outline=INK, width=2)
    draw.rectangle([wx + 34, wy, wx + 86, wy + 26], fill=(240, 240, 236),
                   outline=INK, width=2)
    draw.polygon([(wx + 28, wy), (wx + 60, wy - 18), (wx + 92, wy)],
                 fill=(240, 240, 236), outline=INK, width=2)
    for cx in (wx + 16, wx + 46, wx + 76, wx + 104):
        draw.rectangle([cx, wy + 38, cx + 10, wy + 66], fill=BLUE)
    # podium
    px, py = x + 34, y + 96
    draw.polygon([(px, py), (px + 96, py), (px + 84, py + 62),
                  (px + 12, py + 62)], fill=BLUE, outline=INK, width=2)
    draw.rectangle([px + 28, py + 20, px + 68, py + 44], fill=(252, 250, 244),
                   outline=INK, width=2)
    # microphones
    for mx in (px + 30, px + 66):
        draw.line([(mx, py), (mx + 6, py - 22)], fill=INK, width=3)
        draw.ellipse([mx - 2, py - 32, mx + 14, py - 16], fill=INK)
    cap = "FROM 1 JANUARY"
    draw.text((x + (w - draw.textlength(cap, font=sans_b(12))) / 2, y + h - 22),
              cap, font=sans_b(12), fill=GREY)


# ---------------------------------------------------------------- page

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=INK, width=4)

    # masthead
    title = "THE WORLD IN ONE PAGE"
    tf = fit(d, title, serif_b, 66, 940)
    d.text(((W - d.textlength(title, font=tf)) / 2, 18), title, font=tf,
           fill=INK)
    rule(d, 32, 118, 992, width=3)
    rule(d, 32, 124, 992, width=1)

    # date band
    d.text((32, 136), "SUNDAY, 6 DECEMBER 2026", font=sans_b(24), fill=DARKRED)
    right = "ONE DAY · ONE PAGE · THE WHOLE WORLD"
    d.text((992 - d.textlength(right, font=sans_b(16)), 142), right,
           font=sans_b(16), fill=GREY)
    rule(d, 32, 170, 992, width=2)

    # ---- lead: Fort Hood execution
    y = 186
    y = kicker(d, "UNITED STATES — JUSTICE", 32, y)
    y = headline(d, "FIRING SQUAD EXECUTES", 32, y, 640, max_size=40)
    y = headline(d, "FORT HOOD GUNMAN", 32, y, 640, max_size=40)
    y += 6
    deck = ("Nidal Hasan, 56, was pronounced dead at 1:17 p.m. on "
            "Saturday for the 2009 killing of 13 soldiers — the first "
            "U.S. military execution since 1961, and the first by "
            "firing squad since World War II. The Supreme Court "
            "rejected a last appeal hours before.")
    y = para(d, deck, serif(21), 32, y, 640, 28)
    art_clock_flag(d, 700, 186, 292, 250)
    rule(d, 32, 472, 992, width=2)

    # ---- row 2: Pakistan | China (text left 280, art right 164)
    y = 492
    y2 = kicker(d, "PAKISTAN — BALOCHISTAN", 32, y)
    y2 = headline(d, "EIGHT HOSTAGES KILLED IN MINE SIEGE", 32, y2, 280,
                  max_size=23)
    y2 += 4
    para(d, "Gunmen stormed Barrick's Reko Diq copper-gold camp and "
            "seized about 30 hostages. Troops ended the siege late "
            "Saturday; all seven gunmen dead. Barrick suspends "
            "operations.", serif(16), 32, y2, 280, 21)
    art_mine(d, 320, 492, 164, 176)
    d.line([(512, 492), (512, 668)], fill=GREY, width=1)
    y3 = kicker(d, "CHINA — FUJIAN", 528, y)
    y3 = headline(d, "TUNNEL FIRE KILLS 26 IN CHINA", 528, y3, 280,
                  max_size=23)
    y3 += 4
    para(d, "A truck caught fire in the 2.4 km Jikeng tunnel late "
            "Friday, trapping a bus behind it in thick smoke. 22 "
            "died at the scene, four more in hospital.", serif(16),
            528, y3, 280, 21)
    art_tunnel(d, 816, 492, 176, 176)
    rule(d, 32, 672, 992, width=2)

    # ---- row 3: Waltz | also today
    y = 692
    y4 = kicker(d, "UNITED STATES — POLITICS", 32, y)
    y4 = headline(d, "TRUMP NAMES WALTZ PRESS SECRETARY", 32, y4, 280,
                  max_size=23)
    y4 += 4
    para(d, "U.N. Ambassador Mike Waltz, 52, takes the White House "
            "podium on 1 January, ending a vacancy since October. "
            "He left the national security adviser job after adding "
            "a journalist to a Signal chat.", serif(16), 32, y4, 280, 21)
    art_podium(d, 320, 692, 164, 192)
    d.line([(512, 692), (512, 884)], fill=GREY, width=1)
    # also today
    d.rectangle([528, 692, 992, 884], outline=INK, width=2)
    d.rectangle([528, 692, 992, 720], fill=INK)
    d.text((544, 697), "ALSO TODAY", font=sans_b(19), fill=PAPER)
    yy = 728
    for head, body in [
        ("SPORT — BRENTFORD HOLD CITY 1–1",
         "Thiago's 88th-minute equaliser after Haaland's opener."),
        ("SPORT — HADJAR'S MAIDEN F1 POLE",
         "Fastest in qualifying for the Abu Dhabi Grand Prix."),
        ("MARKETS — BITCOIN BELOW $41,000",
         "Halved in a month on AI encryption fears."),
        ("UKRAINE — 600,000 RUSSIAN DEAD",
         "The UK spy chief's toll of Russian troops killed."),
    ]:
        d.text((544, yy), head, font=sans_b(14), fill=DARKRED)
        yy += 19
        yy = para(d, body, serif(14), 544, yy, 432, 17)
        yy += 3

    # ---- footer
    rule(d, 32, 900, 992, width=2)
    foot = ("Sources: Reuters · AP · CNN · Xinhua · CCTV · WSJ · AFP  —  "
            "every story verified against reports of Sunday 6 December 2026. "
            "Drawn entirely in code — no photographs.")
    para(d, foot, sans(14), 32, 914, 960, 20, color=GREY)
    d.text((32, 972), "THE WORLD IN ONE PAGE — 6 DECEMBER 2026",
           font=sans_b(14), fill=GREY)
    right = "ONE IMAGE · ONE DAY"
    d.text((992 - d.textlength(right, font=sans_b(14)), 972), right,
           font=sans_b(14), fill=GREY)

    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    build().save(out, "PNG")
    print("wrote", out)
