# Extensión del modelo stock.lot (definido en stock_lot) para soporte FEFO
from trytond.model import fields
from trytond.pool import PoolMeta


class Lot(metaclass=PoolMeta):
    """Extiende el modelo stock.lot añadiendo fecha de vencimiento."""
    # Nombre del modelo a extender (debe coincidir con el modelo original)
    __name__ = 'stock.lot'

    # Campo de fecha de vencimiento para implementar FEFO
    # fields.Date: Almacena únicamente fecha (sin componente horario)
    # "Fecha de vencimiento": Etiqueta mostrada en las vistas/formularios
    expiry_date = fields.Date("Fecha de vencimiento")
