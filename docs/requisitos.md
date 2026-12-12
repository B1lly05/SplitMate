---
type: Requisitos
title: Requisitos de los Sprints 1 a 3
description: Cada requisito del Sprint 1 (especificación) y del Sprint 2 (reparto de gastos), los cambios del Sprint 3 y las mejoras aceptadas, con su estado, cómo probarlo y la evidencia que lo respalda.
timestamp: 2026-12-12
---

# Requisitos

- [Sprint 1](#sprint-1): base de la aplicación (usuarios, sesión, roles, capas, base de datos y despliegue).
- [Sprint 2](#sprint-2--reparto-de-gastos): reparto de gastos (RF-11 a RF-20, RNF-09 y RNF-10, y la mejora MJ-01), con los pasos para probar cada requisito en la URL pública.
- [Sprint 3](#sprint-3--aportaciones-recibidas): requisitos del Sprint 2 que cambian por las aportaciones integradas y mejoras aceptadas para el backlog (MJ-02 a MJ-09).

## Sprint 1

Estado comparado con lo que pide la especificación, sobre `main` en el commit `9b45608`. Las 465 pruebas de `tests/` (24 archivos) pasan en esa versión (`pytest`, 2026-11-30). No hay requisitos parciales ni pendientes. Lo que no se pudo comprobar desde el repositorio se marca `Por verificar` dentro de la evidencia y se recoge en [sprint-2.md](sprint-2.md).

Para la evidencia: PR y etiquetas están en [log.md](log.md); las rutas de la API, en [arquitectura.md](arquitectura.md).

### Arquitectura

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| ARQ-01 | Separación cliente-servidor y mismo origen | hecho | `back/main.py` monta `/front` y sirve `/`; `tests/test_front.py` (3 pruebas); PR #13. El cliente solo usa `front/com/clienteApi.js` para hablar con la API. |
| ARQ-02 | Capas del backend: API, lógica y datos | hecho | `back/api/`, `back/logica/`, `back/datos/` (más `back/externos/`); `tests/test_arquitectura.py` comprueba las fronteras (ver [arquitectura.md](arquitectura.md)). |
| ARQ-03 | Capas del frontend: presentación y comunicación | hecho | `front/gui/`, `front/controlador/`, `front/com/`; tres pruebas de `tests/test_arquitectura.py` comprueban que cada capa no invade a las otras. |

### Funcionales

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| RF-01 | Registro de usuario local | hecho | `POST /usuarios` (`back/api/usuarios.py`) llama a `ServicioUsuarios.registrar`; la cuenta queda pendiente y el rol enviado se ignora. Pruebas: `test_alta_crea_usuario_pendiente`, `test_alta_con_email_duplicado_falla` y `test_registrar_guarda_hash_y_no_la_contrasena` en `tests/test_usuarios.py`. PR #5 y PR #10. |
| RF-02 | Confirmación de cuenta por correo | hecho | `back/logica/confirmacion.py` genera el token (caduca a las 24 h, un solo uso, solo se guarda su hash); `back/externos/brevo.py` envía el correo; `POST /auth/confirmar` y `POST /auth/reenviar-confirmacion` en `back/api/confirmacion.py`. Pruebas con dobles del servicio de correo: `tests/test_confirmacion.py` (36), `tests/test_api_confirmacion.py` (10) y `tests/test_brevo.py` (11). PR #19. La cuenta pendiente no puede iniciar sesión: `test_login_con_cuenta_pendiente_devuelve_403` en `tests/test_api_auth.py`. Por verificar: que `CONFIRMAR_AUTOMATICAMENTE` no esté activada en las variables de Cloud Run (si lo estuviera, las cuentas se activarían sin correo y este requisito estaría pendiente en producción) y que el correo llegue en la URL pública. |
| RF-03 | Inicio de sesión local | hecho | `POST /auth/login` y `ServicioAuth.login` (`back/logica/auth.py`); mismo mensaje si falla el email o la contraseña. Pruebas en `tests/test_api_auth.py`: `test_login_correcto_devuelve_200_y_cookie_httponly`, `test_login_con_contrasena_incorrecta_devuelve_401`. PR #11. |
| RF-04 | Inicio de sesión con OAuth | hecho | Contrato `ProveedorOAuth` en `back/logica/oauth.py`, base común `back/externos/oauth2.py` y proveedores `back/externos/github.py` y `back/externos/google.py`. Un único flujo en `back/api/oauth.py` (`/auth/{proveedor}/login` y `/callback`, con `state` aleatorio en cookie de un solo uso y propia de cada proveedor); `ServicioUsuarios.acceso_externo` y `ServicioAuth.login_externo` en la lógica. Pruebas con dobles de GitHub y de Google: `tests/test_api_oauth.py` (32), `tests/test_github.py` (8), `tests/test_google.py` (15) y `tests/test_acceso_externo.py` (18). PR #18 (GitHub) y commit `9b45608` (contrato y Google). Por verificar: que las aplicaciones de OAuth de producción (GitHub y Google) funcionen en la URL pública. |
| RF-05 | Cierre de sesión | hecho | `POST /auth/logout` invalida la sesión en el servidor. Pruebas: `test_logout_cierra_la_sesion` y `test_un_token_robado_no_vale_tras_el_logout` en `tests/test_api_auth.py`. PR #11. |
| RF-06 | Mantenimiento de la sesión entre recargas | hecho | Cookie de sesión de 8 horas (`back/api/dependencias.py`); `GET /auth/sesion`, que el frontend consulta al cargar. Pruebas: `test_sesion_tras_login_devuelve_el_usuario` en `tests/test_api_auth.py` y la caducidad con reloj simulado en `tests/test_auth.py` (11). PR #11 y PR #13. |
| RF-07 | Listar usuarios (administrador) | hecho | `GET /usuarios`; `ServicioUsuarios.listar` exige rol de administrador. Pruebas en `tests/test_api_usuarios.py`: `test_listar_como_admin_devuelve_200`, `test_listar_como_usuario_normal_devuelve_403`. Panel en `front/gui/vista.js` (`mostrarUsuarios`). PR #6, #8 y #17. |
| RF-08 | Comprobar si un usuario está activo (administrador) | hecho | `GET /usuarios/{id_usuario}/activo`; `ServicioUsuarios.esta_activo`. Pruebas en `tests/test_api_usuarios.py`: `test_consultar_activo_como_admin`, `test_consultar_activo_como_usuario_normal_devuelve_403`. PR #6. |
| RF-09 | Eliminar usuario | hecho | `DELETE /usuarios/{id_usuario}`; `ServicioUsuarios.eliminar` (la cuenta pasa a estado eliminado; administrador a cualquiera, usuario normal solo la suya). Pruebas en `tests/test_api_usuarios.py`: `test_usuario_normal_no_puede_eliminar_a_otro`, `test_admin_puede_eliminar_a_otro_usuario`, `test_una_cuenta_eliminada_no_puede_volver_a_iniciar_sesion`. PR #7 y PR #17. |
| RF-10 | Creación del primer administrador | hecho | `ServicioUsuarios.crear_admin_inicial` se ejecuta al arrancar (`preparar` en `back/api/dependencias.py`) con `ADMIN_EMAIL` y `ADMIN_PASSWORD`; no modifica cuentas existentes. Pruebas: `tests/test_admin_inicial.py` (14), por ejemplo `test_crea_un_administrador_activo` y `test_un_usuario_registrado_normalmente_nunca_es_administrador`. PR #15. Por verificar: que el administrador exista en la base de producción. |

### No funcionales

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| RNF-01 | Persistencia en una base de datos real | hecho | `back/datos/mongo.py` (MongoDB, índice único para el email, TTL para sesiones y tokens); se usa si hay `MONGODB_URI` (`back/api/dependencias.py`). Pruebas con `mongomock`: `tests/test_repositorios.py` (19), que repite los mismos casos para memoria y MongoDB. PR #14. Por verificar: prueba de persistencia en producción (registrar un usuario, forzar una revisión nueva y volver a entrar). |
| RNF-02 | Secretos fuera del código y `.env.example` | hecho | `.env.example` con 15 nombres y sin valores; `.env` en `.gitignore`; `back/config.py` lee todo del entorno. Revisión del historial completo (hasta `9b45608`, todas las ramas descargadas) con patrones de cadenas de conexión con credenciales, claves de Brevo, tokens de GitHub, secretos e identificadores de cliente de Google y claves privadas: sin coincidencias. |
| RNF-03 | Hash seguro de contraseñas | hecho | `back/logica/seguridad.py` con `argon2-cffi`. Pruebas en `tests/test_usuarios.py`: `test_registrar_guarda_hash_y_no_la_contrasena`, `test_hash_no_acepta_contrasena_incorrecta`, `test_registrar_con_contrasena_corta_falla`. PR #10. |
| RNF-04 | Rutas protegidas por sesión y rol | hecho | Dependencia `usuario_de_sesion` en `back/api/dependencias.py`; el rol se comprueba en la lógica. Pruebas: `test_sesion_sin_login_devuelve_401` (`tests/test_api_auth.py`) y `test_listar_como_usuario_normal_devuelve_403` (`tests/test_api_usuarios.py`). PR #12. |
| RNF-05 | Despliegue en cloud con URL pública | hecho | `Dockerfile` (imagen `python:3.14-slim`, `uvicorn` en el puerto de la variable `PORT`); la URL pública está en el [README](../README.md). PR #3 y PR #4 (rama de prueba de despliegue). Por verificar: que la URL responda hoy; no es accesible desde el entorno donde se generó este bundle. |
| RNF-06 | Pruebas unitarias de la lógica (5 o más) | hecho | 465 pruebas en 24 archivos de `tests/` (`pytest --collect-only`); las de la lógica de usuarios están en `tests/test_usuarios.py` (23) y `tests/test_auth.py` (11), con casos de error como `test_alta_con_email_duplicado_falla`. Un único comando documentado en el [README](../README.md): `pytest`. Incidencia resuelta en el PR #31: entre el 2026-11-17 y el 2026-11-30, 9 pruebas con MongoDB fallaban por usar una fecha fija ya pasada (ver [procesos.md](procesos.md)). |
| RNF-07 | Manejo de errores con feedback al usuario | hecho | `back/api/errores.py` (formato único `{"error": "mensaje"}` y manejador global de errores inesperados); mensajes en el frontend con `mostrarMensaje` (`front/gui/vista.js`) y `ErrorApi` (`front/com/clienteApi.js`). Pruebas: `tests/test_errores_globales.py` (6). PR #8 y PR #20. |
| RNF-08 | Registro de actividad (log) | hecho | `back/logs.py` escribe en la salida estándar con nivel configurable (`LOG_LEVEL`); loggers `splitmate.usuarios`, `splitmate.auth` y `splitmate.api`. Pruebas: `tests/test_logs.py` (9), por ejemplo `test_se_registra_el_alta_de_usuarios` y `test_se_registra_el_inicio_de_sesion_fallido`. PR #16. |

### Proceso

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| PRO-01 | Flujo de trabajo GitHub Flow | hecho | 25 pull requests integrados con commit de merge en `main` (#1 a #22, #31, #32 y #33), una rama por cambio (`feature/…`, `fix/…` y `docs/…`). Excepciones: los dos commits iniciales entraron directamente en `main` (ver [sprint-1.md](sprint-1.md)) y el commit `9b45608` (contrato de proveedor OAuth y Google) no tiene commit de merge; Por verificar en la pestaña Pull requests si se integró con rebase o squash, o directamente. Por verificar: en la pestaña Pull requests de GitHub, que cada PR pasó el CI antes de integrarse. |
| PRO-02 | Integración continua | hecho | `.github/workflows/ci.yml` ejecuta `pytest` con Python 3.14 en cada pull request y en cada push a `main`. PR #2. Por verificar: resultado de las ejecuciones en la pestaña Actions de GitHub (no se pudo leer desde el entorno donde se generó este bundle). |
| PRO-03 | Despliegue continuo | hecho | El [README](../README.md) describe que cada cambio en `main` se despliega en Cloud Run con Cloud Build; el `Dockerfile` está en la raíz. PR #3 y PR #4. Por verificar: el activador de Cloud Build no está en el repositorio, así que hay que comprobarlo en la consola de Google Cloud (activador sobre `main` y último despliegue). |

## Sprint 2 · Reparto de gastos

Requisitos que dan vida a SplitMate: repartir gastos entre amigos. Siguen la numeración del Sprint 1 (RF-11 en adelante); lo que no es una función nueva sino una mejora de lo existente lleva el prefijo MJ. Plan, cifras y retrospectiva en [sprint-2.md](sprint-2.md).

Estados como en el Sprint 1: **hecho** (se cumple, con evidencia), **parcial** o **pendiente**. Estado sobre `main` en el commit `d6649c6` (2026-12-02).

**Para probarlos** hacen falta dos cuentas (por ejemplo, A y B), creadas con «Crea tu cuenta» o con «Continuar con GitHub» / «Continuar con Google». Todo se prueba en la URL pública del [README](../README.md).

### Requisitos funcionales

| ID | Requisito | Cómo probarlo (criterios de aceptación) | Estado | Evidencia |
|---|---|---|---|---|
| RF-11 | Grupos de gasto compartido: crear, listar y ver; solo los miembros acceden | Con A, «Crear grupo» con un nombre (máximo 60 caracteres): aparece en «Tus grupos». B no lo ve en su lista, y si pide `GET /grupos/{id}` de ese grupo recibe 404, el mismo error que con un grupo que no existe. | hecho | `ServicioGrupos` en `back/logica/grupos.py`; `back/api/grupos.py`; repositorios en `back/datos/` (MongoDB y memoria). Límites: 60 caracteres de nombre, 50 grupos por usuario y 30 miembros por grupo. Pruebas: `tests/test_grupos.py` y `tests/test_api_grupos.py`, por ejemplo `test_un_no_miembro_no_puede_ver_el_grupo_ni_saber_que_existe` y `test_todas_las_rutas_exigen_sesion`. PR #21. |
| RF-12 | Añadir miembros por email | En el grupo, «Añadir a alguien» con el email de B: B aparece en «Miembros» y ve el grupo en su lista. Añadirlo otra vez da un error que dice que ya está en el grupo. | hecho | `ServicioGrupos.anadir_miembro`; `POST /grupos/{grupo_id}/miembros`. Pruebas en `tests/test_grupos.py`: `test_anadir_miembro_por_email`, `test_no_se_puede_anadir_dos_veces` y `test_anadir_a_una_cuenta_eliminada_falla`. PR #21. |
| RF-13 | Registrar y borrar gastos | «+ Añadir gasto»: concepto, importe en euros con coma (`12,50`), quién pagó y entre quiénes se reparte → «Guardar gasto». El gasto aparece en «Gastos». Solo quien lo registró o quien creó el grupo ve el botón «Borrar» de ese gasto. | hecho | `registrar_gasto` y `eliminar_gasto` en `back/logica/grupos.py`. Importes en céntimos enteros. Pruebas: `test_registrar_un_gasto_y_ver_los_saldos` y `test_solo_quien_registro_el_gasto_o_el_creador_lo_borra` en `tests/test_grupos.py`; `test_el_importe_decimal_no_se_acepta` en `tests/test_api_grupos.py`. PR #21. |
| RF-14 | Saldos de cada miembro y propuesta de pagos | A paga 30 € entre A y B: en «Saldos» A está a +15 € y B a −15 €, y «Para saldar cuentas» propone «B paga a A» 15,00 €. Con tres o más personas propone pocos pagos: nunca más que personas con saldo menos uno, aunque no siempre el mínimo (issue #40, D-22). Los saldos de un grupo siempre suman cero. | hecho | `calcular_saldos` y `simplificar` en `back/logica/saldos.py`. Pruebas en `tests/test_saldos.py`, con casos generados al azar: `test_repartir_nunca_pierde_ni_inventa_centimos` y `test_propiedad_los_saldos_suman_cero_y_las_transferencias_los_saldan`. PR #21. |
| RF-15 | Registrar pagos entre miembros | En «Para saldar cuentas», B pulsa «Marcar como pagado»: el pago aparece en «Pagos registrados» y los saldos de los dos vuelven a 0. Un tercero que no paga ni cobra no puede registrar ese pago. | hecho | `registrar_liquidacion`; `POST /grupos/{grupo_id}/liquidaciones`. Pruebas en `tests/test_grupos.py`: `test_un_pago_salda_la_deuda` y `test_un_tercero_no_puede_registrar_un_pago_ajeno`. PR #21. En revisión: el PR #29 (issue #28) impide además registrar un pago mayor que la deuda. |
| RF-16 | Partes por persona en cada gasto | En «Se reparte entre (y cuántas partes le tocan a cada uno)», pon 2 partes a A y 1 a B en un gasto de 30 €: a A le tocan 20 € y a B 10 €. Las partes van de 1 a 10. Los céntimos que sobran se reparten sin perder ni inventar ninguno (por ejemplo, 10 € entre 3). | hecho | Parámetro `pesos` de `registrar_gasto` y `repartir` (método del mayor resto) en `back/logica/saldos.py`. Pruebas: `test_repartir_con_pesos_en_proporcion` y `test_propiedad_con_pesos_la_suma_siempre_es_exacta` en `tests/test_saldos.py`; `test_un_peso_fuera_de_rango_se_rechaza` en `tests/test_grupos_novedades.py`; `test_gasto_con_pesos_por_api` en `tests/test_api_novedades.py`. PR #22. |
| RF-17 | Línea de actividad del grupo | Tras crear el grupo, añadir a B, añadir un gasto y registrar un pago, «Actividad» muestra cada acción con su autor, de la más reciente a la más antigua. Quien no es miembro no la ve. | hecho | `ServicioGrupos._anotar` y `listar_actividad` (últimas 50 entradas); se devuelve con el detalle del grupo. Pruebas: `test_la_actividad_registra_cada_accion_y_la_mas_reciente_va_primero` y `test_la_actividad_es_privada_del_grupo` en `tests/test_grupos_novedades.py`; `test_la_actividad_se_devuelve_en_el_detalle` en `tests/test_api_novedades.py`. PR #22. |
| RF-18 | Recordatorio por correo a quien debe dinero | Con una deuda de B con A, A pulsa «Recordar» en ese pago sugerido (solo lo ve quien cobra): B recibe un correo. Un segundo recordatorio a B el mismo día se rechaza. Solo quien cobra puede enviarlo. | hecho | `ServicioGrupos.recordar`; `POST /grupos/{grupo_id}/recordatorios`. Si el envío falla, se avisa y no queda registrado. Pruebas: `test_solo_puede_recordar_quien_es_acreedor`, `test_un_solo_recordatorio_al_dia_por_persona` y `test_si_falla_el_envio_se_avisa_y_no_queda_rastro` en `tests/test_grupos_novedades.py`; `test_recordatorio_por_api` en `tests/test_api_novedades.py`. PR #22. |
| RF-19 | Invitar por correo a quien no tiene cuenta | «Añadir a alguien» con un email que no tiene cuenta: aparece en «Invitaciones pendientes» y le llega un correo. Al registrarse con ese mismo email, el grupo aparece en su lista. La invitación caduca a los 14 días y no vale para otro email; como mucho 10 pendientes por grupo. | hecho | `anadir_miembro` envía la invitación; `listar_grupos` la acepta al entrar con ese email. Pruebas: `test_quien_se_registra_con_el_email_invitado_entra_en_el_grupo`, `test_una_invitacion_no_vale_para_otro_email` y `test_una_invitacion_caducada_no_se_acepta` en `tests/test_grupos_novedades.py`; `test_invitar_a_alguien_sin_cuenta_por_api` en `tests/test_api_novedades.py`. PR #22. |
| RF-20 | Inicio de sesión con Google, sobre un contrato común de proveedores OAuth | «Continuar con Google» lleva a la pantalla de Google y, al volver, entras con sesión. Si ya tenías cuenta con ese correo (local o con GitHub), entras en esa misma cuenta. Cancelar en Google vuelve a la aplicación con un mensaje. | hecho | `back/logica/oauth.py` (contrato), `back/externos/oauth2.py` (base común), `back/externos/google.py` y `back/api/oauth.py` (un solo flujo para todos los proveedores). Pruebas: `tests/test_google.py` y `tests/test_api_oauth.py`, por ejemplo `test_el_mismo_correo_por_los_dos_proveedores_es_la_misma_cuenta` y `test_el_state_de_un_proveedor_no_vale_para_otro`. Commit `9b45608` ([D-17](decisiones.md)). Comprobado en la URL pública el 2026-12-02: «Continuar con Google» y «Continuar con GitHub» llevan a la pantalla de inicio de sesión de cada proveedor. |

### Requisitos no funcionales

| ID | Requisito | Estado | Evidencia |
|---|---|---|---|
| RNF-09 | Las reglas del reparto están en la capa de lógica, sin dependencias de HTTP, base de datos ni interfaz | hecho | `back/logica/grupos.py` y `back/logica/saldos.py`; `tests/test_arquitectura.py` comprueba que la lógica no importa `fastapi`, `pymongo`, `httpx` ni las capas de API, datos y servicios externos. |
| RNF-10 | Importes exactos: se guardan en céntimos enteros y ningún reparto pierde ni inventa céntimos | hecho | Céntimos enteros en todo el backend ([D-14](decisiones.md)) y reparto por el método del mayor resto ([D-19](decisiones.md)); la API rechaza importes con decimales (`test_el_importe_decimal_no_se_acepta`). Pruebas con datos aleatorios en `tests/test_saldos.py`: `test_repartir_nunca_pierde_ni_inventa_centimos` y `test_propiedad_con_pesos_la_suma_siempre_es_exacta`. |

### Mejoras

No son funciones nuevas sino cambios sobre lo que ya había.

| ID | Mejora | Criterios de aceptación | Estado | Evidencia |
|---|---|---|---|---|
| MJ-01 | Interfaz rediseñada | Tema oscuro con la marca de SplitMate; se usa igual en el móvil (navegación inferior); los saldos se animan al cambiar; las fuentes van en el repositorio, sin cargar nada de otros sitios; con «reducir movimiento» activado en el sistema no hay animaciones. | hecho | `front/gui/index.html`, `estilos.css` y `vista.js`; fuentes en `front/gui/fuentes/` (`woff2` con sus licencias); `estilos.css` respeta `prefers-reduced-motion`. `tests/test_front.py` comprueba que se sirven los archivos, fuentes incluidas; el aspecto no tiene pruebas automáticas. PR #33 ([D-18](decisiones.md)). |

## Sprint 3 · Aportaciones recibidas

En el Sprint 3 no se fijaron requisitos nuevos: el trabajo fue participar en otros repositorios y responder a lo que llegó a SplitMate (ver [sprint-3.md](sprint-3.md)). Esta sección recoge cómo cambian los requisitos del Sprint 2 con las aportaciones integradas y las mejoras aceptadas para más adelante.

### Requisitos del Sprint 2 que cambian

| ID | Cambio | Cómo probarlo (criterios de aceptación) | Estado | Evidencia |
|---|---|---|---|---|
| RF-13 | Los gastos nuevos solo admiten cuentas activas, y el reparto rechaza participantes vacíos o repetidos | B elimina su cuenta; A abre «+ Añadir gasto» en el grupo y B no aparece ni como pagador ni en el reparto. Los gastos anteriores con B se siguen viendo. Por la API, un gasto con B devuelve 400 y no se guarda nada. | hecho | PR #41: `test_no_se_puede_registrar_gasto_con_cuenta_eliminada` y `test_un_gasto_con_cuenta_eliminada_devuelve_400_sin_escribir`. PR #26: `test_repartir_rechaza_lista_de_participantes_vacia` y `test_repartir_rechaza_participantes_duplicados` en `tests/test_saldos.py`. |
| RF-14 | La propuesta de pagos ya no promete el mínimo | Con tres o más personas, nunca hay más pagos que personas con saldo menos uno. | hecho (redacción) | PR #46 ([D-22](decisiones.md)). El cálculo exacto en grupos pequeños es MJ-02. |
| RF-15 | Un pago no puede superar lo que se debe | Con una deuda de 10 €, registrar un pago de 500 € devuelve 400 con «como mucho 10,00 €» y los saldos no cambian. Pagar sin deber nada, o a quien no le deben nada, también se rechaza. | hecho | PR #29: `test_un_pago_mayor_que_la_deuda_se_rechaza_e_indica_el_maximo`, `test_tras_un_pago_parcial_el_maximo_es_lo_que_queda` y `test_un_pago_mayor_que_la_deuda_devuelve_400_y_no_cambia_los_saldos`. |
| RF-12, RF-19 | El máximo de 50 grupos por persona se respeta también al añadirla o al aceptar una invitación | Con una cuenta que ya está en 50 grupos, añadirla a otro da error y no entra. Si tiene una invitación pendiente, no se acepta y sigue vigente hasta que caduque o la persona salga de algún grupo. | hecho | PR #44: `test_no_se_puede_superar_el_maximo_de_grupos_al_ser_anadido` y `test_una_invitacion_no_mete_a_alguien_que_ya_esta_en_el_maximo` en `tests/test_grupos_novedades.py`. |

### Mejoras aceptadas

| ID | Mejora | Criterios de aceptación | Estado | Origen |
|---|---|---|---|---|
| MJ-02 | Pagos sugeridos con el mínimo exacto en grupos pequeños | Con el caso de la #40 (Ana −6, Bruno −4, Carla +4, Diego +3 y Eva +3) propone tres pagos. Con más de 12 personas con saldo distinto de cero se mantiene el método actual. | pendiente | #40, [D-22](decisiones.md) |
| MJ-03 | Confirmar el borrado de un gasto con pagos posteriores | Si después del gasto hay pagos entre sus participantes, la API responde 409 y no borra nada hasta que se confirma; la interfaz enseña cómo quedarán los saldos. Los pagos no se borran. | en revisión (PR #45) | #42, [D-23](decisiones.md) |
| MJ-04 | Salir de un grupo | Con el saldo a 0, «Salir del grupo» saca a la persona y queda en la actividad. Con saldo distinto de 0 se rechaza. Quien creó el grupo no puede salir mientras queden otros miembros. | pendiente | #39, [D-24](decisiones.md) |
| MJ-05 | Invitación que hay que aceptar también con cuenta | Añadir a alguien que ya tiene cuenta le envía una invitación y no entra en el grupo hasta aceptarla. Al aceptar se le avisa de que los gastos anteriores mantienen su reparto. | pendiente | Discussion #43, [D-25](decisiones.md) |
| MJ-06 | Borrar un pago registrado por error | Solo quien paga o quien cobra puede borrarlo; el borrado queda en la actividad y los saldos se recalculan. | pendiente | #23, [D-26](decisiones.md) |
| MJ-07 | Gastos recurrentes semanales y mensuales | El gasto se crea solo en cada fecha con el mismo pagador y reparto, sin duplicados aunque lleguen dos peticiones a la vez; «Dejar de repetir» lo quita. No se generan gastos para cuentas eliminadas. | en revisión (PR #38) | #37 |
| MJ-08 | Exportar los gastos de un grupo a CSV | Solo miembros del grupo; importes con dos decimales; conceptos con comillas, separadores o saltos de línea bien exportados; lo que pueda parecer una fórmula se exporta como texto; mensaje claro si no hay gastos. | pendiente | #24 |
| MJ-09 | Filtrar o buscar gastos dentro de un grupo | En la lista de gastos se puede buscar por concepto y filtrar por pagador, sin peticiones nuevas al servidor. | pendiente | #27 |
