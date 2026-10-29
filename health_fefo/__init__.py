# Módulo health_fefo - Extensión para FEFO (First Expired, First Out)
# Registra los modelos extendidos en el pool de Tryton

from trytond.pool import Pool

# Importamos el módulo con las extensiones de modelo
from . import stock


def register():
    """Registra los modelos del módulo en el pool de Tryton."""
    Pool.register(
        # Registramos stock.lot extendido con el campo expiry_date
        stock.Lot,
        module='health_fefo',
        type_='model',
    )
