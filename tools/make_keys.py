#!/usr/bin/env python3
"""
Pre-mint keys directly into storage/meta.json.
Usage:
    python3 tools/make_keys.py          # generates 10 keys, prefix AK
    python3 tools/make_keys.py 50 KEY   # 50 keys, prefix KEY
    python3 tools/make_keys.py 20 AK --out storage/meta.json
"""
import json, os, sys, time
import secrets

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_META = os.path.join(BASE, "storage", "meta.json")

def load(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def save(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
    os.replace(tmp, path)

def main():
    argv = sys.argv[1:]
    n = 10
    prefix = "AK"
    out = DEFAULT_META
    if argv:
        try:
            n = int(argv[0])
        except ValueError:
            prefix = argv[0].strip().upper() or "AK"
    if len(argv) >= 2:
        prefix = argv[1].strip().upper() or "AK"
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    n = max(1, min(n, 10000))

    meta = load(out)
    if meta is None:
        meta = {"keys": [], "pins": {}, "revoked": [], "redeems": 0}
    meta.setdefault("keys", [])
    meta.setdefault("pins", {})
    meta.setdefault("revoked", [])
    meta.setdefault("redeems", 0)

    existing = {k.get("key") for k in meta["keys"] if k and k.get("key")}
    made = []
    nowish = int(time.time())
    while len(made) < n:
        k = prefix + "-" + "-".join(secrets.token_hex(2).upper() for _ in range(4))
        if k in existing or k in made:
            continue
        made.append(k)
        existing.add(k)
    for k in made:
        meta["keys"].append({"key": k, "made": nowish, "unlimited": True})

    save(out, meta)
    print(f"[+] minted {n} keys into {out}")
    print(f"[+] total keys now: {len(meta['keys'])}")
    for k in made:
        print("   ", k)

if __name__ == "__main__":
    main()
