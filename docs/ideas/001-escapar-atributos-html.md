# 001 · Escapar texto de items.json en atributos HTML (bug: título cortado en WhatsApp y alt)

- **Estado:** hecha (17-12-2026)
- **Fecha:** 15-12-2026
- **Esfuerzo:** S

## Problema
`item.js` y `script.js` arman el HTML con template strings e interpolan el título (y el país) dentro de atributos entre comillas dobles sin escapar. Con títulos como `1 Dollar "Morgan" 1887-S` (63 monedas disponibles tienen comillas en el título) el atributo se corta en la primera `"`:

- **WhatsApp (ficha):** `data-title="${getItemTitle(item)}"` queda como `data-title="1 Dollar "`, así que `this.dataset.title` vale `1 Dollar ` y el mensaje que arma `waMessage()` sale con el título incompleto. El vendedor no sabe por qué moneda le escriben. **Esto le pega directo a las ventas.**
- **alt de imágenes:** la imagen principal y las miniaturas de la ficha, y las tarjetas de la home y la grilla de catálogos quedan con `alt="1 Dollar "` (y el resto del título queda como atributos basura en el `<img>`). Afecta accesibilidad y SEO de imágenes.

El texto visible (`<h1 class="item-title">`, `.card-title`) no se rompe: las comillas son válidas en un nodo de texto.

## Interpolaciones afectadas (relevamiento)
| Archivo | Línea aprox. | Atributo | Valor |
|---|---|---|---|
| `item.js` | 124 | `alt` de miniaturas | `${getItemTitle(item)} ${i + 1}` |
| `item.js` | 158 | `alt` de `#gallery-img` | `${getItemTitle(item)}` |
| `item.js` | 184 | `data-title` de `#wa-btn` | `${getItemTitle(item)}` |
| `item.js` | 185 | `data-country` de `#wa-btn` | `${item.country}` (hoy sin comillas, pero mismo patrón) |
| `script.js` | 399 | `alt` de `.carousel-img` (tarjeta home) | `${getItemTitle(item)}` |
| `script.js` | 579 | `alt` de `.carousel-img` (segunda grilla de tarjetas) | `${getItemTitle(item)}` |

Los `src` vienen de `images` (rutas controladas, sin comillas) y los `data-gi`/`data-index`/`aria-label` son números o literales: quedan fuera de alcance. `document.title` (item.js:19) usa la API del DOM y no está afectado.

## Opciones consideradas
1. **Helper `escAttr()` en `i18n.js` y aplicarlo en cada atributo interpolado.** Reemplaza `& " ' < >` por entidades. `i18n.js` se carga primero en ambas páginas, así que queda disponible para `script.js` e `item.js`. Pros: un único punto, cambio mínimo y mecánico, cubre todos los casos de la tabla y futuros. Contras: hay que acordarse de usarlo en interpolaciones nuevas.
2. **Setear los atributos por DOM después del `innerHTML`** (`img.alt = …`, `btn.dataset.title = …`). Pros: imposible de romper. Contras: más líneas repartidas, separa el markup de sus valores, hay que buscar cada nodo.
3. **Solo arreglar WhatsApp leyendo el título del objeto `item` en el closure** en vez de `dataset`. Pros: una línea. Contras: deja los `alt` rotos; no resuelve el patrón.

**Elegida:** 1. Es la que arregla todo el patrón con el menor cambio y sin tocar la estructura del render. Como refuerzo opcional, el click de WhatsApp puede además leer `getItemTitle(item)` / `item.country` del closure (opción 3) en lugar de `dataset`, para que el mensaje no dependa del markup.

## Propuesta
- En `i18n.js`, junto a los demás helpers globales:
  ```js
  function escAttr(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/'/g, "&#39;")
      .replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }
  ```
- Usar `escAttr(...)` en las 6 interpolaciones de la tabla, p. ej. `alt="${escAttr(getItemTitle(item))}"`, `alt="${escAttr(`${getItemTitle(item)} ${i + 1}`)}"`, `data-title="${escAttr(getItemTitle(item))}"`, `data-country="${escAttr(item.country || "")}"`.
- `dataset.title` / `img.alt` devuelven el texto ya desescapado por el navegador, así que `waMessage()` recibe el título original con sus comillas. No hay que tocar `waMessage()`.
- No hay cambios visuales ni de estilos.
- **Cache busting:** bump de `?v=` (p. ej. `20261215`) en `index.html`, `item.html` y `devoluciones.html` para todos los CSS/JS, mismo valor en los tres. `worker.js` no cambia (ya escapa con su propio `esc()`).

## Archivos afectados
- `i18n.js` — nuevo helper `escAttr()`.
- `item.js` — escapar `alt` (miniaturas y principal), `data-title`, `data-country`.
- `script.js` — escapar `alt` de las dos plantillas de tarjeta.
- `index.html`, `item.html`, `devoluciones.html` — bump de `?v=`.

## Criterios de aceptación
Usar una moneda **disponible** (no vendida) con comillas en el título, p. ej. buscar "Buffalo" o "Morgan" en la home y elegir una sin sello de vendida.

- [ ] Ficha (ES): al hacer click en el botón de WhatsApp, la URL de `wa.me` abierta contiene el título completo con las comillas (decodificado: `Hola! Me interesa este artículo:` seguido de p. ej. `5 Cents "Buffalo" 1914`), no `… 5 Cents ` cortado. Alternativa sin abrir WhatsApp: en consola, `document.getElementById("wa-btn").dataset.title` devuelve el título completo idéntico al `<h1 class="item-title">`.
- [ ] Ficha (EN): cambiar idioma a EN; el botón se re-renderiza y `dataset.title` sigue siendo el título completo; el mensaje sale con el texto en inglés y el título completo.
- [ ] Ficha: `document.getElementById("gallery-img").alt` es el título completo; cada `.gallery-thumbs img` tiene alt `<título completo> N`.
- [ ] Ficha: `#wa-btn` no tiene atributos extra (p. ej. `morgan"` o `1914"`); `document.getElementById("wa-btn").getAttributeNames()` solo lista los atributos esperados (`class`, `id`, `data-title`, `data-country`).
- [ ] Home: el `alt` de la imagen de la tarjeta de esa moneda es el título completo (`[...document.querySelectorAll(".carousel-img")].filter(i => i.alt.includes('"')).length` es > 0 y ningún `alt` termina en espacio por corte, p. ej. ninguno es exactamente `1 Dollar ` o `5 Cents `).
- [ ] Home: la grilla de catálogos/álbumes (segunda plantilla de tarjeta) sigue mostrando imágenes y títulos bien.
- [ ] Títulos sin comillas (p. ej. una moneda argentina) siguen funcionando igual: WhatsApp y alt correctos.
- [ ] Visualmente no cambia nada: `<h1>` y `.card-title` muestran las comillas tal cual (no `&quot;` literal).
- [ ] Sin errores en la consola en home ni en ficha, en ES y EN.
- [ ] `index.html`, `item.html` y `devoluciones.html` cargan CSS/JS con el mismo `?v=` nuevo (ver Network: `i18n.js?v=…`, `script.js?v=…`, `item.js?v=…`).

## Preguntas abiertas
- El texto visible (`<h1>`, `.card-title`, descripción, specs) también se interpola sin escapar en `innerHTML`. Hoy no se rompe porque los datos son propios y no traen `<` ni `&`, pero si alguna vez un título o descripción lleva `&` o `<` se vería mal. ¿Lo sumamos como escape de texto (`escHtml`) en una tarea aparte? No es parte de este bug.
