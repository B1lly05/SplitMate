---
type: Sprint
title: Sprint 2
description: Objetivo, funcionalidades construidas desde el hito 4, pendientes, comprobaciones por verificar y retrospectiva.
timestamp: 2026-12-12
---

# Sprint 2

**Objetivo (según la persona autora):** dar vida a la aplicación. El Sprint 1 construyó la base para iniciar sesión (usuarios, sesión, roles, capas, base de datos y despliegue). El Sprint 2 va desde el hito 4 hasta una aplicación funcional y completa: repartir gastos entre amigos.

Por verificar: el texto literal de la especificación del Sprint 2, que no estaba disponible al escribir este documento. Los requisitos de abajo los ha fijado la persona autora para SplitMate.

**Estado:** cerrado; el trabajo posterior está en [sprint-3.md](sprint-3.md). Referencia: `main` en el commit `9b45608` (2026-11-30). El sprint arranca después de la etiqueta `hito-4` (commit `d619976`, 2026-11-16) y todavía no tiene etiquetas propias: `git tag` solo muestra `hito-1` a `hito-4`.

## Requisitos

La lista de requisitos del sprint, con los pasos para probar cada uno y su evidencia, está en [requisitos.md](requisitos.md#sprint-2--reparto-de-gastos). Resumen:

| ID | Requisito | Estado | PR |
|---|---|---|---|
| RF-11 | Grupos de gasto compartido; solo los miembros acceden | hecho | #21 |
| RF-12 | Añadir miembros por email | hecho | #21 |
| RF-13 | Registrar y borrar gastos | hecho | #21 |
| RF-14 | Saldos y propuesta de pagos mínima | hecho | #21 |
| RF-15 | Registrar pagos entre miembros | hecho | #21 (en el Sprint 3, el PR #29 limita el importe a lo que se debe) |
| RF-16 | Partes por persona en cada gasto | hecho | #22 |
| RF-17 | Línea de actividad del grupo | hecho | #22 |
| RF-18 | Recordatorio por correo a quien debe dinero | hecho | #22 |
| RF-19 | Invitar por correo a quien no tiene cuenta | hecho | #22 |
| RF-20 | Inicio de sesión con Google, sobre un contrato común OAuth | hecho | commit `9b45608` |
| RNF-09 | Reglas del reparto en la capa de lógica | hecho | #21 |
| RNF-10 | Importes exactos en céntimos enteros | hecho | #21 |
| MJ-01 | Interfaz rediseñada | hecho | #33 |

## Cifras

Obtenidas con comandos sobre `main` en `9b45608`:

- 8 commits sin contar merges desde `hito-4` (`git rev-list --count --no-merges hito-4..origin/main`).
- 5 pull requests integrados con commit de merge desde `hito-4` (#21, #22, #31, #32 y #33). El commit `9b45608` no tiene commit de merge (Por verificar: pestaña Pull requests).
- 465 pruebas en 24 archivos, todas en verde (`pytest`, 2026-11-30).
- 21 rutas definidas en la API y 15 variables de entorno en `.env.example` (ver [arquitectura.md](arquitectura.md)).

## Qué falta

Limitaciones que el [README](../README.md) reconoce en su sección Limitaciones conocidas y que tocan a la funcionalidad:

- Los gastos no se pueden editar (solo borrar y volver a crear).
- El reparto es siempre por partes enteras.
- No hay un límite global de correos por usuario (invitaciones y recordatorios).
- Una cuenta eliminada sigue figurando en los grupos donde estaba, para que los saldos cuadren.
- Para añadir a alguien a un grupo basta su email, así que cualquier usuario con sesión puede comprobar si un correo está registrado.

Candidatos que ya figuraban en el Sprint 1 y siguen sin hacerse: límite de intentos de inicio de sesión, token anti-CSRF (hoy se apoya en `SameSite=Lax`), renovación de la sesión (hoy dura 8 horas fijas) y dominio propio autenticado para el correo. El contrato en la lógica para los proveedores de OAuth, que era otro candidato, está hecho (RF-20).

Con los requisitos de la tabla la aplicación cumple el objetivo del sprint. Los candidatos anteriores quedan como trabajo futuro; lo que sí falta para cerrar el sprint son las comprobaciones en producción de la tabla siguiente.

## Comprobaciones pendientes (Por verificar)

| Qué comprobar | Requisito | Dónde mirar |
|---|---|---|
| Que `CONFIRMAR_AUTOMATICAMENTE` no esté activada y que los correos (confirmación, invitación y recordatorio) lleguen en producción | RF-02, RF-18, RF-19 | Variables del servicio de Cloud Run y prueba en la URL pública. |
| Que el inicio de sesión con GitHub y con Google funcione de principio a fin en producción | RF-04, RF-20 | El 2026-12-02 los dos botones llevan a la pantalla de inicio de sesión de cada proveedor; falta entrar con una cuenta. En Google Cloud, la pantalla de consentimiento en modo de prueba solo admite usuarios de prueba. |
| Que el administrador inicial exista en la base de producción | RF-10 | Inicio de sesión como administrador en la URL pública. |
| Que los datos (usuarios y grupos) persistan al desplegar una revisión nueva | RNF-01 | Registrar un usuario, forzar un despliegue e iniciar sesión otra vez. |
| Que la URL pública responda | RNF-05 | Abrir la URL del README. |
| Resultado de las ejecuciones del CI, también entre el 2026-11-17 y el 2026-11-30 | PRO-02 | Pestaña Actions de GitHub. |
| Que cada PR pasó el CI antes de integrarse, cómo se integró `9b45608`, y origen de los commits iniciales (los PR #26 y #29 se integraron el 2026-12-07) | PRO-01 | Pestaña Pull requests de GitHub. |
| Activador de Cloud Build sobre `main` y último despliegue | PRO-03 | Consola de Google Cloud. |
| Fecha límite de cada sprint y texto literal de su especificación | Sprint | Tablero y PDF de cada especificación. |

## Retrospectiva

### Hechos

Ver [Cifras](#cifras). Los requisitos RF-11 a RF-20, RNF-09, RNF-10 y MJ-01 están hechos; lo que falta está en [Qué falta](#qué-falta).

### Qué funcionó

- La arquitectura por capas del Sprint 1: añadir grupos, saldos, invitaciones y un segundo proveedor de OAuth no obligó a reescribir lo anterior, y las pruebas de arquitectura siguen en verde.
- Las pruebas como red de seguridad: las de datos aleatorios protegen el reparto del dinero, y las del OAuth destaparon un error 500 que ya existía.
- Poner límites desde el principio (invitaciones, miembros, recordatorios), para que una función útil no se convierta en un problema.

### Qué cambiarías

- La planificación: como en el Sprint 1, el trabajo se concentró al final. Repartirlo y etiquetar hitos también en este sprint (el trabajo posterior a `hito-4` no tiene etiquetas propias) haría el avance más fácil de seguir.
- Hacer las pruebas independientes del reloj desde el principio, para no repetir la incidencia de las nueve pruebas que fallaban por la fecha.
- Comprobar en producción cada funcionalidad nueva (correos, OAuth, persistencia) en lugar de confiar solo en las pruebas con dobles.
