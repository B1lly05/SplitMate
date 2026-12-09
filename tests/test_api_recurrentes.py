"""Gastos recurrentes a través de la API."""
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from back.api.dependencias import get_auth, get_grupos, get_servicio
from back.datos.grupos_memoria import RepositorioGruposMemoria
from back.datos.memoria import RepositorioMemoria
from back.datos.sesiones_memoria import RepositorioSesionesMemoria
from back.externos.correo_simulado import EnviadorSimulado
from back.logica.auth import ServicioAuth
from back.logica.grupos import ServicioGrupos
from back.logica.servicio import ServicioUsuarios
from back.main import app

CLAVE = "clave-segura-1"
HOY = date(2026, 11, 16)


@pytest.fixture
def entorno():
    # Reloj fijo: las pruebas no dependen del día en que se ejecutan
    reloj = lambda: datetime(2026, 11, 16, 12, 0, tzinfo=timezone.utc)  # noqa: E731
    usuarios = ServicioUsuarios(RepositorioMemoria(), True)
    auth = ServicioAuth(usuarios, RepositorioSesionesMemoria())
    grupos = ServicioGrupos(RepositorioGruposMemoria(), usuarios, EnviadorSimulado(),
                            "https://splitmate.ejemplo.com", reloj=reloj)
    app.dependency_overrides[get_servicio] = lambda: usuarios
    app.dependency_overrides[get_auth] = lambda: auth
    app.dependency_overrides[get_grupos] = lambda: grupos
    yield usuarios
    app.dependency_overrides.clear()


def _entrar(usuarios, email):
    usuario = usuarios.registrar(email, CLAVE)
    cliente = TestClient(app)
    assert cliente.post("/auth/login", json={"email": email, "password": CLAVE}).status_code == 200
    return cliente, usuario.id


def _piso(usuarios):
    ana, a = _entrar(usuarios, "ana@ejemplo.com")
    beto, b = _entrar(usuarios, "beto@ejemplo.com")
    gid = ana.post("/grupos", json={"nombre": "Piso"}).json()["id"]
    ana.post(f"/grupos/{gid}/miembros", json={"email": "beto@ejemplo.com"})
    return ana, beto, a, b, gid


def _cuerpo(a, b, **cambios):
    return {"concepto": "Internet", "importe": 4000, "pagador_id": a, "participantes": [a, b],
            "frecuencia": "mensual", "inicio": HOY.isoformat(), **cambios}


def test_crear_un_gasto_recurrente_por_api(entorno):
    ana, _, a, b, gid = _piso(entorno)
    r = ana.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(a, b))
    assert r.status_code == 201
    rid = r.json()["id"]
    d = ana.get(f"/grupos/{gid}").json()
    assert d["recurrentes"] == [{
        "id": rid, "concepto": "Internet", "importe": 4000, "pagador_id": a,
        "participantes": [a, b], "pesos": {}, "frecuencia": "mensual",
        "inicio": "2026-11-16", "proxima": "2026-12-16", "creado_por": a,
    }]
    # El de hoy ya está entre los gastos, marcado como generado
    assert [(g["concepto"], g["recurrente_id"]) for g in d["gastos"]] == [("Internet", rid)]
    assert {s["usuario_id"]: s["saldo"] for s in d["saldos"]} == {a: 2000, b: -2000}


def test_los_gastos_normales_no_tienen_recurrente(entorno):
    ana, _, a, b, gid = _piso(entorno)
    ana.post(f"/grupos/{gid}/gastos", json={
        "concepto": "Cena", "importe": 1000, "pagador_id": a, "participantes": [a, b]})
    gasto = ana.get(f"/grupos/{gid}").json()["gastos"][0]
    assert gasto["recurrente_id"] is None


def test_un_recurrente_futuro_aun_no_crea_gastos(entorno):
    ana, _, a, b, gid = _piso(entorno)
    manana = (HOY + timedelta(days=1)).isoformat()
    ana.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(a, b, frecuencia="semanal", inicio=manana))
    d = ana.get(f"/grupos/{gid}").json()
    assert d["gastos"] == [] and d["recurrentes"][0]["proxima"] == manana


@pytest.mark.parametrize("cambios", [
    {"frecuencia": "diaria"},
    {"inicio": "2020-01-01"},
    {"importe": 0},
    {"participantes": []},
])
def test_datos_no_validos_devuelven_400(entorno, cambios):
    ana, _, a, b, gid = _piso(entorno)
    r = ana.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(a, b, **cambios))
    assert r.status_code == 400 and "error" in r.json()


@pytest.mark.parametrize("cambios", [{"inicio": "31/12/2026"}, {"inicio": "mañana"},
                                     {"importe": 12.5}])
def test_formato_no_valido_devuelve_422_con_el_formato_de_error(entorno, cambios):
    ana, _, a, b, gid = _piso(entorno)
    r = ana.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(a, b, **cambios))
    assert r.status_code == 422 and "error" in r.json()


def test_dejar_de_repetir_por_api(entorno):
    ana, beto, a, b, gid = _piso(entorno)
    rid = ana.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(a, b)).json()["id"]
    assert beto.delete(f"/grupos/{gid}/recurrentes/{rid}").status_code == 403
    assert ana.delete(f"/grupos/{gid}/recurrentes/{rid}").status_code == 204
    d = ana.get(f"/grupos/{gid}").json()
    assert d["recurrentes"] == [] and len(d["gastos"]) == 1


def test_quien_no_es_miembro_recibe_404(entorno):
    ana, _, a, b, gid = _piso(entorno)
    rid = ana.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(a, b)).json()["id"]
    carla, c = _entrar(entorno, "carla@ejemplo.com")
    assert carla.post(f"/grupos/{gid}/recurrentes", json=_cuerpo(c, c)).status_code == 404
    assert carla.delete(f"/grupos/{gid}/recurrentes/{rid}").status_code == 404


def test_las_rutas_de_recurrentes_exigen_sesion(entorno):
    anonimo = TestClient(app)
    assert anonimo.post("/grupos/1/recurrentes", json=_cuerpo(1, 1)).status_code == 401
    assert anonimo.delete("/grupos/1/recurrentes/1").status_code == 401
