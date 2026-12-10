#!/usr/bin/env python3
"""Extract genuine album material from the owner's SevenOS Gallery screenshots (Input/flipbook-reel/src, git-ignored)
into album pages for the reel. Photos are only cropped and resampled — never retouched, regenerated or stretched
(every resize keeps the source aspect; page-fit crops trim at most a few % of the edges).

  .venv/bin/python Projects/sevenos-flipbook-reel/tools/prep_assets.py
"""
import os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(ROOT, "Input", "flipbook-reel", "src")
OUT = os.path.join(HERE, "..", "assets", "images", "album")
PW, PH = 740, 1000              # album page (source pages measure 0.73–0.74 w/h)
CREAM = (246, 241, 233)
os.makedirs(OUT, exist_ok=True)


def src(name, box):
    return Image.open(os.path.join(SRC, name)).convert("RGB").crop(box)


def fit_page(im, margin=0):
    """Scale to cover the page area, trimming the minimal edge (aspect preserved)."""
    w, h = PW - 2 * margin, PH - 2 * margin
    s = max(w / im.width, h / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (r.width - w) // 2, (r.height - h) // 2
    page = Image.new("RGB", (PW, PH), CREAM)
    page.paste(r.crop((x, y, x + w, y + h)), (margin, margin))
    return page


def contain_page(im, box_w, top):
    s = box_w / im.width
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    page = Image.new("RGB", (PW, PH), CREAM)
    page.paste(r, ((PW - r.width) // 2, top))
    return page


def save(im, name, q=92):
    im.save(os.path.join(OUT, name), quality=q, optimize=True)
    print(f"{name:22} {im.width}x{im.height}")


# Album-preview screens (Review & Confirm): preview frame at x 484..1564, y 962..1692 on the 2048-wide screenshot
op = src("review-opening.png", (484, 962, 1564, 1692))
s1 = src("review-spread1.png", (484, 962, 1564, 1692))
pages = {
    "p-newborn.jpg": fit_page(op.crop((552, 28, 1054, 708)), 18),          # opening page (right)
    "p-boy-left.jpg": fit_page(s1.crop((24, 16, 534, 716)), 18),           # spread 1 left
    "p-boy-right.jpg": fit_page(s1.crop((546, 16, 1056, 716)), 18),        # spread 1 right
}
# Large tiles of the same album's photos from the gallery grid screen (cadb86e6)
g = lambda x, y, w, h: src("gallery-grid.png", (x, y, x + w, y + h))
pages["p-family.jpg"] = contain_page(g(32, 1144, 984, 984).crop((4, 4, 980, 980)), 640, 150)
pages["p-grandma.jpg"] = fit_page(g(1032, 1144, 484, 605).crop((2, 2, 482, 603)), 18)
pages["p-father.jpg"] = fit_page(g(1532, 1765, 484, 605).crop((2, 2, 482, 603)), 18)
pages["p-father2.jpg"] = fit_page(g(1032, 1765, 484, 605).crop((2, 2, 482, 603)), 18)
pages["p-blank.jpg"] = Image.new("RGB", (PW, PH), CREAM)
for k, v in pages.items():
    save(v, k)

# The product's real album cover ("Family Album") from the gallery landing screen
cov = src("gallery-cover.png", (750 + 44, 1217 + 16, 750 + 520, 1217 + 660))
save(cov.resize((PW, round(PW * cov.height / cov.width)), Image.LANCZOS), "cover.jpg")

# Real spread thumbnails from the album-arrangement screen (low-res: only for distant carousel items)
for i, y in ((2, 1377), (3, 1752)):
    save(src("arrange.png", (950, y, 1378, y + 298)), f"thumb-spread{i}.jpg")

# Flat "PDF export" page for the hook: the opening spread on a plain page, as a PDF viewer would show it
pdf = Image.new("RGB", (PW * 2, PH), (255, 255, 255))
pdf.paste(pages["p-blank.jpg"], (0, 0)); pdf.paste(pages["p-newborn.jpg"], (PW, 0))
save(pdf.resize((1110, 750), Image.LANCZOS), "pdf-spread.jpg", 88)

# Full spreads for the carousel (two real pages side by side, as the album lays them out)
for name, (l, r) in {"spread-a.jpg": ("p-grandma.jpg", "p-newborn.jpg"), "spread-b.jpg": ("p-boy-left.jpg", "p-boy-right.jpg"),
                     "spread-c.jpg": ("p-family.jpg", "p-grandma.jpg"), "spread-d.jpg": ("p-father2.jpg", "p-father.jpg"),
                     "spread-e.jpg": ("p-blank.jpg", "p-newborn.jpg")}.items():
    sp = Image.new("RGB", (PW * 2, PH), CREAM)
    sp.paste(pages[l], (0, 0)); sp.paste(pages[r], (PW, 0))
    save(sp.resize((1110, 750), Image.LANCZOS), name, 90)
