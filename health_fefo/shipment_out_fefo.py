# Área de destino en los envíos a cliente (stock.shipment.out)
from trytond.exceptions import UserError
from trytond.model import ModelView, fields
from trytond.pool import PoolMeta
from trytond.pyson import Eval

from .factura_salida import MENSAJE_FALTA_AREA, falta_area_destino

__all__ = ['ShipmentOut']


class ShipmentOut(metaclass=PoolMeta):
    __name__ = 'stock.shipment.out'

    area_destino = fields.Char(
        "Área de destino", size=100,
        states={
            'readonly': Eval('state').in_(['cancelled', 'done']),
            },
        help="Área del centro de salud que recibe los recursos "
        "(control interno).")

    @classmethod
    @ModelView.button
    def assign(cls, shipments):
        """El área de destino es obligatoria para asignar. assign es la
        transición a la que llegan el botón Asignar (asistente, también al
        forzar) y la asignación automática (assign_try)."""
        for shipment in shipments:
            if falta_area_destino(shipment.area_destino):
                raise UserError(MENSAJE_FALTA_AREA)
        super().assign(shipments)
