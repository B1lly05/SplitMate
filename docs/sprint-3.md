---
type: Sprint
title: Sprint 3
description: Participación en los repositorios de otros equipos, aportaciones recibidas en SplitMate con la decisión de cada una, cifras y retrospectiva.
timestamp: 2026-12-12
---

# Sprint 3

**Objetivo:** del jueves 19 de noviembre al jueves 10 de diciembre de 2026 (guía de participación del Sprint 3). Aportar en los repositorios de otros equipos (issues, revisiones, cambios sugeridos y pull requests) y responder como autor a lo que llega a SplitMate, dejando las decisiones registradas en este bundle.

**Estado:** cerrado el 2026-12-10. Referencia: `main` en el commit `d7a89c8` (merge del PR #46, 2026-12-10).

## Aportaciones recibidas en SplitMate

### Pull requests

| PR | Autor | Qué cambia | Decisión |
|---|---|---|---|
| [#29](https://github.com/B1lly05/SplitMate/pull/29) | JoseJavierML | Un pago no puede superar lo que se debe (cierra #28). | Integrado el 2026-12-07, con un ajuste de estilo mío (`f5d91f1`). |
| [#26](https://github.com/B1lly05/SplitMate/pull/26) | Alexuss28 | `repartir` rechaza participantes vacíos o repetidos (cierra #25). | Integrado el 2026-12-07. Lo había aprobado AAGS21 el 2026-11-25. |
| [#41](https://github.com/B1lly05/SplitMate/pull/41) | chemaa14 | Los gastos nuevos solo admiten cuentas activas (cierra #35). | Integrado el 2026-12-09, cuatro días después de abrirse. |
| [#44](https://github.com/B1lly05/SplitMate/pull/44) | DanielPozM | El máximo de 50 grupos por persona también se respeta al añadirla a un grupo o al aceptar una invitación. | Integrado el 2026-12-10, día de cierre del sprint, al día siguiente de abrirse. |
| [#38](https://github.com/B1lly05/SplitMate/pull/38) | Isra393 | Gastos recurrentes semanales y mensuales (#37). | Cambios pedidos: junto con #41 falla con `NameError` aunque Git no marca conflicto, y seguiría generando gastos para cuentas eliminadas. Abierto. |
| [#45](https://github.com/B1lly05/SplitMate/pull/45) | AdrianMompo | Confirmar el borrado de un gasto con pagos posteriores (#42, D-23). | Cambios pedidos: quitar su rama de `ci.yml` y su versión de D-23, y probar las transacciones contra Atlas antes de integrarlo. Abierto. |

Antes de integrar, cada PR se probó en local sobre el `main` de ese momento y junto con los demás PR abiertos.

### Issues y Discussions

| Origen | Autor | Tema | Decisión |
|---|---|---|---|
| [#23](https://github.com/B1lly05/SplitMate/issues/23) | VelaElDios | Borrar un pago registrado por error | Aceptada con cambios ([D-26](decisiones.md)). Prioridad media. |
| [#24](https://github.com/B1lly05/SplitMate/issues/24) | chemaa14 | Exportar los gastos a CSV | Aceptada. Prioridad baja. |
| [#25](https://github.com/B1lly05/SplitMate/issues/25) | Alexuss28 | Validar participantes vacíos o repetidos | Resuelta con el PR #26. |
| [#27](https://github.com/B1lly05/SplitMate/issues/27) | Fernan196 | Filtrar o buscar gastos | Aceptada, con el filtro en el navegador. Prioridad baja. |
| [#28](https://github.com/B1lly05/SplitMate/issues/28) | JoseJavierML | Pago mayor que la deuda | Resuelta con el PR #29. |
| [#30](https://github.com/B1lly05/SplitMate/issues/30) | laura080504 | Validar el importe de un pago | Resuelta con el PR #29 y cerrada. |
| [#35](https://github.com/B1lly05/SplitMate/issues/35) | jesussotos | Gastos repartidos con cuentas eliminadas | Resuelta con el PR #41. |
| [#37](https://github.com/B1lly05/SplitMate/issues/37) | Isra393 | Gastos recurrentes | Aceptada; pendiente de los cambios del PR #38. Prioridad media. |
| [#39](https://github.com/B1lly05/SplitMate/issues/39) | sdiaz23uclm | No se puede salir de un grupo | Aceptada ([D-24](decisiones.md)). Prioridad media. |
| [#40](https://github.com/B1lly05/SplitMate/issues/40) | PATRIK-21-ops | Cuatro pagos cuando bastan tres | Aceptada ([D-22](decisiones.md)); RF-14 corregido. Prioridad alta. |
| [#42](https://github.com/B1lly05/SplitMate/issues/42) | laura080504 | Borrar un gasto ya pagado invierte la deuda | Aceptada con cambios ([D-23](decisiones.md)); implementación en el PR #45. Prioridad alta. |
| [Discussion #43](https://github.com/B1lly05/SplitMate/discussions/43) | 777alvertooo | ¿Solo quien crea el grupo puede invitar? | Restricción rechazada; a cambio, quien ya tiene cuenta también tendrá que aceptar la invitación ([D-25](decisiones.md)). |

El 2026-12-10 se crearon las etiquetas `prioridad: alta`, `prioridad: media` y `prioridad: baja`, y cada issue abierta lleva además `bug` o `enhancement`.

Por verificar: que las mejoras aceptadas estén como tareas en el [tablero de DoneTonic](https://app.donetonic.com/workspaces/1/projects/1/backlog).

## Participación en otros repositorios

Semana 2: del 26 de noviembre al 2 de diciembre. Semana 3: del 3 al 10 de diciembre.

| Semana | Repositorio | Aportación | Tipo | Resultado |
|---|---|---|---|---|
| 2 | AAGS21/mi-proyecto-sprint1 | [#10](https://github.com/AAGS21/mi-proyecto-sprint1/issues/10): `npm test` borra los usuarios de la base local | Bug | El PR #11 de AdrianMompo lo arregló; integrado y la issue cerrada. |
| 2 | Rizzzoos/procesos2627 | [#27](https://github.com/Rizzzoos/procesos2627/issues/27): el límite de intentos de login se salta con `X-Forwarded-For` | Bug | El autor lo reprodujo el 2026-12-09 y pidió el PR, que no se llegó a abrir. |
| 2 | martatoscaperez/Procesos_MartaTosca | [#31](https://github.com/martatoscaperez/Procesos_MartaTosca/issues/31): marca `Secure` de la cookie en producción | Mejora | La autora abrió el PR #33 con el cambio. |
| 2 | luisCebsoo/Procesos-2627 | [#22](https://github.com/luisCebsoo/Procesos-2627/issues/22): cualquiera puede ocupar un email con `POST /api/users` | Bug | Confirmado por el autor, que pidió el PR. |
| 3 | AAGS21/mi-proyecto-sprint1 | [PR #11](https://github.com/AAGS21/mi-proyecto-sprint1/pull/11) | Revisión | Aprobado tras reproducir el caso de la #10; integrado. |
| 3 | ElenaOrganeroMaroto/kombina | [PR #34](https://github.com/ElenaOrganeroMaroto/kombina/pull/34) | Revisión con cambio sugerido | El autor aplicó la sugerencia (`80a4f61`); la dueña cerró el PR sin integrarlo. |
| 3 | Rizzzoos/procesos2627 | [#33](https://github.com/Rizzzoos/procesos2627/issues/33): opciones de la cookie de sesión en un solo sitio | Mejora | Aceptada y cerrada con el PR #34. |
| 3 | luisCebsoo/Procesos-2627 | [PR #24](https://github.com/luisCebsoo/Procesos-2627/pull/24): `POST /api/users` solo para administradores | Pull request | Aprobado por VelaElDios; sin integrar al cierre. |
| 3 | Rizzzoos/procesos2627 | [PR #34](https://github.com/Rizzzoos/procesos2627/pull/34): `OPCIONES_COOKIE` y prueba de `Set-Cookie` | Pull request | Aprobado e integrado. |
| 3 | laura080504/Procesos2627 | [#46](https://github.com/laura080504/Procesos2627/issues/46): un profesor puede reservar dos tutorías a la misma hora | Bug | Arreglado por la autora y cerrada. |

Las tres aportaciones elegidas para el documento final son el PR #34 de Rizzzoos, la revisión del PR #34 de Kombina y la issue #10 de AAGS21.

## Cifras

Obtenidas sobre `main` en `d7a89c8`:

- 7 pull requests integrados desde `9b45608` (`git log --merges 9b45608..origin/main`): 4 de otras personas (#26, #29, #41 y #44) y 3 de documentación (#34, #36 y #46).
- Recibido durante el sprint: 6 pull requests de otras personas, 11 issues y 1 Discussion.
- 506 pruebas en 24 archivos, todas en verde (`pytest`, 2026-12-12). El 2026-11-30 eran 465.
- 5 decisiones nuevas (D-22 a D-26), registradas en el PR #46.

## Qué queda

- Los PR #38 y #45, abiertos con cambios pedidos.
- Las mejoras aceptadas del backlog: MJ-02 a MJ-09 en [requisitos.md](requisitos.md#sprint-3--aportaciones-recibidas).
- Las mejoras de arquitectura de [D-27](decisiones.md): telemetría y reintentos.

## Retrospectiva

Borrador a partir de lo que pasó en el sprint; la persona autora puede ajustarlo.

### Qué funcionó

- Probar cada PR recibido sobre el `main` actual y junto con los demás PR abiertos. Así apareció que #38 y #41 se rompían al juntarse aunque Git no marcara conflicto.
- Contestar cada aportación con una decisión y su motivo, y apuntarla en [decisiones.md](decisiones.md) en el mismo día.
- Las aportaciones de otras personas encontraron fallos que las pruebas propias no cubrían: pagos mayores que la deuda (#28), cuentas eliminadas en gastos nuevos (#35), pagos sugeridos no mínimos (#40) y deuda invertida al borrar un gasto (#42).

### Qué cambiarías

- Empezar antes: en la primera semana no hubo aportaciones y todo se concentró en las semanas 2 y 3.
- Responder según llegan las aportaciones: #23, #24 y #27 esperaron más de dos semanas una decisión.
- Escribir requisitos que prometan solo lo comprobado: RF-14 decía «el menor número de pagos» y el algoritmo no lo garantizaba.
