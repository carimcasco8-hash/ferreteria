from database.database import Database
from models.venta import Venta, DetalleVenta

class VentaController:
    def __init__(self):
        self.db = Database()

    def obtener_todas(self, limite=100, offset=0):
        """Obtiene todas las ventas ordenadas por fecha descendente."""
        query = """
            SELECT * FROM ventas 
            ORDER BY fecha DESC, hora DESC 
            LIMIT ? OFFSET ?
        """
        resultados = self.db.execute_query(query, (limite, offset))
        return [Venta.from_row(row) for row in resultados]

    def obtener_por_id(self, id):
        """Obtiene una venta por su ID."""
        query = "SELECT * FROM ventas WHERE id = ?"
        resultado = self.db.execute_query(query, (id,))
        if resultado:
            return Venta.from_row(resultado[0])
        return None

    def obtener_detalles(self, venta_id):
        """Obtiene los detalles de una venta."""
        query = """
            SELECT * FROM detalle_venta 
            WHERE venta_id = ? 
            ORDER BY id
        """
        resultados = self.db.execute_query(query, (venta_id,))
        return [DetalleVenta(
            producto_id=row['producto_id'],
            descripcion=row['descripcion'],
            cantidad=row['cantidad'],
            precio=row['precio']
        ) for row in resultados]

    def obtener_detalles_con_producto(self, venta_id):
        """
        Obtiene los detalles de una venta incluyendo el código y categoría del producto 
        si existe (para mostrarlo en el detalle).
        """
        query = """
            SELECT dv.*, p.codigo, p.categoria 
            FROM detalle_venta dv
            LEFT JOIN productos p ON dv.producto_id = p.id
            WHERE dv.venta_id = ?
            ORDER BY dv.id
        """
        return self.db.execute_query(query, (venta_id,))

    def eliminar_venta(self, venta_id):
        """Elimina una venta y sus detalles (cascade)."""
        query = "DELETE FROM ventas WHERE id = ?"
        self.db.execute_query(query, (venta_id,), commit=True)

    def obtener_configuracion(self):
        """Obtiene la configuración del comercio para imprimir tickets."""
        query = "SELECT * FROM configuracion WHERE id = 1"
        resultado = self.db.execute_query(query)
        return resultado[0] if resultado else None

    def generar_ticket_texto(self, venta_id):
        """Genera el texto del ticket para una venta existente."""
        venta = self.obtener_por_id(venta_id)
        if not venta:
            raise ValueError("Venta no encontrada")
        detalles = self.obtener_detalles_con_producto(venta_id)
        config = self.obtener_configuracion()

        # Formatear ticket similar al de caja
        line = "=" * 32
        ticket = []
        ticket.append(line)
        if config:
            ticket.append(config['nombre'].center(32))
            ticket.append(config['direccion'].center(32))
            if config['telefono']:
                ticket.append(f"Tel: {config['telefono']}".center(32))
            if config['instagram']:
                ticket.append(f"IG: {config['instagram']}".center(32))
            if config['facebook']:
                ticket.append(f"FB: {config['facebook']}".center(32))
        ticket.append(line)
        ticket.append(f"Venta #{venta_id}".center(32))
        ticket.append(f"{venta.fecha} {venta.hora}".center(32))
        ticket.append(line)
        ticket.append("")

        for detalle in detalles:
            desc = detalle['descripcion']
            if len(desc) > 20:
                desc = desc[:20] + "..."
            cantidad = detalle['cantidad']
            precio = detalle['precio']
            subtotal = cantidad * precio
            ticket.append(f"{cantidad} x {desc}")
            ticket.append(f"${precio:.2f}  (${subtotal:.2f})".rjust(32))
            ticket.append("")

        ticket.append(line)
        ticket.append(f"TOTAL".ljust(20) + f"${venta.total:.2f}".rjust(12))
        ticket.append(line)
        ticket.append("")
        footer = (config['ticket_footer'] or "").strip() if config and 'ticket_footer' in config.keys() else ""
        ticket.append((footer or "¡Gracias por su compra!").center(32))
        ticket.append("")
        ticket.append(line)
        ticket.append("")
        return "\n".join(ticket)
