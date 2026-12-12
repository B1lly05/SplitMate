---
type: Decisiones
title: Decisiones de diseño
description: Decisiones técnicas y de proceso detectadas en el repositorio, con su motivo y su estado.
timestamp: 2026-12-12
---

# Decisiones

Cada decisión indica qué se decidió, por qué y su estado. Los motivos que citan el [README](../README.md), un comentario del código o un commit llevan su fuente; el resto los ha escrito la persona autora del proyecto.

## D-01 Backend en FastAPI y frontend en JavaScript sin framework, mismo origen

- **Qué se decidió:** FastAPI para la API y el backend sirve el frontend en módulos ES sin framework (`back/main.py`, `front/`).
- **Por qué:** el README dice que FastAPI es un framework ligero que permite separar API, lógica y datos y servir el frontend desde el mismo origen, y que el frontend sin framework permanece pequeño y separa interfaz, controlador y cliente sin dependencias.
- **Estado:** vigente.

## D-02 Capas con contratos definidos por la lógica

- **Qué se decidió:** la lógica define clases abstractas (repositorios, enviador de correo) y los datos y servicios externos las implementan; `back/api/dependencias.py` elige las implementaciones. Las fronteras se comprueban con `tests/test_arquitectura.py`.
- **Por qué:** según el README, así cambiar de base de datos o de proveedor de correo no toca la lógica.
- **Estado:** vigente. La excepción que tenía `ProveedorGitHub` (sin contrato en la lógica) se resolvió en D-17.

## D-03 Repositorio en memoria como primera persistencia

- **Qué se decidió:** empezar con un repositorio en memoria (commit `58e81a2`, PR #5: "lógica de alta de usuario en memoria con pruebas").
- **Por qué:** permite probar el mecanismo en local y comprobar que todo funciona internamente, sin fugas de datos, antes de montar una base de datos desde cero; es mejor ir poco a poco.
- **Estado:** sustituida por D-04 como almacenamiento de la aplicación. El repositorio en memoria sigue en `back/datos/` para las pruebas y para arrancar sin `MONGODB_URI`; el README dice que en ese caso los datos se pierden al reiniciar y se avisa en el log.

## D-04 MongoDB Atlas (M0) como base de datos

- **Qué se decidió:** persistencia en MongoDB Atlas con el plan M0 (`back/datos/mongo.py`, PR #14), y el README recomienda usar una base distinta en local y en producción (`MONGODB_DB`).
- **Por qué:** el README indica que es una base de datos real con capa gratuita permanente, que la misma cadena de conexión sirve en local y en producción y que un índice único garantiza el email único. Además, MongoDB no obliga a definir esquemas, es más flexible que una base relacional y encaja bien con Python.
- **Estado:** vigente.

## D-05 Atlas abierto a conexiones desde cualquier IP

- **Qué se decidió:** permitir conexiones desde cualquier IP a Atlas.
- **Por qué:** el README explica que Cloud Run no tiene IP fija y que se compensa con un usuario de base de datos de contraseña larga y la cadena solo en variables de entorno.
- **Estado:** vigente. Figura en las limitaciones conocidas del README.

## D-06 Sesiones en el servidor con cookie

- **Qué se decidió:** el servidor guarda la sesión y el navegador recibe una cookie `HttpOnly`, `SameSite=Lax` y `Secure` en producción; dura 8 horas y no se renueva (`back/api/dependencias.py`).
- **Por qué:** el código comenta que el cierre de sesión invalida la sesión en el servidor (`back/api/auth.py`). Permite invalidar la sesión de verdad al cerrar sesión o eliminar la cuenta; hay una prueba de que un token robado no vale tras el logout.
- **Estado:** vigente.

## D-07 Contraseñas con argon2

- **Qué se decidió:** hash con `argon2-cffi` (`back/logica/seguridad.py`, PR #10).
- **Por qué:** el README dice que es un hash seguro y que nunca se guardan en claro. La especificación pedía bcrypt o argon2; se eligió argon2 por ser más moderno y resistente a la fuerza bruta.
- **Estado:** vigente.

## D-08 Primer administrador creado al arrancar desde variables de entorno

- **Qué se decidió:** `ADMIN_EMAIL` y `ADMIN_PASSWORD` crean el administrador al arrancar si ese email no existe; la operación es idempotente y nunca promociona una cuenta ya existente (`crear_admin_inicial`, PR #15).
- **Por qué:** el README dice que así es reproducible y no depende de editar la base de datos a mano. Se descartaron promover una cuenta a mano en la base de datos y usar un script manual, porque no son reproducibles.
- **Estado:** vigente. Limitación registrada en el README: la contraseña vive en una variable de entorno.

## D-09 Borrado lógico de usuarios

- **Qué se decidió:** eliminar una cuenta cambia su estado a eliminado; esa cuenta no puede iniciar sesión (`ServicioUsuarios.eliminar`, PR #7).
- **Por qué:** conserva el registro: la cuenta eliminada no puede volver a entrar y los grupos mantienen sus saldos.
- **Estado:** vigente.

## D-10 Confirmación de cuenta provisional con `CONFIRMAR_AUTOMATICAMENTE`

- **Qué se decidió:** hasta que hubiera correo, un interruptor por variable de entorno activaba las cuentas al registrarse. El primer commit que la menciona es `94625bf` (PR #11).
- **Por qué:** el correo necesita un servicio externo, que la especificación sitúa en el Hito 4; mientras tanto el interruptor permitía probar el inicio de sesión.
- **Estado:** sustituida por D-11. La variable sigue existiendo solo como opción de desarrollo; el README advierte de que no se use en producción.

## D-11 Confirmación por correo con token de un solo uso

- **Qué se decidió:** al registrarse, se envía un enlace con un token aleatorio que caduca a las 24 horas y vale una vez; en la base de datos solo se guarda su hash. Se puede reenviar (espera mínima de 60 segundos) y la respuesta no revela si la cuenta existe (`back/logica/confirmacion.py`, `back/api/confirmacion.py`, PR #19).
- **Por qué:** el código comenta que, si se filtrara la base de datos, los enlaces pendientes no se podrían reconstruir. Las 24 horas son un plazo razonable para abrir el correo sin dejar un enlace vigente demasiado tiempo.
- **Estado:** vigente.

## D-12 Brevo por API HTTPS para el correo

- **Qué se decidió:** enviar los correos con la API de Brevo sobre HTTPS (`back/externos/brevo.py`), con un enviador simulado para pruebas y para ejecuciones sin configurar.
- **Por qué:** el README dice que el SMTP directo suele estar bloqueado en nubes gratuitas y que Brevo tiene capa gratuita. Su plan gratuito (300 correos al día) y su API por HTTPS bastaban de sobra para este proyecto.
- **Estado:** vigente. Limitaciones en el README: los correos pueden caer en spam sin dominio propio autenticado y Brevo se usa sin restricción de IP.

## D-13 OAuth con GitHub y una aplicación OAuth por entorno

- **Qué se decidió:** proveedor GitHub con flujo de código de autorización y un `state` aleatorio en cookie de un solo uso (`back/api/oauth.py`, PR #18). Si el correo ya tiene una cuenta pendiente, la activa y anula su contraseña local; si está eliminada, rechaza el acceso; las cuentas nuevas son siempre de rol usuario (`ServicioUsuarios.acceso_externo`).
- **Por qué:** el README explica que se necesitan dos aplicaciones OAuth (local y producción) porque GitHub admite una sola URL de retorno por aplicación, y que en local hay que usar `127.0.0.1` y no `localhost` para que la cookie funcione. El comentario de `acceso_externo` explica que anular la contraseña evita que quien se registró antes con un correo ajeno conserve el acceso. Se eligió GitHub porque cualquier persona con cuenta puede entrar; Google en modo pruebas obligaba a añadir los correos a mano.
- **Estado:** vigente. Ampliada con Google en D-17.

## D-14 Ampliar con grupos, gastos y saldos después del Hito 4

- **Qué se decidió:** añadir grupos de gasto compartido, saldos, partes por persona, línea de actividad, recordatorios e invitaciones (PR #21 y PR #22). Los importes se guardan en céntimos enteros.
- **Por qué:** el README dice que los céntimos enteros evitan errores de redondeo. Con el Hito 4 cerrado, se quiso que la aplicación hiciera lo que promete (repartir gastos), como ampliación en ramas aparte.
- **Estado:** vigente. No forma parte de los requisitos del Sprint 1; entró en `main` después de la etiqueta `hito-4` y es el comienzo del Sprint 2 (ver [sprint-2.md](sprint-2.md)).

## D-15 Formato único de error y registro sin datos sensibles

- **Qué se decidió:** toda respuesta de error usa `{"error": "mensaje"}` y los fallos internos no exponen detalles (`back/api/errores.py`, PR #20); el log escribe en la salida estándar (`back/logs.py`, PR #16).
- **Por qué:** el código comenta que el detalle técnico queda solo en el log del servidor, y el docstring de `back/logs.py` dice que la salida estándar es lo que recoge Cloud Run. El README reconoce que el log guarda el email en los inicios de sesión fallidos.
- **Estado:** vigente.

## D-16 Contenedor en Cloud Run con despliegue por Cloud Build

- **Qué se decidió:** `Dockerfile` en la raíz y Google Cloud Run como destino, con Cloud Build desplegando los cambios de `main` (PR #3).
- **Por qué:** el README dice que es un contenedor con capa gratuita y URL pública, y que el despliegue continuo es automático cada vez que cambia `main`. Además, cumple lo que pide la especificación (nube con capa gratuita y URL pública) y despliega directamente el `Dockerfile`.
- **Estado:** vigente. Por verificar: el activador de Cloud Build no está en el repositorio.

## D-17 Contrato para los proveedores de OAuth y acceso con Google

- **Qué se decidió:** la lógica define el contrato `ProveedorOAuth` (`back/logica/oauth.py`); `ProveedorOAuth2` (`back/externos/oauth2.py`) reúne lo común y GitHub y Google solo declaran sus direcciones, sus permisos (Google pide `openid email`) y cómo se lee el correo verificado. Un único flujo (`back/api/oauth.py`, `/auth/{proveedor}/…`) sirve a todos; `back/api/dependencias.py` los registra en `PROVEEDORES_OAUTH`. El `state` va en una cookie propia de cada proveedor y un mismo correo verificado es la misma cuenta con cualquier proveedor. Commit `9b45608`.
- **Por qué:** el docstring de `ProveedorOAuth` dice que es el patrón Strategy: el flujo de la API es siempre el mismo y cada proveedor solo aporta lo que cambia. Era una excepción conocida de [arquitectura.md](arquitectura.md) y un candidato del Sprint 2 en el bundle del Sprint 1. Con el contrato, añadir Google no toca la lógica, lo que demuestra que el diseño admite proveedores nuevos; además, para el usuario Google es una de las formas de acceso más habituales. La limitación que recoge D-13 sigue en pie: mientras la pantalla de consentimiento de Google esté en modo de prueba, solo pueden entrar los usuarios de prueba añadidos a mano; por eso GitHub se mantiene.
- **Estado:** vigente. Por verificar: que Google funcione en producción (cliente OAuth, variables en Cloud Run y modo de la pantalla de consentimiento).

## D-18 Rediseño de la interfaz

- **Qué se decidió:** rediseñar la interfaz sobre la base oscura de PR #21: tema oscuro, fuentes tipográficas incluidas en el repositorio (`front/gui/fuentes/`, con sus licencias) en lugar de cargarlas de una dirección externa, animaciones con CSS y respeto de `prefers-reduced-motion`. PR #33 (commit `bf9caf4`).
- **Por qué:** con el Hito 4 cerrado la aplicación ya hacía lo que prometía, pero tenía aspecto de prototipo; una aplicación que se usa entre amigos y desde el móvil tiene que dar ganas de abrirse, y el objetivo del Sprint 2 era darle vida. Las fuentes van en el repositorio para que la interfaz no dependa de terceros ni haga peticiones externas.
- **Estado:** vigente. Sin pruebas automáticas del aspecto (solo que se sirven los archivos, `tests/test_front.py`).

## D-19 Reparto por partes con el método del mayor resto

- **Qué se decidió:** cada persona recibe la parte entera que le toca según sus partes (de 1 a 10) y los céntimos sobrantes se dan de uno en uno a quienes tienen mayor resto; los empates rotan con el id del gasto (`repartir`, `back/logica/saldos.py`, PR #22).
- **Por qué:** el docstring dice que así no se pierde ni se inventa ningún céntimo y que los empates rotan para que no sea siempre la misma persona la que se lleve el céntimo. Una prueba de propiedades comprueba que la suma es siempre exacta (`test_propiedad_con_pesos_la_suma_siempre_es_exacta`).
- **Estado:** vigente. Limitación en el README: el reparto es siempre por partes enteras.

## D-20 Invitaciones y recordatorios con límites

- **Qué se decidió:** la invitación a quien no tiene cuenta caduca a los 14 días y se ata al email; hay un máximo de 10 invitaciones pendientes por grupo, 30 miembros por grupo y un recordatorio al día por persona, y solo lo envía quien cobra (`back/logica/grupos.py`, PR #22). Si el correo no se envía, no se crea la invitación ni se anota el recordatorio.
- **Por qué:** los comentarios del código dicen que el máximo de invitaciones evita usar la aplicación para enviar correo masivo, que quien entra con una cuenta activa de ese email demuestra que es suyo y que la propia actividad del grupo sirve de registro de los recordatorios.
- **Estado:** vigente. Limitación en el README: no hay un límite global por usuario y los envíos salen de la cuenta gratuita de Brevo (300 al día).

## D-21 Mismo error si el grupo no existe o no eres miembro

- **Qué se decidió:** el servidor responde igual (404 con el mismo mensaje) cuando el grupo no existe y cuando existe pero no eres miembro (`ServicioGrupos._grupo_de_miembro`, PR #21).
- **Por qué:** el comentario del código dice que así no se revela qué grupos hay. Prueba: `test_un_no_miembro_recibe_404_en_todo` en `tests/test_api_grupos.py`.
- **Estado:** vigente.

## D-22 Pagos sugeridos: mínimo exacto en grupos pequeños

- **Qué se decidió:** corregir RF-14, que prometía «el menor número de pagos», porque `simplificar` (`back/logica/saldos.py`) reparte de forma voraz y solo asegura que no hay más pagos que personas con saldo menos uno. Se buscará el mínimo exacto cuando haya como mucho 12 personas con saldo distinto de cero y se mantendrá el método actual para el resto ([issue #40](https://github.com/B1lly05/SplitMate/issues/40)).
- **Por qué:** con el caso de la issue salen cuatro pagos cuando bastan tres. El mínimo exacto exige buscar subgrupos cuyos saldos sumen cero, y esa búsqueda crece de forma exponencial con el número de personas; con 12 tarda milisegundos y un grupo puede tener hasta 30 miembros (`MAX_MIEMBROS`).
- **Estado:** aceptada, pendiente de implementar.

## D-23 Borrar un gasto con pagos posteriores exige confirmación

- **Qué se decidió:** al borrar un gasto no se borran los pagos. Si después del gasto hay pagos entre personas que participan en él, el borrado se rechaza con un 409 salvo confirmación explícita, y la interfaz muestra cómo quedarán los saldos ([issue #42](https://github.com/B1lly05/SplitMate/issues/42)).
- **Por qué:** un pago no está ligado a un gasto concreto y registra dinero que se movió de verdad; si el gasto era un error, que haya que devolver ese dinero es correcto. Lo que está mal es que el cambio pase sin aviso y que lo pueda provocar quien creó el grupo, que puede borrar gastos de otros.
- **Estado:** aceptada. Implementación propuesta en el [PR #45](https://github.com/B1lly05/SplitMate/pull/45), pendiente de cambios.

## D-24 Salir de un grupo solo con el saldo a cero

- **Qué se decidió:** habrá una opción «Salir del grupo» que solo funciona con el saldo a 0. Quien creó el grupo no puede salir mientras queden otros miembros, y la salida se anota en la actividad ([issue #39](https://github.com/B1lly05/SplitMate/issues/39)).
- **Por qué:** hoy cualquier miembro puede añadir a alguien con cuenta activa sin que acepte, y no hay forma de salir. Salir con deudas dejaría saldos sin nadie que los saldara, que es el problema que tenían las cuentas eliminadas ([issue #35](https://github.com/B1lly05/SplitMate/issues/35)).
- **Estado:** aceptada, en el backlog.

## D-25 Cualquier miembro invita, pero quien ya tiene cuenta también acepta

- **Qué se decidió:** no se limita a quien creó el grupo la posibilidad de añadir o invitar. En su lugar, a quien ya tiene cuenta también se le enviará una invitación que tendrá que aceptar, como ya pasa con quien no tiene cuenta ([Discussion #43](https://github.com/B1lly05/SplitMate/discussions/43)).
- **Por qué:** en un piso o en un viaje cualquiera del grupo puede conocer a quien falta, así que limitarlo al creador frena el uso normal. El problema real es entrar en un grupo sin consentimiento; la invitación y la salida de D-24 lo cubren.
- **Estado:** aceptada, en el backlog.

## D-26 Borrar un pago registrado por error

- **Qué se decidió:** se podrá borrar un pago. Solo pueden hacerlo las mismas personas que pueden registrarlo, quien paga o quien cobra, y el borrado queda en la actividad del grupo ([issue #23](https://github.com/B1lly05/SplitMate/issues/23)).
- **Por qué:** desde el [PR #29](https://github.com/B1lly05/SplitMate/pull/29) no se puede registrar un pago mayor que la deuda, pero sí equivocarse de persona o de importe dentro del límite. Registrar el pago contrario deja en el historial dos movimientos que no ocurrieron, y limitar quién lo borra evita que un tercero haga desaparecer un pago real.
- **Estado:** aceptada, en el backlog.

## D-27 Mejoras de arquitectura a partir de la charla de Jerry Nixon

- **Qué se decidió:** aplicar primero dos mejoras baratas, logs estructurados con un identificador por petición y reintentos con espera exponencial en las llamadas a Brevo y a los proveedores de OAuth. Se aplazan la cola para los correos, la caché de saldos, los avisos en tiempo real, el modo sin conexión y las cabeceras de caché de los estáticos, y no se aplican CQRS, réplicas de lectura, microservicios, bus de mensajes ni API Gateway.
- **Por qué:** el criterio de la charla es usar la arquitectura más sencilla que cubra las necesidades y aplazar lo que todavía no hace falta. Hoy los logs no permiten seguir una petición de principio a fin y un fallo pasajero de Brevo acaba en un 503 (D-20). El resto no resuelve un problema medido en SplitMate, y la telemetría es lo que dará los datos para decidirlo.
- **Estado:** propuesta, pendiente de implementar.
