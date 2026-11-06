# Semáforo de vencimiento puro (sin dependencias de Tryton/base de datos)


def color_vencimiento(fecha_vencimiento, fecha_hoy, dias_amarillo=90):
    """
    Devuelve "rojo", "amarillo", "verde" o "sin_fecha".
    - None -> "sin_fecha"
    - días restantes < 0 -> "rojo"
    - 0 <= días restantes <= dias_amarillo -> "amarillo"
    - días restantes > dias_amarillo -> "verde"
    """
    if fecha_vencimiento is None:
        return "sin_fecha"
    dias_restantes = (fecha_vencimiento - fecha_hoy).days
    if dias_restantes < 0:
        return "rojo"
    if dias_restantes <= dias_amarillo:
        return "amarillo"
    return "verde"
