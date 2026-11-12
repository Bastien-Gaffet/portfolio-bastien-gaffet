# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Static personal portfolio for `bastiengaffet.fr`. Plain HTML/CSS/JS, no framework, no build step, no dependencies. Hosted on the owner's own VPS (nginx), see "Deployment" below. Netlify is no longer used for this site.

## No build commands

There is no build, lint, or test step. Open any `.html` file in a browser, or serve the root with any static server:

```
npx serve .
python -m http.server 8000
```

## Architecture: shared components

Two files centralise the shared UI across all pages:

- **`components.js`** — injected via `<script src="components.js">` at the end of `<body>`. On load it reads `location.pathname`, looks up `PAGE_CONFIG`, then injects: nav (top-right), back-nav (top-left, project/product pages), footer (4-column sitemap), command palette (`/` key), and drives the cosmos canvas animation.
- **`components.css`** — imported via `<link rel="stylesheet" href="components.css">` in `<head>`. Styles for nav, back-nav, footer and palette only.

Page-level CSS lives in an inline `<style>` block. Never put page-specific styles in `components.css`.

## Page template after migration

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page title / Bastien Gaffet</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;1,400&family=Inter:wght@300;400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="components.css">
  <style>
    /* page-specific styles only */
  </style>
</head>
<body>
  <canvas id="cosmos"></canvas>
  <!-- page content -->
  <script src="components.js"></script>
</body>
</html>
```

## What to remove from each page during migration

| Element | What to remove |
|---|---|
| Nav | `<nav>` block, `<nav id="site-nav">`, `<div class="back-nav">` |
| Footer | Any `<footer>` element |
| Cosmos JS | `<script>` block containing `canvas.getContext`, `initStars`, `draw` |
| Palette | `<div id="cmd-overlay">` and its accompanying script |
| CSS | Rules for `nav`, `#site-nav`, `#site-footer`, `.footer-*`, `#cmd-overlay`, `.cmd-*`, `.back-nav`, `.back-link` from `<style>` |

## PAGE_CONFIG keys in components.js

Filenames used as keys must match the actual `.html` filename exactly.

- **Standard pages** (nav + footer): no entry needed in `PAGE_CONFIG`
- **Back-nav pages** (project/product/post): add `{ backNav: { href: 'parent.html', label: 'Label' } }`
- **Standalone pages** (links, secret): add `{ noNav: true, noFooter: true }`
- **Blog posts**: add `{ backNav: { href: 'blog.html', label: 'Notes' } }`

All pages are served clean, without `.html` (nginx resolves `/about` to `about.html`, see `deploy/nginx/bastiengaffet.conf`). Every link, and every key in `PAGE_CONFIG` / `PAGE_NAMES` / `PAGES` / `MAIN_PAGES` / `_crumbs` in `components.js`, uses the clean form — never write `.html` in an href. Project and product pages live in `project/` and `product/` subfolders (e.g. `project/robotj4.html` served at `/project/robotj4`); there are no root-level `project-name.html` duplicates anymore, the old ones are archived in `old/`. Current main nav links point to `/` (home, was `story.html`/`story-v6.html`) and `/work` (was `work.html`/`work-v4.html`). Keep `MAIN_PAGES` and `PAGE_NAMES` in sync when pages are renamed.

## Pages NOT to migrate

| File | Reason |
|---|---|
| `cosmos-demo.html` | Has its own custom cosmos, standalone |
| `cosmos-wallpaper-generator.html` | Standalone tool |
| `nav-components.html` | Internal demo/doc page |

## Fonts

Always include both Google Fonts families in `<head>` — they are used by both `components.css` and page-level styles:
- `Playfair Display` (headings, italic accents)
- `Inter` (body, UI)

## Design tokens (used across pages)

```css
--black:        #05060A
--violet:       hsl(265 75% 60%)
--violet-glow:  hsl(265 75% 60% / 0.2)
--white:        oklch(96% 0.005 250)
--dim:          oklch(60% 0.01 250)
--glass-bg:     rgba(255,255,255,0.04)
--glass-border: rgba(255,255,255,0.09)
```

These are defined per-page in `:root`. Do not add them to `components.css`.

## Reveal animation pattern

All pages use an `IntersectionObserver` for scroll-triggered fade-ins:

```js
const rObs = new IntersectionObserver(entries => {
  entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); rObs.unobserve(e.target); } });
}, { threshold: 0.12, rootMargin: '0px 0px -60px 0px' });
document.querySelectorAll('.reveal').forEach(el => rObs.observe(el));
```

**Important**: grids of cards use `.reveal` on the **container** (not on individual cards), so all cards appear simultaneously as a smooth block. Individual rows/steps use `.reveal` per element.

Hero elements are triggered on `load` with staggered `setTimeout` delays.

## index.html (Story) is special

Story is the narrative centerpiece and the homepage, served at `/`. Full-screen, no footer, different hero layout. Do not add a footer to this page. The cosmos is also different there (larger, denser). The file was `story.html` / `story-v6.html` before being renamed to `index.html` so it serves at the site root; the portal navigates to `/work` (was `work.html` / `work-v4.html`).

## Real contact details

- Email: `contact@bastiengaffet.fr`
- GitHub: `https://github.com/Bastien-Gaffet`
- Ko-fi: `https://ko-fi.com/bastiengft` (no underscore; an older `bastien_gft`
  spelling was used across the site until 2026-08-08 and has been corrected;
  it redirects to the Ko-fi homepage, never use it)
- Ko-fi goal: Canon EOS R6 Mark II for astrophotography

## Open items

- **LinkedIn** (`https://www.linkedin.com/in/bastien-gaffet-b3a598445`) is linked on about, contact, cv, links, the CV PDFs and the Person JSON-LD. **Instagram** does not exist yet: no link to it anywhere until it is created.
- **Photography**: `photography.html` reads the `PHOTOS` array (bilingual title/location/date, full size in `img/photos/`, copies with a 700 px short side in `img/photos/thumb/`). Only the owner's own photos go there; photos of Robot J4 live on its project page (`img/robotj4/`).
- **Bilingual**: every page carries both languages (`t-en` / `t-fr`, see `traductions.md`). French is the source written by the owner, English is the translation.
- **Private on purpose**: the Cosmos Wallpaper Generator itself (only its sales page and a limited demo are public), the `pp/` brand assets, class data and school panels never go in this repository.

## Deployment

- Production: `https://bastiengaffet.fr/` on the VPS, served from `/var/www/portfolio/current` (atomic releases). Everything lives in `deploy/` (nginx vhost with security headers and CSP, publish allowlist `rsync-allowlist`, scripts, systemd units).
- Only the files listed in `deploy/rsync-allowlist` are published. A new kind of public file must be added there.
- Publish the working tree now: `bash deploy/push-from-pc.sh`. Roll back: `ssh root@72.62.190.7 'sudo -u portfolio portfolio-deploy --rollback'`.
- Automatic: `portfolio-deploy.timer` on the VPS pulls `main` from GitHub every 5 minutes. `portfolio-activity.timer` refreshes `/activity.json` (latest GitHub commits) every 30 minutes.
- The CSP only allows self, Google Fonts, Umami and Ko-fi: a new external domain must be added to `deploy/nginx/portfolio-security-headers.conf` first.
- `moi.bastiengaffet.fr` (old Netlify address) now redirects with a 301 to the same path on the apex.

## CV files

Two PDF versions exist at the root: `cv-bastien-gaffet-en.pdf` and `cv-bastien-gaffet-fr.pdf`.
The `cv.html` page provides download buttons for both.

## "The Others"

A planned Story arc about influential people — deferred. Brief saved in `the-others-brief.md`.

## old/ folder

Contains superseded versions of pages. Do not edit or migrate files in `old/`.
