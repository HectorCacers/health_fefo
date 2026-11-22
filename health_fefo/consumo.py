# Lógica de consumo y predicción pura (sin dependencias de Tryton/base de datos)
from datetime import date


def tasa_consumo_diaria(consumos, fecha_inicio, fecha_fin):
    """
    Calcula tasa de consumo diaria promedio en un periodo.
    consumos: lista de tuplas (fecha, cantidad) o dict-like con fecha/cantidad consumida.
              Solo se consideran consumos con fecha >= fecha_inicio y fecha <= fecha_fin y cantidad > 0.
    Devuelve: float (cantidad por día). Si el periodo es inválido o <= 0 días, devuelve 0.0.
    """
    if fecha_inicio is None or fecha_fin is None:
        return 0.0
    try:
        dias = (fecha_fin - fecha_inicio).days
    except Exception:
        return 0.0
    if dias <= 0:
        return 0.0
    total = 0.0
    for c in consumos or []:
        if not c:
            continue
        try:
            f = c[0]
            q = c[1]
        except Exception:
            continue
        if f is None or q is None:
            continue
        try:
            if f < fecha_inicio or f > fecha_fin:
                continue
        except Exception:
            continue
        try:
            qf = float(q)
        except Exception:
            continue
        if qf > 0:
            total += qf
    return total / float(dias)


def dias_hasta_agotamiento(stock_actual, tasa_diaria):
    """
    Estima días hasta agotamiento.
    Devuelve None si no se puede estimar (tasa <= 0 o stock_actual es None).
    Si stock_actual <= 0 devuelve 0.
    """
    if stock_actual is None:
        return None
    try:
        stock = float(stock_actual)
    except Exception:
        return None
    if stock <= 0:
        return 0
    try:
        tasa = float(tasa_diaria)
    except Exception:
        return None
    if tasa <= 0:
        return None
    return int(stock / tasa)


def nivel_alerta(stock_actual, stock_minimo, stock_seguridad=None):
    """
    Clasifica nivel de alerta de abastecimiento.
    Devuelve: "critico", "bajo", "normal" o "sin_datos".
    - sin_datos si stock_actual o stock_minimo es None
    - critico si stock_actual <= 0
    - bajo si stock_actual <= stock_minimo (o <= stock_seguridad si se proporciona y es mayor contexto)
    - normal en otro caso
    stock_seguridad: umbral opcional (si se usa, se considera 'bajo' cuando <= stock_seguridad)
    """
    if stock_actual is None or stock_minimo is None:
        return "sin_datos"
    try:
        actual = float(stock_actual)
        minimo = float(stock_minimo)
    except Exception:
        return "sin_datos"
    if actual <= 0:
        return "critico"
    umbral = minimo
    if stock_seguridad is not None:
        try:
            seg = float(stock_seguridad)
            if seg > umbral:
                umbral = seg
        except Exception:
            pass
    if actual <= umbral:
        return "bajo"
    return "normal"


def proyectar_agotamiento(stock_actual, consumos, fecha_inicio, fecha_fin, fecha_referencia=None):
    """
    Conveniencia: calcula tasa en periodo y devuelve (tasa_diaria, dias_restantes, fecha_agotamiento_estimada).
    fecha_agotamiento_estimada es date o None.
    """
    tasa = tasa_consumo_diaria(consumos, fecha_inicio, fecha_fin)
    dias = dias_hasta_agotamiento(stock_actual, tasa)
    fecha_agot = None
    if dias is not None and fecha_referencia is not None:
        try:
            from datetime import timedelta
            fecha_agot = fecha_referencia + timedelta(days=int(dias))
        except Exception:
            fecha_agot = None
    return tasa, dias, fecha_agot
