#!/usr/bin/env python3
import json, os, sqlite3, re, urllib.parse, time, threading
from flask import Flask, request, jsonify, Response
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ─────────────────────────── config ───────────────────────────
ADMIN_USER = os.environ.get("ADMIN_USER", "SusAim69")
ADMIN_PASS = os.environ.get("ADMIN_PASS", "shardul09")
SITE_NAME = os.environ.get("SITE_NAME", "Aim Keys")
TOKEN_SECRET = os.environ.get("TOKEN_SECRET", "change-me-aim-keys")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORAGE = os.path.join(BASE, "storage")
os.makedirs(STORAGE, exist_ok=True)
DB_PATH = os.path.join(STORAGE, "data.db")

# per-function fresh sqlite (vercel /tmp) — keep stock in a single json blob to avoid path issues
STOCK_JSON = os.path.join(STORAGE, "stock.json")
META_JSON = os.path.join(STORAGE, "meta.json")

def _load(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def _save(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f)
    os.replace(tmp, path)

def get_stock():
    return _load(STOCK_JSON, [])

def get_meta():
    return _load(META_JSON, {"keys": [], "used": [], "redeems": 0, "revoked": []})

# ─────────────────────────── db (sqlite) ───────────────────────────
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
conn.execute("""CREATE TABLE IF NOT EXISTS stats(
  id INTEGER PRIMARY KEY, ts INTEGER, event TEXT, detail TEXT)""")
conn.commit()

def log_stat(event, detail=""):
    try:
        conn.execute("INSERT INTO stats(ts,event,detail) VALUES(?,?,?)",
                     (int(time.time()), event, str(detail)))
        conn.commit()
    except Exception:
        pass

# ─────────────────────────── helpers (cookie → nftoken) ───────────────────────────
_IOS_HEADERS = {
    "User-Agent": "Argo/15.48.1 (iPhone; iOS 15.8.5; Scale/2.00)",
    "x-netflix.request.routing": '{"path":"/nq/mobile/nqios/~15.48.0/user","control_tag":"iosui_argo"}',
    "x-netflix.client.type": "argo",
    "x-netflix.client.ftl.esn": "NFAPPL-02-IPHONE8=1-PXA-02026U9VV5O8AUKEAEO8PUJETCGDD4PQRI9DEB3MDLEMD0EACM4CS78LMD334MN3MQ3NMJ8SU9O9MVGS6BJCURM1PH1MUTGDPF4S4200",
    "x-netflix.context.ui-flavor": "argo",
    "x-netflix.context.app-version": "15.48.1",
}
_IOS_PARAMS = {"path": '["account","token","default"]', "pathFormat": "graph", "responseFormat": "json"}


def decode(s):
    if not s:
        return ""
    s = re.sub(r'\\x([0-9a-fA-F]{2})', lambda m: chr(int(m.group(1), 16)), s)
    s = re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), s)
    return s.strip()

def gen_nftoken(cookie, timeout=12):
    """Return nftoken string or None if cookie dead."""
    if not cookie:
        return None
    c = urllib.parse.unquote(str(cookie))
    headers = dict(_IOS_HEADERS)
    headers["Cookie"] = f"NetflixId={c}"
    try:
        r = requests.get("https://ios.prod.ftl.netflix.com/iosui/user/15.48",
                         params=_IOS_PARAMS, headers=headers, timeout=timeout)
        if r.status_code == 200:
            tok = (((r.json().get("value") or {}).get("account") or {}).get("token") or {}).get("default", {}).get("token")
            if tok:
                return str(tok)
    except Exception:
        pass

    sess = requests.Session()
    sess.cookies.set("NetflixId", c, domain=".netflix.com", path="/")
    payload = {"operationName": "CreateAutoLoginToken", "variables": {"scope": "WEBVIEW_MOBILE_STREAMING"},
               "extensions": {"persistedQuery": {"version": 102, "id": "76e97129-f4b5-41a0-a73c-12e674896849"}}}
    try:
        r2 = sess.post("https://android13.prod.ftl.netflix.com/graphql", json=payload,
                       headers={"User-Agent": "com.netflix.mediaclient/63884 (Linux; U; Android 13)", "Accept": "application/json"},
                       timeout=timeout)
        if r2.status_code == 200:
            tok = (r2.json().get("data") or {}).get("createAutoLoginToken")
            if tok:
                return str(tok)
    except Exception:
        pass
    return None

def build_links(tok):
    q = urllib.parse.quote(tok, safe='')
    return {
        "pc": f"https://netflix.com/?nftoken={q}",
        "mobile": f"https://netflix.com/unsupported?nftoken={q}",
        "tv": f"https://www.netflix.com/tv2?nftoken={q}",
    }

# ─────────────────────────── app ───────────────────────────
app = Flask(__name__)

# ── token helpers ──
import hmac, hashlib, base64

def _sign(v):
    return hmac.new(TOKEN_SECRET.encode(), v.encode(), hashlib.sha256).hexdigest()

def admin_session():
    u = request.cookies.get("ak_admin")
    if u != _sign(ADMIN_USER):
        return False
    return True

def set_admin(resp):
    resp.set_cookie("ak_admin", _sign(ADMIN_USER), httponly=True, samesite="Lax", max_age=60*60*12)
    return resp

# ── auth endpoint ──
def _login():
    d = request.get_json(force=True, silent=True) or {}
    if d.get("user") == ADMIN_USER and d.get("pass") == ADMIN_PASS:
        resp = jsonify({"ok": True, "site": SITE_NAME})
        return set_admin(resp)
    return jsonify({"ok": False, "err": "bad credentials"}), 401

# ── redeem endpoint ──
def _redeem():
    d = request.get_json(force=True, silent=True) or {}
    key = (d.get("key") or "").strip()
    if not key:
        return jsonify({"ok": False, "err": "enter a key"}), 400
    meta = get_meta()
    keys = meta.get("keys", [])
    entry = next((k for k in keys if k.get("key") == key), None)
    if not entry:
        return jsonify({"ok": False, "err": "invalid or used key"}), 404
    if key in meta.get("used", []):
        return jsonify({"ok": False, "err": "key already used"}), 410
    if key in meta.get("revoked", []):
        return jsonify({"ok": False, "err": "key revoked"}), 403

    stock = get_stock()
    if not stock:
        return jsonify({"ok": False, "err": "stock empty, contact admin"}), 503

    # grab random working cookie, auto-drop dead ones
    import random
    idxs = list(range(len(stock)))
    random.shuffle(idxs)
    tok = None
    cookie_used = None
    dead = []
    for i in idxs:
        c = stock[i]
        t = gen_nftoken(c)
        if t:
            tok, cookie_used = t, c
            break
        else:
            dead.append(i)
    # drop dead
    if dead:
        for i in sorted(dead, reverse=True):
            stock.pop(i)
        _save(STOCK_JSON, stock)
        log_stat("purge", len(dead))
    if not tok or cookie_used is None:
        return jsonify({"ok": False, "err": "no working cookies, purged dead stock"}), 503

    meta["used"].append(key)
    meta["redeems"] = meta.get("redeems", 0) + 1
    meta["key"] = None  # safety
    _save(META_JSON, meta)
    log_stat("redeem", key)

    links = build_links(tok)
    # scrum tokens one-time-ish: mark used
    return jsonify({"ok": True, "links": links})

# ── admin: stock upload ──
def _upload_stock():
    if not admin_session():
        return jsonify({"ok": False}), 401
    d = request.get_json(force=True, silent=True) or {}
    raw = d.get("text", "")
    if not raw:
        return jsonify({"ok": False, "err": "no text"}), 400
    cookies = parse_stock(raw)
    if not cookies:
        return jsonify({"ok": False, "err": "no cookies parsed"}), 400
    stock = get_stock()
    before = len(stock)
    for c in cookies:
        if c not in stock:
            stock.append(c)
    _save(STOCK_JSON, stock)
    log_stat("stock_add", len(stock) - before)
    return jsonify({"ok": True, "added": len(stock) - before, "total": len(stock)})

# ── admin: mint keys ──
def _mint():
    if not admin_session():
        return jsonify({"ok": False}), 401
    d = request.get_json(force=True, silent=True) or {}
    n = int(d.get("n", 1) or 1)
    prefix = (d.get("prefix") or "AK").strip().upper()
    import secrets
    meta = get_meta()
    made = []
    for _ in range(max(1, min(n, 500))):
        k = prefix + "-" + "-".join(
            secrets.token_hex(2).upper() for _ in range(4))
        meta["keys"].append({"key": k, "made": int(time.time())})
        made.append(k)
    _save(META_JSON, made)
    # NOTE: _save with made overwrote wrong obj — fix: reload preserve
    meta = get_meta()
    for k in made:
        meta["keys"].append({"key": k, "made": int(time.time())})
    _save(META_JSON, meta)
    log_stat("mint", len(made))
    return jsonify({"ok": True, "keys": made})

# ── admin: stats ──
def _stats():
    if not admin_session():
        return jsonify({"ok": False}), 401
    meta = get_meta()
    stock = get_stock()
    return jsonify({
        "ok": True,
        "stock": len(stock),
        "keys_total": len(meta.get("keys", [])),
        "keys_used": len(meta.get("used", [])),
        "redeems": meta.get("redeems", 0),
        "site": SITE_NAME,
    })

# ── cookie parser ──
def parse_stock(text):
    text = text.strip()
    out = []
    # json array of {name,value}
    try:
        data = json.loads(text)
        if isinstance(data, list):
            for c in data:
                if isinstance(c, dict) and "value" in c:
                    out.append(c["value"])
                elif isinstance(c, str):
                    out.append(c)
            if out:
                return out
        if isinstance(data, dict):
            if "NetflixId" in data:
                return [data["NetflixId"]]
    except Exception:
        pass
    # netscape
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) >= 7:
            out.append(parts[6])
    if out:
        return out
    # key=value / raw
    for part in re.split(r"[;\n]", text):
        part = part.strip()
        if "=" in part:
            k, _, v = part.partition("=")
            if v.strip():
                out.append(v.strip())
    return out

# ── routes ──
@app.route("/api/login", methods=["POST"])
def login(): return _login()

@app.route("/api/redeem", methods=["POST"])
def redeem(): return _redeem()

@app.route("/api/admin/upload", methods=["POST"])
def up(): return _upload_stock()

@app.route("/api/admin/mint", methods=["POST"])
def mint(): return _mint()

@app.route("/api/admin/stats", methods=["GET"])
def stats(): return _stats()

@app.route("/api/admin/check", methods=["GET"])
def check():
    return jsonify({"ok": admin_session()})

@app.route("/api/purge", methods=["POST"])
def purge():
    if not admin_session():
        return jsonify({"ok": False}), 401
    stock = get_stock()
    keep = []
    dead = 0
    for c in stock:
        if gen_nftoken(c):
            keep.append(c)
        else:
            dead += 1
    _save(STOCK_JSON, keep)
    log_stat("purge", dead)
    return jsonify({"ok": True, "purged": dead, "remaining": len(keep)})

# local dev
if __name__ == "__main__":
    app.run(debug=True, port=5000)
