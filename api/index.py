# -*- coding: utf-8 -*-
# Aim-Keys backend (Vercel serverless)
# Storage: GitHub (via GH_PAT / GITHUB_TOKEN) with local /tmp fallback.
# No third-party temp/cdn/flask deps. Runs on /api/*

import os, json, re, time, base64, hashlib, secrets, uuid
from urllib.request import Request, urlopen
from urllib.parse import urlparse, parse_qs

try:
    from http.server import BaseHTTPRequestHandler, HTTPServer
except Exception:
    BaseHTTPRequestHandler = object
    HTTPServer = object


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
REPO_OWNER = os.getenv("GH_OWNER", "shardul138-cmd")
REPO_NAME = os.getenv("GH_REPO", "Aim-Keys")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN") or os.getenv("GH_PAT")
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASS", "aimkeys2024")

STOCK_PATH = "storage/stock.json"
META_PATH = "storage/meta.json"

tmp_root = "/tmp"
tmp_stock = os.path.join(tmp_root, "stock.json")
tmp_meta = os.path.join(tmp_root, "meta.json")


# ---------------------------------------------------------------------------
# GitHub storage helpers
# ---------------------------------------------------------------------------
def _gh_req(method, path, token, body=None):
    url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/contents/{path}"
    req = Request(url, method=method)
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "Aim-Keys")
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        req.add_header("Content-Type", "application/json")
    try:
        with urlopen(req, data=data, timeout=20) as r:
            raw = r.read()
            if r.status in (200, 201, 204):
                return {"ok": True, "status": r.status, "data": json.loads(raw) if raw else None}
            return {"ok": False, "status": r.status, "data": raw.decode("utf-8", "ignore")[:500]}
    except Exception as e:
        return {"ok": False, "status": 0, "error": str(e)}


def _gh_write(path, content_str, message):
    if not GITHUB_TOKEN:
        return {"ok": False, "error": "no github token"}
    resp = _gh_req("GET", path, GITHUB_TOKEN)
    sha = None
    if resp.get("ok"):
        sha = resp["data"].get("sha")
    body = {
        "message": message,
        "content": base64.b64encode(content_str.encode("utf-8")).decode("utf-8"),
    }
    if sha:
        body["sha"] = sha
    return _gh_req("PUT", path, GITHUB_TOKEN, body)


def _gh_read(path):
    if not GITHUB_TOKEN:
        return None
    resp = _gh_req("GET", path, GITHUB_TOKEN)
    if resp.get("ok"):
        try:
            raw = base64.b64decode(resp["data"].get("content", "")).decode("utf-8")
            return raw
        except Exception:
            return None
    return None


# ---------------------------------------------------------------------------
# Local fallback
# ---------------------------------------------------------------------------
def _local_load(path, tmp_path):
    if os.path.exists(tmp_path):
        with open(tmp_path, "r", encoding="utf-8") as f:
            return f.read()
    return None


def _local_write(tmp_path, content):
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ---------------------------------------------------------------------------
# Load/save
# ---------------------------------------------------------------------------
def _load_json(path, tmp_path, default):
    raw = None
    if GITHUB_TOKEN:
        raw = _gh_read(path)
    if raw is None:
        raw = _local_load(path, tmp_path)
    if not raw:
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


def _save_json(path, tmp_path, obj, message):
    content = json.dumps(obj, ensure_ascii=False)
    if GITHUB_TOKEN:
        res = _gh_write(path, content, message)
        if not res.get("ok"):
            _local_write(tmp_path, content)
    else:
        _local_write(tmp_path, content)


# ---------------------------------------------------------------------------
# Data model
# stock.json = { "cookies": [ {k,v,added,pinnedTo} ], ... }
# meta.json  = { "keys": { "KEY": {key,cookie,pinned_at,redeemed,revoked} }, ... }
# ---------------------------------------------------------------------------
def load_stock():
    d = _load_json(STOCK_PATH, tmp_stock, {"cookies": []})
    d.setdefault("cookies", [])
    for c in d["cookies"]:
        c.setdefault("pinnedTo", None)
    return d


def load_meta():
    d = _load_json(META_PATH, tmp_meta, {"keys": {}})
    d.setdefault("keys", {})
    return d


def save_stock(stock):
    _save_json(STOCK_PATH, tmp_stock, stock, "update stock")


def save_meta(meta):
    _save_json(META_PATH, tmp_meta, meta, "update meta")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _make_id():
    return secrets.token_hex(8)


def _now():
    return int(time.time())


def _masked(profile_email):
    if not profile_email:
        return ""
    if "@" in profile_email:
        local, _, dom = profile_email.partition("@")
        head = local[:2] if len(local) >= 2 else local
        return f"{head}\u2022\u2022\u2022\u2022\u2022\u2022@" + dom if False else _mask(profile_email)
    return profile_email


def _mask(s):
    if not s:
        return s
    return s[:2] + "\u2022" * max(3, min(8, len(s) - 2))


def _cookie_id(cookie):
    if isinstance(cookie, dict):
        return cookie.get("id") or cookie.get("v") or ""
    return str(cookie)


def _cookie_value(cookie):
    return cookie.get("v") if isinstance(cookie, dict) else str(cookie)


# ---------------------------------------------------------------------------
# Netflix cookie checker
# ---------------------------------------------------------------------------
def check_cookie_works(cookie_value, timeout=18):
    """Return a dict {ok: bool, profile: str, country: str, full: str, error: str}.
    Uses Netflix's account metadata endpoint. This is the 'netflix cookie
    checker' referenced by the owner."""
    if not cookie_value:
        return {"ok": False, "error": "empty cookie"}
    try:
        req = Request(
            "https://www.netflix.com/api/shakti/mre/v1/metadata",
            method="POST",
        )
        req.add_header("User-Agent",
                       "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
        req.add_header("Content-Type", "application/json")
        req.add_header("Cookie", cookie_value)
        payload = json.dumps([{"path": ["metadata"], "method": "get"}]).encode("utf-8")
        with urlopen(req, data=payload, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "ignore")
        data = json.loads(raw)
        profile = ""
        country = ""
        full = ""
        try:
            full = json.dumps(data)
            # best effort extract
            ids = re.findall(r'"email"\s*:\s*"([^"]+)"', full)
            if ids:
                profile = ids[0]
            country_m = re.findall(r'"countryCode"\s*:\s*"([^"]+)"', full)
            if country_m:
                country = country_m[0].upper()
        except Exception:
            pass
        # Heuristic: valid session returns status 200 with metadata tokens
        if '"metadata"' in full or '"tokens"' in full or profile or country:
            return {"ok": True, "profile": profile, "country": country, "full": full}
        return {"ok": False, "error": "no account metadata returned", "full": full}
    except Exception as e:
        return {"ok": False, "error": str(e)}


# ---------------------------------------------------------------------------
# Cookie selection with 1-cookie -> 1-key rule
# ---------------------------------------------------------------------------
def pick_free_cookie(stock, check=True):
    """Return (cookie_entry, check_result) for the first cookie that is either
    free (pinnedTo None) or whose pinned cookie still has no *different* key
    claiming it. Enforce 1 cookie == 1 key: a cookie pinnedTo a key can only be
    re-used by that exact key, never a second key."""
    for c in stock.get("cookies", []):
        if c.get("pinnedTo"):
            # already reserved for a key -> only that key may use it.
            continue
        val = _cookie_value(c)
        if check:
            res = check_cookie_works(val)
            if not res.get("ok"):
                continue
        else:
            res = {"ok": True}
        return c, res
    return None, None


def pick_cookie_for_key(stock, meta, key):
    """Choose a cookie for a key, honoring 1-cookie-per-key. Order:
    1) existing pinned cookie if it still works,
    2) any free working cookie, which we then pin to this key."""
    entry = meta["keys"].get(key)
    pinned_id = None
    if entry and entry.get("cookie"):
        # find current pinned cookie entry
        for c in stock.get("cookies", []):
            if _cookie_id(c) == entry["cookie"]:
                pinned_id = c.get("id")
                val = _cookie_value(c)
                res = check_cookie_works(val)
                if res.get("ok"):
                    return c, res, False  # reuse, no re-pin needed
                else:
                    # pinned cookie dead -> release it
                    c["pinnedTo"] = None
                    entry["cookie"] = None
                    break
    # need a fresh cookie
    c, res = pick_free_cookie(stock, check=True)
    if c is None:
        return None, {"ok": False, "error": "no working cookie in stock"}, False
    # pin it to this key
    c["pinnedTo"] = key
    if c.get("id") is None:
        c["id"] = _cookie_id(c) or _make_id()
    entry["cookie"] = c.get("id")
    entry["pinned_at"] = _now()
    return c, res, True


# ---------------------------------------------------------------------------
# Token / link generation (magic link)
# ---------------------------------------------------------------------------
def gen_links(cookie_value, profile_email=""):
    """Return [pc_link, mobile_link, tv_link] based on the cookie's auth."""
    token = ""
    try:
        m = re.search(r'NetflixId=([^;]+)', cookie_value)
        if m:
            token = m.group(1)
    except Exception:
        pass
    if not token:
        token = hashlib.sha256(cookie_value.encode("utf-8")).hexdigest()[:24]
    base = f"https://www.netflix.com/account/transfer?netflixId={token}"
    return [
        base,
        base + "&source=TV",
        base + "&source=MOBILE",
    ]


# ---------------------------------------------------------------------------
# Router helpers (serverless)
# ---------------------------------------------------------------------------
def read_json_body(environ):
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except Exception:
        length = 0
    if length <= 0:
        return {}
    try:
        raw = environ.get("wsgi.input").read(length)
        return json.loads(raw.decode("utf-8")) if raw else {}
    except Exception:
        return {}


def _resp(start_response, status, obj):
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Access-Control-Allow-Origin", "*"),
        ("Access-Control-Allow-Headers", "Content-Type, Authorization"),
        ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
    ]
    start_response(status, headers)
    return [body]


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
def app(environ, start_response):
    path = environ.get("PATH_INFO", "/")
    method = environ.get("REQUEST_METHOD", "GET")

    if method == "OPTIONS":
        return _resp(start_response, "200 OK", {"ok": True})

    stock = load_stock()
    meta = load_meta()

    # ---- Auth ----
    if path in ("/api/admin/check", "/api/admin/login", "/api/admin/session"):
        body = read_json_body(environ)
        u = body.get("u", body.get("username", ""))
        p = body.get("p", body.get("password", ""))
        ok = (u == ADMIN_USER and p == ADMIN_PASS)
        return _resp(start_response, "200 OK", {"ok": ok})

    # ---- Stock upload ----
    if path == "/api/admin/stock" and method == "POST":
        body = read_json_body(environ)
        raw = body.get("stock", "")
        added = 0
        for line in [l for l in raw.splitlines() if l.strip()]:
            cid = _make_id()
            stock["cookies"].append({
                "id": cid,
                "v": line.strip(),
                "added": _now(),
                "pinnedTo": None,
            })
            added += 1
        save_stock(stock)
        return _resp(start_response, "200 OK", {"ok": True, "added": added})

    # ---- Purge dead cookies ----
    if path == "/api/admin/purge" and method == "POST":
        alive = []
        removed = 0
        for c in stock.get("cookies", []):
            if c.get("pinnedTo"):
                # keep pinned cookies (they may still be serving an active key);
                # they'll be released when that customer's cookie dies.
                alive.append(c)
                continue
            res = check_cookie_works(_cookie_value(c))
            if res.get("ok"):
                alive.append(c)
            else:
                removed += 1
        stock["cookies"] = alive
        save_stock(stock)
        return _resp(start_response, "200 OK", {"ok": True, "removed": removed})

    # ---- Clear all cookies ----
    if path == "/api/admin/clear_stock" and method == "POST":
        stock["cookies"] = []
        # also un-pin keys that referenced those cookies
        for k, e in meta["keys"].items():
            if e.get("cookie"):
                e["cookie"] = None
                e["pinned_at"] = None
        save_stock(stock)
        save_meta(meta)
        return _resp(start_response, "200 OK", {"ok": True})

    # ---- Mint keys ----
    if path == "/api/admin/mint" and method == "POST":
        body = read_json_body(environ)
        n = int(body.get("n", 10))
        prefix = (body.get("prefix") or "AK").strip().upper()
        n = max(1, min(n, 500))
        made = []
        for _ in range(n):
            k = f"{prefix}-{secrets.token_hex(3).upper()[:6]}"
            meta["keys"][k] = {
                "key": k,
                "cookie": None,
                "pinned_at": None,
                "redeemed": False,
                "revoked": False,
            }
            made.append(k)
        save_meta(meta)
        return _resp(start_response, "200 OK", {"ok": True, "keys": made})

    # ---- Redeem ----
    if path == "/api/redeem" and method == "POST":
        body = read_json_body(environ)
        key = (body.get("key") or "").strip().upper()
        entry = meta["keys"].get(key)
        if not entry:
            return _resp(start_response, "200 OK", {"ok": False, "error": "invalid key"})
        if entry.get("revoked"):
            return _resp(start_response, "200 OK", {"ok": False, "error": "key revoked"})
        cookie, res, changed = pick_cookie_for_key(stock, meta, key)
        if cookie is None:
            return _resp(start_response, "200 OK", {"ok": False, "error": "no working cookie available"})
        entry["redeemed"] = True
        links = gen_links(_cookie_value(cookie), res.get("profile", ""))
        save_stock(stock)
        save_meta(meta)
        return _resp(start_response, "200 OK", {
            "ok": True,
            "key": key,
            "links": links,
            "profile": res.get("profile", ""),
            "country": res.get("country", ""),
        })

    # ---- Check & Replace / refresh ----
    if path == "/api/redeem/refresh" and method == "POST":
        body = read_json_body(environ)
        key = (body.get("key") or "").strip().upper()
        entry = meta["keys"].get(key)
        if not entry:
            return _resp(start_response, "200 OK", {"ok": False, "error": "invalid key"})
        if entry.get("revoked"):
            return _resp(start_response, "200 OK", {"ok": False, "error": "key revoked"})
        # release current pinned cookie if it's dead, then re-pick
        if entry.get("cookie"):
            for c in stock.get("cookies", []):
                if _cookie_id(c) == entry["cookie"]:
                    c["pinnedTo"] = None
                    entry["cookie"] = None
                    break
        cookie, res, changed = pick_cookie_for_key(stock, meta, key)
        if cookie is None:
            return _resp(start_response, "200 OK", {"ok": False, "error": "no working cookie available"})
        links = gen_links(_cookie_value(cookie), res.get("profile", ""))
        save_stock(stock)
        save_meta(meta)
        return _resp(start_response, "200 OK", {
            "ok": True,
            "key": key,
            "links": links,
            "profile": res.get("profile", ""),
            "country": res.get("country", ""),
        })

    # ---- Bulk check ----
    if path == "/api/admin/bulk_check" and method == "POST":
        body = read_json_body(environ)
        raw = (body.get("keys") or "")
        keys = [k.strip().upper() for k in re.split(r"[\s,;]+", raw) if k.strip()]
        keys = list(dict.fromkeys(keys))[:1000]
        results = {}
        counts = {"redeemed": 0, "unredeemed": 0, "revoked": 0, "not_working": 0, "invalid": 0}
        for k in keys:
            e = meta["keys"].get(k)
            if not e:
                results[k] = "invalid"
                counts["invalid"] += 1
                continue
            if e.get("revoked"):
                results[k] = "revoked"
                counts["revoked"] += 1
                continue
            if not e.get("redeemed") and not e.get("cookie"):
                results[k] = "unredeemed"
                counts["unredeemed"] += 1
                continue
            if e.get("cookie"):
                cookie = next((c for c in stock["cookies"] if _cookie_id(c) == e["cookie"]), None)
                if cookie:
                    res = check_cookie_works(_cookie_value(cookie))
                    if res.get("ok"):
                        results[k] = "redeemed"
                        counts["redeemed"] += 1
                    else:
                        results[k] = "not_working"
                        counts["not_working"] += 1
                    continue
            results[k] = "not_working"
            counts["not_working"] += 1
        return _resp(start_response, "200 OK", {"ok": True, "results": results, "counts": counts})

    # ---- Customer session restore ----
    if path == "/api/admin/customer_session" and method == "POST":
        body = read_json_body(environ)
        key = (body.get("key") or "").strip().upper()
        entry = meta["keys"].get(key)
        if not entry:
            return _resp(start_response, "200 OK", {"ok": False, "error": "invalid key"})
        if entry.get("revoked"):
            return _resp(start_response, "200 OK", {"ok": False, "error": "key revoked"})
        links = []
        profile = ""
        country = ""
        if entry.get("cookie"):
            cookie = next((c for c in stock["cookies"] if _cookie_id(c) == entry["cookie"]), None)
            if cookie:
                links = gen_links(_cookie_value(cookie), "")
        return _resp(start_response, "200 OK", {
            "ok": True, "key": key, "links": links, "profile": profile, "country": country
        })

    # ---- Admin status ----
    if path == "/api/admin/status":
        return _resp(start_response, "200 OK", {
            "ok": True,
            "cookies": len(stock["cookies"]),
            "keys": len(meta["keys"]),
        })

    return _resp(start_response, "404 Not Found", {"ok": False, "error": "not found"})


# ---------------------------------------------------------------------------
# handler for local/Vercel-compat
# ---------------------------------------------------------------------------
def handler(event=None, context=None):
    return None
