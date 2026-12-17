# Functionality Map — Aim Keys

## A. Visual-only — Claude may freely redesign

- All CSS in `site/index.html` and `site/admin.html` (tokens, layout, animations).
- The animated `<canvas>` background (→ replace with forest/emerald-gold theme).
- Typography, spacing, radii, shadows, colors, hover states.
- Button *appearance* (not their behaviors).
- The account-details card *layout* (not the data it renders).
- Status badges, loading states, notification toasts *presentation*.

## B. Visual components bound to logic — must preserve interface + behavior

| Component | Must preserve |
|---|---|
| Redeem form (`#key`, `#go`) | calls `POST /api/redeem` with `{key}` |
| Link anchors `#pc #mobile #tv` | set from `data.links.*` |
| Account card | renders `data.account` keys dynamically |
| Status message `#msg` | `.err` / `.ok` semantics |
| Login form `#u #p #login` | `POST /api/login` |
| Stats/keys/stock views | exact endpoints listed in component-contracts |
| Check/replace buttons | `check_cookie` / `replace_cookie` endpoints |

## C. Backend / business logic — DO NOT MODIFY

- `api/index.py` (all routes, auth, storage backend, NFToken minting)
- `tools/make_keys.py`
- `storage/stock.json`, `storage/meta.json`

## D. Configuration / deployment — DO NOT MODIFY

- `vercel.json`
- `package.json`
- `requirements.txt`
- `.env.example`

---

## Behavior inventory (what must keep working)

| Feature | Owner file | Endpoint(s) |
|---|---|---|
| Redeem key → links + account | `index.html` + `api/index.py` | `/api/redeem` |
| Admin login (signed session) | `admin.html` + `api/index.py` | `/api/login`, `/api/admin/check` |
| Mint keys | `admin.html` + `api/index.py` | `/api/admin/mint` |
| Revoke key | `admin.html` + `api/index.py` | `/api/admin/revoke` |
| Upload cookies to stock | `admin.html` + `api/index.py` | `/api/admin/upload` |
| Purge dead cookies | `admin.html` + `api/index.py` | `/api/purge` |
| List stock (masked) | `admin.html` + `api/index.py` | `/api/admin/stock` |
| Check a cookie | `admin.html` + `api/index.py` | `/api/admin/check_cookie` |
| Replace dead cookie | `admin.html` + `api/index.py` | `/api/admin/replace_cookie` |
| Persistent storage | `api/index.py` | GitHub API / KV / /tmp fallback |
