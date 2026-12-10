#!/usr/bin/env python3
"""Guarded adapter for paid / GPU generative-video providers. DRY-RUN by default — never spends money on its own.

  python Scripts/integrations/genai_adapter.py list
  python Scripts/integrations/genai_adapter.py plan  --provider kling --prompt "..." [--image still.jpg] [--seconds 5] [--aspect 9:16]
  python Scripts/integrations/genai_adapter.py check --provider runway

`plan` writes a job file under Output/genai/ describing exactly what would be sent (prompt, inputs, provider, key
variable) so the owner can approve it. There is deliberately no `run` command in this repo: a real call needs, all at
once, (1) an owner approval id in config/integrations.json "approvals", (2) the key in the environment, (3) the provider
enabled, and (4) a provider client written against its *current* docs in a reviewed commit. Until then the studio
uses the free local path: stills + HyperFrames/Remotion/Blender camera moves (2.5D parallax), labelled as animation,
never as generated live-action footage.
"""
import argparse, datetime, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_cfg():
    real = os.path.join(ROOT, "config", "integrations.json")
    path = real if os.path.exists(real) else os.path.join(ROOT, "config", "integrations.example.json")
    return json.load(open(path)), path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["list", "plan", "check"])
    ap.add_argument("--provider"); ap.add_argument("--prompt", default="")
    ap.add_argument("--image", action="append", default=[]); ap.add_argument("--seconds", type=float, default=5)
    ap.add_argument("--aspect", default="9:16")
    a = ap.parse_args()
    cfg, path = load_cfg()
    prov = cfg["providers"]
    if a.cmd == "list":
        for k, p in prov.items():
            key = p.get("key_env"); have = bool(key and os.environ.get(key))
            print(f"{k:13} {p['kind']:42} {p['billing']:38} enabled={p.get('enabled', False)!s:5} key={'set' if have else ('n/a' if not key else 'missing')}")
        print(f"(config: {os.path.relpath(path, ROOT)}; mode: {cfg['policy']['default_mode']})")
        return
    if a.provider not in prov:
        sys.exit(f"unknown provider; choose from {', '.join(prov)}")
    p = prov[a.provider]
    key = p.get("key_env")
    status = {
        "provider": a.provider, "enabled": p.get("enabled", False),
        "key_env": key, "key_present": bool(key and os.environ.get(key)),  # value is never read into output
        "approved": any(x.get("provider") == a.provider for x in cfg.get("approvals", [])),
        "billing": p["billing"],
    }
    if a.cmd == "check":
        print(json.dumps(status, indent=1))
        return
    for img in a.image:
        if not os.path.exists(img):
            sys.exit(f"missing input {img}")
    job = {
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "mode": "DRY-RUN (no request sent)", **status,
        "request": {"prompt": a.prompt, "images": [os.path.relpath(i, ROOT) for i in a.image],
                    "seconds": a.seconds, "aspect": a.aspect},
        "brand_asset_upload": "BLOCKED unless policy.upload_brand_assets is true and the owner approved this job",
        "to_execute": ["owner approves cost + content", "add approval to config/integrations.json",
                       "export the key via the environment's credentials", "implement/verify the provider client against current docs"],
    }
    os.makedirs(os.path.join(ROOT, "Output", "genai"), exist_ok=True)
    jid = hashlib.sha1(json.dumps(job["request"], sort_keys=True).encode()).hexdigest()[:10]
    out = os.path.join(ROOT, "Output", "genai", f"{a.provider}-{jid}.json")
    json.dump(job, open(out, "w"), indent=1)
    print(json.dumps(job, indent=1)); print(f"plan written: {os.path.relpath(out, ROOT)} — nothing was sent.")


if __name__ == "__main__":
    main()
