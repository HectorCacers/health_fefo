import unittest
from decimal import Decimal

from health_fefo.alertas import cantidad_sugerida_reposicion, estado_stock


class TestCantidadSugerida(unittest.TestCase):
    def test_critico(self):
        self.assertEqual(cantidad_sugerida_reposicion(10, 500, 'Crítico'), 490)

    def test_bajo(self):
        self.assertEqual(cantidad_sugerida_reposicion(150, 400, 'Bajo'), 250)

    def test_normal_es_none(self):
        self.assertIsNone(cantidad_sugerida_reposicion(300, 400, ''))
        self.assertIsNone(cantidad_sugerida_reposicion(300, 400, 'Normal'))

    def test_cantidad_normal_con_estado_calculado(self):
        estado = estado_stock(300, 200, 50)
        self.assertIsNone(cantidad_sugerida_reposicion(300, 400, estado))

    def test_sin_maximo(self):
        self.assertIsNone(cantidad_sugerida_reposicion(10, None, 'Crítico'))
        self.assertIsNone(cantidad_sugerida_reposicion(10, 0, 'Bajo'))
        self.assertIsNone(cantidad_sugerida_reposicion(10, 0.0, 'Bajo'))

    def test_actual_mayor_que_maximo_da_cero(self):
        self.assertEqual(cantidad_sugerida_reposicion(600, 500, 'Bajo'), 0)

    def test_decimal_y_sin_cantidad(self):
        self.assertEqual(
            cantidad_sugerida_reposicion(Decimal('2.5'), Decimal('10'),
                'Crítico'), 7.5)
        self.assertEqual(cantidad_sugerida_reposicion(None, 100, 'Crítico'), 100)
