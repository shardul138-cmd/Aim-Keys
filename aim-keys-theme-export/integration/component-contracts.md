# Component Contracts — Aim Keys

> These contracts MUST remain unchanged across any visual redesign. Changing them
> breaks the running backend. Claude may restyle elements, but must keep every
> `id`, route, HTTP method, request body, and response shape listed here.

## HTTP base

- Same-origin, relative paths, JSON bodies (`Content-Type: application/json`).
- Every backend response is `{ "ok": true|false, … }`.

---

## Public endpoints

### `POST /api/redeem`

**Request**
```json
{ "key": "AK-XXXX-XXXX-XXXX-XXXX" }
```

**Response (success)**
```json
{
  "ok": true,
  "links": { "pc": "https://…", "mobile": "https://…", "tv": "https://…" },
  "account": {
    "email": "…", "phone": "…", "country": "…", "plan": "…",
    "ads": "…", "quality": "…", "max_streams": "…", "profiles": ["…"],
    "status": "…", "on_hold": "…", "member_since": "…",
    "payment": "…", "next_billing": "…", "extra_members": "…"
  }
}
```

**Response (error)**
```json
{ "ok": false, "err": "message" }
```

> The frontend must render the `account` object dynamically and show `?`/`—` for
> any field that is empty or missing. Do not assume a fixed set of fields.

### `GET /api/health` — public diagnostics, `{ ok, … }`.

---

## Admin endpoints (require valid session cookie from `/api/login`)

### `POST /api/login`
```json
{ "user": "…", "pass": "…" }
```
→ `{ "ok": true }` and sets signed httpOnly session cookie.

### `GET /api/admin/check` → `{ "ok": true }` if session valid.

### `GET /api/admin/stats`
→ `{ "ok": true, "stock": n, "keys_total": n, "keys_revoked": n, "redeems": n }`

### `GET /api/admin/keys`
→ `{ "ok": true, "keys": [ { "key": "…", "pinned": bool, "revoked": bool, … } ] }`

### `POST /api/admin/mint`
```json
{ "n": 10, "prefix": "AK" }
```
→ `{ "ok": true, "keys": ["AK-…", …] }`

### `POST /api/admin/revoke`
```json
{ "key": "AK-…" }
```
→ `{ "ok": true }`

### `POST /api/admin/upload`
```json
{ "text": "<cookie paste block>" }
```
→ `{ "ok": true, "added": n, "total": n }`

### `POST /api/purge` → `{ "ok": true, "purged": n, "remaining": n }`

### `GET /api/admin/stock`
→ `{ "ok": true, "cookies": [ { "id": "…", "masked": "…", "working": bool|null } ] }`
(cookies are masked — never expose raw cookie values to the UI.)

### `POST /api/admin/check_cookie`
```json
{ "cookie": "<cookie identifier>" }
```
→ `{ "ok": true, "working": true|false }`

### `POST /api/admin/replace_cookie`
```json
{ "cookie": "<cookie identifier>" }
```
→ `{ "ok": true, "links": { "pc": "…", "mobile": "…", "tv": "…" } }`

---

## DOM id contract (do not rename)

**Redeem page (`index.html`)**: `#key`, `#go`, `#result`, `#pc`, `#mobile`, `#tv`,
`#msg`.

**Admin page (`admin.html`)**: `#loginCard`, `#panelCard`, `#u`, `#p`, `#login`,
`#stats`, `#stock`, `#upload`, `#purge`, `#n`, `#prefix`, `#mint`, `#listkeys`,
`#keysBox`.
