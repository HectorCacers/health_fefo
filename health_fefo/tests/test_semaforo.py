import unittest
from datetime import date, timedelta

from health_fefo import semaforo


class TestSemaforo(unittest.TestCase):
    def test_semaforo_regla_definitiva(self):
        hoy = date(2026, 11, 5)
        self.assertEqual(semaforo.color_vencimiento(hoy - timedelta(days=1), hoy), "rojo")  # -1 día
        self.assertEqual(semaforo.color_vencimiento(hoy, hoy), "amarillo")  # 0 días
        self.assertEqual(semaforo.color_vencimiento(hoy + timedelta(days=89), hoy), "amarillo")  # 89 días
        self.assertEqual(semaforo.color_vencimiento(hoy + timedelta(days=90), hoy), "amarillo")  # 90 días
        self.assertEqual(semaforo.color_vencimiento(hoy + timedelta(days=91), hoy), "verde")  # 91 días
        self.assertEqual(semaforo.color_vencimiento(None, hoy), "sin_fecha")


if __name__ == '__main__':
    unittest.main()
