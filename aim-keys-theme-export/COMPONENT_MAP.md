# Component Map — Aim Keys

This is a per-element breakdown of the two theme-layer pages, classified by
design-freedom. **Class A** = visual-only, freely redesignable. **Class B** =
visual but must keep its `id`, endpoint, and exact data-shape. **Class C** =
backend/logic — do not touch.

---

## Page 1: `site/index.html` — Redeem page (customer)

Page-level: `<div class="logo">Aim <b>Keys</b></div>` + subtitle `.sub` + card.

| Element | Selector / id | Class | Contract to preserve |
|---|---|---|---|
| Title/logo | `.logo` | A | any styling; keep text "Aim Keys" |
| Subtitle | `.sub` | A | text optional |
| Card container | `.card` | A | — |
| Key input | `#key` | B | `input` value = license key string |
| Redeem button | `#go` | B | must trigger `POST /api/redeem` |
| Result container | `#result` | B | toggled `.show` |
| PC link | `a#pc` | B | `href` set from `data.links.pc` |
| Mobile link | `a#mobile` | B | `href` set from `data.links.mobile` |
| TV link | `a#tv` | B | `href` set from `data.links.tv` |
| Status message | `#msg` | B | text + class `.err`/`.ok` |
| Account-details card | `#accountCard` (populated via JS) | B | populated from `data.account` |
| Owner panel link | `.admin a[href="/admin.html"]` | B | keep href `/admin.html` |
| Animated background | `<canvas id="bg">` | A | full redesign to forest particles |

### Redeem JS flow (must remain equivalent)

1. `#go` click / Enter key → read `#key`.trim()
2. `fetch('/api/redeem', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({key})})`
3. On `!res.ok` → show error in `#msg`, hide three links.
4. On success → set `#pc/#mobile/#tv` hrefs from `data.links.*`, show success,
   render `data.account` fields into the account card.

### Account fields returned by `/api/redeem`

`data.account` may contain (subset depends on what Netflix's client API exposes):
`email`, `phone`, `country`, `plan`, `ads`, `quality`, `max_streams`, `profiles`
(array), `status`, `on_hold`, `member_since`, `payment`, `next_billing`,
`extra_members`. Any field missing → backend sends `"?"` fallback. **Claude must
render whatever keys are present, and gracefully show `?` / `—` when absent.**

---

## Page 2: `site/admin.html` — Owner panel

| Element | Selector / id | Class | Contract to preserve |
|---|---|---|---|
| Logo | `.logo` | A | text "Aim Keys — Owner Panel" |
| Login card | `#loginCard` | B | toggles vs `#panelCard` |
| Username input | `#u` | B | `input` value = username |
| Password input | `#p` | B | `input type=password` |
| Login button | `#login` | B | `POST /api/login {user,pass}` |
| Panel card | `#panelCard` | B | shown after auth |
| Stats tiles | `#stats` | B | populated from `/api/admin/stats` |
| Stock textarea | `#stock` | B | paste cookies text |
| Upload button | `#upload` | B | `POST /api/admin/upload {text}` |
| Purge button | `#purge` | B | `POST /api/purge` |
| Key count input | `#n` | B | number of keys to mint |
| Prefix input | `#prefix` | B | key prefix (e.g. `AK`) |
| Mint button | `#mint` | B | `POST /api/admin/mint {n,prefix}` |
| Refresh keys | `#listkeys` | B | re-fetch `/api/admin/keys` |
| Keys list | `#keysBox` | B | populated from `/api/admin/keys` |
| Live stock list | (stock rows) | B | `GET /api/admin/stock` + per-cookie check/replace |
| Animated background | `<canvas>` | A | redesign |

### Admin JS flow

1. `#login` → `POST /api/login` → sets session cookie (httpOnly, signed).
2. On load, `GET /api/admin/check` → if ok, show panel.
3. `refresh()` pulls stats + keys. Stock view pulls `/api/admin/stock`; each row
   has **check** (`POST /api/admin/check_cookie {cookie}`) and **replace**
   (`POST /api/admin/replace_cookie {cookie}`).

---

## Class C — backend endpoints (reference only, see `src/backend-index.py.reference.txt`)

All admin endpoints require the session cookie; all return JSON `{ok: bool, …}`.
The reference copy is annotated but must NEVER be used to replace `api/index.py`.
