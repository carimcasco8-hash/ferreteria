class Producto:
    def __init__(self, id=None, codigo="", codigo_barras="", descripcion="", 
                 categoria="", costo=0.0, precio=0.0, stock=0, 
                 stock_minimo=0, imagen="", precio_mayorista=0.0, cantidad_mayorista=0):
        self.id = id
        self.codigo = codigo
        self.codigo_barras = codigo_barras
        self.descripcion = descripcion
        self.categoria = categoria
        self.costo = costo
        self.precio = precio
        self.stock = stock
        self.stock_minimo = stock_minimo
        self.imagen = imagen
        self.precio_mayorista = precio_mayorista
        self.cantidad_mayorista = cantidad_mayorista

    @classmethod
    def from_row(cls, row):
        return cls(
            id=row['id'],
            codigo=row['codigo'],
            codigo_barras=row['codigo_barras'],
            descripcion=row['descripcion'],
            categoria=row['categoria'],
            costo=row['costo'],
            precio=row['precio'],
            stock=row['stock'],
            stock_minimo=row['stock_minimo'],
            imagen=row['imagen'],
            precio_mayorista=row['precio_mayorista'] if 'precio_mayorista' in row.keys() else 0.0,
            cantidad_mayorista=row['cantidad_mayorista'] if 'cantidad_mayorista' in row.keys() else 0
        )

    def to_dict(self):
        return {
            'id': self.id,
            'codigo': self.codigo,
            'codigo_barras': self.codigo_barras,
            'descripcion': self.descripcion,
            'categoria': self.categoria,
            'costo': self.costo,
            'precio': self.precio,
            'stock': self.stock,
            'stock_minimo': self.stock_minimo,
            'imagen': self.imagen,
            'precio_mayorista': self.precio_mayorista,
            'cantidad_mayorista': self.cantidad_mayorista
        }

    def obtener_precio_efectivo(self, cantidad):
        """Devuelve el precio mayorista si aplica, o el precio regular."""
        if self.precio_mayorista > 0 and self.cantidad_mayorista > 0 and cantidad >= self.cantidad_mayorista:
            return self.precio_mayorista
        return self.precio