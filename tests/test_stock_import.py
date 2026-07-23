import os
import tempfile
import unittest
from openpyxl import Workbook

from controllers.stock_controller import StockController


class StockImportTests(unittest.TestCase):
    def test_extraer_productos_desde_excel(self):
        controller = StockController()
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            ruta = tmp.name

        try:
            wb = Workbook()
            ws = wb.active
            ws.append(['codigo', 'descripcion', 'categoria', 'precio', 'stock', 'stock_minimo'])
            ws.append(['P001', 'Arroz 1kg', 'Almacén', 1200, 20, 5])
            ws.append(['P002', 'Leche 1L', 'Lácteos', 900, 10, 3])
            wb.save(ruta)

            productos = controller.extraer_productos_desde_excel(ruta)

            self.assertEqual(len(productos), 2)
            self.assertEqual(productos[0].codigo, 'P001')
            self.assertEqual(productos[0].descripcion, 'Arroz 1kg')
            self.assertEqual(productos[0].precio, 1200)
            self.assertEqual(productos[0].stock, 20)
        finally:
            if os.path.exists(ruta):
                os.remove(ruta)


if __name__ == '__main__':
    unittest.main()
