# Lógica pura de alertas de stock (sin dependencias de Tryton/base de datos)

from . import consumo


def texto_alerta_stock(cantidad_actual, min_quantity):
    """
    Devuelve "Solo quedan X u" si cantidad_actual <= min_quantity; vacío en otro caso.
    """
    if cantidad_actual is None or min_quantity is None:
        return ''
    try:
        actual = float(cantidad_actual)
        minimo = float(min_quantity)
    except Exception:
        return ''
    if actual <= minimo:
        if actual.is_integer():
            return f"Solo quedan {int(actual)} u"
        return f"Solo quedan {actual:g} u"
    return ''


def dias_hasta_agotamiento(cantidad_actual, consumos, fecha_inicio, fecha_fin):
    """
    Calcula días hasta agotarse usando tasa de consumo en el periodo.
    Devuelve None si no hay consumo/tasa no estimable (vacío).
    """
    tasa = consumo.tasa_consumo_diaria(consumos, fecha_inicio, fecha_fin)
    return consumo.dias_hasta_agotamiento(cantidad_actual, tasa)
