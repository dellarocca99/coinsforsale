# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A static numismatic (coin-selling) storefront. No build tools, frameworks, or package manager — open `index.html` directly in a browser or serve with any static file server (e.g. `python -m http.server`).

## Workflow (orquestador + subagentes)

La sesión principal **orquesta**: no edita código ni `items.json` a mano, delega en los subagentes de `.claude/agents/` y pide los OK al usuario entre etapas. Procedimiento completo en la skill **`flujo`** (`.claude/skills/flujo/SKILL.md`) — cargala apenas el pedido caiga en alguno de estos pipelines:

- **Web** (feature, mejora, bug): `ideas` → spec en `docs/ideas/` → OK → `ejecutor` → `tester` (FAIL ⇒ `ejecutor`) → OK → `ejecutor` commit+push.
- **Catálogo** (alta, baja, cambio de precio/datos/fotos): `abm` → `reviewer` (observaciones ⇒ `abm`) → OK → `ejecutor` commit+push → `ejecutor` ML vista previa → OK → `--apply` → hojas → `tester` smoke.
- **Vía rápida** ("vendí X", sincronizar ML, estado): directo a `ejecutor`.
- Preguntas, lecturas, Facebook, etiquetas sueltas: directo, sin pipeline.

Reglas de catálogo y fuentes de tirada por país: skill **`alta-monedas`** (validador: `python -X utf8 .claude/skills/alta-monedas/validate_items.py`). `abm` y `reviewer` tienen una guarda (`.claude/hooks/guard.py`) que les bloquea commit, push y `--apply`; `ideas` solo puede escribir en `docs/ideas/`; `tester` no tiene shell ni edición. Los agentes se cargan al abrir la sesión: si se editan, abrir una sesión nueva.

## Architecture

- **`items.json`** — single source of truth for all listings. Fields: `id`, `title`, `price`, `condition`, `country`, `year`, `quantity` (optional, internal stock — default 1, **never shown on the site**), `ml` (optional — `false` = sold only on the site, never listed on MercadoLibre), `ml_condition` / `ml_category` (optional per-item ML overrides, e.g. used catalogs without ISBN), `mintage` (optional integer, shown as "Tirada"; only when the figure for that exact year/mint/strike is certain — for US coins the source of truth is PCGS CoinFacts, falling back to Numista only when PCGS has no figure; for Uruguay, monedasuruguay.com), `variety` / `variety_en` (optional, shown as "Variante"), `description` (optional), `images` (array of paths relative to root), `addedon` (`DD-MM-YYYY`, load date — the coin shows a "Nuevo" ribbon for 1 month while unsold), `featured` (optional override of the home ordering: `true` pins it to the top, `false` sinks it).
- **`i18n.js`** — loaded first on both pages. Exposes `t(key)`, `getLang()`, `setLang(lang)`, `nItems(n)`, `waMessage(title, year)`. Language preference is stored in `localStorage` under `fedix_lang`. Default is `"es"`.
- **`index.html` + `script.js`** — catalog page. Two sections (`#section-coins`, `#section-about`) toggled via nav tabs and footer links. Section state is reflected in the URL hash (`#about`). Filters (country, condition) are populated dynamically from `items.json`.
- **`item.html` + `item.js`** — detail page. Reads `?id` from the URL. Re-renders on language change (`langchange` event). Includes gallery with thumbnails, lightbox (click image or Esc to close), and WhatsApp button.
- **`styles.css`** — shared stylesheet. Dark antiquarian theme. CSS variables in `:root`.
- **`images/`** — coin photos referenced by relative path in `items.json`.

## Key Details

- Brand name **"Fedix Coins"** is hardcoded in both HTML files — it intentionally does not change with the selected language.
- The seller's WhatsApp number is `PHONE = "5492235831244"` at the top of `script.js` and `item.js`. Update both if it changes.
- Home ordering: the default sort is "Destacadas" (`compareFeatured` in `script.js`) — tiers USA ≥ US$20 → Argentina/Uruguay ≥ US$20 → USA < 20 → AR/UY < 20 → other countries → sold; within the first tiers new coins lead, then price high→low. Threshold is `FEATURE_MIN_USD`.
- Adding a new item: append an entry to `items.json` (with `"addedon"` = today's date) and place its images under `images/`. No other files need to change on the site; publish it to MercadoLibre with the `mercadolibre-sync` skill.
- **`items.json` is append-only**: the array index is the coin's identity (used by `item.html?index=N`, `worker.js`, and as `SELLER_SKU` on MercadoLibre). Never reorder or delete entries — sold coins stay with `sold: true` + `soldon` (`DD-MM-YYYY`).
- **Cache busting**: the HTML pages load CSS/JS as `file?v=YYYYMMDD`. Cloudflare serves JS/CSS with `max-age=14400` (4 h) but HTML with 600 s, so whenever `styles.css`, `i18n.js`, `currency.js`, `script.js` or `item.js` change, bump the `?v=` in `index.html`, `item.html` and `devoluciones.html` (same value everywhere) — otherwise visitors get new HTML with stale scripts.
- `fetch("items.json")` requires an HTTP server — the page won't work when opened as a `file://` URL.

## SEO y Google Merchant Center

`worker.js` (Cloudflare Worker, se pega a mano en el dashboard) atiende tres rutas: `item.html*` (title, meta description, canonical, OG y JSON-LD `Product` + `BreadcrumbList` por moneda), `feed.xml` (feed de Merchant Center: monedas disponibles, precio en ARS al dólar blue de dolarapi, el mismo que usa `currency.js`) y `sitemap.xml` (home + monedas disponibles). Todo se arma en el momento desde `items.json`, así que agregar o vender monedas no requiere tocar nada. `robots.txt` apunta al sitemap. `index.html` tiene el JSON-LD `WebSite` + `Store` (nombre de marca, `alternateName`; sumar `sameAs` con las redes cuando estén).

## Etiquetas para sobres

`tools/etiquetas/etiquetas.py` (reportlab) genera un PDF A4 con un papelito de 45 × 48 mm por moneda disponible (20 por hoja): país, título, descripción corta, tirada < 3 M, referencia (índice) · estado, metal, peso · Ø (sólo plata) y, en el pie, QR a la ficha + marca + precio en USD. Spec completa en `ETIQUETAS_especificacion.md`. Al agregar monedas, sumar su descripción corta (1–3 palabras, sin historia) en `tools/etiquetas/desc_corta.json`.

`tools/etiquetas/hojas.py` genera `tools/etiquetas/organizacion_hojas.pdf` (versionado): el mapa de dónde va cada sobre en las hojas de 4 × 5 bolsillos. Orden: USA (hoja nueva) → Argentina (hoja nueva) → Uruguay + resto del mundo (comparten hojas); dentro de cada grupo, sistema monetario → valor facial → año. Regenerarlo al agregar o vender monedas.

## MercadoLibre sync

`tools/mercadolibre/ml_sync.py` keeps `items.json` and MercadoLibre in sync through the ML API (see `.agents/skills/mercadolibre-sync/SKILL.md`). Sale on the site → `sold-web` (qty −1; at 0 marks sold and closes the ML listing). Sale on ML → `sync-orders` (qty −1; relists on ML if stock remains, otherwise marks sold). Coins are listed used, stock 1; catalogs/albums (`book: true`) new with their whole stock, in their own ML category and package size. Mapping index → ML id lives in `tools/mercadolibre/ml_state.json`; policy in `ml_config.json`; tokens in the gitignored `_credentials.json`.
