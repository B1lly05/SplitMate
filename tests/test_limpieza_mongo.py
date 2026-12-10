"""La fixture solo elimina su propia base temporal, también al fallar una prueba."""
import conftest
import pytest


@pytest.mark.parametrize("falla_prueba", [False, True])
@pytest.mark.parametrize("falla_limpieza", [False, True])
def test_la_base_temporal_se_limpia_y_el_cliente_siempre_se_cierra(
        monkeypatch, falla_prueba, falla_limpieza):
    eventos = []

    class Cliente:
        def __getitem__(self, nombre):
            eventos.append(("base", nombre))
            return nombre

        def drop_database(self, nombre):
            eventos.append(("drop", nombre))
            if falla_limpieza:
                raise ValueError("fallo al limpiar")

        def close(self):
            eventos.append(("close",))

    monkeypatch.setenv("SPLITMATE_TEST_MONGO_URI", "mongodb://127.0.0.1:27018")
    monkeypatch.setattr(conftest, "MongoClient", lambda *a, **k: Cliente())
    fixture = conftest.mongo_grupos.__wrapped__()
    nombre, sesion = next(fixture)
    assert nombre.startswith("splitmate_issue42_") and len(nombre.rsplit("_", 1)[1]) == 32
    assert sesion is None
    esperado = ValueError if falla_limpieza else RuntimeError if falla_prueba else StopIteration
    with pytest.raises(esperado):
        if falla_prueba:
            fixture.throw(RuntimeError("fallo de la prueba"))
        else:
            next(fixture)
    assert eventos == [("base", nombre), ("drop", nombre), ("close",)]
