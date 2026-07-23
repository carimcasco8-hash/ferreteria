import unittest

from controllers.caja_controller import CajaController


class TicketPrintingTests(unittest.TestCase):
    def test_generar_ticket_texto_incluye_total_y_saludo(self):
        controller = CajaController()
        ticket = controller._generar_texto_ticket(
            {'total': 1250.0},
            [{'descripcion': 'Clavos', 'cantidad': 2, 'precio': 500.0, 'subtotal': 1000.0}],
            {'nombre': 'Mi Tienda', 'direccion': 'Calle 123', 'telefono': '', 'instagram': '', 'facebook': ''}
        )

        self.assertIn('Mi Tienda', ticket)
        self.assertIn('Clavos', ticket)
        self.assertIn('TOTAL', ticket)
        self.assertIn('Gracias', ticket)


if __name__ == '__main__':
    unittest.main()
