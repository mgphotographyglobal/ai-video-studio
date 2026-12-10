# Builds the screen plates for the Studio Branding reel from the owner's genuine SevenOS Gallery screenshots.
#   .venv/bin/python Projects/sevenos-branding-reel/tools/prep_plates.py            (client photos privacy-blurred)
#   PRIVACY=0 .venv/bin/python ...                                                  (only if the family consented)
# Inputs (git-ignored): Input/branding-reel/IMG_2548.png (Settings), IMG_2549.png (client gallery top),
# IMG_2550.png (client gallery bottom). Outputs (git-ignored): assets/plates/*.png
# Pixels are only cropped, stitched and (for client photos) blurred; the UI is never redrawn or retouched.
import os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(ROOT, "..", "..", "Input", "branding-reel")
OUT = os.path.join(ROOT, "assets", "plates")
PRIVACY = os.environ.get("PRIVACY", "1") != "0"
D = 2048 / 1499  # display-coordinate (as viewed) -> native pixels
os.makedirs(OUT, exist_ok=True)


def load(n):
    return Image.open(os.path.join(INP, n)).convert("RGB")


def nb(x0, y0, x1, y1):
    return tuple(int(round(v * D)) for v in (x0, y0, x1, y1))


# 1. Settings: the Gallery branding card only. The sidebar (signed-in email), the Mobile number section and the
#    Account section (private name + email) are all outside this crop.
s = load("IMG_2548.png")
card = s.crop((500, 540, 1872, 1646))
card.save(os.path.join(OUT, "settings.png"))
print("settings", card.size)

# 2. Client gallery: stitch IMG_2549 (hero + rows 1-2) and IMG_2550 (rows 3-4 + footer). Row 2 matches exactly
#    with IMG_2550 at y - 1256 (mean abs diff 0.0), so the seam is invisible.
a, b = load("IMG_2549.png"), load("IMG_2550.png")
TOP, SEAM, OFF = 264, 2498, 1256          # 264 = below the browser chrome
long = Image.new("RGB", (2048, (SEAM - TOP) + (2732 - (SEAM - OFF))))
long.paste(a.crop((0, TOP, 2048, SEAM)), (0, 0))
long.paste(b.crop((0, SEAM - OFF, 2048, 2732)), (0, SEAM - TOP))
HERO_H = int(round(802 * D)) - TOP       # hero ends at display y 802

if PRIVACY:
    arr = np.asarray(long).astype(np.int16)
    blurred = long.filter(ImageFilter.GaussianBlur(30))
    out = long.copy()
    # Hero: blur the whole photo, then restore sharp text patches (logo + studio name, title, category, button).
    hero_mask = Image.new("L", long.size, 0)
    hero_mask.paste(255, (0, 0, 2048, HERO_H))
    keep = Image.new("L", long.size, 0)
    for x0, y0, x1, y1 in [(40, 220, 315, 296), (40, 500, 640, 602), (40, 608, 195, 662), (40, 676, 272, 762)]:
        X0, Y0, X1, Y1 = nb(x0, y0, x1, y1)
        keep.paste(255, (X0, Y0 - TOP, X1, Y1 - TOP))
    keep = keep.filter(ImageFilter.GaussianBlur(6))
    hero_mask = Image.fromarray(np.clip(np.asarray(hero_mask, np.int16) - np.asarray(keep, np.int16), 0, 255).astype(np.uint8))
    out = Image.composite(blurred, out, hero_mask)
    # Grid: every photo tile = connected region that differs from the cream page, below the filter chips.
    cream = arr[HERO_H + 40, 8]
    diff = np.abs(arr - cream).sum(2) > 18
    diff[: HERO_H + int(140 * D)] = False                       # skip hero + "All photos / Home Shoot" chips
    lab, n = ndimage.label(ndimage.binary_opening(diff, iterations=3))
    tiles = []
    for sl in ndimage.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (x1 - x0) > 300 and (y1 - y0) > 300:
            tiles.append((x0, y0, x1, y1))
    for x0, y0, x1, y1 in tiles:                                # blur inside each tile only: edges stay crisp
        t = long.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(30))
        out.paste(t, (x0, y0))
    print("tiles blurred", len(tiles), sorted(tiles, key=lambda r: (r[1], r[0]))[:3], "...")
    long = out

long.save(os.path.join(OUT, "client.png"))
print("client", long.size, "hero_h", HERO_H, "privacy", PRIVACY)
