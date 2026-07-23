from database.database import Database
from datetime import datetime

class DashboardController:
    def __init__(self):
        self.db = Database()

    def obtener_resumen_dia(self):
        """Obtiene el resumen de ventas del día actual."""
        fecha_actual = datetime.now().strftime("%Y-%m-%d")
        
        # Ventas del día
        query_ventas = """
            SELECT COUNT(*) as cantidad, SUM(total) as total, SUM(subtotal) as subtotal
            FROM ventas 
            WHERE fecha = ?
        """
        resultado = self.db.execute_query(query_ventas, (fecha_actual,))
        datos = resultado[0] if resultado else {'cantidad': 0, 'total': 0, 'subtotal': 0}
        
        cantidad_ventas = datos['cantidad'] or 0
        total_ventas = datos['total'] or 0.0
        subtotal_ventas = datos['subtotal'] or 0.0

        # Productos vendidos (unidades) hoy
        query_unidades = """
            SELECT SUM(cantidad) as unidades
            FROM detalle_venta dv
            JOIN ventas v ON dv.venta_id = v.id
            WHERE v.fecha = ?
        """
        resultado_unidades = self.db.execute_query(query_unidades, (fecha_actual,))
        unidades_vendidas = resultado_unidades[0]['unidades'] if resultado_unidades and resultado_unidades[0]['unidades'] else 0

        # Productos con poco stock
        query_stock_bajo = """
            SELECT COUNT(*) as cantidad
            FROM productos
            WHERE stock <= stock_minimo AND stock_minimo > 0
        """
        resultado_stock = self.db.execute_query(query_stock_bajo)
        productos_bajo_stock = resultado_stock[0]['cantidad'] if resultado_stock else 0

        # Ganancia estimada (solo para ventas del día)
        # Se calcula como: suma de (precio_venta - costo) * cantidad
        query_ganancia = """
            SELECT SUM((dv.precio - p.costo) * dv.cantidad) as ganancia
            FROM detalle_venta dv
            JOIN ventas v ON dv.venta_id = v.id
            JOIN productos p ON dv.producto_id = p.id
            WHERE v.fecha = ? AND dv.producto_id IS NOT NULL
        """
        resultado_ganancia = self.db.execute_query(query_ganancia, (fecha_actual,))
        ganancia = resultado_ganancia[0]['ganancia'] if resultado_ganancia and resultado_ganancia[0]['ganancia'] else 0.0

        return {
            'ventas_dia': total_ventas,
            'cantidad_ventas': cantidad_ventas,
            'unidades_vendidas': unidades_vendidas,
            'productos_bajo_stock': productos_bajo_stock,
            'ganancia_estimada': ganancia,
            'fecha': fecha_actual
        }

    def obtener_ventas_ultimos_dias(self, dias=7):
        """Obtiene el total de ventas de los últimos N días para gráfico."""
        query = """
            SELECT fecha, SUM(total) as total
            FROM ventas
            WHERE fecha >= date('now', ?)
            GROUP BY fecha
            ORDER BY fecha
        """
        params = (f'-{dias} days',)
        resultados = self.db.execute_query(query, params)
        return [{'fecha': row['fecha'], 'total': row['total']} for row in resultados]

    def obtener_top_productos(self, limite=5, dias=30):
        """Obtiene los productos más vendidos de los últimos N días."""
        query = """
            SELECT p.id, p.descripcion, p.codigo, SUM(dv.cantidad) as total_vendido,
                   SUM(dv.subtotal) as total_ingresos
            FROM detalle_venta dv
            JOIN ventas v ON dv.venta_id = v.id
            JOIN productos p ON dv.producto_id = p.id
            WHERE v.fecha >= date('now', ?)
            GROUP BY p.id
            ORDER BY total_vendido DESC
            LIMIT ?
        """
        resultados = self.db.execute_query(query, (f'-{dias} days', limite))
        return [dict(row) for row in resultados]