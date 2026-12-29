"""Valida items.json contra las reglas del catálogo, comparando con una versión base (git).

Uso (desde la raíz del repo):
    python -X utf8 .claude/skills/alta-monedas/validate_items.py [--base HEAD] [--items items.json]

Sale con código 1 si hay ERRORES; las ADVERTENCIAS no cortan pero el reviewer las tiene que mirar.
Las entradas viejas no tienen todos los campos: los obligatorios se exigen solo a las nuevas
(índice >= largo de la base). Las reglas generales (fechas, fotos, tipos) valen para todas.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

DATE_RE = re.compile(r"^\d{2}-\d{2}-\d{4}$")
IMG_NAME_RE = re.compile(r"^images/[a-z0-9_\-/]+\.(jpe?g|png|webp)$")
# Palabras que suelen indicar defectos: el reviewer debe confirmar que el usuario las dijo/aprobó.
DAMAGE_RE = re.compile(
    r"picad|golpe|rayon|rayad|limpiad|lavad|marca|agujer|perforad|doblad|"
    r"\bpits?\b|pitted|scratch|cleaned|rim (bump|ding|nick)|holed|bent|damage",
    re.IGNORECASE,
)
IDENTITY_FIELDS = ("country", "year", "denomination", "book_type")
PAIRS = (("description", "description_en"), ("variety", "variety_en"))


def load_base(ref, path):
    try:
        raw = subprocess.run(
            ["git", "show", f"{ref}:{path}"], capture_output=True, check=True
        ).stdout.decode("utf-8")
        return json.loads(raw)
    except subprocess.CalledProcessError as e:
        sys.exit(f"No pude leer {ref}:{path} de git: {e.stderr.decode(errors='replace')}")


def parse_date(s):
    try:
        return datetime.datetime.strptime(s, "%d-%m-%Y").date()
    except ValueError:
        return None


def name(i, it):
    return f"[{i}] {it.get('title') or it.get('denomination', '?')} {it.get('year', '')}".strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="HEAD", help="ref de git contra la que comparar (default HEAD)")
    ap.add_argument("--items", default="items.json", help="archivo a validar (default: el del repo)")
    ap.add_argument("--base-path", default="items.json", help="ruta del items.json dentro de la ref base")
    ap.add_argument("--desc-corta", default="tools/etiquetas/desc_corta.json")
    args = ap.parse_args()

    with open(args.items, encoding="utf-8") as f:
        items = json.load(f)
    base = load_base(args.base, args.base_path)
    desc_corta = {}
    if os.path.exists(args.desc_corta):
        with open(args.desc_corta, encoding="utf-8") as f:
            desc_corta = json.load(f)

    errors, warnings, info = [], [], []
    E, W = errors.append, warnings.append
    today = datetime.date.today()
    known_conditions = {b.get("condition") for b in base}
    known_countries = {b.get("country") for b in base}

    # 1. Append-only
    if len(items) < len(base):
        E(f"APPEND-ONLY: items.json tiene {len(items)} entradas y la base {len(base)}: se borraron entradas.")
    for i, b in enumerate(base[: len(items)]):
        it = items[i]
        changed = sorted(k for k in set(b) | set(it) if b.get(k) != it.get(k))
        if not changed:
            continue
        info.append(f"{name(i, it)} modificada: {', '.join(changed)}")
        for k in IDENTITY_FIELDS:
            if k in changed and b.get(k) is not None:
                E(f"IDENTIDAD {name(i, it)}: cambió '{k}' ({b.get(k)!r} -> {it.get(k)!r}). "
                  "¿Se reordenó o pisó una entrada? El índice es la identidad de la moneda.")
        if "title" in changed and b.get("title"):
            W(f"{name(i, it)}: cambió el título ({b.get('title')!r} -> {it.get('title')!r}); "
              "en ML solo se puede cambiar si la publicación no tuvo ventas.")
        if b.get("sold") and not it.get("sold"):
            W(f"{name(i, it)}: estaba vendida y ya no: ¿devolución? Confirmar con el usuario.")
        for k in ("description", "description_en"):
            if k in changed and it.get(k) and DAMAGE_RE.search(it[k]):
                W(f"{name(i, it)}: '{k}' menciona algo que parece un defecto: confirmar que lo dijo el usuario.")
    new_from = len(base)

    # 2. Reglas para todas las entradas
    for i, it in enumerate(items):
        n = name(i, it)
        for k in ("addedon", "soldon"):
            v = it.get(k)
            if v is not None and (not isinstance(v, str) or not DATE_RE.match(v) or not parse_date(v)):
                E(f"{n}: '{k}' = {v!r} no es una fecha DD-MM-YYYY válida.")
        if it.get("sold") and not it.get("soldon"):
            E(f"{n}: sold=true sin 'soldon'.")
        if it.get("soldon") and not it.get("sold"):
            E(f"{n}: tiene 'soldon' pero no sold=true.")
        p = it.get("price")
        if not isinstance(p, (int, float)) or isinstance(p, bool) or p <= 0:
            E(f"{n}: price = {p!r} (tiene que ser un número > 0, en USD).")
        for k in ("mintage", "quantity", "numista_id"):
            v = it.get(k)
            if v is not None and (not isinstance(v, int) or isinstance(v, bool) or v < 0):
                E(f"{n}: '{k}' = {v!r} tiene que ser un entero >= 0.")
        for k in ("ml", "sold", "featured", "book"):
            if k in it and not isinstance(it[k], bool):
                E(f"{n}: '{k}' = {it[k]!r} tiene que ser true/false.")
        imgs = it.get("images")
        if not isinstance(imgs, list) or not imgs:
            E(f"{n}: 'images' vacío o no es una lista.")
        else:
            for path in imgs:
                if not os.path.isfile(path):
                    E(f"{n}: no existe la foto {path}.")
            if len(set(imgs)) != len(imgs):
                E(f"{n}: fotos repetidas en 'images'.")

    # 3. Entradas nuevas: más estrictas
    for i in range(new_from, len(items)):
        it = items[i]
        n = name(i, it)
        is_book = bool(it.get("book"))
        req = ["price", "condition", "country", "images", "addedon"] + ([] if is_book else ["year"])
        for k in req:
            if it.get(k) in (None, "", []):
                E(f"{n} (nueva): falta '{k}'.")
        if not it.get("title") and not it.get("denomination"):
            E(f"{n} (nueva): falta 'title' (o al menos 'denomination').")
        if not it.get("title") and not it.get("year"):
            E(f"{n} (nueva): sin 'title' hace falta 'denomination' + 'year' (la web arma el nombre con eso).")
        d = parse_date(it.get("addedon") or "")
        if d and d != today:
            W(f"{n} (nueva): addedon {it['addedon']} no es hoy ({today:%d-%m-%Y}).")
        if it.get("sold"):
            W(f"{n} (nueva): se da de alta ya vendida.")
        if it.get("condition") not in known_conditions:
            W(f"{n} (nueva): condición {it.get('condition')!r} no usada antes (existentes: "
              f"{', '.join(sorted(c for c in known_conditions if c))}).")
        if it.get("country") not in known_countries:
            W(f"{n} (nueva): país nuevo {it.get('country')!r}: revisar ortografía (en castellano, como los demás).")
        for path in it.get("images") or []:
            if not IMG_NAME_RE.match(path):
                W(f"{n} (nueva): nombre de foto {path!r} fuera de convención (minúsculas, sin espacios, images/).")
            for j in range(new_from):
                if path in (items[j].get("images") or []):
                    E(f"{n} (nueva): la foto {path} ya la usa {name(j, items[j])}.")
        if not is_book:
            if it.get("mintage") is None:
                W(f"{n} (nueva): sin 'mintage'. Está bien solo si no hay cifra segura en la fuente del país.")
            for k in ("composition", "diameter", "weight", "reference"):
                if not it.get(k):
                    W(f"{n} (nueva): falta '{k}' (ficha técnica; ver numista-enrich).")
            if str(i) not in desc_corta and not it.get("sold"):
                W(f"{n} (nueva): falta su descripción corta en tools/etiquetas/desc_corta.json (clave \"{i}\").")
        for es, en in PAIRS:
            if bool(it.get(es)) != bool(it.get(en)):
                E(f"{n} (nueva): '{es}' y '{en}' tienen que ir juntos.")
        for k in ("description", "description_en", "variety", "variety_en"):
            if it.get(k) and DAMAGE_RE.search(it[k]):
                W(f"{n} (nueva): '{k}' menciona algo que parece un defecto: confirmar que lo dijo el usuario.")
        if desc_corta.get(str(i)) and DAMAGE_RE.search(desc_corta[str(i)]):
            W(f"{n} (nueva): la descripción corta menciona algo que parece un defecto.")

    # Reporte
    added = len(items) - len(base)
    print(f"Base {args.base}: {len(base)} entradas · actual: {len(items)} ({'+' if added >= 0 else ''}{added})")
    if added > 0:
        for i in range(new_from, len(items)):
            it = items[i]
            print(f"  nueva {name(i, it)} · {it.get('condition')} · US$ {it.get('price')}"
                  f"{' · solo web' if it.get('ml') is False else ''}")
    for line in info:
        print("  " + line)
    print()
    for title, lst in (("ERRORES", errors), ("ADVERTENCIAS", warnings)):
        print(f"{title} ({len(lst)})")
        for line in lst:
            print("  - " + line)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
