#!/usr/bin/env python3
"""Render the front page for Sunday 6 December 2026 as one PNG.

The page is a broadsheet-style "world in one page": a masthead, a
date line, one lead story, two rows of two stories each, and a
footer naming the sources. Every picture on it is drawn here with
PIL vector shapes; there are no photographs and no network calls,
so the file is identical on every run.

The five stories, all checked against reporting dated 6 December
2026 (morning editions in Asia, evening of 5 December in the US):
  * Fort Hood, Texas: the firing squad execution of Nidal Hasan,
    pronounced dead 1:17 p.m. CT on Saturday, the first U.S.
    military execution since 1961.
  * Reko Diq, Pakistan: eight hostages killed in the siege of
    Barrick's copper-gold camp; all seven gunmen dead; the mine
    shuts down.
  * Fujian, China: 26 killed when a truck fire filled the Jikeng
    road tunnel with smoke and trapped a bus behind it.
  * Washington: Mike Waltz is named the next White House press
    secretary, to start 1 January 2027.
  * Also today: Brentford 1-1 Manchester City; a first F1 pole for
    Isack Hadjar in Abu Dhabi; Bitcoin under $41,000; the British
    spy chief's figure of 600,000 Russian troops killed in Ukraine.

Page geometry (1024 square): outer margin 28, masthead 16-120,
dateline 132-166, lead 176-468, middle row 488-672, bottom row
692-884, footer 900-1004. Middle and bottom rows are two cells
of 464 wide each; inside a cell the words take 280 and the
drawing takes the remaining 168.
"""
import math

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
MARGIN = 28
RIGHT = SIDE - MARGIN
CELL_W = 464
TEXT_W = 280
ART_W = 168

PAPER_RGB = (248, 244, 233)
INK_RGB = (22, 22, 22)
CRIMSON = (176, 30, 36)
WINE = (118, 16, 22)
NAVY = (30, 58, 104)
BRASS = (200, 158, 46)
ASH = (98, 94, 84)
EMBER = (216, 112, 32)
LEAF = (36, 118, 62)
CHALK = (252, 250, 244)

DEJAVU = "/usr/share/fonts/truetype/dejavu/"


def serif_bold(sz):
    return ImageFont.truetype(DEJAVU + "DejaVuSerif-Bold.ttf", sz)


def serif_plain(sz):
    return ImageFont.truetype(DEJAVU + "DejaVuSerif.ttf", sz)


def sans_bold(sz):
    return ImageFont.truetype(DEJAVU + "DejaVuSans-Bold.ttf", sz)


def sans_plain(sz):
    return ImageFont.truetype(DEJAVU + "DejaVuSans.ttf", sz)


def shrink_to_fit(canvas, text, loader, top, width):
    """Biggest size at or under `top` where `text` fits `width`."""
    size = top
    while size > 10:
        face = loader(size)
        if canvas.textlength(text, font=face) <= width:
            return face
        size -= 1
    return loader(10)


def flow_text(canvas, text, face, x, y, width, gap, colour=INK_RGB):
    """Greedy word wrap; returns the y just below the last line."""
    for block in text.split("\n"):
        words = block.split()
        if not words:
            y += gap
            continue
        line = words[0]
        for word in words[1:]:
            trial = line + " " + word
            if canvas.textlength(trial, font=face) <= width:
                line = trial
            else:
                canvas.text((x, y), line, font=face, fill=colour)
                y += gap
                line = word
        canvas.text((x, y), line, font=face, fill=colour)
        y += gap
    return y


def divider(canvas, y, x0=MARGIN, x1=RIGHT, colour=INK_RGB, px=2):
    canvas.line([(x0, y), (x1, y)], fill=colour, width=px)


def flag_section(canvas, text, x, y):
    canvas.text((x, y), text, font=sans_bold(17), fill=CRIMSON)
    return y + 24


def big_headline(canvas, text, x, y, width, top=34):
    face = shrink_to_fit(canvas, text, serif_bold, top, width)
    return flow_text(canvas, text, face, x, y, width, face.size + 6)


def centred(canvas, text, face, cx, y, colour=INK_RGB):
    canvas.text((cx - canvas.textlength(text, font=face) / 2, y), text,
                font=face, fill=colour)


# ------------------------------------------------------------------ art

def draw_clock_and_flag(canvas, x, y, w, h):
    """Clock stopped at 1:17, and a Stars and Stripes at half-mast."""
    cx, cy, r = x + 74, y + h // 2 - 14, 68
    canvas.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK_RGB,
                   width=5, fill=CHALK)
    canvas.ellipse([cx - r, cy - r, cx + r, cy + r], outline=BRASS, width=2)
    for tick in range(12):
        ang = math.radians(tick * 30)
        x0 = cx + int((r - 13) * math.sin(ang))
        y0 = cy - int((r - 13) * math.cos(ang))
        x1 = cx + int((r - 5) * math.sin(ang))
        y1 = cy - int((r - 5) * math.cos(ang))
        canvas.line([(x0, y0), (x1, y1)], fill=INK_RGB, width=3)
    hour_ang = math.radians(38)
    canvas.line([(cx, cy), (cx + int(36 * math.sin(hour_ang)),
                             cy - int(36 * math.cos(hour_ang)))],
                fill=INK_RGB, width=6)
    min_ang = math.radians(102)
    canvas.line([(cx, cy), (cx + int(54 * math.sin(min_ang)),
                             cy - int(54 * math.cos(min_ang)))],
                fill=INK_RGB, width=4)
    canvas.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=CRIMSON)
    centred(canvas, "1:17 P.M. SATURDAY", sans_bold(16), cx, cy + r + 8,
            colour=WINE)
    centred(canvas, "FORT HOOD, TEXAS", sans_bold(13), cx, cy + r + 30,
            colour=ASH)
    pole = x + 198
    canvas.line([(pole, y + 12), (pole, y + h - 40)], fill=INK_RGB, width=5)
    canvas.ellipse([pole - 5, y + 6, pole + 5, y + 16], fill=BRASS)
    fx, fy, fw, fh = pole + 5, y + 52, 84, 54
    for stripe in range(7):
        shade = CRIMSON if stripe % 2 == 0 else CHALK
        canvas.rectangle([fx, fy + stripe * fh // 7,
                          fx + fw, fy + (stripe + 1) * fh // 7], fill=shade)
    canvas.rectangle([fx, fy, fx + 34, fy + fh * 4 // 7], fill=NAVY)
    for row in range(3):
        for col in range(4):
            canvas.ellipse([fx + 5 + col * 8, fy + 5 + row * 8,
                            fx + 9 + col * 8, fy + 9 + row * 8], fill=CHALK)
    centred(canvas, "FLAG AT HALF-MAST", sans_bold(13), x + w // 2, y + h - 22,
            colour=ASH)


def draw_mine_scene(canvas, x, y, w, h):
    """Ridge line, adit mouth, crossed picks, round warning sign."""
    canvas.polygon([(x, y + h - 30), (x + 58, y + 44), (x + 116, y + h - 30)],
                   fill=(152, 152, 147), outline=INK_RGB, width=2)
    canvas.polygon([(x + 44, y + h - 30), (x + 108, y + 24),
                    (x + 176, y + h - 30)],
                   fill=(112, 112, 107), outline=INK_RGB, width=2)
    canvas.polygon([(x + 98, y + 28), (x + 102, y + 14), (x + 118, y + 28)],
                   fill=CHALK)
    mx, my = x + 50, y + h - 86
    canvas.rectangle([mx, my, mx + 76, y + h - 30], fill=(72, 64, 56),
                     outline=INK_RGB, width=3)
    canvas.pieslice([mx, my - 24, mx + 76, my + 24], 180, 360,
                    fill=(72, 64, 56), outline=INK_RGB, width=3)
    canvas.rectangle([mx + 26, my + 22, mx + 50, y + h - 30],
                     fill=(30, 26, 22))
    canvas.line([(mx + 8, my - 30), (mx + 68, my - 56)], fill=INK_RGB,
                width=5)
    canvas.line([(mx + 68, my - 30), (mx + 8, my - 56)], fill=INK_RGB,
                width=5)
    sx, sy, sr = x + 140, y + 30, 20
    canvas.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=BRASS,
                   outline=INK_RGB, width=3)
    centred(canvas, "!", sans_bold(24), sx, sy - 16)
    centred(canvas, "REKO DIQ · BALOCHISTAN", sans_bold(13), x + w // 2,
            y + h - 22, colour=ASH)


def draw_tunnel_fire(canvas, x, y, w, h):
    """Tunnel bore with flame tongues and smoke rings inside it."""
    tx, ty, tw, th = x + 12, y + 26, 140, 108
    canvas.rectangle([tx, ty, tx + tw, ty + th], fill=(62, 54, 46),
                     outline=INK_RGB, width=3)
    canvas.pieslice([tx, ty - 30, tx + tw, ty + 60], 180, 360,
                    fill=(62, 54, 46), outline=INK_RGB, width=3)
    fx, fy = tx + tw // 2, ty + th - 8
    canvas.polygon([(fx - 34, fy), (fx - 16, fy - 44), (fx - 3, fy - 16),
                    (fx + 13, fy - 56), (fx + 21, fy - 24), (fx + 34, fy),
                    (fx, fy + 8)], fill=EMBER)
    canvas.polygon([(fx - 16, fy), (fx - 5, fy - 28), (fx + 5, fy - 10),
                    (fx + 16, fy), (fx, fy + 5)], fill=BRASS)
    for sx, sy, sr in [(tx + 26, ty + 22, 9), (tx + 52, ty + 12, 11),
                       (tx + 84, ty + 22, 9), (tx + 108, ty + 14, 10)]:
        canvas.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                       outline=(182, 177, 167), width=3)
    centred(canvas, "JIKENG TUNNEL · FUJIAN", sans_bold(13), x + w // 2,
            y + h - 22, colour=ASH)


def draw_podium_scene(canvas, x, y, w, h):
    """White House front, then a lectern with two microphones."""
    wx, wy = x + 14, y + 18
    canvas.rectangle([wx, wy + 26, wx + 120, wy + 66], fill=CHALK,
                     outline=INK_RGB, width=2)
    canvas.rectangle([wx + 34, wy, wx + 86, wy + 26], fill=CHALK,
                     outline=INK_RGB, width=2)
    canvas.polygon([(wx + 28, wy), (wx + 60, wy - 18), (wx + 92, wy)],
                   fill=CHALK, outline=INK_RGB, width=2)
    for cx in (wx + 16, wx + 46, wx + 76, wx + 104):
        canvas.rectangle([cx, wy + 38, cx + 10, wy + 66], fill=NAVY)
    px, py = x + 34, y + 96
    canvas.polygon([(px, py), (px + 96, py), (px + 84, py + 62),
                    (px + 12, py + 62)], fill=NAVY, outline=INK_RGB, width=2)
    canvas.rectangle([px + 28, py + 20, px + 68, py + 44], fill=CHALK,
                     outline=INK_RGB, width=2)
    for mx in (px + 30, px + 66):
        canvas.line([(mx, py), (mx + 6, py - 22)], fill=INK_RGB, width=3)
        canvas.ellipse([mx - 2, py - 32, mx + 14, py - 16], fill=INK_RGB)
    centred(canvas, "FROM 1 JANUARY", sans_bold(12), x + w // 2, y + h - 22,
            colour=ASH)


# ------------------------------------------------------------------ page

def story_cell(canvas, x, y, kick, head, body, artist):
    """One 464-wide cell: kicker, headline, body left; art right."""
    yy = flag_section(canvas, kick, x, y)
    yy = big_headline(canvas, head, x, yy, TEXT_W, top=23)
    yy += 4
    flow_text(canvas, body, serif_plain(16), x, yy, TEXT_W, 21)
    artist(canvas, x + TEXT_W + 16, y, ART_W, 176)


def render_page():
    img = Image.new("RGB", (SIDE, SIDE), PAPER_RGB)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, SIDE - 1, SIDE - 1], outline=INK_RGB, width=4)

    masthead = "THE WORLD IN ONE PAGE"
    face = shrink_to_fit(d, masthead, serif_bold, 66, 940)
    centred(d, masthead, face, SIDE // 2, 16)
    divider(d, 116, px=3)
    divider(d, 122, px=1)

    d.text((MARGIN, 134), "SUNDAY, 6 DECEMBER 2026", font=sans_bold(24),
           fill=WINE)
    tag = "ONE DAY · ONE PAGE · THE WHOLE WORLD"
    d.text((RIGHT - d.textlength(tag, font=sans_bold(16)), 140), tag,
           font=sans_bold(16), fill=ASH)
    divider(d, 168, px=2)

    # ---- lead story: the Fort Hood execution
    y = 184
    y = flag_section(d, "UNITED STATES — JUSTICE", MARGIN, y)
    y = big_headline(d, "FIRING SQUAD EXECUTES", MARGIN, y, 640, top=40)
    y = big_headline(d, "FORT HOOD GUNMAN", MARGIN, y, 640, top=40)
    y += 6
    lead = ("Nidal Hasan, 56, was pronounced dead at 1:17 p.m. on "
            "Saturday for the 2009 killing of 13 soldiers — the first "
            "U.S. military execution since 1961, and the first by "
            "firing squad since World War II. The Supreme Court "
            "rejected a last appeal hours before.")
    flow_text(d, lead, serif_plain(21), MARGIN, y, 640, 28)
    draw_clock_and_flag(d, 700, 184, 292, 250)
    divider(d, 470, px=2)

    # ---- middle row: Pakistan and China
    story_cell(d, MARGIN, 490, "PAKISTAN — BALOCHISTAN",
               "EIGHT HOSTAGES KILLED IN MINE SIEGE",
               "Gunmen stormed Barrick's Reko Diq copper-gold camp and "
               "seized about 30 hostages. Troops ended the siege late "
               "Saturday; all seven gunmen dead. Barrick suspends "
               "operations.", draw_mine_scene)
    d.line([(512, 490), (512, 668)], fill=ASH, width=1)
    story_cell(d, 528, 490, "CHINA — FUJIAN",
               "TUNNEL FIRE KILLS 26 IN CHINA",
               "A truck caught fire in the 2.4 km Jikeng tunnel late "
               "Friday, trapping a bus behind it in thick smoke. 22 "
               "died at the scene, four more in hospital.",
               draw_tunnel_fire)
    divider(d, 672, px=2)

    # ---- bottom row: Waltz, and the day's other stories
    y = 692
    y2 = flag_section(d, "UNITED STATES — POLITICS", MARGIN, y)
    y2 = big_headline(d, "TRUMP NAMES WALTZ PRESS SECRETARY", MARGIN, y2,
                      TEXT_W, top=23)
    y2 += 4
    flow_text(d, "U.N. Ambassador Mike Waltz, 52, takes the White House "
                 "podium on 1 January, ending a vacancy since October. "
                 "He left the national security adviser job after adding "
                 "a journalist to a Signal chat.", serif_plain(16),
              MARGIN, y2, TEXT_W, 21)
    draw_podium_scene(d, MARGIN + TEXT_W + 16, y, ART_W, 192)
    d.line([(512, 692), (512, 884)], fill=ASH, width=1)

    d.rectangle([528, 692, 992, 884], outline=INK_RGB, width=2)
    d.rectangle([528, 692, 992, 720], fill=INK_RGB)
    d.text((544, 697), "ALSO TODAY", font=sans_bold(19), fill=PAPER_RGB)
    yy = 728
    extras = [
        ("SPORT — BRENTFORD HOLD CITY 1–1",
         "Thiago's 88th-minute equaliser after Haaland's opener."),
        ("SPORT — HADJAR'S MAIDEN F1 POLE",
         "Fastest in qualifying for the Abu Dhabi Grand Prix."),
        ("MARKETS — BITCOIN BELOW $41,000",
         "Halved in a month on AI encryption fears."),
        ("UKRAINE — 600,000 RUSSIAN DEAD",
         "The UK spy chief's toll of Russian troops killed."),
    ]
    for head, body in extras:
        d.text((544, yy), head, font=sans_bold(14), fill=WINE)
        yy += 19
        yy = flow_text(d, body, serif_plain(14), 544, yy, 432, 17)
        yy += 3

    # ---- footer
    divider(d, 900, px=2)
    credit = ("Sources: Reuters · AP · CNN · Xinhua · CCTV · WSJ · AFP  —  "
              "every story verified against reports of Sunday 6 December "
              "2026. Drawn entirely in code — no photographs.")
    flow_text(d, credit, sans_plain(14), MARGIN, 914, 960, 20, colour=ASH)
    d.text((MARGIN, 972), "THE WORLD IN ONE PAGE — 6 DECEMBER 2026",
           font=sans_bold(14), fill=ASH)
    tail = "ONE IMAGE · ONE DAY"
    d.text((RIGHT - d.textlength(tail, font=sans_bold(14)), 972), tail,
           font=sans_bold(14), fill=ASH)

    return img


if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    render_page().save(target, "PNG")
    print("wrote", target)
