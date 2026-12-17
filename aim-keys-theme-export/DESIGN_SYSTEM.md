# Design System — Aim Keys (current)

> Captured from the live theme so Claude understands the existing baseline before
> replacing it with the emerald-and-golden forest theme.

## Color tokens (CSS custom properties, `:root`)

| Token | Value | Meaning |
|---|---|---|
| `--bg` | `#0b0f17` | page background (near-black navy) |
| `--card` | `#101725` | card surface |
| `--border` | `#1e2940` | borders / dividers |
| `--accent` | `#ff2d55` | primary CTA / brand red |
| `--gold` | `#f5c518` | highlight / link color |
| `--ok` | `#3ddc84` | success green |
| `--txt` | `#e8eAF0` | primary text |
| `--mut` | `#8b94a7` | muted text |

> Note: `--txt` in the original source is authored as `#e8eAF0` (mixed case). CSS
> treats it fine; Claude can normalize to `#e8eaf0`.

### Semantic status colors (non-token, inlined)

- Error / dead cookie: `#ff5c5c`
- Error chip bg: `#2a1218`

## Typography

- Font stack: `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`
- Logo: `font-weight: 800`; redeem 2.2rem, admin 1.6rem
- Body: 0.9–1rem
- Labels: 0.82–0.85rem, letter-spacing 0.3px
- Buttons: `font-weight: 700`, 1rem, letter-spacing 0.4px

## Spacing

- Page padding: `32px 16px`
- Card padding: `24px` (redeem card `28px`)
- Card gap: `18px` (vertical rhythm between blocks)
- Input padding: `12–14px 16px`
- Button padding: `14px`

## Border radius

- Cards: `14px`
- Inputs / buttons / links: `8–10px`

## Shadows

- Redeem card: `0 20px 60px rgba(0,0,0,.5)`

## Breakpoints / layout

- Max content widths: redeem `430px`, admin `760px`
- Layout: single centered column, `display:flex; flex-direction:column; align-items:center`
- No media queries — layout is fluid/centered on all sizes.

## Component variants

- **Buttons:** primary (gradient `135deg #ff2d55 → #c81e42`); `.alt` secondary;
  `.small` inline action button; disabled state `opacity:.5`.
- **Inputs:** dark `#0a0e16`, 1px border, focus border→accent.
- **Tags/chips:** `.tag` (default) and `.tag.dead` (red) used on key rows.
- **Rows:** `.row` flex rows used in the key list.
- **Links:** gold, `border` rounded, `word-break: break-all`.

## Animation conventions (current)

- Background: JavaScript `<canvas>` particle/starfield animation (floating dots).
- Hover: border color transitions on inputs/links (~0.15s).
- No keyframe-based component animations beyond the canvas loop.

## CSS architecture

- No preprocessor, no CSS modules, no utility framework.
- Each page has one inline `<style>` block; tokens repeated per page.
- **Recommendation for Claude:** extract a shared design system (either a shared
  "@import" stylesheet under `site/assets/` or keep duplicated tokens) but keep the
  two pages self-contained so the swap-back stays trivial.
