---
type: Arquitectura
title: Arquitectura de SplitMate
description: Capas del backend y del frontend, fronteras entre ellas y tabla de endpoints.
timestamp: 2026-12-12
---

# Arquitectura

El backend (FastAPI) sirve el frontend desde el mismo origen: `back/main.py` monta `/front` como archivos estáticos y devuelve `front/gui/index.html` en `/`. El cliente solo habla con la API. Recorrido de una petición: GUI → controlador → com → API → lógica → datos → MongoDB (ver la sección Arquitectura del [README](../README.md)).

## Backend

| Capa | Carpeta | Archivos | Responsabilidad |
|---|---|---|---|
| Arranque | `back/` | `main.py`, `config.py`, `logs.py` | Crea la aplicación, registra routers y errores, lee variables de entorno y configura el log. |
| API | `back/api/` | `usuarios.py`, `auth.py`, `confirmacion.py`, `oauth.py`, `grupos.py`, `errores.py`, `dependencias.py` | Traduce HTTP a llamadas a la lógica; sesión por cookie; errores a códigos HTTP. |
| Lógica | `back/logica/` | `servicio.py`, `auth.py`, `confirmacion.py`, `grupos.py`, `saldos.py`, `seguridad.py`, `modelos.py`, `errores.py`, `tokens.py`, `sesiones.py`, `correo.py`, `oauth.py`, `repositorio.py`, `repositorio_grupos.py` | Reglas de negocio y contratos (clases abstractas) que otras capas implementan. |
| Datos | `back/datos/` | `mongo.py`, `memoria.py`, `sesiones_memoria.py`, `tokens_memoria.py`, `grupos_memoria.py` | Implementan los repositorios en MongoDB y en memoria. |
| Servicios externos | `back/externos/` | `brevo.py`, `correo_simulado.py`, `oauth2.py`, `github.py`, `google.py` | Correo (Brevo o simulado) y proveedores de OAuth (GitHub y Google, sobre una base común). |

## Frontend

| Capa | Carpeta | Archivos | Responsabilidad |
|---|---|---|---|
| Presentación (GUI) | `front/gui/` | `index.html`, `vista.js`, `estilos.css`, `fuentes/` | Pantallas y eventos; recibe las funciones del controlador en `vista.enlazar`. |
| Controlador | `front/controlador/` | `controlador.js`, `dinero.js` | Une la GUI con el cliente de comunicación. |
| Comunicación | `front/com/` | `clienteApi.js` | Único archivo que hace `fetch`. |

## Fronteras entre capas

Las reglas que se comprueban automáticamente están en `tests/test_arquitectura.py` (6 pruebas, según un análisis de texto de los archivos):

- La lógica no importa `fastapi`, `starlette`, `pymongo`, `httpx`, `back.api`, `back.datos` ni `back.externos`.
- Los servicios externos no importan `back.api` ni `back.datos`.
- La API solo importa `back.datos` en `back/api/dependencias.py`.
- La GUI no llama a `fetch(` ni referencia `/com/` ni `/controlador/`.
- El controlador no usa `document.` ni `fetch(`.
- La comunicación no usa `document.` ni referencia `/gui/` ni `/controlador/`.

Cómo se cumplen en el código:

- La lógica define los contratos: `RepositorioUsuarios` (`back/logica/repositorio.py`), `RepositorioSesiones` (`back/logica/sesiones.py`), `RepositorioTokens` (`back/logica/tokens.py`), `RepositorioGrupos` (`back/logica/repositorio_grupos.py`) `EnviadorCorreo` (`back/logica/correo.py`) y `ProveedorOAuth` (`back/logica/oauth.py`). Las implementan `back/datos/` y `back/externos/`.
- `back/api/dependencias.py` es el sitio donde se decide qué implementación se usa: MongoDB si hay cadena de conexión y memoria si no; Brevo si hay clave y remitente y el enviador simulado si no.
- Las reglas de permisos (administrador, propietario, miembro del grupo) están en la lógica. La API solo traduce los errores a códigos HTTP.
- OAuth: la lógica define el contrato `ProveedorOAuth` y solo recibe un email ya verificado; los proveedores concretos están en `back/externos/` y `back/api/dependencias.py` los registra en `PROVEEDORES_OAUTH`. Antes del commit `9b45608`, `ProveedorGitHub` no tenía contrato (ver [decisiones.md](decisiones.md), D-17).

## Endpoints

"Con sesión" significa cookie de sesión válida. Los permisos se aplican en el servidor.

| Método | Ruta | Quién puede |
|---|---|---|
| GET | `/` | Cualquiera (devuelve la página principal). |
| GET | `/health` | Cualquiera. |
| POST | `/usuarios` | Cualquiera (registro; siempre rol usuario). |
| GET | `/usuarios` | Solo administrador. |
| GET | `/usuarios/{id_usuario}/activo` | Solo administrador. |
| DELETE | `/usuarios/{id_usuario}` | Administrador, a cualquiera; usuario normal, solo a sí mismo. |
| POST | `/auth/login` | Cualquiera (cuenta confirmada). |
| POST | `/auth/logout` | Cualquiera; si hay cookie, invalida la sesión en el servidor. |
| GET | `/auth/sesion` | Con sesión. |
| POST | `/auth/confirmar` | Cualquiera con un token de confirmación válido. |
| POST | `/auth/reenviar-confirmacion` | Cualquiera; misma respuesta exista o no la cuenta. |
| GET | `/auth/{proveedor}/login` | Cualquiera; inicia el flujo OAuth. `proveedor` es `github` o `google`; otro valor da 404. |
| GET | `/auth/{proveedor}/callback` | Cualquiera; exige que el `state` coincida con la cookie de ese proveedor. |
| POST | `/grupos` | Con sesión. |
| GET | `/grupos` | Con sesión (solo ve sus grupos). |
| GET | `/grupos/{grupo_id}` | Miembros del grupo. |
| POST | `/grupos/{grupo_id}/miembros` | Miembros del grupo. |
| POST | `/grupos/{grupo_id}/gastos` | Miembros del grupo. |
| DELETE | `/grupos/{grupo_id}/gastos/{gasto_id}` | Quien registró el gasto o quien creó el grupo. |
| POST | `/grupos/{grupo_id}/liquidaciones` | Quien paga o quien cobra. |
| POST | `/grupos/{grupo_id}/recordatorios` | Quien cobra (el recordatorio es a quien le debe). |

Además, `/front/…` sirve los archivos estáticos y FastAPI genera la documentación interactiva en `/docs`. Las rutas de `/grupos` pertenecen al Sprint 2 (ver [sprint-2.md](sprint-2.md) y [decisiones.md](decisiones.md), D-14). Desde el PR #41 (Sprint 3), `GET /grupos/{grupo_id}` incluye el estado de la cuenta de cada miembro, y el formulario de gasto solo ofrece las cuentas activas. Las mejoras de arquitectura previstas están en [D-27](decisiones.md).

## Errores HTTP

Toda respuesta de error tiene el formato `{"error": "mensaje"}` y los fallos internos no exponen detalles (`back/api/errores.py`).

| Código | Cuándo |
|---|---|
| 400 | Datos no válidos o token de confirmación no válido. |
| 401 | Credenciales incorrectas o falta de sesión. |
| 403 | Falta de permisos o cuenta no disponible (pendiente o eliminada). |
| 404 | Usuario o grupo no encontrado (para un grupo, el mismo error si no existe o no eres miembro) o proveedor de OAuth desconocido. |
| 409 | Email ya registrado o persona que ya está en el grupo. |
| 422 | Faltan datos o no son válidos en la petición. |
| 503 | No se pudo enviar el correo. |
| 500 | Error inesperado; el detalle queda solo en el log del servidor. |

Los fallos del flujo OAuth no devuelven JSON: redirigen a `/?error=<código>` con un código fijo (`oauth_cancelado`, `oauth_fallo`, `oauth_sin_email`, `cuenta_eliminada` u `oauth_no_configurado`) que el frontend traduce a un mensaje (`front/controlador/controlador.js`).

## Variables de entorno

Solo nombres, tal como figuran en `.env.example` (15): `MONGODB_URI`, `MONGODB_DB`, `CONFIRMAR_AUTOMATICAMENTE`, `COOKIE_SEGURA`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `LOG_LEVEL`, `BASE_URL`, `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `BREVO_API_KEY`, `MAIL_REMITENTE`, `MAIL_NOMBRE`. Para qué sirve cada una: tabla de variables del [README](../README.md).
