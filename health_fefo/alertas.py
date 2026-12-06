# Lógica pura de alertas de stock (sin dependencias de Tryton/base de datos)

from . import consumo


def texto_alerta_stock(cantidad_actual, min_quantity):
    """
    Devuelve "Solo quedan X u" si cantidad_actual <= min_quantity; vacío en otro caso.
    """
    if cantidad_actual is None or not min_quantity:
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


def estado_stock(cantidad_actual, min_quantity, security_quantity):
    """
    Devuelve "Crítico" si cantidad_actual <= security_quantity, "Bajo" si
    cantidad_actual <= min_quantity, y vacío en otro caso.
    Un umbral None o 0 se considera sin configurar (igual que la vista).
    """
    if cantidad_actual is None:
        return ''
    try:
        actual = float(cantidad_actual)
    except Exception:
        return ''
    if security_quantity and actual <= float(security_quantity):
        return 'Crítico'
    if min_quantity and actual <= float(min_quantity):
        return 'Bajo'
    return ''


def dias_hasta_agotamiento(cantidad_actual, consumos, fecha_inicio, fecha_fin):
    """
    Calcula días hasta agotarse usando tasa de consumo en el periodo.
    Devuelve None si no hay consumo/tasa no estimable (vacío).
    """
    tasa = consumo.tasa_consumo_diaria(consumos, fecha_inicio, fecha_fin)
    return consumo.dias_hasta_agotamiento(cantidad_actual, tasa)


ESTADOS_CON_REPOSICION = ('Crítico', 'Bajo')


def cantidad_sugerida_reposicion(cantidad_actual, maximo, estado):
    """
    Cantidad sugerida a pedir para llegar al máximo configurado.
    Si el estado es "Crítico" o "Bajo" y hay máximo: máximo − cantidad actual,
    nunca menor que 0. Si el estado es Normal (o vacío) o no hay máximo
    (None o 0, igual que los demás umbrales): None.
    """
    if estado not in ESTADOS_CON_REPOSICION or not maximo:
        return None
    try:
        actual = float(cantidad_actual or 0)
        maximo = float(maximo)
    except Exception:
        return None
    return max(maximo - actual, 0.0)
