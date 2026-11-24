import unittest
from datetime import date

from health_fefo.fefo import clave_fefo, esValido

HOY = date(2026, 11, 24)


def ordenar(entradas):
    """entradas: lista de (nombre, indice_ubicacion, fecha, lote_id)."""
    claves = []
    for nombre, indice, fecha, lote_id in entradas:
        clave = clave_fefo(indice, fecha, lote_id, HOY)
        if clave is not None:
            claves.append((clave, nombre))
    claves.sort(key=lambda x: x[0])
    return [nombre for _, nombre in claves]


class TestEsValido(unittest.TestCase):
    def test_vencido(self):
        self.assertFalse(esValido(date(2026, 11, 23), HOY))

    def test_vence_hoy_es_valido(self):
        self.assertTrue(esValido(HOY, HOY))

    def test_futuro(self):
        self.assertTrue(esValido(date(2027, 1, 1), HOY))

    def test_sin_fecha(self):
        self.assertTrue(esValido(None, HOY))


class TestClaveFefo(unittest.TestCase):
    def test_grupos(self):
        self.assertEqual(clave_fefo(0, date(2027, 1, 1), 5, HOY),
            (0, 0, date(2027, 1, 1), 5))
        self.assertEqual(clave_fefo(0, None, 5, HOY), (0, 1, None, 5))
        self.assertEqual(clave_fefo(0, None, None, HOY),
            (0, 2, None, None))

    def test_vencido_excluido(self):
        self.assertIsNone(clave_fefo(0, date(2026, 1, 1), 5, HOY))
        self.assertEqual(
            ordenar([('vencido', 0, date(2026, 1, 1), 1),
                    ('ok', 0, date(2027, 1, 1), 2)]),
            ['ok'])

    def test_vence_antes_primero(self):
        self.assertEqual(
            ordenar([('A', 0, date(2027, 3, 1), 1),
                    ('B', 0, date(2026, 12, 1), 2)]),
            ['B', 'A'])

    def test_sin_fecha_y_sin_lote_al_final(self):
        self.assertEqual(
            ordenar([('sin_lote', 0, None, None),
                    ('sin_fecha', 0, None, 1),
                    ('con_fecha', 0, date(2027, 1, 1), 2)]),
            ['con_fecha', 'sin_fecha', 'sin_lote'])

    def test_ubicacion_primero(self):
        # Un lote que vence antes en la 2.a ubicación no gana al de la 1.a
        self.assertEqual(
            ordenar([('hija_vence_antes', 1, date(2026, 12, 1), 1),
                    ('origen_sin_fecha', 0, None, 2),
                    ('origen_sin_lote', 0, None, None),
                    ('origen_vence_despues', 0, date(2027, 6, 1), 3)]),
            ['origen_vence_despues', 'origen_sin_fecha',
                'origen_sin_lote', 'hija_vence_antes'])

    def test_empate_por_id(self):
        self.assertEqual(
            ordenar([('id9', 0, date(2027, 1, 1), 9),
                    ('id3', 0, date(2027, 1, 1), 3)]),
            ['id3', 'id9'])
        self.assertEqual(
            ordenar([('id9', 0, None, 9), ('id3', 0, None, 3)]),
            ['id3', 'id9'])
