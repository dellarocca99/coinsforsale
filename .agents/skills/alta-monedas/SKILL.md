---
name: alta-monedas
description: Reglas y procedimiento para dar de alta, de baja o modificar monedas (y catálogos/álbumes) en items.json de Fedix Coins — fotos del zip de WhatsApp, campos, tiradas según la fuente de cada país, descripciones sin defectos, descripción corta de etiquetas y validación. La usan los subagentes abm (prepara) y reviewer (revisa). Usar cuando el usuario mande monedas nuevas, pida corregir datos, precio o fotos de una moneda, o revisar un cambio de catálogo.
---

# Altas, bajas y modificaciones del catálogo

Esta skill es la fuente de verdad del proceso. La aplican dos roles:
- **abm** prepara los cambios en local (archivos del repo) y **no** commitea, no pushea ni toca MercadoLibre.
- **reviewer** revisa el resultado con `validate_items.py` y con el checklist de abajo, sin editar nada.

Los efectos externos (commit + push, que publican la web; `ml_sync --apply`; regenerar etiquetas y hojas; borrar el zip) los hace el **ejecutor** después del OK del usuario. Ver la skill `flujo`.

## Reglas duras

1. **`items.json` es append-only.** El índice del array es la identidad de la moneda (`item.html?index=N`, `worker.js`, `SELLER_SKU` en ML, claves de `desc_corta.json`). Las altas van **al final**. Nunca reordenar ni borrar entradas.
2. **Baja = venta.** Una moneda vendida queda en su lugar con `"sold": true` y `"soldon": "DD-MM-YYYY"`. Las ventas reales se registran con `ml_sync sold-web` (ejecutor), no a mano, porque también cierran o actualizan ML. Editar `sold` a mano solo para corregir.
3. **Fechas** siempre `DD-MM-YYYY` con dos dígitos (`addedon` = fecha de carga = hoy; `soldon`).
4. **Precios en USD**, número (no string). Si el usuario no dio el precio de una moneda, no lo inventes: preguntá (el abm lo devuelve como pendiente).
5. **Sin defectos sin permiso.** No escribir en `description`/`description_en`, `desc_corta.json` ni ML defectos que se ven en las fotos (picaduras, golpes en el canto, rayas, limpieza, marcas…) salvo que el usuario los haya dicho o aprobado. Un grado "Details" no autoriza a decir cuál es el detalle. Si ves algo, reportalo para que el orquestador le pregunte al usuario.
6. **Tirada (`mintage`) solo si es segura** para ese año, ceca y acuñación exactos. Si no hay cifra segura, el campo no va.
7. **`"ml": false`** = solo web (no se publica en ML). Va cuando lo diga el usuario (típico en oro o piezas caras).
8. Datos que no cambian nunca en una modificación: `country`, `year`, `denomination`, `book_type` de una entrada existente (cambiarlos es pisar otra moneda). Si de verdad están mal, avisá y que lo decida el usuario.

## Fuentes de datos por país

| País | Tirada, ceca, specs | Cómo |
|---|---|---|
| **USA** | **PCGS CoinFacts** (`pcgs.com/coinfacts/coin/<PCGS#>`). Si PCGS dice "Mintage: N/A", Numista. | pcgs.com da 403 a curl: leerlo desde el Chrome del usuario (Claude in Chrome). Desde una pestaña de coinfacts se puede `fetch('/coinfacts/coin/<n>')` + DOMParser para leer muchas páginas en un solo script. Numista trae el número PCGS en `references` (8xxxx/9xxxx son variantes RB/RD de la misma moneda). Si la narrativa de PCGS cita otro número, decirlo. |
| **Uruguay** | **monedasuruguay.com** ("Cantidad Acuñada"), no Numista. | HTML plano (latin-1), sirve con curl. Índices por año `https://monedasuruguay.com/mon/<año-inicio>.htm` (rangos en `catalogo.htm`), una página por moneda (`mon/<rango>/<NNN>.htm`). |
| **Argentina** (todo el territorio, 1574–2019) | **Janson 2020** en `janson/` (local, gitignoreado). | Empezar por `janson/INDEX.md` y seguir al archivo de la sección. Precios por estado en US$, tiradas y variantes. **Nunca** commitear ni citar en archivos públicos el contenido de `janson/`. |
| Resto | Numista. | |

Ficha técnica (`diameter`, `weight`, `composition`, `currency`, `reference`, `numista_id`, `region`): skill **numista-enrich** (API de Numista; cuota 2.000 req/mes). La API key la carga el usuario; nunca pedirla ni escribirla.

## Alta paso a paso (abm)

1. **Fotos.** El usuario deja un `WhatsApp Unknown <fecha>.zip` en la raíz del repo (o pasa las fotos de otra forma). Descomprimir en un directorio temporal del scratchpad, mirar las fotos y emparejar anverso/reverso de cada moneda.
2. **Nombres.** Copiar a `images/` en minúsculas, sin espacios ni tildes: `<tipo>_<año><ceca>-<n>.jpeg` o `<denominación>_<país>_<año>-<n>.jpeg` cuando el tipo solo es ambiguo (ej. `morgan_1886-1.jpeg`, `gold_dollar_1851o-1.jpeg`, `1cent_arg_1893-1.jpeg`, `1000pe_uru_2003-1.jpg`). `-1`, `-2`… en el orden en que se muestran (primero la foto principal). Si el nombre ya existe (otra moneda igual), seguir la numeración (`-3`, `-4`) — nunca pisar una foto existente.
3. **Entrada en `items.json`**, al final. Campos (orden habitual):
   - `title` (USA y tipos con apodo: `1 Dollar "Morgan" 1886`, `Quarter "Barber" 1892`, `Gold Dollar 1851-O`); las argentinas de circulación pueden ir sin `title` si tienen `denomination` + `year`.
   - `denomination`, `price`, `condition` (escala existente: AG, G, VG, F, VF, XF, AU, UNC, Proof, SMS, con `+` o ` Details`), `country` (en castellano: USA, Argentina, Uruguay, Austria…), `mint` (si importa: Philadelphia, New Orleans, San Francisco…), `composition` (+ `composition_en` si es metal precioso), `year`.
   - `ml: false` si corresponde, `quantity` si hay más de una igual.
   - `images`, ficha técnica (numista-enrich), `mintage`, `variety`/`variety_en` (solo variantes que dio el usuario o que la fuente confirma).
   - `description` + `description_en`: 1–2 oraciones sobre el tipo, la historia y la tirada. Nada de defectos. Siempre las dos.
   - `addedon`: hoy.
   - Catálogos/álbumes: `book: true`, `book_type` (`catalog`/`album`), `ml_condition`/`ml_category` según la skill mercadolibre-sync.
4. **Descripción corta** en `tools/etiquetas/desc_corta.json` (clave = índice como string): 1–3 palabras, sin historia (ej. `"Suelo plano"`, `"Seated · Con flechas"`).
5. **Validar**: `python -X utf8 .claude/skills/alta-monedas/validate_items.py` hasta que no haya ERRORES; explicar cada ADVERTENCIA que quede.
6. **Devolver** al orquestador: tabla índice · título · estado · precio · tirada (con fuente) · solo web; archivos tocados; dudas o defectos vistos para preguntarle al usuario. No borrar el zip todavía (lo hace el ejecutor después del commit).

## Modificación (abm)

- Precio, descripción, fotos, variante, tirada: editar la entrada existente en su índice. Fotos nuevas con numeración nueva; no pisar archivos.
- Si cambian precio, descripción o fotos de una moneda publicada en ML, anotarlo en el reporte: el ejecutor corre `ml_sync update <idx> --fields ...`.
- Cambiar el `title` de algo publicado en ML solo si la publicación no tuvo ventas (avisar).

## Checklist del reviewer

1. `git status` + `git diff --stat`: solo se tocaron `items.json`, `images/` (archivos nuevos, ninguno modificado ni borrado) y `tools/etiquetas/desc_corta.json`. Cualquier otra cosa → observación.
2. `python -X utf8 .claude/skills/alta-monedas/validate_items.py` → 0 ERRORES. Cada ADVERTENCIA: ¿está justificada en el reporte del abm?
3. Mirar las fotos nuevas (Read sobre la imagen): ¿coinciden con la moneda, el año y la ceca de la entrada? ¿anverso/reverso de la misma pieza?
4. Tiradas: ¿la fuente es la de la tabla según el país? ¿la cifra es para ese año/ceca/acuñación exactos (no la de otra ceca o la de proof)?
5. Descripciones: correctas históricamente, sin defectos no autorizados, sin datos de `janson/` copiados textualmente, `_en` equivalente al castellano.
6. Precio: ¿lo dio el usuario? Si el reporte del abm no lo dice, observación.
7. `desc_corta.json`: presente para cada alta disponible, 1–3 palabras.
8. Veredicto: **APROBADO** o **OBSERVACIONES** (lista numerada: índice, campo, problema, corrección sugerida). No editar nada.
