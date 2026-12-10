import os
import re
from threading import RLock
from urllib.parse import urlparse
from uuid import uuid4

import mongomock
import pytest
from pymongo import MongoClient

# Por defecto no se conecta a bases reales, aunque exista un .env. La integración
# opcional de abajo solo admite un servidor local explícito y bases de prueba nuevas.
os.environ["MONGODB_URI"] = ""
os.environ["CONFIRMAR_AUTOMATICAMENTE"] = ""
os.environ["COOKIE_SEGURA"] = ""
os.environ["GITHUB_CLIENT_ID"] = ""
os.environ["GITHUB_CLIENT_SECRET"] = ""
os.environ["GOOGLE_CLIENT_ID"] = ""
os.environ["GOOGLE_CLIENT_SECRET"] = ""
os.environ["BASE_URL"] = ""
os.environ["BREVO_API_KEY"] = ""
os.environ["MAIL_REMITENTE"] = ""


@pytest.fixture
def mongo_grupos():
    """mongomock para las reglas; URI local explícita para probar transacciones reales."""
    uri = os.environ.get("SPLITMATE_TEST_MONGO_URI")
    if uri:
        destino = urlparse(uri)
        assert destino.scheme == "mongodb" and re.fullmatch(
            r"(?:127\.0\.0\.1|localhost)(?::[0-9]+)?", destino.netloc)
        assert destino.username is None and destino.password is None
        cliente = MongoClient(uri, directConnection=True, serverSelectionTimeoutMS=5000)
        nombre = f"splitmate_issue42_{uuid4().hex}"
        try:
            yield cliente[nombre], None
        finally:
            try:
                cliente.drop_database(nombre)
            finally:
                cliente.close()
        return

    # mongomock no implementa sesiones. Este doble serializa, pero no acredita
    # rollback ni aislamiento del motor: eso se comprueba con el replica set local.
    bloqueo = RLock()

    class SesionSimulada:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def with_transaction(self, operacion, **opciones):
            with bloqueo:
                return operacion(None)

    yield mongomock.MongoClient()["pruebas"], SesionSimulada
