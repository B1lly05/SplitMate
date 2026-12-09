"""Implementación de los repositorios sobre MongoDB (capa de acceso a datos)."""
import hashlib
from datetime import timezone
from typing import Optional

from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError

from back.logica.errores import EmailDuplicado
from back.logica.modelos import (
    Actividad, Estado, Frecuencia, Gasto, GastoRecurrente, Grupo, Invitacion, Liquidacion, Rol,
    Usuario,
)
from back.logica.repositorio import RepositorioUsuarios
from back.logica.repositorio_grupos import RepositorioGrupos
from back.logica.sesiones import RepositorioSesiones, Sesion
from back.logica.tokens import RepositorioTokens, TokenConfirmacion


class RepositorioUsuariosMongo(RepositorioUsuarios):
    def __init__(self, base):
        self._usuarios = base["usuarios"]
        self._contadores = base["contadores"]
        # El email es único a nivel de base de datos, aunque la lógica ya lo compruebe
        self._usuarios.create_index("email", unique=True)

    def _siguiente_id(self) -> int:
        doc = self._contadores.find_one_and_update(
            {"_id": "usuarios"},
            {"$inc": {"valor": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return doc["valor"]

    @staticmethod
    def _a_usuario(doc) -> Optional[Usuario]:
        if doc is None:
            return None
        return Usuario(
            id=doc["_id"],
            email=doc["email"],
            rol=Rol(doc["rol"]),
            estado=Estado(doc["estado"]),
            password_hash=doc.get("password_hash"),
        )

    def crear(self, email: str, rol: Rol, estado: Estado,
              password_hash: Optional[str] = None) -> Usuario:
        doc = {
            "_id": self._siguiente_id(),
            "email": email,
            "rol": rol.value,
            "estado": estado.value,
            "password_hash": password_hash,
        }
        try:
            self._usuarios.insert_one(doc)
        except DuplicateKeyError:
            raise EmailDuplicado("Ya existe un usuario con ese email")
        return self._a_usuario(doc)

    def obtener_por_id(self, id: int) -> Optional[Usuario]:
        return self._a_usuario(self._usuarios.find_one({"_id": id}))

    def obtener_por_email(self, email: str) -> Optional[Usuario]:
        return self._a_usuario(self._usuarios.find_one({"email": email}))

    def listar(self) -> list[Usuario]:
        return [self._a_usuario(d) for d in self._usuarios.find().sort("_id", 1)]

    def actualizar(self, usuario: Usuario) -> None:
        self._usuarios.update_one(
            {"_id": usuario.id},
            {"$set": {
                "email": usuario.email,
                "rol": usuario.rol.value,
                "estado": usuario.estado.value,
                "password_hash": usuario.password_hash,
            }},
        )


def _clave(token: str) -> str:
    # Se guarda solo el hash del token: si se filtrara la base de datos,
    # las sesiones activas no se podrían reutilizar.
    return hashlib.sha256(token.encode()).hexdigest()


class RepositorioSesionesMongo(RepositorioSesiones):
    def __init__(self, base):
        self._sesiones = base["sesiones"]
        # MongoDB borra solo las sesiones caducadas
        self._sesiones.create_index("expira_en", expireAfterSeconds=0)

    def guardar(self, sesion: Sesion) -> None:
        clave = _clave(sesion.token)
        self._sesiones.replace_one(
            {"_id": clave},
            {"_id": clave, "id_usuario": sesion.id_usuario, "expira_en": sesion.expira_en},
            upsert=True,
        )

    def obtener(self, token: str) -> Optional[Sesion]:
        doc = self._sesiones.find_one({"_id": _clave(token)})
        if doc is None:
            return None
        expira = doc["expira_en"]
        if expira.tzinfo is None:  # MongoDB devuelve fechas sin zona (UTC)
            expira = expira.replace(tzinfo=timezone.utc)
        return Sesion(token, doc["id_usuario"], expira)

    def eliminar(self, token: str) -> None:
        self._sesiones.delete_one({"_id": _clave(token)})


def _con_zona(fecha):
    if fecha.tzinfo is None:  # MongoDB devuelve fechas sin zona (UTC)
        return fecha.replace(tzinfo=timezone.utc)
    return fecha


class RepositorioTokensMongo(RepositorioTokens):
    def __init__(self, base):
        self._tokens = base["tokens_confirmacion"]
        # MongoDB borra solo los tokens caducados
        self._tokens.create_index("expira_en", expireAfterSeconds=0)
        self._tokens.create_index("id_usuario")

    @staticmethod
    def _a_token(doc) -> Optional[TokenConfirmacion]:
        if doc is None:
            return None
        return TokenConfirmacion(doc["_id"], doc["id_usuario"],
                                 _con_zona(doc["creado_en"]), _con_zona(doc["expira_en"]))

    def guardar(self, token: TokenConfirmacion) -> None:
        self._tokens.replace_one(
            {"_id": token.clave},
            {"_id": token.clave, "id_usuario": token.id_usuario,
             "creado_en": token.creado_en, "expira_en": token.expira_en},
            upsert=True,
        )

    def obtener(self, clave: str) -> Optional[TokenConfirmacion]:
        return self._a_token(self._tokens.find_one({"_id": clave}))

    def obtener_de_usuario(self, id_usuario: int) -> Optional[TokenConfirmacion]:
        return self._a_token(self._tokens.find_one({"id_usuario": id_usuario}))

    def eliminar(self, clave: str) -> None:
        self._tokens.delete_one({"_id": clave})

    def eliminar_de_usuario(self, id_usuario: int) -> None:
        self._tokens.delete_many({"id_usuario": id_usuario})


class RepositorioGruposMongo(RepositorioGrupos):
    def __init__(self, base):
        self._grupos = base["grupos"]
        self._gastos = base["gastos"]
        self._liquidaciones = base["liquidaciones"]
        self._actividad = base["actividad"]
        self._invitaciones = base["invitaciones"]
        self._recurrentes = base["gastos_recurrentes"]
        self._contadores = base["contadores"]
        self._actividad.create_index("grupo_id")
        self._invitaciones.create_index("grupo_id")
        self._invitaciones.create_index("email")
        self._grupos.create_index("miembros")
        self._gastos.create_index("grupo_id")
        self._liquidaciones.create_index("grupo_id")
        self._recurrentes.create_index("grupo_id")

    def _siguiente(self, nombre: str) -> int:
        doc = self._contadores.find_one_and_update(
            {"_id": nombre}, {"$inc": {"valor": 1}},
            upsert=True, return_document=ReturnDocument.AFTER,
        )
        return doc["valor"]

    @staticmethod
    def _a_grupo(doc) -> Optional[Grupo]:
        if doc is None:
            return None
        return Grupo(doc["_id"], doc["nombre"], doc["creador_id"], list(doc["miembros"]))

    @staticmethod
    def _a_gasto(doc) -> Optional[Gasto]:
        if doc is None:
            return None
        return Gasto(doc["_id"], doc["grupo_id"], doc["concepto"], doc["importe"],
                     doc["pagador_id"], list(doc["participantes"]), doc["creado_por"],
                     doc["fecha"],
                     # MongoDB solo admite claves de texto: se vuelven a convertir a enteros
                     {int(k): v for k, v in doc.get("pesos", {}).items()},
                     doc.get("recurrente_id"))

    @staticmethod
    def _a_liquidacion(doc) -> Liquidacion:
        return Liquidacion(doc["_id"], doc["grupo_id"], doc["de_id"], doc["a_id"],
                           doc["importe"], doc["fecha"])

    def crear_grupo(self, nombre, creador_id):
        doc = {"_id": self._siguiente("grupos"), "nombre": nombre,
               "creador_id": creador_id, "miembros": [creador_id]}
        self._grupos.insert_one(doc)
        return self._a_grupo(doc)

    def obtener_grupo(self, id):
        return self._a_grupo(self._grupos.find_one({"_id": id}))

    def listar_grupos_de(self, usuario_id):
        return [self._a_grupo(d) for d in self._grupos.find({"miembros": usuario_id}).sort("_id", 1)]

    def anadir_miembro(self, grupo_id, usuario_id):
        self._grupos.update_one({"_id": grupo_id}, {"$addToSet": {"miembros": usuario_id}})

    def crear_gasto(self, grupo_id, concepto, importe, pagador_id, participantes,
                    creado_por, fecha, pesos=None, recurrente_id=None):
        doc = {"_id": self._siguiente("gastos"), "grupo_id": grupo_id, "concepto": concepto,
               "importe": importe, "pagador_id": pagador_id,
               "participantes": list(participantes), "creado_por": creado_por, "fecha": fecha,
               "pesos": {str(k): v for k, v in (pesos or {}).items()}}
        if recurrente_id is not None:
            doc["recurrente_id"] = recurrente_id
        self._gastos.insert_one(doc)
        return self._a_gasto(doc)

    def obtener_gasto(self, id):
        return self._a_gasto(self._gastos.find_one({"_id": id}))

    def listar_gastos(self, grupo_id):
        return [self._a_gasto(d) for d in self._gastos.find({"grupo_id": grupo_id}).sort("_id", 1)]

    def eliminar_gasto(self, id):
        self._gastos.delete_one({"_id": id})

    def crear_liquidacion(self, grupo_id, de_id, a_id, importe, fecha):
        doc = {"_id": self._siguiente("liquidaciones"), "grupo_id": grupo_id, "de_id": de_id,
               "a_id": a_id, "importe": importe, "fecha": fecha}
        self._liquidaciones.insert_one(doc)
        return self._a_liquidacion(doc)

    def listar_liquidaciones(self, grupo_id):
        return [self._a_liquidacion(d)
                for d in self._liquidaciones.find({"grupo_id": grupo_id}).sort("_id", 1)]


    def registrar_actividad(self, grupo_id, usuario_id, tipo, datos, fecha):
        doc = {"_id": self._siguiente("actividad"), "grupo_id": grupo_id,
               "usuario_id": usuario_id, "tipo": tipo, "datos": dict(datos), "fecha": fecha}
        self._actividad.insert_one(doc)
        return Actividad(doc["_id"], grupo_id, usuario_id, tipo, doc["datos"], fecha)

    def listar_actividad(self, grupo_id, limite):
        docs = self._actividad.find({"grupo_id": grupo_id}).sort("_id", -1).limit(limite)
        return [Actividad(d["_id"], d["grupo_id"], d["usuario_id"], d["tipo"],
                          d["datos"], d["fecha"]) for d in docs]

    @staticmethod
    def _a_invitacion(doc) -> Invitacion:
        return Invitacion(doc["_id"], doc["grupo_id"], doc["email"], doc["invitado_por"],
                          doc["creada_en"], doc["expira_en"])

    def crear_invitacion(self, grupo_id, email, invitado_por, creada_en, expira_en):
        doc = {"_id": self._siguiente("invitaciones"), "grupo_id": grupo_id, "email": email,
               "invitado_por": invitado_por, "creada_en": creada_en, "expira_en": expira_en}
        self._invitaciones.insert_one(doc)
        return self._a_invitacion(doc)

    def listar_invitaciones_de_grupo(self, grupo_id):
        return [self._a_invitacion(d) for d in self._invitaciones.find({"grupo_id": grupo_id})]

    def listar_invitaciones_para(self, email):
        return [self._a_invitacion(d) for d in self._invitaciones.find({"email": email})]

    def eliminar_invitacion(self, id):
        self._invitaciones.delete_one({"_id": id})

    @staticmethod
    def _a_recurrente(doc) -> Optional[GastoRecurrente]:
        if doc is None:
            return None
        return GastoRecurrente(doc["_id"], doc["grupo_id"], doc["concepto"], doc["importe"],
                               doc["pagador_id"], list(doc["participantes"]),
                               {int(k): v for k, v in doc.get("pesos", {}).items()},
                               Frecuencia(doc["frecuencia"]), doc["inicio"], doc["generados"],
                               doc["creado_por"], doc["creado_en"])

    def crear_recurrente(self, grupo_id, concepto, importe, pagador_id, participantes, pesos,
                         frecuencia, inicio, creado_por, creado_en):
        doc = {"_id": self._siguiente("gastos_recurrentes"), "grupo_id": grupo_id,
               "concepto": concepto, "importe": importe, "pagador_id": pagador_id,
               "participantes": list(participantes),
               "pesos": {str(k): v for k, v in pesos.items()},
               "frecuencia": Frecuencia(frecuencia).value, "inicio": inicio, "generados": 0,
               "creado_por": creado_por, "creado_en": creado_en}
        self._recurrentes.insert_one(doc)
        return self._a_recurrente(doc)

    def obtener_recurrente(self, id):
        return self._a_recurrente(self._recurrentes.find_one({"_id": id}))

    def listar_recurrentes(self, grupo_id):
        return [self._a_recurrente(d)
                for d in self._recurrentes.find({"grupo_id": grupo_id}).sort("_id", 1)]

    def eliminar_recurrente(self, id):
        self._recurrentes.delete_one({"_id": id})

    def avanzar_recurrente(self, id, generados):
        # Operación atómica de MongoDB: solo avanza si nadie lo ha hecho antes
        resultado = self._recurrentes.update_one({"_id": id, "generados": generados},
                                                 {"$inc": {"generados": 1}})
        return resultado.modified_count == 1


def crear_repositorios_mongo(uri: str, nombre_db: str):
    cliente = MongoClient(uri, serverSelectionTimeoutMS=5000)
    base = cliente[nombre_db]
    return (RepositorioUsuariosMongo(base), RepositorioSesionesMongo(base),
            RepositorioTokensMongo(base), RepositorioGruposMongo(base))
