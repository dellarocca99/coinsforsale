#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_post.py - Renders the Facebook post text for a coin in items.json.

Deterministic and side-effect free (other than caching the exchange rate).
Mirrors the site's own display logic so a post never disagrees with the page:

  * title      -> window.getItemTitle          (i18n.js:132)
  * spec order -> the `specs` array            (item.js:131-142)
  * labels     -> T.es                         (i18n.js:24-40)
  * price      -> formatPrice + dolar blue     (currency.js)

Usage:
    python render_post.py --index 0 --index 39 [--eventos] [--grupo <slug>]
    python render_post.py --all --rate 1465
"""

import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta

HERE        = os.path.dirname(os.path.abspath(__file__))
ROOT        = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ITEMS_PATH  = os.path.join(ROOT, "items.json")
GROUPS_PATH = os.path.join(HERE, "groups.json")
RATE_CACHE  = os.path.join(HERE, "_rate.json")

RATE_API = "https://dolarapi.com/v1/dolares/blue"

FLAGS = {
    "Argentina": "\U0001F1E6\U0001F1F7",
    "USA":       "\U0001F1FA\U0001F1F8",
    "Uruguay":   "\U0001F1FA\U0001F1FE",
    "Bolivia":   "\U0001F1E7\U0001F1F4",
    "Francia":   "\U0001F1EB\U0001F1F7",
    "Perú": "\U0001F1F5\U0001F1EA",
    "Egipto":    "\U0001F1EA\U0001F1EC",
    "Italia":    "\U0001F1EE\U0001F1F9",
    "Austria":   "\U0001F1E6\U0001F1F9",
}

# Optional spec rows, in the exact order item.js renders them.
# `condition` and `region` are handled separately (condition is always on).
# `quantity` is internal stock and is NEVER shown - neither on the site nor
# here (CLAUDE.md). `mintage` is formatted es-AR, like the site.
SPEC_FIELDS = [
    ("denomination", "Denominación"),
    ("variety",      "Variante"),
    ("mint",         "Ceca"),  # -> "Editorial" for books, same as item.js
    ("weight",       "Peso"),
    ("diameter",     "Diámetro"),
    ("composition",  "Composición"),
    ("mintage",      "Tirada"),
    ("reference",    "Referencia"),
]

# Rotated across groups so the same coin is not byte-identical everywhere.
# All read as "a coin for sale"; none changes the meaning of the post.
EMOJIS_TITULO = ["🪙", "⭐", "🔷", "🏵️", "🔎"]

LINE_UBICACION = "\U0001F4CD La pieza se encuentra en Mar del Plata. Envíos a todo el país."
LINE_PAGO      = "\U0001F4B3 Pago por transferencia bancaria, Mercado Pago o efectivo."
# The 🤝 events line is built from groups.json -> "_eventos" (name + date) and
# only carries upcoming events: a hardcoded line once went out stale.
LINE_PROMO     = "\U0001F517 Más piezas como esta en https://fedixcoins.com.ar"


# -- Data -------------------------------------------------

def load_items():
    with open(ITEMS_PATH, encoding="utf-8") as f:
        return json.load(f)


def load_groups():
    with open(GROUPS_PATH, encoding="utf-8") as f:
        return json.load(f)


def eventos_proximos(hoy=None):
    """Upcoming events from groups.json -> _eventos, sorted by date.

    Each entry: {"nombre": "Coin Show Buenos Aires", "fecha": "YYYY-MM-DD"}.
    An event stays in the post up to and including its own day.
    """
    hoy = hoy or datetime.now().strftime("%Y-%m-%d")
    evs = load_groups().get("_eventos") or []
    return sorted((e for e in evs if e.get("fecha", "") >= hoy),
                  key=lambda e: e["fecha"])


def linea_eventos(eventos):
    """The 🤝 line for the given events, or None when there are none."""
    if not eventos:
        return None
    partes = ["%s (%s)" % (e["nombre"], datetime.strptime(
        e["fecha"], "%Y-%m-%d").strftime("%d/%m")) for e in eventos]
    if len(partes) == 1:
        return "\U0001F91D Se puede coordinar entrega en el evento %s." % partes[0]
    return "\U0001F91D Se puede coordinar entrega en eventos: %s y %s." % (
        ", ".join(partes[:-1]), partes[-1])


# -- Exchange rate ----------------------------------------

def _needs_refresh(ts):
    """True when the cached timestamp predates today's 04:00 cutoff.

    Same rule as currency.js:11 so the post and the site refresh in step.
    """
    if not ts:
        return True
    now = datetime.now()
    cutoff = now.replace(hour=4, minute=0, second=0, microsecond=0)
    if now < cutoff:
        cutoff -= timedelta(days=1)
    return ts < cutoff.timestamp()


def get_rate(override=None):
    """USD->ARS (dolar blue, venta). Falls back to the cache when offline."""
    if override:
        return float(override)

    cached, cached_ts = None, None
    if os.path.exists(RATE_CACHE):
        try:
            with open(RATE_CACHE, encoding="utf-8") as f:
                blob = json.load(f)
            cached, cached_ts = float(blob["rate"]), float(blob["ts"])
        except (ValueError, KeyError, OSError):
            pass

    if cached is not None and not _needs_refresh(cached_ts):
        return cached

    # dolarapi answers 403 to urllib's default User-Agent; the browser (and so
    # currency.js) never hits this. Send a normal UA.
    req = urllib.request.Request(
        RATE_API,
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            rate = float(json.load(resp)["venta"])
        if rate > 0:
            with open(RATE_CACHE, "w", encoding="utf-8") as f:
                json.dump({"rate": rate, "ts": datetime.now().timestamp()}, f)
            return rate
    except Exception:
        pass  # network down - fall through to whatever we had

    if cached is None:
        raise SystemExit(
            "No se pudo obtener la cotizacion y no hay cache. "
            "Pasa --rate <valor> para renderizar igual."
        )
    return cached


def format_ars(usd, rate):
    """round(usd * rate) with es-AR thousands separators.

    currency.js uses Intl 'es-AR' currency style, which renders '$ 219.750'
    with a non-breaking space. We drop the space - same number, cleaner in
    a Facebook post.
    """
    try:
        usd = float(usd)
    except (TypeError, ValueError):
        return str(usd or "")
    return "$" + format(round(usd * rate), ",d").replace(",", ".")


# -- Rendering --------------------------------------------

def item_title(item):
    """Mirrors window.getItemTitle (i18n.js:132)."""
    if item.get("title"):
        return item["title"]
    if item.get("denomination"):
        return "%s %s" % (item["denomination"], item.get("year"))
    return str(item.get("year", ""))


def spec_lines(item, swap_medidas=False):
    """Mirrors the `specs` array in item.js:131-142.

    Country and year are deliberately absent: they live in the line under
    the title, exactly as the site puts them in the eyebrow.
    """
    rows = [("Estado", item.get("condition"))]
    if item.get("region"):
        rows.append(("Región", item["region"]))
    campos = list(SPEC_FIELDS)
    if swap_medidas:
        # Peso and Diámetro are adjacent and interchangeable: swapping them
        # changes the text without changing what it says.
        i = [k for k, _ in campos].index("weight")
        campos[i], campos[i + 1] = campos[i + 1], campos[i]
    for key, label in campos:
        value = item.get(key)
        if key == "mintage":
            # item.js: Number.isFinite(item.mintage), es-AR thousands.
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            value = format(int(value), ",d").replace(",", ".")
        if value:
            if key == "mint" and item.get("book"):
                label = "Editorial"
            rows.append((label, value))
    return ["▪️ %s: %s" % (label, value) for label, value in rows]


def render(item, rate, eventos=None, promo=True, prefijo=None, variante=None):
    """`eventos` is a list from eventos_proximos(); empty/None = no 🤝 line.

    `prefijo` is a group-mandated first line.

    Two groups ("numismatica argentina y del mundo", "TODO NUMISMÁTICA")
    require every post to state its kind — venta, consulta, muestra, subasta —
    or it gets deleted. It goes on its own line above the title.

    `variante` (an int, normally derived from the group slug) shifts the
    opening emoji and swaps two pairs of interchangeable lines, so the same
    coin does not go out byte-identical to every group. Nothing is added or
    removed: every group still gets the price, location, payment and delivery
    lines that their rules require. Deterministic, so a re-render of the same
    (group, coin) reproduces the same text.
    """
    v = 0 if variante is None else int(variante)

    flag = FLAGS.get(item.get("country"), "")
    eyebrow = ("%s %s" % (flag, item.get("country", ""))).strip()
    if item.get("year") is not None:
        eyebrow += "  ·  %s" % item["year"]

    out = []
    if prefijo:
        out.append(prefijo)
    out += ["%s %s" % (EMOJIS_TITULO[v % len(EMOJIS_TITULO)], item_title(item)),
            eyebrow, ""]
    out += spec_lines(item, swap_medidas=bool(v // 5 % 2))
    out += ["", "\U0001F4B5 %s" % format_ars(item.get("price"), rate)]

    if item.get("description"):
        out += ["", item["description"]]

    cierre = [LINE_UBICACION, LINE_PAGO]
    if v // 10 % 2:
        cierre.reverse()
    out += [""] + cierre
    linea = linea_eventos(eventos)
    if linea:
        out.append(linea)
    if promo:
        out.append(LINE_PROMO)

    return "\n".join(out)


def variante_de(grupo):
    """The group's declared `variante`, or 0.

    Deliberately NOT derived from the slug: a character-sum hash collided for
    5 of 11 groups, which defeats the whole point. The value is assigned by
    hand in groups.json so every group is visibly distinct. Bits are
    independent - emoji v%5, measures v//5%2, closing order v//10%2 - so
    0..19 are all different.
    """
    if isinstance(grupo, dict):
        return int(grupo.get("variante") or 0)
    return 0


# -- CLI --------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description="Renderiza el texto del post de Facebook.")
    ap.add_argument("--index", type=int, action="append", default=[],
                    help="Indice en items.json (repetible).")
    ap.add_argument("--all", action="store_true",
                    help="Renderiza todos los items disponibles (no vendidos).")
    ap.add_argument("--eventos", action="store_true",
                    help="Incluye la linea de entrega en los eventos proximos "
                         "de groups.json -> _eventos.")
    ap.add_argument("--grupo", default=None,
                    help="Slug de groups.json. Define si va la linea de promo.")
    ap.add_argument("--rate", type=float, default=None,
                    help="Cotizacion USD->ARS fija (evita la llamada de red).")
    args = ap.parse_args()

    if not args.index and not args.all:
        ap.error("Indica --index N o --all.")

    items = load_items()

    promo, prefijo, variante = True, None, None
    if args.grupo:
        groups = load_groups()
        if args.grupo not in groups:
            raise SystemExit(
                "El grupo '%s' no esta en groups.json. No se publica en grupos "
                "sin ficha: hay que relevar sus reglas primero." % args.grupo
            )
        # promo must be an explicit boolean. null means "rules not surveyed",
        # and defaulting that to True is exactly what the hard rule exists to
        # prevent: it would slip the promo line into a group that bans it.
        prefijo = groups[args.grupo].get("prefijo")
        variante = variante_de(groups[args.grupo])
        promo = groups[args.grupo].get("promo")
        if not isinstance(promo, bool):
            raise SystemExit(
                "El grupo '%s' tiene promo=%r (sin relevar). Confirma si permite "
                "promocionar y ponelo en groups.json antes de publicar ahi."
                % (args.grupo, promo)
            )

    rate = get_rate(args.rate)

    eventos = eventos_proximos() if args.eventos else None
    if args.eventos and not eventos:
        print("AVISO: --eventos sin eventos proximos en groups.json -> _eventos;"
              " va sin la linea.", file=sys.stderr)

    if args.all:
        targets = [n for n, i in enumerate(items)
                   if not i.get("sold") and not i.get("book")]
    else:
        targets = args.index
        # An explicit --index is honoured, but say so loudly: a sold coin or a
        # book (which the site renders with "Editorial" instead of "Ceca") has
        # no business in a for-sale post.
        for n in targets:
            if 0 <= n < len(items):
                if items[n].get("sold"):
                    print("AVISO: el indice %s esta VENDIDO." % n, file=sys.stderr)
                if items[n].get("book"):
                    print("AVISO: el indice %s es un LIBRO, no una moneda." % n,
                          file=sys.stderr)

    print("Cotizacion USD->ARS: %s\n" % rate, file=sys.stderr)

    for n in targets:
        if n < 0 or n >= len(items):
            raise SystemExit("Indice fuera de rango: %s" % n)
        print("=" * 46)
        print("-- items.json index %s --" % n)
        print(render(items[n], rate, eventos=eventos, promo=promo, prefijo=prefijo, variante=variante))
    print("=" * 46)


if __name__ == "__main__":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8", buffering=1)
    main()
