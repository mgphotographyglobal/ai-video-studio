# Prepares the supplied character stills for 2.5D animation (free, local, deterministic):
#   screen shots (green / white device screen): cNN-key.webp = the full still with ONLY the screen keyed transparent
#     (fingers in front of the screen stay); real SevenOS footage is composited behind it at the quad in screens.json
#   other shots: cNN-fg.webp photographer cut-out (rembg isnet-general-use) + cNN-bg.jpg = original with the
#     person region softened (no inpainting blobs), for a gentle parallax
#   cNN-full.jpg: the still at working size
# Usage: python tools/prep_shots.py <dir with cNN-*.jpg> <out dir>
import sys, os, json, glob
import numpy as np, cv2
from PIL import Image
from rembg import remove, new_session

SRC, OUT = sys.argv[1], sys.argv[2]
W, H = 1620, 2880            # 1.5x the 1080x1920 frame: room for push-ins
K = W / 1080
os.makedirs(OUT, exist_ok=True)
sess = new_session("isnet-general-use")
quads = {}

def greenness(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    return g - np.maximum(r, b)

def biggest(m):
    m = cv2.morphologyEx(m.astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    if st[i, cv2.CC_STAT_AREA] < 4000: return None
    return lab == i

def quad_of(comp):
    ys, xs = np.nonzero(comp)
    pts = np.stack([xs, ys], 1).astype(float)
    s, d = pts[:, 0] + pts[:, 1], pts[:, 0] - pts[:, 1]
    tl, br = pts[np.argmin(s)], pts[np.argmax(s)]
    tr, bl = pts[np.argmax(d)], pts[np.argmin(d)]
    return [[round(float(p[0]) / K, 1), round(float(p[1]) / K, 1)] for p in (tl, tr, br, bl)]

def screen_alpha(comp, a, kind):
    """1 = keep, 0 = hole; opens only the (slightly dilated) screen region"""
    region = cv2.dilate(comp.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
    if kind == "green":
        hole = np.clip((greenness(a) - 35) / 45.0, 0, 1) * region
    else:
        hole = np.clip((a.min(axis=2).astype(float) - 205) / 30.0, 0, 1) * region
    hole = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.2)
    return 1 - hole

for f in sorted(glob.glob(os.path.join(SRC, "c[0-9][0-9]-*.jpg"))):
    sid = os.path.basename(f)[:3]
    im = Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS)
    a = np.array(im)
    Image.fromarray(a).save(os.path.join(OUT, f"{sid}-full.jpg"), quality=90)
    kind = "green"
    comp = biggest(greenness(a) > 70)
    if comp is None and sid == "c11":                       # white phone screen
        wm = (a.min(axis=2) > 225) & (np.abs(a[..., 0].astype(int) - a[..., 2]) < 18)
        wm[: int(H * 0.25)] = False
        comp = biggest(wm); kind = "white"
    if comp is not None:
        quads[sid] = {"quad": quad_of(comp), "kind": kind}
        al = screen_alpha(comp, a, kind)
        b = a.copy()
        if kind == "green":                                  # despill green glow on hands/keyboard
            mx = np.maximum(b[..., 0], b[..., 2]).astype(int)
            b[..., 1] = np.minimum(b[..., 1].astype(int), mx + 12).astype(np.uint8)
        Image.fromarray(np.dstack([b, (al * 255).astype(np.uint8)]), "RGBA").save(
            os.path.join(OUT, f"{sid}-key.webp"), quality=92)
        print(sid, kind, quads[sid]["quad"], flush=True)
        continue
    cut = np.array(remove(im, session=sess))
    m = cv2.dilate((cut[..., 3] > 24).astype(np.uint8) * 255, np.ones((31, 31), np.uint8))
    mf = cv2.GaussianBlur(m, (0, 0), 18)[..., None] / 255.0
    soft = cv2.GaussianBlur(a, (0, 0), 22)
    Image.fromarray((a * (1 - mf) + soft * mf).astype(np.uint8)).save(os.path.join(OUT, f"{sid}-bg.jpg"), quality=90)
    Image.fromarray(np.dstack([a, cut[..., 3]]), "RGBA").save(os.path.join(OUT, f"{sid}-fg.webp"), quality=90)
    print(sid, "pair", flush=True)

json.dump(quads, open(os.path.join(OUT, "screens.json"), "w"), indent=1)
