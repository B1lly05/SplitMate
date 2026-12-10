"""Garantías del motor: se ejecutan con un replica set local, nunca con producción."""
import pytest

from back.datos.mongo import RepositorioGruposMongo


def test_un_fallo_al_anotar_revierte_el_borrado_y_toda_la_transaccion(mongo_grupos, monkeypatch):
    base, iniciar_sesion = mongo_grupos
    if iniciar_sesion is not None:
        pytest.skip("El rollback necesita SPLITMATE_TEST_MONGO_URI con un replica set local")
    repo = RepositorioGruposMongo(base)
    grupo = repo.crear_grupo("Prueba", 1)
    gasto = repo.crear_gasto(grupo.id, "Cena", 2000, 1, [1, 2], 1, "2026-12-09T10:00:00+00:00")

    def estado():
        return {nombre: list(base[nombre].find().sort("_id", 1))
                for nombre in base.list_collection_names()}

    antes = estado()
    anotar_original = repo.registrar_actividad

    def anotar_y_fallar(*args, **kwargs):
        anotar_original(*args, **kwargs)
        raise RuntimeError("fallo simulado después de escribir la actividad")

    monkeypatch.setattr(repo, "registrar_actividad", anotar_y_fallar)

    def operacion():
        repo.eliminar_gasto(gasto.id)
        repo.crear_liquidacion(grupo.id, 2, 1, 1000, "2026-12-09T11:00:00+00:00")
        repo.registrar_actividad(grupo.id, 1, "gasto_eliminado", {}, "2026-12-09T12:00:00+00:00")

    with pytest.raises(RuntimeError, match="fallo simulado"):
        repo.ejecutar_en_grupo(grupo.id, operacion)
    assert estado() == antes
    assert repo.obtener_gasto(gasto.id) == gasto
    assert repo._opciones() == {}
