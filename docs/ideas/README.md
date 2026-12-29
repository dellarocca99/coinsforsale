# Ideas y specs de la web

Backlog de features y mejoras de fedixcoins.com.ar. Las escribe el subagente `ideas` (ver `.claude/skills/flujo/SKILL.md`) y las implementa el `ejecutor` una vez aprobadas.

## Archivos

`NNN-slug.md`, numeración correlativa de tres dígitos (`001-landing-usa.md`, `002-…`). No se renumeran ni se borran: una idea descartada queda con estado `descartada`.

## Estados

`propuesta` → `aprobada` → `hecha` (o `descartada`).

## Plantilla

```markdown
# NNN · Título corto

- **Estado:** propuesta
- **Fecha:** DD-MM-YYYY
- **Esfuerzo:** S | M | L

## Problema
Qué pasa hoy y por qué importa (ventas, SEO, UX, operación).

## Opciones consideradas
1. … (pros / contras)
2. …
**Elegida:** N, porque …

## Propuesta
Qué se cambia, cómo se ve, cómo se integra con el diseño actual.

## Archivos afectados
- `script.js` — …
- `styles.css` — … (recordar bump de `?v=`)

## Criterios de aceptación
- [ ] Verificable en el navegador, uno por línea.

## Preguntas abiertas
- …
```
