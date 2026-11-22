import unittest
from datetime import date

from health_fefo import fefo


class TestFefo(unittest.TestCase):
    def test_lote_vencido_excluido(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2026, 11, 1), 10)]  # vencido
        res = fefo.ordenar_lotes_fefo(lotes, hoy)
        self.assertEqual(res, [])

    def test_lote_cantidad_cero_excluido(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2026, 12, 1), 0)]
        res = fefo.ordenar_lotes_fefo(lotes, hoy)
        self.assertEqual(res, [])

    def test_orden_por_fecha_ascendente(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2027, 1, 1), 5), (2, date(2026, 12, 1), 3)]
        res = fefo.ordenar_lotes_fefo(lotes, hoy)
        self.assertEqual(res[0][0], 2)
        self.assertEqual(res[1][0], 1)

    def test_empate_fecha_por_lote_id(self):
        hoy = date(2026, 11, 5)
        lotes = [(10, date(2026, 12, 1), 1), (2, date(2026, 12, 1), 1)]
        res = fefo.ordenar_lotes_fefo(lotes, hoy)
        self.assertEqual([r[0] for r in res], [2, 10])

    def test_sin_fecha_al_final_marcado(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, None, 5), (2, date(2026, 12, 1), 3)]
        res = fefo.ordenar_lotes_fefo(lotes, hoy)
        self.assertEqual(res[0][0], 2)
        self.assertEqual(res[1][0], 1)
        self.assertTrue(res[1][3])  # sin_fecha

    def test_seleccion_cubre_exactamente(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2026, 12, 1), 10)]
        ordenados = fefo.ordenar_lotes_fefo(lotes, hoy)
        asignaciones, faltante = fefo.seleccionar_lotes(ordenados, 10)
        self.assertEqual(asignaciones, [(1, 10)])
        self.assertEqual(faltante, 0)

    def test_seleccion_con_faltante(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2026, 12, 1), 5)]
        ordenados = fefo.ordenar_lotes_fefo(lotes, hoy)
        asignaciones, faltante = fefo.seleccionar_lotes(ordenados, 10)
        self.assertEqual(asignaciones, [(1, 5)])
        self.assertEqual(faltante, 5)

    def test_seleccion_multiple_lotes(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2026, 12, 1), 3), (2, date(2026, 12, 15), 5), (3, date(2027, 1, 1), 10)]
        ordenados = fefo.ordenar_lotes_fefo(lotes, hoy)
        asignaciones, faltante = fefo.seleccionar_lotes(ordenados, 7)
        self.assertEqual(asignaciones, [(1, 3), (2, 4)])
        self.assertEqual(faltante, 0)

    def test_seleccion_cantidad_cero(self):
        hoy = date(2026, 11, 5)
        lotes = [(1, date(2026, 12, 1), 5)]
        ordenados = fefo.ordenar_lotes_fefo(lotes, hoy)
        asignaciones, faltante = fefo.seleccionar_lotes(ordenados, 0)
        self.assertEqual(asignaciones, [])
        self.assertEqual(faltante, 0)


if __name__ == '__main__':
    unittest.main()
