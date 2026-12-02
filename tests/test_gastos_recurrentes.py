"""Gastos recurrentes: fechas, generación automática, permisos y validaciones."""
import random
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone

import mongomock
import pytest

from back.datos.grupos_memoria import RepositorioGruposMemoria
from back.datos.memoria import RepositorioMemoria
from back.datos.mongo import RepositorioGruposMongo, RepositorioUsuariosMongo
from back.externos.correo_simulado import EnviadorSimulado
from back.logica.errores import DatosInvalidos, GrupoNoEncontrado, NoAutorizado
from back.logica.grupos import MAX_GENERADOS_POR_VEZ, MAX_RECURRENTES, ServicioGrupos
from back.logica.modelos import Frecuencia
from back.logica.recurrencia import fecha_de_ocurrencia, sumar_meses
from back.logica.servicio import ServicioUsuarios

BASE = "https://splitmate.ejemplo.com"
HOY = date(2026, 11, 16)


# ============================ cálculo de fechas ====================================
@pytest.mark.parametrize("inicio, meses, esperada", [
    (date(2026, 1, 15), 1, date(2026, 2, 15)),
    (date(2027, 1, 31), 1, date(2027, 2, 28)),   # febrero no tiene 31
    (date(2028, 1, 31), 1, date(2028, 2, 29)),   # año bisiesto
    (date(2026, 1, 31), 2, date(2026, 3, 31)),   # vuelve al 31 después de febrero
    (date(2026, 1, 31), 3, date(2026, 4, 30)),
    (date(2026, 12, 5), 1, date(2027, 1, 5)),    # cambio de año
    (date(2026, 11, 30), 14, date(2028, 1, 30)),
])
def test_sumar_meses(inicio, meses, esperada):
    assert sumar_meses(inicio, meses) == esperada


def test_propiedad_sumar_meses_cae_en_el_mes_correcto_y_nunca_se_pasa_del_dia():
    azar = random.Random(7)
    for _ in range(2000):
        inicio = date(2020, 1, 1) + timedelta(days=azar.randrange(3650))
        meses = azar.randrange(0, 60)
        fecha = sumar_meses(inicio, meses)
        assert (fecha.year * 12 + fecha.month) - (inicio.year * 12 + inicio.month) == meses
        assert fecha.day == min(inicio.day, monthrange(fecha.year, fecha.month)[1])


def test_las_fechas_semanales_van_de_siete_en_siete_dias():
    inicio = date(2026, 12, 28)
    fechas = [fecha_de_ocurrencia(inicio, Frecuencia.SEMANAL, n) for n in range(4)]
    assert fechas == [date(2026, 12, 28), date(2027, 1, 4), date(2027, 1, 11), date(2027, 1, 18)]


def test_la_primera_ocurrencia_es_el_propio_inicio():
    for frecuencia in Frecuencia:
        assert fecha_de_ocurrencia(HOY, frecuencia, 0) == HOY


# ============================ servicio ============================================
class Reloj:
    def __init__(self):
        self.ahora = datetime(HOY.year, HOY.month, HOY.day, 12, 0, tzinfo=timezone.utc)

    def __call__(self):
        return self.ahora

    def avanzar(self, **t):
        self.ahora += timedelta(**t)

    def ir_a(self, dia: date):
        self.ahora = datetime(dia.year, dia.month, dia.day, 9, 0, tzinfo=timezone.utc)


@pytest.fixture(params=["memoria", "mongo"])
def pila(request):
    reloj = Reloj()
    if request.param == "memoria":
        usuarios = ServicioUsuarios(RepositorioMemoria(), True)
        repo = RepositorioGruposMemoria()
    else:
        base = mongomock.MongoClient()["pruebas"]
        usuarios = ServicioUsuarios(RepositorioUsuariosMongo(base), True)
        repo = RepositorioGruposMongo(base)
    servicio = ServicioGrupos(repo, usuarios, EnviadorSimulado(), BASE, reloj=reloj)
    gente = {n: usuarios.registrar(f"{n}@ejemplo.com", "clave-segura-1")
             for n in ("ana", "beto", "carla")}
    grupo = servicio.crear_grupo(gente["ana"], "Piso")
    servicio.anadir_miembro(gente["ana"], grupo.id, "beto@ejemplo.com")
    return servicio, gente, grupo, reloj, repo


def _alquiler(pila, frecuencia="mensual", inicio=HOY, quien="ana", importe=60000, pesos=None):
    """Ana paga el alquiler (600 €) entre ella y Beto."""
    servicio, gente, grupo, *_ = pila
    a, b = gente["ana"].id, gente["beto"].id
    return servicio.crear_recurrente(gente[quien], grupo.id, "Alquiler", importe, a, [a, b],
                                     pesos, frecuencia, inicio)


def _detalle(pila):
    servicio, gente, grupo, *_ = pila
    return servicio.detalle(gente["ana"], grupo.id)


def test_si_empieza_hoy_el_primer_gasto_se_crea_en_el_momento(pila):
    _, gente, *_ = pila
    recurrente = _alquiler(pila)
    d = _detalle(pila)
    assert len(d.gastos) == 1
    gasto = d.gastos[0]
    assert (gasto.concepto, gasto.importe, gasto.recurrente_id) == ("Alquiler", 60000, recurrente.id)
    assert gasto.fecha.startswith(HOY.isoformat())
    assert d.saldos == {gente["ana"].id: 30000, gente["beto"].id: -30000}


def test_si_empieza_mas_adelante_no_se_crea_nada_hasta_ese_dia(pila):
    reloj = pila[3]
    _alquiler(pila, inicio=HOY + timedelta(days=5))
    assert _detalle(pila).gastos == []
    reloj.ir_a(HOY + timedelta(days=4))
    assert _detalle(pila).gastos == []
    reloj.ir_a(HOY + timedelta(days=5))
    assert len(_detalle(pila).gastos) == 1


def test_consultar_varias_veces_no_duplica_los_gastos(pila):
    _alquiler(pila)
    for _ in range(3):
        assert len(_detalle(pila).gastos) == 1


def test_semanal_se_pone_al_dia_aunque_nadie_abra_el_grupo(pila):
    reloj = pila[3]
    _alquiler(pila, frecuencia="semanal", importe=2000)
    reloj.avanzar(weeks=3)
    fechas = sorted(g.fecha[:10] for g in _detalle(pila).gastos)
    assert fechas == [(HOY + timedelta(weeks=n)).isoformat() for n in range(4)]


def test_mensual_respeta_el_dia_y_lo_ajusta_en_los_meses_cortos(pila):
    reloj = pila[3]
    _alquiler(pila, inicio=date(2026, 11, 30))
    reloj.ir_a(date(2027, 3, 1))
    d = _detalle(pila)
    assert sorted(g.fecha[:10] for g in d.gastos) == [
        "2026-11-30", "2026-12-30", "2027-01-30", "2027-02-28"]
    assert d.recurrentes[0].generados == 4


def test_se_puede_empezar_en_una_fecha_pasada_y_se_crean_las_que_faltan(pila):
    _alquiler(pila, frecuencia="semanal", inicio=HOY - timedelta(days=14), importe=1000)
    assert len(_detalle(pila).gastos) == 3   # hace 14 días, hace 7 y hoy


def test_el_gasto_generado_conserva_las_partes_y_el_pagador(pila):
    _, gente, *_ = pila
    a, b = gente["ana"].id, gente["beto"].id
    _alquiler(pila, importe=3000, pesos={a: 1, b: 2})
    gasto = _detalle(pila).gastos[0]
    assert gasto.pesos == {b: 2} and gasto.pagador_id == a and gasto.creado_por == a
    assert _detalle(pila).saldos == {a: 2000, b: -2000}


def test_tras_mucho_tiempo_se_generan_por_tandas_y_al_final_estan_todos(pila):
    reloj = pila[3]
    _alquiler(pila, frecuencia="semanal", importe=100)
    reloj.avanzar(weeks=MAX_GENERADOS_POR_VEZ + 9)   # quedan pendientes MAX + 9 semanas
    # El de hoy se creó al programarlo; luego hay un tope por petición
    assert len(_detalle(pila).gastos) == 1 + MAX_GENERADOS_POR_VEZ
    assert len(_detalle(pila).gastos) == MAX_GENERADOS_POR_VEZ + 10


def test_la_actividad_registra_la_programacion_y_cada_gasto_generado(pila):
    reloj = pila[3]
    _, gente, *_ = pila
    _alquiler(pila, inicio=HOY + timedelta(days=1))
    reloj.avanzar(days=1)
    actividad = _detalle(pila).actividad
    assert [e.tipo for e in actividad[:2]] == ["gasto_generado", "recurrente_creado"]
    assert actividad[1].datos == {"concepto": "Alquiler", "importe": 60000, "frecuencia": "mensual"}
    assert actividad[0].usuario_id == gente["ana"].id


def test_el_recordatorio_cuenta_los_gastos_que_tocan_hoy(pila):
    servicio, gente, grupo, reloj, _ = pila
    _alquiler(pila, inicio=HOY + timedelta(days=2), importe=3000)
    reloj.avanzar(days=2)
    # Nadie ha abierto el grupo, pero la deuda de hoy ya cuenta
    assert servicio.recordar(gente["ana"], grupo.id, gente["beto"].id) == 1500


# --------------------------- dejar de repetir -------------------------------------
def test_dejar_de_repetir_conserva_los_gastos_ya_creados_y_no_crea_mas(pila):
    servicio, gente, grupo, reloj, _ = pila
    recurrente = _alquiler(pila)
    servicio.eliminar_recurrente(gente["ana"], grupo.id, recurrente.id)
    reloj.avanzar(days=70)
    d = _detalle(pila)
    assert len(d.gastos) == 1 and d.recurrentes == []
    assert d.actividad[0].tipo == "recurrente_eliminado"


def test_borrar_un_gasto_generado_no_lo_vuelve_a_crear(pila):
    servicio, gente, grupo, *_ = pila
    _alquiler(pila)
    gasto = _detalle(pila).gastos[0]
    servicio.eliminar_gasto(gente["ana"], grupo.id, gasto.id)
    assert _detalle(pila).gastos == []


def test_solo_quien_lo_creo_o_el_creador_del_grupo_puede_quitarlo(pila):
    servicio, gente, grupo, *_ = pila
    de_ana = _alquiler(pila)
    de_beto = _alquiler(pila, quien="beto")
    with pytest.raises(NoAutorizado):
        servicio.eliminar_recurrente(gente["beto"], grupo.id, de_ana.id)
    servicio.eliminar_recurrente(gente["ana"], grupo.id, de_beto.id)   # Ana creó el grupo
    servicio.eliminar_recurrente(gente["ana"], grupo.id, de_ana.id)
    assert _detalle(pila).recurrentes == []


def test_no_se_puede_quitar_un_recurrente_de_otro_grupo(pila):
    servicio, gente, grupo, *_ = pila
    recurrente = _alquiler(pila)
    otro = servicio.crear_grupo(gente["ana"], "Otro")
    with pytest.raises(DatosInvalidos):
        servicio.eliminar_recurrente(gente["ana"], otro.id, recurrente.id)
    with pytest.raises(DatosInvalidos):
        servicio.eliminar_recurrente(gente["ana"], grupo.id, 999)


def test_quien_no_es_miembro_no_puede_crear_ni_quitar(pila):
    servicio, gente, grupo, *_ = pila
    recurrente = _alquiler(pila)
    c = gente["carla"].id
    with pytest.raises(GrupoNoEncontrado):
        servicio.crear_recurrente(gente["carla"], grupo.id, "Luz", 100, c, [c], None,
                                  "mensual", HOY)
    with pytest.raises(GrupoNoEncontrado):
        servicio.eliminar_recurrente(gente["carla"], grupo.id, recurrente.id)


# ------------------------------ validaciones --------------------------------------
@pytest.mark.parametrize("frecuencia", ["diaria", "anual", "", "MENSUAL"])
def test_una_frecuencia_desconocida_se_rechaza(pila, frecuencia):
    with pytest.raises(DatosInvalidos):
        _alquiler(pila, frecuencia=frecuencia)


@pytest.mark.parametrize("dias", [-32, -400, 367, 2000])
def test_la_primera_fecha_no_puede_estar_demasiado_lejos(pila, dias):
    with pytest.raises(DatosInvalidos):
        _alquiler(pila, inicio=HOY + timedelta(days=dias))


@pytest.mark.parametrize("dias", [-31, 0, 1, 366])
def test_la_primera_fecha_dentro_del_margen_se_acepta(pila, dias):
    _alquiler(pila, inicio=HOY + timedelta(days=dias))


def test_aplica_las_mismas_reglas_que_un_gasto_normal(pila):
    servicio, gente, grupo, *_ = pila
    a, c = gente["ana"].id, gente["carla"].id
    casos = [
        ("", 100, a, [a], None),           # sin concepto
        ("Luz", 0, a, [a], None),          # importe 0
        ("Luz", 100, c, [a], None),        # paga alguien de fuera
        ("Luz", 100, a, [a, c], None),     # participa alguien de fuera
        ("Luz", 100, a, [], None),         # sin participantes
        ("Luz", 100, a, [a], {a: 11}),     # partes fuera de rango
    ]
    for concepto, importe, pagador, participantes, pesos in casos:
        with pytest.raises(DatosInvalidos):
            servicio.crear_recurrente(gente["ana"], grupo.id, concepto, importe, pagador,
                                      participantes, pesos, "mensual", HOY)
    assert _detalle(pila).recurrentes == []


def test_un_grupo_tiene_un_maximo_de_recurrentes(pila):
    for _ in range(MAX_RECURRENTES):
        _alquiler(pila, inicio=HOY + timedelta(days=10))
    with pytest.raises(DatosInvalidos):
        _alquiler(pila, inicio=HOY + timedelta(days=10))


# ------------------------------ repositorio ----------------------------------------
def test_avanzar_solo_funciona_una_vez_por_fecha(pila):
    """Si dos peticiones intentan generar la misma fecha a la vez, solo gana una."""
    repo = pila[4]
    recurrente = _alquiler(pila, inicio=HOY + timedelta(days=3))
    assert repo.avanzar_recurrente(recurrente.id, 0) is True
    assert repo.avanzar_recurrente(recurrente.id, 0) is False
    assert repo.obtener_recurrente(recurrente.id).generados == 1
    assert repo.avanzar_recurrente(999, 0) is False


def test_el_recurrente_se_guarda_y_se_lee_tal_cual(pila):
    repo, (a, b) = pila[4], (pila[1]["ana"].id, pila[1]["beto"].id)
    recurrente = _alquiler(pila, frecuencia="semanal", inicio=HOY + timedelta(days=3),
                           pesos={a: 3, b: 1})
    leido = repo.obtener_recurrente(recurrente.id)
    assert leido == recurrente
    assert leido.frecuencia is Frecuencia.SEMANAL and leido.pesos == {a: 3}
    assert leido.inicio == (HOY + timedelta(days=3)).isoformat()
