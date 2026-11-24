# FEFO en la asignación de salidas (stock.move.assign_try)
from trytond.pool import Pool, PoolMeta
from trytond.transaction import without_check_access

from .fefo import clave_fefo

__all__ = ['Move']


class Move(metaclass=PoolMeta):
    __name__ = 'stock.move'

    @classmethod
    def assign_try(cls, moves, with_childs=True, grouping=('product',)):
        """
        Los movimientos sin lote se asignan agrupando también por lote, para
        que Tryton elija el lote (en orden FEFO, ver sort_quantities) y divida
        el movimiento si un lote no alcanza.
        Los movimientos con lote elegido a mano se pasan sin cambios.
        """
        grouping = tuple(grouping)
        if 'lot' in grouping:
            return super().assign_try(moves, with_childs, grouping)
        con_lote = [m for m in moves if m.lot]
        sin_lote = [m for m in moves if not m.lot]
        success = super().assign_try(con_lote, with_childs, grouping)
        success &= super().assign_try(
            sin_lote, with_childs, grouping + ('lot',))
        return success

    def sort_quantities(self, quantities, locations, grouping):
        """
        Mantiene el orden de ubicaciones de Tryton y, dentro de cada
        ubicación, ordena por FEFO: lotes con fecha ascendente, luego sin
        fecha, luego stock sin lote; en empate, por id de lote.
        Excluye los lotes vencidos.
        Cada entrada de quantities es ((ubicación_id, *valores de grouping),
        cantidad).
        """
        quantities = super().sort_quantities(quantities, locations, grouping)
        if 'lot' not in grouping:
            return quantities

        pool = Pool()
        Lot = pool.get('stock.lot')
        Date = pool.get('ir.date')

        lot_pos = list(grouping).index('lot') + 1
        indices = {l.id: i for i, l in enumerate(locations)}
        lot_ids = list({
                key[lot_pos] for key, _ in quantities
                if key[lot_pos] is not None})
        fechas = {}
        if lot_ids:
            with without_check_access():
                for lot in Lot.read(lot_ids, ['expiration_date']):
                    fechas[lot['id']] = lot['expiration_date']
        hoy = Date.today()

        ordenadas = []
        for key, qty in quantities:
            lot_id = key[lot_pos]
            clave = clave_fefo(
                indices[key[0]], fechas.get(lot_id), lot_id, hoy)
            if clave is None:
                # Lote vencido: no se asigna automáticamente
                continue
            ordenadas.append((clave, (key, qty)))
        ordenadas.sort(key=lambda x: x[0])
        return [entrada for _, entrada in ordenadas]
