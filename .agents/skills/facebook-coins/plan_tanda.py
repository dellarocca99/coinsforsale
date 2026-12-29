#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
plan_tanda.py - Builds a publishing batch (_plan.json) for PUBLICAR.md.

Picks the coins, decides which groups each one goes to, and renders the exact
text of every step. It never touches the browser: it only writes the plan.

Rules applied, all read from groups.json / _posted.json:
  * a group missing from groups.json is never a destination
  * dias_permitidos (e.g. the 70k group: viernes/sabado/domingo only)
  * max_por_dia, counting what _posted.json already has for today
  * a coin is never planned twice in the same group (ever)
  * selection skips coins already posted in every group open today, and
    puts never-posted and new ("Nuevo", addedon < 1 month) coins first
  * promo:false groups get the text without the fedixcoins.com.ar line
  * --eventos only adds the line for upcoming events in groups.json -> _eventos

Modes:
  multi       one composer per (coin, promo profile), published to several
              groups through Facebook's "Agregar grupos". Text is shared
              inside a profile, so it carries the prefix every group needs.
  individual  one post per (coin, group), each with its own prefix, promo and
              variant, ordered in rounds (coin 1 everywhere, then coin 2...).

Usage:
    python plan_tanda.py [--modo multi|individual] [--premium 3] [--variadas 2]
                         [--eventos] [--rate 1545] [--indices 200,129,...]
"""

import argparse
import io
import json
import os
import sys
from datetime import datetime

import render_post as R

HERE        = os.path.dirname(os.path.abspath(__file__))
POSTED_PATH = os.path.join(HERE, "_posted.json")
PLAN_PATH   = os.path.join(HERE, "_plan.json")

DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]

# Every multi-group composer carries it: harmless where it is optional and
# mandatory in "numismatica argentina y del mundo" and "TODO NUMISMATICA".
PREFIJO_MULTI = "\U0001F4B0 VENTA"

VARIADAS_MIN, VARIADAS_MAX = 15, 60  # USD


# -- Inputs -----------------------------------------------

def load_posted():
    if not os.path.exists(POSTED_PATH):
        return {}
    with open(POSTED_PATH, encoding="utf-8") as f:
        return json.load(f)


def excluidas(groups):
    """Indices the user never wants in a Facebook batch (groups.json ->
    _monedas_excluidas). Keyed by items.json index, which is stable."""
    return {int(k) for k in groups.get("_monedas_excluidas", {})}


def publicables(items, fuera=()):
    """Coins that can be posted: for sale, not a book, with a full spec sheet,
    and not in the user's never-post list.

    Requiring numista_id drops the Blister Mundial 1978, the only item without
    a Numista type (it is a set, not a coin).
    """
    return [(n, i) for n, i in enumerate(items)
            if not i.get("sold") and not i.get("book") and i.get("numista_id")
            and n not in fuera]


def es_nueva(item, hoy):
    """Same rule as the site's "Nuevo" ribbon: addedon within the last month."""
    try:
        added = datetime.strptime(item.get("addedon", ""), "%d-%m-%Y")
    except ValueError:
        return False
    return (hoy - added).days <= 31


# -- Coin selection ---------------------------------------

def elegir(items, n_premium, n_variadas, posted=None, grupos=None, hoy=None,
           fuera=()):
    """Picks the batch. A recurring run must not keep picking the same coins:

      * a coin already posted in every group available today is dropped
        (the plan would have zero steps for it - that's what happened when
        the top-priced coins were picked again after being posted);
      * coins never posted anywhere come first, then new ones (the site's
        "Nuevo" ribbon), then price.
    """
    posted, grupos, hoy = posted or {}, grupos or {}, hoy or datetime.now()
    con_post = {n for g, v in posted.items()
                if not g.startswith("_") and isinstance(v, dict) for n in v}

    def pendiente(n):
        return any(not ya_publicada(posted, g, n) for g in grupos) if grupos \
            else True

    def prioridad(x):
        n, i = x
        return (str(n) in con_post, not es_nueva(i, hoy), -(i.get("price") or 0))

    pool = [(n, i) for n, i in publicables(items, fuera) if pendiente(n)]
    elegidas, titulos, paises = [], set(), set()

    def tomar(n, i):
        elegidas.append(n)
        titulos.add(R.item_title(i))
        paises.add(i.get("country"))

    # Premium: above the mid range, never-posted / new first, then by price;
    # distinct titles. Falls back to the whole pool when the range runs dry.
    caras = [x for x in pool if (x[1].get("price") or 0) > VARIADAS_MAX]
    for n, i in sorted(caras, key=prioridad) + sorted(pool, key=prioridad):
        if n in elegidas:
            continue
        if len(elegidas) >= n_premium:
            break
        if R.item_title(i) in titulos:
            continue
        # Keep at least two countries among the premium picks.
        if (len(elegidas) == n_premium - 1 and len(paises) == 1
                and i.get("country") in paises):
            continue
        tomar(n, i)

    # Variadas: mid price, with description and KM#. Never-posted coins come
    # before country variety (a coin already posted almost everywhere yields a
    # one-group step); within that, prefer a country the batch lacks.
    medio = [(n, i) for n, i in pool
             if VARIADAS_MIN <= (i.get("price") or 0) <= VARIADAS_MAX
             and i.get("description") and i.get("reference")
             and n not in elegidas]
    medio.sort(key=prioridad)
    for solo_sin_post, preferir_pais_nuevo in ((True, True), (True, False),
                                               (False, True), (False, False)):
        for n, i in medio:
            if len(elegidas) >= n_premium + n_variadas:
                break
            if R.item_title(i) in titulos or n in elegidas:
                continue
            if solo_sin_post and str(n) in con_post:
                continue
            if preferir_pais_nuevo and i.get("country") in paises:
                continue
            tomar(n, i)

    return elegidas


# -- Group eligibility ------------------------------------

def grupos_hoy(groups, hoy):
    # `pausado`: an admin froze the group and nobody can post; the composer
    # simply is not there (found 10-09 on the 13k group).
    return {k: g for k, g in groups.items()
            if not k.startswith("_") and not g.get("pausado")
            and (not g.get("dias_permitidos") or hoy in g["dias_permitidos"])}


def uso_hoy(posted, fecha):
    """Posts already made today, per group."""
    return {g: sum(1 for d in v.values() if d == fecha)
            for g, v in posted.items()
            if not g.startswith("_") and isinstance(v, dict)}


def ya_publicada(posted, grupo, n):
    return str(n) in (posted.get(grupo) or {})


def vendidas_con_post(items, posted, ahora, dias=30):
    """Coins sold in the last `dias` days that still have Facebook posts up.

    The post stays in the group after a sale; the user marks it as sold (or
    deletes it) by hand. Listed so a buyer is not left asking for a gone coin.
    """
    salida = []
    for n, it in enumerate(items):
        if not it.get("sold"):
            continue
        try:
            soldon = datetime.strptime(it.get("soldon", ""), "%d-%m-%Y")
        except ValueError:
            continue
        if (ahora - soldon).days > dias:
            continue
        grupos_post = [g for g, v in posted.items()
                       if not g.startswith("_") and isinstance(v, dict)
                       and str(n) in v]
        if grupos_post:
            salida.append((n, R.item_title(it), it["soldon"], grupos_post))
    return salida


# -- Plan -------------------------------------------------

MAX_AGREGAR = 9  # "Publica en hasta 9 grupos a los que perteneces"


def repartir(destinos, todos_nombres):
    """Split a profile's destinations into composers: [(base, [agregar...])].

    "Agregar grupos" identifies groups only by name - no id, no link. Three
    groups are called "Numismática Argentina"/"Numismatica Argentina", and
    one of them (70k) only takes commercial posts Fri-Sun. So a group whose
    name is not unique across groups.json is never ticked from that list:
    it becomes the base of its own composer, opened by its unambiguous URL.
    """
    if not destinos:
        return []
    cuenta = {}
    for nombre in todos_nombres.values():
        cuenta[nombre] = cuenta.get(nombre, 0) + 1
    ambiguos = [g for g in destinos if cuenta[todos_nombres[g]] > 1]
    unicos = [g for g in destinos if cuenta[todos_nombres[g]] == 1]

    bases = ambiguos or unicos[:1]
    if not ambiguos:
        unicos = unicos[1:]

    salida = []
    for i, base in enumerate(bases):
        if i == 0:
            salida.append((base, unicos[:MAX_AGREGAR]))
            resto = unicos[MAX_AGREGAR:]
        else:
            salida.append((base, []))
    while resto:
        salida.append((resto[0], resto[1:1 + MAX_AGREGAR]))
        resto = resto[1 + MAX_AGREGAR:]
    return salida


def armar(items, groups, posted, indices, modo, rate, eventos, fecha,
          todos_nombres):
    uso = uso_hoy(posted, fecha)
    pasos = []

    def cupo(g):
        return uso.get(g, 0) < groups[g].get("max_por_dia", 5)

    def reservar(g):
        uso[g] = uso.get(g, 0) + 1

    if modo == "multi":
        perfiles = [("con promo", True), ("sin promo", False)]
        for k, n in enumerate(indices):
            it = items[n]
            for nombre_perfil, promo in perfiles:
                destinos = [g for g in groups
                            if groups[g].get("promo") is promo
                            and not ya_publicada(posted, g, n) and cupo(g)]
                for g in destinos:
                    reservar(g)
                texto = R.render(it, rate, eventos=eventos, promo=promo,
                                 prefijo=PREFIJO_MULTI, variante=k)
                for base, agregar in repartir(destinos, todos_nombres):
                    grupos_paso = [base] + agregar
                    pasos.append({
                        "moneda": R.item_title(it), "idx": n,
                        "perfil": nombre_perfil,
                        # The composer opens at `url` (the base group); the
                        # rest are ticked by exact name in "Agregar grupos".
                        "url": groups[base]["url"],
                        "base": groups[base]["nombre"],
                        "agregar": [groups[g]["nombre"] for g in agregar],
                        "destinos": grupos_paso,
                        "destinos_nombres": [groups[g]["nombre"] for g in grupos_paso],
                        # Vary by coin: in multi mode the text is shared across
                        # a profile, so what can differ is one coin from the next.
                        "texto": texto,
                        "fotos": [os.path.abspath(os.path.join(R.ROOT, p))
                                  for p in it.get("images", [])],
                    })
    else:
        for n in indices:  # rounds: this coin in every group, then the next
            it = items[n]
            for g, gr in groups.items():
                if ya_publicada(posted, g, n) or not cupo(g):
                    continue
                reservar(g)
                pasos.append({
                    "moneda": R.item_title(it), "idx": n,
                    "url": gr["url"], "destinos": [g],
                    "destinos_nombres": [gr["nombre"]],
                    "texto": R.render(it, rate, eventos=eventos,
                                      promo=gr["promo"], prefijo=gr.get("prefijo"),
                                      variante=R.variante_de(gr)),
                    "fotos": [os.path.abspath(os.path.join(R.ROOT, p))
                              for p in it.get("images", [])],
                })
    return pasos


def main():
    ap = argparse.ArgumentParser(description="Arma la tanda de publicacion.")
    # Facebook hides the Foto/video button once a second group is added, but
    # photos attached BEFORE adding groups are kept and published to every
    # group (verified 10-09 in a pending post of TODO NUMISMATICA). So multi
    # works as long as PUBLICAR.md attaches photos first.
    ap.add_argument("--modo", choices=["multi", "individual"], default="multi")
    ap.add_argument("--premium", type=int, default=3)
    ap.add_argument("--variadas", type=int, default=2)
    ap.add_argument("--indices", default=None,
                    help="Indices fijos separados por coma (salta la seleccion).")
    ap.add_argument("--eventos", action="store_true")
    ap.add_argument("--rate", type=float, default=None)
    args = ap.parse_args()

    items = R.load_items()
    todos = R.load_groups()
    posted = load_posted()

    ahora = datetime.now()
    hoy, fecha = DIAS[ahora.weekday()], ahora.strftime("%Y-%m-%d")
    groups = grupos_hoy(todos, hoy)
    fuera = [k for k in todos if not k.startswith("_") and k not in groups]

    nunca = excluidas(todos)
    if args.indices:
        indices = [int(x) for x in args.indices.split(",")]
        for n in indices:
            if items[n].get("sold") or items[n].get("book"):
                raise SystemExit("El indice %d esta vendido o es un libro." % n)
            if n in nunca:
                raise SystemExit("El indice %d esta en groups.json -> "
                                 "_monedas_excluidas: no va a Facebook." % n)
    else:
        destinos_hoy = {k: g for k, g in groups.items()
                        if isinstance(g.get("promo"), bool)}
        indices = elegir(items, args.premium, args.variadas,
                         posted=posted, grupos=destinos_hoy, hoy=ahora,
                         fuera=nunca)

    rate = R.get_rate(args.rate)
    eventos = R.eventos_proximos(fecha) if args.eventos else []
    if args.eventos and not eventos:
        print("AVISO: --eventos pero no hay eventos proximos en groups.json -> "
              "_eventos: la tanda va sin la linea de eventos.\n")
    # Names are compared across ALL groups, not just today's: the 70k group
    # still shares a name with the 13k one even on a day it is excluded, and
    # it still shows up in Facebook's "Agregar grupos" list.
    todos_nombres = {k: g["nombre"] for k, g in todos.items()
                     if not k.startswith("_")}
    pasos = armar(items, groups, posted, indices, args.modo, rate,
                  eventos, fecha, todos_nombres)

    with io.open(PLAN_PATH, "w", encoding="utf-8") as f:
        json.dump({"fecha": fecha, "dia": hoy, "modo": args.modo, "rate": rate,
                   "eventos": eventos, "pasos": pasos},
                  f, ensure_ascii=False, indent=1)

    total = sum(len(p["destinos"]) for p in pasos)
    print("Tanda %s (%s) - modo %s - cotizacion %s - eventos: %s"
          % (fecha, hoy, args.modo, rate,
             R.linea_eventos(eventos) if eventos else "no"))
    vendidas = vendidas_con_post(items, posted, ahora)
    if vendidas:
        print("Vendidas en los ultimos 30 dias que tienen posts en Facebook "
              "(marcarlas como vendidas o borrarlas):")
        for n, titulo, soldon, grupos_post in vendidas:
            print("  [%d] %s - vendida %s - en: %s"
                  % (n, titulo, soldon, ", ".join(grupos_post)))
    if fuera:
        print("Excluidos hoy por dia: %s" % ", ".join(fuera))
    print()
    for n in indices:
        it = items[n]
        print("  [%d] %s - USD %s - %s" % (n, R.item_title(it), it.get("price"),
                                          it.get("country")))
    print()
    for k, p in enumerate(pasos, 1):
        print("Paso %2d: %-42s -> %d grupo(s)%s"
              % (k, p["moneda"][:42], len(p["destinos"]),
                 " [%s]" % p["perfil"] if p.get("perfil") else ""))
    print()
    print("TOTAL: %d publicaciones en %d pasos -> %s"
          % (total, len(pasos), os.path.basename(PLAN_PATH)))


if __name__ == "__main__":
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8",
                          buffering=1)
    main()
