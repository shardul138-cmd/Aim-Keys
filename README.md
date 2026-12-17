# Aim Keys

Key-redeem site. Customers enter a key and get **PC / Mobile / TV** links only. No cookies are ever shown to customers.

## How it works

- **Keys are unlimited** — redeeming never burns a key; a key stays valid until revoked.
- **Cookie is pinned per key** — the first redeem draws a working cookie from stock and binds it to the key. Later redeems return the *same* cookie as long as it still works.
- **Dead cookie auto-swap** — if the pinned cookie is expired/invalid, it is purged from stock and replaced with a fresh one.

## Environment variables

Set these in Vercel (Project > Settings > Environment Variables) or in a local `.env`:

| Variable | Default | Required | Notes |
| --- | --- | --- | --- |
| `ADMIN_USER` | `SusAim69` | no | Owner panel username |
| `ADMIN_PASS` | `shardul09` | no | Owner panel password |
| `SITE_NAME` | `Aim Keys` | no | Displayed site name |
| `TOKEN_SECRET` | `change-me-aim-keys` | **YES** | Long random string. Never use the default. |

`TOKEN_SECRET` signs the admin session cookie and key tokens. Make it long and random, e.g.:

```bash
openssl rand -hex 32
```

## Setup (Vercel)

1. Push this repo to GitHub.
2. In Vercel: **Add New Project** → import this repo.
3. Framework preset: **Other** (it's a serverless Python API).
4. Add the four environment variables above (`TOKEN_SECRET` is mandatory).
5. Deploy.

## Pre-minting keys (permanent)

Keys minted via the owner panel live in the instance and reset on redeploy. For permanent keys, generate them into the repo before deploying:

```bash
python3 tools/make_keys.py            # 10 keys, AK prefix
python3 tools/make_keys.py 50 KEY     # 50 keys, KEY prefix
```

## Stock cookies

Paste cookies via the owner panel (ephemeral on Vercel), or bake them in permanently by placing them in `storage/stock.json` before deploying.

## API endpoints

- `POST /api/login` — owner login
- `POST /api/redeem` — redeem a key, returns `{links: {pc, mobile, tv}}`
- `POST /api/admin/upload` — add cookies to stock
- `POST /api/admin/mint` — mint keys (panel)
- `POST /api/admin/revoke` — revoke a key
- `GET /api/admin/keys` — list keys + pin status
- `GET /api/admin/stats` — stock / key stats
- `POST /api/purge` — purge dead cookies (admin)
- `GET /api/admin/check` — check admin session
