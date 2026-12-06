# Reporte "Reporte de alertas de inventario" (health_fefo.product_stock_level)
from trytond.pool import Pool
from trytond.report import Report
from trytond.transaction import Transaction

from .alertas_inventario import filas_reporte, resumen
from .factura_salida import texto, texto_fecha

__all__ = ['AlertasInventario']


class AlertasInventario(Report):
    'Reporte de alertas de inventario'
    __name__ = 'health_fefo.alertas_inventario'

    @classmethod
    def niveles(cls, records):
        """Datos de cada nivel para la lógica pura; cantidad_actual es el
        mismo campo calculado que se ve en la pantalla."""
        return [{
                'producto': r.product.rec_name if r.product else None,
                'ubicacion': r.location.rec_name if r.location else None,
                'cantidad_actual': r.cantidad_actual,
                'minimo': r.min_quantity,
                'seguridad': r.security_quantity,
                'maximo': r.max_quantity,
                'digitos': r.unit_digits if r.unit_digits is not None else 2,
                } for r in records]

    @classmethod
    def almacen(cls, records):
        nombres = []
        for r in records:
            location = r.location
            warehouse = getattr(location, 'warehouse', None) if location else None
            nombre = (warehouse or location).rec_name if location else None
            if nombre and nombre not in nombres:
                nombres.append(nombre)
        return texto(', '.join(nombres))

    @classmethod
    def get_context(cls, records, header, data):
        pool = Pool()
        Company = pool.get('company.company')
        Date = pool.get('ir.date')
        context = super().get_context(records, header, data)
        company_id = Transaction().context.get('company')
        company = Company(company_id) if company_id else None
        filas = filas_reporte(cls.niveles(records))
        context['company'] = company
        context['compania'] = texto(company.rec_name if company else None)
        context['fecha_impresion'] = texto_fecha(Date.today())
        context['almacen'] = cls.almacen(records)
        context['filas'] = filas
        context['resumen'] = resumen(filas)
        return context
