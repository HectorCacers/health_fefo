# Modelos Tryton para FEFO y alertas (requiere entorno Tryton/GNU Health)
import datetime

from trytond.model import ModelSQL, ModelView, fields
from trytond.model.exceptions import ValidationError
from trytond.pool import Pool
from trytond.pyson import Eval, If
from trytond.transaction import Transaction

from . import alertas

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

    cantidad_actual = fields.Function(
        fields.Float("Cantidad actual", digits=(16, Eval('unit_digits', 2))),
        'get_cantidad_actual')
    alerta = fields.Function(
        fields.Char("Alerta"), 'get_alerta')
    estado = fields.Function(
        fields.Char("Estado"), 'get_estado')
    dias_agotamiento = fields.Function(
        fields.Float("Días hasta agotarse"), 'get_dias_agotamiento')
    cantidad_sugerida = fields.Function(
        fields.Float("Cantidad sugerida a pedir",
            digits=(16, Eval('unit_digits', 2))),
        'get_cantidad_sugerida')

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
    def get_cantidad_actual(cls, records, name):
        pool = Pool()
        Product = pool.get('product.product')
        result = {r.id: 0.0 for r in records}
        # Agrupar por ubicación para consultas eficientes
        by_location = {}
        for r in records:
            if r.product and r.location:
                by_location.setdefault(r.location.id, []).append(r)
        for location_id, recs in by_location.items():
            product_ids = list({r.product.id for r in recs})
            with Transaction().set_context(locations=[location_id]):
                quantities = Product.products_by_location(
                    [location_id], with_childs=True,
                    grouping=('product',),
                    grouping_filter=(product_ids,))
            for r in recs:
                qty = quantities.get((location_id, r.product.id), 0.0)
                # Convertir a float para Function Float
                try:
                    result[r.id] = float(qty)
                except Exception:
                    result[r.id] = 0.0
        return result

    @classmethod
    def get_alerta(cls, records, name):
        result = {}
        for r in records:
            actual = r.cantidad_actual
            result[r.id] = alertas.texto_alerta_stock(actual, r.min_quantity)
        return result

    @classmethod
    def get_estado(cls, records, name):
        return {
            r.id: alertas.estado_stock(
                r.cantidad_actual, r.min_quantity, r.security_quantity)
            for r in records}

    @classmethod
    def get_cantidad_sugerida(cls, records, name):
        return {
            r.id: alertas.cantidad_sugerida_reposicion(
                r.cantidad_actual, r.max_quantity, r.estado)
            for r in records}

    @classmethod
    def view_attributes(cls):
        # El servidor codifica este PYSON con PYSONEncoder al enviar la vista.
        return super().view_attributes() + [
            ('/tree', 'visual',
                If(Eval('estado', '') == 'Crítico', 'danger',
                    If(Eval('estado', '') == 'Bajo', 'warning', '')),
                ['estado']),
            ]

    @classmethod
    def get_dias_agotamiento(cls, records, name):
        pool = Pool()
        Move = pool.get('stock.move')
        Date = pool.get('ir.date')
        today = Date.today()
        fecha_inicio = today - datetime.timedelta(days=30)
        result = {r.id: None for r in records}
        for r in records:
            if not r.product or not r.location:
                continue
            moves = Move.search([
                ('state', '=', 'done'),
                ('product', '=', r.product.id),
                ('from_location', '=', r.location.id),
                ('effective_date', '>=', fecha_inicio),
                ('effective_date', '<=', today),
                ])
            consumos = []
            for m in moves:
                qty = getattr(m, 'quantity', 0) or 0
                try:
                    qty = float(qty)
                except Exception:
                    qty = 0.0
                consumos.append((m.effective_date, qty))
            dias = alertas.dias_hasta_agotamiento(
                r.cantidad_actual, consumos, fecha_inicio, today)
            if dias is None:
                result[r.id] = None
            else:
                try:
                    result[r.id] = float(dias)
                except Exception:
                    result[r.id] = None
        return result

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



