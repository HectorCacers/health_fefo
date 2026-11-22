import unittest
from datetime import date, timedelta

from health_fefo import consumo


class TestConsumo(unittest.TestCase):
    def test_tasa_consumo_diaria_basica(self):
        inicio = date(2026, 1, 1)
        fin = date(2026, 1, 11)  # 10 días
        consumos = [(date(2026, 1, 2), 10), (date(2026, 1, 5), 10)]
        tasa = consumo.tasa_consumo_diaria(consumos, inicio, fin)
        self.assertAlmostEqual(tasa, 2.0)

    def test_tasa_consumo_excluye_fuera_de_rango(self):
        inicio = date(2026, 1, 1)
        fin = date(2026, 1, 11)
        consumos = [(date(2025, 12, 31), 100), (date(2026, 1, 5), 10), (date(2026, 1, 12), 100)]
        tasa = consumo.tasa_consumo_diaria(consumos, inicio, fin)
        self.assertAlmostEqual(tasa, 1.0)

    def test_tasa_consumo_periodo_invalido(self):
        self.assertEqual(consumo.tasa_consumo_diaria([], date(2026, 1, 1), date(2026, 1, 1)), 0.0)
        self.assertEqual(consumo.tasa_consumo_diaria([], None, date(2026, 1, 1)), 0.0)

    def test_dias_hasta_agotamiento(self):
        self.assertEqual(consumo.dias_hasta_agotamiento(100, 10), 10)
        self.assertEqual(consumo.dias_hasta_agotamiento(5, 10), 0)
        self.assertEqual(consumo.dias_hasta_agotamiento(0, 10), 0)
        self.assertIsNone(consumo.dias_hasta_agotamiento(100, 0))
        self.assertIsNone(consumo.dias_hasta_agotamiento(100, -1))
        self.assertIsNone(consumo.dias_hasta_agotamiento(None, 10))

    def test_nivel_alerta(self):
        self.assertEqual(consumo.nivel_alerta(0, 10), "critico")
        self.assertEqual(consumo.nivel_alerta(5, 10), "bajo")
        self.assertEqual(consumo.nivel_alerta(10, 10), "bajo")
        self.assertEqual(consumo.nivel_alerta(11, 10), "normal")
        self.assertEqual(consumo.nivel_alerta(None, 10), "sin_datos")
        self.assertEqual(consumo.nivel_alerta(8, 5, stock_seguridad=10), "bajo")

    def test_proyectar_agotamiento(self):
        inicio = date(2026, 1, 1)
        fin = date(2026, 1, 11)
        consumos = [(date(2026, 1, 5), 20)]  # tasa 2/día
        ref = date(2026, 1, 11)
        tasa, dias, fecha_agot = consumo.proyectar_agotamiento(10, consumos, inicio, fin, ref)
        self.assertAlmostEqual(tasa, 2.0)
        self.assertEqual(dias, 5)
        self.assertEqual(fecha_agot, date(2026, 1, 16))

    def test_proyectar_sin_consumo(self):
        inicio = date(2026, 1, 1)
        fin = date(2026, 1, 11)
        tasa, dias, fecha_agot = consumo.proyectar_agotamiento(10, [], inicio, fin, date(2026, 1, 11))
        self.assertEqual(tasa, 0.0)
        self.assertIsNone(dias)
        self.assertIsNone(fecha_agot)


if __name__ == '__main__':
    unittest.main()
