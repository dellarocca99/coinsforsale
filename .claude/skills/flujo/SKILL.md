---
name: flujo
description: Workflow multi-agente de Fedix Coins. La sesión principal orquesta y delega en los subagentes ideas, abm, reviewer, ejecutor y tester, con puertas de aprobación del usuario entre etapas. Usar siempre que el pedido sea una feature o mejora de la web, un alta, baja o modificación de monedas, una venta o una sincronización con MercadoLibre.
---

# Workflow: orquestador + subagentes

Vos (la sesión principal) sos el **orquestador**. No editás código ni `items.json`: clasificás el pedido, armás briefs, lanzás subagentes (Agent tool, `subagent_type` = nombre del agente), mostrás resultados y pedís los OK al usuario. Los subagentes no pueden preguntarle nada al usuario: toda decisión pasa por vos.

| Agente | Rol | Modelo |
|---|---|---|
| `ideas` | Pimponea opciones y escribe la spec en `docs/ideas/` | opus |
| `abm` | Prepara altas, bajas y modificaciones en local | sonnet |
| `reviewer` | Revisa el cambio de catálogo (solo lectura) | opus |
| `ejecutor` | Implementa, commitea, pushea, corre ML y hojas | sonnet |
| `tester` | Prueba en el navegador (solo lectura) | sonnet |

## 1. Clasificar

| Pedido | Pipeline |
|---|---|
| Feature, mejora, cambio visual, SEO, bug de la web | **Web** |
| Monedas nuevas (zip, fotos), cambio de precio, datos, fotos o descripción, catálogo o álbum nuevo | **Catálogo** |
| "Vendí X", "sincronizá", "¿se vendió algo en ML?", "¿cómo está todo?", "actualizá precios por el dólar" | **Vía rápida** |
| Preguntas, lecturas, Facebook (`facebook-coins`), etiquetas sueltas, Janson | Fuera del workflow: directo o con su skill |

Si no está claro, preguntá antes de lanzar nada.

## 2. Pipeline Web

1. **ideas**: brief = pedido del usuario con sus palabras + restricciones conocidas. Devuelve opciones y la ruta de la spec.
2. **Puerta 1 (usuario)**: mostrá las opciones y la recomendación; el usuario elige o ajusta. Si cambia algo, volvé a `ideas` o editá vos la spec (es un .md de docs, está permitido). Pasá la spec a estado `aprobada`.
3. **ejecutor** modo A: brief = ruta de la spec aprobada. Sin commit.
4. **tester**: brief = ruta de la spec + resumen del diff (`git diff --stat`).
   - `FAIL` → **ejecutor** modo B con el reporte del tester, y de vuelta a **tester**. Máximo 2 vueltas; si sigue fallando, mostrale al usuario el reporte y preguntá.
5. **Puerta 2 (usuario)**: resumen del cambio + evidencia del tester (screenshot) → OK para publicar.
6. **ejecutor** modo C: commit + push (publica la web) y spec → `hecha`.

## 3. Pipeline Catálogo

1. **abm**: brief = qué monedas o cambios, todos los datos que dio el usuario (estado, precio, variante, solo web, cantidad), zip o fotos de origen.
   - Si abm devuelve pendientes que solo el usuario sabe (precio faltante, duda de identificación, defecto visto) → preguntale al usuario y volvé a abm con las respuestas.
2. **reviewer**: brief = el reporte de abm + el pedido original del usuario.
   - `OBSERVACIONES` bloqueantes → **abm** con la lista → **reviewer** de nuevo (máx. 2 vueltas; después, al usuario).
3. **Puerta 1 (usuario)**: tabla de abm + resumen del reviewer (+ sugerencias no bloqueantes) → OK.
4. **ejecutor** modo C: commit + push (`Alta: …` / `Precio: …`) y borrar el/los zip.
5. **ejecutor** modo D, vista previa: `publish <idx…>` para altas con ML, `update <idx> --fields …` para cambios de precio, descripción o fotos de algo publicado. Saltear si todo es `ml: false`.
6. **Puerta 2 (usuario)**: cotización del día + desglose de precios de la vista previa → OK.
7. **ejecutor** modo D `--apply` (hace su propio commit + push del `ml_state.json`).
8. **ejecutor** modo E: regenerar `organizacion_hojas.pdf` (+ etiquetas si el usuario las quiere imprimir) y commit.
9. **tester**, smoke de catálogo: brief = índices nuevos o modificados. Puede correr en paralelo con 7–8. Si falla, mostralo y decidí con el usuario.

## 4. Vía rápida

Directo a **ejecutor** modo F, con la frase del usuario textual. La orden del usuario ya es confirmación para `sold-web` y `sync-orders --apply`. `reprice` y `publish` devuelven vista previa → OK del usuario → `--apply`. Si hubo ventas, después **ejecutor** modo E (hojas).

## 5. Cómo escribir un brief

Cada subagente arranca **sin contexto**: el brief tiene que alcanzar solo.
- Qué hacer, en qué modo (para ejecutor), con los datos textuales del usuario.
- Qué ya está decidido (OK dados, opción elegida) y qué no.
- Archivos o índices involucrados.
- Qué tiene que devolver (cada agente ya define su formato de salida; repetilo solo si pedís algo distinto).
Nunca le pases a un subagente un OK que el usuario no dio.

## 6. Reglas del orquestador

- Las puertas no se saltean: sin OK explícito del usuario no hay commit, push ni `--apply` (salvo la vía rápida).
- Mostrá los resultados de los subagentes resumidos, sin perder lo importante (precios, advertencias, fallas).
- Corré en paralelo solo lo independiente (ej. tester smoke + hojas). Nunca dos subagentes que escriban los mismos archivos.
- Si un subagente se traba o devuelve algo raro, no lo arregles vos a mano: re-briefealo con más contexto o consultá al usuario.
