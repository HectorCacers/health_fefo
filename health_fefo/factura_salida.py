# Lógica pura del reporte "Factura de salida" (sin dependencias de Tryton)
from decimal import Decimal, ROUND_HALF_UP

__all__ = ['SIN_DATO', 'SIN_LINEAS', 'texto', 'texto_area', 'texto_fecha',
    'costo_total', 'formatear_numero', 'linea_factura', 'totales',
    'avisos_sin_lineas', 'MENSAJE_FALTA_AREA', 'falta_area_destino']

SIN_DATO = '—'
SIN_LINEAS = 'Sin líneas registradas'
MENSAJE_FALTA_AREA = 'Indique el área de destino antes de asignar el envío.'
CENTAVOS = Decimal('0.01')


def texto(valor):
    """Devuelve el valor como texto, o '—' si está vacío."""
    if valor is None or valor == '':
        return SIN_DATO
    return str(valor)


def texto_area(valor):
    """Área de destino sin espacios sobrantes, o '—' si está vacía o solo
    tiene espacios."""
    if valor is None:
        return SIN_DATO
    return texto(str(valor).strip())


def falta_area_destino(valor):
    """True si el área de destino está vacía o solo tiene espacios: es el
    mismo criterio con el que la factura muestra '—'."""
    return texto_area(valor) == SIN_DATO


def texto_fecha(fecha):
    """Fecha en formato dd/mm/aaaa, o '—' si no hay fecha."""
    if not fecha:
        return SIN_DATO
    return fecha.strftime('%d/%m/%Y')


def _decimal(valor):
    if valor is None:
        return Decimal(0)
    if isinstance(valor, Decimal):
        return valor
    return Decimal(str(valor))


def costo_total(cantidad, costo_unitario):
    """Cantidad × costo unitario, redondeado a 2 decimales.
    Un costo o cantidad faltante cuenta como 0."""
    total = _decimal(cantidad) * _decimal(costo_unitario)
    return total.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def formatear_numero(valor, digitos=2):
    """Número con separador de miles y `digitos` decimales: 1,234.50"""
    valor = _decimal(valor).quantize(
        Decimal(1).scaleb(-digitos), rounding=ROUND_HALF_UP)
    return '{:,.{}f}'.format(valor, digitos)


def linea_factura(codigo, producto, unidad, lote, vencimiento, cantidad,
        costo_unitario, digitos_unidad=2):
    """Arma una fila de la tabla del reporte con los textos ya formateados.
    También devuelve los valores numéricos para calcular totales."""
    costo_unitario = _decimal(costo_unitario)
    total = costo_total(cantidad, costo_unitario)
    return {
        'codigo': texto(codigo),
        'producto': texto(producto),
        'unidad': texto(unidad),
        'lote': texto(lote),
        'vencimiento': texto_fecha(vencimiento),
        'cantidad': formatear_numero(cantidad or 0, digitos_unidad),
        'costo_unitario': formatear_numero(costo_unitario, 4),
        'costo_total': formatear_numero(total, 2),
        'valor_cantidad': _decimal(cantidad),
        'valor_costo_total': total,
        }


def totales(lineas):
    """Suma de cantidades y de costos totales de las líneas."""
    cantidad = sum((l['valor_cantidad'] for l in lineas), Decimal(0))
    costo = sum((l['valor_costo_total'] for l in lineas), Decimal(0))
    return {
        'cantidad': formatear_numero(cantidad, 2),
        'costo_total': formatear_numero(costo, 2),
        'valor_cantidad': cantidad,
        'valor_costo_total': costo,
        }


def avisos_sin_lineas(lineas):
    """Aviso para la tabla del reporte: una fila con 'Sin líneas registradas'
    si el envío no tiene líneas, ninguna si las tiene."""
    if lineas:
        return []
    return [SIN_LINEAS]
