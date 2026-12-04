#!/usr/bin/env python3
"""Brand profile access for compositions and scripts (stdlib only).

  python Scripts/brand.py css   [--brand sevenos]          # :root CSS variables + @font-face for a HyperFrames/Remotion page
  python Scripts/brand.py json  [--brand sevenos]          # the full brand profile
  python Scripts/brand.py offer <id> [--brand sevenos]     # an APPROVED offer as JSON (exit 3 if missing/unapproved/expired)
  python Scripts/brand.py logo  <key> [--brand sevenos]    # absolute path of a logo file (sevenos | sevenos_icon | gallery)

Offers are never baked into templates: a project calls `brand.py offer <id>` at build time, so a withdrawn or
expired offer fails the build instead of shipping.
"""
import argparse, datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(brand, name="brand.json"):
    with open(os.path.join(ROOT, "Assets", "brands", brand, name), encoding="utf-8") as f:
        return json.load(f)


def css(b, font_url_prefix="../../Fonts/"):
    c = b["colors"]
    lines = [f"@font-face{{font-family:'Inter';src:url('{font_url_prefix}Inter-Variable.ttf') format('truetype');font-weight:100 900;}}",
             f"@font-face{{font-family:'Noto Sans Tamil';src:url('{font_url_prefix}NotoSansTamil-Regular.ttf');font-weight:400;}}",
             f"@font-face{{font-family:'Noto Sans Tamil';src:url('{font_url_prefix}NotoSansTamil-Bold.ttf');font-weight:700;}}",
             ":root{"]
    for k, v in c.items():
        if isinstance(v, str) and v.startswith("#"):
            lines.append(f"  --{k.replace('_', '-')}:{v};")
    g = c.get("gradient_logo")
    if g:
        lines.append(f"  --gradient-logo:linear-gradient(120deg,{','.join(g)});")
    lines.append("  --font-head:'Inter',system-ui,sans-serif;--font-tamil:'Noto Sans Tamil','Inter',sans-serif;")
    lines.append("}")
    return "\n".join(lines)


def offer(brand, oid, today=None):
    today = today or datetime.date.today().isoformat()
    for o in load(brand, "offers.json")["offers"]:
        if o["id"] != oid:
            continue
        if o.get("status") != "approved":
            sys.exit(f"offer '{oid}' is not approved (status={o.get('status')}) — ask the owner")
        if o.get("valid_until") and o["valid_until"] < today:
            sys.exit(f"offer '{oid}' expired on {o['valid_until']} — ask the owner")
        if o.get("reconfirm_before_reuse"):
            print(f"note: offer '{oid}' approved {o.get('approved_on')}; re-confirm with the owner before a new video", file=sys.stderr)
        return o
    sys.exit(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["css", "json", "offer", "logo"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--brand", default="sevenos")
    ap.add_argument("--font-prefix", default="../../Fonts/")
    a = ap.parse_args()
    b = load(a.brand)
    if a.cmd == "css":
        print(css(b, a.font_prefix))
    elif a.cmd == "json":
        print(json.dumps(b, ensure_ascii=False, indent=1))
    elif a.cmd == "offer":
        if not a.arg:
            sys.exit("usage: brand.py offer <id>")
        print(json.dumps(offer(a.brand, a.arg), ensure_ascii=False, indent=1))
    elif a.cmd == "logo":
        print(os.path.join(ROOT, b["logos"][a.arg or "sevenos"]["file"]))


if __name__ == "__main__":
    main()
