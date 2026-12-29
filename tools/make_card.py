#!/usr/bin/env python3
"""Build the Emergency Support Services email signature cards as sliced images.

Dark mode in email apps (Front, Gmail, Outlook, Apple Mail) recolors HTML
backgrounds and text but leaves images alone, so the whole card is drawn as
images. The card is drawn once per person and cut into slices so each phone,
email and website line keeps its own link.

Design: the ESS card already in use (sky blue card, name on the left, the ESS
badge in the middle, icon lines on the right, the mountain and fire scene along
the bottom), rebuilt as images (Nov 5, 2026).

Usage:
  python3 tools/make_card.py --name "First Last" --email first@firesupport.com --cell "480-666-0000"
  python3 tools/make_card.py --name "First Last" --title "Director of Technology" --email ... --cell ...

Writes shared slices to common/ and the person's slices plus signature.html to
people/<slug>/. Don't rename, move or delete published files: live signatures
load them from this repo through jsDelivr (raw.githubusercontent.com drops some
image loads). jsDelivr can take up to 12 hours to show a changed file.

Shared inbox cards: put "|" in --name to break it over two lines, --slug to set
the folder, and leave out --cell to show the main number only. --order adds the
24/7 ordering line above the main number, both labeled.
"""
import argparse
import os
import re
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(REPO, "art")
RAW = os.environ.get("ESS_SIG_RAW", "https://cdn.jsdelivr.net/gh/emergencysupportservices/ess-email-signature@main")
K = 2  # stored at 2x, shown at 1x

SKY = (209, 235, 248)       # card background
NAME = (7, 51, 80)          # name color
TEXT = (49, 75, 102)        # line text color

INTER = "/usr/share/fonts/opentype/inter"
F_NAME = os.path.join(INTER, "Inter-ExtraBold.otf")
F_TEXT = os.path.join(INTER, "Inter-Bold.otf")

MAIN = "702-577-2326"
WEB = "firesupport.com"
WEB_URL = "https://firesupport.com"
ADDR = ["3225 McLeod Dr, Suite 100,", "Las Vegas, NV 89121"]  # mailing address (ESS rule 14)

W = 600
TOP_H = 139          # name, logo and lines
MTN_H = 96           # mountain and fire scene
H = TOP_H + MTN_H
NAME_W = 192         # name column (20 px left padding)
LOGO_X, LOGO_W = 192, 192
COL_X = 384          # lines column
COL_W = W - COL_X
ICON_X = 387         # icon column inside the lines column
TEXT_X = 408
ORDER_ROWS = {"order": (0, 31), "phone": (31, 52), "email": (52, 73), "web": (73, 94), "addr": (94, TOP_H)}
ROWS = {"phone": (24, 47), "email": (47, 71), "web": (71, 94), "addr": (94, TOP_H)}


def f(path, px):
    return ImageFont.truetype(path, int(round(px * K)))


def paste_art(img, name, box_w, box_h, x, y):
    art = Image.open(os.path.join(ART, name)).convert("RGBA").resize((box_w * K, box_h * K), Image.LANCZOS)
    img.paste(art, (x * K, y * K), art)


def logo_img():
    """The ESS badge with its white background removed (flood fill from the corners)."""
    cache = os.path.join(ART, "ess-badge.png")
    if not os.path.exists(cache):
        im = Image.open(os.path.join(ART, "ESS-logo-no-border.jpg")).convert("RGB")
        im.thumbnail((1200, 1200), Image.LANCZOS)
        im = im.convert("RGBA")
        for c in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
            ImageDraw.floodfill(im, c, (255, 255, 255, 0), thresh=60)
        im.save(cache)
    return Image.open(cache)


def line(d, y_mid, text, fnt):
    d.text((TEXT_X * K, y_mid * K), text, font=fnt, fill=TEXT, anchor="lm")


def draw_card(name, title, cell, email, order=None):
    img = Image.new("RGBA", (W * K, H * K), SKY + (255,))
    d = ImageDraw.Draw(img)
    # name, shrunk to fit its column if needed
    size = 24
    parts = name.split("|")
    while size > 16 and max(d.textlength(p, font=f(F_NAME, size)) for p in parts) / K > NAME_W - 26:
        size -= 1
    if len(parts) > 1:
        gap = round(size * 1.25)
        for i, p in enumerate(parts):
            y = 69 + (i - (len(parts) - 1) / 2) * gap
            d.text((20 * K, y * K), p, font=f(F_NAME, size), fill=NAME, anchor="lm")
    elif title:
        d.text((20 * K, 62 * K), name, font=f(F_NAME, size), fill=NAME, anchor="ls")
        d.text((20 * K, 82 * K), title, font=f(F_TEXT, 12), fill=TEXT, anchor="ls")
    else:
        d.text((20 * K, 69 * K), name, font=f(F_NAME, size), fill=NAME, anchor="lm")
    # badge, 100 px tall, centered in its column
    lg = logo_img()
    lh = 100
    lw = round(lg.width * lh / lg.height)
    lg = lg.resize((lw * K, lh * K), Image.LANCZOS)
    img.paste(lg, ((LOGO_X + (LOGO_W - lw) // 2) * K, 20 * K), lg)
    # lines with their icons
    ft = f(F_TEXT, 12)
    if order:
        paste_art(img, "phone.png", 16, 17, ICON_X, 12)
        line(d, 20, f"24/7 Ordering {order}", ft)
        paste_art(img, "phone.png", 16, 17, ICON_X, 33)
        line(d, 41, f"Main office {MAIN}", ft)
        paste_art(img, "email.png", 16, 17, ICON_X, 54)
        line(d, 62, email, ft)
        paste_art(img, "link.png", 16, 13, ICON_X, 77)
        line(d, 83, WEB, ft)
    else:
        paste_art(img, "phone.png", 16, 17, ICON_X, 28)
        line(d, 36, f"{MAIN} | {cell}" if cell else MAIN, ft)
        paste_art(img, "email.png", 16, 17, ICON_X, 51)
        line(d, 59, email, ft)
        paste_art(img, "link.png", 16, 13, ICON_X, 76)
        line(d, 82, WEB, ft)
    paste_art(img, "location.png", 16, 22, ICON_X, 101)
    line(d, 105, ADDR[0], ft)
    line(d, 121, ADDR[1], ft)
    # mountain and fire scene along the bottom
    paste_art(img, "mountains.png", W, MTN_H, 0, TOP_H)
    return img.convert("RGB"), d


def split_x(d):
    """Where the main number ends and the cell part starts on the phone line."""
    ft = f(F_TEXT, 12)
    return int(TEXT_X + d.textlength(MAIN + " ", font=ft) / K) - 1


def crop(img, x, y, w, h):
    return img.crop((x * K, y * K, (x + w) * K, (y + h) * K))


def save(img, rel):
    path = os.path.join(REPO, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)
    return rel


def tel(num):
    return "tel:+1" + re.sub(r"\D", "", num)


def img_tag(rel, w, h, alt, href=None):
    tag = (f'<img src="{RAW}/{rel}" width="{w}" height="{h}" alt="{alt}" '
           f'style="display:block;border:0;outline:none;width:{w}px;height:{h}px;">')
    if href:
        tag = f'<a href="{href}" target="_blank" style="text-decoration:none;">{tag}</a>'
    return tag


def td(inner, extra=""):
    return f'<td style="padding:0;line-height:0;font-size:0;{extra}">{inner}</td>'


def table(width, rows):
    t = 'cellpadding="0" cellspacing="0" border="0"'
    return (f'<table {t} width="{width}" style="border-collapse:collapse;width:{width}px;"><tbody>'
            + "".join(rows) + '</tbody></table>')


def build(name, email, cell=None, title=None, slug=None, order=None):
    slug = slug or re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    card, d = draw_card(name, title, cell, email, order)
    if order:
        return build_order(card, name.replace("|", " "), email, order, slug)
    sx = split_x(d)
    name = name.replace("|", " ")
    common = {
        "logo": save(crop(card, LOGO_X, 0, LOGO_W, TOP_H), "common/logo-block.png"),
        "top": save(crop(card, COL_X, 0, COL_W, ROWS["phone"][0]), "common/lines-top.png"),
        "web": save(crop(card, COL_X, ROWS["web"][0], COL_W, ROWS["web"][1] - ROWS["web"][0]), "common/web.png"),
        "addr": save(crop(card, COL_X, ROWS["addr"][0], COL_W, ROWS["addr"][1] - ROWS["addr"][0]), "common/address.png"),
        "mtn": save(crop(card, 0, TOP_H, W, MTN_H), "common/mountains.png"),
    }
    py0, py1 = ROWS["phone"]
    ph = py1 - py0
    ey0, ey1 = ROWS["email"]
    if cell:
        common["phone"] = save(crop(card, COL_X, py0, sx - COL_X, ph), "common/phone-main.png")
        cell_rel = save(crop(card, sx, py0, W - sx, ph), f"people/{slug}/cell.png")
        phone_row = td(table(COL_W, [
            "<tr>" + td(img_tag(common["phone"], sx - COL_X, ph, "Phone " + MAIN, tel(MAIN)))
            + td(img_tag(cell_rel, W - sx, ph, "Cell " + cell, tel(cell))) + "</tr>"]))
    else:
        rel = save(crop(card, COL_X, py0, COL_W, ph), f"people/{slug}/phone.png")
        phone_row = td(img_tag(rel, COL_W, ph, "Phone " + MAIN, tel(MAIN)))
    name_rel = save(crop(card, 0, 0, NAME_W, TOP_H), f"people/{slug}/name.png")
    email_rel = save(crop(card, COL_X, ey0, COL_W, ey1 - ey0), f"people/{slug}/email.png")
    alt_name = f"{name}, {title} | Emergency Support Services" if title else f"{name} | Emergency Support Services"
    if name == "Emergency Support Services":
        alt_name = name
    lines = table(COL_W, [
        "<tr>" + td(img_tag(common["top"], COL_W, py0, "")) + "</tr>",
        "<tr>" + phone_row + "</tr>",
        "<tr>" + td(img_tag(email_rel, COL_W, ey1 - ey0, "Email " + email, "mailto:" + email)) + "</tr>",
        "<tr>" + td(img_tag(common["web"], COL_W, ROWS["web"][1] - ROWS["web"][0], WEB, WEB_URL)) + "</tr>",
        "<tr>" + td(img_tag(common["addr"], COL_W, ROWS["addr"][1] - ROWS["addr"][0],
                            "Mailing address " + " ".join(ADDR))) + "</tr>",
    ])
    html = table(W, [
        "<tr>" + td(img_tag(name_rel, NAME_W, TOP_H, alt_name))
        + td(img_tag(common["logo"], LOGO_W, TOP_H, "Emergency Support Services", WEB_URL))
        + td(lines, "vertical-align:top;") + "</tr>",
        f'<tr><td colspan="3" style="padding:0;line-height:0;font-size:0;">'
        + img_tag(common["mtn"], W, MTN_H, "", WEB_URL) + "</td></tr>",
    ])
    with open(os.path.join(REPO, f"people/{slug}/signature.html"), "w") as fh:
        fh.write(html)
    card.save(os.path.join(REPO, f"people/{slug}/preview.png"))
    return slug


def build_order(card, name, email, order, slug):
    """Card with the ordering line: its own line slices, the shared logo, address and scene."""
    def part(key, fname):
        y0, y1 = ORDER_ROWS[key]
        return save(crop(card, COL_X, y0, COL_W, y1 - y0), f"people/{slug}/{fname}.png"), y1 - y0
    name_rel = save(crop(card, 0, 0, NAME_W, TOP_H), f"people/{slug}/name.png")
    rows = []
    for key, fname, alt, href in [
            ("order", "line-order", "24/7 Ordering " + order, tel(order)),
            ("phone", "line-main", "Main office " + MAIN, tel(MAIN)),
            ("email", "line-email", "Email " + email, "mailto:" + email),
            ("web", "line-web", WEB, WEB_URL)]:
        rel, h = part(key, fname)
        rows.append("<tr>" + td(img_tag(rel, COL_W, h, alt, href)) + "</tr>")
    rows.append("<tr>" + td(img_tag("common/address.png", COL_W, ROWS["addr"][1] - ROWS["addr"][0],
                                     "Mailing address " + " ".join(ADDR))) + "</tr>")
    html = table(W, [
        "<tr>" + td(img_tag(name_rel, NAME_W, TOP_H, f"{name} | Emergency Support Services"))
        + td(img_tag("common/logo-block.png", LOGO_W, TOP_H, "Emergency Support Services", WEB_URL))
        + td(table(COL_W, rows), "vertical-align:top;") + "</tr>",
        '<tr><td colspan="3" style="padding:0;line-height:0;font-size:0;">'
        + img_tag("common/mountains.png", W, MTN_H, "", WEB_URL) + "</td></tr>",
    ])
    with open(os.path.join(REPO, f"people/{slug}/signature.html"), "w") as fh:
        fh.write(html)
    card.save(os.path.join(REPO, f"people/{slug}/preview.png"))
    return slug


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--email", required=True)
    ap.add_argument("--cell")
    ap.add_argument("--title")
    ap.add_argument("--slug")
    ap.add_argument("--order")
    a = ap.parse_args()
    print("people/" + build(a.name, a.email, a.cell, a.title, a.slug, a.order) + "/signature.html")
