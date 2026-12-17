# Aim Keys 🔑

Cookie-to-Netflix-link redeemer. Upload cookie stock, mint license keys, customers redeem keys → get PC / Mobile / TV watch links. No cookies ever shown.

Stack: Vercel serverless (Python Flask) + static front-end + SQLite.

## Credentials

- Owner panel: `/admin` — user `SusAim69`, pass `shardul09`

## Setup (Vercel)

1. Push this repo to GitHub.
2. Vercel → **New Project** → import `shardul138-cmd/Aim-Keys`.
3. Framework preset: **Other**.
4. Environment variables:
   - `ADMIN_USER` = `SusAim69`
   - `ADMIN_PASS` = `shardul09`
   - `SITE_NAME` = `Aim Keys`
   - `TOKEN_SECRET` = any long random string
5. Deploy.

`api/` registers as serverless functions automatically.

## Features

- **Owner panel** `/admin` — upload `.txt`/`.zip`/`.rar` cookie stock, mint/revoke keys, stats, purge dead cookies.
- **Redeem page** `/` — paste a key → get PC / Mobile / TV NFToken links.
- **Auto-heal** — invalid/expired cookie swaps in a fresh stock cookie and drops the dead one.
- **Zero cookie leakage** — links only.

## File map

```
api/         serverless handlers (login, redeem, admin)
site/        static front-end
storage/     SQLite DB (auto-created)
```
