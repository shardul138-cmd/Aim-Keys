# Aim Keys

Vercel-hosted key redemption site. Customers redeem a key and get PC / Mobile / TV links. Cookies are never exposed.

## How it works

- **Keys are unlimited** — a key can be redeemed again and again.
- **A cookie is pinned to the key** on first redeem. Repeat redeems return the same account's links and never swap it while it still works.
- **Dead cookies are auto-removed** — if the pinned cookie expires or is invalid, it is purged from stock and a fresh one is drawn and re-pinned.
- Customers only ever see the three links.

## Environment variables (Vercel → Settings → Environment Variables)

| Variable | Value |
| --- | --- |
| `ADMIN_USER` | `SusAim69` |
| `ADMIN_PASS` | `shardul09` |
| `SITE_NAME` | `Aim Keys` |
| `TOKEN_SECRET` | long random string — **required**, signs the admin session cookie |

Generate the secret with `openssl rand -hex 32`. Changing it logs out all admin sessions.

## Deploy

1. Import the repo in Vercel. Framework preset: **Other**. No build command, no output dir.
2. Add the four env vars above.
3. Deploy.

`vercel.json` sends every path to `api/index.py`, and `includeFiles` bundles `site/` and `storage/` into the function so the HTML and seed data are available at runtime.

## Routes

| Path | Purpose |
| --- | --- |
| `/` | Redeem page |
| `/admin` , `/admin.html` | Owner panel |
| `POST /api/redeem` | `{key}` → `{links:{pc,mobile,tv}}` |
| `POST /api/login` | `{user,pass}` → sets session cookie |
| `GET /api/admin/check` | is the session valid |
| `GET /api/admin/stats` | stock / keys / redeems |
| `GET /api/admin/keys` | all keys with `pinned` + `revoked` |
| `POST /api/admin/mint` | `{n,prefix}` → new keys |
| `POST /api/admin/revoke` | `{key}` → kill key, free its cookie |
| `POST /api/admin/upload` | `{text}` → parse + add cookies |
| `POST /api/purge` | test all cookies, drop dead ones |

## Permanent data (bake it in)

Vercel functions are ephemeral — they write to `/tmp`, which resets on redeploy or cold start of a new instance. Anything that must survive belongs in the repo:

- `storage/stock.json` — seed cookies, a JSON array of NetflixId values.
- `storage/meta.json` — seed keys: `{"keys":[],"pins":{},"revoked":[],"redeems":0}`.

Pre-mint keys so they are permanent:

```bash
python3 tools/make_keys.py 100 AK
```

Panel-minted keys and panel-uploaded cookies are fine for testing, but they live in `/tmp` only.

## Troubleshooting

- **"Not Found" on the homepage** — the deploy is missing the site routing. Confirm `vercel.json` contains the `builds` block with `includeFiles` and the catch-all route, then redeploy.
- **"UI files missing"** — `site/` was not bundled. `includeFiles` must list `site/**`.
- **Owner panel says failed / unauthorized** — `TOKEN_SECRET` changed or was not set, so the old session cookie no longer validates. Sign in again.
- **No working cookies / no stock** — add cookies in the panel, or put them in `storage/stock.json` and redeploy.
