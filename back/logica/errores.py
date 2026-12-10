class ErrorDeNegocio(Exception):
    """Error de una regla de negocio."""


class EmailDuplicado(ErrorDeNegocio):
    pass


class DatosInvalidos(ErrorDeNegocio):
    pass


class NoAutorizado(ErrorDeNegocio):
    pass


class UsuarioNoEncontrado(ErrorDeNegocio):
    pass

class CuentaNoDisponible(ErrorDeNegocio):
    pass
class NoAutenticado(ErrorDeNegocio):
    pass
class CredencialesInvalidas(ErrorDeNegocio):
    pass


class TokenInvalido(ErrorDeNegocio):
    pass


class GrupoNoEncontrado(ErrorDeNegocio):
    pass


class YaEsMiembro(ErrorDeNegocio):
    pass


class BorradoRequiereConfirmacion(ErrorDeNegocio):
    def __init__(self, saldos: dict[int, int], confirmacion: str):
        super().__init__("Hay pagos posteriores entre personas de este gasto. "
                         "Si lo eliminas, los pagos se conservarán. Revisa los saldos y confirma.")
        self.saldos = saldos
        self.confirmacion = confirmacion


class CorreoNoEnviado(ErrorDeNegocio):
    pass
