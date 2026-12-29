# 003 · Menú del footer cortado en el celular

- **Estado:** hecha
- **Fecha:** 29-12-2026
- **Esfuerzo:** S

## Problema
En la home, el menú del footer no entra en el celular: a 375 px va de -54 a 410 px, así que "Monedas" y "Devoluciones" quedan cortados. Hasta unos 600 px, además, "Álbumes y Catálogos" se parte en dos renglones. El usuario pidió arreglarlo ("Arreglá el menú").

## Propuesta
Hasta 640 px, permitir que el menú pase a un segundo renglón, centrado, y ocultar los puntos separadores (quedarían sueltos al final del renglón). A 375 px la home queda en dos renglones de dos links; las fichas y `devoluciones.html`, que tienen tres links, siguen en uno.

En `styles.css`, entre `@media (max-width: 800px)` y `@media (max-width: 480px)`:

```css
/* El menú del footer (4 links en la home) pasa a dos renglones */
@media (max-width: 640px) {
  .footer-nav  { flex-wrap: wrap; justify-content: center; gap: var(--s-2) var(--s-4); }
  .footer-sep  { display: none; }
  .footer-link { white-space: nowrap; }
}
```

## Archivos afectados
- `styles.css` — bloque nuevo.
- `index.html`, `item.html`, `devoluciones.html` — `?v=20261229b` en todos los CSS/JS (`20261229` ya se publicó hoy y Cloudflare lo tiene en caché).

## Criterios de aceptación
- [ ] Home a 320, 375 y 414 px, ES y EN: los cuatro links se ven enteros, cada uno en un solo renglón, centrados y sin puntos sueltos.
- [ ] Ficha y `devoluciones.html` a 360 y 375 px: los tres links en un renglón.
- [ ] A 768 y 1280 px el footer se ve igual que antes, con los puntos.
- [ ] Los links siguen funcionando.
- [ ] Las tres páginas cargan el mismo `?v=20261229b`.
