import unittest

from health_fefo.alertas_inventario import (
    filas_reporte, nivel_configurado, nombre_estado, resumen)
from health_fefo.factura_salida import SIN_DATO


def nivel(producto, actual, minimo=0, seguridad=0, maximo=0,
        ubicacion='Almacén'):
    return {
        'producto': producto, 'ubicacion': ubicacion,
        'cantidad_actual': actual, 'minimo': minimo,
        'seguridad': seguridad, 'maximo': maximo,
        }


class TestFilasReporte(unittest.TestCase):
    def setUp(self):
        self.niveles = [
            nivel('Zinc', 500, minimo=100, seguridad=20, maximo=600),
            nivel('Suero', 150, minimo=200, seguridad=50, maximo=500),
            nivel('Amoxicilina', 10, minimo=100, seguridad=30, maximo=400),
            nivel('Aspirina', 80, minimo=100, seguridad=20, maximo=300),
            nivel('Acetaminofén', 5, minimo=50, seguridad=10, maximo=200),
            nivel('Sin nivel', 3),
            ]

    def test_orden_por_grupo_y_producto(self):
        filas = filas_reporte(self.niveles)
        self.assertEqual(
            [(f['estado'], f['producto']) for f in filas], [
                ('Crítico', 'Acetaminofén'),
                ('Crítico', 'Amoxicilina'),
                ('Bajo', 'Aspirina'),
                ('Bajo', 'Suero'),
                ('Normal', 'Zinc'),
                ])

    def test_orden_por_ubicacion_dentro_del_producto(self):
        filas = filas_reporte([
                nivel('Suero', 1, minimo=5, ubicacion='Farmacia'),
                nivel('Suero', 1, minimo=5, ubicacion='Bodega'),
                ])
        self.assertEqual(
            [f['ubicacion'] for f in filas], ['Bodega', 'Farmacia'])

    def test_productos_sin_nivel_se_omiten(self):
        filas = filas_reporte(self.niveles)
        self.assertNotIn('Sin nivel', [f['producto'] for f in filas])
        self.assertEqual(filas_reporte([nivel('X', 0, None, None, None)]), [])

    def test_solo_maximo_cuenta_como_configurado(self):
        filas = filas_reporte([nivel('X', 10, maximo=50)])
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]['estado'], 'Normal')

    def test_cantidad_sugerida(self):
        filas = {f['producto']: f for f in filas_reporte(self.niveles)}
        self.assertEqual(filas['Suero']['cantidad_sugerida'], '350.00')
        self.assertEqual(filas['Suero']['valor_cantidad_sugerida'], 350)
        self.assertEqual(filas['Amoxicilina']['cantidad_sugerida'], '390.00')
        self.assertEqual(filas['Zinc']['cantidad_sugerida'], SIN_DATO)
        self.assertIsNone(filas['Zinc']['valor_cantidad_sugerida'])

    def test_textos_formateados(self):
        fila = filas_reporte([nivel('Suero', 1500, minimo=2000, maximo=5000,
                    ubicacion=None)])[0]
        self.assertEqual(fila['cantidad_actual'], '1,500.00')
        self.assertEqual(fila['seguridad'], '0.00')
        self.assertEqual(fila['ubicacion'], SIN_DATO)


class TestResumen(unittest.TestCase):
    def test_conteos(self):
        filas = filas_reporte([
                nivel('A', 1, minimo=10, seguridad=2),
                nivel('B', 5, minimo=10, seguridad=2),
                nivel('C', 6, minimo=10, seguridad=2),
                nivel('D', 50, minimo=10, seguridad=2),
                nivel('E', 0),
                ])
        self.assertEqual(resumen(filas),
            {'Crítico': 1, 'Bajo': 2, 'Normal': 1})

    def test_sin_filas(self):
        self.assertEqual(resumen([]), {'Crítico': 0, 'Bajo': 0, 'Normal': 0})


class TestAuxiliares(unittest.TestCase):
    def test_nivel_configurado(self):
        self.assertFalse(nivel_configurado(None, 0, 0.0))
        self.assertTrue(nivel_configurado(0, 0, 10))

    def test_nombre_estado(self):
        self.assertEqual(nombre_estado(''), 'Normal')
        self.assertEqual(nombre_estado('Bajo'), 'Bajo')
