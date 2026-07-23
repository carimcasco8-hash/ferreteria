import os

from database.database import Database
from models.producto import Producto

class StockController:
    def __init__(self):
        self.db = Database()

    def obtener_todos(self):
        """Obtiene todos los productos ordenados por descripción."""
        query = "SELECT * FROM productos ORDER BY descripcion"
        resultados = self.db.execute_query(query)
        return [Producto.from_row(row) for row in resultados]

    def buscar(self, texto):
        """Busca productos por código, código de barras, descripción o categoría."""
        query = """
            SELECT * FROM productos
            WHERE codigo LIKE ?
               OR codigo_barras LIKE ?
               OR descripcion LIKE ?
               OR categoria LIKE ?
            ORDER BY descripcion
        """
        like_text = f"%{texto}%"
        resultados = self.db.execute_query(query, (like_text, like_text, like_text, like_text))
        return [Producto.from_row(row) for row in resultados]

    def actualizar_stock(self, producto_id, nuevo_stock, motivo="Ajuste manual", usuario=""):
        """Actualiza el stock de un producto y registra el movimiento."""
        if nuevo_stock < 0:
            raise ValueError("El stock no puede ser negativo")
        # Obtener stock actual
        resultado = self.db.execute_query("SELECT stock FROM productos WHERE id = ?", (producto_id,))
        if not resultado:
            raise ValueError("Producto no encontrado")
        stock_anterior = resultado[0]['stock']
        # Actualizar
        query = "UPDATE productos SET stock = ? WHERE id = ?"
        self.db.execute_query(query, (nuevo_stock, producto_id), commit=True)
        # Registrar movimiento
        diferencia = nuevo_stock - stock_anterior
        tipo = "entrada" if diferencia > 0 else "salida" if diferencia < 0 else "ajuste"
        self.db.registrar_movimiento_stock(
            producto_id, tipo, abs(diferencia),
            stock_anterior, nuevo_stock, motivo, usuario
        )

    def obtener_movimientos(self, producto_id=None, limite=100, offset=0):
        return self.db.obtener_movimientos_stock(producto_id, limite, offset)

    def extraer_productos_desde_excel(self, ruta):
        """Lee productos desde un archivo Excel (.xlsx/.xlsm) y devuelve objetos Producto."""
        if not os.path.exists(ruta):
            raise FileNotFoundError("No se encontró el archivo seleccionado")

        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise ImportError("La librería openpyxl no está instalada. Ejecute: pip install openpyxl") from exc

        workbook = load_workbook(ruta, read_only=True, data_only=True)
        try:
            hoja = workbook.active
            filas = list(hoja.iter_rows(values_only=True))
            if not filas:
                return []

            encabezados = [self._normalizar_texto(valor) for valor in filas[0]]
            productos = []

            for fila in filas[1:]:
                if not any(valor not in (None, "") for valor in fila):
                    continue

                datos = dict(zip(encabezados, fila))
                codigo = str(self._obtener_valor(datos, "codigo") or "").strip()
                descripcion = str(self._obtener_valor(datos, "descripcion") or "").strip()
                if not codigo or not descripcion:
                    continue

                productos.append(Producto(
                    codigo=codigo,
                    codigo_barras=str(self._obtener_valor(datos, "codigo_barras") or "").strip(),
                    descripcion=descripcion,
                    categoria=str(self._obtener_valor(datos, "categoria") or "").strip(),
                    costo=float(self._obtener_valor(datos, "costo") or 0),
                    precio=float(self._obtener_valor(datos, "precio") or 0),
                    precio_mayorista=float(self._obtener_valor(datos, "precio_mayorista") or 0),
                    cantidad_mayorista=int(self._obtener_valor(datos, "cantidad_mayorista") or 0),
                    stock=int(self._obtener_valor(datos, "stock") or 0),
                    stock_minimo=int(self._obtener_valor(datos, "stock_minimo") or 0),
                    imagen=""
                ))

            return productos
        finally:
            workbook.close()

    def importar_desde_excel(self, ruta):
        """Importa productos desde un Excel y los inserta o actualiza en la base de datos."""
        productos = self.extraer_productos_desde_excel(ruta)
        importados = 0

        for producto in productos:
            existente = self.db.execute_query("SELECT id FROM productos WHERE codigo = ?", (producto.codigo,))
            if existente:
                self.db.execute_query(
                    """
                    UPDATE productos
                    SET codigo_barras = ?, descripcion = ?, categoria = ?, costo = ?, precio = ?,
                        precio_mayorista = ?, cantidad_mayorista = ?, stock = ?, stock_minimo = ?
                    WHERE id = ?
                    """,
                    (producto.codigo_barras, producto.descripcion, producto.categoria, producto.costo,
                     producto.precio, producto.precio_mayorista, producto.cantidad_mayorista,
                     producto.stock, producto.stock_minimo, existente[0]['id']),
                    commit=True
                )
            else:
                self.db.execute_query(
                    """
                    INSERT INTO productos (codigo, codigo_barras, descripcion, categoria, costo, precio,
                        precio_mayorista, cantidad_mayorista, stock, stock_minimo, imagen)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (producto.codigo, producto.codigo_barras, producto.descripcion, producto.categoria,
                     producto.costo, producto.precio, producto.precio_mayorista, producto.cantidad_mayorista,
                     producto.stock, producto.stock_minimo, producto.imagen),
                    commit=True
                )
            importados += 1

        return importados

    def _normalizar_texto(self, valor):
        if valor is None:
            return ""
        return str(valor).strip().lower().replace(" ", "_")

    def _obtener_valor(self, datos, clave):
        clave_normalizada = self._normalizar_texto(clave)
        for nombre, valor in datos.items():
            if self._normalizar_texto(nombre) == clave_normalizada:
                return valor
        return None
