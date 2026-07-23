from database.database import Database
from models.producto import Producto

class ProductoController:
    def __init__(self):
        self.db = Database()

    def obtener_todos(self):
        """Obtiene todos los productos ordenados por descripción."""
        query = "SELECT * FROM productos ORDER BY descripcion"
        resultados = self.db.execute_query(query)
        return [Producto.from_row(row) for row in resultados]

    def buscar(self, texto):
        """Busca productos por código, código de barras o descripción."""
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

    def obtener_por_id(self, id):
        """Obtiene un producto por su ID."""
        query = "SELECT * FROM productos WHERE id = ?"
        resultado = self.db.execute_query(query, (id,))
        if resultado:
            return Producto.from_row(resultado[0])
        return None

    def obtener_por_codigo(self, codigo):
        """Obtiene un producto por su código exacto."""
        query = "SELECT * FROM productos WHERE codigo = ?"
        resultado = self.db.execute_query(query, (codigo,))
        if resultado:
            return Producto.from_row(resultado[0])
        return None

    def agregar(self, producto):
        """Agrega un nuevo producto a la base de datos."""
        # Validar que el código no exista
        existente = self.obtener_por_codigo(producto.codigo)
        if existente:
            raise ValueError(f"Ya existe un producto con el código '{producto.codigo}'")

        query = """
            INSERT INTO productos 
            (codigo, codigo_barras, descripcion, categoria, costo, precio, stock, stock_minimo, imagen, precio_mayorista, cantidad_mayorista)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (producto.codigo, producto.codigo_barras, producto.descripcion,
                  producto.categoria, producto.costo, producto.precio,
                  producto.stock, producto.stock_minimo, producto.imagen,
                  producto.precio_mayorista, producto.cantidad_mayorista)
        id = self.db.execute_query(query, params, commit=True)
        return id

    def actualizar(self, producto):
        """Actualiza un producto existente."""
        # Verificar que el código no esté siendo usado por otro producto
        existente = self.obtener_por_codigo(producto.codigo)
        if existente and existente.id != producto.id:
            raise ValueError(f"Ya existe un producto con el código '{producto.codigo}'")

        query = """
            UPDATE productos 
            SET codigo=?, codigo_barras=?, descripcion=?, categoria=?, 
                costo=?, precio=?, stock=?, stock_minimo=?, imagen=?,
                precio_mayorista=?, cantidad_mayorista=?
            WHERE id = ?
        """
        params = (producto.codigo, producto.codigo_barras, producto.descripcion,
                  producto.categoria, producto.costo, producto.precio,
                  producto.stock, producto.stock_minimo, producto.imagen,
                  producto.precio_mayorista, producto.cantidad_mayorista,
                  producto.id)
        self.db.execute_query(query, params, commit=True)

    def eliminar(self, id):
        """Elimina un producto por su ID."""
        # Verificar si el producto está en alguna venta (opcional)
        query = "SELECT COUNT(*) FROM detalle_venta WHERE producto_id = ?"
        count = self.db.execute_query(query, (id,))[0][0]
        if count > 0:
            raise ValueError("No se puede eliminar porque el producto tiene ventas asociadas")
        query = "DELETE FROM productos WHERE id = ?"
        self.db.execute_query(query, (id,), commit=True)

    def actualizar_stock(self, id, nuevo_stock):
        """Actualiza el stock de un producto."""
        query = "UPDATE productos SET stock = ? WHERE id = ?"
        self.db.execute_query(query, (nuevo_stock, id), commit=True)    