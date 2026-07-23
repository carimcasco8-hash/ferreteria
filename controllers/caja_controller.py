import os
import sqlite3
import subprocess
import sys
from datetime import datetime

from database.database import Database
from models.producto import Producto
from models.venta import Venta, DetalleVenta

class CajaController:
    def __init__(self):
        self.db = Database()
        self.venta_actual = None
        self.detalles_actuales = []

    def buscar_productos(self, texto):
        """Busca productos por código, código de barras o descripción."""
        query = """
            SELECT * FROM productos 
            WHERE codigo LIKE ? 
               OR codigo_barras LIKE ? 
               OR descripcion LIKE ?
            ORDER BY descripcion
            LIMIT 20
        """
        like_text = f"%{texto}%"
        resultados = self.db.execute_query(query, (like_text, like_text, like_text))
        return [Producto.from_row(row) for row in resultados]

    def obtener_producto_por_codigo(self, codigo):
        """Obtiene un producto por su código (exacto)."""
        query = "SELECT * FROM productos WHERE codigo = ? OR codigo_barras = ?"
        resultado = self.db.execute_query(query, (codigo, codigo))
        if resultado:
            return Producto.from_row(resultado[0])
        return None

    def obtener_producto_por_id(self, id):
        query = "SELECT * FROM productos WHERE id = ?"
        resultado = self.db.execute_query(query, (id,))
        if resultado:
            return Producto.from_row(resultado[0])
        return None

    def agregar_detalle(self, producto, cantidad=1):
        """Agrega un producto al carrito actual."""
        if producto.stock < cantidad:
            raise ValueError(f"Stock insuficiente. Disponible: {producto.stock}")

        precio = producto.obtener_precio_efectivo(cantidad)

        # Verificar si ya está en el carrito
        for detalle in self.detalles_actuales:
            if detalle.producto_id == producto.id:
                nueva_cantidad = detalle.cantidad + cantidad
                if producto.stock < nueva_cantidad:
                    raise ValueError(f"Stock insuficiente para {producto.descripcion}")
                detalle.cantidad = nueva_cantidad
                # Re-aplicar precio mayorista según cantidad total
                precio_final = producto.obtener_precio_efectivo(nueva_cantidad)
                detalle.precio = precio_final
                detalle.subtotal = nueva_cantidad * precio_final
                return

        # Nuevo detalle
        detalle = DetalleVenta(
            producto_id=producto.id,
            descripcion=producto.descripcion,
            cantidad=cantidad,
            precio=precio
        )
        self.detalles_actuales.append(detalle)

    def agregar_articulo_libre(self, descripcion, cantidad, precio):
        """Agrega un artículo libre (no registrado en BD)."""
        if cantidad <= 0 or precio < 0:
            raise ValueError("Cantidad y precio deben ser válidos")
        detalle = DetalleVenta(
            producto_id=None,
            descripcion=descripcion,
            cantidad=cantidad,
            precio=precio
        )
        self.detalles_actuales.append(detalle)

    def modificar_cantidad(self, index, nueva_cantidad):
        """Modifica la cantidad de un detalle en el carrito."""
        if index < 0 or index >= len(self.detalles_actuales):
            raise IndexError("Índice inválido")
        detalle = self.detalles_actuales[index]
        if detalle.producto_id is not None:
            producto = self.obtener_producto_por_id(detalle.producto_id)
            if producto and nueva_cantidad > producto.stock:
                raise ValueError(f"Stock insuficiente. Máximo: {producto.stock}")
        if nueva_cantidad <= 0:
            self.eliminar_detalle(index)
            return
        detalle.cantidad = nueva_cantidad
        detalle.subtotal = nueva_cantidad * detalle.precio

    def eliminar_detalle(self, index):
        """Elimina un detalle del carrito por índice."""
        if 0 <= index < len(self.detalles_actuales):
            del self.detalles_actuales[index]

    def get_total(self):
        """Calcula el total del carrito."""
        return sum(d.subtotal for d in self.detalles_actuales)

    def get_subtotal(self):
        return self.get_total()

    def guardar_venta(self, usuario=""):
        """Guarda la venta en la base de datos y descuenta el stock."""
        if not self.detalles_actuales:
            raise ValueError("No hay productos en el carrito")

        fecha, hora = Database.current_datetime()
        total = self.get_total()
        subtotal = total

        # Insertar cabecera de venta
        query_venta = "INSERT INTO ventas (fecha, hora, subtotal, total) VALUES (?, ?, ?, ?)"
        venta_id = self.db.execute_query(query_venta, (fecha, hora, subtotal, total), commit=True)

        # Insertar detalles y descontar stock
        for detalle in self.detalles_actuales:
            query_detalle = """
                INSERT INTO detalle_venta (venta_id, producto_id, descripcion, cantidad, precio, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            self.db.execute_query(query_detalle, 
                                 (venta_id, detalle.producto_id, detalle.descripcion, 
                                  detalle.cantidad, detalle.precio, detalle.subtotal),
                                 commit=False)

            # Descontar stock si es producto registrado
            if detalle.producto_id is not None:
                query_stock = "UPDATE productos SET stock = stock - ? WHERE id = ?"
                self.db.execute_query(query_stock, (detalle.cantidad, detalle.producto_id), commit=False)
                # Registrar movimiento de stock
                resultado = self.db.execute_query("SELECT stock FROM productos WHERE id = ?", (detalle.producto_id,))
                stock_nuevo = resultado[0]['stock'] if resultado else 0
                stock_anterior = stock_nuevo + detalle.cantidad
                self.db.registrar_movimiento_stock(
                    detalle.producto_id, "salida", detalle.cantidad,
                    stock_anterior, stock_nuevo, f"Venta #{venta_id}", usuario
                )

        self.db.conn.commit()

        # Limpiar carrito
        self.detalles_actuales = []
        return venta_id

    def obtener_configuracion(self):
        """Devuelve la configuración del comercio como un diccionario."""
        resultado = self.db.execute_query("SELECT * FROM configuracion WHERE id = 1")
        if not resultado:
            return None
        config = resultado[0]
        if isinstance(config, sqlite3.Row):
            config = {key: config[key] for key in config.keys()}
        return config

    def guardar_configuracion(self, configuracion):
        """Guarda o actualiza la configuración del comercio."""
        query = '''
            INSERT INTO configuracion (id, nombre, direccion, telefono, instagram, facebook, logo, impresora, ticket_footer)
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                nombre=excluded.nombre,
                direccion=excluded.direccion,
                telefono=excluded.telefono,
                instagram=excluded.instagram,
                facebook=excluded.facebook,
                logo=excluded.logo,
                impresora=excluded.impresora,
                ticket_footer=excluded.ticket_footer
        '''
        params = (
            configuracion.get('nombre', ''),
            configuracion.get('direccion', ''),
            configuracion.get('telefono', ''),
            configuracion.get('instagram', ''),
            configuracion.get('facebook', ''),
            configuracion.get('logo', ''),
            configuracion.get('impresora', ''),
            configuracion.get('ticket_footer', ''),
        )
        self.db.execute_query(query, params, commit=True)

    def imprimir_ticket(self, venta_id):
        """Imprime el ticket usando la impresora configurada o la impresora predeterminada del sistema."""
        query_venta = "SELECT * FROM ventas WHERE id = ?"
        venta_data = self.db.execute_query(query_venta, (venta_id,))
        if not venta_data:
            raise ValueError("Venta no encontrada")

        query_detalles = """
            SELECT * FROM detalle_venta WHERE venta_id = ?
        """
        detalles = self.db.execute_query(query_detalles, (venta_id,))

        config = self.db.execute_query("SELECT * FROM configuracion WHERE id = 1")
        config = config[0] if config else None
        config = self._row_to_dict(config)

        ticket = self._generar_texto_ticket(venta_data[0], detalles, config)
        impresora_ok = self._enviar_a_impresora(ticket, config)
        return impresora_ok, ticket

    def _enviar_a_impresora(self, ticket, config=None):
        """Intenta imprimir en Windows o en una impresora configurada; si falla, retorna False."""
        nombre_impresora = None
        if config and isinstance(config, sqlite3.Row):
            config = self._row_to_dict(config)
        if config and isinstance(config, dict):
            nombre_impresora = config.get('impresora')

        if os.name == 'nt':
            try:
                import win32print
            except ImportError:
                return False

            if not nombre_impresora:
                nombre_impresora = win32print.GetDefaultPrinter()

            if not nombre_impresora:
                return False

            try:
                hprinter = win32print.OpenPrinter(nombre_impresora)
                win32print.StartDocPrinter(hprinter, 1, ("Ticket", None, "RAW"))
                win32print.StartPagePrinter(hprinter)
                win32print.WritePrinter(hprinter, ticket.encode('utf-8') + b'\n')
                win32print.EndPagePrinter(hprinter)
                win32print.EndDocPrinter(hprinter)
                win32print.ClosePrinter(hprinter)
                return True
            except Exception:
                return False

        try:
            if nombre_impresora:
                subprocess.run(["lp", "-d", nombre_impresora], input=ticket.encode('utf-8'), check=False)
            else:
                subprocess.run(["lpr"], input=ticket.encode('utf-8'), check=False)
            return True
        except Exception:
            return False

    def _fallback_ticket(self, ticket):
        """Fallback simple para permitir mostrar el texto del ticket si no se pudo imprimir."""
        print(ticket)
        return False

    def _row_to_dict(self, row):
        if isinstance(row, sqlite3.Row):
            return {key: row[key] for key in row.keys()}
        return row

    def _generar_texto_ticket(self, venta, detalles, config):
        """Genera el texto del ticket formateado para 80mm."""
        config = self._row_to_dict(config)
        line = "=" * 32
        ticket = []
        ticket.append(line)
        
        # Encabezado del comercio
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
        ticket.append("")

        # Detalle de productos
        for detalle in detalles:
            desc = detalle['descripcion']
            if len(desc) > 20:
                desc = desc[:20] + "..."
            cantidad = detalle['cantidad']
            precio = detalle['precio']
            subtotal = detalle['subtotal']
            ticket.append(f"{cantidad} x {desc}")
            ticket.append(f"${precio:.2f}  (${subtotal:.2f})".rjust(32))
            ticket.append("")

        ticket.append(line)
        ticket.append(f"TOTAL".ljust(20) + f"${venta['total']:.2f}".rjust(12))
        ticket.append(line)
        ticket.append("")
        footer = ""
        if config:
            footer = (config.get('ticket_footer') or "").strip()
        ticket.append((footer or "¡Gracias por su compra!").center(32))
        ticket.append("")
        ticket.append(line)
        ticket.append("")

        return "\n".join(ticket)
