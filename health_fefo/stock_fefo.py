# Modelos Tryton para FEFO y alertas (requiere entorno Tryton/GNU Health)
from trytond.model import ModelSQL, ModelView, fields
from trytond.model.exceptions import ValidationError
from trytond.pyson import Eval

__all__ = ['ProductStockLevel']


class ProductStockLevel(ModelSQL, ModelView):
    "Nivel de stock por producto y ubicación (mínimo/máximo/seguridad)"
    __name__ = 'health_fefo.product_stock_level'

    product = fields.Many2One(
        'product.product', "Product", required=True, ondelete='CASCADE',
        domain=[('type', '!=', 'service')])
    location = fields.Many2One(
        'stock.location', "Location", required=True, ondelete='CASCADE',
        domain=[('type', 'in', ['storage', 'view'])])
    min_quantity = fields.Float(
        "Cantidad mínima", digits=(16, Eval('unit_digits', 2)),
        help="Nivel mínimo: por debajo se considera bajo stock.")
    max_quantity = fields.Float(
        "Cantidad máxima", digits=(16, Eval('unit_digits', 2)),
        help="Nivel máximo deseado.")
    security_quantity = fields.Float(
        "Stock de seguridad", digits=(16, Eval('unit_digits', 2)),
        help="Umbral de seguridad para alertas preventivas.")
    unit = fields.Function(
        fields.Many2One('product.uom', "Unit"), 'on_change_with_unit')
    unit_digits = fields.Function(
        fields.Integer("Unit Digits"), 'on_change_with_unit_digits')
    active = fields.Boolean("Active")
    note = fields.Text("Note")

    @staticmethod
    def default_active():
        return True

    @staticmethod
    def default_min_quantity():
        return 0.0

    @staticmethod
    def default_max_quantity():
        return 0.0

    @staticmethod
    def default_security_quantity():
        return 0.0

    @fields.depends('product')
    def on_change_with_unit(self, name=None):
        if self.product and self.product.default_uom:
            return self.product.default_uom.id

    @fields.depends('product')
    def on_change_with_unit_digits(self, name=None):
        if self.product and self.product.default_uom:
            return self.product.default_uom.digits
        return 2

    @classmethod
    def __setup__(cls):
        super().__setup__()
        cls._order = [('product', 'ASC'), ('location', 'ASC')]

    @classmethod
    def validate(cls, records):
        super().validate(records)
        for record in records:
            duplicate = cls.search([
                ('product', '=', record.product.id),
                ('location', '=', record.location.id),
                ('id', '!=', record.id),
                ], limit=1)
            if duplicate:
                raise ValidationError(
                    "Ya existe una configuración de nivel para este producto y ubicación.")



