# Theme Manifest — Aim Keys

## Project identity

- **Name:** Aim Keys
- **Site name (env):** `Aim Keys`
- **Brand accent:** crimson/red `#ff2d55` (current) → to be replaced with emerald `#…` + gold `#f5c518`
- **Deployment:** Vercel, serverless Python

## Framework atomicity (MUST READ)

| Element | Detail |
|---|---|
| Backend | Flask, single module `api/index.py` |
| Frontend | Vanilla HTML/CSS/JS, self-contained per page |
| Build | None |
| State | Cookies/keys persisted in `storage/*.json` (via GitHub API backend with `/tmp` fallback) |
| Auth | Admin: username/password → signed time-bound session cookie |

## File inventory

### Theme layer (redesignable — the ONLY files Claude should touch)

| # | File | Type | Size (bytes) | Redesign |
|---|---|---|---|---|
| 1 | `site/index.html` | HTML+CSS+JS | ~6.5 KB | ✅ full restyle |
| 2 | `site/admin.html` | HTML+CSS+JS | ~8 KB | ✅ full restyle |

### Business logic / data / config (DO NOT MODIFY)

| # | File | Type | Size (bytes) | Redesign |
|---|---|---|---|---|
| 3 | `api/index.py` | Python | ~18 KB | ❌ reference only |
| 4 | `vercel.json` | JSON | 236 | ❌ |
| 5 | `package.json` | JSON | 90 | ❌ |
| 6 | `requirements.txt` | text | 29 | ❌ |
| 7 | `.env.example` | text | 290 | ❌ |
| 8 | `tools/make_keys.py` | Python | ~2 KB | ❌ |
| 9 | `storage/stock.json` | JSON data | — | ❌ (excluded from export, private) |
| 10 | `storage/meta.json` | JSON data | — | ❌ (excluded from export, private) |

## Environment variables (documentation only — values omitted for security)

| Var | Purpose |
|---|---|
| `ADMIN_USER` | owner-panel username |
| `ADMIN_PASS` | owner-panel password |
| `SITE_NAME` | displayed brand name |
| `TOKEN_SECRET` | HMAC secret for session + NFToken signing |
| `GITHUB_TOKEN` / `GH_PAT` | GitHub API token for persistent storage backend |
| `UPSTASH_REDIS_REST_URL` / `_TOKEN` | optional Redis/KV backend |

> Values are **never** included in this export. Keep them out of any redesign.

## External assets

- **Fonts:** system font stack (`system-ui, -apple-system, Segoe UI, Roboto, sans-serif`) — no external font files.
- **Icons:** emoji glyphs (💻 📱 📺 ✅ ❌ etc.) — no icon font or SVG assets.
- **Images:** none — all visuals are CSS gradients + a JS canvas particle animation.
- **External URLs:** none required (only the Netflix `nftoken` links are generated at runtime, never hard-coded).

> Claude may introduce an emerald/gold palette, custom fonts (via Google Fonts or
> self-hosted under `site/assets/fonts`), and SVG foliage/particle assets. Any new
> asset must live under `site/assets/` and be referenced with a relative `assets/…`
> path so it survives the swap back.
