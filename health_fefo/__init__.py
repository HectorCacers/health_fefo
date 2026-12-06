# Módulo health_fefo - Extensión para FEFO (First Expired, First Out)
# Usa expiration_date añadido por health_stock. Incluye lógica pura y modelos Tryton.

__all__ = ['register']


def register():
    """Registra los modelos del módulo en el pool de Tryton."""
    from trytond.pool import Pool
    from . import stock_fefo
    from . import stock_lot_fefo
    from . import stock_move_fefo
    from . import shipment_out_fefo
    from . import report_factura_salida
    from . import report_alertas_inventario

    Pool.register(
        stock_fefo.ProductStockLevel,
        module='health_fefo',
        type_='model',
    )
    Pool.register(
        stock_lot_fefo.Lot,
        module='health_fefo',
        type_='model',
    )
    Pool.register(
        stock_move_fefo.Move,
        shipment_out_fefo.ShipmentOut,
        module='health_fefo',
        type_='model',
    )
    Pool.register(
        report_factura_salida.FacturaSalida,
        report_alertas_inventario.AlertasInventario,
        module='health_fefo',
        type_='report',
    )
