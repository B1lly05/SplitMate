// Ejecuta los módulos reales sin navegador ni dependencias JavaScript externas.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const { test } = require('node:test');

const raiz = path.resolve(__dirname, '..');
const usuario = { id: 1, email: 'ana@example.test', rol: 'usuario', estado: 'activo' };
const grupo = {
  id: 7, miembros: [usuario, { id: 2, email: 'beto@example.test' }],
};
const conflicto = (confirmacion, importe) => ({ status: 409, datos: {
  error: 'Hay pagos posteriores. Los pagos se conservarán.', confirmacion,
  saldos: [{ usuario_id: 1, saldo: -importe }, { usuario_id: 2, saldo: importe }],
} });

async function preparar(respuestas, decisiones) {
  const llamadas = [], preguntas = [], mensajes = [], ocupaciones = [], detalles = [];
  const contexto = vm.createContext({ window: { confirm: texto => {
    preguntas.push(texto);
    assert.ok(decisiones.length, 'No debe pedir confirmaciones adicionales');
    return decisiones.shift();
  } } });
  contexto.fetch = async (ruta, opciones) => {
    llamadas.push({ ruta, ...opciones });
    let respuesta;
    if (opciones.method === 'DELETE') {
      assert.ok(respuestas.length, 'No debe reintentar sin confirmación');
      respuesta = respuestas.shift();
    } else if (ruta === '/auth/sesion' || ruta === '/auth/login') {
      respuesta = { status: 200, datos: usuario };
    } else if (ruta === '/grupos') {
      respuesta = { status: 200, datos: [grupo] };
    } else if (ruta === '/grupos/7') {
      respuesta = { status: 200, datos: grupo };
    } else throw new Error(`Ruta inesperada: ${ruta}`);
    return { status: respuesta.status, ok: respuesta.status < 400,
      json: async () => respuesta.datos };
  };
  const modulo = fichero => new vm.SourceTextModule(
    fs.readFileSync(path.join(raiz, fichero), 'utf8'), { context: contexto, identifier: fichero });
  const vistaReal = modulo('front/gui/vista.js');
  await vistaReal.link(() => { throw new Error('Importación inesperada en la vista'); });
  await vistaReal.evaluate();
  let eventos;
  const funciones = {
    enlazar: handlers => { eventos = handlers; },
    leerErrorDeUrl: () => null, leerTokenConfirmacion: () => null,
    ocupado: valor => ocupaciones.push(valor),
    mostrarMensaje: (...args) => mensajes.push(args),
    mostrarGrupo: (...args) => detalles.push(args),
    confirmar: vistaReal.namespace.confirmar,
    confirmarBorradoGasto: vistaReal.namespace.confirmarBorradoGasto,
  };
  const vista = new vm.SyntheticModule(Object.keys(vistaReal.namespace), function () {
    for (const nombre of Object.keys(vistaReal.namespace)) {
      this.setExport(nombre, funciones[nombre] || (() => {}));
    }
  }, { context: contexto });
  const api = modulo('front/com/clienteApi.js');
  const dinero = modulo('front/controlador/dinero.js');
  const controlador = modulo('front/controlador/controlador.js');
  await controlador.link(spec => spec.includes('clienteApi') ? api : spec.includes('vista') ? vista : dinero);
  await controlador.evaluate();
  await new Promise(resolve => setImmediate(resolve));
  await eventos.alAbrirGrupo(7);
  llamadas.length = detalles.length = ocupaciones.length = 0;
  return { eventos, llamadas, preguntas, mensajes, ocupaciones, detalles };
}

test('cancelar la primera confirmación no envía peticiones', async () => {
  const p = await preparar([], [false]);
  await p.eventos.alEliminarGasto(9);
  assert.equal(p.llamadas.length, 0);
  assert.deepEqual(p.ocupaciones, [true, false]);
});

test('el borrado habitual conserva DELETE sin cuerpo y recarga el detalle', async () => {
  const p = await preparar([{ status: 204 }], [true]);
  await p.eventos.alEliminarGasto(9);
  assert.deepEqual(p.llamadas.map(c => c.method), ['DELETE', 'GET']);
  assert.equal(p.llamadas[0].body, undefined);
  assert.equal(p.detalles.length, 1);
  assert.deepEqual(p.mensajes, [['grupo', 'Gasto eliminado.', 'ok']]);
});

test('cancelar el aviso económico no envía una segunda eliminación ni recarga', async () => {
  const p = await preparar([conflicto('estado-a', 1000)], [true, false]);
  await p.eventos.alEliminarGasto(9);
  assert.equal(p.llamadas.length, 1);
  assert.equal(p.detalles.length, 0);
  assert.equal(p.mensajes.length, 0);
  const texto = p.preguntas[1].replace(/\s/g, ' ');
  assert.match(texto, /ana: deberá 10,00 €/);
  assert.match(texto, /beto: se le deberán 10,00 €/);
  assert.match(texto, /conservando los pagos/);
});

test('aceptar envía la huella del aviso y actualiza el detalle solo tras el éxito', async () => {
  const p = await preparar([conflicto('estado-a', 1000), { status: 204 }], [true, true]);
  await p.eventos.alEliminarGasto(9);
  assert.deepEqual(p.llamadas.map(c => c.method), ['DELETE', 'DELETE', 'GET']);
  assert.deepEqual(JSON.parse(p.llamadas[1].body), { confirmacion: 'estado-a' });
  assert.equal(p.llamadas[1].headers['Content-Type'], 'application/json');
  assert.equal(p.detalles.length, 1);
});

test('un nuevo 409 vuelve a mostrar los saldos y permite cancelar', async () => {
  const p = await preparar([conflicto('estado-a', 400), conflicto('estado-b', 1000)],
    [true, true, false]);
  await p.eventos.alEliminarGasto(9);
  assert.equal(p.llamadas.length, 2);
  assert.match(p.preguntas[1], /4,00/);
  assert.match(p.preguntas[2], /10,00/);
  assert.equal(p.detalles.length, 0);
});

test('volver a aceptar utiliza la nueva huella', async () => {
  const p = await preparar([conflicto('estado-a', 400), conflicto('estado-b', 1000),
    { status: 204 }], [true, true, true]);
  await p.eventos.alEliminarGasto(9);
  assert.equal(p.llamadas.length, 4);
  assert.deepEqual(JSON.parse(p.llamadas[2].body), { confirmacion: 'estado-b' });
  assert.equal(p.detalles.length, 1);
});

for (const status of [403, 409, 500]) {
  test(`un error ${status} sin aviso económico no se reintenta`, async () => {
    const p = await preparar([{ status, datos: { error: 'No se puede borrar' } }], [true]);
    await p.eventos.alEliminarGasto(9);
    assert.equal(p.llamadas.length, 1);
    assert.equal(p.preguntas.length, 1);
    assert.deepEqual(p.mensajes, [['grupo', 'No se puede borrar']]);
    assert.deepEqual(p.ocupaciones, [true, false]);
  });
}
