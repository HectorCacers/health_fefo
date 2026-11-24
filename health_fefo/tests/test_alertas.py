import datetime
import unittest
from decimal import Decimal

from health_fefo.alertas import dias_hasta_agotamiento, texto_alerta_stock


class TestAlertas(unittest.TestCase):
    def test_alerta_bajo_minimo(self):
        self.assertEqual(texto_alerta_stock(2, 5), "Solo quedan 2 u")

    def test_alerta_igual_minimo(self):
        self.assertEqual(texto_alerta_stock(5, 5), "Solo quedan 5 u")

    def test_alerta_sobre_minimo(self):
        self.assertEqual(texto_alerta_stock(6, 5), "")

    def test_alerta_none(self):
        self.assertEqual(texto_alerta_stock(None, 5), "")
        self.assertEqual(texto_alerta_stock(5, None), "")

    def test_alerta_minimo_cero(self):
        self.assertEqual(texto_alerta_stock(0, 0), "")
        self.assertEqual(texto_alerta_stock(-1, 0.0), "")
        self.assertEqual(texto_alerta_stock(0, Decimal('0')), "")

    def test_alerta_decimal(self):
        self.assertEqual(texto_alerta_stock(2.5, 5), "Solo quedan 2.5 u")

    def test_dias_hasta_agotamiento_con_consumo(self):
        hoy = datetime.date(2026, 5, 30)
        inicio = hoy - datetime.timedelta(days=30)
        # 30 unidades en 30 días = 1 u/día, con 10 en stock => 10 días
        consumos = [(inicio + datetime.timedelta(days=i), 1) for i in range(30)]
        dias = dias_hasta_agotamiento(10, consumos, inicio, hoy)
        self.assertIsNotNone(dias)
        self.assertAlmostEqual(float(dias), 10.0, places=5)

    def test_dias_hasta_agotamiento_sin_consumo(self):
        hoy = datetime.date(2026, 5, 30)
        inicio = hoy - datetime.timedelta(days=30)
        dias = dias_hasta_agotamiento(10, [], inicio, hoy)
        self.assertIsNone(dias)

    def test_dias_hasta_agotamiento_cantidad_none(self):
        hoy = datetime.date(2026, 5, 30)
        inicio = hoy - datetime.timedelta(days=30)
        consumos = [(hoy, 1)]
        self.assertIsNone(dias_hasta_agotamiento(None, consumos, inicio, hoy))


if __name__ == '__main__':
    unittest.main()
