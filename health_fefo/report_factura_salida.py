# Reporte "Factura de salida" para envíos a cliente (stock.shipment.out)
from trytond.modules.company import CompanyReport
from trytond.transaction import Transaction

from .factura_salida import (
    avisos_sin_lineas, linea_factura, texto, texto_area, texto_fecha,
    totales)

__all__ = ['FacturaSalida']


class FacturaSalida(CompanyReport):
    'Factura de salida'
    __name__ = 'health_fefo.factura_salida'

    @classmethod
    def execute(cls, ids, data):
        with Transaction().set_context(address_with_party=False):
            return super().execute(ids, data)

    @classmethod
    def movimientos(cls, shipment):
        """Los movimientos que salen del almacén, con su lote asignado.
        Igual que la lista de recogida de stock: si el almacén no tiene
        zona de salida separada, se usan los movimientos de salida."""
        if shipment.warehouse_storage == shipment.warehouse_output:
            moves = shipment.outgoing_moves
        else:
            moves = shipment.inventory_moves
        return [m for m in moves if m.state != 'cancelled']

    @classmethod
    def lineas(cls, shipment):
        lineas = []
        for move in cls.movimientos(shipment):
            product = move.product
            lot = move.lot
            lineas.append(linea_factura(
                    codigo=product.code,
                    producto=product.name,
                    unidad=move.unit.symbol if move.unit else None,
                    lote=lot.number if lot else None,
                    vencimiento=getattr(lot, 'expiration_date', None)
                    if lot else None,
                    cantidad=move.quantity,
                    costo_unitario=product.cost_price,
                    digitos_unidad=move.unit.digits if move.unit else 2,
                    ))
        return lineas

    @classmethod
    def origen(cls, shipment):
        partes = [l.rec_name for l in (
                shipment.warehouse, shipment.warehouse_storage) if l]
        return texto(' / '.join(partes))

    @classmethod
    def destino(cls, shipment):
        partes = []
        if shipment.customer:
            partes.append(shipment.customer.rec_name)
        if shipment.delivery_address:
            direccion = shipment.delivery_address.full_address or ''
            partes.extend(l for l in direccion.split('\n') if l.strip())
        return texto(', '.join(partes))

    @classmethod
    def area_destino(cls, shipment):
        return texto_area(shipment.area_destino)

    @classmethod
    def fecha(cls, shipment):
        return texto_fecha(shipment.effective_date or shipment.planned_date)

    @classmethod
    def get_context(cls, records, header, data):
        context = super().get_context(records, header, data)
        context['lineas'] = cls.lineas
        context['totales'] = totales
        context['avisos_sin_lineas'] = avisos_sin_lineas
        context['origen'] = cls.origen
        context['destino'] = cls.destino
        context['area_destino'] = cls.area_destino
        context['fecha'] = cls.fecha
        context['texto'] = texto
        return context
