# 002 · Aviso de la app MonedAR en la home y en las monedas argentinas

- **Estado:** hecha
- **Fecha:** 29-12-2026
- **Esfuerzo:** S

## Problema
MonedAR (app propia para coleccionar monedas argentinas) no se menciona en la web, y quien mira monedas argentinas acá es justo su público. Hay que mostrarla con el estilo del sitio, sin estorbar la compra, y sólo donde tiene sentido: la home y las fichas de monedas argentinas.

## Opciones consideradas

**Home**
1. **Bloque al pie del catálogo**, después de la paginación y antes del footer. Pros: no mueve ninguna moneda y no corta la compra. Contras: lo ve sólo quien llega al final de la página.
2. **Tarjeta dentro de la grilla.** Pros: más visible. Contras: parece una moneda en venta, descuadra las 24 por página y ocupa un lugar de venta.
3. **Franja entre los filtros y la grilla.** Pros: la más visible. Contras: empuja las monedas hacia abajo, sobre todo en el celular.

**Ficha**
1. **Debajo del botón de WhatsApp**, en la columna de datos, separado por una línea fina. Pros: se lee después de la acción de venta; en el celular queda último. Contras: en pantallas bajas hay que bajar para verlo.
2. **Debajo de las fotos**, en la columna izquierda. Pros: aprovecha el hueco que queda en escritorio. Contras: en el celular cae entre las fotos y el precio, y aleja el botón de WhatsApp.

**Elegida:** ficha 1 y, en la home, una franja de ancho completo **entre las monedas** (variante de la 2 y la 3 que no ocupa el lugar de ninguna moneda). El usuario la eligió el 29-12-2026 viendo la maqueta ("me gusta la B"), con la condición de usar las insignias nativas de App Store y Google Play.

## Propuesta
**Revisión 2 (29-12-2026).** La primera versión (dorada, sin caja, links de texto) se mostró al usuario y la devolvió: "demasiado orgánico, no resalta nada ni llama la atención, parece parte de la página. Hacelo un poco más llamativo".

Un solo componente para los dos lugares: tarjeta con los colores de MonedAR (azul y celeste, los únicos del sitio), ícono original de la app, título grande en Cormorant, las insignias oficiales de App Store y Google Play y un teléfono con la captura del álbum, donde se ve el hueco de 1898. Mantiene las fuentes, los radios y los espacios del sitio. Sin popups, elementos fijos ni animaciones. Probado como maqueta a 1280 y 375 px.

### Textos
| Clave | ES | EN |
|---|---|---|
| `monedar_kicker` | Nuestra app | Our app |
| `monedar_title` | ¿Qué años te faltan? | Which years are you missing? |
| `monedar_text` | Marcá las monedas argentinas que tenés, de 1881 a hoy, y mirá al instante cuáles te faltan de cada serie. | Mark the Argentine coins you own, from 1881 to today, and see at a glance which ones each series is missing. App in Spanish. |
| `monedar_free` | Descarga gratuita | Free download |
| `monedar_alt_ios` | Descárgalo en el App Store | Download on the App Store |
| `monedar_alt_play` | Descargar en Google Play | Get it on Google Play |

"MonedAR" no se traduce. Los `alt` repiten el texto de cada insignia oficial.

### Cuándo aparece
| Lugar | Regla |
|---|---|
| Home, Monedas | En la página 1, si el resultado filtrado completo incluye al menos una moneda con `country === "Argentina"`. Cubre filtro de país y búsqueda. Con "Sin resultados" no aparece. |
| Home, Álbumes y Nosotros | No aparece (el bloque vive dentro de `#section-coins`). |
| Ficha, moneda argentina disponible | Sí, debajo de WhatsApp. |
| Ficha, moneda argentina vendida | Sí, debajo del aviso de vendida: ahí no compite con ninguna venta. |
| Ficha, libro argentino (`book: true`) | No: no es una moneda, y una app gratuita al lado compite con el catálogo en venta. |
| Ficha, otros países | No. |

Las monedas argentinas anteriores a 1881 (hoy, índices 38 y 56) también lo muestran: el aviso habla de la colección, no de esa pieza, y el texto ya aclara el rango.

### Imágenes
- `images/monedar.svg`: copia sin cambios de `C:/dev/monedas-ar/apps/mobile/assets/brand/icon.svg`.
- `images/monedar-app.webp`: `C:/dev/monedas-ar/sitio/img/captura-1-album.webp` (520 × 1100, unos 50 KB), con `loading="lazy"`.

- `images/appstore-{es,en}.svg` e `images/googleplay-{es,en}.png`: insignias oficiales, bajadas de Apple (toolbox.marketingtools.apple.com) y Google (play.google.com/intl/en_us/badges). A la de Google sólo se le recortó el borde transparente. No cambiarles color, forma ni proporción.

### Ubicación en la home
Franja de ancho completo después de la octava moneda, sólo en la página 1. No ocupa el lugar de ninguna moneda. Si hay menos de ocho, va al final.

### HTML orientativo
En `i18n.js`, junto a los otros helpers globales (lo cargan las dos páginas, así los links quedan en un solo lugar):

```js
window.monedarHtml = () => `
  <div class="monedar-body">
    <p class="monedar-brand"><img src="images/monedar.svg" width="36" height="36" alt=""><span>MonedAR</span><small>${window.t("monedar_kicker")}</small></p>
    <p class="monedar-title">${window.t("monedar_title")}</p>
    <p class="monedar-text">${window.t("monedar_text")}</p>
    <p class="monedar-links">
      <a class="monedar-badge" href="https://apps.apple.com/ar/app/monedar-monedas-argentinas/id6845100047" target="_blank" rel="noopener"><img src="images/appstore-${window.getLang()}.svg" width="120" height="40" alt="${window.t("monedar_alt_ios")}"></a>
      <a class="monedar-badge" href="https://play.google.com/store/apps/details?id=com.monedar.app" target="_blank" rel="noopener"><img src="images/googleplay-${window.getLang()}.png" width="134" height="40" alt="${window.t("monedar_alt_play")}"></a>
      <span class="monedar-free">${window.t("monedar_free")}</span>
    </p>
  </div>
  <div class="monedar-phone" aria-hidden="true"><img src="images/monedar-app.webp" width="520" height="1100" alt="" loading="lazy"></div>`;
```

- **`script.js`**, en `renderItems(items)`, después del `pageItems.forEach(...)`:

```js
  // Aviso de MonedAR: franja después de la octava moneda, sólo en la página 1
  // y sólo si el resultado incluye monedas argentinas.
  if (currentPage === 1 && items.some(i => i.country === "Argentina")) {
    const promo = document.createElement("aside");
    promo.className = "monedar monedar-grid";
    promo.setAttribute("aria-label", "MonedAR");
    promo.innerHTML = monedarHtml();
    grid.insertBefore(promo, grid.children[8] || null);
  }
```

  `renderItems` corre en cada filtro y cambio de idioma, así que no hace falta otro listener.
- **`item.js`**, en la plantilla de `renderItem`, último hijo de `.item-info`: `${item.country === "Argentina" && !item.book ? `<aside class="monedar monedar-item" aria-label="MonedAR">${monedarHtml()}</aside>` : ""}`. Se rearma solo al cambiar de idioma.
- **Tiene que ser `<aside>`, no `<div>`:** `.item-row:last-of-type` saca la línea de la última fila de datos, y otro `<div>` hermano haría reaparecer esa línea.

### CSS orientativo
Antes del bloque `Responsive` de `styles.css`:

```css
/* ── MonedAR ─ aviso de la app (colores propios de la app) ─ */
.monedar {
  --m-navy:    #0e2a47;
  --m-celeste: #6cace4;
  container-type: inline-size;
  position: relative;
  overflow: hidden;
  display: block;
  background: linear-gradient(105deg, #0b1b2b 0%, var(--m-navy) 60%, #1b4a78 100%);
  border: 1px solid rgba(108, 172, 228, 0.38);
  border-radius: var(--radius);
}
#grid { grid-auto-flow: dense; } /* que la franja no deje huecos en la fila anterior */
.monedar-grid { grid-column: 1 / -1; }
.monedar-item { margin-top: var(--s-6); }

.monedar-body { position: relative; z-index: 1; padding: var(--s-5); padding-right: 194px; }
.monedar-brand {
  display: flex; align-items: center; gap: var(--s-3);
  font-weight: 500; font-size: var(--fs-md); color: #fff;
}
.monedar-brand img { width: 36px; height: 36px; border-radius: 9px; }
.monedar-brand small {
  font-size: var(--fs-2xs); font-weight: 400; letter-spacing: var(--tr-wide);
  text-transform: uppercase; color: var(--m-celeste);
}
.monedar-title {
  font-family: var(--font-serif); font-size: 2rem; font-weight: 500;
  line-height: var(--lh-tight); color: #fff; margin-top: var(--s-3);
}
.monedar-text { font-size: var(--fs-base); color: #c9d8e6; margin-top: var(--s-2); max-width: 52ch; }
.monedar-links { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-top: var(--s-4); }
/* Insignias oficiales de las tiendas: no cambiarles color, forma ni proporción */
.monedar-badge     { display: block; height: 40px; border-radius: 6px; }
.monedar-badge img { display: block; height: 40px; width: auto; }
.monedar-badge:focus-visible { outline: 2px solid #fff; outline-offset: 2px; }
.monedar-free { font-size: var(--fs-xs); color: #c9d8e6; margin-left: var(--s-1); }

/* Teléfono apoyado en el borde inferior: se ven los años y el hueco de 1898 */
.monedar-phone {
  position: absolute; bottom: -18px; right: 16px; width: 164px;
  overflow: hidden; border: 5px solid #05090e; border-radius: 20px; transform: rotate(5deg);
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.2), 0 0 40px rgba(0, 0, 0, 0.5);
}
.monedar-phone img { display: block; width: 100%; height: auto; }

/* Ancho completo (home en compu) */
@container (min-width: 700px) {
  .monedar-body  { padding: var(--s-6) 340px var(--s-6) var(--s-6); }
  .monedar-title { font-size: 2.6rem; }
  .monedar-phone { width: 260px; right: 48px; }
}
/* Celular */
@container (max-width: 400px) {
  .monedar-body  { padding: var(--s-4) 158px var(--s-4) var(--s-4); }
  .monedar-brand small { display: none; }
  .monedar-title { font-size: 1.75rem; }
  .monedar-text  { font-size: var(--fs-sm); }
  .monedar-links { margin-right: -142px; }
  .monedar-phone { width: 124px; right: 14px; bottom: 94px; }
}
```

### Móvil (375 px)
Texto a la izquierda y teléfono a la derecha, con las dos insignias debajo. Se oculta "Nuestra app" por espacio. Unos 300 px de alto.

## Archivos afectados
- `images/`: `monedar.svg`, `monedar-app.webp`, `appstore-es.svg`, `appstore-en.svg`, `googleplay-es.png`, `googleplay-en.png` — nuevos.
- `i18n.js` — seis claves en ES y EN, y `monedarHtml()`.
- `script.js` — insertar la franja en `renderItems`.
- `item.js` — `<aside>` al final de `.item-info`.
- `styles.css` — bloque `.monedar`.
- `index.html`, `item.html`, `devoluciones.html` — mismo `?v=` nuevo (p. ej. `20261229`) en todos los CSS/JS.

No cambian `worker.js` ni `items.json`.

## Criterios de aceptación

**Home**
- [ ] Sin filtros, el aviso está una sola vez, como franja después de la octava moneda, y la primera fila de monedas queda a la misma altura que en producción.
- [ ] No deja huecos en la grilla con 2, 3 o 4 columnas, y no aparece en la página 2.
- [ ] País "Argentina": aparece. País "USA" o "Uruguay": no aparece ni deja hueco. "Todos los países": vuelve.
- [ ] Buscar "morgan": no aparece. Buscar "zzzz" (sin resultados): no aparece.
- [ ] Con filtro "USA", entrar a una moneda y volver: sigue oculto.
- [ ] En Álbumes y Catálogos y en Nosotros no aparece.
- [ ] El contador y la cantidad de tarjetas por página no cambian.

**Ficha**
- [ ] `item.html?index=48` (Argentina, disponible): aparece debajo del botón de WhatsApp, y el botón conserva su lugar, tamaño y funcionamiento.
- [ ] `?index=48`: la última fila de datos ("Referencia") sigue sin línea inferior.
- [ ] `?index=4` (USA) y una de Uruguay: no hay ningún `.monedar` en el DOM.
- [ ] `?index=248` (catálogo argentino): no aparece.
- [ ] Vendida: en `?index=48`, ejecutar en consola `loadedItem.sold = true; renderItem(loadedItem)`. Aparece debajo del aviso de vendida, sin botón de WhatsApp.

**Ambas**
- [ ] ES → EN → ES en la home y en `?index=48`: los textos coinciden con la tabla, hay un solo aviso y en inglés dice "App in Spanish."
- [ ] Cambiar USD/ARS no lo duplica ni lo borra.
- [ ] Los links apuntan a las URL de esta spec, con `target="_blank"` y `rel="noopener"`, sin parámetros de seguimiento.
- [ ] A 375 px no agrega scroll horizontal, las dos insignias entran en un renglón y el teléfono no pisa el texto en ES ni en EN.
- [ ] Con teclado, los dos links reciben foco visible.
- [ ] Las insignias son las oficiales, miden 40 px de alto, no se deforman y cambian de idioma con ES/EN.
- [ ] No hay animaciones propias ni elementos fijos.
- [ ] Sin errores en la consola y sin 404 de `images/monedar.svg` ni de las demás imágenes nuevas.
- [ ] Las tres páginas cargan el mismo `?v=` nuevo.

## Preguntas abiertas
- Ninguna. "Nuestra app" se mostró al usuario en las dos maquetas, con la aclaración de que vincula MonedAR con Fedix Coins, y no pidió cambiarlo.
