# Lógica pura del "Reporte de alertas de inventario" (sin dependencias de Tryton)
from .alertas import cantidad_sugerida_reposicion, estado_stock
from .factura_salida import SIN_DATO, formatear_numero, texto

__all__ = ['ESTADOS', 'NORMAL', 'nivel_configurado', 'nombre_estado',
    'fila_alerta', 'filas_reporte', 'resumen']

NORMAL = 'Normal'
# Orden de los grupos en el reporte
ESTADOS = ('Crítico', 'Bajo', NORMAL)


def nivel_configurado(minimo, seguridad, maximo):
    """True si hay al menos un umbral configurado (None o 0 = sin configurar,
    igual que en la vista de niveles)."""
    return bool(minimo or seguridad or maximo)


def nombre_estado(estado):
    """estado_stock devuelve '' para el estado normal; en el reporte se
    muestra 'Normal'."""
    return estado if estado in ESTADOS else NORMAL


def _numero(valor, digitos):
    if valor is None:
        return SIN_DATO
    return formatear_numero(valor, digitos)


def fila_alerta(producto, ubicacion, cantidad_actual, minimo, seguridad,
        maximo, digitos=2):
    """Una fila del reporte con los textos ya formateados. El estado y la
    cantidad sugerida se calculan igual que en la pantalla de niveles."""
    estado = estado_stock(cantidad_actual, minimo, seguridad)
    sugerida = cantidad_sugerida_reposicion(cantidad_actual, maximo, estado)
    return {
        'producto': texto(producto),
        'ubicacion': texto(ubicacion),
        'cantidad_actual': _numero(cantidad_actual or 0, digitos),
        'minimo': _numero(minimo or 0, digitos),
        'seguridad': _numero(seguridad or 0, digitos),
        'maximo': _numero(maximo or 0, digitos),
        'estado': nombre_estado(estado),
        'cantidad_sugerida': _numero(sugerida, digitos),
        'valor_cantidad_sugerida': sugerida,
        }


def _clave_orden(fila):
    return (ESTADOS.index(fila['estado']), fila['producto'].lower(),
        fila['ubicacion'].lower())


def filas_reporte(niveles):
    """Filas del reporte a partir de dicts con las llaves producto, ubicacion,
    cantidad_actual, minimo, seguridad, maximo y (opcional) digitos.
    Omite los niveles sin ningún umbral configurado. Ordena Crítico, Bajo,
    Normal y, dentro de cada grupo, por producto y ubicación."""
    filas = []
    for n in niveles:
        if not nivel_configurado(n.get('minimo'), n.get('seguridad'),
                n.get('maximo')):
            continue
        filas.append(fila_alerta(
                producto=n.get('producto'),
                ubicacion=n.get('ubicacion'),
                cantidad_actual=n.get('cantidad_actual'),
                minimo=n.get('minimo'),
                seguridad=n.get('seguridad'),
                maximo=n.get('maximo'),
                digitos=n.get('digitos', 2),
                ))
    filas.sort(key=_clave_orden)
    return filas


def resumen(filas):
    """Cantidad de filas (producto + ubicación) en cada estado."""
    conteo = {estado: 0 for estado in ESTADOS}
    for fila in filas:
        conteo[fila['estado']] += 1
    return conteo
