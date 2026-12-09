// CAPA DE COMUNICACIÓN: es la única que habla con el servidor.
// No conoce la interfaz ni toca la pantalla.

export class ErrorApi extends Error {
  constructor(mensaje, estado) {
    super(mensaje);
    this.estado = estado;
  }
}

function mensajeDeError(datos, estado) {
  if (datos && datos.error) return datos.error;
  if (estado === 422) return "Faltan datos o no son válidos.";
  if (estado >= 500) {
    return "El servidor no está disponible ahora mismo. Inténtalo de nuevo en unos segundos.";
  }
  return "Ha ocurrido un error inesperado.";
}

async function peticion(metodo, ruta, cuerpo) {
  const opciones = { method: metodo, credentials: "same-origin", headers: {} };
  if (cuerpo !== undefined) {
    opciones.headers["Content-Type"] = "application/json";
    opciones.body = JSON.stringify(cuerpo);
  }

  let respuesta;
  try {
    respuesta = await fetch(ruta, opciones);
  } catch {
    throw new ErrorApi("No se pudo conectar con el servidor. Inténtalo de nuevo.", 0);
  }

  if (respuesta.status === 204) return null;

  let datos = null;
  try {
    datos = await respuesta.json();
  } catch {
    // respuesta sin cuerpo JSON
  }
  if (!respuesta.ok) {
    throw new ErrorApi(mensajeDeError(datos, respuesta.status), respuesta.status);
  }
  return datos;
}

export const registrar = (email, password) =>
  peticion("POST", "/usuarios", { email, password });

export const iniciarSesion = (email, password) =>
  peticion("POST", "/auth/login", { email, password });

export const cerrarSesion = () => peticion("POST", "/auth/logout");

export const sesionActual = () => peticion("GET", "/auth/sesion");

export const listarUsuarios = () => peticion("GET", "/usuarios");

export const usuarioActivo = (id) => peticion("GET", `/usuarios/${id}/activo`);

export const eliminarUsuario = (id) => peticion("DELETE", `/usuarios/${id}`);

export const confirmarCuenta = (token) =>
  peticion("POST", "/auth/confirmar", { token });

export const reenviarConfirmacion = (email) =>
  peticion("POST", "/auth/reenviar-confirmacion", { email });

export const listarGrupos = () => peticion("GET", "/grupos");

export const crearGrupo = (nombre) => peticion("POST", "/grupos", { nombre });

export const obtenerGrupo = (id) => peticion("GET", `/grupos/${id}`);

export const anadirMiembro = (id, email) =>
  peticion("POST", `/grupos/${id}/miembros`, { email });

export const crearGasto = (id, gasto) => peticion("POST", `/grupos/${id}/gastos`, gasto);

export const eliminarGasto = (id, gastoId) =>
  peticion("DELETE", `/grupos/${id}/gastos/${gastoId}`);

export const crearRecurrente = (id, recurrente) =>
  peticion("POST", `/grupos/${id}/recurrentes`, recurrente);

export const eliminarRecurrente = (id, recurrenteId) =>
  peticion("DELETE", `/grupos/${id}/recurrentes/${recurrenteId}`);

export const crearLiquidacion = (id, pago) =>
  peticion("POST", `/grupos/${id}/liquidaciones`, pago);

export const recordarPago = (id, deudorId) =>
  peticion("POST", `/grupos/${id}/recordatorios`, { deudor_id: deudorId });
