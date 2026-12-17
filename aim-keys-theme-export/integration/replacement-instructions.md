# Replacement Instructions — swap the redesigned theme back in

## Overview

Claude returns redesigned `site/index.html` and `site/admin.html` (the emerald-gold
forest theme). Follow these steps to install them without breaking anything.

## Step 1 — Verify the contract before accepting

Before swapping, confirm Claude kept:

- [ ] All DOM ids (`#key`, `#go`, `#pc`, `#mobile`, `#tv`, `#msg`;
      `#u`, `#p`, `#login`, `#stats`, `#stock`, `#upload`, `#purge`, `#n`,
      `#prefix`, `#mint`, `#listkeys`, `#keysBox`, `#loginCard`, `#panelCard`).
- [ ] Same `fetch` endpoints with same JSON bodies (see `component-contracts.md`).
- [ ] Dynamic `data.account` rendering (no hard-coded field assumptions).
- [ ] Owner panel link still points to `/admin.html`.
- [ ] No new build step, no framework, no changes to `vercel.json`.
- [ ] No secrets / cookies / keys copied into the HTML.

## Step 2 — Install assets (if any)

- If Claude added fonts/images/SVGs, place them in `site/assets/` and ensure HTML
  references them as `assets/…` (relative to `site/`).

## Step 3 — Copy the two HTML files over the originals

```
cp redesigned/index.html  site/index.html
cp redesigned/admin.html  site/admin.html
```

> Overwrite these two files only. Do not touch any other file.

## Step 4 — Deploy

- Commit and push to `main`.
- Vercel auto-redeploys in ~30–60 s.
- Verify: `/` loads the new theme and a key still redeems; `/admin.html` still
  shows the owner panel and buttons work.

## Rollback

If anything breaks, restore the previous `site/index.html` and `site/admin.html`
from git history (`git checkout <sha> -- site/index.html site/admin.html`).

## Safety checklist (final)

- [ ] Backend `api/index.py` untouched.
- [ ] `vercel.json` unchanged.
- [ ] No `.env` values, tokens, or `storage/` contents exported.
- [ ] Redeem + admin endpoints still fire correctly.
