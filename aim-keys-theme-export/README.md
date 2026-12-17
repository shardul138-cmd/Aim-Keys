# Aim Keys — Theme Export Package (for external redesign)

> **Purpose:** This folder is a complete, self-contained handoff package for another
> developer or AI (e.g. Claude) to **completely redesign the visual appearance** of
> Aim Keys into a premium, Awwwards-level cinematic **emerald-and-golden forest** theme.
>
> **This package does NOT modify the live site.** It is a read-only mirror of the
> existing theme layer plus integration documentation.

---

## 1. What framework does this project use?

| Aspect | Value |
|---|---|
| Language | Python 3 (backend) + vanilla HTML/CSS/JS (frontend) |
| Web framework | **Flask** (single file: `api/index.py`) |
| Frontend framework | **None** — no React, no Vue, no Svelte, no build step |
| Styling | Plain CSS embedded in `<style>` blocks inside each HTML file |
| JS | Plain vanilla JavaScript embedded in each HTML file |
| Hosting | Vercel (serverless Python function) |
| Runtime deps | `flask`, `requests`, `urllib3` (see `../requirements.txt`) |
| Build system | **None** — files are served as-is |

**Important:** There is no `src/`, no `node_modules`, no bundler, no `npm build`.
The two HTML pages each carry their own `<style>` and `<script>` inline. This is
why the "theme layer" is concentrated in just two files.

---

## 2. How the theme is structured

The entire visual layer lives in **two files**:

| File | Role |
|---|---|
| `site/index.html` | Customer-facing **Redeem page** (landing page) |
| `site/admin.html` | Owner-facing **Admin panel** |

There is **no shared stylesheet** — each page declares its own CSS design tokens
(colors, radii, spacing) in a `:root { … }` block. The two pages currently share
the same token set, but they are duplicated per-file, so Claude can restyle them
independently or unify them.

Everything else (`api/index.py`, `storage/*.json`, `tools/*`, `vercel.json`,
`package.json`, `requirements.txt`) is **business logic, data storage, or
deployment configuration** and **must NOT be modified**.

---

## 3. Which components can be redesigned?

Claude is free to redesign **everything visual** inside `site/index.html` and
`site/admin.html`, specifically:

- Colors, gradients, animations, backgrounds (the current animated starfield/canvas)
- Typography, spacing, radii, shadows
- The redeem form, buttons, links, result card, account-details card
- The admin login form, stats tiles, stock list, key list
- Loading states, status badges, notification toasts
- The overall composition and layout

The new theme should be **emerald-and-golden forest**: deep emerald greens,
muted gold accents, cinematic depth, subtle animated foliage / light particles,
premium Awwwards-level polish.

---

## 4. Which files contain business logic (DO NOT MODIFY)?

| File | Category | Rule |
|---|---|---|
| `api/index.py` | Backend + business logic + API | **DO NOT MODIFY** |
| `storage/stock.json` | Live cookie stock data | **DO NOT MODIFY / DO NOT READ** |
| `storage/meta.json` | Live keys + redeem state | **DO NOT MODIFY / DO NOT READ** |
| `tools/make_keys.py` | Offline key-minting helper | **DO NOT MODIFY** |
| `vercel.json` | Deployment config | **DO NOT MODIFY** |
| `package.json` | Minimal npm manifest | **DO NOT MODIFY** |
| `requirements.txt` | Python deps | **DO NOT MODIFY** |
| `.env.example` | Env var template | **DO NOT MODIFY, no secrets** |

> `storage/` contains **private customer cookies and license keys**. They are
> deliberately excluded from this export. Never include them in any output.

---

## 5. How the components communicate (API contract)

The frontend (vanilla JS `fetch`) talks to the Flask backend over these endpoints
(all JSON, same-origin). **The redesign must call the exact same endpoints with
the exact same request/response shapes.** Full contract in
`integration/component-contracts.md`.

### Public (customer) endpoints

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/redeem` | Redeem a key → mint NFToken links + account details |
| `GET` | `/api/health` | Diagnostics (auth-free) |

### Admin endpoints (require session cookie from `/api/login`)

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/login` | Authenticate → sets signed session cookie |
| `GET` | `/api/admin/check` | Check existing session |
| `GET` | `/api/admin/stats` | Stock/key/redeem counters |
| `GET` | `/api/admin/keys` | List keys |
| `POST` | `/api/admin/mint` | Mint keys |
| `POST` | `/api/admin/revoke` | Revoke a key |
| `POST` | `/api/admin/upload` | Add cookies to stock |
| `POST` | `/api/purge` | Purge dead cookies |
| `GET` | `/api/admin/stock` | List stock cookies (masked) |
| `POST` | `/api/admin/check_cookie` | Test one cookie |
| `POST` | `/api/admin/replace_cookie` | Replace a dead cookie |

---

## 6. Dependencies that must remain

- **Flask** must stay the backend (Vercel serves `api/index.py`).
- The HTML pages are served by Flask from `site/` via `includeFiles` in
  `vercel.json` — do not change `vercel.json`.
- Keep the pages' filename `index.html` and `admin.html`, and the route paths
  `/`, `/admin`.
- Keep the two admin links on the redeem page: `/admin.html` (owner panel link).
- Keep every `id=` referenced by the JavaScript (documented in the component map).

---

## 7. How the redesigned theme is integrated back

1. Claude produces redesigned `site/index.html` and `site/admin.html`.
2. Copy those two files back over `site/index.html` and `site/admin.html` in the
   original repo (replacing them).
3. **Do not** touch `api/index.py`, `vercel.json`, or anything else.
4. Commit and push; Vercel redeploys automatically.

If Claude also delivers new asset files (fonts, images, SVGs), place them under a
new `site/assets/` folder and reference them relative to `site/` (e.g.
`assets/forest-bg.svg`). **Do not** add a bundler or framework.

---

## 8. Explicit warnings for Claude

> ⚠️ **DO NOT:**
> - Modify backend functionality, API contracts, or database/storage logic.
> - Modify payment integrations (none exist — all access is via NFToken links).
> - Modify `vercel.json`, `package.json`, `requirements.txt`, or `.env.example`.
> - Modify routing (`/` and `/admin` serve the two pages).
> - Install unnecessary packages or introduce a build step.
> - Include API keys, tokens, cookies, or private customer data.
> - Read or copy anything from `storage/`.

---

## 9. Folder layout

```
aim-keys-theme-export/
├── README.md                      ← this file (handoff guide)
├── THEME_MANIFEST.md              ← file inventory & framework atomicity
├── COMPONENT_MAP.md               ← per-element breakdown (visual vs logic)
├── DESIGN_SYSTEM.md               ← current tokens/typography/spacing
├── src/
│   ├── pages/index.html           ← COPY of site/index.html (redeem page)
│   ├── pages/admin.html           ← COPY of site/admin.html (owner panel)
│   └── backend-index.py.reference.txt  ← annotated reference of api/index.py
└── integration/
    ├── component-contracts.md     ← API + DOM contracts that must not change
    ├── functionality-map.md       ← which files are redesignable vs not
    └── replacement-instructions.md← step-by-step swap-back guide
```
