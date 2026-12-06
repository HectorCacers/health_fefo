import unittest
from datetime import date
from decimal import Decimal

from health_fefo.factura_salida import (
    MENSAJE_FALTA_AREA, SIN_DATO, SIN_LINEAS, avisos_sin_lineas, costo_total,
    falta_area_destino, formatear_numero, linea_factura, texto, texto_area,
    texto_fecha, totales)


class TestCostoTotal(unittest.TestCase):
    def test_cantidad_por_costo(self):
        self.assertEqual(costo_total(100, Decimal('0.2500')), Decimal('25.00'))

    def test_cantidad_float(self):
        # Las cantidades de stock.move son float
        self.assertEqual(costo_total(3.0, Decimal('1.10')), Decimal('3.30'))

    def test_redondeo_a_centavos(self):
        self.assertEqual(costo_total(3, Decimal('0.3333')), Decimal('1.00'))
        self.assertEqual(costo_total(1, Decimal('0.005')), Decimal('0.01'))

    def test_sin_costo_es_cero(self):
        self.assertEqual(costo_total(5, None), Decimal('0.00'))

    def test_sin_cantidad_es_cero(self):
        self.assertEqual(costo_total(None, Decimal('2')), Decimal('0.00'))


class TestTextos(unittest.TestCase):
    def test_texto_vacio(self):
        self.assertEqual(texto(None), SIN_DATO)
        self.assertEqual(texto(''), SIN_DATO)

    def test_texto_con_valor(self):
        self.assertEqual(texto('L-10'), 'L-10')

    def test_fecha(self):
        self.assertEqual(texto_fecha(date(2027, 3, 31)), '31/03/2027')

    def test_sin_fecha(self):
        self.assertEqual(texto_fecha(None), SIN_DATO)

    def test_formatear_numero(self):
        self.assertEqual(formatear_numero(Decimal('1234.5')), '1,234.50')
        self.assertEqual(formatear_numero(10, 0), '10')
        self.assertEqual(formatear_numero(Decimal('0.25'), 4), '0.2500')


class TestTextoArea(unittest.TestCase):
    def test_valor_normal(self):
        self.assertEqual(texto_area('Farmacia de prueba'), 'Farmacia de prueba')

    def test_quita_espacios_sobrantes(self):
        self.assertEqual(texto_area('  Emergencia  '), 'Emergencia')

    def test_vacio(self):
        self.assertEqual(texto_area(None), SIN_DATO)
        self.assertEqual(texto_area(''), SIN_DATO)

    def test_solo_espacios(self):
        self.assertEqual(texto_area('   '), SIN_DATO)
        self.assertEqual(texto_area('\t \n'), SIN_DATO)


class TestLineaFactura(unittest.TestCase):
    def test_linea_con_lote(self):
        linea = linea_factura('MED-001', 'Producto A', 'u', 'L-10',
            date(2027, 1, 15), 10, Decimal('2.50'))
        self.assertEqual(linea['codigo'], 'MED-001')
        self.assertEqual(linea['lote'], 'L-10')
        self.assertEqual(linea['vencimiento'], '15/01/2027')
        self.assertEqual(linea['cantidad'], '10.00')
        self.assertEqual(linea['costo_unitario'], '2.5000')
        self.assertEqual(linea['costo_total'], '25.00')
        self.assertEqual(linea['valor_costo_total'], Decimal('25.00'))

    def test_linea_sin_lote_ni_fecha(self):
        linea = linea_factura('MED-002', 'Producto B', 'u', None, None,
            4, Decimal('1'))
        self.assertEqual(linea['lote'], SIN_DATO)
        self.assertEqual(linea['vencimiento'], SIN_DATO)
        self.assertEqual(linea['costo_total'], '4.00')

    def test_linea_lote_sin_fecha(self):
        linea = linea_factura('MED-003', 'Producto C', 'u', 'L-11', None,
            1, Decimal('1'))
        self.assertEqual(linea['lote'], 'L-11')
        self.assertEqual(linea['vencimiento'], SIN_DATO)

    def test_linea_sin_codigo(self):
        linea = linea_factura(None, 'Producto D', None, None, None, 1, None)
        self.assertEqual(linea['codigo'], SIN_DATO)
        self.assertEqual(linea['unidad'], SIN_DATO)
        self.assertEqual(linea['costo_total'], '0.00')

    def test_digitos_de_unidad(self):
        linea = linea_factura('X', 'Producto E', 'u', None, None, 7, 1,
            digitos_unidad=0)
        self.assertEqual(linea['cantidad'], '7')


class TestTotales(unittest.TestCase):
    def test_suma(self):
        lineas = [
            linea_factura('A', 'A', 'u', 'L-1', date(2027, 1, 1), 100,
                Decimal('0.25')),
            linea_factura('B', 'B', 'u', None, None, 20, Decimal('1.10')),
            ]
        t = totales(lineas)
        self.assertEqual(t['valor_cantidad'], Decimal('120'))
        self.assertEqual(t['valor_costo_total'], Decimal('47.00'))
        self.assertEqual(t['cantidad'], '120.00')
        self.assertEqual(t['costo_total'], '47.00')

    def test_sin_lineas(self):
        t = totales([])
        self.assertEqual(t['cantidad'], '0.00')
        self.assertEqual(t['costo_total'], '0.00')


class TestAvisoSinLineas(unittest.TestCase):
    def test_envio_sin_lineas_muestra_aviso(self):
        self.assertEqual(avisos_sin_lineas([]), ['Sin líneas registradas'])
        self.assertEqual(SIN_LINEAS, 'Sin líneas registradas')

    def test_envio_sin_lineas_total_cero(self):
        self.assertEqual(totales([])['costo_total'], '0.00')

    def test_envio_con_lineas_sin_aviso(self):
        linea = linea_factura('P01', 'Suero', 'u', None, None, 5,
            Decimal('1.50'))
        self.assertEqual(avisos_sin_lineas([linea]), [])


class TestAreaObligatoriaAlAsignar(unittest.TestCase):
    """Criterio que usa stock.shipment.out.assign para exigir el área."""

    def test_area_vacia_falla(self):
        self.assertTrue(falta_area_destino(None))
        self.assertTrue(falta_area_destino(''))

    def test_solo_espacios_falla(self):
        self.assertTrue(falta_area_destino('   '))
        self.assertTrue(falta_area_destino('\t \n'))

    def test_area_valida_pasa(self):
        self.assertFalse(falta_area_destino('Farmacia de prueba'))
        self.assertFalse(falta_area_destino('  Emergencia  '))

    def test_mensaje(self):
        self.assertEqual(MENSAJE_FALTA_AREA,
            'Indique el área de destino antes de asignar el envío.')
