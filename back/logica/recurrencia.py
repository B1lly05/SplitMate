"""Fechas de los gastos recurrentes. Funciones puras (sin base de datos ni reloj) para
poder probarlas a fondo."""
from calendar import monthrange
from datetime import date, timedelta

from back.logica.modelos import Frecuencia, GastoRecurrente


def sumar_meses(fecha: date, meses: int) -> date:
    """La misma fecha `meses` meses después. Si ese mes no tiene ese día (un 31 en
    febrero, por ejemplo) se usa el último día del mes."""
    total = fecha.month - 1 + meses
    anio, mes = fecha.year + total // 12, total % 12 + 1
    return date(anio, mes, min(fecha.day, monthrange(anio, mes)[1]))


def fecha_de_ocurrencia(inicio: date, frecuencia: Frecuencia, n: int) -> date:
    """Fecha de la vez número `n` (la primera es la 0). Siempre se calcula desde el inicio,
    no desde la anterior: así un gasto del día 31 vuelve al 31 después de febrero."""
    if frecuencia == Frecuencia.SEMANAL:
        return inicio + timedelta(weeks=n)
    return sumar_meses(inicio, n)


def proxima_fecha(recurrente: GastoRecurrente) -> date:
    """Fecha en la que se generará el siguiente gasto."""
    return fecha_de_ocurrencia(date.fromisoformat(recurrente.inicio), recurrente.frecuencia,
                               recurrente.generados)
