# Extensión de stock.lot para mostrar semáforo de vencimiento (FEFO)
import datetime

from trytond.model import fields
from trytond.pool import PoolMeta

from .semaforo import color_vencimiento

__all__ = ['Lot']


class Lot(metaclass=PoolMeta):
    __name__ = 'stock.lot'

    semaforo = fields.Function(
        fields.Selection([
            ('rojo', 'Rojo'),
            ('amarillo', 'Amarillo'),
            ('verde', 'Verde'),
            ('sin_fecha', 'Sin fecha'),
        ], 'Semáforo'),
        'get_semaforo')

    def get_semaforo(self, name):
        return color_vencimiento(self.expiration_date, datetime.date.today())
